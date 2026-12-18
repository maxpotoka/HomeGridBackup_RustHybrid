# patch-id: next-items-bg-disk-partial-gfs-4.41.46-p1
# [ФАЙЛ: core/gfs.py (v2.11 | 07.12.2026 03:24)]
# patch-id: compact-archive-name-hgb-4.10
# patch-id: gfs-scan-cache-2.07
# [ФАЙЛ: core/gfs.py (v2.11 | 28.11.2026 07:30) — ПЛАНИРОВЩИК GFS, ЗАЩИТА KEEP И РОТАЦИЯ КОПИЙ]
_I='(^|_)KEEP(_|\\.)'
_H='new_tag'
_G='backup_dir'
_F='utf-8'
_E='name'
_D='.sha256'
_C=False
_B=True
_A='path'
import os,re
from core.files import parse_backup_dt,remove_backup_file
_GFS_PLAN_CACHE={}
def compute_gfs_plan(state):
	H=state;F=H[_G];os.makedirs(F,exist_ok=_B);I=max(1,int(H.get('keep_last_count',5)));D=[]
	try:
		with os.scandir(F)as Q:
			for B in Q:
				if B.name.startswith('.')or not B.name.lower().endswith(('.zip','.tar.zst')):continue
				if not(B.is_file(follow_symlinks=_C)and(B.name.startswith('hgb_')or'KEEP'in B.name)):continue
				J=B.stat(follow_symlinks=_C);D.append((B.name,J.st_size,J.st_mtime_ns))
	except Exception:D=[]
	_abs_mb=float(H.get('stats_min_archive_mb',0)or 0);_rat=float(H.get('stats_min_ratio',0)or 0)
	D.sort(key=lambda item:item[0]);K=os.path.normcase(os.path.abspath(F)),I,_abs_mb,_rat,tuple(D);L=_GFS_PLAN_CACHE.get(K)
	if L is not None:return L
	C=[]
	for(G,R,S)in D:T=os.path.join(F,G);M=parse_backup_dt(G,S/1e9);C.append({_A:T,_E:G,'size':R,'dt_str':M.strftime('%Y-%m-%d %H:%M'),'dt':M})
	C.sort(key=lambda x:x['dt'],reverse=_B);E={}
	for A in C:
		if re.search(_I,A[_E]):E[A[_A]]='KEEP'
	_last3=[x['size']for x in C if x['size']>0][:3]
	_med_mb=(sorted(_last3)[len(_last3)//2]/1048576.0)if len(_last3)>=3 else 0.0
	_thr_b=max(_abs_mb,_med_mb*_rat)*1048576.0
	if C and C[0][_A]not in E:E[C[0][_A]]='LATEST'
	_keep_slots=max(0,I-(1 if(C and E.get(C[0][_A])=='LATEST'and(_thr_b<=0 or C[0]['size']>=_thr_b))else 0))
	U=[A for A in C if A[_A]not in E and(_thr_b<=0 or A['size']>=_thr_b)]
	for A in U[:_keep_slots]:E[A[_A]]='RING'
	N,O=[],[]
	for A in C:
		if A[_A]in E:A[_H]=E[A[_A]];N.append(A)
		else:A[_H]='DELETE';O.append(A)
	P=C,N,O;_GFS_PLAN_CACHE[K]=P
	if len(_GFS_PLAN_CACHE)>16:_GFS_PLAN_CACHE.pop(next(iter(_GFS_PLAN_CACHE)))
	return P
def toggle_keep_tag(state,filename):
	G=state[_G];A=os.path.basename(filename or'');C=os.path.join(G,A)
	if not A or not os.path.isfile(C):return _C,''
	if A.startswith('hgb_KEEP_'):B='hgb_'+A[9:]
	elif A.startswith('hgb_'):B='hgb_KEEP_'+A[4:]
	else:B='hgb_KEEP_'+A
	D=os.path.join(G,B)
	if D!=C and not os.path.exists(D):
		os.replace(C,D);E=C+_D
		if os.path.exists(E):
			H=D+_D
			try:
				with open(E,'r',encoding=_F)as F:J=next(iter(F.read().split()),'')
				with open(H,'w',encoding=_F)as F:F.write(f"{J}  {B}\n")
				os.remove(E)
			except Exception:os.replace(E,H)
		return _B,B
	return _C,A
def apply_gfs_cleanup(engine,skip_prompt=_C,sync_cloud=_B):
	W='permanent';A=engine;_,_,B=compute_gfs_plan(A.state);G=A.state.get('delete_mode','trash')
	J=0;M=round(sum(A['size']for A in B)/1048576.,1);T=not B
	if B:
		Z='Видалити назавжди з диска'if G in(W,'direct') else'Перемістити у Кошик';a=_B if skip_prompt else A.ask_modal('confirm','Очищення старих бекапів',f"{Z} {len(B)} застарілих копій ({M} МБ)?")
		if a:
			U=25
			for D in range(0,len(B),U):
				F=B[D:D+U]
				for C in F:
					if remove_backup_file(C[_A],G,audit_reason='gfs_rotation',audit_state=A.state):
						J+=1;V=C[_A]+_D
						if os.path.exists(V):remove_backup_file(V,G)
				A.set_progress(min(100,int((D+len(F))*100/len(B))),f"Ротація GFS: {min(D+len(F),len(B))}/{len(B)}")
			T=J==len(B);b='Видалено з диска назавжди'if G in(W,'direct') else'Переміщено у Кошик';A.log(f"{b}: {J} файл(ів) ({M} МБ).",'ok')
		else:A.log('Очищення застарілих архівів пропущено.','info')
	if sync_cloud and A.state.get('cloud_enabled'):
		try:from core.cloud import sync_cloud_backups as c;c(A,prune=T)
		except Exception as d:A.log(f"Попередження: не вдалося синхронізувати хмарне дзеркало GFS: {d}",'warn')
	return J,0,M
