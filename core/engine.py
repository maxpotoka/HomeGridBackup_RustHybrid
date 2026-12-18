# patch-id: chart-day-agg-and-single-inst-notice-4.41.55
# [ФАЙЛ: core/engine.py (v2.18 | 07.12.2026 03:49)]
# patch-id: audit-items-1-2-3-5-4.41.47-p1b
# [ФАЙЛ: core/engine.py (v2.18 | 07.12.2026 03:32)]
# patch-id: next-items-bg-disk-partial-gfs-4.41.46-p1
# [ФАЙЛ: core/engine.py (v2.17 | 07.12.2026 03:24)]
# patch-id: backup-size-series-days-filter-4.16
# patch-id: chart-journal-only-4.05
# patch-id: fix-net-drive-status-and-build-retry-2.78
# [ФАЙЛ: core/engine.py (v2.16 | 29.11.2026 12:00) — ЯДРО ДВИЖКА BACKUPENGINE]
_b='.sha256'
_a='_dest_stats_started'
_Z='pcloud'
_Y='size_mb'
_X='detail'
_W='%d.%m.%Y %H:%M'
_V='mtime'
_U='path'
_T='size'
_S='network'
_R='mirror'
_Q='Успішно'
_P=('.zip','.tar.zst')
_O='ts'
_N='warn'
_M='info'
_L='status'
_K='idle'
_J='dur_sec'
_I='op_history'
_H='en'
_G='ok'
_F='backup_dir'
_E='lang'
_D=True
_C=.0
_B=False
_A=None
import atexit,getpass,os,re,shutil,threading,time
from datetime import datetime
from core.config import BUILD_DATE,CLI_MODE,HIDDEN_MODE,IS_WSL,NO_CLEAN,SCRIPT_VER,SILENT_MODE,WSL_DISTRO,get_fast_sysinfo,get_log_mirror_dir,get_logs_dir,load_state,write_file_log
from core.i18n import tr
_CON_TR_MAP=('Обробка на сервері','Processing on server'),('Систему запущено','System started'),('сховище:','storage:'),('Каталог:','Dir:'),('Перевірку сайту/порту пропущено для','Host/port check skipped for'),('Сервер HGM онлайн','HGM server online'),('Активну сесію підтверджено.','Active session confirmed.'),('Збережена сесія застаріла. Повторний вхід...','Saved session expired. Re-login...'),('Авторизація успішна!','Authorization successful!'),('Авторизацію підтверджено сервером!','Authorization confirmed by server!'),('Збірка архіву на сервері','Building archive on server'),('Етап сервера','Server stage'),('Копіювання бази та файлів','Copying database and files'),('Перевірка файлів','Checking files'),('Стиснення ZIP-архіву','Packing ZIP archive'),('Підготовка на сервері','Preparing on server'),('Архів готовий','Archive ready'),('Завантаження ZIP-архіву з','Downloading ZIP archive from'),('Архів завантажено:','Archive downloaded:'),('Цілісність перевірено','Integrity verified'),('файлів','files'),('файл(ів)','file(s)'),('Збережено','Saved'),('Дзеркальну копію збережено у:','Mirror copy saved to:'),('Попередження: не вдалося скопіювати у дзеркальну папку','Warning: failed to copy to mirror dir'),('Налаштування та ключі захищено збережено.','Settings and keys securely saved.'),('Режим збереження: очищення застарілих архівів пропущено.','Keep mode: old archive cleanup skipped.'),('Переміщено у Кошик:','Moved to Recycle Bin:'),('Видалено з диска назавжди:','Deleted permanently:'),('Очищення застарілих архівів пропущено.','Old archive cleanup skipped.'),('УСПІХ! Резервне копіювання завершено за','SUCCESS! Backup completed in'),('ПОМИЛКА:','ERROR:'),('Адресу не вказано. Запуск автопошуку в LAN...','Address empty. Starting LAN auto-scan...'),('Сканування підмереж:','Scanning subnets:'),('Активні мережеві адаптери LAN не знайдено!','No active LAN network adapters found!'),('Автоматично обрано сервер:','Auto-selected server:'),('Сервер скинув завдання. Повторний запуск збірки...','Server reset job. Restarting build...'),('Збій завантаження','Download failed'),('завантажено лише','downloaded only'),('обрив потоку','stream interrupted'),('Повтор','Retry'),('через','in'),('ICMP Ping до','ICMP Ping to'),("без відповіді, перевірка з'єднання",'no reply, checking connection')
_CON_TR_SORTED=sorted(_CON_TR_MAP,key=lambda x:len(x),reverse=_D)
def _to_con_en(txt):
	A=str(txt)
	for(B,C)in _CON_TR_SORTED:A=A.replace(B,C)
	A=re.sub('\\bМБ/с\\b','MB/s',A);A=re.sub('\\bКБ/с\\b','KB/s',A);A=re.sub('\\bМБ\\b','MB',A);A=re.sub('\\bмс\\b','ms',A);A=re.sub('(\\d+)\\s*хв\\s*([\\d.]+)\\s*с','\\1m \\2s',A);A=re.sub('(?<=\\d)\\s*с(?=\\b|\\)|\\.)',' s',A);A=re.sub('\\bза\\s+(?=\\d)','in ',A);A=re.sub('\\bіз\\s+(?=\\d)','of ',A);return A
class BackupEngine:
	def __init__(A):
		A.state=load_state();A.lock=threading.Lock();A.cloud_sync_worker_lock=threading.Lock();A._stage_name='';A._stage_t0=time.monotonic();A._stage_wall=time.time();A._op_t0=A._stage_t0;A.is_running=_B;A.show_hw_notice=bool(A.state.get('hw_auto_notice'));A.progress=0;A.indeterminate=_B;A.sys_summary=get_fast_sysinfo();A.stage=tr('Готовий до резервного копіювання',A.state.get(_E,_H));A.pill_text=f"v{SCRIPT_VER} | {BUILD_DATE}";A.pill_type=_K;A.op_history=list(A.state.get(_I)or[]);A._chart_rev=0;A.diag_net='Не перевірено';A.diag_ping='— мс';A.logs=[];A._file_log_buf=[];A._file_log_last_flush=time.monotonic();atexit.register(A.flush_logs);A.modal=_A;A.modal_event=threading.Event();A.modal_result=_A;A.exit_code=0;A.tray_icon=_A;A.tray_spin_idx=0;A.app_ref=_A;A._last_cli_print=_C;A._cli_inline_active=_B;A._storage_stats_cache=_A;A._storage_stats_cache_time=_C;A._storage_stats_cache_dir=_A;A._last_backup_cache=_A;A._last_backup_cache_time=_C;A._last_backup_cache_dir=_A;A._archive_snapshot_cache=_A;A._archive_snapshot_cache_time=_C;A._archive_snapshot_cache_dir=_A;A._dest_stats={'loc':_A,_R:_A,_S:_A,_Z:_A};A._dest_stats_event=threading.Event();A._dest_stats_started=_B;A._log_idx_path=_A;A._log_idx_pos=0;A._log_idx_rows=[];A._log_idx_seen=set();os.makedirs(A.state[_F],exist_ok=_D);B='HIDDEN'if HIDDEN_MODE else'SILENT'if SILENT_MODE else'CLI'if CLI_MODE else'APP';C='Keyring'if A.state.get('storage_backend', 'env')=='keyring'else'.env';A.log(f"Систему запущено (v{SCRIPT_VER} від {BUILD_DATE}, {B}, сховище: {C}). Каталог: {A.state[_F]}",_M)
		if A.state.get('_backup_dir_cfg'):A.log(f"Папка архівів недоступна ({A.state['_backup_dir_cfg']}). Тимчасово використовується домашня папка: {A.state[_F]}",_N)
		if A.state.pop('_android_storage_fallback',_B):A.log(f"Папка резервних копій недоступна; використовується внутрішнє сховище Android: {A.state[_F]}",_N)
		A.log(f"ОС та залізо: {A.sys_summary}",_M);from core.config import AUTO_CLI_FALLBACK as D
		if D:A.log('Графічний сервер (DISPLAY/WSLg) недоступний — автоматично увімкнено консольний режим (--cli).',_N)
		if IS_WSL:
			E=WSL_DISTRO or'Linux';A.log(f"Робота в WSL (дистрибутив: {E}), режим: {B}",_M)
			if os.path.abspath(A.state[_F]).startswith('/mnt/'):A.log('Папка архівів на диску Windows (/mnt/): права POSIX не застосовуються, швидкість I/O нижча.',_N)
	def flush_logs(A):
		with A.lock:
			if not A._file_log_buf:return
			B=list(A._file_log_buf);A._file_log_buf.clear();A._file_log_last_flush=time.monotonic()
		try:
			C=get_logs_dir(A.state);D=get_log_mirror_dir(A.state)
			for E in B:write_file_log(E,C,D)
		except Exception:0
	def _stage_suffix(A):
		name=getattr(A,'_stage_name','')
		if not name:return''
		t0=float(getattr(A,'_stage_t0',0)or 0);op0=float(getattr(A,'_op_t0',0)or 0)
		if not t0:return''
		now=time.monotonic();el=max(_C,now-t0);tot=max(_C,now-op0)if op0>0 else el
		en=str(A.state.get(_E,_H))=='en';lb='stage'if en else'етап';u='s'if en else'с';tl='total'if en else'всього'
		return f" [{lb}: {name}, +{el:.1f} {u}; {tl}: +{tot:.1f} {u}]"
	def _flush_log_line(A,line):
		with A.lock:
			B=list(A._file_log_buf);A._file_log_buf.clear();A._file_log_last_flush=time.monotonic()
		if line:B.append(line)
		if B:
			try:write_file_log(chr(10).join(B),get_logs_dir(A.state),get_log_mirror_dir(A.state))
			except Exception:0
	def _stage_file_line(A,tag,name,elapsed):
		en=str(A.state.get(_E,_H))=='en';lb='stage'if en else'етап';u='s'if en else'с';tl='total'if en else'всього';sl='start'if en else'старт'
		op0=float(getattr(A,'_op_t0',0)or 0);tot=max(_C,time.monotonic()-op0)if op0>0 else elapsed
		wall=getattr(A,'_stage_wall',0)or 0
		try:st=datetime.fromtimestamp(wall).strftime('%H:%M:%S')
		except Exception:st='--:--:--'
		pr=int(max(0,min(100,int(getattr(A,'progress',0)or 0))))
		return f"[{tag}] {lb}: {name or '-'} | +{elapsed:.1f} {u} | {tl}: +{tot:.1f} {u} | {sl}: {st} | {pr}%"
	def begin_stage(A,name):
		nm=str(name or'')
		if not nm:return
		now=time.monotonic()
		with A.lock:
			A._stage_name=nm;A._stage_t0=now;A._stage_wall=time.time()
			if not getattr(A,'_op_t0',0):A._op_t0=now
	def end_stage(A):
		with A.lock:
			name=getattr(A,'_stage_name','');t0=float(getattr(A,'_stage_t0',0)or 0)
		if name and t0:
			try:A._flush_log_line(A._stage_file_line('STAGE-END',name,max(_C,time.monotonic()-t0)))
			except Exception:0
		with A.lock:A._stage_name='';A._stage_t0=time.monotonic()
	def log(A,msg,level=_M):
		C=level;B=msg;B=tr(B,A.state.get(_E,_H));E=datetime.now().strftime('%H:%M:%S')
		if C in('err',_N):
			try:B+=A._stage_suffix()
			except Exception:0
		G=f"[{C.upper()}] {B}";H=C in('err',_N,_G);D=_A
		with A.lock:
			A._file_log_buf.append(G);F=time.monotonic()
			if H or len(A._file_log_buf)>=20 or F-A._file_log_last_flush>=4.:D=chr(10).join(A._file_log_buf);A._file_log_buf.clear();A._file_log_last_flush=F
		if D:
			try:write_file_log(D,get_logs_dir(A.state),get_log_mirror_dir(A.state))
			except Exception:0
		if CLI_MODE or SILENT_MODE and not HIDDEN_MODE:from console.terminal import _finish_cli_inline as I,_safe_con_write as J;I(A);K=max(0,min(100,int(A.progress)));J(f"[{E}] ({K:3d}%) {_to_con_en(B)}\n")
		with A.lock:
			A.logs.append({_O:E,'msg':B,'level':C})
			if len(A.logs)>400:A.logs=A.logs[-400:]
	def set_progress(A,pct,stage_text=_A):
		C=stage_text
		with A.lock:
			B=_B
			if pct is _A:
				if not A.indeterminate:A.indeterminate=_D;B=_D
			else:
				D=max(0,min(100,int(pct)))
				if A.indeterminate or D!=A.progress:B=_D
				A.indeterminate=_B;A.progress=D
			if C is not _A:
				E=tr(C,A.state.get(_E,_H))
				if E!=A.stage:B=_D;A.stage=E
		if B and not HIDDEN_MODE and(CLI_MODE or SILENT_MODE):from console.terminal import _print_cli_line as F;F(A)
	def set_pill(A,text,state_type=_K):
		B=state_type
		with A.lock:
			C=tr(text,A.state.get(_E,_H))
			if C!=A.pill_text or B!=A.pill_type:A.pill_text=C;A.pill_type=B
	def ask_modal(A,mtype,title,text,default_val=''):
		F='confirm';D=text;C=mtype;B=title;E=A.state.get(_E,_H);B,D=tr(B,E),tr(D,E)
		if SILENT_MODE:return not NO_CLEAN if C==F else''
		if CLI_MODE:
			from console.terminal import _finish_cli_inline as G;G(A)
			if C=='pin':return getpass.getpass(f"[{B}] Enter PIN: ").strip()
			elif C==F:H=input(f"[{B}] Confirm? [y/N]: ").strip().lower();return H in('y','yes','так','д')
			return''
		A.modal_event.clear();A.modal_result=_A
		with A.lock:A.modal={'id':int(time.time()*1000),'type':C,'title':B,'text':D,'default':default_val}
		A.modal_event.wait();return A.modal_result
	def submit_modal(A,val):
		with A.lock:A.modal=_A
		A.modal_result=val;A.modal_event.set()
	def start_dest_stats_worker(A):
		if getattr(A,_a,_B):A._dest_stats_event.set();return
		A._dest_stats_started=_D;threading.Thread(target=A._dest_stats_loop,name='dest-stats-worker',daemon=_D).start()
	def request_dest_stats_refresh(A):
		if not getattr(A,_a,_B):A.start_dest_stats_worker()
		else:A._dest_stats_event.set()
	def _scan_dir_brief(K,raw_path,prev_res=_A):
		E='free_gb';A=prev_res;B=os.path.expanduser((raw_path or'').strip())
		if not B:return{_G:_B}
		try:
			if not os.path.isdir(B):
				if isinstance(A,dict)and A.get(_G):return dict(A,stale=_D)
				return{_G:_B}
			F,G=0,0
			with os.scandir(B)as H:
				for C in H:
					if not C.name.startswith('.')and C.name.lower().endswith(_P)and C.is_file(follow_symlinks=_B):F+=1;G+=C.stat(follow_symlinks=_B).st_size
			D=-1.
			try:I,I,J=shutil.disk_usage(B);D=round(J/1073741824.,1)
			except Exception:
				if isinstance(A,dict)and A.get(E,-1)>=0:D=A[E]
		except Exception:
			if isinstance(A,dict)and A.get(_G):return dict(A,stale=_D)
			return{_G:_B}
		return{_G:_D,'count':F,'mb':round(G/1048576.,1),E:D}
	def _dest_stats_loop(A):
		F='net_dir';E='mirror_dir'
		while _D:
			A._dest_stats_event.clear();B=A.state
			with A.lock:D=dict(getattr(A,'_dest_stats',{})or{})
			L_st=A._scan_dir_brief(B.get(_F),D.get('loc'))if(B.get(_F)or'').strip()else _A;G=A._scan_dir_brief(B.get(E),D.get(_R))if B.get('mirror_enabled')and(B.get(E)or'').strip()else _A;H=A._scan_dir_brief(B.get(F),D.get(_S))if B.get('net_enabled')and(B.get(F)or'').strip()else _A;C=_A
			if B.get('cloud_enabled'):
				try:from core.cloud import get_cloud_dest_stats as I;C=I(B)
				except Exception:C={_G:_B}
			with A.lock:A._dest_stats={'loc':L_st,_R:G,_S:H,_Z:C}
			A._dest_stats_event.wait(15e1)
	def _stats_threshold_mb(A):
		sizes=sorted(it[_T]for it in A.get_archive_snapshot()[:3]if it.get(_T,0)>0)
		median_mb=(sizes[len(sizes)//2]/1048576.0)if len(sizes)>=3 else 0.0
		return max(float(A.state.get('stats_min_archive_mb',0)or 0),median_mb*float(A.state.get('stats_min_ratio',0)or 0))
	def get_storage_stats(A,force=_B):
		B=A.state[_F];C=time.time();G=not force and A._storage_stats_cache is not _A and A._storage_stats_cache_dir==B and C-A._storage_stats_cache_time<12.
		if G:return A._storage_stats_cache
		D=A.get_archive_snapshot(force=_D);H=round(sum(A[_T]for A in D)/1048576.,1)
		with A.lock:_ld=dict((getattr(A,'_dest_stats',{})or{}).get('loc')or{})
		if _ld.get(_G)and _ld.get('free_gb',-1)>=0:E=_ld['free_gb']
		else:
			A.request_dest_stats_refresh()
			try:I,I,J=shutil.disk_usage(B);E=round(J/1073741824.,1)
			except Exception:E=-1.
		F=len(D),H,E;A._storage_stats_cache=F;A._storage_stats_cache_time=C;A._storage_stats_cache_dir=B;return F
	def get_archive_snapshot(A,force=_B):
		C=A.state[_F];E=time.time();G=not force and A._archive_snapshot_cache is not _A and A._archive_snapshot_cache_dir==C and E-A._archive_snapshot_cache_time<12.
		if G:return A._archive_snapshot_cache
		os.makedirs(C,exist_ok=_D);D=[]
		try:
			with os.scandir(C)as H:
				for B in H:
					if B.name.startswith('.')or not B.name.lower().endswith(_P):continue
					if B.is_file(follow_symlinks=_B):F=B.stat(follow_symlinks=_B);D.append({_U:B.path,'name':B.name,_T:F.st_size,_V:F.st_mtime})
		except Exception:0
		D.sort(key=lambda item:item[_V],reverse=_D);A._archive_snapshot_cache=D;A._archive_snapshot_cache_time=E;A._archive_snapshot_cache_dir=C;return D
	def _seed_op_history_from_disk(A):
		B=A.state.get(_F,'')
		if not B or not os.path.isdir(B):return
		try:
			C=[os.path.join(B,A)for A in os.listdir(B)if not A.startswith('.')and A.lower().endswith(_P)and os.path.isfile(os.path.join(B,A))];C.sort(key=os.path.getmtime,reverse=_D)
			for D in C[:25]:E=os.stat(D);F=datetime.fromtimestamp(E.st_mtime).strftime(_W);G=round(E.st_size/1048576.,1);A.op_history.append({_O:F,_L:_Q,_X:os.path.basename(D),_Y:G,_J:_A})
			if A.op_history:A.state[_I]=A.op_history
		except Exception:0
	def record_op_event(A,status_lbl,detail_txt,size_mb=_C,dur_sec=_A,started_at=_A,finished_at=_A):
		B=dur_sec;from datetime import datetime as C;from core.config import commit_state as F;D={_O:C.now().strftime(_W),_L:status_lbl,_X:detail_txt,_Y:round(float(size_mb),1),_J:round(float(B),1)if B is not _A else _A}
		for(G,E)in(('started_at',started_at),('finished_at',finished_at)):
			if E is not _A:D[G]=C.fromtimestamp(float(E)).astimezone().isoformat(timespec='seconds')
		if not hasattr(A,_I):A.op_history=list(A.state.get(_I)or[])
		A.op_history.insert(0,D);A.op_history=A.op_history[:25];A.state[_I]=A.op_history;A._chart_rev=(getattr(A,'_chart_rev',0)+1 if status_lbl==_Q else getattr(A,'_chart_rev',0));A._storage_stats_cache_time=_C;A._last_backup_cache_time=_C;A._archive_snapshot_cache_time=_C;A.request_dest_stats_refresh()
		try:F(A.state)
		except Exception as _ce:A.log(f'Попередження: не вдалося зберегти історію операцій: {_ce}',_N)
	def get_last_backup_info(A,force=_B):
		N='Ще немає створених копій';F=force;from datetime import datetime as O;C=A.state.get(_F,'');G=time.time();P=not F and getattr(A,'_last_backup_cache',_A)is not _A and getattr(A,'_last_backup_cache_dir',_A)==C and getattr(A,'_last_backup_cache_lang',_A)==A.state.get(_E,_H)and G-getattr(A,'_last_backup_cache_time',_C)<12.
		if P:return A._last_backup_cache
		if not C or not os.path.isdir(C):B=N,_K
		else:
			try:
				H=A.get_archive_snapshot(force=F)
				if not H:B=N,_K
				else:
					D=H[0];I=O.fromtimestamp(D[_V]).strftime('%H:%M  (%d.%m.%Y)');J=round(D[_T]/1048576.,1);Q=os.path.exists(D[_U]+_b);R=os.path.basename(D[_U]);_uk=(A.state.get(_E)=='uk')
					_op=next((x for x in A.state.get(_I,[])if isinstance(x,dict)and os.path.basename(str(x.get(_X)or'').partition(' (')[0].strip())==R),_A)
					K=_op.get(_J)if isinstance(_op,dict)else _A;E=''
					if K is not _A:
						try:
							S=max(0,int(round(float(K))));L,M=divmod(S,60)
							E=(f'  \u2022  \u0427\u0430\u0441 \u0441\u0442\u0432\u043e\u0440\u0435\u043d\u043d\u044f: {L} \u0445\u0432 {M:02d} \u0441'if _uk else f'  \u2022  Creation time: {L} min {M:02d} sec')
						except(TypeError,ValueError,OverflowError):0
					if not Q:B=f'{I}\n{J} \u041c\u0411{E}  \u2022  \u0411\u0435\u0437 .sha256',_N
					else:
						_sh_st=_op.get('sha_status','')if isinstance(_op,dict)else'';_sh_mt=_op.get('sha_checked_mtime')if isinstance(_op,dict)else _A
						if _sh_st=='err':_st_tag=('SHA-256 \u2716 (\u043f\u043e\u0448\u043a\u043e\u0434\u0436\u0435\u043d\u043e)'if _uk else'SHA-256 \u2716 (corrupt)');_lv=_N
						elif _sh_mt is not _A and abs(float(_sh_mt)-float(D[_V]))>2.0:_st_tag=('SHA-256 \u26a0 (\u0437\u043c\u0456\u043d\u0435\u043d\u043e)'if _uk else'SHA-256 \u26a0 (modified)');_lv=_N
						elif _sh_st=='ok'and _sh_mt is not _A:_vdt=O.fromtimestamp(float(_sh_mt)).strftime('%d.%m %H:%M');_st_tag=(f'SHA-256 \u2714 (\u043f\u0435\u0440\u0435\u0432. {_vdt})'if _uk else f'SHA-256 \u2714 (verified {_vdt})');_lv=_G
						elif isinstance(_op,dict)and _op.get(_L)==_Q:_st_tag='SHA-256 \u2714';_lv=_G
						else:_st_tag=('SHA-256 \u0444\u0430\u0439\u043b (\u043d\u0435 \u043f\u0435\u0440\u0435\u0432\u0456\u0440\u044f\u0432\u0441\u044f)'if _uk else'SHA-256 file (unverified)');_lv=_N
						B=f'{I}\n{J} \u041c\u0411{E}  \u2022  {_st_tag}',_lv
			except Exception:B='Невідомо',_K
		A._last_backup_cache=B;A._last_backup_cache_time=G;A._last_backup_cache_dir=C;A._last_backup_cache_lang=A.state.get(_E,_H);return B
	def get_backup_size_series(A,limit=60,days=0):
		from core.config import get_logs_dir
		pts=[];seen=set();skipped=set();thr=A._stats_threshold_mb()
		def _fn_ts(name_s,fallback_ts):
			m_fn=re.search(r'(\d{8})[_-](\d{6})',name_s)
			if m_fn:
				try:return datetime.strptime(m_fn.group(1)+m_fn.group(2),'%Y%m%d%H%M%S').timestamp()
				except Exception:pass
			return fallback_ts
		for it in A.get_archive_snapshot():
			fn=it.get('name')or'';mb=round(float(it.get(_T)or 0)/1048576.0,1)
			if not fn or fn in seen or fn in skipped or mb<=0:continue
			if mb<thr:skipped.add(fn);continue
			seen.add(fn);ts_v=_fn_ts(fn,float(it.get(_V)or 0));dt_o=datetime.fromtimestamp(ts_v)
			pts.append((ts_v,dt_o.strftime('%d.%m'),mb,fn,dt_o.strftime('%d.%m.%Y %H:%M:%S')))
		for op in(getattr(A,_I,[])or[]):
			if not isinstance(op,dict)or op.get(_L)!=_Q:continue
			if '.part'in str(op.get(_X)or'').lower():continue
			mb=float(op.get(_Y)or 0.0)
			if mb<=0:continue
			det=os.path.basename(str(op.get(_X)or'').partition(' (').__getitem__(0).strip())
			if det and(det in seen or det in skipped):continue
			if mb<thr:
				if det:skipped.add(det)
				continue
			if det:seen.add(det)
			ts=str(op.get(_O,'')).strip();lbl=ts[:5]if len(ts)>=5 else ts
			try:ts_v=datetime.strptime(ts,_W).timestamp()
			except Exception:ts_v=0.0
			pts.append((ts_v,lbl,round(mb,1),det or ts,ts))
		lp=os.path.join(get_logs_dir(A.state),'backup.log')
		if os.path.isfile(lp):
			try:
				_sz_l=os.path.getsize(lp)
				if A._log_idx_path!=lp or _sz_l<A._log_idx_pos:A._log_idx_path=lp;A._log_idx_pos=0;A._log_idx_rows=[];A._log_idx_seen=set()
				if _sz_l>A._log_idx_pos:
					with open(lp,'r',encoding='utf-8',errors='ignore')as f:
						f.seek(A._log_idx_pos);_new_lns=f.readlines();A._log_idx_pos=f.tell()
					for ln in _new_lns:
						if('.zip'in ln or'.tar.zst'in ln)and'.part'not in ln.lower():A._log_idx_rows.append(ln)
				for ln in reversed(A._log_idx_rows):
					if '.zip'not in ln and '.tar.zst'not in ln:continue
					if '.part'in ln.lower():continue
					m1=re.search(r'\[(\d{4}-(\d{2})-(\d{2})\s+(\d{2}:\d{2})[^\]]*)\].*?([a-za-z0-9_.-]+\.(?:zip|tar\.zst)).*?([0-9]+(?:\.[0-9]+)?)\s*(?:\u041c\u0411|mb)',ln,re.I)
					if m1 and m1.group(5)not in seen and m1.group(5)not in skipped:
						_mb_l=round(float(m1.group(6)),1)
						if _mb_l<thr:skipped.add(m1.group(5));continue
						seen.add(m1.group(5));lbl=f'{m1.group(3)}.{m1.group(2)}';raw_dt=m1.group(1).strip()
						try:dt_l=datetime.strptime(raw_dt[:19],'%Y-%m-%d %H:%M:%S');ts_v=dt_l.timestamp();ts_f=dt_l.strftime('%d.%m.%Y %H:%M:%S')
						except Exception:
							try:dt_l=datetime.strptime(raw_dt[:16],'%Y-%m-%d %H:%M');ts_v=dt_l.timestamp();ts_f=dt_l.strftime(_W)
							except Exception:ts_v=0.0;ts_f=raw_dt
						ts_v=_fn_ts(m1.group(5),ts_v)
						pts.append((ts_v,lbl,_mb_l,m1.group(5),ts_f))
			except Exception:0
		try:
			import json as _json
			_ledger_p=os.path.join(get_logs_dir(A.state),'archive_ledger.jsonl')
			if os.path.isfile(_ledger_p):
				_ledger_sig=(os.path.getmtime(_ledger_p),os.path.getsize(_ledger_p))
				_ledger_cache=getattr(A,'_ledger_cache',_A)
				if not isinstance(_ledger_cache,dict)or _ledger_cache.get('sig')!=_ledger_sig:
					_ledger_rows=[]
					with open(_ledger_p,'r',encoding='utf-8',errors='ignore')as _lf:
						for _ln in _lf:
							try:_evt=_json.loads(_ln)
							except Exception:continue
							if isinstance(_evt,dict):_ledger_rows.append(_evt)
					_ledger_cache={'sig':_ledger_sig,'rows':_ledger_rows};A._ledger_cache=_ledger_cache
				_disk_names={str(_it.get('name')or'')for _it in A.get_archive_snapshot()}
				_best={}
				for _evt in _ledger_cache.get('rows')or[]:
					_ev_name=str(_evt.get('name')or'').strip();_ev_kind=str(_evt.get('event')or'')
					if not _ev_name or _ev_kind not in('archive_created','archive_removed'):continue
					_ev_mb=float(_evt.get('size_mb')or 0.0)
					if _ev_mb<=0 and float(_evt.get('size_bytes')or 0)>0:_ev_mb=float(_evt.get('size_bytes'))/1048576.
					_ev_mb=round(_ev_mb,1)
					if _ev_mb<=0:continue
					_cur=_best.get(_ev_name)
					if _cur is _A or(_ev_kind=='archive_created' and _cur[0]!='archive_created'):_best[_ev_name]=(_ev_kind,_evt,_ev_mb)
				_ledger_uk=A.state.get(_E,_H)=='uk'
				for _ev_name,(_ev_kind,_evt,_ev_mb)in _best.items():
					if _ev_name in seen or _ev_name in skipped:continue
					if _ev_mb<thr:skipped.add(_ev_name);continue
					_ev_ts=str(_evt.get('created_at')or'').strip();_ev_tsv=0.0
					if _ev_ts:
						try:_ev_tsv=datetime.fromisoformat(_ev_ts.replace('Z','+00:00')).timestamp()
						except Exception:_ev_tsv=0.0
					_ev_tsv=_fn_ts(_ev_name,_ev_tsv)
					if _ev_tsv<=0:continue
					_ev_dt=datetime.fromtimestamp(_ev_tsv);_ev_tsf=_ev_dt.strftime(_W)
					if _ev_name not in _disk_names:_ev_tsf+=(' • вид.'if _ledger_uk else' • del')
					seen.add(_ev_name);pts.append((_ev_tsv,_ev_dt.strftime('%d.%m'),_ev_mb,_ev_name,_ev_tsf))
		except Exception:0
		pts.sort(key=lambda x:(x[0],x[4],x[3]))
		if days and int(days)>0:
			_cut=time.time()-int(days)*86400.0
			pts=[x for x in pts if x[0]>=_cut]
		if len(pts)>90:
			_by_d={}
			for _pt in pts:
				_dk=_pt[1];_cur=_by_d.get(_dk)
				if _cur is _A:_by_d[_dk]=[_pt[0],_pt[1],_pt[2],1,_pt[3],_pt[4]]
				else:_cur[0]=_pt[0];_cur[2]+=_pt[2];_cur[3]+=1;_cur[4]=f'{_cur[3]} arch.';_cur[5]=_pt[4]
			pts=[(_v[0],_v[1],round(_v[2]/_v[3],1),_v[4],_v[5])for _v in _by_d.values()]
			pts.sort(key=lambda x:(x[0],x[4]))
		if limit and len(pts)>limit:pts=pts[-limit:]
		return tuple((lbl,mb,fn,ts_s)for(_,lbl,mb,fn,ts_s)in pts)
	def get_monthly_log_series(A):
		from datetime import datetime as _dt;from core.config import get_logs_dir
		now=_dt.now();y,m=now.year,now.month;keys=[]
		for _ in range(6):
			keys.append(f"{y:04d}-{m:02d}");m-=1
			if m==0:m,y=12,y-1
		keys.reverse();by_m={k:[0.0,0]for k in keys};seen=set();skipped=set();thr=A._stats_threshold_mb()
		for op in(getattr(A,'op_history',[])or[]):
			if not isinstance(op,dict)or op.get(_L)!=_Q:continue
			mb=float(op.get(_Y)or 0.0)
			if mb<=0:continue
			det=os.path.basename(str(op.get(_X)or'').split(' (')[0].strip())
			if mb<thr:
				if det:skipped.add(det)
				continue
			if det:seen.add(det)
			try:ym=_dt.strptime(str(op.get(_O,'')),_W).strftime('%Y-%m')
			except Exception:ym=''
			if ym in by_m:by_m[ym][0]+=mb;by_m[ym][1]+=1
		lp=os.path.join(get_logs_dir(A.state),'backup.log')
		if os.path.isfile(lp):
			try:
				with open(lp,'r',encoding='utf-8',errors='ignore')as f:
					for ln in f:
						if '.zip'not in ln and '.tar.zst'not in ln:continue
						m1=re.search(r'\[(\d{4}-\d{2})-\d{2}.*?\].*?([A-Za-z0-9_.-]+\.(?:zip|tar\.zst)).*?([0-9]+(?:\.[0-9]+)?)\s*(?:МБ|MB)',ln)
						if m1 and m1.group(2)not in seen and m1.group(2)not in skipped and m1.group(1)in by_m:
							_vm=float(m1.group(3))
							if _vm<thr:skipped.add(m1.group(2));continue
							seen.add(m1.group(2));by_m[m1.group(1)][0]+=_vm;by_m[m1.group(1)][1]+=1
			except Exception:0
		for it in A.get_archive_snapshot():
			if it['name']in seen or it['name']in skipped:continue
			_ms=it[_T]/1048576.0
			if _ms<thr:skipped.add(it['name']);continue
			ym=_dt.fromtimestamp(it[_V]).strftime('%Y-%m')
			if ym in by_m:seen.add(it['name']);by_m[ym][0]+=_ms;by_m[ym][1]+=1
		mn_uk={'01':'Січ','02':'Лют','03':'Бер','04':'Кві','05':'Тра','06':'Чер','07':'Лип','08':'Сер','09':'Вер','10':'Жов','11':'Лис','12':'Гру'}
		mn_en={'01':'Jan','02':'Feb','03':'Mar','04':'Apr','05':'May','06':'Jun','07':'Jul','08':'Aug','09':'Sep','10':'Oct','11':'Nov','12':'Dec'}
		mp=mn_uk if A.state.get(_E,_H)=='uk'else mn_en
		return tuple((mp[k[5:]],round(by_m[k][0]/by_m[k][1],1)if by_m[k][1]>0 else 0.0,by_m[k][1])for k in keys)
	def get_detailed_stats(B):
		y='%Y-%m';x='months';w='dur_cnt';v='total_dur_sec';u='avg_dur_sec';t='success_rate';s='avg_mb';r='sha_cnt';q='gfs_monthly';p='gfs_weekly';o='gfs_daily';e='span_days';X='all_time_mb';W='all_time_cnt';V='month_cnt';U='week_cnt';T='today_cnt';N='month_mb';M='week_mb';L='today_mb';D='total_cnt';C='total_mb';import time;from datetime import datetime as Y;O=B.state.get(_F,'');f=time.time();Z=Y.now();g=Z.replace(hour=0,minute=0,second=0,microsecond=0).timestamp();h=f-604800;i=f-2592000;A={T:0,L:_C,U:0,M:_C,V:0,N:_C,D:0,C:_C,o:0,p:0,q:0,r:0,s:_C,e:0,t:100,u:_C,v:_C,w:0,x:[]};P=[];a,Q=Z.year,Z.month
		for _ in range(6):
			P.append(f"{a:04d}-{Q:02d}");Q-=1
			if Q==0:Q,a=12,a-1
		P.reverse();G={A:0 for A in P};E=[];thr=B._stats_threshold_mb();A['excl_cnt']=0
		if O and os.path.isdir(O):
			try:
				for H in os.listdir(O):
					if H.startswith('.')or not H.lower().endswith(_P):continue
					b=os.path.join(O,H)
					if not os.path.isfile(b):continue
					j=os.stat(b);R,I=j.st_size/1048576.,j.st_mtime
					if R<thr:A['excl_cnt']+=1;continue
					E.append(I);A[D]+=1;A[C]+=R
					if I>=g:A[T]+=1;A[L]+=R
					if I>=h:A[U]+=1;A[M]+=R
					if I>=i:A[V]+=1;A[N]+=R
					if'_MONTHLY_'in H:A[q]+=1
					elif'_WEEKLY_'in H:A[p]+=1
					else:A[o]+=1
					if os.path.exists(b+_b):A[r]+=1
					k=Y.fromtimestamp(I).strftime(y)
					if k in G:G[k]+=1
			except Exception:0
		J=A[D];A['disk_cnt']=J;F=getattr(B,_I,[])or[]
		if J==0 and F:
			for c in F:
				if c.get(_L)!=_Q:continue
				d=float(c.get(_Y)or _C)
				try:
					l=Y.strptime(c.get(_O,''),_W);S=l.timestamp();E.append(S)
					if S>=g:A[T]+=1;A[L]+=d
					if S>=h:A[U]+=1;A[M]+=d
					if S>=i:A[V]+=1;A[N]+=d
					m=l.strftime(y)
					if m in G:G[m]+=1
				except Exception:0
		for n in(L,M,N,C):A[n]=round(A[n],1)
		z=int(B.state.get(W,0)or 0);A0=round(float(B.state.get(X,_C)or _C),1)
		if J>z:B.state[W]=J;B.state[X]=max(A0,A[C])
		A[D]=max(J,A[V],A[U],A[T],int(B.state.get(W,0)));A[C]=round(max(A[C],A[N],A[M],A[L],float(B.state.get(X,_C))),1);B.state[W]=A[D];B.state[X]=A[C]
		if A[D]>0:A[s]=round(A[C]/A[D],1)
		if len(E)>=2:A[e]=max(1,int((max(E)-min(E))//86400))
		elif len(E)==1:A[e]=1
		if F:
			A1=sum(1 for A in F if A.get(_L)==_Q);A[t]=int(round(A1/len(F)*100));K=[float(A[_J])for A in F if A.get(_J)is not _A and float(A[_J])>0]
			if K:A[w]=len(K);A[v]=round(sum(K),1);A[u]=round(sum(K)/len(K),1)
		A2={'01':'Січень','02':'Лютий','03':'Березень','04':'Квітень','05':'Травень','06':'Червень','07':'Липень','08':'Серпень','09':'Вересень','10':'Жовтень','11':'Листопад','12':'Грудень'};A3=B.state.get(_E,_H);A[x]=[(tr(A2.get(A[5:],A[5:]),A3),G[A])for A in P];return A
