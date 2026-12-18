# tests/test_stage_elapsed_log.py - Stage elapsed time in error logs and final summary
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from core import config as C
from core.engine import BackupEngine


def _make_engine(td, lang='uk'):
    eng = BackupEngine.__new__(BackupEngine)
    eng.state = {'lang': lang, 'logs_dir': td, 'backup_dir': td, 'cloud_save_logs': False}
    eng.lock = threading.Lock()
    eng._file_log_buf = []
    eng._file_log_last_flush = time.monotonic()
    eng.logs = []
    eng.progress = 37
    eng.is_running = True
    eng._stage_name = ''
    eng._stage_t0 = time.monotonic()
    eng._stage_wall = time.time()
    eng._op_t0 = time.monotonic()
    return eng


def _read_log(td):
    path = os.path.join(td, 'backup.log')
    if not os.path.isfile(path):
        return ''
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def _close_log_handle(td):
    path = os.path.join(td, 'backup.log')
    handle = C._LOG_HANDLES.pop(path, None)
    if handle is not None:
        try:
            handle.flush()
            handle.close()
        except Exception:
            pass


class StageElapsedLogTest(unittest.TestCase):
    def setUp(self):
        self._dirs = []

    def tearDown(self):
        for td in self._dirs:
            _close_log_handle(td)
            shutil.rmtree(td, ignore_errors=True)
        self._dirs = []

    def _tmpdir(self):
        td = tempfile.mkdtemp(prefix='hgb_stage_')
        self._dirs.append(td)
        return td

    def test_error_log_contains_stage_elapsed_and_is_flushed(self):
        td = self._tmpdir()
        eng = _make_engine(td)
        eng.begin_stage('Завантаження архіву')
        eng._stage_t0 -= 12.3
        eng._op_t0 -= 45.0
        eng.log('ПОМИЛКА: обрив потоку', 'err')
        msg = eng.logs[-1]['msg']
        self.assertIn('етап: Завантаження архіву', msg)
        self.assertIn('+12.', msg)
        self.assertIn('всього: +45.', msg)
        text = _read_log(td)
        self.assertIn('[ERR] ПОМИЛКА: обрив потоку', text)
        self.assertIn('етап: Завантаження архіву', text)
        self.assertIn('+12.', text)

    def test_warn_stream_interrupt_contains_stage_elapsed_and_is_flushed(self):
        td = self._tmpdir()
        eng = _make_engine(td)
        eng.begin_stage('Завантаження архіву')
        eng._stage_t0 -= 3.4
        eng.log('Збій завантаження (обрив потоку). Повтор 1/7 через 10 с...', 'warn')
        msg = eng.logs[-1]['msg']
        self.assertIn('етап: Завантаження архіву', msg)
        self.assertIn('+3.', msg)
        text = _read_log(td)
        self.assertIn('[WARN] Збій завантаження', text)
        self.assertIn('етап: Завантаження архіву', text)

    def test_english_error_log_uses_english_stage_suffix(self):
        td = self._tmpdir()
        eng = _make_engine(td, lang='en')
        eng.begin_stage('Download archive')
        eng._stage_t0 -= 5.0
        eng.log('ERROR: stream interrupted', 'err')
        msg = eng.logs[-1]['msg']
        self.assertIn('stage: Download archive', msg)
        self.assertIn('total: +', msg)
        self.assertNotIn('етап:', msg)

    def test_info_log_has_no_stage_suffix_and_end_stage_clears_it(self):
        td = self._tmpdir()
        eng = _make_engine(td)
        eng.begin_stage('Перевірка архіву')
        eng.log('звичайне повідомлення', 'info')
        self.assertNotIn('етап:', eng.logs[-1]['msg'])
        eng.end_stage()
        eng.log('ПОМИЛКА: після завершення', 'err')
        self.assertNotIn('етап:', eng.logs[-1]['msg'])

    def test_stage_seconds_are_written_at_end_not_periodically(self):
        td = self._tmpdir()
        eng = _make_engine(td)
        eng.begin_stage('Завантаження архіву')
        text = _read_log(td)
        self.assertNotIn('[STAGE]', text)
        self.assertNotIn('[HEARTBEAT]', text)

        eng._stage_t0 -= 7.2
        eng._op_t0 -= 30.0
        eng.end_stage()
        text = _read_log(td)
        self.assertIn('[STAGE-END] етап: Завантаження архіву', text)
        self.assertIn('+7.', text)
        self.assertIn('всього: +30.', text)
        self.assertIn('старт:', text)
        self.assertNotIn('[HEARTBEAT]', text)


if __name__ == '__main__':
    unittest.main()
