# tests/test_smart_history_phase.py - Emulator test for smart history & packing speed
import http.server, io, json, os, socketserver, sys, tempfile, threading, zipfile
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from core.backup import _download_backup_zip

class _MockEngine:
    def __init__(self, bdir):
        self.state = {'backup_dir': bdir, 'lang': 'uk', 'client_token': 'tok', 'session_token': 'ses', 'archive_format': 'zip', 'dl_chunk_mb': 0}
        self.live_pack_mbs = 12.5
        self.live_pack_pct = 0.0
        self.live_dl_mbs = 0.0
        self.live_dl_pct = 0.0
        self.events = []
        self.logs = []
    def log(self, msg, level='info'):
        self.logs.append((level, msg))
    def set_progress(self, pct, text=None):
        self.events.append((pct, text, self.live_pack_mbs, self.live_pack_pct))

def run_test():
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, 'w') as zf:
        zf.writestr('data.json', '{"ok": true}')
    payload = zbuf.getvalue()
    steps = [
        {'ok': True, 'phase': 'copying', 'progress': 25, 'processed_bytes': 10485760, 'total_bytes': 41943040},
        {'ok': True, 'phase': 'smart_devices_history', 'progress': 50, 'processed_bytes': 0, 'total_bytes': 0, 'processed_items': 420, 'total_items': 1000},
        {'ok': True, 'phase': 'smart_devices_history', 'progress': 60, 'processed_bytes': 0, 'total_bytes': 0},
        {'ok': True, 'phase': 'packing', 'progress': 75, 'packed_bytes': 20971520, 'raw_bytes': 41943040},
        {'ok': True, 'phase': 'packing', 'progress': 90, 'raw_bytes': 41943040},
        {'ok': True, 'phase': 'ready', 'ready': True, 'archive_bytes': len(payload), 'download_url': '/dl'},
    ]
    idx = {'i': 0}
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith('/api/migration/export/status'):
                cur = steps[min(idx['i'], len(steps) - 1)]
                idx['i'] += 1
                raw = json.dumps(cur).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            elif self.path == '/dl':
                self.send_response(200)
                self.send_header('Content-Length', str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
        def log_message(self, *a):
            pass
    srv = socketserver.TCPServer(('127.0.0.1', 0), Handler)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        with tempfile.TemporaryDirectory() as td:
            eng = _MockEngine(td)
            _download_backup_zip(eng, f'http://127.0.0.1:{port}', '127.0.0.1', 'job1', td, 'op1')
            hist_ev = [e for e in eng.events if e[1] and 'історії розумних пристроїв' in e[1]]
            pack_ev = [e for e in eng.events if e[1] and 'TAR.ZST' in e[1]]
            assert len(hist_ev) == 2 and hist_ev[0][0] == 42 and hist_ev[1][0] is None, f'History check failed: {hist_ev}'
            assert all(e[2] > 0 for e in hist_ev), f'Speed lost on history: {hist_ev}'
            assert len(pack_ev) == 2 and all(e[2] > 0 for e in pack_ev), f'Packing speed missing: {pack_ev}'
            print('[PASS] Emulator verified all stages:')
            for p, t, mbs, pct in hist_ev + pack_ev:
                print(f'  pct={p} | pack_mbs={mbs} | text={t}')
    finally:
        srv.shutdown()

if __name__ == '__main__':
    run_test()
