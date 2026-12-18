# patch-id: compact-archive-name-hgb-4.10
# patch-id: files-packing-tarzst-3.39
# [ФАЙЛ: core/files.py (v2.09 | 28.11.2026 07:30) — ФАЙЛОВЫЕ УТИЛИТЫ WINDOWS (КОРЗИНА, ПАПКИ, ДАТЫ)]
_B=False
_A=True
import json,os,re,shutil
from datetime import datetime
try:from send2trash import send2trash
except ImportError:send2trash=None
def pretty_phase(ph):
	A='Обробка на сервері';p=str(ph or'').lower()
	if'db'in p or'connect'in p:return'Підключення до бази даних'
	if'history'in p or'device'in p:return'Копіювання історії розумних пристроїв'
	return{'copying':'Копіювання бази та файлів','checking':'Перевірка файлів','packing':'Стиснення архіву TAR.ZST','preparing':'Підготовка на сервері','processing':A,'ready':'Архів готовий'}.get(p,A)
def send_to_recycle_bin(filepath):
	abs_path=os.path.abspath(filepath)
	if send2trash is not None:
		try:send2trash(abs_path);return _A
		except Exception:0
	try:trash_dir=os.path.join(os.path.dirname(abs_path),'.trash_hgm');os.makedirs(trash_dir,exist_ok=_A);shutil.move(abs_path,os.path.join(trash_dir,os.path.basename(abs_path)));return _A
	except Exception:return _B
def _ledger_iso(value):
	try:return value.astimezone().isoformat(timespec='seconds')
	except Exception:
		try:return value.isoformat(timespec='seconds')
		except Exception:return str(value or '')
def append_archive_event(state,event,**fields):
	try:
		from core.config import get_logs_dir
		record={'ts':datetime.now().astimezone().isoformat(timespec='milliseconds'),'event':event,'pid':os.getpid()};record.update(fields)
		logs_dir=get_logs_dir(state or{});os.makedirs(logs_dir,exist_ok=_A)
		line=json.dumps(record,ensure_ascii=_B,sort_keys=_A,default=str)+chr(10)
		fd=os.open(os.path.join(logs_dir,'archive_ledger.jsonl'),os.O_WRONLY|os.O_APPEND|os.O_CREAT|getattr(os,'O_BINARY',0),0o666)
		try:os.write(fd,line.encode('utf-8'));os.fsync(fd)
		finally:os.close(fd)
		return _A
	except Exception:return _B
def archive_file_meta(filepath):
	abs_path=os.path.abspath(filepath);st=os.stat(abs_path);name=os.path.basename(abs_path);size_bytes=int(st.st_size)
	mtime=datetime.fromtimestamp(st.st_mtime).astimezone();created_dt=parse_backup_dt(name,st.st_mtime).astimezone()
	created_at_source='filename'if re.search('(\\d{4})(\\d{2})(\\d{2})_(\\d{2})(\\d{2})(\\d{2})',name)else'mtime'
	mtime_iso=_ledger_iso(mtime);stat_extra={}
	for key in('st_birthtime','st_ctime'):
		try:stat_extra[key]=_ledger_iso(datetime.fromtimestamp(getattr(st,key)).astimezone())
		except Exception:0
	return{'name':name,'path':abs_path,'size_bytes':size_bytes,'size_mb':round(size_bytes/1048576.,4),'created_at':_ledger_iso(created_dt),'created_at_source':created_at_source,'mtime':mtime_iso,**stat_extra}
def append_archive_created(state,filepath,download_speed_mbps=0.0,dl_sec=0.0,buf_kb=64,verify_sec=0.0,copy_to_network_sec=0.0,total_sec=0.0,copy_buf_kb=0):
	try:
		meta=archive_file_meta(filepath);speed=float(download_speed_mbps or 0.0);dl_sec=float(dl_sec or 0.0);verify_sec=float(verify_sec or 0.0);copy_to_network_sec=float(copy_to_network_sec or 0.0);total_sec=float(total_sec or 0.0)
		return append_archive_event(state,'archive_created',**meta,download_speed_mbps=round(speed,4),spd_mbs=round(speed,4),dl_sec=round(dl_sec,3),download_duration_sec=round(dl_sec,3),download_sec=round(dl_sec,3),buf_kb=int(buf_kb or 0),copy_buf_kb=int(copy_buf_kb or 0),verify_sec=round(verify_sec,3),copy_to_network_sec=round(copy_to_network_sec,3),network_copy_sec=round(copy_to_network_sec,3),total_sec=round(total_sec,3),result='ok')
	except Exception:return _B
def remove_backup_file(filepath,delete_mode='trash',audit_reason='unspecified',audit_state=None):
	abs_path=os.path.abspath(filepath)
	if not os.path.exists(abs_path):return _A
	is_archive=abs_path.lower().endswith(('.zip','.tar.zst'));meta={}
	if is_archive:
		try:meta=archive_file_meta(abs_path)
		except Exception:meta={'name':os.path.basename(abs_path),'path':abs_path,'size_bytes':None,'size_mb':None,'created_at':'','created_at_source':'unknown'}
	if delete_mode in('direct','permanent'):
		try:ok=_B;os.remove(abs_path);ok=_A
		except Exception:ok=_B
	else:ok=send_to_recycle_bin(abs_path)
	if is_archive:
		removed_at=datetime.now().astimezone().isoformat(timespec='seconds')
		append_archive_event(audit_state or{},'archive_removed'if ok else'archive_remove_failed',**meta,removed_at=removed_at,reason=audit_reason or'unspecified',delete_mode=delete_mode,result='ok'if ok else'failed')
	return ok
def _open_path_os(target_path):
	import subprocess,sys
	if os.name=='nt':os.startfile(target_path)
	elif sys.platform=='darwin':subprocess.Popen(['open',target_path])
	else:subprocess.Popen(['xdg-open',target_path])
def open_folder_native(folder_path):
	os.makedirs(folder_path,exist_ok=_A)
	try:_open_path_os(folder_path);return _A
	except Exception:return _B
def open_file_native(file_path):
	parent=os.path.dirname(os.path.abspath(file_path));os.makedirs(parent,exist_ok=_A)
	if not os.path.exists(file_path):
		try:
			with open(file_path,'w',encoding='utf-8')as f:f.write('')
		except Exception:0
	try:_open_path_os(file_path);return _A
	except Exception:return _B
def choose_folder_native(initial_dir,lang='en'):
	B='zenity';A='kdialog';import subprocess,sys;from core.i18n import tr;dlg_t=tr('Оберіть папку',lang)
	if sys.platform.startswith('linux'):
		start_d=initial_dir.rstrip('/')+'/'if initial_dir and os.path.isdir(initial_dir)else os.path.expanduser('~/');de=(os.environ.get('XDG_CURRENT_DESKTOP')or'').upper();tools=[(A,[A,'--getexistingdirectory',start_d,'--title',dlg_t]),(B,[B,'--file-selection','--directory',f"--title={dlg_t}",f"--filename={start_d}"])]
		if not any(k in de for k in('KDE','LXQT')):tools.reverse()
		for(bin_name,cmd)in tools:
			if shutil.which(bin_name):
				try:
					res=subprocess.run(cmd,capture_output=_A,text=_A,timeout=120)
					if res.returncode==0 and res.stdout.strip():return os.path.normpath(res.stdout.strip())
					if res.returncode==1:return''
				except Exception:0
	try:from tkinter import filedialog;chosen=filedialog.askdirectory(initialdir=initial_dir,title=dlg_t);return os.path.normpath(chosen)if chosen else''
	except Exception:return''
def format_backup_dt(dt):return f"{dt.year:04d}{dt.month:02d}{dt.day:02d}_{dt.hour:02d}{dt.minute:02d}{dt.second:02d}"
def parse_backup_dt(filename,fallback_ts):
	m_cmp=re.search('(\\d{4})(\\d{2})(\\d{2})_(\\d{2})(\\d{2})(\\d{2})',filename)
	if m_cmp:
		try:y,mo,d,hh,mm,ss=(int(x)for x in m_cmp.groups());return datetime(y,mo,d,hh,mm,ss)
		except Exception:0
	return datetime.fromtimestamp(fallback_ts)
def format_duration(sec,lang='uk'):
	raw=max(.0,float(sec or .0));s=1 if raw<1. else int(round(raw))
	if s<60:return f"{s} с"if lang=='uk'else f"{s} s"
	mins,rem=divmod(s,60);return f"{mins} хв {rem} с ({s} с)"if lang=='uk'else f"{mins}m {rem}s ({s}s)"
def get_app_icon_path():
	A='icon.ico';import sys;module_dir=os.path.dirname(os.path.abspath(__file__));compiled_dir=getattr(globals().get('__compiled__'),'containing_dir','');cands=[]
	if compiled_dir:cands.extend((os.path.join(compiled_dir,A),os.path.join(os.path.dirname(compiled_dir),'Resources',A)))
	cands.extend((os.path.join(module_dir,A),os.path.join(os.path.dirname(module_dir),A),os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),A),os.path.join(os.path.dirname(os.path.abspath(sys.executable)),A),os.path.join(getattr(sys,'_MEIPASS',''),A),os.path.join(os.getcwd(),A)))
	for c in cands:
		if c and os.path.isfile(c):return c
	return''
