# patch-id: atomic-cfg-and-net-diag-cache-4.41.51-p3b
# [ФАЙЛ: core/network.py (v2.13 | 07.12.2026 03:41)]
# patch-id: audit-items-1-2-3-5-4.41.47-p1
# [ФАЙЛ: core/network.py (v2.13 | 07.12.2026 03:31)]
# patch-id: safe-normalize-server-url-port-4.41.45
# [ФАЙЛ: core/network.py (v2.12 | 07.12.2026 03:09)]
# patch-id: connect-fav-and-logo-sync-4.35-p1
# patch-id: footer-weather-telemetry-4.31
# patch-id: login-boot-spinner-4.29
# patch-id: connect-2x-space-check-4.07
# patch-id: json-inv-id-and-raw-regex-4.04.1
# patch-id: hide-inv-img-in-lite-and-en-hw-4.04b
# patch-id: server-hw-status-fetch-4.03a
# patch-id: remove-server-version-probe-4.02
# patch-id: extract-hgm-web-version-4.01
# patch-id: health-endpoint-and-srv-version-4.00
# patch-id: actionable-errors-and-terms-3.99c
# patch-id: confirm-modal-inverter-image-sync-3.95
# patch-id: server-inverter-image-fix-display-3.93
# patch-id: server-inverter-image-auth-3.92
# patch-id: server-inverter-image-preview-3.91
# patch-id: net-scope-adapter-3.01-p1
# [ФАЙЛ: core/network.py (v2.11 | 04.12.2026 12:08) — HTTP, PING, TCP, ВЕРИФИКАЦИЯ HGM И СКАНЕР LAN]
_W='NOT_HGM'
_V='server_history'
_U='timeout'
_T='creationflags'
_S='work'
_R='info'
_Q='ignore'
_P='_jar'
_O='warn'
_N='dirty'
_M='https'
_L='err'
_K='utf-8'
_J='nt'
_I='ok'
_H='replace'
_G='server'
_F='.'
_E='client_token'
_D=.0
_C=None
_B=False
_A=True
import json,os,re,socket,sys,time
def _nstage(engine,name):
	try:
		fn=getattr(engine,'begin_stage',None)
		if callable(fn):fn(name)
	except Exception:0
_SOCK_BUF_BYTES=0
def set_socket_buffer_kb(kb):
	global _SOCK_BUF_BYTES
	try:_SOCK_BUF_BYTES=max(0,int(kb or 0))*1024
	except(TypeError,ValueError):_SOCK_BUF_BYTES=0
def _origin_key(url):
	try:
		u=urlparse(str(url or''));sc=(u.scheme or'http').lower();hs=(u.hostname or'').lower()
		pt=u.port or(443 if sc=='https'else 80)
		return f'{sc}://{hs}:{pt}'if hs else'default'
	except Exception:return'default'
def _get_origin_jar(state,url):
	jars=state.get('_jars')
	if not isinstance(jars,dict):jars={};state['_jars']=jars
	ok=_origin_key(url);jar=jars.get(ok)
	if jar is _C:
		jar=http.cookiejar.CookieJar();jars[ok]=jar
	state[_P]=jar;return jar
import http.cookiejar,ipaddress,subprocess
_WIN_NO_WINDOW={_T:134217728}if os.name==_J else{}
import urllib.error,urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse
from core.config import DEFAULT_TOK,SILENT_MODE,apply_server_auth,commit_state
BROWSER_UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36'
def _seed_cookie(jar,url,name,value):
	B=value
	if not B:return
	D=urlparse(url);C=D.hostname or''
	if not C:return
	for A in list(jar):
		if A.name==name and A.domain==C:A.value=B;return
	A=http.cookiejar.Cookie(version=0,name=name,value=B,port=_C,port_specified=_B,domain=C,domain_specified=_B,domain_initial_dot=_B,path='/',path_specified=_A,secure=D.scheme==_M,expires=_C,discard=_A,comment=_C,comment_url=_C,rest={},rfc2109=_B);jar.set_cookie(A)
def invoke_http(url,state,method='GET',body=_C,origin='',ref='',timeout=1e1,send_cli=_A,send_ses=_A):
	a='hg_client=([^;]+)';Z='set-cookie';S=origin;R='hg_client';Q='session_token';K='homegrid_dash_session';I=url;A=state;T=A[_E]or DEFAULT_TOK;U=A[Q]if send_ses else'';B=_get_origin_jar(A,I)
	if send_cli and T:_seed_cookie(B,I,R,T)
	if U:_seed_cookie(B,I,K,U)
	else:
		for C in list(B):
			if C.name==K:B.clear(C.domain,C.path,C.name)
	for V in(_A,_B):
		W=time.time()
		try:
			X=[urllib.request.HTTPCookieProcessor(B)]
			if V:X.append(urllib.request.ProxyHandler({}))
			b=urllib.request.build_opener(*X);J={'User-Agent':BROWSER_UA,'Accept':'application/json, text/html, */*','Accept-Encoding':'identity','Accept-Language':'uk-UA,uk;q=0.9,en;q=0.8'}
			if S:J['Origin']=S
			if ref:J['Referer']=ref
			Y=body.encode(_K)if body is not _C else _C
			if Y is not _C:J['Content-Type']='application/json'
			c=urllib.request.Request(I,data=Y,headers=J,method=method)
			with b.open(c,timeout=timeout)as L:
				M=L.read().decode(_K,errors=_H);N=round((time.time()-W)*1000,1);E=G=''
				for C in B:
					if C.name==K and C.value:E=C.value
					elif C.name==R and C.value:G=C.value
				for(O,H)in L.headers.items():
					if O.lower()==Z:
						if'homegrid_dash_session='in H:
							P=re.search('homegrid_dash_session=([^;]+)',H)
							if P and P.group(1).strip():E=P.group(1).strip();_seed_cookie(B,I,K,E)
						if'hg_client='in H:
							F=re.search(a,H)
							if F and F.group(1).strip():G=F.group(1).strip();_seed_cookie(B,I,R,G)
				if G and G!=A[_E]:A[_E]=G;A[_N]=_A
				if E and E!=A[Q]:A[Q]=E;A[_N]=_A
				return _A,L.status,M,E,'',N
		except urllib.error.HTTPError as D:
			N=round((time.time()-W)*1000,1);M=D.read().decode(_K,errors=_H)if D.fp else''
			if D.headers:
				for(O,H)in D.headers.items():
					if O.lower()==Z:
						F=re.search(a,H)
						if F and F.group(1).strip()!=A[_E]:A[_E]=F.group(1).strip();A[_N]=_A
			return _B,D.code,M,'',str(D),N
		except Exception as D:
			if not V:return _B,0,'','',str(D),_D
	return _B,0,'','','Помилка мережі',_D
def ping_host(host,timeout_ms=2000):
	E='ping';C=timeout_ms;F=time.time()
	try:
		if os.name==_J:A=[E,'-n','1','-w',str(C),host];B=subprocess.run(A,stdin=subprocess.DEVNULL,capture_output=_A,encoding='cp866',**_WIN_NO_WINDOW,errors=_H,timeout=4)
		else:G=max(1,int(round(C/1e3)));H='-t'if sys.platform=='darwin'else'-W';A=[E,'-c','1',H,str(G),host];B=subprocess.run(A,stdin=subprocess.DEVNULL,capture_output=_A,text=_A,errors=_H,**_WIN_NO_WINDOW,timeout=4)
		if B.returncode==0:
			D=re.search('time[=<]\\s*([\\d.,]+)\\s*ms',B.stdout or'',re.IGNORECASE)
			if D:return _A,round(float(D.group(1).replace(',',_F)),1)
			return _A,round((time.time()-F)*1000,1)
	except Exception:0
	return _B,_D
def _fmt_link_speed(mbps):
	try:v=float(mbps or 0)
	except Exception:return''
	if v<=0:return''
	if v>=1000 and int(v)%1000==0:return f"{int(v)//1000} Gbps"
	return f"{int(round(v))} Mbps"
def _classify_adapter(name,desc=''):
	s=f"{name} {desc}".lower()
	if any(k in s for k in('wireguard','openvpn','zerotier','tailscale','wintun','tap-','tun','vpn','ppp','cisco','fortinet','nordlynx'))or name.lower().startswith(('tun','tap','wg','ppp')):return'VPN'
	if any(k in s for k in('wi-fi','wifi','wlan','wireless','802.11','centrino','ath','iwlwifi','rtw','brcm'))or name.lower().startswith(('wl','wlan','wifi')):return'Wi-Fi'
	if any(k in s for k in('vethernet','hyper-v','wsl','docker','vmware','virtualbox','vbox','loopback','bridge'))or name.lower().startswith(('veth','docker','br-','virbr','lo')):return'Virtual'
	if any(k in s for k in('ethernet','gigabit','realtek','intel(r) i2','pcie gbe','lan','usb gbe'))or name.lower().startswith(('en','eth','em','p2p')):return'Ethernet'
	return'LAN'
def _probe_link_quality(host,port,is_lan):
	if not host or not is_lan:return''
	samples=list()
	for _ in range(3):
		t0=time.perf_counter()
		try:
			with socket.create_connection((host,port),timeout=1.2):samples.append((time.perf_counter()-t0)*1000.)
		except Exception:0
	if not samples:return''
	avg_ms=sum(samples)/len(samples);jit=max(samples)-min(samples)
	if avg_ms<2.2 and jit<2.5:return f"Cable/Fast LAN (~{avg_ms:.1f} ms)"
	if avg_ms<6.5 and jit<6.0:return f"Wi-Fi 5GHz / Fast (~{avg_ms:.1f} ms)"
	return f"Wi-Fi 2.4GHz / Busy (~{avg_ms:.1f} ms)"
_ADAPTER_CACHE={};_HOST_VERIFY_CACHE={}
def detect_network_adapter(target_url=''):
	_ck=str(target_url or'').strip();_now_m=time.monotonic();_hit=_ADAPTER_CACHE.get(_ck)
	if _hit and(_now_m-_hit[0])<60.0:return dict(_hit[1])
	local_ip,host,port,is_lan='','',18899,_B
	try:
		u=urlparse(target_url if'://'in str(target_url)else f"http://{target_url}");host=u.hostname or'';port=u.port or(443 if u.scheme==_M else 80)
		if host:
			try:ip_o=ipaddress.ip_address(host);is_lan=ip_o.is_private or ip_o.is_loopback
			except Exception:is_lan=host.lower().endswith('.local')or host.lower()in('localhost',)
		s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.connect((host or'8.8.8.8',port));local_ip=next(iter(s.getsockname()),'');s.close()
	except Exception:
		try:s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.connect(('8.8.8.8',80));local_ip=next(iter(s.getsockname()),'');s.close()
		except Exception:local_ip=''
	name,desc,atype,mbps='','','LAN',0
	try:
		if os.name==_J and local_ip:
			ps=f"$ip='{local_ip}';$a=Get-NetIPAddress -IPAddress $ip -AddressFamily IPv4 -ErrorAction SilentlyContinue|Select-Object -First 1;if($a){{$n=Get-NetAdapter -InterfaceIndex $a.InterfaceIndex -ErrorAction SilentlyContinue|Select-Object -First 1;if($n){{Write-Output ($n.Name+'|'+$n.InterfaceDescription+'|'+$n.LinkSpeed+'|'+$n.MediaType)}}}}"
			out=subprocess.check_output(('powershell','-NoProfile','-Command',ps),stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=2.5,**_WIN_NO_WINDOW).decode(_K,errors=_H).strip()
			if'|'not in out:
				out=subprocess.check_output(('wmic','nic','where','NetEnabled=true','get','Name,NetConnectionID,Speed','/format:csv'),stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=2.5,**_WIN_NO_WINDOW).decode(_K,errors=_H)
				for ln in out.splitlines():
					cs=dict(enumerate(ln.split(',')))
					if len(cs)>=4 and cs.get(3,'').strip().isdigit():name=cs.get(2,'').strip();desc=cs.get(1,'').strip();mbps=max(1,int(int(cs.get(3,'0'))//1000000));atype=_classify_adapter(name,desc);break
			if'|'in out:
				pd=dict(enumerate(out.split('|')));name=pd.get(0,'').strip();desc=pd.get(1,'').strip();ls=pd.get(2,'').strip();mt=pd.get(3,'').strip()
				m=re.search('(\\d+(?:\\.\\d+)?)\\s*(Gbps|Mbps|Kbps)',ls,re.I)
				if m:
					val=float(m.group(1));un=m.group(2).lower()
					mbps=int(round(val*1000))if un=='gbps'else int(round(val))if un=='mbps'else max(1,int(round(val/1000)))
				atype=_classify_adapter(name,f"{desc} {mt}")
		elif sys.platform.startswith('linux')and local_ip:
			out=subprocess.check_output(('ip','-4','-o','addr','show'),stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=1.5).decode(_K,errors=_H)
			for ln in out.splitlines():
				if f" {local_ip}/"in ln:
					pts=ln.split()
					if len(pts)>=2:name=dict(enumerate(pts)).get(1,'').partition('@').__getitem__(0);break
			if name:
				if os.path.isdir(f"/sys/class/net/{name}/wireless"):atype='Wi-Fi'
				else:atype=_classify_adapter(name)
				try:
					with open(f"/sys/class/net/{name}/speed",'r')as f:sp=int(f.read().strip())
					if sp>0:mbps=sp
				except Exception:0
				if mbps<=0 and atype=='Wi-Fi':
					try:
						iw=subprocess.check_output(('iw','dev',name,'link'),stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=1.2).decode(_K,errors=_H)
						m=re.search('tx bitrate:\\s*(\\d+(?:\\.\\d+)?)\\s*MBit/s',iw,re.I)
						if m:mbps=int(round(float(m.group(1))))
					except Exception:0
		elif sys.platform=='darwin'and local_ip:
			out=subprocess.check_output(('ifconfig',),stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=1.5).decode(_K,errors=_H)
			cur=''
			for ln in out.splitlines():
				if ln and not ln.isspace()and':'in ln:cur=ln.partition(':').__getitem__(0)
				elif f"inet {local_ip} "in ln and cur:name=cur;break
			if name:
				atype=_classify_adapter(name)
				try:
					med=subprocess.check_output(('ifconfig',name),stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=1.2).decode(_K,errors=_H)
					m=re.search('(\\d+)baseT',med,re.I)
					if m:mbps=int(m.group(1))
				except Exception:0
	except Exception:0
	spd_s=_fmt_link_speed(mbps);lbl=f"{atype} • {spd_s}"if spd_s else(atype if(name or local_ip)else'');scope='LAN'if is_lan else'Internet';srv_est=_probe_link_quality(host,port,is_lan);srv_disp=f"{host}:{port}"if host else'';_res_adp={'ip':local_ip,'name':name,'desc':desc or name,'type':atype,'link_mbps':mbps,'link_str':spd_s,'label':lbl,'scope':scope,'srv_host':srv_disp,'srv_conn_est':srv_est};_ADAPTER_CACHE[_ck]=(_now_m,_res_adp);return dict(_res_adp)
def test_tcp_port(host,port,timeout=2.5):
	A=time.time()
	try:
		with socket.create_connection((host,port),timeout=timeout):return _A,round((time.time()-A)*1000,1)
	except Exception:return _B,_D
def _tcp_probe(host,port,timeout):
	A=time.time()
	try:
		with socket.create_connection((host,port),timeout=timeout):return'open',round((time.time()-A)*1000,1)
	except TimeoutError:return _U,_D
	except ConnectionRefusedError:return'refused',_D
	except OSError:return'error',_D
def _os_gateway_and_arp():
	F='arp';E='route'
	if sys.platform.startswith('linux'):return _linux_proc_net_hints()
	C,D=[],[];B=dict(stdin=subprocess.DEVNULL,capture_output=_A,text=_A,errors=_H,**_WIN_NO_WINDOW,timeout=3)
	if os.name==_J:B[_T]=134217728
	try:
		if os.name==_J:A=subprocess.run([E,'print','0.0.0.0'],**B).stdout or'';C=re.findall('^\\s*0\\.0\\.0\\.0\\s+0\\.0\\.0\\.0\\s+(\\d+\\.\\d+\\.\\d+\\.\\d+)',A,re.MULTILINE);A=subprocess.run([F,'-a'],**B).stdout or'';D=re.findall('^\\s*(\\d+\\.\\d+\\.\\d+\\.\\d+)\\s+[0-9a-fA-F-]{17}\\s+dynamic',A,re.MULTILINE|re.IGNORECASE)
		else:A=subprocess.run([E,'-n','get','default'],**B).stdout or'';C=re.findall('gateway:\\s*(\\d+\\.\\d+\\.\\d+\\.\\d+)',A);A=subprocess.run([F,'-an'],**B).stdout or'';D=re.findall('\\((\\d+\\.\\d+\\.\\d+\\.\\d+)\\) at ',A)
	except Exception:0
	return C,D

def test_hgm_stage2(base_url,state,timeout=6.):
	E=timeout;D=state;C=base_url;I=int(time.time()*1000)
	_hok,_hst,_hbody,_,_,_hms=invoke_http(f"{C}/api/health?_t={I}",D,timeout=min(4.,E),send_cli=_A,send_ses=_B)
	if _hok and _hst==200 and _hbody:
		try:
			_hd=json.loads(_hbody)
			if isinstance(_hd,dict):
				_sn=str(_hd.get('service')or _hd.get('name')or _hd.get('app')or'').strip()
				if'homegrid monitor'in _sn.lower():
					_sv=str(_hd.get('version')or _hd.get('app_version')or _hd.get('server_version')or'').strip()
					if isinstance(D,dict)and _sv:D['_last_srv_ver']=_sv
					return _A,_hms
		except Exception:0
	J,K,F,A,A,G=invoke_http(f"{C}/api/auth/status?_t={I}",D,timeout=E,send_cli=_A,send_ses=_B)
	if J and K==200 and F:
		try:
			H=json.loads(F)
			if isinstance(H,dict)and isinstance(H.get('authenticated'),bool):
				return _A,G
		except Exception:0
	A,L,B,A,A,M=invoke_http(f"{C}/login",D,timeout=E,send_cli=_A,send_ses=_B)
	if L==200 and B:
		N=bool(re.search('HomeGrid\\s+Monitor',B,re.IGNORECASE));O=bool(re.search('PV\\s+аналітики|PIN-захист|hg_client|DashboardPanelHeader|app-boot-spinner',B,re.IGNORECASE))
		if N and O:
			return _A,M or G
	return _B,_D
def _linux_proc_net_hints():
	G='00000000';C,D=[],[]
	if os.name==_J:return C,D
	try:
		with open('/proc/net/route','r',encoding=_K,errors=_Q)as B:
			next(B,_C)
			for E in B:
				A=E.split()
				if len(A)>=3 and A[1]==G and A[2]!=G:
					F=socket.inet_ntoa(int(A[2],16).to_bytes(4,'little'))
					if F not in C:C.append(F)
	except Exception:0
	try:
		with open('/proc/net/arp','r',encoding=_K,errors=_Q)as B:
			next(B,_C)
			for E in B:
				A=E.split()
				if len(A)>=4 and A[2]!='0x0':D.append(A[0])
	except Exception:0
	return C,D
def _local_ipv4_with_prefix():
	A=[]
	if os.name==_J:return A
	try:
		D=subprocess.run(['ip','-4','-o','addr','show'],stdin=subprocess.DEVNULL,capture_output=_A,text=_A,errors=_H,timeout=3).stdout or''
		for E in D.splitlines():
			B=re.search('inet (\\d+\\.\\d+\\.\\d+\\.\\d+)/(\\d+)',E)
			if B:A.append((B.group(1),int(B.group(2))))
	except Exception:0
	if not A:
		try:
			D=subprocess.run(['ifconfig'],stdin=subprocess.DEVNULL,capture_output=_A,text=_A,errors=_H,timeout=3).stdout or''
			for B in re.finditer('inet (?:addr:)?(\\d+\\.\\d+\\.\\d+\\.\\d+)\\s+(?:netmask|Mask:)\\s*(0x[0-9a-fA-F]+|\\d+\\.\\d+\\.\\d+\\.\\d+)',D):
				C=B.group(2)
				if C.startswith('0x'):C=str(ipaddress.IPv4Address(int(C,16)))
				A.append((B.group(1),ipaddress.IPv4Network('0.0.0.0/'+C).prefixlen))
		except Exception:0
	F,H=_os_gateway_and_arp()
	for G in F:A.append((G,24))
	return A
def get_main_subnets(state=_C):
	P='192.168.';O='8.8.8.8';K='172.';F=state;B=set();L=_B
	def G(ip_str,plen=24):
		A=ip_str;nonlocal L
		try:
			C=ipaddress.IPv4Address(A)
			if not C.is_private or C.is_loopback or C.is_link_local:return
			if A.startswith(K):L=_A
			if 22<=plen<24:
				for D in ipaddress.IPv4Network(f"{A}/{plen}",strict=_B).subnets(new_prefix=24):B.add(str(D.network_address).rsplit(_F,1)[0])
			else:E=ipaddress.IPv4Network(f"{A}/24",strict=_B);B.add(str(E.network_address).rsplit(_F,1)[0])
		except ValueError:0
	for(H,Q)in _local_ipv4_with_prefix():G(H,Q)
	I=[]
	try:
		for R in socket.getaddrinfo(socket.gethostname(),_C,socket.AF_INET):J,J,J,J,S=R;I.append(S[0])
	except Exception:0
	try:A=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);A.connect((O,80));I.append(A.getsockname()[0]);A.close()
	except Exception:0
	for H in I:G(H,24)
	if isinstance(F,dict):
		T=[F.get(_G,'')]+list(F.get(_V)or[])
		for C in T:
			try:
				C=(C or'').strip().rstrip('!')
				if not C:continue
				M=urlparse(C if'://'in C else'http://'+C).hostname
				if M:G(M,24)
			except Exception:continue
	D=[]
	try:
		A=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);A.connect((O,80));N=A.getsockname()[0];A.close()
		if not N.startswith(K):D.append(N.rsplit(_F,1)[0])
	except Exception:0
	from core.config import IS_WSL as U
	if U:
		try:
			V=subprocess.check_output(['powershell.exe','-NoProfile','-Command','(Get-NetIPConfiguration | Where-Object {$_.IPv4DefaultGateway -ne $null}).IPv4Address.IPAddress'],stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=1.5,**_WIN_NO_WINDOW).decode(_K,errors=_Q)
			for E in re.findall('\\b(\\d+\\.\\d+\\.\\d+)\\.\\d+\\b',V):
				if not E.startswith(K):
					B.add(E)
					if E not in D:D.append(E)
		except Exception:0
		if not any(A.startswith(P)for A in B):B.update(('192.168.0','192.168.1'))
	def W(pref):
		A=pref
		if A in D:return 0,D.index(A),A
		if A.startswith(P):return 1,0,A
		if A.startswith('10.'):return 2,0,A
		return 3,0,A
	return sorted(B,key=W)
def normalize_server_url(raw):
	G='^\\d{1,3}(\\.\\d{1,3}){3}$';A=(raw or'').strip();B='!'in A;A=A.replace('!','').strip().rstrip('/')
	if not A:return'',B
	if A.lower()in('anyk.homerdiid','http://anyk.homerdiid','https://anyk.homerdiid'):A='anyk'
	if'://'not in A and _F not in A and':'not in A and A.lower()!='localhost':return f"https://{A}.homegridmonitor.com",B
	if not re.match('^https?://',A,re.IGNORECASE):F,H,H=A.partition(':');E=bool(re.match(G,F));A=f"http://{A}"if E or _F not in F else f"https://{A}"
	try:D=urlparse(A);C=D.hostname or''
	except ValueError:return'',B
	if not C:return'',B
	_prt=_C
	try:_prt=D.port
	except ValueError:
		_nl=(D.netloc or'').rsplit(':',1)
		_dg=re.match('^(\\d+)',_nl[1])if len(_nl)==2 else _C
		if _dg:_prt=int(_dg.group(1))
	if _prt and 1<=int(_prt)<=65535:return f"{D.scheme.lower()}://{C}:{int(_prt)}",B
	if D.scheme.lower()==_M:return f"https://{C}",B
	E=bool(re.match(G,C))
	if E or _F not in C:return f"http://{C}:18899",B
	return f"http://{C}",B
def verify_host_and_hgm(engine,srv_url):
	E=srv_url;C=engine;D=urlparse(E);A=D.hostname or'';B=D.port or(443 if D.scheme==_M else 80);_now_v=time.monotonic();_vh_c=_HOST_VERIFY_CACHE.get(E)
	if _vh_c and(_now_v-_vh_c[0])<15.0:return _vh_c[1]
	try:socket.getaddrinfo(A,B)
	except socket.gaierror:return _B,'DNS_FAIL',f"\u0421\u0430\u0439\u0442/\u0434\u043e\u043c\u0435\u043d '{A}' \u043d\u0435 \u0437\u043d\u0430\u0439\u0434\u0435\u043d\u043e (\u043f\u043e\u043c\u0438\u043b\u043a\u0430 DNS). \u041f\u0435\u0440\u0435\u0432\u0456\u0440\u0442\u0435 \u0430\u0434\u0440\u0435\u0441\u0443, \u0432\u0456\u0434\u0441\u0443\u0442\u043d\u0456\u0441\u0442\u044c \u043e\u043f\u0438\u0441\u043e\u043a \u0430\u0431\u043e \u043c\u0435\u0440\u0435\u0436\u0443.",_D,_D
	I,H=test_tcp_port(A,B,3.5)
	if not I:
		ping_host(A,1500)
		return _B,'TCP_FAIL',f"\u0425\u043e\u0441\u0442 '{A}' \u0456\u0441\u043d\u0443\u0454, \u0430\u043b\u0435 \u043f\u043e\u0440\u0442 {B} \u0437\u0430\u043a\u0440\u0438\u0442\u0438\u0439 \u0430\u0431\u043e \u043d\u0435\u0434\u043e\u0441\u0442\u0443\u043f\u043d\u0438\u0439. \u041f\u0435\u0440\u0435\u0432\u0456\u0440\u0442\u0435 \u043f\u043e\u0440\u0442, \u043c\u0435\u0440\u0435\u0436\u0443 \u0430\u0431\u043e \u0447\u0438 \u0437\u0430\u043f\u0443\u0449\u0435\u043d\u043e \u0441\u0435\u0440\u0432\u0435\u0440 HGM.",_D,_D
	J,K=test_hgm_stage2(E,C.state,7.)
	if not J:return _B,_W,f"\u0421\u0430\u0439\u0442 '{A}' \u0434\u043e\u0441\u0442\u0443\u043f\u043d\u0438\u0439, \u0430\u043b\u0435 \u0446\u0435 \u041d\u0415 \u0441\u0435\u0440\u0432\u0435\u0440 HomeGrid Monitor!",H,_D
	_ok_res=(_A,'OK',f"{A}:{B}",H,K);_HOST_VERIFY_CACHE[E]=(_now_v,_ok_res);return _ok_res
def scan_lan_servers(engine):
	A=engine;B=get_main_subnets(A.state)
	if not B:A.log('Активні мережеві адаптери LAN не знайдено!',_L);return[]
	A.log('Сканування підмереж: '+', '.join(f"{A}.0/24"for A in B),_R);C=[]
	with A.lock:F=dict(A.state)
	P,Q=_os_gateway_and_arp();D=set(Q)
	for R in[F.get(_G,'')]+list(F.get(_V)or[]):
		K=urlparse((R or'').strip().rstrip('!')).hostname
		if K:D.add(K)
	S={A.rsplit(_F,1)[0]for A in P};T=[A for A in B if A in S]or B[:1];E=[]
	for L in B:
		G=[f"{L}.{A}"for A in range(1,255)]
		if L in T:E+=[A for A in G if A in D]+[A for A in G if A not in D]
		else:E+=[A for A in G if A in D]
	A.set_progress(_C,f"Сканування {len(E)} адрес...")
	try:
		H=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);H.setblocking(_B)
		for U in E:
			try:H.sendto(b'\x00',(U,9))
			except Exception:0
		H.close();time.sleep(.3)
	except Exception:0
	def V(ip_addr):
		B=ip_addr
		try:
			C,G=_tcp_probe(B,18899,.85)
			if C==_U and B in D:C,G=_tcp_probe(B,18899,1.5)
			if C!='open':return
			E=dict(F);E[_P]=_C;H,I=test_hgm_stage2(f"http://{B}:18899",E,timeout=5.)
			if H:return B,E.get(_E,''),G,I
			A.log(f"[TRACE] {B}:18899 TCP відкрито, API не відповів",_O)
		except Exception:return
	with ThreadPoolExecutor(max_workers=32)as W:
		for M in W.map(V,E):
			if M:
				I,J,N,O=M
				if not any(A==I for(A,B,B)in C):
					C.append((I,N,O));X=f"http://{I}:18899";A.discovered_servers=[(f"http://{A}:18899",B,C)for(A,B,C)in C];A.log(f"Знайдено сервер: {X} (TCP: {N} мс, API: {O} мс)",_I);A.set_pill(f"Знайдено: {len(C)}",_S)
					if J and J!=A.state[_E]:A.state[_E]=J;A.state[_N]=_A
	return C
def fetch_server_inverter_image(engine, srv_url, wait_timeout=0.0):
	import threading
	def _worker():
		try:
			base = (srv_url or '').strip().rstrip('!').rstrip('/')
			if not base:
				return
			apply_server_auth(engine.state, base)
			pin_v = (engine.state.get('login_pin') or '').strip()
			if pin_v and not (engine.state.get('session_token') or '').strip():
				ok_l, _, _, ses_l, _, _ = invoke_http(f"{base}/api/auth/login", engine.state, 'POST', json.dumps({'pin': pin_v}), base, f"{base}/login", 8.0, send_ses=_B)
				if ok_l and ses_l:
					engine.state['session_token'] = ses_l
					commit_state(engine.state)
			inv_id = ''
			for ep in ('/api/inverters', '/api/status'):
				ok, st_c, body, _, _, _ = invoke_http(f"{base}{ep}", engine.state, timeout=6.0)
				if ok and st_c == 200 and body:
					try:
						jd = json.loads(body)
						if isinstance(jd, dict):
							inv_id = str(jd.get('selected_inverter_id') or jd.get('inverter_id') or '').strip()
							if not inv_id and isinstance(jd.get('items'), list) and jd['items']:
								inv_id = str((jd['items'][0] or {}).get('id') or '').strip()
							if inv_id: break
					except Exception: pass
			img_url = f"{base}/api/mini-dashboard/inverter-image?inverter_id={inv_id}" if inv_id else f"{base}/api/mini-dashboard/inverter-image"
			jar = _get_origin_jar(engine.state, img_url)
			cli_t = engine.state.get(_E) or DEFAULT_TOK
			ses_t = engine.state.get('session_token') or ''
			if cli_t:
				_seed_cookie(jar, img_url, 'hg_client', cli_t)
			if ses_t:
				_seed_cookie(jar, img_url, 'homegrid_dash_session', ses_t)
			raw_bytes = b''
			for no_px in (_A, _B):
				try:
					hds = [urllib.request.HTTPCookieProcessor(jar)]
					if no_px:
						hds.append(urllib.request.ProxyHandler({}))
					op = urllib.request.build_opener(*hds)
					req = urllib.request.Request(img_url, headers={'User-Agent': BROWSER_UA, 'Accept': 'image/png,image/webp,image/jpeg,image/gif,*/*'})
					with op.open(req, timeout=8.0) as resp:
						ctype = (resp.headers.get('Content-Type') or '').lower()
						data = resp.read(2097152)
						if data and ('image/' in ctype or data[:8] == b'\x89PNG\r\n\x1a\n' or data[:3] == b'\xff\xd8\xff' or data[:4] == b'RIFF' or data[:6] in (b'GIF87a', b'GIF89a')):
							raw_bytes = data
							break
				except Exception:
					pass
			hw_txt = ''
			ok_s, st_s, bd_s, _, _, _ = invoke_http(f"{base}/api/status", engine.state, timeout=5.0)
			if ok_s and st_s == 200 and bd_s:
				try:
					sd = json.loads(bd_s)
					if isinstance(sd, dict):
						lbl_m = str(sd.get('inverter_driver_label') or '').strip()
						mod_m = str((sd.get('driver_status') or {}).get('resolved_model') or '').strip()
						inv_n = f"{lbl_m} {mod_m}".strip() or 'Inverter'
						lv = sd.get('live') or {}
						bs = lv.get('battery_soc') or {}
						soc_v = bs.get('value_pct') if bs.get('value_pct') is not None else lv.get('soc')
						bat_v = lv.get('batV')
						src_t = str(lv.get('modeText') or lv.get('source') or '').strip()
						_slt = str(sd.get('lan_transport') or '').strip()
						_sli = str(sd.get('lan_interface') or '').strip()
						_slip = str(sd.get('lan_local_ip') or '').strip()
						_tmap = {'wifi': 'Wi-Fi', 'wlan': 'Wi-Fi', 'ethernet': 'Ethernet', 'eth': 'Ethernet', 'usb_tethering': 'USB-tethering', 'rndis': 'USB-tethering', 'hotspot': 'Hotspot'}
						_tlbl = _tmap.get(_slt.lower(), _slt)
						_snlbl = f"{_tlbl} • {_sli}" if (_tlbl and _sli) else (_tlbl or _sli)
						with engine.lock:
							engine.server_lan_transport = _slt
							engine.server_lan_interface = _sli
							engine.server_lan_local_ip = _slip
							engine.server_net_label = _snlbl
						pb = sd.get('phone_battery') or {}
						p_lvl = pb.get('level')
						p_chg = ' \u26a1' if pb.get('charging') else ''
						pv_w = lv.get('pvW') if lv.get('pvW') is not None else lv.get('pvTotalW')
						w_str = ''
						ok_w, st_w, bd_w, _, _, _ = invoke_http(f"{base}/api/weather", engine.state, timeout=3.5)
						if ok_w and st_w == 200 and bd_w:
							try:
								wn = (json.loads(bd_w) or {}).get('weather_now') or {}
								tc = wn.get('temperature_c'); wc = int(wn.get('weather_code') or 0)
								if tc is not None:
									wi = '\u2600' if wc in (0,1) else '\u26c5' if wc==2 else '\u2601' if wc in (3,45,48) else '\u2744' if wc in (71,73,75,77,85,86) else '\u26c8' if wc>=95 else '\U0001f327'
									sg = '+' if float(tc) > 0 else ''
									w_str = f"{wi} {sg}{float(tc):.1f}\u00b0C"
							except Exception: pass
						p1 = [inv_n]
						if src_t: p1.append(src_t)
						if pv_w is not None and float(pv_w) > 0: p1.append(f"PV {int(round(float(pv_w)))} \u0412\u0442")
						if w_str: p1.append(w_str)
						l1 = ' \u2022 '.join(p1)
						p2 = []
						if soc_v is not None: p2.append(f"\u0410\u041a\u0411: {int(round(float(soc_v)))}%" + (f" ({float(bat_v):.1f} \u0412)" if bat_v else ''))
						if p_lvl is not None: p2.append(f"\u0421\u0435\u0440\u0432\u0435\u0440: {int(round(float(p_lvl)))}%{p_chg}")
						hw_txt = l1 + ('\n' + ' \u2022 '.join(p2) if p2 else '')
				except Exception: pass
			with engine.lock:
				engine.server_hw_status = hw_txt
				engine.server_logo_bytes = raw_bytes if raw_bytes else _C
				engine.server_logo_url = base if raw_bytes else ''
				engine.server_logo_sig = (base, len(raw_bytes)) if raw_bytes else _C
		except Exception:
			with engine.lock:
				engine.server_logo_bytes = _C
				engine.server_logo_sig = _C
	_th = threading.Thread(target=_worker, daemon=_A)
	_th.start()
	if wait_timeout and wait_timeout > 0:
		_th.join(timeout=wait_timeout)


def _is_internet_server(url):
	try:
		U=urlparse((url or'').strip().rstrip('!').rstrip('/'));C=(U.hostname or'').strip().lower()
		if not C or C=='localhost'or C.endswith(('.local','.lan','.home','.internal')):return _B
		try:
			I=ipaddress.ip_address(C);return not(I.is_private or I.is_loopback or I.is_link_local or I.is_reserved or I.is_multicast)
		except ValueError:pass
		return _F in C
	except Exception:return _B
def run_connect_task(engine,raw_url,force_skip=_B):
	A=engine;from core.backup import run_backup_task as L
	if A.is_running:return
	A.is_running=_A;A.set_pill('Підключення...',_S);E=_B;A._op_t0=time.monotonic();_nstage(A,'Підключення до сервера')
	try:
		B,M=normalize_server_url(raw_url);H=force_skip or M
		if not B:A.log('Введіть IP-адресу або домен сайту перед підключенням!',_O);A.set_pill('Не вказано адресу',_L);return
		F=urlparse(B);C=F.hostname or B;D=F.port or(443 if F.scheme==_M else 18899)
		if H:A.state[_G]=B;apply_server_auth(A.state,B);commit_state(A.state);A.diag_net=f"{C}:{D} (БЕЗ ПЕРЕВІРКИ)";A.diag_ping='Пропущено';A.set_pill('Збережено (!)',_I);A.log(f"Адресу збережено без перевірки: {B}",_O);A.set_progress(100,'Сервер збережено');E=_A
		else:
			_nstage(A,'Перевірка сайту та HGM');A.set_progress(_C,f"Перевірка сайту та HGM ({C}:{D})...");N,I,J,K,G=verify_host_and_hgm(A,B)
			if not N:A.log(J,_L);A.diag_net=f"{C}:{D} ({I})";A.diag_ping='Помилка перевірки';A.set_pill('Не є сервером HGM'if I==_W else'Сайт недоступний',_L);A.set_progress(0,J);return
			A.state[_G]=B;apply_server_auth(A.state,B);commit_state(A.state);A.diag_net=f"{C}:{D} (ОНЛАЙН)";A.diag_ping=f"TCP {K} мс | API {G} мс";A.set_pill(f"ОНЛАЙН | {G} мс",_I);A.log(f"\u041f\u0456\u0434\u043a\u043b\u044e\u0447\u0435\u043d\u043e \u0434\u043e HomeGrid Monitor: {B} (TCP: {K} \u043c\u0441, API: {G} \u043c\u0441)",_I);A.set_progress(100,'Підключення успішне');E=_A
	finally:
		with A.lock:A.is_running=_B;A.indeterminate=_B
	if E and '--lite' not in sys.argv:
		_sh=list(A.state.get(_V)or[]);(B not in _sh)and _sh.insert(0,B);A.state[_V]=_sh[:12];commit_state(A.state);fetch_server_inverter_image(A,A.state[_G],wait_timeout=0.0 if SILENT_MODE else 3.5)
	if E and not SILENT_MODE:
		try:
			import shutil as _sh_c
			_bd=A.state.get('backup_dir')or'.';_zc,_zm,_=A.get_storage_stats()
			_eb=max(268435456,int((_zm/max(1,_zc))*1048576*2)if(_zc>0 and _zm>0)else 268435456)
			if os.path.isdir(_bd)and _sh_c.disk_usage(_bd).free<_eb:
				from core.gfs import apply_gfs_cleanup as _c_ac,compute_gfs_plan as _c_ad
				_,_,_c_del=_c_ad(A.state)
				if _c_del:
					_c_rm,_,_=_c_ac(A,skip_prompt=_B,sync_cloud=_B)
					if _c_rm>0:time.sleep(0.5);A._archive_snapshot_cache_time=0;A._chart_rev=getattr(A,'_chart_rev',0)+1
				_fr_c=_sh_c.disk_usage(_bd).free
				if _fr_c<_eb:
					_m_sp=f"\u041d\u0435\u0434\u043e\u0441\u0442\u0430\u0442\u043d\u044c\u043e \u0432\u0456\u043b\u044c\u043d\u043e\u0433\u043e \u043c\u0456\u0441\u0446\u044f \u043d\u0430 \u0434\u0438\u0441\u043a\u0443 ({_fr_c/1048576.:.1f} \u041c\u0411, \u043f\u043e\u0442\u0440\u0456\u0431\u043d\u043e ~{_eb/1048576.:.0f} \u041c\u0411). \u0420\u0435\u0437\u0435\u0440\u0432\u043d\u0435 \u043a\u043e\u043f\u0456\u044e\u0432\u0430\u043d\u043d\u044f \u0441\u043a\u0430\u0441\u043e\u0432\u0430\u043d\u043e."
					A.log(_m_sp,_O);A.ask_modal('alert','\u041d\u0435\u0434\u043e\u0441\u0442\u0430\u0442\u043d\u044c\u043e \u043c\u0456\u0441\u0446\u044f \u043d\u0430 \u0434\u0438\u0441\u043a\u0443',_m_sp);return
		except Exception:0
		if A.ask_modal('confirm','Сервер підключено',f"Успішно підключено до {A.state[_G]}. Виконати резервне копіювання зараз?",default_val={'internet':_is_internet_server(B),'server':B}):L(A,A.state[_G],H)
def run_scan_task(engine):
	J='backup';A=engine;from core.backup import run_backup_task as K
	if A.is_running:return
	A.is_running=_A;A.set_pill('Пошук в LAN...',_S);C=[];A._op_t0=time.monotonic();_nstage(A,'Пошук серверів у LAN')
	try:
		B=scan_lan_servers(A)
		if not B:A.log('Сервери HomeGrid Monitor у мережі не знайдено.',_L);A.set_pill('Не знайдено',_L);A.set_progress(0,'Сервер не знайдено')
		else:
			C=[(f"http://{A}:18899",B,C)for(A,B,C)in B];A.discovered_servers=C;F,L,G=B[0];H=f"http://{F}:18899";A.state[_G]=H;apply_server_auth(A.state,H);A.diag_net=f"{F}:18899 (ОНЛАЙН)";A.diag_ping=f"TCP {L} мс | API {G} мс"
			if len(B)==1:A.set_pill(f"ОНЛАЙН | {G} мс",_I);A.set_progress(100,f"Знайдено сервер: {H}")
			else:A.log(f"Сканування завершено. Всього знайдено серверів: {len(B)} шт.",_R);A.set_pill(f"Знайдено: {len(B)}",_I);A.set_progress(100,f"Знайдено {len(B)} серверів у мережі")
	finally:
		with A.lock:A.is_running=_B;A.indeterminate=_B
	if C and not SILENT_MODE:
		E=A.ask_modal('lan_found','Виявлені сервери в мережі','',default_val=C)
		if isinstance(E,dict):
			D=E.get('url','');I=E.get('action','')
			if D:
				A.state[_G]=D;apply_server_auth(A.state,D)
				if I in('save',J):commit_state(A.state);A.log(f"Сервер {D} збережено у «Історія».",_I)
				if I==J:K(A,D,_B)
