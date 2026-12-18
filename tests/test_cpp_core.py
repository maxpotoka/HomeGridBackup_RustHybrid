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


if __name__ == '__main__':
    unittest.main()
