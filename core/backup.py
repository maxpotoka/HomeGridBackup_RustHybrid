# patch-id: dest-lockfile-and-content-range-etag-4.41.53
# [ФАЙЛ: core/backup.py (v2.62 | 07.12.2026 03:48)]
# patch-id: fix-chunk-transition-speed-spike-4.41.52
# [ФАЙЛ: core/backup.py (v2.62 | 07.12.2026 03:43)]
# patch-id: partial-success-atomic-copy-4.41.46-p2a
# [ФАЙЛ: core/backup.py (v2.61 | 07.12.2026 03:27)]
# patch-id: compressed-size-range-parts-4.41.44
# [ФАЙЛ: core/backup.py (v2.60 | 06.12.2026 16:10)]
# patch-id: log-download-chunk-part-number-4.41.43
# [ФАЙЛ: core/backup.py (v2.59 | 06.12.2026 16:09)]
# patch-id: dl-chunk-128mb-default-4.41.42
# [ФАЙЛ: core/backup.py (v2.58 | 06.12.2026 16:06)]
# patch-id: fix-dl-chunk-and-single-loop-4.41.41
# [ФАЙЛ: core/backup.py (v2.57 | 06.12.2026 15:59)]
# patch-id: fix-lim-cfg-leftover-and-i18n-4.41.40
# [ФАЙЛ: core/backup.py (v2.56 | 06.12.2026 15:57)]
# patch-id: fix-http-409-rebuild-msg-4.41.39
# [ФАЙЛ: core/backup.py (v2.55 | 06.12.2026 15:55)]
# patch-id: dl-chunk-64mb-4.41.38-p2a
# patch-id: raw-pack-speed-and-avg-step-dl-4.41.37
# [ФАЙЛ: core/backup.py (v2.54 | 06.12.2026 15:42)]
# patch-id: smart-adaptive-dl-4.41.36
# [ФАЙЛ: core/backup.py (v2.52 | 06.12.2026 15:39)]
# patch-id: dl-limit-default-unlim-750kb-4.41.35-p1
# [ФАЙЛ: core/backup.py (v2.51 | 06.12.2026 15:33)]
# patch-id: fix-cur-lim-order-4.41.31
# [ФАЙЛ: core/backup.py (v2.50 | 06.12.2026 13:10)]
# patch-id: dl-limit-gauge-indicator-4.41.30-p1
# [ФАЙЛ: core/backup.py (v2.49 | 06.12.2026 13:09)]
# patch-id: adaptive-dl-throttle-4.41.27-p1
# [ФАЙЛ: core/backup.py (v2.48 | 06.12.2026 12:57)]
# patch-id: auto-rebuild-on-http-409-4.41.22
# patch-id: handle-http-409-conflict-4.41.21
# patch-id: tray-sync-icons-and-en-logs-4.41.14
# patch-id: fix-poll-ui-gauge-freeze-4.41.2-p2
# patch-id: sync-gauge-speed-with-report-4.34.1
# patch-id: arc-gauge-pct-progress-4.32.1-p2
# patch-id: arc-gauges-pbar-4.32-p2
# patch-id: auto-detect-server-format-4.20
# [ФАЙЛ: core/backup.py (v2.47 | 04.12.2026 13:20)]
# patch-id: auto-detect-archive-magic-4.19
# patch-id: compact-archive-name-hgb-4.10
# patch-id: remove-corrupt-tarzst-4.08
# patch-id: fix-network-backup-copy-4.08
# patch-id: disk-check-and-gfs-prompt-4.07
# patch-id: remove-server-version-probe-4.02
# patch-id: health-endpoint-and-srv-version-4.00
# patch-id: actionable-errors-and-terms-3.99c
# patch-id: backup-logs-uk-consistency-3.98
# patch-id: server-inverter-image-fix-display-3.93
# patch-id: tar-zst-verify-and-i18n-3.89
# patch-id: tar-zst-log-label-3.88
# patch-id: keep-part-on-stream-eof-3.87
# patch-id: http-range-resume-polish-3.86
# patch-id: http-range-resume-download-3.85
# patch-id: independent-1-100-per-stage-3.84
# patch-id: pingpong-and-3stage-1-100-3.83
# patch-id: direct-cloud-write-setting-3.76
# patch-id: per-server-pins-3.50
# [ФАЙЛ: core/backup.py (v2.41 | 28.11.2026 07:30) — АВТОРИЗАЦИЯ, СКАЧИВАНИЕ TAR.ZST, CRC32/SHA-256 В 1 ПРОХОД И ЗЕРКАЛО]
_z='_last_srv_timings'
_y='HomeGridBackup_stage'
_x='copying'
_w='_KEEP_'
_v='net_fit_free_space'
_u='net_max_size_gb'
_t='net_max_archives'
_s='mirror_dir'
_r='mirror_enabled'
_q='job_id'
_p='<[^>]+>'
_o='editor_pin_required'
_n='HomeGrid Backup'
_m='network'
_l='download_buf_kb'
_k='cloud_save_archives'
_j='dl_t0'
_i='packing'
_h='preparing'
_g=('.zip','.tar.zst')
def _archive_fmt(state,base=''):
	cached=(state.get('srv_fmt')or{}).get(base)if base else None
	if cached in('zip','tar.zst'):return cached
	return'zip'if str(state.get('archive_format')or'auto').lower()=='zip'else'tar.zst'
def _prepare_export(A,base):
	pref=str(A.state.get('archive_format')or'auto').strip().lower()
	order=[_archive_fmt(A.state,base)]
	if pref=='auto':order+=[f for f in('tar.zst','zip')if f not in order]
	last=(order[0],0,'','')
	for fmt in order:
		ok,code,body,_,err,_=invoke_http(f"{base}/api/migration/export/prepare?format={fmt}",A.state,_L,json.dumps({'format':fmt}),timeout=15.)
		try:jd=json.loads(body or'{}')
		except Exception:jd={}
		if isinstance(jd,dict)and jd.get(_q):
			cache=dict(A.state.get('srv_fmt')or{});cache[base]=fmt;A.state['srv_fmt']=cache;A.state[_Z]=_A
			return fmt,code,body,err
		last=(fmt,code,body,err)
	return last
_f='stop'
_e='backup_dir'
_d='pcloud'
_c='checking'
_b='processing'
_a='{}'
_Z='dirty'
_Y='\\'
_X='error'
_W='.sha256'
_V='editor_pin'
_U='pin'
_T='net_enabled'
_S='en'
_R='lang'
_Q='login_pin'
_P='session_token'
_O='local_enabled'
_N='cloud_enabled'
_M='stage_started'
_L='POST'
_K='net_dir'
_J='stage_completed'
_I='err'
_H='info'
_G='status'
_F='ok'
_E='warn'
_D=None
_C=.0
_B=False
_A=True
_DOWNLOAD_BUF_KB=64
_DOWNLOAD_BUF_BYTES=_DOWNLOAD_BUF_KB*1024
import hashlib,http.cookiejar,json,os,re,shutil,sys,time,urllib.request,zipfile,zlib
_IS_32BIT=(sys.maxsize<=2**32)
from datetime import datetime
from urllib.parse import urlparse
from core.config import DEFAULT_TOK,NO_CLEAN,SCRIPT_VER,SILENT_MODE,apply_server_auth,commit_state,get_fast_sysinfo,save_server_auth
from core.files import append_archive_created,format_backup_dt,format_duration,pretty_phase
from core.network import BROWSER_UA,_seed_cookie,detect_network_adapter,invoke_http,normalize_server_url,scan_lan_servers,verify_host_and_hgm
try:from core.rust_bridge import rust_copy_file as _rust_copy_file
except Exception:_rust_copy_file=_D
def _stage(engine,name):
	try:
		fn=getattr(engine,'begin_stage',None)
		if callable(fn):fn(name)
	except Exception:0
def _stage_end(engine):
	try:
		fn=getattr(engine,'end_stage',None)
		if callable(fn):fn()
	except Exception:0
def _record_cloud_event(engine,operation_id,event,**B):
	A=engine
	try:from core.cloud import record_operation_event as C;C(A,operation_id,event,**B)
	except Exception as D:A.log(f"Попередження: не вдалося записати локальний звіт: {D}",_E)
def _cloud_sync_warning(engine,prefix,exc):
	B=exc;A=engine;from core.build_variant import WINDOWS7_CLOUD_SYNC_PREVIEW as C;from core.cloud import CloudRateLimitError as D,cloud_sync_error_text as E
	if C and isinstance(B,D):A.log(E(B,A.state.get(_R,_S)),_E)
	else:A.log(f"{prefix}{B}",_E)
def _sync_cloud_reports(engine):
	J='auto';A=engine;E=A.state;F=E.get('journal_sync_target')or J;B=bool(E.get(_N));I=os.path.expanduser((E.get(_K)or'').strip());G=bool(I and os.path.isdir(I))
	if F==J:C=B;D=not B and G
	elif F==_d:C,D=B,_B
	elif F==_m:C,D=_B,G
	else:C,D=B,G
	if C:
		try:from core.cloud import sync_cloud_reports as K;K(A)
		except Exception as H:
			_cloud_sync_warning(A,'Попередження: не вдалося передати хмарний звіт: ',H);from core.build_variant import WINDOWS7_CLOUD_SYNC_PREVIEW as L
			if L:from core.cloud import start_cloud_sync_worker as M;M(A)
	if D:
		try:from core.cloud import sync_network_shared_journal as N;N(A)
		except Exception as H:A.log(f"Попередження: не вдалося оновити мережевий журнал швидкості: {H}",_E)
def _sync_cloud_backups(engine,prune=_B,progress_cb=_D):
	A=engine
	if not A.state.get(_N):return _B
	try:from core.cloud import sync_cloud_backups as B;return B(A,prune=prune,progress_cb=progress_cb)is not _B
	except Exception as C:
		_cloud_sync_warning(A,'Попередження: не вдалося синхронізувати хмарні архіви: ',C);from core.build_variant import WINDOWS7_CLOUD_SYNC_PREVIEW as D
		if D:from core.cloud import start_cloud_sync_worker as E;E(A)
		return _B
def _desktop_notify(title,text):
	F='\\"';E='\\\\';D='notify-send';C=text;B=title;import subprocess as A,sys
	try:
		if sys.platform.startswith('linux'):
			if(os.environ.get('DISPLAY')or os.environ.get('WAYLAND_DISPLAY'))and shutil.which(D):A.Popen([D,'-a',_n,B,C],stdin=A.DEVNULL,stdout=A.DEVNULL,stderr=A.DEVNULL)
		elif sys.platform=='darwin':G=str(B).replace(_Y,E).replace('"',F);H=str(C).replace(_Y,E).replace('"',F);A.Popen(['osascript','-e',f'display notification "{H}" with title "{G}"'],stdin=A.DEVNULL,stdout=A.DEVNULL,stderr=A.DEVNULL)
		elif os.name=='nt':I=str(B).replace("'","''");J=str(C).replace("'","''");K=f"Add-Type -AssemblyName System.Windows.Forms;$n=New-Object System.Windows.Forms.NotifyIcon;$n.Icon=[System.Drawing.SystemIcons]::Information;$n.Visible=$true;$n.ShowBalloonTip(5000,'{I}','{J}',[System.Windows.Forms.ToolTipIcon]::Info);Start-Sleep -Seconds 6;$n.Dispose()";A.Popen(['powershell','-NoProfile','-WindowStyle','Hidden','-Command',K],stdin=A.DEVNULL,stdout=A.DEVNULL,stderr=A.DEVNULL,creationflags=134217728)
	except Exception:0
def _is_slow_or_cloud_path(path_str):
	C=path_str
	if not C:return _B
	B=os.path.normpath(os.path.expanduser(str(C)));D=B.lower().replace(chr(92),'/')
	if B.startswith(chr(92)*2)or D.startswith('//'):return _A
	I='/library/cloudstorage/','/library/mobile documents/','googledrive','google-drive','/run/user/','google drive','onedrive','dropbox','icloud',_d,'nextcloud','owncloud','yandexdisk','/gvfs/','/volumes/','/mnt/','/media/'
	if any(A in D for A in I):return _A
	if os.name=='nt':
		try:
			import ctypes as A;E=os.path.splitdrive(B)
			if E and E[0]:
				F=E[0]+chr(92)
				if A.windll.kernel32.GetDriveTypeW(F)==4:return _A
				G=A.create_unicode_buffer(64);H=A.create_unicode_buffer(256)
				if A.windll.kernel32.GetVolumeInformationW(F,H,256,_D,_D,_D,G,64):
					J=G.value.lower();K=H.value.lower()
					if any(A in J or A in K for A in('dokan','winfsp','fuse',_d,'pclouddrive','google','gdrive','gdfs','googledrive','google-drive','drivefs','mega','raidrive','webdav','webdrive','rclone','cloudfs','clouddrive','smb','smbfs','cifs','samba','sftp','sshfs','netdrive','onedrive','dropbox','icloud','nextcloud','owncloud','yandexdisk')):return _A
		except Exception:0
	return _B
def _copy_buf_bytes(state,slow):
	try:kb=int((state or {}).get('copy_buf_kb',0)or 0)
	except Exception:kb=0
	if kb<=0:kb=4096 if slow else 1024
	return max(32768,min(65536,kb)*1024)
def _copy_file_buffered(src,dst,buf_size):
	if not(_rust_copy_file and _rust_copy_file(src,dst,buf_size)):
		with open(src,'rb')as fsrc,open(dst,'wb')as fdst:
			while True:
				block=fsrc.read(buf_size)
				if not block:break
				fdst.write(block)
	try:shutil.copystat(src,dst)
	except OSError:0
def _move_to_dest(src,dst,buf_size):
	try:
		os.replace(src,dst)
		return
	except OSError:0
	tmp=dst+'.part';last=None
	for attempt in range(3):
		try:
			_copy_file_buffered(src,tmp,buf_size)
			if os.path.getsize(tmp)!=os.path.getsize(src):raise OSError('copy size mismatch')
			os.replace(tmp,dst)
			try:os.remove(src)
			except OSError:0
			return
		except Exception as exc:
			last=exc
			try:os.remove(tmp)
			except OSError:0
			if attempt<2:time.sleep(1.5+attempt*2)
	raise last
def _backup_stage1_prepare(engine,raw_url,force_skip):
	_stage(engine,'Підключення до сервера та підготовка')
	Z='"ok"\\s*:\\s*false';O=raw_url;N='server';A=engine;P=bool(A.state.get(_O,_A));Q=os.path.expanduser((A.state.get(_K)or'').strip());a=bool(A.state.get(_T,_B))and bool(Q)
	if not P and not a:raise RuntimeError('Увімкніть хоча б одне сховище (Локально або Мережа).')
	b=A.state[_e]if P else Q;os.makedirs(b,exist_ok=_A);C,c=normalize_server_url(O if O is not _D else A.state[N]);d=force_skip or c
	if not C:
		A.log('Адресу не вказано. Запуск автопошуку в LAN...',_H);R=scan_lan_servers(A)
		if not R:raise RuntimeError('Сервери HomeGrid Monitor у мережі не знайдено.')
		e,B,B=next(iter(R));C=f"http://{e}:18899";A.log(f"Автоматично обрано сервер: {C}",_F)
	H=urlparse(C);E=H.hostname or C;F=H.port or(443 if H.scheme=='https'else 80)
	if d:A.log(f"Перевірку сайту/порту пропущено для {E}:{F}.",_E)
	else:
		A.set_progress(_D,'Перевірка сайту та сервера HGM...');f,B,g,S,T=verify_host_and_hgm(A,C)
		if not f:A.diag_net=f"{E}:{F} (ОФЛАЙН)";raise RuntimeError(g)
		A.diag_net=f"{E}:{F} (ОНЛАЙН)";A.diag_ping=f"TCP {S} мс | API {T} мс";A.diag_adapter=detect_network_adapter(A.state.get('server','')).get('label','');A.log(f"Сервер HGM онлайн (TCP: {S} мс, API: {T} мс)",_F)
	if C!=A.state[N]:A.state[N]=C;apply_server_auth(A.state,C);A.state[_Z]=_A
	A.set_progress(_D,'Перевірка сесії та авторизація...');I=A.state[_P]==''
	if not I:
		h=int(time.time()*1000);B,B,i,B,B,B=invoke_http(f"{C}/api/auth/status?_t={h}",A.state)
		if not re.search('"authenticated"\\s*:\\s*true',i):I=_A;A.state[_P]='';A.log('Збережена сесія застаріла. Повторний вхід...',_E)
	if I:
		while _A:
			J=A.state[_Q]or A.ask_modal(_U,'Авторизація HomeGrid','Введіть LOGIN PIN:')
			if not J:raise RuntimeError('Вхід скасовано (не введено LOGIN PIN).')
			B,B,K,U,j,B=invoke_http(f"{C}/api/auth/login",A.state,_L,json.dumps({_U:J}),C,f"{C}/login",1e1,send_ses=_B)
			if not K:raise RuntimeError(f"Мережева помилка під час входу: {j}")
			if re.search(Z,K):
				A.log('Невірний LOGIN PIN!',_I);A.state[_Q]=''
				if SILENT_MODE:raise RuntimeError('Збережений LOGIN PIN відхилено сервером.')
				continue
			A.state[_Q]=J;save_server_auth(A.state,C);A.state[_Z]=_A
			if U:A.state[_P]=U;A.log('Авторизація успішна!',_F);break
			if re.search('"ok"\\s*:\\s*true',K):A.log('Авторизацію підтверджено сервером!',_F);break
			raise RuntimeError('Сервер не повернув cookie сесії.')
	else:A.log('Активну сесію підтверджено.',_F)
	try:
		_zc,_zm,_=A.get_storage_stats();_est_b=int((_zm/max(1,_zc))*1048576*2)if(_zc>0 and _zm>0)else 268435456;_est_b=max(268435456,_est_b)
		if shutil.disk_usage(b).free<_est_b:
			from core.gfs import apply_gfs_cleanup as _p_ac,compute_gfs_plan as _p_ad
			_,_,_p_del=_p_ad(A.state)
			if _p_del:
				_p_rm,_,_=_p_ac(A,skip_prompt=bool(SILENT_MODE),sync_cloud=_B)
				if _p_rm>0:time.sleep(0.5);A._archive_snapshot_cache_time=0;A._chart_rev=getattr(A,'_chart_rev',0)+1
				if _p_rm<=0:raise RuntimeError("\u0420\u0435\u0437\u0435\u0440\u0432\u043d\u0435 \u043a\u043e\u043f\u0456\u044e\u0432\u0430\u043d\u043d\u044f \u0441\u043a\u0430\u0441\u043e\u0432\u0430\u043d\u043e: \u043d\u0435 \u0437\u0432\u0456\u043b\u044c\u043d\u0435\u043d\u043e \u043c\u0456\u0441\u0446\u0435 \u043d\u0430 \u0434\u0438\u0441\u043a\u0443.")
			_fr0=shutil.disk_usage(b).free
			if _fr0<_est_b:raise RuntimeError(f"\u041d\u0435\u0434\u043e\u0441\u0442\u0430\u0442\u043d\u044c\u043e \u0432\u0456\u043b\u044c\u043d\u043e\u0433\u043e \u043c\u0456\u0441\u0446\u044f \u043d\u0430 \u0434\u0438\u0441\u043a\u0443 ({_fr0/1048576.:.1f} \u041c\u0411, \u043f\u043e\u0442\u0440\u0456\u0431\u043d\u043e ~{_est_b/1048576.:.0f} \u041c\u0411).")
	except RuntimeError:raise
	except Exception as _de1:A.log(f'Попередження: не вдалося перевірити вільне місце на диску ({b}): {_de1}',_E)
	A.set_progress(_D,'Запит на підготовку резервної копії...');_fmt_used,L,D,V=_prepare_export(A,C)
	for _w409 in range(1,5):
		if L!=409:break
		A.log(f'Сервер зайнятий іншою задачею експорту або перезапускається (HTTP 409: Conflict). Очікування {_w409}/4 (12 с)...',_E)
		for _s409 in range(12,0,-1):A.set_progress(_D,f'Сервер зайнятий (HTTP 409), повтор {_w409}/4 через {_s409} с...');time.sleep(1.)
		_fmt_used,L,D,V=_prepare_export(A,C)
	M=_B
	while D and _o in D:
		if A.state[_V]:G=A.state[_V]
		elif not M and A.state[_Q]:G=A.state[_Q];M=_A
		else:
			G=A.ask_modal(_U,'Права редактора','Для експорту потрібен EDITOR PIN:')
			if not G:raise RuntimeError('Експорт скасовано (не введено EDITOR PIN).')
		B,B,W,X,k,B=invoke_http(f"{C}/api/auth/editor/unlock",A.state,_L,json.dumps({_U:G}),C,f"{C}/service.html",1e1)
		if not W:raise RuntimeError(f"Помилка розблокування редактора: {k}")
		if re.search(Z,W):
			A.state[_V]=''
			if SILENT_MODE and not M:raise RuntimeError('Збережений EDITOR PIN відхилено.')
			continue
		A.state[_V]=G;save_server_auth(A.state,C);A.state[_Z]=_A
		if X:A.state[_P]=X
		_fmt_used,L,D,V=_prepare_export(A,C)
	if not D or not D.strip():raise RuntimeError(f"Помилка підготовки (порожня відповідь сервера, HTTP {L}): {V}")
	try:l=json.loads(D)
	except Exception:m=re.sub('\\s+',' ',re.sub(_p,' ',D)).strip()[:120];raise RuntimeError(f"\u0421\u0435\u0440\u0432\u0435\u0440 \u043f\u043e\u0432\u0435\u0440\u043d\u0443\u0432 \u043d\u0435\u043a\u043e\u0440\u0435\u043a\u0442\u043d\u0443 \u0432\u0456\u0434\u043f\u043e\u0432\u0456\u0434\u044c \u0437\u0430\u043c\u0456\u0441\u0442\u044c JSON (HTTP {L}): {m or 'порожньо'}. П\u0435\u0440\u0435\u0432\u0456\u0440\u0442\u0435 \u0430\u0434\u0440\u0435\u0441\u0443, \u043f\u043e\u0440\u0442 \u0441\u0435\u0440\u0432\u0435\u0440\u0430 \u0430\u0431\u043e \u043c\u0435\u0440\u0435\u0436\u0443.")
	Y=l.get(_q)
	if not Y:raise RuntimeError(f"Сервер не створив завдання експорту: {D[:160]}")
	n=f"{E}:{F}"if F not in(80,443)else E;return C,n,Y
VERIFY_PAUSE_LITE=.005
class _HashingReader:
	def __init__(A,raw_file):A._f=raw_file;A.hasher=hashlib.sha256();A.hashed_pos=0
	def read(A,size=-1):
		C=A._f.tell();B=A._f.read(size)
		if not B:return B
		D=C+len(B)
		if C==A.hashed_pos:A.hasher.update(B);A.hashed_pos=D
		elif C<A.hashed_pos<D:A.hasher.update(B[A.hashed_pos-C:]);A.hashed_pos=D
		return B
	def seek(A,offset,whence=0):return A._f.seek(offset,whence)
	def tell(A):return A._f.tell()
	def seekable(A):return A._f.seekable()
	def readable(A):return _A
	@property
	def closed(self):return getattr(self._f,'closed',_B)
	def finalize_tail(A,buf_size=1048576):
		A._f.seek(A.hashed_pos)
		while _A:
			B=A._f.read(buf_size)
			if not B:break
			A.hasher.update(B);A.hashed_pos+=len(B)
def verify_single_archive(zip_path,progress_callback=_D,overall_start=0,overall_total=0,buf_size=65536,cancel_flag=_D,io_pause=_C):
	T=io_pause;S=cancel_flag;R=overall_total;Q=progress_callback;D=zip_path;C='detail';B='name';A=os.path.basename(D)
	if not os.path.isfile(D):return{B:A,_G:_I,C:'Файл не знайдено'}
	U=D+_W;E=os.path.exists(U);G=''
	if E:
		try:
			with open(U,'r',encoding='utf-8')as X:G=next(iter(X.read().split()),'').strip().lower()
		except Exception as H:return{B:A,_G:_I,C:f"Помилка читання .sha256: {H}"}
	I=0;J=0;K=_C;L=max(4096,int(buf_size));Y='CRC32 + SHA-256'if E else'CRC32'
	def Z():
		nonlocal K
		if not Q:return
		B=time.time()
		if B-K<.15:return
		K=B;C=int(min(99,(overall_start+I)*1e2/R))if R else 0;Q(C,f"{Y} {I/1048576.:.1f} МБ: {A}")
	try:
		with open(D,'rb',buffering=max(1048576,L))as a:
			_m4=a.read(4);a.seek(0)
			M=_HashingReader(a)
			if _m4==b'\x28\xb5\x2f\xfd'or D.lower().endswith('.tar.zst'):
				N=1
				try:
					import zstandard as _zst,tarfile as _tf
					_fc=0
					with _zst.ZstdDecompressor().stream_reader(M)as _zr,_tf.open(fileobj=_zr,mode='r|')as _tar:
						for _tm in _tar:
							if S and S.get(_f):return{B:A,_G:_E,C:'\u041f\u0435\u0440\u0435\u0432\u0456\u0440\u043a\u0443 \u043f\u0435\u0440\u0435\u0440\u0432\u0430\u043d\u043e'}
							if _tm.isfile():
								_fc+=1;_fo=_tar.extractfile(_tm)
								if _fo:
									while _A:
										F=_fo.read(L)
										if not F:break
										I+=len(F);J+=len(F)
										if T and J>=4194304:J=0;time.sleep(T)
										Z()
					N=max(1,_fc)
				except ImportError:
					while _A:
						F=M.read(L)
						if not F:break
						I+=len(F);Z()
				if E:M.finalize_tail(max(1048576,L))
			else:
				with zipfile.ZipFile(M,'r')as V:
					W=V.infolist();N=len(W)
					if N<1:return{B:A,_G:_I,C:'Порожній ZIP-архів'}
					for O in W:
						P=0
						with V.open(O,'r')as b:
							while _A:
								if S and S.get(_f):return{B:A,_G:_E,C:'Перевірку перервано'}
								F=b.read(L)
								if not F:break
								P=zlib.crc32(F,P);I+=len(F);J+=len(F)
								if T and J>=4194304:J=0;time.sleep(T)
								Z()
						if P&4294967295!=O.CRC:return{B:A,_G:_I,C:f"Пошкоджений CRC32 у файлі: {O.filename}"}
				if E:M.finalize_tail(max(1048576,L))
	except Exception as H:return{B:A,_G:_I,C:f"Помилка перевірки архіву: {H}"}
	if not E:return{B:A,_G:_E,C:f"ZIP OK ({N} файлів), але файл .sha256 відсутній"}
	if M.hasher.hexdigest().lower()==G and G:return{B:A,_G:_F,C:f"Цілісність 100% підтверджена ({N} файлів)"}
	return{B:A,_G:_I,C:'УВАГА! Контрольна сума SHA-256 не збігається'}
def verify_all_archives(state,progress_callback=_D,buf_size=65536,cancel_flag=_D):
	G=state;D=progress_callback;B=cancel_flag;S=time.time();T=VERIFY_PAUSE_LITE if(G.get('lite_mode')or _IS_32BIT)else _C;buf_size=min(int(buf_size),262144)if _IS_32BIT else buf_size;E=G[_e];os.makedirs(E,exist_ok=_A);C=[]
	for H in os.listdir(E):
		if H.lower().endswith(_g):
			I=os.path.join(E,H)
			try:J=os.stat(I);C.append((I,J.st_size,J.st_mtime))
			except OSError:0
	C.sort(key=lambda x:x[2],reverse=_A);K=[A[0]for A in C];L=[A[1]for A in C];M=[A*2 for A in L];N,F,A=sum(M),0,[]
	for(O,P)in enumerate(K,1):
		if B and B.get(_f):break
		if D:D(int(F*100/max(1,N)),f"Архів {O}/{len(K)}: {os.path.basename(P)}")
		A.append(verify_single_archive(P,D,F,N,buf_size=buf_size,cancel_flag=B,io_pause=T));F+=M[O-1]
	Q=max(.001,time.time()-S);R=sum(L)/1048576.;U=R/Q;return{'total':len(A),'ok_cnt':sum(1 for A in A if A[_G]==_F),'warn_cnt':sum(1 for A in A if A[_G]==_E),'err_cnt':sum(1 for A in A if A[_G]==_I),'elapsed':round(Q,2),'speed_mbs':round(U,1),'total_mb':round(R,1),'cancelled':bool(B and B.get(_f)),'items':A}
def _rotate_dest_dir(engine, dst_dir, keep_file):
	from core.files import remove_backup_file
	st = engine.state; max_c = max(0, int(st.get(_t, 0) or 0)); max_b = max(0, int(float(st.get(_u, 0) or 0) * 1024**3)); fit_f = bool(st.get(_v, _A)); dmode = st.get('delete_mode', 'trash')
	if not (max_c or max_b or fit_f): return
	cnt = 0; tot_sz = 0; cands = []
	with os.scandir(dst_dir) as it:
		for ent in it:
			if ent.name.startswith('.') or not ent.name.lower().endswith(_g) or not ent.is_file(follow_symlinks=_B): continue
			inf = ent.stat(follow_symlinks=_B); cnt += 1; tot_sz += inf.st_size
			if os.path.normcase(ent.path) != os.path.normcase(keep_file) and _w not in ent.name.upper(): cands.append((inf.st_mtime_ns, ent.path, inf.st_size))
	for _, fp, sz in sorted(cands):
		if not ((max_c and cnt > max_c) or (max_b and tot_sz > max_b) or (fit_f and shutil.disk_usage(dst_dir).free < 67108864)): break
		if remove_backup_file(fp, dmode, audit_reason='dest_rotation', audit_state=st): remove_backup_file(fp + _W, dmode, audit_reason='dest_rotation', audit_state=st); cnt -= 1; tot_sz -= sz
		else: break
def _copy_to_mirror(engine, out_file, sha_file):
	B = engine
	if not bool(B.state.get(_r, _B)): return _A
	E = (B.state.get(_s) or '').strip()
	if not E or E in ('.', './', '.\\', '/', _Y): return _A
	try:
		P = os.path.normcase(os.path.realpath(os.path.dirname(out_file))); A = os.path.normcase(os.path.realpath(os.path.expanduser(E)))
		if P == A: return _A
		os.makedirs(A, exist_ok=_A); dst_f = os.path.join(A, os.path.basename(out_file)); dst_s = dst_f + _W
		_copy_file_buffered(out_file, dst_f + '.tmp', _copy_buf_bytes(B.state, _is_slow_or_cloud_path(A) or _is_slow_or_cloud_path(os.path.dirname(out_file))))
		if os.path.getsize(dst_f + '.tmp') != os.path.getsize(out_file): raise OSError('Mirror copy size mismatch')
		os.replace(dst_f + '.tmp', dst_f)
		if os.path.exists(sha_file): shutil.copy2(sha_file, dst_s + '.tmp'); os.replace(dst_s + '.tmp', dst_s)
		_rotate_dest_dir(B, A, dst_f)
		B.log(f'\u0414\u0437\u0435\u0440\u043a\u0430\u043b\u044c\u043d\u0443 \u043a\u043e\u043f\u0456\u044e \u0437\u0431\u0435\u0440\u0435\u0436\u0435\u043d\u043e \u0443: {A}', _F); return _A
	except Exception as W:
		B.log(f'\u041f\u043e\u043f\u0435\u0440\u0435\u0434\u0436\u0435\u043d\u043d\u044f: \u043d\u0435 \u0432\u0434\u0430\u043b\u043e\u0441\u044f \u0441\u043a\u043e\u043f\u0456\u044e\u0432\u0430\u0442\u0438 \u0443 \u0434\u0437\u0435\u0440\u043a\u0430\u043b\u044c\u043d\u0443 \u043f\u0430\u043f\u043a\u0443 ({E}): {W}', _E); return _B
def _copy_to_network(engine, out_file, sha_file):
	B = engine
	if not bool(B.state.get(_T, _B)): return _A, ''
	E = (B.state.get(_K) or '').strip()
	if not E or E in ('.', './', '.\\', '/', _Y): return _B, 'Invalid network path'
	try:
		P = os.path.normcase(os.path.realpath(os.path.dirname(out_file))); A = os.path.normcase(os.path.realpath(os.path.expanduser(E)))
		if P == A: return _A, ''
		os.makedirs(A, exist_ok=_A); Q = os.path.basename(out_file); I = os.path.getsize(out_file) / 1048576.; dst_f = os.path.join(A, Q); dst_s = dst_f + _W
		B.set_progress(96, f'\u041a\u043e\u043f\u0456\u044e\u0432\u0430\u043d\u043d\u044f \u0443 \u043c\u0435\u0440\u0435\u0436\u0443 ({I:.1f} \u041c\u0411)...'); B.log(f'\u041a\u043e\u043f\u0456\u044e\u0432\u0430\u043d\u043d\u044f \u0430\u0440\u0445\u0456\u0432\u0443 \u0443 \u043c\u0435\u0440\u0435\u0436\u0435\u0432\u0443 \u043f\u0430\u043f\u043a\u0443: {A}...', _H)
		U = time.time(); _copy_file_buffered(out_file, dst_f + '.tmp', _copy_buf_bytes(B.state, _is_slow_or_cloud_path(A) or _is_slow_or_cloud_path(os.path.dirname(out_file))))
		if os.path.getsize(dst_f + '.tmp') != os.path.getsize(out_file): raise OSError('Network copy size mismatch')
		os.replace(dst_f + '.tmp', dst_f)
		if os.path.exists(sha_file): shutil.copy2(sha_file, dst_s + '.tmp'); os.replace(dst_s + '.tmp', dst_s)
		_rotate_dest_dir(B, A, dst_f)
		N = round(max(.1, time.time() - U), 1); V = round(I / N, 1); B.log(f'\u041c\u0435\u0440\u0435\u0436\u0435\u0432\u0443 \u043a\u043e\u043f\u0456\u044e \u0437\u0431\u0435\u0440\u0435\u0436\u0435\u043d\u043e \u0443: {A} ({N} \u0441, {V} \u041c\u0411/\u0441)', _F); return _A, ''
	except Exception as W:
		B.log(f'\u041f\u043e\u043f\u0435\u0440\u0435\u0434\u0436\u0435\u043d\u043d\u044f: \u043d\u0435 \u0432\u0434\u0430\u043b\u043e\u0441\u044f \u0441\u043a\u043e\u043f\u0456\u044e\u0432\u0430\u0442\u0438 \u0443 \u043c\u0435\u0440\u0435\u0436\u0435\u0432\u0443 \u043f\u0430\u043f\u043a\u0443 ({E}): {W}', _E); return _B, str(W)
def _check_archive_size(engine,new_path,size_bytes,min_ratio=None):
	try:
		_st=getattr(engine,'state',{})or{}
		_abs_mb=float(_st.get('stats_min_archive_mb',0)or 0)
		if min_ratio is None:min_ratio=float(_st.get('stats_min_ratio',0)or 0)
		if min_ratio<=0 and _abs_mb<=0:return True
		folder=os.path.dirname(os.path.abspath(new_path))
		items=[]
		for name in os.listdir(folder):
			low=name.lower()
			if low.endswith('.part')or not low.endswith(('.zip','.tar.zst')):continue
			fp=os.path.join(folder,name)
			if os.path.abspath(fp)==os.path.abspath(new_path):continue
			try:st=os.stat(fp);items.append((st.st_mtime,st.st_size))
			except OSError:pass
		items.sort()
		sizes=[s for _,s in items[-3:]]
		if len(sizes)<3:return True
		median=sorted(sizes)[len(sizes)//2]
		_thr_b=max(_abs_mb*1048576.0,(median*min_ratio)if median>0 else 0.0)
		if _thr_b>0 and size_bytes<_thr_b:
			msg=f"Архів підозріло малий: {size_bytes/1048576:.1f} МБ при типовому {median/1048576:.1f} МБ (ротацію старих копій пропущено)"
			engine.log(msg,_E)
			try:_desktop_notify(_n,msg)
			except Exception:pass
			return False
	except Exception as _ce:engine.log(f'Попередження: помилка перевірки розміру архіву (ротацію пропущено): {_ce}',_E);return False
	return True
def _download_backup_zip(engine,srv,srv_label,job_id,bdir,operation_id):
	_stage(engine,'Збірка архіву на сервері')
	AQ='archive_download';AP='download_url';u='timeout';a=bdir;Z=job_id;S=operation_id;R='ready';I=srv;C=srv_label;A=engine;A.log(f"Збірка архіву на сервері {C}...",_H);E='';b=time.time();T={'db':_C,_h:_C,_x:_C,'history':_C,_b:_C,_i:_C,_c:_C};H=0;U=0;J=0;v=1.5
	_pk=0;_lost=False;_rst=0;_pk_prev_b=0;_pk_prev_t=0.0
	while _A:
		time.sleep(v);B,h,c,B,w,B=invoke_http(f"{I}/api/migration/export/status?job_id={Z}",A.state,timeout=45.)
		if not c or not c.strip():
			J+=1;_lost=True
			if J in(1,5,15,30):A.log(f"Втрачено зв'язок із {C} під час збірки (HTTP {h}: {w}). Повтор {J}/45...",_E)
			A.set_progress(_D,f"[{C}] Очікування мережі ({J}/45)...")
			if J>=45:raise RuntimeError(f"Сервер {C} перестав відповідати під час збірки (HTTP {h}): {w}")
			time.sleep(2.5);continue
		if _lost:
			_lost=False;_rst+=1
			if _rst>3:raise RuntimeError(f"Сервер {C} не відновив збірку після 3 перезапусків")
			A.log(f"Зв'язок із {C} відновлено. Перезапуск задачі збірки архіву ({_rst}/3)...",_E)
			fmt_q=_archive_fmt(A.state,I);B,B,K,B,y,B=invoke_http(f"{I}/api/migration/export/prepare?format={fmt_q}",A.state,_L,json.dumps({'format':fmt_q}),timeout=2e1)
			if not K or not K.strip():raise RuntimeError(f"Помилка перезапуску збірки: {y}")
			try:Z=json.loads(K).get(_q)
			except Exception:raise RuntimeError('Сервер повернув некоректну відповідь під час перезапуску збірки.')
			if not Z:raise RuntimeError(f"Сервер не створив нове завдання після перезапуску: {K[:140]}")
			E='';J=0;continue
		try:D=json.loads(c);J=0
		except Exception:
			J+=1
			if J>=15:AR=re.sub('\\s+',' ',re.sub(_p,' ',c)).strip()[:100];raise RuntimeError(f"Сайт {C} повернув HTML замість статусу JSON (HTTP {h}): {AR}")
			time.sleep(.8);continue
		if D.get(_F)is _B:
			d=D.get(_X)or'невідома помилка сервера'
			if d in('backup_job_not_found',u)and U<4:
				U+=1;x=(15 if d==u else 4)*U;AS='Час збірки на сервері вичерпано'if d==u else'Сервер скинув завдання';A.log(f"{AS} ({C}). Повтор {U}/4 через {x} с...",_E)
				for i in range(x,0,-1):A.set_progress(_D,f"[{C}] Перезапуск збірки ({U}/4) через {i} с...");time.sleep(1.)
				fmt_q=_archive_fmt(A.state,I);B,B,K,B,y,B=invoke_http(f"{I}/api/migration/export/prepare?format={fmt_q}",A.state,_L,json.dumps({'format':fmt_q}),timeout=2e1)
				if K and _o in K:
					z=A.state.get(_V)or A.state.get(_Q)or''
					if z:
						B,B,B,A0,B,B=invoke_http(f"{I}/api/auth/editor/unlock",A.state,_L,json.dumps({_U:z}),I,f"{I}/service.html",1e1)
						if A0:A.state[_P]=A0
						fmt_q=_archive_fmt(A.state,I);B,B,K,B,y,B=invoke_http(f"{I}/api/migration/export/prepare?format={fmt_q}",A.state,_L,json.dumps({'format':fmt_q}),timeout=2e1)
				if not K or not K.strip():raise RuntimeError(f"Помилка повторної підготовки: {y}")
				try:Z=json.loads(K).get(_q)
				except Exception:raise RuntimeError('Сервер повернув некоректну відповідь під час повторного запуску.')
				if not Z:raise RuntimeError(f"Сервер не створив нове завдання експорту: {K[:140]}")
				E='';continue
			raise RuntimeError(f"Сервер {C} перервав збірку архіву: {d}")
		A1=int(D.get('progress',0));F=D.get('phase')or'working';v=1.5 if F in(_h,R)else 4. if F in(_c,_i)else 2.5;_raw_b=int(D.get('raw_bytes')or D.get('uncompressed_bytes')or D.get('raw_size')or 0);H=int(D.get('total_bytes')or D.get('bytes_total')or D.get('size_bytes')or _raw_b or 0);j=int(D.get('processed_bytes')or D.get('bytes_processed')or D.get('packed_bytes')or D.get('current_bytes')or D.get('written_bytes')or D.get('archive_bytes')or 0)
		if j<=0 and H>0 and 0<A1<=100:j=int(H*A1/100)
		_pk=max(_pk,_raw_b,H,j)
		if F!=E:
			if E:V=max(_C,time.time()-b);T['db'if('db'in str(E).lower()or'connect'in str(E).lower())else'history'if('history'in str(E).lower()or'device'in str(E).lower())else(E if E in T else _b)]+=V;_record_cloud_event(A,S,_J,stage=f"server_{E}",duration_sec=V)
			E=F;b=time.time();_pk_prev_b=0;_pk_prev_t=b;_record_cloud_event(A,S,_M,stage=f"server_{F}");_stage(A,f"Сервер: {pretty_phase(F)}");A.log(f"Етап сервера ({C}): {pretty_phase(F)}",_H)
		_now_pk=time.time();W=max(.05,_now_pk-b);_is_hist=('history'in str(F).lower()or'device'in str(F).lower()or'smart'in str(F).lower());_has_sz=(H>0 and not _is_hist)
		if _has_sz and j>0 and W>.2:
			if _pk_prev_t>0 and j>_pk_prev_b and (_now_pk-_pk_prev_t)>=.25:_inst=(j-_pk_prev_b)/1048576./(_now_pk-_pk_prev_t);A2=_inst if A.live_pack_mbs<=0 else(.45*_inst+.55*A.live_pack_mbs)
			else:A2=j/1048576./W
			A.live_pack_mbs=round(A2,2);_pk_prev_b=j;_pk_prev_t=_now_pk
		_est_mb=(_pk/1048576.)if _pk>0 else(float(getattr(A,'_est_pack_mb',0)or 0))
		if _est_mb<=0:
			try:_sc_c,_sc_m,_=A.get_storage_stats();_est_mb=(_sc_m/_sc_c)if(_sc_c>0 and _sc_m>0)else 170.0;A._est_pack_mb=_est_mb
			except Exception:_est_mb=170.0
		if F==_x:
			_cp=float(min(25,int(A1*0.25)))if A1>0 else min(25.0,round(W*4.0,1))
			A.live_pack_pct=max(A.live_pack_pct,_cp)
		elif _is_hist:
			_hp=float(25+min(15,int(A1*0.15)))if A1>0 else min(40.0,round(max(25.0,A.live_pack_pct)+1.5,1))
			A.live_pack_pct=max(A.live_pack_pct,_hp)
		elif F==_i:
			_pp_stage=min(96,max(5,int(A1)))if(A1>0 and A1<99)else min(95,max(5,int(100.0*(1.0-1.0/(1.0+W/12.0)))))
			A.live_pack_pct=round(max(40.0,40.0+_pp_stage*0.56),1)
			if not(_has_sz and j>0)and W>.3:A.live_pack_mbs=round(max(0.5,min(95.0,(_est_mb*(_pp_stage/100.0))/W)),1)
		elif A1>0:A.live_pack_pct=max(A.live_pack_pct,float(min(95,A1)))
		if _has_sz:A2=j/1048576./W if j>0 and W>.25 else _C;_eta_s=int(round((H-j)/1048576./A2))if(A2>.05 and H>j)else 0;_eta_t=(f', ~{_eta_s} ' + ('\u0441' if A.state.get(_R,_S)=='uk' else 's') if _eta_s>0 else '');AT=f", {A2:.1f} МБ/с"if A2>.05 else'';A3=f" ({j/1048576:.1f}/{H/1048576:.1f} МБ{AT}{_eta_t})"
		else:A3=''
		A4=A.state.get(_R,_S);A5=f"{W:.1f} {'с'if A4=='uk'else's'}"if W<60 else format_duration(W,A4).partition(' (').__getitem__(0)
		_icnt=int(D.get('processed_items')or D.get('items_done')or D.get('devices_done')or D.get('processed_records')or(j if(H<=0 and _is_hist and j>0)else 0)or 0);_itot=int(D.get('total_items')or D.get('items_total')or D.get('devices_total')or D.get('total_records')or 0);_ilbl=(' зап.'if A4=='uk'else' items');_isuf=(f' • {_icnt}/{_itot}{_ilbl}'if(_icnt>0 and _itot>0)else(f' • {_icnt}{_ilbl}'if _icnt>0 else''))
		if F==_i and H<=0:
			_pp_s=min(96,max(5,int(A1)))if(A1>0 and A1<99)else min(95,max(5,int(100.0*(1.0-1.0/(1.0+W/12.0)))))
			_spd_s=f", ~{A.live_pack_mbs:.1f} {'МБ/с'if A4=='uk'else'MB/s'}"if A.live_pack_mbs>0 else''
			A.set_progress(_pp_s,f"[{C}] {pretty_phase(F)}: ~{_pp_s}% ({A5}{_spd_s})...")
		elif F==_c or _is_hist or H<=0:
			_ipct=max(1,min(99,int(_icnt*100/_itot)))if(_is_hist and _icnt>0 and _itot>0)else _D
			_plbl=f": {_ipct}%"if _ipct is not _D else""
			A.set_progress(_ipct,f"[{C}] {pretty_phase(F)}{_plbl} ({A5}{_isuf})...")
		elif F!=R and D.get(R)is not _A:AU=f": {A1}%"if A1>0 else f" ({A5})";_p_srv=max(1,min(100,int(A1)))if A1>0 else _D;A.set_progress(_p_srv,f"[{C}] {pretty_phase(F)}{AU}{A3}")
		if F==R or D.get(R)is _A:
			H=int(D.get('archive_bytes')or D.get('compressed_bytes')or D.get('file_size')or D.get('archive_size')or H or 0)
			if E and E!=R:V=max(_C,time.time()-b);T['db'if('db'in str(E).lower()or'connect'in str(E).lower())else'history'if('history'in str(E).lower()or'device'in str(E).lower())else(E if E in T else _b)]+=V;_record_cloud_event(A,S,_J,stage=f"server_{E}",duration_sec=V)
			A._last_srv_timings={A:round(B,1)for(A,B)in T.items()};A._last_srv_timings[_j]=time.time();_rmb_fin=round(_pk/1048576.,2)if _pk>0 else _C;A._last_srv_timings['raw_mb']=_rmb_fin;_pt_pack=max(0.1,round(T.get(_i,0)or sum(T.values()),1));(_rmb_fin>0)and setattr(A,'live_pack_mbs',round(_rmb_fin/_pt_pack,1));A.live_pack_pct=100.0;A.set_progress(1,f"[{C}] Архів готовий (1%). Завантаження...");break
		if D.get(_G)==_X or F==_X:raise RuntimeError(f"Сервер {C} повідомив про помилку під час створення архіву!")
	try:
		_need_b=int(H*2)if H>0 else 268435456
		if shutil.disk_usage(a).free<_need_b:
			from core.gfs import apply_gfs_cleanup as _pre_ac,compute_gfs_plan as _pre_ad
			_,_,_pre_del=_pre_ad(A.state)
			if _pre_del:
				_pre_rm,_,_=_pre_ac(A,skip_prompt=bool(SILENT_MODE),sync_cloud=_B)
				if _pre_rm>0:time.sleep(0.5);A._archive_snapshot_cache_time=0;A._chart_rev=getattr(A,'_chart_rev',0)+1
				if _pre_rm<=0:raise RuntimeError("\u0420\u0435\u0437\u0435\u0440\u0432\u043d\u0435 \u043a\u043e\u043f\u0456\u044e\u0432\u0430\u043d\u043d\u044f \u0441\u043a\u0430\u0441\u043e\u0432\u0430\u043d\u043e: \u043d\u0435 \u0437\u0432\u0456\u043b\u044c\u043d\u0435\u043d\u043e \u043c\u0456\u0441\u0446\u0435 \u043d\u0430 \u0434\u0438\u0441\u043a\u0443.")
			_fr_b=shutil.disk_usage(a).free
			if _fr_b<_need_b:raise RuntimeError(f"\u041d\u0435\u0434\u043e\u0441\u0442\u0430\u0442\u043d\u044c\u043e \u0432\u0456\u043b\u044c\u043d\u043e\u0433\u043e \u043c\u0456\u0441\u0446\u044f \u043d\u0430 \u0434\u0438\u0441\u043a\u0443 ({_fr_b/1048576.:.1f} \u041c\u0411).")
	except RuntimeError:raise
	except Exception as _de2:A.log(f'Попередження: не вдалося перевірити місце на диску ({a}): {_de2}',_E)
	A7=format_backup_dt(datetime.now());_ext='.zip'if _archive_fmt(A.state,I)=='zip'else'.tar.zst';M=os.path.join(a,f"hgb_{A7}{_ext}");A8=1
	while os.path.exists(M):M=os.path.join(a,f"hgb_{A7}_{A8}{_ext}");A8+=1
	import tempfile as AV;A9=_B;k=a;AA=not bool(A.state.get(_O,_A))and bool(A.state.get(_T))and bool((A.state.get(_K)or'').strip())
	if _is_slow_or_cloud_path(a)or AA:
		l=AV.gettempdir()
		try:AB=shutil.disk_usage(l).free
		except OSError:AB=0
		AW=int(H*1.25)+104857600 if H>0 else 536870912
		if _is_slow_or_cloud_path(l):raise RuntimeError('Local temp directory is slow/cloud; refusing direct network download.')
		if AB<AW:raise RuntimeError('Not enough local disk space for local verification; refusing direct network download.')
		k=os.path.join(l,_y);os.makedirs(k,exist_ok=_A);A9=_A
		A.log('Спершу завантажу та перевірю у тимчасову локальну папку, а потім перенесу у папку призначення.',_E)
		AX='увімкнено тільки мережеву папку'if AA else'папка знаходиться у хмарному або мережевому сховищі'
		A.log(f"Режим ({AX}): спершу завантажу та перевірю у тимчасовій папці на SSD, а потім перенесу в папку призначення.",_E)
	m=os.path.join(k,os.path.basename(M))if A9 else M;G=m+'.part';AC=A.state['client_token']or DEFAULT_TOK;AY=A.state[_P];AZ=D.get('download_token')or AC;n=f"{I}{D[AP]}"if D.get(AP)else f"{I}/api/migration/export?_t={int(time.time()*1000)}&job_id={Z}&_download_token={AZ}";from core.network import set_socket_buffer_kb as Aa;Aa(_DOWNLOAD_BUF_KB);_flbl=_archive_fmt(A.state,I).upper();_cm_mb=int(A.state.get('dl_chunk_mb',0)or 0);_cm_b=(_cm_mb*1048576)if(_cm_mb>0 and H>_cm_mb*1048576)else 0;_cm_lbl=f'\u043a\u0443\u0441\u043a\u0430\u043c\u0438 \u043f\u043e {_cm_mb} \u041c\u0411'if A.state.get(_R,_S)=='uk'else f'{_cm_mb} MB chunks';_cm_tag=(f' ({_cm_lbl})'if _cm_b>0 else'');_stage(A,'Завантаження архіву');A.log(f'\u0417\u0430\u0432\u0430\u043d\u0442\u0430\u0436\u0435\u043d\u043d\u044f \u0430\u0440\u0445\u0456\u0432\u0443 {_flbl} \u0437 {C}{_cm_tag}...',_H);Al=time.time();_record_cloud_event(A,S,_M,stage=AQ);o=float(H)if H>0 else _C;N=7;AD=10,15,20,25,25,25;_saved_r=(D.get('sha256')or'').strip().lower();_dl_base=0
	for O in range(1,N+1):
		_ex_sz=os.path.getsize(G)if os.path.exists(G)else 0
		if H>0 and _ex_sz>=H:
			try:os.remove(G)
			except OSError:0
			_ex_sz=0
		p=time.time();P=_B;X='';e=_D
		for Ab in(_A,_B):
			try:
				_cur_ex=os.path.getsize(G)if os.path.exists(G)else 0
				_pre_h=hashlib.sha256()
				if _cur_ex>0:
					with open(G,'rb')as _pf:
						for _ch in iter(lambda:_pf.read(1048576),b''):_pre_h.update(_ch)
				q=A.state.get('_jar')or http.cookiejar.CookieJar();_seed_cookie(q,n,'hg_client',AC);_seed_cookie(q,n,'homegrid_dash_session',AY);AE=[urllib.request.HTTPCookieProcessor(q)]
				if Ab:AE.append(urllib.request.ProxyHandler({}))
				Ac=urllib.request.build_opener(*AE);Y=_cur_ex;e=_pre_h if _cur_ex>0 else hashlib.sha256();_dl_base=Y;_net_t=_C;AG=time.time();AH=p;AI=Y;Q=_D;Af=_DOWNLOAD_BUF_BYTES
				_real_h=H;_etag='';_tot_parts=max(1,(_real_h+_cm_b-1)//_cm_b)if(_cm_b>0 and _real_h>0)else 1
				while _A:
					_hdrs={'User-Agent':BROWSER_UA,'Accept-Encoding':'identity'}
					if Y>0 and _etag:_hdrs['If-Range']=_etag
					if _cm_b>0 and _real_h>0:
						_end_b=min(_real_h-1,Y+_cm_b-1);_hdrs['Range']=f'bytes={Y}-{_end_b}';_cur_part=min(_tot_parts,Y//_cm_b+1)
					elif Y>0:_cur_part=1;_hdrs['Range']=f'bytes={Y}-'
					else:_cur_part=1
					Ad=urllib.request.Request(n,headers=_hdrs)
					with Ac.open(Ad,timeout=300)as AF:
						_st_code=getattr(AF,'status',200)or AF.getcode()or 200
						_new_et=(AF.headers.get('ETag')or'').strip()
						if _new_et:
							if _etag and _new_et!=_etag and Y>0:raise RuntimeError('Server ETag changed mid-download')
							_etag=_new_et
						_cr=(AF.headers.get('Content-Range')or'').strip()
						if _st_code==206:
							_m_cr=re.match(r'^bytes\s+(\d+)-(\d+)/(\d+|\*)$',_cr,re.I)
							if not _m_cr or int(_m_cr.group(1))!=Y:raise RuntimeError(f'Invalid Content-Range: {_cr}')
							if _m_cr.group(3).isdigit():_real_h=int(_m_cr.group(3));o=float(_real_h)
						elif _st_code==200 and(AF.headers.get('Content-Length')or'').strip().isdigit():_real_h=int(AF.headers.get('Content-Length').strip());o=float(_real_h)
						if _cm_b>0 and _real_h>0:
							_tot_parts=max(1,(_real_h+_cm_b-1)//_cm_b);_cur_part=min(_tot_parts,Y//_cm_b+1);_act_end=min(_real_h,Y+_cm_b)
							_plog=(f'\u0427\u0430\u0441\u0442\u0438\u043d\u0430 {_cur_part}/{_tot_parts}: \u0437\u0430\u0432\u0430\u043d\u0442\u0430\u0436\u0435\u043d\u043d\u044f {Y/1048576.:.1f}\u2013{_act_end/1048576.:.1f} \u041c\u0411 \u0456\u0437 {_real_h/1048576.:.1f} \u041c\u0411...'if A.state.get(_R,_S)=='uk'else f'Part {_cur_part}/{_tot_parts}: downloading {Y/1048576.:.1f}-{_act_end/1048576.:.1f} MB of {_real_h/1048576.:.1f} MB...')
							A.log(_plog,_H)
						if Y>0 and _st_code==206:
							_fmode='ab'
							if _cm_b==0:A.log(f'\u0414\u043e\u043a\u0430\u0447\u0443\u0432\u0430\u043d\u043d\u044f \u0437 {Y/1048576.:.1f} \u041c\u0411 (HTTP 206)...',_H)
						elif Y==0 and _st_code==206:_fmode='wb';e=hashlib.sha256()
						else:_fmode='wb';Y=0;_dl_base=0;AI=0;e=hashlib.sha256()
						r=(AF.headers.get('X-Checksum-Sha256')or _saved_r or D.get('sha256')or'').strip().lower();_saved_r=r or _saved_r
						with open(G,_fmode,buffering=1048576)as Ae:
							while _A:
								_rt0=time.perf_counter();f=AF.read(Af);_net_t+=time.perf_counter()-_rt0
								if not f:break
								Ae.write(f);e.update(f);Y+=len(f);g=time.time()
								if g-AG>=.5:
									_uk_d=(A.state.get(_R,_S)=='uk');_p_w='частина'if _uk_d else'part';_a_w='спроба'if _uk_d else'attempt'
									AG=g;AJ=Y/1048576.;Ag=max(.001,g-AH);AK=(Y-AI)/1048576./Ag;Q=AK if Q is _D else .65*AK+.35*Q;A.live_dl_mbs=round(Q,2);A.live_dl_pct=float(min(99,int(Y/o*100)))if o>0 else 50.0;AH=g;AI=Y;AL=f'{Q:.2f} \u041c\u0411/\u0441'if Q>=1. else f'{Q*1024:.0f} \u041a\u0411/\u0441';AM=(f" [{_p_w} {_cur_part}/{_tot_parts}]"if _cm_b>0 else'')+(f" [{_a_w} {O}/{N}]"if O>1 else'')
									if o>0:Ah=min(99,int(Y/o*100));Ai,Aj=(1,99);A.set_progress(Ai+int(Ah*(Aj/1e2)),f"\u0417\u0430\u0432\u0430\u043d\u0442\u0430\u0436\u0435\u043d\u043d\u044f{AM}: {AJ:.1f}/{o/1048576.:.1f} \u041c\u0411 | \u0428\u0432\u0438\u0434\u043a\u0456\u0441\u0442\u044c: {AL}")
									else:A.set_progress(50,f"\u0417\u0430\u0432\u0430\u043d\u0442\u0430\u0436\u0435\u043d\u043d\u044f{AM}: {AJ:.1f} \u041c\u0411 | \u0428\u0432\u0438\u0434\u043a\u0456\u0441\u0442\u044c: {AL}")
					if _cm_b==0 or _st_code!=206 or _real_h<=0 or Y>=_real_h:break
					time.sleep(2.0);AG=AH=time.time();AI=Y
				P=_A;break
			except Exception as Ak:
				X=str(Ak)
				if '416' in X and os.path.exists(G):
					try:os.remove(G)
					except OSError:0
				if '409' in X:
					if os.path.exists(G):
						try:os.remove(G)
						except OSError:0
					X='HTTP 409 Conflict (сервер перезапустився і скинув поточний архів — докачування неможливе)';break
		L=os.path.getsize(G)if os.path.exists(G)else 0;s=L>=int(_real_h*.99)if _real_h>0 else L>=1024;AN=e.hexdigest().lower()if P and e is not _D else''
		if P and s and r and len(r)==64 and AN!=r:
			P=_B;X='SHA-256 не збігається з контрольним хешем сервера'
			if os.path.exists(G):os.remove(G)
		if P and s:
			os.replace(G,m)
			try:
				with open(m,'rb')as _hf:_h4=_hf.read(4)
				if _h4==b'\x28\xb5\x2f\xfd'and M.lower().endswith('.zip'):
					_nb=M[:-4]+'.tar.zst';_ni=1
					while os.path.exists(_nb):_nb=f"{M[:-4]}_{_ni}.tar.zst";_ni+=1
					_nm=os.path.join(os.path.dirname(m),os.path.basename(_nb))
					if _nm!=m:os.replace(m,_nm);m=_nm
					M=_nb;A.log('Сервер повернув архів у форматі TAR.ZST (формат ZIP не підтримується сервером).',_E)
				elif _h4[:2]==b'PK'and M.lower().endswith('.tar.zst'):
					_nb=M[:-8]+'.zip';_ni=1
					while os.path.exists(_nb):_nb=f"{M[:-8]}_{_ni}.zip";_ni+=1
					_nm=os.path.join(os.path.dirname(m),os.path.basename(_nb))
					if _nm!=m:os.replace(m,_nm);m=_nm
					M=_nb
			except OSError:0
			t=max(.05,_net_t if _net_t>.05 else time.time()-p);_dl_got=max(1,L-_dl_base)
			if hasattr(A,_z):A._last_srv_timings[_j]=t
			A.live_dl_pct=100.0;A.live_dl_mbs=round(_dl_got/1048576./max(t,.001),2)
			A.log(f"Архів завантажено: {L/1048576.:.2f} МБ за {round(t,1)} с",_F);_record_cloud_event(A,S,_J,stage=AQ,archive=M,size_mb=L/1048576.,size_bytes=L,duration_sec=t,speed_mbps=_dl_got/1048576./max(t,.001));return m,M,AN
		if P and not s:
			X=f"завантажено лише {L/1048576.:.1f} із {H/1048576.:.1f} МБ (обрив потоку)"
		if '409' in X:
			raise RuntimeError('HTTP_409_REBUILD')
		if O<N:
			AO=AD[min(O-1,len(AD)-1)];A.log(f"Збій завантаження ({X}). Повтор {O+1}/{N} через {AO} с...",_E)
			for i in range(AO,0,-1):A.set_progress(75,f"Очікування мережі: повтор {O+1}/{N} через {i} с...");time.sleep(1.)
		else:raise RuntimeError(f"Помилка завантаження після {N} спроб: {X}")
def _pid_alive(pid):
	try:
		pid=int(pid)
		if pid<=0:return _B
		if os.name=='nt':
			import ctypes as _ct
			h=_ct.windll.kernel32.OpenProcess(0x1000,0,pid)
			if not h:return _B
			try:
				_exit=_ct.c_ulong(0)
				if not _ct.windll.kernel32.GetExitCodeProcess(h,_ct.byref(_exit)):return _A
				return _exit.value==259
			finally:_ct.windll.kernel32.CloseHandle(h)
		os.kill(pid,0);return _A
	except Exception:return _B
def _acquire_dest_lock(dest_dir):
	import tempfile as _tf_l
	os.makedirs(dest_dir,exist_ok=_A);_h_d=hashlib.md5(os.path.normcase(os.path.abspath(dest_dir)).encode('utf-8')).hexdigest()[:12]
	for lp in(os.path.join(dest_dir,'.hgb.lock'),os.path.join(_tf_l.gettempdir(),f'hgb_{_h_d}.lock')):
		if os.path.exists(lp):
			try:
				with open(lp,'r',encoding='utf-8')as lf:info=json.loads(lf.read()or'{}')
				opid=int(info.get('pid',0)or 0);ots=float(info.get('ts',0)or 0)
				if opid and opid!=os.getpid()and _pid_alive(opid)and(time.time()-ots)<14400:
					raise RuntimeError(f'\u0423 \u0446\u044e \u043f\u0430\u043f\u043a\u0443 \u0432\u0436\u0435 \u0432\u0438\u043a\u043e\u043d\u0443\u0454\u0442\u044c\u0441\u044f \u0440\u0435\u0437\u0435\u0440\u0432\u043d\u0435 \u043a\u043e\u043f\u0456\u044e\u0432\u0430\u043d\u043d\u044f (PID {opid}).')
			except RuntimeError:raise
			except Exception:0
			try:os.chmod(lp,0o666);os.remove(lp)
			except OSError:0
		try:
			with open(lp,'w',encoding='utf-8')as lf:json.dump({'pid':os.getpid(),'ts':time.time()},lf)
			return lp
		except PermissionError:continue
	return ''
def _release_dest_lock(lp):
	try:
		if lp and os.path.exists(lp):os.remove(lp)
	except OSError:0
def run_backup_task(engine,raw_url=_D,force_skip=_B,skip_cleanup=_B,auto_quiet=_B):
	AI='record_op_event';AH='all_time_mb';AG='gfs_rotation';AF='local_mirror';AE='archive_sha256_verification';AD='archive_crc32_verification';AC='server_connection_and_preparation';AB='%H:%M:%S';h=auto_quiet;g='success';f='all_time_cnt';A=engine
	with A.lock:
		if A.is_running:return
		A.is_running=_A;A.progress=0;A.live_pack_mbs=_C;A.live_dl_mbs=_C;A.live_pack_pct=_C;A.live_dl_pct=_C
	A.set_pill('Резервне копіювання...','work');F=time.time();i=datetime.now().strftime(AB);from core.cloud import new_operation_id as AJ;C=AJ();B='';D=_C;_dest_lp=_D;A._op_t0=time.monotonic();_stage(A,'Підготовка та підключення');_record_cloud_event(A,C,'started',stage='server_connection',archive_sequence=max(0,int(A.state.get(f,0)))+1)
	try:
		L=bool(A.state.get(_O,_A));R=bool(A.state.get(_T,_B))and bool((A.state.get(_K)or'').strip())
		if not L and not R:raise RuntimeError('\u041d\u0435 \u0443\u0432\u0456\u043c\u043a\u043d\u0435\u043d\u043e \u0436\u043e\u0434\u043d\u043e\u0433\u043e \u0441\u0445\u043e\u0432\u0438\u0449\u0430 (\u041b\u043e\u043a\u0430\u043b\u044c\u043d\u0435 \u0442\u0430 \u041c\u0435\u0440\u0435\u0436\u0435\u0432\u0435 \u0432\u0438\u043c\u043a\u043d\u0435\u043d\u043e).')
		AK=bool(A.state.get(_O,_A));j=A.state[_e]if AK else os.path.expanduser((A.state.get(_K)or'').strip())if L else __import__('tempfile').gettempdir();_dest_lp=_acquire_dest_lock(j);AL=([f"\u041b\u043e\u043a\u0430\u043b\u044c\u043d\u043e: {j}"]if L else[])+([f"\u041c\u0435\u0440\u0435\u0436\u0430: {A.state.get(_K)}"]if R else[]);A.log('\u041f\u0440\u0438\u0437\u043d\u0430\u0447\u0435\u043d\u043d\u044f: '+' | '.join(AL),_H)
		if L and R:A.log('Режим 2 сховищ: 1) завантаження локально → 2) копіювання у мережу.',_H)
		try:
			_now_p=time.time();_rm_p=0
			for _fn_p in(os.listdir(j)if j and os.path.isdir(j)else()):
				if _fn_p.lower().endswith('.part'):
					_fp_p=os.path.join(j,_fn_p)
					if os.path.isfile(_fp_p)and(_now_p-os.path.getmtime(_fp_p))>86400:os.remove(_fp_p);_rm_p+=1
			if _rm_p:A.log(f"Очищено застарілих недокачаних файлів (.part): {_rm_p}",_H)
		except Exception:0
		AM=time.time();_record_cloud_event(A,C,_M,stage=AC);k,AN,AO=_backup_stage1_prepare(A,raw_url,force_skip);_record_cloud_event(A,C,_J,stage=AC,duration_sec=time.time()-AM,result=g);AP=time.time();_record_cloud_event(A,C,'milestone',stage='server_job_ready')
		for _rb409 in range(3):
			try:AQ,H,l=_download_backup_zip(A,k,AN,AO,j,C);break
			except RuntimeError as _e409:
				if 'HTTP_409_REBUILD' not in str(_e409):raise
				if _rb409>=2:raise RuntimeError(f'\u0421\u0435\u0440\u0432\u0435\u0440 {AN} \u043f\u0435\u0440\u0435\u0437\u0430\u043f\u0443\u0441\u0442\u0438\u0432\u0441\u044f \u0456 \u0441\u043a\u0438\u043d\u0443\u0432 \u0430\u0440\u0445\u0456\u0432 3 \u0440\u0430\u0437\u0438 \u043f\u0456\u0434\u0440\u044f\u0434 (HTTP 409).')
				A.log(f'\u0421\u0435\u0440\u0432\u0435\u0440 {AN} \u043f\u0435\u0440\u0435\u0437\u0430\u043f\u0443\u0441\u0442\u0438\u0432\u0441\u044f \u0442\u0430 \u0441\u043a\u0438\u043d\u0443\u0432 \u0430\u0440\u0445\u0456\u0432 (HTTP 409). \u041f\u0435\u0440\u0435\u0437\u0430\u043f\u0443\u0441\u043a \u0437\u0431\u0456\u0440\u043a\u0438 ({_rb409+1}/2)...',_E)
				k,AN,AO=_backup_stage1_prepare(A,raw_url,_A);AP=time.time()
		_stage(A,'Перевірка цілісності (CRC32 + SHA-256)')
		B=AQ;S=time.time();M=os.path.getsize(B);D=M/1048576.;_record_cloud_event(A,C,_M,stage=AD,archive=B);_record_cloud_event(A,C,_M,stage=AE,archive=B);m,AR=(1,97);_mv_elapsed=_C;A.set_progress(m,f"Перевірка CRC32 + SHA-256: 0.0 / {D:.1f} МБ");AS=0;n=time.time()
		_vbuf=65536
		with open(B,'rb',buffering=_vbuf)as AT:
			_m4b=AT.read(4);AT.seek(0)
			K=_HashingReader(AT)
			if _m4b==b'\x28\xb5\x2f\xfd'or B.lower().endswith('.tar.zst'):
				G=1
				try:
					import zstandard as _zst,tarfile as _tf
					_fc=0
					with _zst.ZstdDecompressor().stream_reader(K)as _zr,_tf.open(fileobj=_zr,mode='r|')as _tar:
						for _tm in _tar:
							if _tm.isfile():
								_fc+=1;_fo=_tar.extractfile(_tm)
								if _fo:
									while _fo.read(_vbuf):0
					if _fc<1:raise RuntimeError('TAR.ZST-????? ????????!')
					G=_fc
				except ImportError:
					while K.read(_vbuf):0
				except Exception as _ze:
					try:
						if os.path.exists(B):os.remove(B)
					except OSError:0
					raise RuntimeError(f"?????????? ????? TAR.ZST (????????): {_ze}")
				s=time.time();K.finalize_tail(_vbuf)
			else:
				with zipfile.ZipFile(K,'r')as o:
					p=o.infolist();G=len(p)
					if G<1:os.remove(B);raise RuntimeError('ZIP-архів порожній!')
					for T in p:
						U=0
						with o.open(T,'r')as AU:
							for q in iter(lambda:AU.read(_vbuf),b''):
								U=zlib.crc32(q,U);AS+=len(q);r=time.time()
								if r-n>=.5:n=r;AV=m+int(min(1.,K.hashed_pos/max(1,M))*AR);A.set_progress(AV,f"Перевірка CRC32 + SHA-256: {K.hashed_pos/1048576.:.1f} / {D:.1f} МБ")
						if U&4294967295!=T.CRC:os.remove(B);raise RuntimeError(f"Пошкоджений файл в архіві: {T.filename}")
				s=time.time();K.finalize_tail(_vbuf)
		t=time.time();u=max(.001,s-S);v=max(.001,t-s);w=round(max(.1,u),1);x=round(max(.1,v),1);AW=round(max(.1,t-S),1);_record_cloud_event(A,C,_J,stage=AD,archive=B,duration_sec=u,files_count=G);y=K.hasher.hexdigest().lower()
		if l and y!=l:os.remove(B);raise RuntimeError('Помилка запису на диск: SHA-256 файлу на носії не збігається зі завантаженим потоком!')
		AX=y.upper();E=B+_W
		with open(E,'w',encoding='utf-8')as AY:AY.write(f"{AX.lower()}  {os.path.basename(H)}\n")
		if os.path.normcase(os.path.realpath(B))!=os.path.normcase(os.path.realpath(H)):
			_stage(A,'Перенесення у папку призначення');A.set_progress(99,'Перенесення перевіреного архіву у папку призначення...');os.makedirs(os.path.dirname(H),exist_ok=_A);z=H+_W;_mv_buf=_copy_buf_bytes(A.state,True);_mv_t=time.time();_move_to_dest(B,H,_mv_buf);_mv_elapsed=max(.1,time.time()-_mv_t);A.log(f"Перенесено у папку призначення за {_mv_elapsed:.1f} с (буфер {_mv_buf//1024} КБ)",_H)
			if os.path.exists(E):shutil.move(E,z)
			B=H;E=z;A.log(f"Архів та .sha256 перенесено у папку призначення: {os.path.dirname(B)}",_F)
		A.log(f"Цілісність перевірено в 1 прохід ({G} файлів) за {AW} с. Збережено {os.path.basename(E)}",_F);_record_cloud_event(A,C,_J,stage=AE,archive=B,size_mb=D,duration_sec=v,files_count=G,size_bytes=M);V=bool(A.state.get(_r,_B))and bool((A.state.get(_s)or'').strip());W=_C
		mirror_ok=_A;net_ok=_A;net_err=''
		if V:_stage(A,'Дзеркальна копія');AZ=time.time();_record_cloud_event(A,C,_M,stage=AF,archive=B);mirror_ok=bool(_copy_to_mirror(A,B,E));A0=max(.001,time.time()-AZ);W=round(max(.1,A0),1);_record_cloud_event(A,C,_J,stage=AF,archive=B,duration_sec=A0,result=g if mirror_ok else'failed')
		A1=bool(R);Aa=time.time()
		if A1:
			_stage(A,'Копіювання у мережу')
			net_ok,net_err=_copy_to_network(A,B,E)
			if not net_ok and not L:
				raise RuntimeError(f'\u041c\u0435\u0440\u0435\u0436\u0435\u0432\u0443 \u043a\u043e\u043f\u0456\u044e \u043d\u0435 \u0437\u0430\u043f\u0438\u0441\u0430\u043d\u043e ({net_err}). \u041f\u0435\u0440\u0435\u0432\u0456\u0440\u0435\u043d\u0438\u0439 \u0430\u0440\u0445\u0456\u0432 \u0437\u0431\u0435\u0440\u0435\u0436\u0435\u043d\u043e \u0443: {B}')
		Ab=round(max(.1,time.time()-Aa),1)if A1 else _C
		with A.lock:
			if hasattr(A,'_dest_stats'):A._dest_stats[_m]=_D
		if hasattr(A,'request_dest_stats_refresh'):A.request_dest_stats_refresh()
		if not bool(A.state.get(_O,_A)) and net_ok:
			for X in(B,E):
				try:
					if X and os.path.exists(X):os.remove(X)
				except OSError:0
			A.log('\u0422\u0438\u043c\u0447\u0430\u0441\u043e\u0432\u0438\u0439 \u043b\u043e\u043a\u0430\u043b\u044c\u043d\u0438\u0439 \u0430\u0440\u0445\u0456\u0432 \u0432\u0438\u0434\u0430\u043b\u0435\u043d\u043e (\u043b\u043e\u043a\u0430\u043b\u044c\u043d\u0435 \u0441\u0445\u043e\u0432\u0438\u0449\u0435 \u0432\u0438\u043c\u043a\u043d\u0435\u043d\u043e).',_H)
		if A.state[_Z]:commit_state(A.state);A.log('Налаштування та ключі захищено збережено.',_F)
		_stage(A,'Ротація архівів')
		from core.gfs import apply_gfs_cleanup as Ac,compute_gfs_plan as Ad;A.set_progress(98,'\u0420\u043e\u0442\u0430\u0446\u0456\u044f \u0430\u0440\u0445\u0456\u0432\u0456\u0432 \u0437\u0430 \u043e\u0431\u0440\u0430\u043d\u043e\u044e \u0441\u0442\u0440\u0430\u0442\u0435\u0433\u0456\u0454\u044e...');Ae=time.time();_record_cloud_event(A,C,_M,stage=AG,archive=B);Y,Y,A2=Ad(A.state);A3=len(A2);A4=_B
		_size_ok=_check_archive_size(A,B,os.path.getsize(B))if B and os.path.exists(B)else _A
		if _size_ok and not skip_cleanup and not NO_CLEAN and(h or bool(A.state.get('silent_cleanup',_B))):Af,Y,Y=Ac(A,skip_prompt=_A,sync_cloud=_B);A4=Af==len(A2)
		_record_cloud_event(A,C,_J,stage=AG,archive=B,duration_sec=time.time()-Ae);_stage(A,'Синхронізація pCloud');Ag=time.time()
		def Ah(cpct,cinfo):B=73+int((cpct or 0)/1e2*26);A.set_progress(min(99,B),f"pCloud: {cinfo}")
		Ai=_sync_cloud_backups(A,prune=A4,progress_cb=Ah);_record_cloud_event(A,C,_J,stage='cloud_archive_sync',archive=B,duration_sec=time.time()-Ag,result=g if Ai else'disabled'if not A.state.get(_N)else'failed');N=time.time();A5=datetime.now().strftime(AB);I=getattr(A,_z,{});Aj=I.get(_j,AP);O=round(max(.1,I.get(_j,S-Aj)),1);Z=round(I.get(_h,_C),1);adb=round(I.get('db',_C),1);a=round(I.get(_x,_C),1);ah=round(I.get('history',_C),1);b=round(I.get(_i,_C),1);c=round(I.get(_b,_C),1);d=round(I.get(_c,_C),1);P=round(max(.1,N-F),1);A6=round(adb+Z+a+ah+c+b+d,1);e=round(D/max(.1,O),1);_rmb=float(I.get('raw_mb')or 0)or D;_pk_t=float(I.get(_i)or 0)or A6;_sspd=round(_rmb/max(.1,_pk_t),1)if _pk_t>0 else _C;A.live_pack_mbs=_sspd;A.live_dl_mbs=e;Q=os.path.basename(B);_part_ok=((A1 and not net_ok)or(V and not mirror_ok));_fpill=(f'\u0427\u0410\u0421\u0422\u041a\u041e\u0412\u041e | {D:.1f} \u041c\u0411'if _part_ok else f'\u0413\u041e\u0422\u041e\u0412\u041e | {D:.1f} \u041c\u0411');_fpt=(_E if _part_ok else _F);A.set_progress(100,f'\u0413\u043e\u0442\u043e\u0432\u043e! \u0410\u0440\u0445\u0456\u0432 \u0437\u0431\u0435\u0440\u0435\u0436\u0435\u043d\u043e ({D:.2f} \u041c\u0411)');A.set_pill(_fpill,_fpt);Ak=format_duration(P,A.state.get(_R,_S)).partition(' (').__getitem__(0);A.log((f'\u0427\u0410\u0421\u0422\u041a\u041e\u0412\u0418\u0419 \u0423\u0421\u041f\u0406\u0425: \u043b\u043e\u043a\u0430\u043b\u044c\u043d\u0443 \u043a\u043e\u043f\u0456\u044e \u0437\u0431\u0435\u0440\u0435\u0436\u0435\u043d\u043e \u0443 {B}, \u0430\u043b\u0435 \u0432\u0438\u043d\u0438\u043a\u043b\u0430 \u043f\u043e\u043c\u0438\u043b\u043a\u0430 \u0434\u043e\u0434\u0430\u0442\u043a\u043e\u0432\u043e\u0433\u043e \u0441\u0445\u043e\u0432\u0438\u0449\u0430.'if _part_ok else f'\u0423\u0421\u041f\u0406\u0425! \u0420\u0435\u0437\u0435\u0440\u0432\u043d\u0435 \u043a\u043e\u043f\u0456\u044e\u0432\u0430\u043d\u043d\u044f \u0437\u0430\u0432\u0435\u0440\u0448\u0435\u043d\u043e \u0437\u0430 {Ak} ({i} \u2192 {A5}).'),_fpt);A7=get_fast_sysinfo();ni=detect_network_adapter(k);ni_s=f" | {ni['scope']} {ni['label']} ({ni['desc'] or ni['name']})"if ni.get('label')else'';A8=f"v{SCRIPT_VER} | {A7}{ni_s} | download {e} MB/s ({O} s) | server {A6} s | total {P} s | files {G}";A.log(f"[SUMMARY] {A8}",_H);from core.i18n import tr as Al;Am=A.state.get(_R,_S);_desktop_notify(_n,Al(f"Резервну копію створено: {Q} ({D:.1f} МБ)",Am))
		if D>=A._stats_threshold_mb():A.state[f]=max(int(A.state.get(f,0)),0)+1;A.state[AH]=round(max(float(A.state.get(AH,_C)),_C)+D,1)
		commit_state(A.state)
		if hasattr(A,AI):A.record_op_event('Успішно',Q,round(D,1),dur_sec=P,started_at=F,finished_at=N)
		_copy_to_network_sec=max(_mv_elapsed if _is_slow_or_cloud_path(os.path.dirname(H))else _C,Ab if A1 else _C);_record_cloud_event(A,C,g,archive=Q,size_mb=D,size_bytes=M,files_count=G,duration_sec=N-F,speed_mbps=D/max(N-F,.001),download_speed_mbps=e,download_duration_sec=O,server_duration_sec=A6,srv_speed_mbps=_sspd,srv_raw_mb=_rmb,server_preparing_sec=Z,server_copying_sec=a,server_processing_sec=c,server_packing_sec=b,server_checking_sec=d,crc_duration_sec=w,sha256_duration_sec=x,mirror_enabled=V,mirror_duration_sec=W,copy_to_network_sec=_copy_to_network_sec,verify_sec=AW,copy_buf_kb=_copy_buf_bytes(A.state,_A)//1024,total_sec=P,archive_format='tar.zst'if B.lower().endswith('.tar.zst')else'zip',result='ok',gfs_removed_count=A3,system_info=A7,net_scope=ni.get('scope',''),srv_host=(ni.get('srv_host') or urlparse(k).netloc or ''),os_bit=('32-bit' if _IS_32BIT else '64-bit'),buf_kb=_DOWNLOAD_BUF_KB,srv_conn_est=ni.get('srv_conn_est',''),net_adapter_name=ni.get('desc')or ni.get('name',''),net_adapter_type=ni.get('type',''),net_link_mbps=ni.get('link_mbps',0),net_adapter_label=ni.get('label',''),summary=A8);append_archive_created(A.state,B,download_speed_mbps=e,dl_sec=O,buf_kb=_DOWNLOAD_BUF_KB,verify_sec=AW,copy_to_network_sec=_copy_to_network_sec,total_sec=P,copy_buf_kb=_copy_buf_bytes(A.state,_A)//1024);_sync_cloud_reports(A)
		if not SILENT_MODE and not h:An,Ao,Ap=A.get_storage_stats();Aq={'file':Q,'srv':k,'size_mb':round(D,2),'files_cnt':G,'ts_start':i,'ts_end':A5,'total_sec':P,'srv_db_sec':adb,'srv_prep_sec':Z,'srv_copy_sec':a,'srv_hist_sec':ah,'srv_proc_sec':c,'srv_pack_sec':b,'srv_chk_sec':d,'dl_sec':O,'buf_kb':_DOWNLOAD_BUF_KB,'spd_mbs':e,'srv_spd_mbs':_sspd,'srv_raw_mb':_rmb,'crc_sec':w,'sha_sec':x,'mir_active':V,'mir_sec':W,'net_active':A1,'net_sec':Ab,'z_cnt':An,'z_mb':Ao,'free_gb':Ap,'old_cnt':A3,'net_scope':ni.get('scope',''),'srv_conn_est':ni.get('srv_conn_est',''),'net_adapter_type':ni.get('type',''),'net_link_mbps':ni.get('link_mbps',0),'net_adapter_label':ni.get('label',''),'net_adapter_name':ni.get('desc')or ni.get('name',''),'srv_lan_transport':getattr(A,'server_lan_transport',''),'srv_lan_interface':getattr(A,'server_lan_interface',''),'srv_net_label':getattr(A,'server_net_label','')};A.ask_modal('backup_report','Звіт про резервне копіювання',json.dumps(Aq,ensure_ascii=_B))
	except Exception as J:
		A.exit_code=1;A.log(f"ПОМИЛКА: {J}",_I);from core.i18n import tr as Ar;_desktop_notify(Ar('HomeGrid Backup: помилка',A.state.get(_R,_S)),str(J)[:200]);A.set_pill('\u041f\u043e\u043c\u0438\u043b\u043a\u0430 \u0440\u0435\u0437\u0435\u0440\u0432\u043d\u043e\u0433\u043e \u043a\u043e\u043f\u0456\u044e\u0432\u0430\u043d\u043d\u044f',_I)
		if hasattr(A,AI):A9=time.time();A.record_op_event('Помилка',str(J),_C,dur_sec=round(A9-F,1),started_at=F,finished_at=A9)
		_record_cloud_event(A,C,_X,archive=B,size_mb=D,duration_sec=time.time()-F,result=_X,error_type=type(J).__name__);_sync_cloud_reports(A);A.set_progress(0,f"Помилка: {J}")
		if not SILENT_MODE:A.ask_modal('alert','Помилка резервного копіювання',str(J))
	finally:
		_stage_end(A)
		_release_dest_lock(_dest_lp)
		if hasattr(A,'flush_logs'):A.flush_logs()
		try:
			import tempfile as As;AA=os.path.join(As.gettempdir(),_y)
			if os.path.isdir(AA):shutil.rmtree(AA,ignore_errors=_A)
		except Exception:0
		with A.lock:A.is_running=_B;A.indeterminate=_B
