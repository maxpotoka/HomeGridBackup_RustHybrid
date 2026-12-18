"""Cross-check the C++ hgb-core binary against Python's zlib/hashlib.

Skipped unless a built binary is found (HGB_CPP_CORE env var, or
cpp/hgb-core/build/hgb-core).
"""
import hashlib
import json
import os
import re
import sys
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


def _cli(*args):
    p = subprocess.run([BIN, *args], capture_output=True, text=True, timeout=60)
    return json.loads(p.stdout.strip().splitlines()[-1])


def _py_files():
    import sys
    sys.path.insert(0, ROOT)
    from core import files
    return files


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppFilesHelpersTest(unittest.TestCase):
    """Compare the C++ file helpers with core/files.py."""

    def test_parse_backup_dt_from_name(self):
        files = _py_files()
        for name in ('hgb_20261201_103000.zip', 'hgb_KEEP_20241231_235959.tar.zst'):
            out = _cli('files-parse', '--name', name, '--mtime-ns', '1')
            self.assertTrue(out['from_name'])
            expected = files.parse_backup_dt(name, 1e-9).strftime('%Y-%m-%d %H:%M:%S')
            self.assertEqual(out['dt'], expected, name)

    def test_invalid_stamp_falls_back_to_mtime_like_python(self):
        files = _py_files()
        # 2025 is not a leap year: Python's datetime() rejects 20250229, so it falls back.
        name = 'hgb_KEEP_20250229_235959.tar.zst'
        ts = 1_700_000_123
        out = _cli('files-parse', '--name', name, '--mtime-ns', str(ts * 1_000_000_000))
        self.assertFalse(out['from_name'])
        expected = files.parse_backup_dt(name, ts).strftime('%Y-%m-%d %H:%M:%S')
        self.assertEqual(out['dt'], expected)

    def test_parse_backup_dt_mtime_fallback(self):
        files = _py_files()
        ts = 1_700_000_123
        out = _cli('files-parse', '--name', 'hgb_backup.zip', '--mtime-ns', str(ts * 1_000_000_000))
        self.assertFalse(out['from_name'])
        expected = files.parse_backup_dt('hgb_backup.zip', ts).strftime('%Y-%m-%d %H:%M:%S')
        self.assertEqual(out['dt'], expected)

    def test_format_duration_matches_python(self):
        files = _py_files()
        for lang in ('uk', 'en'):
            for sec in (0, 0.2, 1, 59.4, 59.5, 60, 61.5, 125.6, 3600.5, 7322.0):
                out = _cli('format-duration', '--sec', str(sec), '--lang', lang)
                self.assertEqual(out['text'], files.format_duration(sec, lang),
                                 f'{sec} {lang}')

    def test_pretty_phase_matches_python(self):
        files = _py_files()
        for phase in ('copying', 'checking', 'packing', 'preparing', 'processing', 'ready',
                      'history', 'db_connect', 'device', 'unknown', ''):
            out = _cli('pretty-phase', '--phase', phase)
            self.assertEqual(out['text'], files.pretty_phase(phase), phase)


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppI18nTest(unittest.TestCase):
    """Compare the C++ tr() with core/i18n.py tr() on the real translation tables."""

    @classmethod
    def setUpClass(cls):
        import sys
        sys.path.insert(0, ROOT)
        from core import i18n
        cls.i18n = i18n

    def _check(self, text, lang):
        out = _cli('i18n-tr', '--lang', lang, '--text', text)
        self.assertEqual(out['text'], self.i18n.tr(text, lang), f'{lang}: {text!r}')

    def test_all_exact_keys(self):
        i18n = self.i18n
        for key in i18n.EN_EXACT:
            self._check(key, 'en')
        for key in i18n.UK_EXACT:
            self._check(key, 'uk')

    def test_substring_keys_inside_sentences(self):
        i18n = self.i18n
        # EN_SUBSTR pairs are (uk, en): Ukrainian keys for lang en, English keys for lang uk.
        for uk, en in i18n.EN_SUBSTR:
            self._check(f'Статус: {uk} (ok)', 'en')
            self._check(f'Status: {en} (ok)', 'uk')

    def test_time_units_and_seconds_rules(self):
        samples = ['2 хв 5.3 с', '12 с', 'Час: 45 с.', '3 с|x', '7 с)', '1 с', '4 с',
                   '10 хв 1 с', 'ab 9 с, c', '9с', '2 хв 5 сек']
        for text in samples:
            self._check(text, 'en')
            self._check(text, 'uk')

    def test_emoji_prefix_is_stripped_on_linux(self):
        for text in ('🧹 Clean old backups in silent mode (GFS)', '▶ Запустити резервне копіювання',
                     '🔌 Підключити та створити копію'):
            self._check(text, 'en')
            self._check(text, 'uk')

    def test_unknown_text_passes_through(self):
        self._check('Something not in any table 123', 'en')
        self._check('Щось, чого немає в таблицях', 'uk')




# File-cloud features (pCloud sync and cloud archive copies) are not ported. The shared
# speed-statistics database (global_speed_optin, d1_use_cache) is kept.
CLOUD_ONLY_KEYS = {'cloud_enabled', 'cloud_remote', 'cloud_path', 'cloud_save_archives',
                   'cloud_save_logs', 'cloud_max_archives', 'cloud_max_size_gb',
                   'cloud_fit_free_space', 'journal_sync_target'}


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppConfigLoadTest(unittest.TestCase):
    """Compare C++ load_state with core/config.py load_state (config.json part)."""

    VALID_ID = '0123456789abcdef0123456789abcdef'

    CASES = {
        'no_file': None,
        'full': {'server': ' 10.0.0.5 ', 'backup_dir': '~/Arch', 'keep_last_count': 9,
                 'sched_time': '7:05', 'sched_prio': 3,
                 'srv_fmt': {'a': 'zip', 'b': 'bad'}, 'delete_mode': 'direct',
                 'stats_min_ratio': 0.5, 'device_id': VALID_ID},
        'invalid_values': {'device_id': VALID_ID, 'lang': 'de', 'theme': 'light',
                           'ui_scale': 'bogus', 'ui_font': 9, 'ui_font_family': 'X' * 80,
                           'tray_backend': 'gtk', 'archive_format': 'zip',
                           'delete_mode': 'permanent', 'sched_time': '25:00',
                           'dl_chunk_mb': 64, 'copy_buf_kb': 300, 'all_time_mb': 12.345,
                           'stats_min_ratio': 1.5, 'min_archive_size_ratio': 0.9,
                           'op_history': list(range(30)),
                           'server_history': [' a ', '', 'b'] + [f'h{i}' for i in range(20)],
                           'favorite_servers': ['x'] * 12, 'mirror_enabled': True,
                           'mirror_dir': '', 'net_enabled': True, 'net_dir': '~/net'},
        'bad_number_aborts_block': {'device_id': VALID_ID, 'theme': 'light',
                                    'net_max_archives': 'abc', 'lang': 'uk'},
        'numeric_strings': {'device_id': VALID_ID, 'download_buf_kb': '64',
                            'net_max_archives': '', 'net_max_size_gb': 2.5},
        'flags': {'device_id': VALID_ID, 'hw_checked': True, 'lite_mode': False,
                  'silent_cleanup': True, 'sched_wake': True},
    }

    def _py_state(self, home, cfg_path, args=()):
        import sys
        import importlib
        sys.path.insert(0, ROOT)
        cfg = importlib.import_module('core.config')
        cfg = importlib.reload(cfg)
        missing = os.path.join(home, 'missing')
        cfg.CFG_FILE = cfg_path if cfg_path else missing
        cfg.LEGACY_CFG_FILE = missing
        cfg.ENV_FILE = os.path.join(home, 'no.env')
        cfg.LEGACY_ENV_FILE = os.path.join(home, 'no-legacy.env')
        cfg.DEFAULT_BACKUP_DIR = os.path.join(home, 'BackupHGM')
        cfg.ARGS_LOW = [a.lower() for a in args]
        cfg.commit_state = lambda state: None
        return cfg.load_state()

    def test_matches_python(self):
        for name, payload in self.CASES.items():
            with self.subTest(case=name):
                home = tempfile.mkdtemp()
                cfg_path = None
                if payload is not None:
                    cfg_path = os.path.join(home, 'config.json')
                    with open(cfg_path, 'w', encoding='utf-8') as f:
                        json.dump(payload, f)
                old_home = os.environ.get('HOME')
                os.environ['HOME'] = home
                try:
                    py = self._py_state(home, cfg_path)
                finally:
                    if old_home is None:
                        os.environ.pop('HOME', None)
                    else:
                        os.environ['HOME'] = old_home
                args = ['config-load', '--home', home, '--device-id', py['device_id']]
                if cfg_path:
                    args += ['--path', cfg_path]
                out = _cli(*args)
                cpp = out['state']
                # Pure file-cloud keys are not ported (see cpp/hgb-core/README.md).
                py_clean = {k: v for k, v in py.items() if k not in CLOUD_ONLY_KEYS}
                self.assertEqual(sorted(cpp), sorted(py_clean))
                for k in py_clean:
                    self.assertEqual(cpp[k], py_clean[k], k)

    def test_lite_argument(self):
        home = tempfile.mkdtemp()
        old_home = os.environ.get('HOME')
        os.environ['HOME'] = home
        try:
            py = self._py_state(home, None, args=['--lite'])
        finally:
            if old_home is None:
                os.environ.pop('HOME', None)
            else:
                os.environ['HOME'] = old_home
        out = _cli('config-load', '--home', home, '--device-id', py['device_id'], '--lite')
        self.assertEqual(out['state']['lite_mode'], py['lite_mode'])
        self.assertTrue(py['lite_mode'])


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppSecretsTest(unittest.TestCase):
    """Compare the C++ secrets / server-auth helpers with core/config.py."""

    def setUp(self):
        import sys
        sys.path.insert(0, ROOT)
        from core import config
        self.cfg = config
        self._td = tempfile.TemporaryDirectory()
        self.td = self._td.name

    def tearDown(self):
        self._td.cleanup()

    def test_norm_srv_key(self):
        for url in ['  http://h/  ', 'http://h/!', 'http://h/!/', 'https://x.y!!//', '', '  ']:
            out = _cli('norm-srv-key', '--url', url)
            self.assertEqual(out['key'], self.cfg._norm_srv_key(url), repr(url))

    def test_read_env_matches_python(self):
        path = os.path.join(self.td, '.env')
        text = ('# comment\n\n  CLIENT_TOKEN = "abc"  \nsession_token=\'s t\'\n'
                'LOGIN_PIN=1234\nnot a pair\nEDITOR_PIN=""\nOTHER=ignored\nserver_pins_json={"a":1}\n')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        out = _cli('env-read', '--path', path)
        self.assertEqual(out['secrets'], self.cfg._read_env_secrets(path))

    def test_read_missing_env(self):
        path = os.path.join(self.td, 'missing.env')
        self.assertEqual(_cli('env-read', '--path', path)['secrets'], self.cfg._read_env_secrets(path))

    def test_server_auth_round_trip_matches_python(self):
        base = {'server': 'http://10.0.0.5/', 'login_pin': '1111', 'editor_pin': '2222',
                'session_token': 'tok', 'server_pins_json': '', 'dirty': False}
        url = 'http://10.0.0.5/'

        # save
        py = dict(base)
        self.cfg.save_server_auth(py, url)
        cpp = _cli('server-auth', '--op', 'save', '--url', url,
                   '--state', json.dumps(base))['state']
        self.assertEqual(json.loads(cpp['server_pins_json'] or '{}'),
                         json.loads(py['server_pins_json'] or '{}'))
        self.assertEqual(cpp['dirty'], py['dirty'])

        # apply into an empty state
        empty = dict(base, login_pin='', editor_pin='', session_token='')
        py2 = dict(empty, server_pins_json=py['server_pins_json'])
        self.cfg.apply_server_auth(py2, url)
        cpp2 = _cli('server-auth', '--op', 'apply', '--url', url,
                    '--state', json.dumps(dict(empty, server_pins_json=py['server_pins_json'])))['state']
        for k in ('login_pin', 'editor_pin', 'session_token'):
            self.assertEqual(cpp2[k], py2[k], k)

        # remove
        py3 = dict(py2)
        self.cfg.remove_server_auth(py3, url)
        cpp3 = _cli('server-auth', '--op', 'remove', '--url', url,
                    '--state', json.dumps(dict(py2)))['state']
        self.assertEqual(json.loads(cpp3['server_pins_json'] or '{}'),
                         json.loads(py3['server_pins_json'] or '{}'))

    def test_save_clears_entry_when_all_empty(self):
        url = 'http://h/'
        state = {'server_pins_json': json.dumps({'http://h': {'lp': 'a', 'ep': '', 'st': ''}}),
                 'login_pin': '', 'editor_pin': '', 'session_token': '', 'dirty': False}
        py = dict(state)
        self.cfg.save_server_auth(py, url)
        cpp = _cli('server-auth', '--op', 'save', '--url', url, '--state', json.dumps(state))['state']
        self.assertEqual(cpp['server_pins_json'], py['server_pins_json'])

    def test_env_write_round_trip(self):
        state = {'client_token': 'c', 'session_token': 's', 'login_pin': '1', 'editor_pin': '2',
                 'server_pins_json': '{"k":1}'}
        path = os.path.join(self.td, '.env')
        out = subprocess.run([BIN, 'env-write', '--path', path, '--state', json.dumps(state)],
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertEqual(self.cfg._read_env_secrets(path),
                         {'client_token': 'c', 'session_token': 's', 'login_pin': '1',
                          'editor_pin': '2', 'server_pins_json': '{"k":1}'})


if __name__ == '__main__':
    unittest.main()


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppLogTest(unittest.TestCase):
    """Compare the C++ log helpers with core/config.py."""

    def setUp(self):
        import sys
        sys.path.insert(0, ROOT)
        from core import config
        self.cfg = config
        self._td = tempfile.TemporaryDirectory()
        self.td = self._td.name

    def tearDown(self):
        self._td.cleanup()

    def _file(self, name, data: bytes):
        path = os.path.join(self.td, name)
        with open(path, 'wb') as f:
            f.write(data)
        return path

    def test_clean_text(self):
        samples = [
            'plain text',
            'tab\tand\nnewline',
            'inside\x01ctl\x7fdel',
            'юникод ✓ — ок \u00a0nbsp',
            'x' * 4100,
            'a' * 4010 + '\nb' * 3 + '\n' + 'c' * 4001,
        ]
        for s in samples:
            out = _cli('log-clean', '--text', s)
            self.assertEqual(out['text'], self.cfg._clean_log_text(s), repr(s[:40]))

    def test_sanitize_bytes(self):
        samples = [
            b'[2026-01-01 00:00:00] ok\r\n[2026-01-01 00:00:01] line\x00two\nnot a prefix\n',
            b'[ok] one\n[bad' + bytes([0xff, 0xfe]) + b'] two\n[three] \xe2\x80\x94 dash\n',
            b'\xef\xbb\xbf[a] bom\n[' + b'x' * 50 + b'] too long\n[b]\x0bvt\x1cfs\n',
            b'',
        ]
        for raw in samples:
            path = self._file('s.log', raw)
            for req in (True, False):
                out = subprocess.run(
                    [BIN, 'log-sanitize', '--path', path, '--require-prefix', '1' if req else '0'],
                    capture_output=True, text=True, timeout=60)
                got = json.loads(out.stdout.strip().splitlines()[-1])['text']
                self.assertEqual(got, self.cfg._sanitize_log_text(raw, req), repr(raw[:30]))

    def test_corrupt_detection(self):
        samples = [
            b'[ok] fine\n',
            b'\n\n  [ok]\n',
            b'\xef\xbb\xbf\r\n [ok]',
            b'no prefix here\n',
            b'[a]\x00b',
            b'[a]\xff',
            b'\x01[a]',
            b'',
            b'   \n\t',
        ]
        for raw in samples:
            path = self._file('c.log', raw)
            out = subprocess.run([BIN, 'log-corrupt', '--path', path],
                                 capture_output=True, text=True, timeout=60)
            got = json.loads(out.stdout.strip().splitlines()[-1])['corrupt']
            self.assertEqual(got, self.cfg._log_looks_corrupt(raw), repr(raw))

    def test_write_and_trim_match_python(self):
        import re
        py_dir = os.path.join(self.td, 'py')
        cpp_dir = os.path.join(self.td, 'cpp')
        # Lines of varying size, enough to pass the 100 KiB cap several times.
        lines = [f'line {i} ' + ('ж' * (i % 37)) + 'z' * (i % 500) for i in range(1200)]
        for text in lines:
            self.cfg.write_file_log(text, target_dir=py_dir)
            out = subprocess.run(
                [BIN, 'log-write', '--dir', cpp_dir, '--text', text, '--ts', '2026-01-01 00:00:00'],
                capture_output=True, text=True, timeout=60)
            self.assertEqual(json.loads(out.stdout.strip().splitlines()[-1])['ok'], True)

        def strip_ts(path):
            with open(path, encoding='utf-8') as f:
                return [re.sub(r'^\[[^\]]*\] ', '', ln) for ln in f.read().splitlines()]

        py_file = os.path.join(py_dir, 'backup.log')
        cpp_file = os.path.join(cpp_dir, 'backup.log')
        self.assertLessEqual(os.path.getsize(cpp_file), self.cfg._LOG_MAX_BYTES)
        self.assertEqual(strip_ts(cpp_file)[-1], strip_ts(py_file)[-1])
        self.assertEqual(len(strip_ts(cpp_file)), len(strip_ts(py_file)))
        self.assertEqual(strip_ts(cpp_file), strip_ts(py_file))


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppSchedulerTextTest(unittest.TestCase):
    """Compare generated crontab / plist / Task Scheduler text with core/scheduler.py.

    subprocess is patched so nothing is installed; the text the Python code would
    write is captured and compared with the C++ builders.
    """

    def setUp(self):
        import sys
        from unittest import mock
        sys.path.insert(0, ROOT)
        from core import scheduler
        self.sch = scheduler
        self.main_py = os.path.join(ROOT, 'main.py')
        self._td = tempfile.TemporaryDirectory()
        self.td = self._td.name
        self._env = mock.patch.dict(os.environ, {'HOME': self.td, 'DISPLAY': ':7',
                                                 'DBUS_SESSION_BUS_ADDRESS': 'unix:path=/run/u'})
        self._env.start()

    def tearDown(self):
        self._env.stop()
        self._td.cleanup()

    def _run_stub(self, capture):
        from unittest import mock

        def fake_run(args, *a, **kw):
            capture.append((list(args), kw.get('input')))
            return mock.Mock(returncode=0, stdout='', stderr='')
        return mock.patch.object(self.sch.subprocess, 'run', side_effect=fake_run)

    def test_cron_line_matches_python(self):
        calls = []
        with self._run_stub(calls):
            ok, _msg = self.sch._manage_linux_scheduler('add', '21:45', '--hidden')
        self.assertTrue(ok)
        crontab_input = [c[1] for c in calls if c[1] is not None][-1]
        py_line = crontab_input.rstrip('\n').splitlines()[-1]
        cmd = f'"{sys.executable}" "{self.main_py}" --hidden'
        out = _cli('sched-build', '--kind', 'cron', '--time', '21:45', '--cmd', cmd,
                   '--display', ':7', '--dbus', 'unix:path=/run/u')
        self.assertEqual(out['text'], py_line)

    def test_desktop_entry_matches_python(self):
        calls = []
        with self._run_stub(calls):
            self.sch._manage_linux_scheduler('add', '03:00', '--silent')
        path = os.path.join(self.td, '.config', 'autostart', 'homegrid-backup.desktop')
        with open(path, encoding='utf-8') as f:
            py_text = f.read()
        cmd = f'"{sys.executable}" "{self.main_py}" --silent'
        out = _cli('sched-build', '--kind', 'desktop', '--cmd', cmd)
        self.assertEqual(out['text'], py_text)

    def test_plist_matches_python(self):
        calls = []
        with self._run_stub(calls):
            ok, _msg = self.sch._manage_macos_launchagent('add', '07:05', '--silent')
        self.assertTrue(ok)
        path = os.path.join(self.td, 'Library', 'LaunchAgents', 'com.homegrid.backup.plist')
        with open(path, encoding='utf-8') as f:
            py_text = f.read()
        out = _cli('sched-build', '--kind', 'plist', '--time', '07:05', '--exe', sys.executable,
                   '--main', self.main_py, '--mode', 'silent')
        self.assertEqual(out['text'], py_text)

    def test_task_xml_matches_python(self):
        from unittest import mock
        import core.config as cfg
        exe = 'C:\\Program Files & <Tools>\\HomeGridBackup.exe'
        captured = {}

        def fake_run(args, *a, **kw):
            path = args[args.index('/XML') + 1]
            with open(path, 'rb') as f:
                captured['xml'] = f.read().decode('utf-16')
            return mock.Mock(returncode=0, stdout='', stderr='')

        with mock.patch.object(cfg, 'IS_WINDOWS', True), mock.patch.object(cfg, 'IS_MAC', False), \
                mock.patch.object(cfg, 'IS_WSL', False), \
                mock.patch.object(self.sch, '_resolve_exe_path', return_value=exe), \
                mock.patch.object(self.sch.subprocess, 'run', side_effect=fake_run):
            ok, _msg = self.sch._manage_windows_scheduler('add', '02:30', '--hidden', False, True, 12)
        self.assertTrue(ok)
        py_xml = captured['xml']
        start = re.search(r'<StartBoundary>([^<]+)</StartBoundary>', py_xml).group(1)
        out = _cli('sched-build', '--kind', 'task', '--start-dt', start, '--missed', '0', '--wake', '1',
                   '--prio', '12', '--exe', exe, '--mode', 'hidden',
                   '--workdir', os.path.dirname(exe))
        self.assertEqual(out['text'], py_xml)

    def test_parse_time_matches_python(self):
        for t in ['21:45', '12', '7:5', '', '99:x', ' 8 : 9 ', '+5:-1', 'a:b']:
            py_hh, py_mm = None, None
            try:
                parts = (t.split(':') + ['03', '00'])[:2]
                py_hh, py_mm = int(parts[0]), int(parts[1])
            except ValueError:
                pass
            p = subprocess.run([BIN, 'sched-parse', '--time', t], capture_output=True, text=True, timeout=60)
            out = json.loads(p.stdout.strip().splitlines()[-1])
            if py_hh is None:
                self.assertFalse(out['ok'], repr(t))
            else:
                self.assertTrue(out['ok'], repr(t))
                self.assertEqual((out['hh'], out['mm']), (py_hh, py_mm), repr(t))


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppNetUtilTest(unittest.TestCase):
    """Compare pure network helpers with core/network.py."""

    def setUp(self):
        sys.path.insert(0, ROOT)
        from core import network
        self.net = network

    def test_normalize_server_url(self):
        cases = [
            '', '   ', '!', '  192.168.1.5  ', '192.168.1.5!', 'http://10.0.0.2:8080/', 'https://h.example.com/',
            'example.com', 'example.com:9000', 'localhost', 'localhost:8080', 'myhost', 'myhost:1234',
            'https://myhost', 'https://myhost:443', 'HTTP://MixedCase.Net:81/x/y', 'anyk.homerdiid',
            'http://anyk.homerdiid', 'https://anyk.homerdiid/', 'host.lan:0', 'host.lan:70000', 'host.lan:80a',
            '192.168.0.1', 'http://192.168.0.1', 'https://192.168.0.1', 'example.com:', 'user@example.com:99',
        ]
        for raw in cases:
            py_url, py_skip = self.net.normalize_server_url(raw)
            out = _cli('net-norm', '--url', raw)
            self.assertEqual((out['url'], out['skip']), (py_url, py_skip), repr(raw))

    def test_origin_key(self):
        cases = ['', 'http://a.b/x', 'HTTPS://A.B', 'https://a.b:8443/p', 'a.b:81', 'http://[::1]:90/']
        for raw in cases:
            self.assertEqual(_cli('net-origin', '--url', raw)['key'], self.net._origin_key(raw), repr(raw))

    def test_link_speed(self):
        for v in [0, -5, 10, 100, 999.4, 999.5, 1000, 2500, 2000.0, 10000, 2499.5]:
            self.assertEqual(_cli('net-speed', '--mbps', str(v))['text'],
                             self.net._fmt_link_speed(v), v)

    def test_adapter_classes(self):
        cases = [
            ('eth0', ''), ('wlan0', ''), ('tun0', ''), ('docker0', ''), ('enp3s0', ''), ('lo', ''),
            ('Intel(R) Wi-Fi 6 AX201', 'Wireless adapter'), ('Realtek PCIe GbE', 'Ethernet'),
            ('vEthernet (WSL)', 'Hyper-V'), ('WireGuard Tunnel', 'VPN'), ('Bluetooth', 'PAN'), ('',''),
        ]
        for name, desc in cases:
            self.assertEqual(_cli('net-adapter', '--name', name, '--desc', desc)['kind'],
                             self.net._classify_adapter(name, desc), (name, desc))

    def test_internet_server(self):
        cases = [
            '', 'localhost', 'http://localhost:8080', 'nas.local', 'box.lan/', 'srv.home!', 'srv.internal',
            '10.1.2.3', '192.168.0.9', '172.20.1.1', '127.0.0.1', '169.254.1.1', '224.0.0.1', '240.0.0.1',
            '8.8.8.8', '203.0.113.5', '198.51.100.7', 'example.com', 'http://example.com:8080/x!/',
            'plainname', '255.255.255.255', '1.1.1.1',
        ]
        for raw in cases:
            self.assertEqual(_cli('net-internet', '--url', raw)['internet'],
                             self.net._is_internet_server(raw), repr(raw))


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppBackupLocalTest(unittest.TestCase):
    """Compare local backup helpers with core/backup.py on real temp folders."""

    def setUp(self):
        from unittest import mock
        sys.path.insert(0, ROOT)
        from core import backup
        self.bk = backup
        self._td = tempfile.TemporaryDirectory()
        self.td = self._td.name

    def tearDown(self):
        self._td.cleanup()

    def _archive(self, name, size, mtime):
        path = os.path.join(self.td, name)
        with open(path, 'wb') as f:
            f.write(b'x' * size)
        os.utime(path, (mtime, mtime))
        return path

    def test_archive_order_matches_python(self):
        for pref in ['auto', 'zip', 'tar.zst', 'ZIP']:
            for cached in ['', 'zip', 'tar.zst', 'bogus']:
                state = {'archive_format': pref, 'srv_fmt': {'base': cached}} if cached else {'archive_format': pref}
                py_first = self.bk._archive_fmt(state, 'base')
                out = _cli('archive-order', '--pref', pref, '--cached', cached)
                self.assertEqual(out['order'][0], py_first, (pref, cached))

    def test_size_check_matches_python(self):
        from unittest import mock

        class Eng:
            def __init__(self, st):
                self.state = st
            def log(self, *a, **k):
                pass

        sizes = [(100, 1000), (200, 1000), (300, 1000), (400, 50)]
        for abs_mb, ratio in [(0, 0), (0, 0.5), (0.001, 0), (0, 0.9)]:
            tag = f'{abs_mb}-{ratio}'
            d = os.path.join(self.td, tag)
            os.makedirs(d)
            entries = []
            for i, (mt, sz) in enumerate(sizes[:3]):
                p = os.path.join(d, f'old{i}.zip')
                with open(p, 'wb') as f:
                    f.write(b'x' * sz * 1000)
                os.utime(p, (mt, mt))
            new_name = 'new.zip'
            for new_size in [10, 500 * 1000, 5 * 1000 * 1000]:
                state = {'stats_min_archive_mb': abs_mb, 'stats_min_ratio': ratio}
                with mock.patch.object(self.bk, '_desktop_notify'):
                    py_ok = self.bk._check_archive_size(Eng(state), os.path.join(d, new_name), new_size, None)
                # Build the same listing C++ receives from the folder.
                ents = []
                for n in os.listdir(d):
                    st = os.stat(os.path.join(d, n))
                    ents.append({'name': n, 'mtime': st.st_mtime, 'size': st.st_size})
                out = _cli('size-ok', '--name', new_name, '--size', str(new_size),
                           '--abs-mb', str(abs_mb), '--ratio', str(ratio), '--entries', json.dumps(ents))
                self.assertEqual(out['accept'], py_ok, (tag, new_size))

    def test_rotation_matches_python(self):
        from unittest import mock
        import shutil as _sh

        class Eng:
            def __init__(self, st):
                self.state = st
                self.msgs = []
            def log(self, *a, **k):
                self.msgs.append(a)

        d = os.path.join(self.td, 'dest')
        os.makedirs(d)
        specs = [('a.zip', 300, 1), ('b.zip', 200, 2), ('c_KEEP_.zip', 100, 3),
                 ('d.tar.zst', 400, 4), ('e.zip', 50, 5), ('.hidden.zip', 9, 0), ('f.txt', 99, 6)]
        for name, sz, mt in specs:
            p = os.path.join(d, name)
            with open(p, 'wb') as f:
                f.write(b'x' * sz)
            os.utime(p, (mt, mt))
        keep = os.path.join(d, 'e.zip')
        free = _sh.disk_usage(d).free
        for count, gb, fit in [(3, 0, '0'), (0, 0.0000001, '0'), (2, 0, '1'), (0, 0, '1')]:
            # Reset files for each scenario.
            for name, sz, mt in specs:
                p = os.path.join(d, name)
                if not os.path.exists(p):
                    with open(p, 'wb') as f:
                        f.write(b'x' * sz)
                os.utime(p, (mt, mt))
            state = {'net_max_archives': count, 'net_max_size_gb': gb, 'net_fit_free_space': fit == '1',
                     'delete_mode': 'trash'}
            deleted = []
            def fake_remove(path, *a, **k):
                deleted.append(os.path.basename(path))
                return True
            eng = Eng(state)
            with mock.patch('core.files.remove_backup_file', side_effect=fake_remove), \
                    mock.patch.object(self.bk.shutil, 'disk_usage', return_value=mock.Mock(free=free)):
                self.bk._rotate_dest_dir(eng, d, keep)
            py_del = sorted(x for x in deleted if not x.endswith('.sha256'))
            ents = []
            for name, sz, mt in specs:
                st = os.stat(os.path.join(d, name))
                ents.append({'name': name, 'path': os.path.join(d, name), 'size': st.st_size,
                             'mtime_ns': st.st_mtime_ns, 'is_file': True})
            # Python ignores dot-files and non-archive names; C++ planner does the same filtering.
            args = ['rotate-plan', '--keep', keep, '--max-count', str(count), '--max-gb', str(gb),
                    '--fit', '1' if fit == '1' else '0', '--free', str(free), '--entries', json.dumps(ents)]
            p = subprocess.run([BIN, *args], capture_output=True, text=True, timeout=60)
            cpp_del = sorted(os.path.basename(x) for x in json.loads(p.stdout)['delete'])
            self.assertEqual(cpp_del, py_del, (count, gb, fit))

    def test_dest_lock_matches_python_behaviour(self):
        d = os.path.join(self.td, 'lockdir')
        # Live foreign PID + fresh timestamp -> busy (Python raises RuntimeError).
        os.makedirs(d)
        lp = os.path.join(d, '.hgb.lock')
        # Parent process: alive and not this process, so Python treats it as a live foreign lock.
        with open(lp, 'w') as f:
            json.dump({'pid': os.getppid(), 'ts': __import__('time').time()}, f)
        import core.backup as bk
        with self.assertRaises(RuntimeError):
            bk._acquire_dest_lock(d)
        p = subprocess.run([BIN, 'lock-acquire', '--dir', d, '--tmp', self.td],
                           capture_output=True, text=True, timeout=60)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(json.loads(p.stdout.strip().splitlines()[-1])['busy_pid'], os.getppid())
        # Stale timestamp (> 4 h) -> lock is taken over.
        with open(lp, 'w') as f:
            json.dump({'pid': os.getppid(), 'ts': __import__('time').time() - 20000}, f)
        out = _cli('lock-acquire', '--dir', d, '--tmp', self.td)
        self.assertEqual(out['path'], lp)
        _cli('lock-release', '--path', lp)
        self.assertFalse(os.path.exists(lp))
        # Dead PID -> lock is taken over, and Python does the same.
        with open(lp, 'w') as f:
            json.dump({'pid': 4194000, 'ts': __import__('time').time()}, f)
        out = _cli('lock-acquire', '--dir', d, '--tmp', self.td)
        self.assertEqual(out['path'], lp)
        # The C++ run has exited, so its lock is stale for Python too: Python takes it over.
        lp2 = bk._acquire_dest_lock(d)
        self.assertEqual(lp2, lp)
        bk._release_dest_lock(lp2)
        self.assertFalse(os.path.exists(lp))


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppLedgerTest(unittest.TestCase):
    """Compare archive metadata, ledger lines and removal audit with core/files.py."""

    def setUp(self):
        sys.path.insert(0, ROOT)
        from core import files
        self.files = files
        self._td = tempfile.TemporaryDirectory()
        self.td = self._td.name

    def tearDown(self):
        self._td.cleanup()

    def _archive(self, name, size=12345):
        path = os.path.join(self.td, name)
        with open(path, 'wb') as f:
            f.write(b'z' * size)
        os.utime(path, (1700000000, 1700000000))
        return path

    def test_meta_matches_python(self):
        for name in ['20261218_101112.zip', 'plain.tar.zst', '20250229_000000.zip', 'bad_name.zip']:
            path = self._archive(name)
            py = self.files.archive_file_meta(path)
            out = _cli('ledger-meta', '--path', path)
            self.assertEqual(out['meta'], py, name)

    def test_append_matches_python(self):
        logs = os.path.join(self.td, 'logs')
        self.files.append_archive_event({'logs_dir': logs}, 'probe', a=1, name='тест')
        _cli('ledger-append', '--dir', logs, '--event', 'probe', '--fields', json.dumps({'a': 1, 'name': 'тест'}))
        with open(os.path.join(logs, 'archive_ledger.jsonl'), encoding='utf-8') as f:
            lines = [json.loads(x) for x in f.read().splitlines()]
        self.assertEqual(len(lines), 2)
        for rec in lines:
            self.assertEqual(rec['event'], 'probe')
            self.assertEqual({k: rec[k] for k in ('a', 'name')}, {'a': 1, 'name': 'тест'})
            self.assertRegex(rec['ts'], r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}[+-]\d{2}:\d{2}$')

    def test_remove_direct_and_trash_match_python(self):
        logs_py = os.path.join(self.td, 'logs_py')
        logs_cpp = os.path.join(self.td, 'logs_cpp')
        for mode, reason in [('direct', 'dest_rotation'), ('trash', 'manual')]:
            d_py = os.path.join(self.td, 'py_' + mode)
            d_cpp = os.path.join(self.td, 'cpp_' + mode)
            os.makedirs(d_py)
            os.makedirs(d_cpp)
            pa = os.path.join(d_py, 'x.zip')
            ca = os.path.join(d_cpp, 'x.zip')
            for p in (pa, ca):
                with open(p, 'wb') as f:
                    f.write(b'q' * 999)
                os.utime(p, (1700000000, 1700000000))
            ok_py = self.files.remove_backup_file(pa, mode, reason, {'logs_dir': logs_py})
            out = subprocess.run([BIN, 'archive-remove', '--path', ca, '--mode', mode, '--reason', reason,
                                  '--logs-dir', logs_cpp], capture_output=True, text=True, timeout=60)
            self.assertEqual(json.loads(out.stdout)['ok'], ok_py, mode)
            self.assertEqual(os.path.exists(pa), os.path.exists(ca), mode)
            self.assertEqual(os.path.exists(os.path.join(d_py, '.trash_hgm', 'x.zip')),
                             os.path.exists(os.path.join(d_cpp, '.trash_hgm', 'x.zip')), mode)
            def strip(rec):
                rec = dict(rec)
                for k in ('ts', 'pid', 'removed_at', 'path'):
                    rec.pop(k, None)
                return rec
            with open(os.path.join(logs_py, 'archive_ledger.jsonl'), encoding='utf-8') as f:
                py_rec = [strip(json.loads(x)) for x in f.read().splitlines()][-1]
            with open(os.path.join(logs_cpp, 'archive_ledger.jsonl'), encoding='utf-8') as f:
                cpp_rec = [strip(json.loads(x)) for x in f.read().splitlines()][-1]
            self.assertEqual(cpp_rec, py_rec, mode)


@unittest.skipIf(BIN is None, 'C++ hgb-core binary not built')
class CppPathUtilTest(unittest.TestCase):
    """Compare copy-buffer sizing, slow-path rules and move with core/backup.py."""

    def setUp(self):
        sys.path.insert(0, ROOT)
        from core import backup
        self.bk = backup
        self._td = tempfile.TemporaryDirectory()
        self.td = self._td.name

    def tearDown(self):
        self._td.cleanup()

    def test_copy_buf_matches_python(self):
        for kb in [-5, 0, 1, 31, 32, 64, 4096, 65536, 70000]:
            for slow in (False, True):
                out = _cli('path-copy-buf', '--kb', str(kb), '--slow', '1' if slow else '0')
                self.assertEqual(out['bytes'], self.bk._copy_buf_bytes({'copy_buf_kb': kb}, slow), (kb, slow))

    def test_slow_path_matches_python(self):
        cases = ['', '/mnt/nas/backups', '/home/u/Dropbox/a', '//server/share/x', '\\\\server\\share',
                 '/home/u/backup', '/media/usb/x', '~/OneDrive/x', '/home/u/pCloud/y', '/run/user/1000/gvfs/x',
                 '/Users/u/Library/CloudStorage/x', 'relative/path', '/var/data/ICLOUD/sub']
        for p in cases:
            out = _cli('path-slow', '--path', p)
            self.assertEqual(out['slow'], self.bk._is_slow_or_cloud_path(p), repr(p))

    def test_move_matches_python(self):
        for name, content in [('a.zip', b'abc' * 1000), ('big.tar.zst', b'z' * 300000)]:
            src_py = os.path.join(self.td, 'py_' + name)
            src_cpp = os.path.join(self.td, 'cpp_' + name)
            dst_py = os.path.join(self.td, 'py_dst_' + name)
            dst_cpp = os.path.join(self.td, 'cpp_dst_' + name)
            for p in (src_py, src_cpp):
                with open(p, 'wb') as f:
                    f.write(content)
            self.bk._move_to_dest(src_py, dst_py, 65536)
            out = subprocess.run([BIN, 'path-move', '--src', src_cpp, '--dst', dst_cpp, '--buf', '65536'],
                                 capture_output=True, text=True, timeout=60)
            self.assertTrue(json.loads(out.stdout)['ok'])
            for a, b in [(src_py, src_cpp), (dst_py, dst_cpp)]:
                self.assertEqual(os.path.exists(a), os.path.exists(b), name)
            with open(dst_cpp, 'rb') as f:
                self.assertEqual(f.read(), content)
