import json, os, tempfile, time, unittest
from unittest import mock

from core import backup, config, engine, network, scheduler


class AuditHardeningTests(unittest.TestCase):
    def test_dest_lock_blocks_live_pid_and_reclaims_dead_pid(self):
        with tempfile.TemporaryDirectory() as td:
            lp = os.path.join(td, '.hgb.lock')
            with open(lp, 'w', encoding='utf-8') as f:
                json.dump({'pid': 999999, 'ts': time.time()}, f)
            with mock.patch.object(backup, '_pid_alive', return_value=True):
                with self.assertRaises(RuntimeError):
                    backup._acquire_dest_lock(td)
            with mock.patch.object(backup, '_pid_alive', return_value=False):
                got = backup._acquire_dest_lock(td)
                self.assertEqual(got, lp)
                backup._release_dest_lock(got)
                self.assertFalse(os.path.exists(lp))

    def test_normalize_server_url_handles_incomplete_or_noisy_port(self):
        u1, _ = network.normalize_server_url('http://192.168.1.50:')
        self.assertEqual(u1, 'http://192.168.1.50:18899')
        u2, _ = network.normalize_server_url('http://192.168.1.50:18899hgm')
        self.assertEqual(u2, 'http://192.168.1.50:18899')

    def test_origin_cookie_jars_are_isolated_per_host_and_port(self):
        st = {}
        j1 = network._get_origin_jar(st, 'http://srv-a.local:18899')
        j2 = network._get_origin_jar(st, 'http://srv-b.local:18900')
        j3 = network._get_origin_jar(st, 'http://srv-a.local:18899')
        self.assertIsNot(j1, j2)
        self.assertIs(j1, j3)

    def test_last_backup_info_distinguishes_unverified_and_verified_sha256(self):
        with tempfile.TemporaryDirectory() as td:
            arc = os.path.join(td, 'hgb_20261207_030000.tar.zst')
            with open(arc, 'wb') as f:
                f.write(b'x' * 2048)
            with open(arc + '.sha256', 'w', encoding='utf-8') as f:
                f.write('0' * 64 + '  hgb_20261207_030000.tar.zst\n')
            eng = engine.BackupEngine.__new__(engine.BackupEngine)
            eng.state = {'backup_dir': td, 'lang': 'uk', 'op_history': []}
            txt1, lvl1 = eng.get_last_backup_info(force=True)
            self.assertEqual(lvl1, 'warn')
            self.assertIn('\u043d\u0435 \u043f\u0435\u0440\u0435\u0432\u0456\u0440\u044f\u0432\u0441\u044f', txt1)
            eng.state['op_history'] = [{
                'status': '?????????',
                'detail': 'hgb_20261207_030000.tar.zst',
                'sha_status': 'ok',
                'sha_checked_mtime': os.path.getmtime(arc),
            }]
            txt2, lvl2 = eng.get_last_backup_info(force=True)
            self.assertEqual(lvl2, 'ok')
            self.assertIn('SHA-256 \u2714', txt2)

    def test_backup_size_series_aggregates_by_day_above_90_points(self):
        with tempfile.TemporaryDirectory() as td:
            eng = engine.BackupEngine.__new__(engine.BackupEngine)
            eng.state = {
                'backup_dir': td,
                'logs_dir': td,
                'lang': 'en',
                'stats_min_archive_mb': 0.0,
                'stats_min_ratio': 0.0,
                'op_history': [
                    {'ts': f'0{(i % 9) + 1}.12.2026 10:{i % 60:02d}', 'status': '???????', 'detail': f'f_{i}.tar.zst', 'size_mb': 100.0}
                    for i in range(120)
                ],
            }
            eng._archive_snapshot_cache = []
            eng._archive_snapshot_cache_time = time.time()
            eng._archive_snapshot_cache_dir = td
            eng._log_idx_path = None
            eng._log_idx_pos = 0
            eng._log_idx_rows = []
            eng._log_idx_seen = set()
            series = eng.get_backup_size_series(limit=0, days=0)
            self.assertLessEqual(len(series), 9)
            self.assertTrue(all(pt[1] == 100.0 for pt in series))

    def test_scheduler_build_run_cmd_uses_argv0_string(self):
        with mock.patch.object(scheduler, 'is_compiled_app', return_value=True), \
             mock.patch.object(scheduler.sys, 'argv', ['C:\\Program Files\\HomeGrid Backup\\HomeGridBackup.exe']):
            cmd = scheduler._build_run_cmd('--hidden')
            self.assertIn('HomeGridBackup.exe', cmd)
            self.assertTrue(cmd.endswith('--hidden'))

    def test_commit_state_skips_redundant_writes(self):
        with tempfile.TemporaryDirectory() as td:
            cfg_p = os.path.join(td, 'config.json')
            env_p = os.path.join(td, '.env')
            with mock.patch.object(config, 'SECURE_DIR', td), \
                 mock.patch.object(config, 'CFG_FILE', cfg_p), \
                 mock.patch.object(config, 'ENV_FILE', env_p):
                if hasattr(config.commit_state, '_last_cfg_txt'):
                    delattr(config.commit_state, '_last_cfg_txt')
                if hasattr(config.commit_state, '_last_env_sig'):
                    delattr(config.commit_state, '_last_env_sig')
                st = config.load_state()
                config.commit_state(st)
                mt1 = os.stat(cfg_p).st_mtime_ns
                time.sleep(0.02)
                config.commit_state(st)
                mt2 = os.stat(cfg_p).st_mtime_ns
                self.assertEqual(mt1, mt2)


if __name__ == '__main__':
    unittest.main()
