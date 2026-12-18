# patch-id: fix-dark-start-btn-and-bat-i18n-4.41.16
# patch-id: center-start-button-distinction-4.41.15
# patch-id: disk-half-arc-ticks-4.41.12
# patch-id: arc-gauge-radial-ticks-4.41.11
# patch-id: compact-log-taller-chart-4.41.8
# patch-id: ui-polish-gauges-i18n-4.41.7
# patch-id: responsive-scaled-gauges-4.41-p1
# patch-id: gauge-bottom-padding-polish-4.40.1-p1
# patch-id: disk-arc-and-elapsed-sec-4.40-p1
# patch-id: center-start-gauge-4.38-p1
# patch-id: disk-half-arc-no-cpu-4.37-p1
# patch-id: gauge-lan-wan-scale-4.36.1-p1
# patch-id: arc-gauge-variant-a-states-4.34-p1
# patch-id: arc-gauge-pct-progress-4.32.1-p1
# patch-id: arc-gauges-pbar-4.32-p1
# patch-id: rounded-ui-4.30-p1c
# patch-id: rounded-ui-4.30-p1b
# patch-id: pingpong-and-3stage-1-100-3.83
# patch-id: force-tall-pbar-and-grid-2.74
# [ФАЙЛ: gui/widgets.py (v2.15 | 04.12.2026 13:05) — ИНДИКАТОР ПРОГРЕССА (V8 + LITE)]
_W='hidden'
_V='#1d6ef2'
_U='Segoe UI'
_T='all'
_S='disabled'
_R='#f1f5f9'
_Q='border'
_P='bold'
_O='<Button-1>'
_N='#94a3b8'
_M='#1e293b'
_L='#23314d'
_K='normal'
_J='inp_bg'
_I='left'
_H='text'
_G=False
_F='#131c2e'
_E='muted'
_D='card'
_C='panel'
_B='hand2'
_A=None
import math,sys,time,tkinter as tk
from core.i18n import tr
from gui.styles import THEMES
PBAR_FROM='#2563eb'
PBAR_TO='#10b981'
STRIPS=60
LITE_CHARS=36
_BUTTON_FIT_CACHE={}
MONO='Menlo'if sys.platform=='darwin'else'DejaVu Sans Mono'if sys.platform.startswith('linux')else'Consolas'
class HomeGridToggle(tk.Frame):
	def __init__(A,parent,variable,command=_A,compact=_G,on_text='Увімкнено',off_text='Вимкнено',palette=_A,font_fam=_U,font_sz=10):
		B=font_sz;A.var=variable;A.cmd=command;A.compact=bool(compact);A.on_text=on_text;A.off_text=off_text;A._fam=font_fam;A._fs=B;A._state=_K;A._pal=palette or{_C:_F,_D:_F,_J:_L,_Q:_M,_H:_R,_E:_N,'blue':_V};super().__init__(parent,bg=A._pal.get(_D,_F),bd=0,highlightthickness=0)
		if A.compact:D,E=max(36,int(B*3.4)),max(20,int(B*1.9));A.cv=tk.Canvas(A,width=D,height=E,bg=A._pal.get(_C,_F),highlightthickness=0,bd=0,cursor=_B);A.cv.pack();A.cv.bind(_O,A._on_click_compact)
		else:
			A.r_on=tk.Frame(A,bg=A._pal[_D],cursor=_B);A.r_on.pack(fill='x',pady=(2,4));A.cv_on=tk.Canvas(A.r_on,width=22,height=22,bg=A._pal[_D],highlightthickness=0,bd=0,cursor=_B);A.cv_on.pack(side=_I,padx=(0,8));A.lbl_on=tk.Label(A.r_on,text=A.on_text,bg=A._pal[_D],fg=A._pal[_H],font=(A._fam,A._fs),cursor=_B);A.lbl_on.pack(side=_I);A.sep=tk.Frame(A,height=1,bg=A._pal.get(_Q,_M));A.sep.pack(fill='x',pady=2);A.r_off=tk.Frame(A,bg=A._pal[_D],cursor=_B);A.r_off.pack(fill='x',pady=(4,2));A.cv_off=tk.Canvas(A.r_off,width=22,height=22,bg=A._pal[_D],highlightthickness=0,bd=0,cursor=_B);A.cv_off.pack(side=_I,padx=(0,8));A.lbl_off=tk.Label(A.r_off,text=A.off_text,bg=A._pal[_D],fg=A._pal[_H],font=(A._fam,A._fs),cursor=_B);A.lbl_off.pack(side=_I)
			for C in(A.r_on,A.cv_on,A.lbl_on):C.bind(_O,lambda _e:A._set_val(True))
			for C in(A.r_off,A.cv_off,A.lbl_off):C.bind(_O,lambda _e:A._set_val(_G))
		A.redraw()
	def _on_click_compact(A,_e=_A):
		if A._state!=_S:A._set_val(not bool(A.var.get()))
	def _set_val(A,val):
		if A._state==_S:return
		A.var.set(bool(val));A.redraw()
		if callable(A.cmd):A.cmd()
	def apply_style(A,palette=_A,state=_A,on_text=_A,off_text=_A,font_fam=_A,font_sz=_A):
		G=font_sz;F=font_fam;E=off_text;D=on_text;C=state;B=palette
		if B:A._pal=B
		if C:A._state=C
		if D is not _A:A.on_text=D
		if E is not _A:A.off_text=E
		if F:A._fam=F
		if G:A._fs=G
		A.redraw()
	def redraw(A):
		P='#64748b';C=A._pal;D=bool(A.var.get());G=C.get('blue',_V)
		if A.compact:N=C.get(_C,_F);A.configure(bg=N);A.cv.configure(bg=N,cursor=''if A._state==_S else _B);A.cv.delete(_T);E,K=int(A.cv.cget('width')),int(A.cv.cget('height'));B=(K-4)//2;L=G if D else C.get(_J,_L);H=G if D else C.get(_E,P);A.cv.create_arc(2,2,2+B*2,2+B*2,start=90,extent=180,fill=L,outline=H);A.cv.create_arc(E-2-B*2,2,E-2,2+B*2,start=270,extent=180,fill=L,outline=H);A.cv.create_rectangle(2+B,2,E-2-B,2+B*2,fill=L,outline='');A.cv.create_line(2+B,2,E-2-B,2,fill=H);A.cv.create_line(2+B,2+B*2,E-2-B,2+B*2,fill=H);O=E-4-B if D else 4+B;I=max(4,B-3);A.cv.create_oval(O-I,K//2-I,O+I,K//2+I,fill='#ffffff'if D else C.get(_E,_N),outline='');return
		J=C.get(_D,_F);A.configure(bg=J);A.sep.configure(bg=C.get(_Q,_M))
		for(Q,F,R,M,S)in((A.r_on,A.cv_on,A.lbl_on,D,A.on_text),(A.r_off,A.cv_off,A.lbl_off,not D,A.off_text)):
			Q.configure(bg=J);F.configure(bg=J);R.configure(text=S,bg=J,fg=C.get(_H,_R)if M else C.get(_E,_N),font=(A._fam,A._fs,_P if M else _K));F.delete(_T)
			if M:F.create_oval(2,2,20,20,outline=G,width=2,fill=C.get(_J,_L));F.create_oval(6,6,16,16,fill=G,outline='')
			else:F.create_oval(2,2,20,20,outline=C.get(_E,P),width=2,fill=C.get(_J,_L))
def make_ui_icons(sz,fg_hex,accent_hex):
	I=fg_hex;D=accent_hex
	try:from PIL import Image as J,ImageDraw as L,ImageTk as M
	except Exception:return{}
	K,A=max(14,int(sz)),max(14,int(sz))*2;C=max(2,A//10);F={}
	def G():B=J.new('RGBA',(A,A),(0,0,0,0));return B,L.Draw(B)
	def H(im):return M.PhotoImage(im.resize((K,K),J.LANCZOS))
	E,B=G();B.ellipse([3,3,A-4,A-4],outline=I,width=C);B.line([A//2,A//4,A//2,A//2,A*3//4,A//2],fill=I,width=C);F['hist']=H(E);E,B=G();B.polygon([(A//2,3),(A-4,A//4),(A*4//5,A*3//4),(A//2,A-3),(A//5,A*3//4),(4,A//4)],outline=D,width=C);F['shield']=H(E);E,B=G();B.ellipse([A//4,A//4,A*3//4,A*3//4],outline=D,width=C);B.ellipse([A*2//5,A*2//5,A*3//5,A*3//5],fill=D);F['gear']=H(E);E,B=G();B.ellipse([A//4,A//5,A*3//4,A*3//4],outline=D,width=C);B.ellipse([3,A*2//5,A//2,A*4//5],outline=D,width=C);B.ellipse([A//2,A*2//5,A-4,A*4//5],outline=D,width=C);B.line([A//4,A*4//5,A*3//4,A*4//5],fill=D,width=C);F['cloud']=H(E);return F
class SidebarNavItem(tk.Frame):
	def __init__(A,parent,icon_img,icon_fallback,label_text,on_click,palette,font_fam=_U,font_sz=10,height_px=40):
		E=font_sz;D=font_fam;C=icon_img;B=palette;A._pal=B;A._on_click=on_click;A._active=_G;A._fam=D;A._fs=E;super().__init__(parent,bg=B[_C],height=height_px,cursor=_B,bd=0,highlightthickness=0);A.pack_propagate(_G);A.inner=tk.Frame(A,bg=B[_C],padx=12,cursor=_B);A.inner.pack(fill='both',expand=True)
		if C is not _A:A.lbl_ico=tk.Label(A.inner,image=C,bg=B[_C],cursor=_B);A.lbl_ico._img_ref=C
		else:A.lbl_ico=tk.Label(A.inner,text=icon_fallback,width=2,anchor='center',bg=B[_C],fg=B[_E],font=(D,E,_P),cursor=_B)
		A.lbl_ico.pack(side=_I,padx=(0,8));A.lbl_txt=tk.Label(A.inner,text=label_text,anchor='w',bg=B[_C],fg=B[_H],font=(D,E),cursor=_B);A.lbl_txt.pack(side=_I,fill='x',expand=True)
		for F in(A,A.inner,A.lbl_ico,A.lbl_txt):F.bind(_O,A._handle_click);F.bind('<Enter>',A._on_enter);F.bind('<Leave>',A._on_leave)
	def _handle_click(A,_e=_A):
		if callable(A._on_click):A._on_click()
	def _on_enter(A,_e=_A):
		if not A._active:
			B=A._pal.get(_D,'#182338')
			for C in(A,A.inner,A.lbl_ico,A.lbl_txt):C.configure(bg=B)
	def _on_leave(A,_e=_A):
		if not A._active:
			B=A._pal.get(_C,_F)
			for C in(A,A.inner,A.lbl_ico,A.lbl_txt):C.configure(bg=B)
	def set_active(A,is_active,text_override=_A):
		B=text_override;A._active=bool(is_active)
		if B is not _A:A.lbl_txt.configure(text=B)
		D='#1c2a44'if A._active and A._pal.get('bg')=='#0b1220'else A._pal.get(_J)if A._active else A._pal.get(_C);C=A._pal.get('cyan','#60a5fa')if A._active else A._pal.get(_H,_R)
		for E in(A,A.inner,A.lbl_ico,A.lbl_txt):E.configure(bg=D)
		A.lbl_txt.configure(fg=C,font=(A._fam,A._fs,_P if A._active else _K))
		if not hasattr(A.lbl_ico,'_img_ref'):A.lbl_ico.configure(fg=C if A._active else A._pal.get(_E,_N))
class StyledProgressBar(tk.Canvas):
	def __init__(A,parent,height=20,**B):super().__init__(parent,height=height,highlightthickness=0,bd=0,**B);A.pct=0;A.indet=_G;A.lite_mode=_G;A.theme=THEMES['dark'];A.lang='en';A._phase=0;A._strips=[];A._text=_A;A._cw=A._ch=0;A.bind('<Configure>',lambda e:A._rebuild())
	def set_state(A,pct,indet,style_name,lite_mode,theme,status_lbl='',lang='en'):
		B=theme;A.lang=lang or'en';A.pct=max(0,min(100,int(pct or 0)));A.indet=bool(indet)
		if A.indet:A._phase=(A._phase+1)%36
		C=bool(lite_mode)
		if C!=A.lite_mode or B!=A.theme or A._cw==0 or abs(A.winfo_height()-A._ch)>2:A.lite_mode=C;A.theme=B;A._rebuild();return
		A._update()
	def _rebuild(A):
		A.delete(_T);A._strips=[];A._text=_A;E=max(10,A.winfo_width());C=max(10,A.winfo_height());A._cw,A._ch=E,C
		if A.lite_mode:A.configure(bg=A.theme['bg']);L=max(11,min(18,C//3));A._text=A.create_text(4,C//2,anchor='w',text='',fill=A.theme['cyan'],font=(MONO,L,_P))
		else:
			A.configure(bg=A.theme.get('pbar_bg',_M));A.create_rectangle(0,0,E-1,C-1,outline=A.theme.get('pbar_brd','#475569'),width=1);B=A.winfo_rgb(A.theme.get('pbar_from',PBAR_FROM));F=A.winfo_rgb(A.theme.get('pbar_to',PBAR_TO));G=E-4;D=max(1,min(G,STRIPS))
			for H in range(D):I=H/max(1,D-1);M=int((B[0]+(F[0]-B[0])*I)/256);N=int((B[1]+(F[1]-B[1])*I)/256);O=int((B[2]+(F[2]-B[2])*I)/256);J=2+G*H//D;K=2+G*(H+1)//D;P=A.create_rectangle(J,2,K,C-2,fill=f"#{M:02x}{N:02x}{O:02x}",outline='',state=_W);A._strips.append((J,K,P))
		A._update()
	def _update(A):
		if A.lite_mode:
			if A._text is _A:return
			if A.indet:
				_span=LITE_CHARS-5;_pos=A._phase if A._phase<=_span else(2*_span-A._phase);_pos=max(0,min(_span,_pos));G=['-']*LITE_CHARS
				for M in range(5):G[_pos+M]='#'
				H=f"[{''.join(G)}] ..."
			else:I=int(round(A.pct/1e2*LITE_CHARS));H=f"[{'#'*I}{'-'*(LITE_CHARS-I)}] {A.pct:3d}%"
			A.itemconfigure(A._text,text=H);return
		C,N=A._cw,A._ch
		if A.indet:E=max(44,int(C*.26));_t=A._phase/18. if A._phase<=18 else(36-A._phase)/18.;B=int(2+_t*max(1,C-4-E));D=B+E
		else:B=2;D=2+int((C-4)*A.pct/1e2)
		B,D=max(2,B),min(C-2,D)
		for(O,P,F)in A._strips:
			J,K=max(O,B),min(P,D)
			if K>J:A.coords(F,J,2,K,N-2);A.itemconfigure(F,state=_K)
			else:A.itemconfigure(F,state=_W)
def _draw_rrect(cv,x1,y1,x2,y2,r,fill='',outline='',width=1,tags='rr'):
	w=max(1,x2-x1);h=max(1,y2-y1);r=max(0,min(r,w//2,h//2))
	if r<=1:return cv.create_rectangle(x1,y1,x2,y2,fill=fill,outline=outline,width=width,tags=tags)
	pts=[x1+r,y1,x2-r,y1,x2,y1,x2,y1+r,x2,y2-r,x2,y2,x2-r,y2,x1+r,y2,x1,y2,x1,y2-r,x1,y1+r,x1,y1]
	return cv.create_polygon(pts,smooth=True,splinesteps=16,fill=fill,outline=outline,width=width,tags=tags)
class RoundedPanel(tk.Frame):
	def __init__(A,parent,padx=10,pady=6,radius=12,**kw):
		for _k in('bd','highlightthickness','relief'):kw.pop(_k,None)
		super().__init__(parent,bd=0,highlightthickness=0,**kw)
		A._rad=radius;A._px=padx;A._py=pady;A._bg='#11192b';A._brd='#334463';A._outer='#090e1a';A._bw=1;A._lite=False
		A._cv=tk.Canvas(A,bd=0,highlightthickness=0);A._cv.place(x=0,y=0,relwidth=1,relheight=1)
		A.body=tk.Frame(A,bd=0,highlightthickness=0);A.body.pack(fill='both',expand=True,padx=padx+2,pady=pady+2)
		A._cv.bind('<Configure>',lambda _e:A._redraw())
	def configure(A,**kw):
		upd=False
		for k,attr in(('bg','_bg'),('highlightbackground','_brd'),('outer_bg','_outer')):
			if k in kw:setattr(A,attr,kw.pop(k));upd=True
		if 'bd' in kw:A._bw=max(1,int(kw.pop('bd')or 1));upd=True
		if 'relief' in kw:A._lite=(kw.pop('relief')=='solid'and A._bw>=2);upd=True
		if 'padx' in kw:A._px=int(kw.pop('padx'));upd=True
		if 'pady' in kw:A._py=int(kw.pop('pady'));upd=True
		if upd:
			super().configure(bg=A._outer);A._cv.configure(bg=A._outer);A.body.configure(bg=A._bg)
			A.body.pack_configure(padx=A._px+2,pady=A._py+2);A._redraw()
		if kw:super().configure(**kw)
	config=configure
	def _redraw(A):
		A._cv.delete('rr');w=A._cv.winfo_width();h=A._cv.winfo_height()
		if w>=4 and h>=4:_draw_rrect(A._cv,0,0,w-1,h-1,0 if A._lite else A._rad,fill=A._bg,outline=A._brd,width=A._bw,tags='rr')
def _draw_pill(cv,x1,y1,x2,y2,fill='',outline='',width=1,tags='rb'):
	w=max(1.0,x2-x1);h=max(1.0,y2-y1);r=max(1.0,min(w/2.0,h/2.0));n=max(12,min(48,int(r*2.0)))
	pts=[];cxr=x2-r;cxl=x1+r;cy=y1+r
	for i in range(n+1):
		a=-math.pi/2.0+math.pi*i/n;pts.extend((cxr+r*math.cos(a),cy+r*math.sin(a)))
	for i in range(n+1):
		a=math.pi/2.0+math.pi*i/n;pts.extend((cxl+r*math.cos(a),cy+r*math.sin(a)))
	return cv.create_polygon(pts,fill=fill,outline=outline,width=width,tags=tags)
def _color_rgb(widget, color):
	try:
		c=str(color or'').strip()
		if c.startswith('#'):
			h=c[1:]
			if len(h)==3:h=''.join(ch*2 for ch in h)
			if len(h)>=6:return int(h[0:2],16),int(h[2:4],16),int(h[4:6],16)
		r,g,b=widget.winfo_rgb(c)
		return r//256,g//256,b//256
	except Exception:return _A
def _color_mix(widget,c1,c2,alpha):
	a=_color_rgb(widget,c1);b=_color_rgb(widget,c2)
	if a is _A or b is _A:return c1
	return '#%02x%02x%02x'%tuple(int(round(x*(1.0-alpha)+y*alpha))for x,y in zip(a,b))
def _color_dark(widget,color):
	a=_color_rgb(widget,color)
	if a is _A:return True
	return(0.299*a[0]+0.587*a[1]+0.114*a[2])<140.0
class AppleButton(tk.Canvas):
	_apple_button=True
	def __init__(A,parent,text='',command=_A,font=(_U,10),padx=12,pady=4,radius=9,bg=_A,fg=_A,**kw):
		super().__init__(parent,bd=0,highlightthickness=0,cursor=_B)
		A._text_opt=''if text is _A else str(text);A._txt=A._text_opt;A._var=_A;A._var_trace=_A
		A._cmd=command;A._font=font or(_U,10);A._px=max(0,int(padx or 0));A._py=max(0,int(pady or 0));A._radius=radius
		try:_pbg=str(parent.cget('bg'))
		except Exception:_pbg=_F
		A._pbg=_pbg
		_dk=_color_dark(A,_pbg)
		A._bg=str(bg)if bg is not _A else('#1e2b45'if _dk else'#ffffff')
		A._fg=str(fg)if fg is not _A else('#f1f5f9'if _dk else'#0f172a')
		_has_abg=kw.get('activebackground',_A)not in(_A,'')
		A._abg_explicit=bool(_has_abg);A._abg=str(kw.pop('activebackground','')or'');A._afg=str(kw.pop('activeforeground','')or'')
		A._dfg=kw.pop('disabledforeground',_A);A._dfg=str(A._dfg)if A._dfg not in(_A,'')else''
		A._brd=str(kw.pop('highlightbackground','')or'');A._bw=int(kw.pop('bd',0)or 0)
		A._state=str(kw.pop('state',_K)or _K);A._cursor=kw.pop('cursor',_B)or _B
		A._width_chars=kw.pop('width',_A);A._height_chars=kw.pop('height',_A)
		A._scale=1.0;A._down=_G;A._hov=_G;A._anim_after=_A;A._anim_start=1.0;A._anim_t0=0.0;A._anim_kind='';A._fit_w=0;A._fit_h=0;A._margin=2.0
		var=kw.pop('textvariable',_A)
		if var is not _A:A._set_variable(var)
		for _ig in('relief','highlightthickness','highlightcolor','takefocus','anchor','justify','wraplength','repeatdelay','repeatinterval','default','underline','overrelief','offvalue','onvalue','image','compound','bitmap','foreground','background'):
			kw.pop(_ig,_A)
		if kw:
			try:super().configure(**kw)
			except Exception:0
		A._fit_size();A._redraw()
		A.bind('<Configure>',lambda _e:A._redraw());A.bind('<Enter>',A._on_in);A.bind('<Leave>',A._on_out)
		A.bind('<ButtonPress-1>',A._on_press);A.bind('<ButtonRelease-1>',A._on_release);A.bind('<Destroy>',lambda _e:A._cancel_anim())
	@staticmethod
	def _font_measure(font,text):
		import tkinter.font as _tf
		try:
			f=_tf.Font(font=font)if isinstance(font,tuple)else font
			return f.measure(text),f.metrics('linespace'),f.measure('0')
		except Exception:return max(24,len(text)*8),18,8
	def _fit_size(A):
		text=str(A._display_text()or'');padx=int(A._px);pady=int(A._py);key=(text,repr(A._font),padx,pady,repr(A._width_chars),repr(A._height_chars));cached=_BUTTON_FIT_CACHE.get(key)
		if cached is not _A:A._fit_w,A._fit_h=cached
		else:
			tw,th,cw=A._font_measure(A._font,text);w=max(32,int(tw+padx*2+8));h=max(26,int(th+pady*2+6))
			try:
				if A._width_chars not in(_A,''):w=max(w,int(float(A._width_chars))*max(6,cw)+padx*2+8)
				if A._height_chars not in(_A,''):h=max(h,int(float(A._height_chars))*max(10,th)+pady*2+6)
			except Exception:0
			if len(_BUTTON_FIT_CACHE)>512:_BUTTON_FIT_CACHE.clear()
			_BUTTON_FIT_CACHE[key]=(w,h);A._fit_w,A._fit_h=w,h
		super().configure(width=A._fit_w,height=A._fit_h)
	def _display_text(A):
		if A._var is not _A:
			try:return str(A._var.get())
			except Exception:return A._txt
		return A._txt
	def _set_variable(A,var):
		if A._var_trace is not _A and A._var is not _A:
			try:A._var.trace_remove('write',A._var_trace)
			except Exception:0
		A._var=var;A._var_trace=_A
		if var is not _A:
			try:A._var_trace=var.trace_add('write',lambda *_a:A._var_changed())
			except Exception:
				try:A._var_trace=var.trace('w',lambda *_a:A._var_changed())
				except Exception:A._var_trace=_A
		A._var_changed()
	def _var_changed(A):
		if A._var is not _A:
			try:A._txt=str(A._var.get())
			except Exception:0
		else:A._txt=A._text_opt
		try:
			if A.winfo_exists():A._fit_size();A._redraw()
		except Exception:0
	def configure(A,**kw):
		if not kw:return _A
		fit=_G;redraw=_G
		for k,v in list(kw.items()):
			if k=='text':
				A._text_opt=''if v is _A else str(v)
				if A._var is _A:A._txt=A._text_opt
				fit=_D;redraw=_D;kw.pop(k)
			elif k=='font':
				if v is not _A:A._font=v
				fit=_D;redraw=_D;kw.pop(k)
			elif k=='padx':A._px=max(0,int(v or 0));fit=_D;kw.pop(k)
			elif k=='pady':A._py=max(0,int(v or 0));fit=_D;kw.pop(k)
			elif k=='radius':A._radius=v;kw.pop(k)
			elif k in('bg','background'):A._bg=str(v);redraw=_D;kw.pop(k)
			elif k in('fg','foreground'):A._fg=str(v);redraw=_D;kw.pop(k)
			elif k=='activebackground':A._abg=str(v or'');A._abg_explicit=bool(v);redraw=_D;kw.pop(k)
			elif k=='activeforeground':A._afg=str(v or'');redraw=_D;kw.pop(k)
			elif k=='disabledforeground':A._dfg=str(v)if v not in(_A,'')else'';redraw=_D;kw.pop(k)
			elif k=='highlightbackground':A._brd=str(v or'');redraw=_D;kw.pop(k)
			elif k in('bd','borderwidth'):A._bw=int(v or 0);redraw=_D;kw.pop(k)
			elif k=='state':
				nv=str(v or _K)
				if nv!=A._state:
					A._state=nv
					if nv==_S:A._down=_G;A._cancel_anim();A._scale=1.0
					redraw=_D
				kw.pop(k)
			elif k=='command':A._cmd=v;kw.pop(k)
			elif k=='textvariable':A._set_variable(v);fit=_D;redraw=_D;kw.pop(k)
			elif k=='width':A._width_chars=v;fit=_D;kw.pop(k)
			elif k=='height':A._height_chars=v;fit=_D;kw.pop(k)
			elif k=='cursor':A._cursor=v or _B;redraw=_D;kw.pop(k)
			elif k in('relief','highlightthickness','highlightcolor','takefocus','anchor','justify','wraplength','repeatdelay','repeatinterval','default','underline','overrelief','offvalue','onvalue','image','compound','bitmap'):kw.pop(k)
		if kw:
			try:super().configure(**kw);redraw=_D
			except Exception:0
		if fit:A._fit_size()
		if redraw or fit:A._redraw()
	config=configure
	def keys(A):
		try:return list(super().keys())+['text','state','bg','fg','activebackground','activeforeground','disabledforeground','highlightbackground','bd','command','font','padx','pady','width','height','cursor','textvariable']
		except Exception:return ['text','state','bg','fg']
	def cget(A,key):
		k=str(key)
		if k=='text':return A._txt
		if k=='state':return A._state
		if k in('bg','background'):return A._bg
		if k in('fg','foreground'):return A._fg
		if k=='activebackground':return A._abg
		if k=='activeforeground':return A._afg
		if k=='disabledforeground':return A._dfg
		if k=='highlightbackground':return A._brd
		if k in('bd','borderwidth'):return A._bw
		if k=='command':return A._cmd
		if k=='font':return A._font
		if k=='padx':return A._px
		if k=='pady':return A._py
		if k=='width':return A._fit_w
		if k=='height':return A._fit_h
		if k=='cursor':return A._cursor
		return super().cget(key)
	def _on_in(A,_e=_A):
		if A._state!=_S and not A._hov:A._hov=_D;A._redraw()
	def _on_out(A,_e=_A):
		if A._hov:A._hov=_G;A._redraw()
	def _on_press(A,e=_A):
		if A._state==_S:return
		A._down=_D;A._start_anim(0.955,'press')
	def _on_release(A,e=_A):
		if not A._down:return
		A._down=_G;inside=_D
		if e is not _A:
			try:inside=(0<=e.x<max(1,A.winfo_width())and 0<=e.y<max(1,A.winfo_height()))
			except Exception:inside=_D
		A._start_anim(1.0,'release')
		if inside and A._state!=_S and callable(A._cmd):A._cmd()
	def _on_click(A,_e=_A):
		if A._state!=_S and callable(A._cmd):A._cmd()
	def _cancel_anim(A):
		if A._anim_after is not _A:
			try:A.after_cancel(A._anim_after)
			except Exception:0
			A._anim_after=_A
	def _start_anim(A,target,kind):
		A._cancel_anim();A._anim_start=A._scale;A._anim_t0=time.monotonic();A._anim_kind=kind;A._anim_target=target;A._anim_step()
	def _anim_step(A):
		A._anim_after=_A
		try:
			if not A.winfo_exists():return
			t=max(0.0,time.monotonic()-A._anim_t0)
			if A._anim_kind=='press':
				dur=0.085;p=min(1.0,t/dur);e=1.0-(1.0-p)**3;A._scale=A._anim_start+(A._anim_target-A._anim_start)*e;A._redraw()
				if p<1.0:A._anim_after=A.after(15,A._anim_step)
				return
			delta=A._anim_start-1.0;decay=8.0;omega=30.0
			osc=math.exp(-decay*t)*(math.cos(omega*t)+(decay/omega)*math.sin(omega*t))
			A._scale=1.0+delta*osc
			if t<0.045 or(t<0.55 and abs(delta*osc)>0.00045):
				A._redraw();A._anim_after=A.after(15,A._anim_step)
			else:A._scale=1.0;A._redraw()
		except Exception:
			A._anim_after=_A;A._scale=1.0
	def _redraw(A):
		try:pbg=str(A.master.cget('bg'))
		except Exception:pbg=_F
		A._pbg=pbg
		try:super().configure(bg=pbg,cursor=''if A._state==_S else A._cursor)
		except Exception:0
		try:A.delete('rb')
		except Exception:return
		w=max(int(A._fit_w or 0),A.winfo_width());h=max(int(A._fit_h or 0),A.winfo_height())
		if w<4 or h<4:return
		dis=(A._state==_S);base=A._bg
		if A._abg_explicit and A._abg:act=A._abg
		else:act=_color_mix(A,base,'#ffffff',0.10)if _color_dark(A,base)else _color_mix(A,base,'#000000',0.06)
		if dis:fill=_color_mix(A,base,pbg,0.58);border=_color_mix(A,A._brd or(_color_mix(A,base,'#ffffff',0.14)if _color_dark(A,base)else _color_mix(A,base,'#000000',0.12)),pbg,0.45);fg=A._dfg or _color_mix(A,A._fg,fill,0.48)
		else:
			fill=act if(A._down or A._hov)else base;border=A._brd or(_color_mix(A,base,'#ffffff',0.14)if _color_dark(A,base)else _color_mix(A,base,'#000000',0.12))
			if A._down and not A._abg_explicit:fill=_color_mix(A,act,'#000000',0.10)
			fg=A._afg if(A._hov or A._down)and A._afg else A._fg
		hl=_color_mix(A,fill,'#ffffff',0.62 if _color_dark(A,fill)else 0.92)
		cx=w/2.0;cy=h/2.0;aw=max(1.0,w-2.0*A._margin);ah=max(1.0,h-2.0*A._margin);sw=max(2.0,aw*A._scale);sh=max(2.0,ah*A._scale)
		x1=cx-sw/2.0;y1=cy-sh/2.0;x2=cx+sw/2.0;y2=cy+sh/2.0;rad=max(1.0,min(sh/2.0,sw/2.0))
		_draw_pill(A,x1,y1,x2,y2,fill=fill,outline=border,width=1,tags='rb')
		_ins=1.0;_r=max(1.0,rad-_ins)
		try:
			A.create_arc(x1+_ins,y1+_ins,x1+_ins+2*_r,y1+_ins+2*_r,start=90,extent=90,style='arc',outline=hl,width=1,tags='rb')
			A.create_arc(x2-_ins-2*_r,y1+_ins,x2-_ins,y1+_ins+2*_r,start=0,extent=90,style='arc',outline=hl,width=1,tags='rb')
			_lx1=x1+_ins+_r;_lx2=x2-_ins-_r
			if _lx2>_lx1+0.5:A.create_line(_lx1,y1+_ins,_lx2,y1+_ins,fill=hl,width=1,tags='rb')
		except Exception:0
		txt=str(A._display_text()or'')
		if txt:A.create_text(cx,cy,text=txt,fill=fg,font=A._font,tags='rb')
RoundedButton=AppleButton
class ArcGauge(tk.Canvas):
	def __init__(A,parent,title='',max_val=15.0,size=140,font_fam=_U,accent='#10b981',command=None,**kw):
		super().__init__(parent,bd=0,highlightthickness=0,**kw)
		A._sz=int(size);A._base_max=max(0.1,float(max_val));A._max=A._base_max;A._pct=0.0;A._val=0.0;A._title=title;A._fam=font_fam
		A._acc=accent;A._state='idle';A._st_txt='';A._vtxt=_A;A._cmd=command;A._hov=_B;A._en=_D
		A._outer='#11192b';A._card='#0b1324';A._brd='#26344d';A._track='#24324a';A._fg='#f8fafc';A._sub='#cbd5e1';A._unit='MB/s'
		super().configure(width=A._sz+20,height=A._sz+42)
		if command is not _A:
			A.bind('<Enter>',lambda _e:(setattr(A,'_hov',_D),A._redraw()));A.bind('<Leave>',lambda _e:(setattr(A,'_hov',_B),A._redraw()))
			A.bind(_O,lambda _e:(A._en and callable(A._cmd)and A._cmd()))
	def set_data(A,val,pct=0.0,title=None,unit=None,palette=None,font_fam=None,size=None,state=None,st_text=None,accent=None,base_max=None,val_text=None,enabled=None):
		A._val=max(0.0,float(val or 0.0));A._pct=max(0.0,min(100.0,float(pct or 0.0)));A._vtxt=val_text
		if enabled is not None:A._en=bool(enabled)
		if base_max is not None and float(base_max)>0 and abs(float(base_max)-A._base_max)>0.01:A._base_max=max(0.1,float(base_max));A._max=A._base_max
		if A._val<=0.01 and A._pct<=0.1:A._max=A._base_max
		elif A._val>A._max*0.85:A._max=round(A._val*1.25,1)
		if title is not None:A._title=title
		if unit is not None:A._unit=unit
		if font_fam:A._fam=font_fam
		if accent:A._acc=accent
		if state is not None:A._state=state
		if st_text is not None:A._st_txt=st_text
		if size and int(size)!=A._sz:A._sz=int(size)
		super().configure(width=A._sz+20,height=A._sz+max(38,int(A._sz*0.29)),cursor=(_B if(A._cmd and A._en)else''))
		if palette:
			A._outer=palette.get('panel','#11192b');A._card=palette.get('card','#0b1324');A._brd=palette.get('border','#26344d')
			A._track='#25334d'if palette.get('bg')=='#090e1a'else'#cbd5e1';A._fg=palette.get('text','#f8fafc');A._sub=palette.get('muted','#94a3b8')
		A._redraw()
	def _grad_arc(A,x1,y1,x2,y2,sa,ext,w,c1,c2,tag):
		steps=max(6,int(abs(ext)//8))
		for i in range(steps):
			t0=i/steps;t1=(i+1)/steps;r=int(c1[0]+(c2[0]-c1[0])*t0);g=int(c1[1]+(c2[1]-c1[1])*t0);b=int(c1[2]+(c2[2]-c1[2])*t0)
			A.create_arc(x1,y1,x2,y2,start=sa-ext*t0,extent=-(ext*(t1-t0)+0.8),style='arc',outline=f'#{r:02x}{g:02x}{b:02x}',width=w,tags=tag)
	def _redraw(A):
		import math
		super().configure(bg=A._outer);A.delete('g');s=A._sz;cw=s+20;ch=s+max(38,int(s*0.29))
		_is_btn=bool(A._cmd is not _A and A._en)
		brd_c=('#34d399'if A._hov else A._acc)if _is_btn else A._brd;bw=2 if _is_btn else 1
		_dk=int(A._card.lstrip('#')[:2],16)<80 if str(A._card).startswith('#')and len(A._card)>=7 else True;_cbg=('#0d2e28'if A._hov else'#091f1d')if(_is_btn and _dk)else(('#dcfce7'if A._hov else'#ecfdf5')if _is_btn else A._card)
		_draw_rrect(A,1,1,cw-2,ch-2,max(11,s//10),fill=_cbg,outline=brd_c,width=bw,tags='g')
		ox=10;oy=max(6,s//22);pad=max(16,int(s*0.155))if A._cmd is not _A else max(14,int(s*0.13));w1=max(6,int(s*0.068));w2=max(4,int(s*0.034));gap=w1//2+w2//2+max(3,s//34)
		x1,y1,x2,y2=ox+pad,oy+pad,ox+s-pad,oy+s-pad;ix1,iy1,ix2,iy2=x1+gap,y1+gap,x2-gap,y2-gap;sa=225.0;sp=270.0
		_gcx=(x1+x2)/2.0;_gcy=(y1+y2)/2.0;_gr_out=(x2-x1)/2.0+w1/2.0+max(2,int(s*0.014))
		for _ti in range(41):
			_tt=_ti/40.0;_ta=math.radians(sa-sp*_tt);_cs,_sn=math.cos(_ta),-math.sin(_ta)
			_maj=(_ti%10==0);_med=(_ti%5==0)
			_tl=max(4,int(s*0.036))if _maj else(max(3,int(s*0.024))if _med else max(2,int(s*0.015)))
			_tc=(A._acc if _is_btn else A._fg)if _maj else A._sub;_tw=1.6 if _maj else 1.0
			A.create_line(_gcx+_gr_out*_cs,_gcy+_gr_out*_sn,_gcx+(_gr_out+_tl)*_cs,_gcy+(_gr_out+_tl)*_sn,fill=_tc,width=_tw,tags='g')
			if _maj and A._cmd is not _A and s>=130:
				_lr=_gr_out+_tl+max(5,int(s*0.038))
				A.create_text(_gcx+_lr*_cs,_gcy+_lr*_sn,text=str(_ti*100//40),fill=A._sub,font=(A._fam,max(6,int(s*0.048))),tags='g')
		A.create_arc(x1,y1,x2,y2,start=sa,extent=-sp,style='arc',outline=A._track,width=w1,tags='g')
		if A._cmd is _A:A.create_arc(ix1,iy1,ix2,iy2,start=sa,extent=-sp,style='arc',outline=A._track,width=w2,tags='g')
		pct_r=max(0.0,min(1.0,A._pct/100.0));spd_r=max(0.0,min(1.0,A._val/max(0.05,A._max)))
		col='#ef4444'if A._state=='error'else(A._acc if(A._cmd and A._en and A._state=='idle')else('#64748b'if A._state=='idle'else A._acc))
		c_grn=(16,185,129);c_blu=(59,130,246);c_err=(239,68,68)
		if pct_r>0.005:
			ext1=sp*pct_r
			if A._state=='error':A._grad_arc(x1,y1,x2,y2,sa,ext1,w1,c_err,(245,158,11),'g')
			elif A._acc=='#3b82f6':A._grad_arc(x1,y1,x2,y2,sa,ext1,w1,c_blu,c_grn,'g')
			else:A._grad_arc(x1,y1,x2,y2,sa,ext1,w1,c_grn,c_blu,'g')
			if A._state in('active','high')and ext1>2.0:
				ang=math.radians(sa-ext1);rx=(x2-x1)/2.0;cx=(x1+x2)/2.0+rx*math.cos(ang);cy=(y1+y2)/2.0-rx*math.sin(ang);kr=max(3.5,w1*0.62)
				A.create_oval(cx-kr,cy-kr,cx+kr,cy+kr,fill='#ffffff',outline=col,width=2,tags='g')
		if A._cmd is _A and spd_r>0.005:
			ext2=sp*spd_r
			if A._state=='error':A._grad_arc(ix1,iy1,ix2,iy2,sa,ext2,w2,(245,158,11),c_err,'g')
			elif A._acc=='#3b82f6':A._grad_arc(ix1,iy1,ix2,iy2,sa,ext2,w2,c_grn,c_blu,'g')
			else:A._grad_arc(ix1,iy1,ix2,iy2,sa,ext2,w2,c_blu,c_grn,'g')
		vs=str(A._vtxt)if A._vtxt is not _A else(f'{A._val:.1f}'if A._val>=0.05 else'0.0');cy_mid=_gcy
		_vfsz=max(11,int(s*(0.125 if A._cmd is _A else 0.165)))
		if _is_btn and A._state in('idle','done'):
			_br=max(18,int((x2-x1)*0.27));_bf=('#10b981'if A._hov else'#059669')
			A.create_oval(_gcx-_br,_gcy-_br,_gcx+_br,_gcy+_br,fill=_bf,outline='#6ee7b7'if A._hov else'#34d399',width=2,tags='g')
			A.create_text(_gcx+(2 if vs=='\u25b6'else 0),_gcy,text=vs,fill='#ffffff',font=(A._fam,max(11,int(_vfsz*0.92)),_P),tags='g')
		else:
			cy_mid=oy+int(s*(0.41 if A._unit else 0.46))
			A.create_text(cw//2,cy_mid,text=vs,fill=A._fg,font=(A._fam,_vfsz,_P),tags='g')
		if A._unit:A.create_text(cw//2,cy_mid+max(22,int(_vfsz*1.38)),text=A._unit,fill=A._sub,font=(A._fam,max(8,int(s*0.072))),tags='g')
		bot_h=max(44,int(s*0.32))
		if A._title:A.create_text(cw//2,ch-int(bot_h*0.74),text=A._title,fill=A._fg,font=(A._fam,max(8,int(s*0.078)),_P),tags='g')
		if A._st_txt:
			if _is_btn:
				_pw=max(86,cw-22);_ph=max(17,int(bot_h*0.42));_py2=ch-5;_py1=_py2-_ph
				_draw_rrect(A,(cw-_pw)//2,_py1,(cw+_pw)//2,_py2,max(6,_ph//2),fill=('#10b981'if A._hov else'#059669'),outline='#6ee7b7'if A._hov else'',width=1,tags='g')
				A.create_text(cw//2,(_py1+_py2)//2,text=f'\u25b6 {A._st_txt}',fill='#ffffff',font=(A._fam,max(7,int(s*0.062)),_P),tags='g')
			else:
				dc='#ef4444'if A._state=='error'else(A._acc if A._state in('active','high','done')else'#64748b')
				A.create_text(cw//2,ch-int(bot_h*0.26),text=f'\u25cf {A._st_txt}',fill=dc,font=(A._fam,max(7,int(s*0.064)),_P),tags='g')

class DiskHalfArc(tk.Canvas):
	def __init__(A,parent,width=106,height=62,font_fam=_U,**kw):
		super().__init__(parent,bd=0,highlightthickness=0,cursor=_B,**kw)
		A._gw=int(width);A._gh=int(height);super().configure(width=A._gw,height=A._gh)
		A._fam=font_fam;A._used_pct=0.0;A._free_txt='--';A._sub_txt=''
		A._bg='#11192b';A._track='#24324a';A._fg='#f8fafc';A._sub='#94a3b8';A._col='#10b981'
	def set_data(A,used_pct,free_txt,sub_txt='',col=None,palette=None,font_fam=None,w=None,h=None):
		A._used_pct=max(0.0,min(100.0,float(used_pct or 0.0)))
		A._free_txt=str(free_txt or'--');A._sub_txt=str(sub_txt or'')
		if font_fam:A._fam=font_fam
		if w and h and(int(w)!=A._gw or int(h)!=A._gh):A._gw=int(w);A._gh=int(h);super().configure(width=A._gw,height=A._gh)
		if palette:
			A._bg=palette.get('panel','#11192b');A._fg=palette.get('text','#f8fafc');A._sub=palette.get('muted','#94a3b8')
			A._track='#25334d'if palette.get('bg')=='#090e1a'else'#cbd5e1'
		A._col=col or('#ef4444'if A._used_pct>=95 else('#f59e0b'if A._used_pct>=85 else'#10b981'))
		A._redraw()
	def _redraw(A):
		import math
		super().configure(bg=A._bg);A.delete('da');w,h=A._gw,A._gh;lw=max(5,int(w*0.068));pad=lw//2+7
		d=min(w-pad*2,(h-pad-6)*2);x1=(w-d)//2;y1=pad;x2=x1+d;y2=y1+d
		_dcx=(x1+x2)/2.0;_dcy=(y1+y2)/2.0;_dr_out=d/2.0+lw/2.0+2
		for _di in range(21):
			_da=math.radians(180.0-180.0*(_di/20.0));_dcs,_dsn=math.cos(_da),-math.sin(_da)
			_dmaj=(_di%5==0);_dtl=max(4,int(min(w,h)*0.068))if _dmaj else max(2,int(min(w,h)*0.04))
			A.create_line(_dcx+_dr_out*_dcs,_dcy+_dr_out*_dsn,_dcx+(_dr_out+_dtl)*_dcs,_dcy+(_dr_out+_dtl)*_dsn,fill=(A._fg if _dmaj else A._sub),width=(1.4 if _dmaj else 0.9),tags='da')
		A.create_arc(x1,y1,x2,y2,start=180.0,extent=-180.0,style='arc',outline=A._track,width=lw,tags='da')
		if A._used_pct>0.5:
			A.create_arc(x1,y1,x2,y2,start=180.0,extent=-180.0*(A._used_pct/100.0),style='arc',outline=A._col,width=lw,tags='da')
		cy=y1+d//2
		A.create_text(w//2,cy-max(11,int(h*0.21)),text=A._free_txt,fill=A._fg,font=(A._fam,max(9,int(h*0.165)),_P),tags='da')
		if A._sub_txt:A.create_text(w//2,cy+max(3,int(h*0.04)),text=A._sub_txt,fill=A._sub,font=(A._fam,max(7,int(h*0.12))),tags='da')
