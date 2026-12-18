# core/rust_bridge.py - bridge to the native Rust I/O core (hgb-core)
#
# The bridge is strictly optional: any failure (missing binary, non-zero exit,
# bad JSON, timeout, unsupported platform) returns None/False so callers fall
# back to the pure-Python implementation transparently.
#
# Environment:
#   HGB_RUST_CORE=/path/to/hgb-core   explicit binary path
#   HGB_DISABLE_RUST_CORE=1           force pure-Python mode
#   HGB_RUST_CORE_TIMEOUT=120         per-command timeout in seconds

import json
import os
import subprocess
import sys

_BIN_NAMES = ('hgb-core.exe', 'hgb-core')
_CACHE = {}
_DEFAULT_TIMEOUT = 600.0
_CREATE_NO_WINDOW = 0x08000000 if os.name == 'nt' else 0


def _env_disabled():
    return str(os.environ.get('HGB_DISABLE_RUST_CORE', '')).strip().lower() in ('1', 'true', 'yes', 'on')


def _candidate_dirs():
    dirs = []
    env = os.environ.get('HGB_RUST_CORE', '').strip().strip('"')
    if env:
        dirs.append(os.path.dirname(os.path.abspath(env)))
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    exe_dir = os.path.dirname(os.path.abspath(sys.executable)) if sys.executable else ''
    meipass = getattr(sys, '_MEIPASS', None)
    for d in (here, os.path.join(here, 'bin'), root, os.path.join(root, 'bin'), exe_dir,
              os.path.join(exe_dir, 'bin') if exe_dir else ''):
        if d and d not in dirs:
            dirs.append(d)
    if meipass:
        for d in (meipass, os.path.join(meipass, 'bin')):
            if d not in dirs:
                dirs.append(d)
    # Local development builds (cargo build --release / debug).
    rust_dir = os.path.join(root, 'rust_core', 'target')
    for profile in ('release', 'debug'):
        for d in (os.path.join(rust_dir, profile),):
            if d not in dirs:
                dirs.append(d)
        trip = os.environ.get('HGB_RUST_TARGET_TRIPLE', '').strip()
        if trip:
            d = os.path.join(rust_dir, trip, profile)
            if d not in dirs:
                dirs.append(d)
    return dirs


def _candidate_paths():
    env = os.environ.get('HGB_RUST_CORE', '').strip().strip('"')
    if env:
        yield env
    for d in _candidate_dirs():
        for name in _BIN_NAMES:
            p = os.path.join(d, name)
            yield p


def find_rust_core(force=False):
    """Return the path to the first working hgb-core binary, or None."""
    if _env_disabled():
        return None
    if not force and 'path' in _CACHE:
        return _CACHE['path']
    found = None
    for p in _candidate_paths():
        try:
            if os.path.isfile(p) and os.access(p, os.X_OK):
                found = p
                break
        except OSError:
            continue
    _CACHE['path'] = found
    return found


def rust_available():
    return find_rust_core() is not None


def reset_cache():
    _CACHE.clear()


def _timeout():
    try:
        v = float(os.environ.get('HGB_RUST_CORE_TIMEOUT', '') or _DEFAULT_TIMEOUT)
        return v if v > 0 else _DEFAULT_TIMEOUT
    except Exception:
        return _DEFAULT_TIMEOUT


def _run(args):
    """Run hgb-core with args, return parsed JSON dict or None on any failure."""
    exe = find_rust_core()
    if not exe:
        return None
    cmd = [exe] + [str(a) for a in args]
    kwargs = {
        'stdin': subprocess.DEVNULL,
        'stdout': subprocess.PIPE,
        'stderr': subprocess.PIPE,
        'timeout': _timeout(),
    }
    if os.name == 'nt':
        kwargs['creationflags'] = _CREATE_NO_WINDOW
    try:
        proc = subprocess.run(cmd, **kwargs)
        if proc.returncode != 0:
            return None
        out = proc.stdout.decode('utf-8', 'replace').strip()
        if not out:
            return None
        # Protocol is one JSON line; be tolerant of extra lines and take the last.
        line = out.splitlines()[-1].strip()
        data = json.loads(line)
        if not isinstance(data, dict) or data.get('ok') is not True:
            return None
        return data
    except Exception:
        return None


def _buf_args(buf_size):
    try:
        n = int(buf_size or 0)
    except Exception:
        n = 0
    return ['--buf-size', str(n)] if n > 0 else []


def rust_copy_file(src, dst, buf_size=0):
    """Copy src -> dst using hgb-core. Returns True on verified byte count."""
    try:
        if not src or not dst:
            return False
        data = _run(['copy', '--src', src, '--dst', dst] + _buf_args(buf_size))
        if not data or data.get('cmd') != 'copy':
            return False
        try:
            expected = os.path.getsize(src)
        except OSError:
            expected = None
        if expected is not None and int(data.get('bytes', -1)) != expected:
            return False
        try:
            if expected is not None and os.path.getsize(dst) != expected:
                return False
        except OSError:
            return False
        return True
    except Exception:
        return False


def rust_verify_file(path, buf_size=0):
    """Stream CRC32 + SHA-256 via hgb-core. Returns dict or None."""
    try:
        if not path:
            return None
        data = _run(['verify', '--path', path] + _buf_args(buf_size))
        if not data or data.get('cmd') != 'verify':
            return None
        if not isinstance(data.get('sha256'), str) or not isinstance(data.get('crc32'), str):
            return None
        return data
    except Exception:
        return None


def rust_core_info():
    """Small diagnostic dict for logs/UI/tests."""
    exe = find_rust_core()
    return {'available': bool(exe), 'path': exe or '', 'disabled': _env_disabled()}
