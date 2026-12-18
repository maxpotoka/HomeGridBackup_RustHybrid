import os
import tempfile
import unittest

from core import config as C


def close_handle(path):
    handle = C._LOG_HANDLES.pop(path, None)
    if handle is not None:
        try:
            handle.flush()
            handle.close()
        except Exception:
            pass


def read_bytes(path):
    with open(path, 'rb') as stream:
        return stream.read()


class LocalLogStorageTest(unittest.TestCase):
    def test_empty_logs_dir_is_local_and_mirror_follows_archives(self):
        with tempfile.TemporaryDirectory() as td:
            state = {'logs_dir': '', 'backup_dir': td, 'cloud_save_logs': True}
            local = C.get_logs_dir(state)
            self.assertNotEqual(os.path.normcase(local), os.path.normcase(td))
            self.assertTrue(os.path.isabs(local))
            self.assertEqual(os.path.normcase(C.get_log_mirror_dir(state)), os.path.normcase(td))
            state['cloud_save_logs'] = False
            self.assertIsNone(C.get_log_mirror_dir(state))

    def test_explicit_logs_dir_keeps_legacy_location(self):
        with tempfile.TemporaryDirectory() as td:
            state = {'logs_dir': td, 'backup_dir': 'P:\\', 'cloud_save_logs': True}
            self.assertEqual(os.path.normcase(C.get_logs_dir(state)), os.path.normcase(td))
            self.assertIsNone(C.get_log_mirror_dir(state))

    def test_trim_removes_binary_garbage_and_keeps_tail(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, 'backup.log')
            with open(path, 'wb') as stream:
                stream.write(b'\xde\xad\xbe\xef\x00' * (C._LOG_MAX_BYTES // 4))
                stream.write(b'\n[2026-12-10 10:00:00] [INFO] valid tail line\n')
            C._trim_log_file(path)
            raw = read_bytes(path)
            self.assertLessEqual(len(raw), C._LOG_MAX_BYTES)
            self.assertNotIn(b'\x00', raw)
            raw.decode('utf-8')
            self.assertIn(b'valid tail line', raw)

    def test_repair_mirror_creates_backup_and_migrates_local(self):
        with tempfile.TemporaryDirectory() as td:
            local = os.path.join(td, 'local')
            mirror = os.path.join(td, 'mirror')
            os.makedirs(local)
            os.makedirs(mirror)
            mirror_log = os.path.join(mirror, 'backup.log')
            with open(mirror_log, 'wb') as stream:
                stream.write(b'\xac\x0c\x17\x00garbage\xff\n')
                stream.write(b'[2026-12-09 04:51:06] [INFO] old line 1\n')
                stream.write(b'\x00\x01junk\n')
                stream.write(b'[2026-12-09 05:00:00] [OK] old line 2\n')
            C._log_maintenance(local, mirror)
            repaired = read_bytes(mirror_log)
            migrated = read_bytes(os.path.join(local, 'backup.log'))
            self.assertNotIn(b'\x00', repaired)
            repaired.decode('utf-8')
            self.assertIn(b'old line 1', repaired)
            self.assertIn(b'old line 2', repaired)
            self.assertIn(b'old line 1', migrated)
            self.assertIn(b'old line 2', migrated)
            self.assertTrue(os.path.isfile(os.path.join(local, '.mirror_migrated')))
            self.assertTrue(any(name.startswith('backup.log.corrupt-') and name.endswith('.bak')
                                for name in os.listdir(mirror)))

    def test_snapshot_is_clean_utf8_with_bom(self):
        with tempfile.TemporaryDirectory() as td:
            C.write_file_log('snapshot line one', td)
            C.write_file_log('snapshot line two', td)
            path = C.export_log_snapshot({'logs_dir': td, 'backup_dir': '', 'cloud_save_logs': False})
            raw = read_bytes(path)
            self.assertTrue(raw.startswith(b'\xef\xbb\xbf'))
            raw.decode('utf-8')
            self.assertNotIn(b'\x00', raw)
            self.assertIn(b'log snapshot', raw)
            self.assertIn(b'snapshot line one', raw)
            self.assertIn(b'snapshot line two', raw)
            close_handle(os.path.join(td, 'backup.log'))
            try:
                os.remove(path)
            except OSError:
                pass

    def test_clear_empties_local_log(self):
        with tempfile.TemporaryDirectory() as td:
            C.write_file_log('before clear', td)
            path = os.path.join(td, 'backup.log')
            self.assertGreater(os.path.getsize(path), 0)
            C.clear_file_log(td, None)
            self.assertEqual(os.path.getsize(path), 0)
            close_handle(path)


if __name__ == '__main__':
    unittest.main()
