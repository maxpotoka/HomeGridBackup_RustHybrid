# tests/test_rust_bridge.py - Rust I/O core bridge and Python fallback
import hashlib
import os
import shutil
import sys
import tempfile
import unittest
import zlib

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from core import backup as B
from core import rust_bridge as RB


def _write_sample(path, size=300000):
    # Deterministic pseudo-random payload (not compressible)
    data = bytearray(size)
    x = 123456789
    for i in range(size):
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        data[i] = (x >> 16) & 0xFF
    with open(path, 'wb') as f:
        f.write(bytes(data))
    return bytes(data)


class RustBridgeTest(unittest.TestCase):
    def setUp(self):
        self._env = {k: os.environ.get(k) for k in ('HGB_RUST_CORE', 'HGB_DISABLE_RUST_CORE')}
        RB.reset_cache()
        self._dirs = []

    def tearDown(self):
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        RB.reset_cache()
        for d in self._dirs:
            shutil.rmtree(d, ignore_errors=True)

    def _tmpdir(self):
        d = tempfile.mkdtemp(prefix='hgb_rust_')
        self._dirs.append(d)
        return d

    def _require_rust(self):
        os.environ.pop('HGB_DISABLE_RUST_CORE', None)
        os.environ.pop('HGB_RUST_CORE', None)
        RB.reset_cache()
        exe = RB.find_rust_core()
        if not exe:
            self.skipTest('hgb-core binary is not built in this environment')
        return exe

    def test_disabled_rust_returns_false_and_python_copy_works(self):
        os.environ['HGB_DISABLE_RUST_CORE'] = '1'
        RB.reset_cache()
        self.assertFalse(RB.rust_available())
        td = self._tmpdir()
        src = os.path.join(td, 'src.bin')
        dst = os.path.join(td, 'dst.bin')
        data = _write_sample(src)
        self.assertFalse(RB.rust_copy_file(src, dst, 65536))
        self.assertFalse(os.path.exists(dst))

        B._copy_file_buffered(src, dst, 65536)
        with open(dst, 'rb') as f:
            self.assertEqual(f.read(), data)

    def test_rust_copy_and_verify_match_python(self):
        exe = self._require_rust()
        self.assertTrue(os.path.isfile(exe))
        td = self._tmpdir()
        src = os.path.join(td, 'src.bin')
        dst = os.path.join(td, 'dst.bin')
        data = _write_sample(src)

        self.assertTrue(RB.rust_copy_file(src, dst, 32768))
        with open(dst, 'rb') as f:
            self.assertEqual(f.read(), data)

        info = RB.rust_verify_file(src, 32768)
        self.assertIsNotNone(info)
        self.assertEqual(int(info['bytes']), len(data))
        self.assertEqual(info['sha256'], hashlib.sha256(data).hexdigest())
        self.assertEqual(info['crc32'], format(zlib.crc32(data) & 0xFFFFFFFF, '08x'))
        self.assertGreaterEqual(float(info['elapsed_sec']), 0.0)

    def test_verify_known_vector(self):
        self._require_rust()
        td = self._tmpdir()
        p = os.path.join(td, 'abc.txt')
        with open(p, 'wb') as f:
            f.write(b'abc')
        info = RB.rust_verify_file(p)
        self.assertIsNotNone(info)
        self.assertEqual(info['crc32'], '352441c2')
        self.assertEqual(info['sha256'], 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')

    def test_rust_copy_missing_source_returns_false(self):
        self._require_rust()
        td = self._tmpdir()
        missing = os.path.join(td, 'no_such_file.bin')
        dst = os.path.join(td, 'dst.bin')
        self.assertFalse(RB.rust_copy_file(missing, dst, 65536))
        self.assertFalse(os.path.exists(dst))

    def test_broken_binary_falls_back_to_python(self):
        td = self._tmpdir()
        fake = os.path.join(td, 'hgb-core.exe')
        with open(fake, 'wb') as f:
            f.write(b'not a real executable')
        os.chmod(fake, 0o755)
        os.environ['HGB_RUST_CORE'] = fake
        os.environ.pop('HGB_DISABLE_RUST_CORE', None)
        RB.reset_cache()
        self.assertEqual(RB.find_rust_core(), fake)
        src = os.path.join(td, 'src.bin')
        dst = os.path.join(td, 'dst.bin')
        data = _write_sample(src, 100000)
        self.assertFalse(RB.rust_copy_file(src, dst, 65536))
        B._copy_file_buffered(src, dst, 65536)
        with open(dst, 'rb') as f:
            self.assertEqual(f.read(), data)

    def test_backup_copy_calls_rust_bridge_once(self):
        self._require_rust()
        td = self._tmpdir()
        src = os.path.join(td, 'src.bin')
        dst = os.path.join(td, 'dst.bin')
        data = _write_sample(src, 80000)
        orig = B._rust_copy_file
        calls = []

        def spy(s, d, b):
            calls.append((s, d, b))
            return orig(s, d, b)

        B._rust_copy_file = spy
        try:
            B._copy_file_buffered(src, dst, 65536)
        finally:
            B._rust_copy_file = orig
        self.assertEqual(len(calls), 1)
        with open(dst, 'rb') as f:
            self.assertEqual(f.read(), data)


if __name__ == '__main__':
    unittest.main()
