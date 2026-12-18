"""Cross-check the C++ hgb-core binary against Python's zlib/hashlib.

Skipped unless a built binary is found (HGB_CPP_CORE env var, or
cpp/hgb-core/build/hgb-core).
"""
import hashlib
import json
import os
import subprocess
import tempfile
import unittest
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _find_binary():
    env = os.environ.get('HGB_CPP_CORE', '').strip().strip('"')
    if env and os.path.isfile(env):
        return env
    for name in ('hgb-core', 'hgb-core.exe'):
        p = os.path.join(ROOT, 'cpp', 'hgb-core', 'build', name)
        if os.path.isfile(p):
            return p
    return None


BIN = _find_binary()


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppCoreTest(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.td = self._td.name

    def tearDown(self):
        self._td.cleanup()

    def _run(self, *args):
        p = subprocess.run([BIN, *args], capture_output=True, text=True, timeout=60)
        return p.returncode, json.loads(p.stdout.strip().splitlines()[-1])

    def _write(self, name, data):
        path = os.path.join(self.td, name)
        with open(path, 'wb') as f:
            f.write(data)
        return path

    def test_verify_matches_python(self):
        for name, data in (('empty.bin', b''),
                           ('text.txt', b'hello world\n'),
                           ('rand.bin', os.urandom(3 * 1024 * 1024 + 17))):
            path = self._write(name, data)
            code, out = self._run('verify', '--path', path, '--buf-size', '65536')
            self.assertEqual(code, 0, name)
            self.assertTrue(out['ok'])
            self.assertEqual(out['bytes'], len(data), name)
            self.assertEqual(out['crc32'], format(zlib.crc32(data), '08x'), name)
            self.assertEqual(out['sha256'], hashlib.sha256(data).hexdigest(), name)

    def test_copy_is_byte_identical(self):
        data = os.urandom(1234567)
        src = self._write('src.bin', data)
        dst = os.path.join(self.td, 'dst.bin')
        code, out = self._run('copy', '--src', src, '--dst', dst, '--buf-size', '1000000')
        self.assertEqual(code, 0)
        self.assertEqual(out['bytes'], len(data))
        with open(dst, 'rb') as f:
            self.assertEqual(f.read(), data)

    def test_missing_source_reports_error(self):
        code, out = self._run('copy', '--src', os.path.join(self.td, 'nope'),
                              '--dst', os.path.join(self.td, 'x'))
        self.assertEqual(code, 1)
        self.assertFalse(out['ok'])
        self.assertIn('open src', out['error'])


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppGfsPlanTest(unittest.TestCase):
    """Compare the C++ GFS planner with core/gfs.py compute_gfs_plan."""

    def _make_dir(self, specs):
        """specs: list of (name, size, mtime_epoch_seconds)."""
        td = tempfile.mkdtemp()
        for name, size, mt in specs:
            path = os.path.join(td, name)
            with open(path, 'wb') as f:
                f.write(b'x' * size)
            os.utime(path, (mt, mt))
        return td

    def _cpp_tags(self, d, keep_last, min_mb, min_ratio):
        p = subprocess.run([BIN, 'gfs-plan', '--dir', d, '--keep-last', str(keep_last),
                            '--min-mb', str(min_mb), '--min-ratio', str(min_ratio)],
                           capture_output=True, text=True, timeout=60)
        out = json.loads(p.stdout.strip().splitlines()[-1])
        self.assertTrue(out['ok'], out)
        return {e['name']: e['tag'] for e in out['entries']}

    def _py_tags(self, d, keep_last, min_mb, min_ratio):
        import sys
        sys.path.insert(0, ROOT)
        from core import gfs
        gfs._GFS_PLAN_CACHE.clear()
        state = {'backup_dir': d, 'keep_last_count': keep_last,
                 'stats_min_archive_mb': min_mb, 'stats_min_ratio': min_ratio}
        all_entries, _, _ = gfs.compute_gfs_plan(state)
        return {e['name']: e['new_tag'] for e in all_entries}

    def _check(self, specs, keep_last, min_mb=0.0, min_ratio=0.0):
        d = self._make_dir(specs)
        try:
            self.assertEqual(self._cpp_tags(d, keep_last, min_mb, min_ratio),
                             self._py_tags(d, keep_last, min_mb, min_ratio))
        finally:
            import shutil
            shutil.rmtree(d, ignore_errors=True)

    def test_dated_archives_ring_and_latest(self):
        specs = [
            ('hgb_20261201_100000.zip', 5 << 20, 1),
            ('hgb_20261202_100000.zip', 5 << 20, 1),
            ('hgb_20261203_100000.zip', 5 << 20, 1),
            ('hgb_20261204_100000.zip', 5 << 20, 1),
            ('hgb_20261205_100000.zip', 5 << 20, 1),
            ('hgb_20261206_100000.zip', 5 << 20, 1),
        ]
        for keep in (1, 3, 5, 10):
            self._check(specs, keep)

    def test_keep_tag_is_protected(self):
        specs = [
            ('hgb_KEEP_20261201_100000.zip', 4 << 20, 1),
            ('hgb_20261202_100000.zip', 4 << 20, 1),
            ('hgb_20261203_100000.zip', 4 << 20, 1),
            ('hgb_20261204_100000.zip', 4 << 20, 1),
        ]
        self._check(specs, 2)

    def test_mtime_fallback_for_undated_names(self):
        specs = [
            ('hgb_backup_a.zip', 2 << 20, 1_700_000_000),
            ('hgb_backup_b.tar.zst', 2 << 20, 1_700_100_000),
            ('hgb_backup_c.zip', 2 << 20, 1_700_200_000),
        ]
        self._check(specs, 2)

    def test_size_threshold_skips_small_archives(self):
        specs = [
            ('hgb_20261201_100000.zip', 10 << 20, 1),
            ('hgb_20261202_100000.zip', 10 << 20, 1),
            ('hgb_20261203_100000.zip', 10 << 20, 1),
            ('hgb_20261204_100000.zip', 10 << 20, 1),
            ('hgb_20261205_100000.zip', 1 << 20, 1),
        ]
        self._check(specs, 3, min_mb=5.0)
        self._check(specs, 3, min_ratio=0.5)

    def test_ignored_files_are_not_planned(self):
        specs = [
            ('hgb_20261201_100000.zip', 3 << 20, 1),
            ('notes.txt', 3 << 20, 1),
            ('.hgb_hidden.zip', 3 << 20, 1),
            ('other_20261201.zip', 3 << 20, 1),
        ]
        self._check(specs, 5)

    def test_random_scenarios_match_python(self):
        import random
        rnd = random.Random(20261218)
        for _ in range(25):
            n = rnd.randint(0, 12)
            specs = []
            for i in range(n):
                day = rnd.randint(1, 28)
                hh = rnd.randint(0, 23)
                if rnd.random() < 0.2:
                    name = f'hgb_backup_{i}.zip'
                elif rnd.random() < 0.15:
                    name = f'hgb_KEEP_2026{rnd.randint(1, 12):02d}{day:02d}_{hh:02d}0000.zip'
                else:
                    name = f'hgb_2026{rnd.randint(1, 12):02d}{day:02d}_{hh:02d}0000.tar.zst'
                size = rnd.choice([0, 1 << 20, 3 << 20, 8 << 20, 12 << 20])
                specs.append((name, size, 1_700_000_000 + rnd.randint(0, 10**7)))
            keep = rnd.randint(1, 6)
            min_mb = rnd.choice([0.0, 2.0, 5.0])
            min_ratio = rnd.choice([0.0, 0.5, 0.9])
            with self.subTest(specs=specs, keep=keep, min_mb=min_mb, min_ratio=min_ratio):
                self._check(specs, keep, min_mb, min_ratio)


if __name__ == '__main__':
    unittest.main()
