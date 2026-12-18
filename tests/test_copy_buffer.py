import os
import tempfile
import unittest
from unittest import mock

from core import backup as B


class CopyBufferTest(unittest.TestCase):
    def test_auto_buffer_uses_larger_block_for_slow_paths(self):
        self.assertEqual(B._copy_buf_bytes({}, True), 4 * 1048576)
        self.assertEqual(B._copy_buf_bytes({}, False), 1 * 1048576)

    def test_explicit_buffer_wins_and_is_clamped(self):
        self.assertEqual(B._copy_buf_bytes({'copy_buf_kb': 8192}, True), 8 * 1048576)
        self.assertEqual(B._copy_buf_bytes({'copy_buf_kb': 0}, True), 4 * 1048576)
        self.assertEqual(B._copy_buf_bytes({'copy_buf_kb': 64}, True), 64 * 1024)
        self.assertEqual(B._copy_buf_bytes({'copy_buf_kb': 1024 * 1024}, True), 64 * 1048576)
        self.assertEqual(B._copy_buf_bytes({'copy_buf_kb': 'bad'}, True), 4 * 1048576)

    def test_buffered_copy_preserves_content_and_mtime(self):
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, 'src.bin')
            dst = os.path.join(td, 'dst.bin')
            payload = os.urandom(300000)
            with open(src, 'wb') as stream:
                stream.write(payload)
            os.utime(src, (1700000000, 1700000000))
            B._copy_file_buffered(src, dst, 65536)
            with open(dst, 'rb') as stream:
                self.assertEqual(stream.read(), payload)
            self.assertEqual(int(os.path.getmtime(dst)), 1700000000)

    def test_move_to_dest_moves_and_leaves_no_part_file(self):
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, 'archive.zip')
            dst = os.path.join(td, 'dest', 'archive.zip')
            os.makedirs(os.path.dirname(dst))
            with open(src, 'wb') as stream:
                stream.write(b'archive-bytes' * 1000)
            B._move_to_dest(src, dst, 65536)
            self.assertFalse(os.path.exists(src))
            self.assertFalse(os.path.exists(dst + '.part'))
            with open(dst, 'rb') as stream:
                self.assertEqual(stream.read(), b'archive-bytes' * 1000)

    def test_move_to_dest_falls_back_to_buffered_copy_across_devices(self):
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, 'archive.zip')
            dst = os.path.join(td, 'dest', 'archive.zip')
            os.makedirs(os.path.dirname(dst))
            with open(src, 'wb') as stream:
                stream.write(b'cross-device' * 5000)
            real_replace = os.replace
            calls = []

            def fake_replace(a, b):
                calls.append((a, b))
                if len(calls) == 1:
                    raise OSError(18, 'EXDEV')
                return real_replace(a, b)

            with mock.patch.object(B.os, 'replace', side_effect=fake_replace):
                B._move_to_dest(src, dst, 65536)
            self.assertEqual(len(calls), 2)
            self.assertFalse(os.path.exists(src))
            self.assertFalse(os.path.exists(dst + '.part'))
            with open(dst, 'rb') as stream:
                self.assertEqual(stream.read(), b'cross-device' * 5000)

    def test_direct_cloud_write_setting_is_gone(self):
        with open(B.__file__, 'r', encoding='utf-8') as stream:
            self.assertNotIn('direct_cloud_write', stream.read())


if __name__ == '__main__':
    unittest.main()
