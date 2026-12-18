# [FILE: gui/window.py (v2.88 | 08.12.2026)]
# Main HomeGridApp window, responsive gauges, sparkline chart, and UI polling loop.
_AR='discovered_servers'
_AQ='dest_rows'
_AP='\U0001f6e1 \u041f\u0435\u0440\u0435\u0432\u0456\u0440\u043a\u0430 SHA'
_AO='local_enabled'
_AN='\u2600\ufe0f \u0421\u0432\u0456\u0442\u043b\u0430 \u0442\u0435\u043c\u0430'
_AM='green_txt'
_AL='\u0412\u0456\u0434\u043a\u0440\u0438\u0442\u0438 \u043f\u0430\u043f\u043a\u0443'
_AK='HomeGrid Backup'
_AJ='\u041d\u0430\u043b\u0430\u0448\u0442\u0443\u0432\u0430\u043d\u043d\u044f'
_AI='\u041f\u0440\u043e \u043f\u0440\u043e\u0433\u0440\u0430\u043c\u0443'
_AH='DejaVu Sans Mono'
_AG='Noto Sans'
_AF='Liberation Sans'
_AE='DejaVu Sans'
_AD='Helvetica Neue'
_AC='mirror_enabled'
_AB='request_dest_stats_refresh'
_AA='free_gb'
_A9='\u041e\u0447\u0456\u043a\u0443\u0432\u0430\u043d\u043d\u044f'
_A8='\u0410\u0432\u0442\u043e\u043f\u043e\u0448\u0443\u043a LAN'
_A7='btn_txt'
_A6='inp_bg'
_A5='Consolas'
_A4='Segoe UI'
_A3='mirror_dir'
_A2='_dest_stats'
_A1='utf-8'
_A0='solid'
_z='err'
_y='withdrawn'
_x='iconic'
_w='HomeGridBackup'
_v='server'
_u='favorite_servers'
_t='network'
_s='center'
_r='theme'
_q='#ffffff'
_p='cloud_path'
_o='win_h'
_n='win_w'
_m='ui_font'
_l='net_enabled'
_k='cloud_enabled'
_j='net_dir'
_i='auto'
_h='ui_scale'
_g='pcloud'
_f='blue'
_e='info'
_d='linux'
_c='1.0'
_b='amber'
_a='lite_mode'
_Z='dark'
_Y='normal'
_X='darwin'
_W='disabled'
_V='en'
_U='lang'
_T='red'
_S='warn'
_R='backup_dir'
_Q='ok'
_P='cyan'
_O='border'
_N='card'
_M='end'
_L='font_sz'
_K='green'
_J='w'
_I='muted'
_H='text'
_G='hand2'
_F=False
_E='left'
_D=True
_C='bold'
_B=None
_A='panel'
import os,queue,threading,time,tkinter as tk
from core.backup import run_backup_task
from core.build_variant import WINDOWS7_CLOUD_SYNC_PREVIEW
from core.config import BUILD_DATE,DEFAULT_BACKUP_DIR,NO_TRAY,SCRIPT_VER,apply_server_auth,clear_file_log,commit_state,export_log_snapshot,get_log_mirror_dir,get_logs_dir,remove_server_auth,save_server_auth
from core.files import choose_folder_native,get_app_icon_path,open_folder_native
from core.i18n import apply_widget_i18n,tr
from core.network import fetch_server_inverter_image,normalize_server_url,run_connect_task,run_scan_task
from gui.dialogs import DialogsMixin
from gui.styles import THEMES,UI_SCALE_LABELS,ToolTip,_calc_screen_metrics,apply_rounded_window,fix_mac_buttons
from gui.widgets import AppleButton,ArcGauge,DiskHalfArc,HomeGridToggle,RoundedButton,RoundedPanel,StyledProgressBar
class HomeGridApp(DialogsMixin):
	def __init__(A,root,engine):
		I='<<Cut>>';H='<<Copy>>';G='<<Paste>>';F='break';E='Entry';A.root=root;A.root.withdraw();A.engine=engine;A._chart_shutdown=_F;A._chart_result_queue=queue.Queue();A.metrics=_calc_screen_metrics(root,A.engine.state.get(_h,_i),A.engine.state.get(_m,0));A.last_log_len=0;A._last_log_item=_B;A.last_modal_id=_B;A.hw_notice_shown=_F;A._srv_typing_timer=_B;A._resize_timer=_B;A._last_live_wh=0,0;A._ignore_resize_until=time.time()+1.;A.root.title(f"HomeGrid Backup v{SCRIPT_VER} (\u0432\u0456\u0434 {BUILD_DATE})");B=A.metrics;A.root.geometry(f"{B[_n]}x{B[_o]}+{B['pos_x']}+{B['pos_y']}");A.root.minsize(min(620,B[_n]),min(420,B[_o]));import sys as C,tkinter.font as D;J=set(D.families(A.root))if C.platform.startswith(_d)else set();A._base_fam=_AD if C.platform==_X else next((A for A in('Ubuntu',_AE,_AF,_AG)if A in J),'Sans')if C.platform.startswith(_d)else _A4;A._mono_fam='Menlo'if C.platform==_X else _AH if C.platform.startswith(_d)else _A5;A.F_MAIN=D.Font(root=A.root,family=A._base_fam,size=B[_L]);A.F_BOLD=D.Font(root=A.root,family=A._base_fam,size=B[_L],weight=_C);A.F_SUB=D.Font(root=A.root,family=A._base_fam,size=max(8,B[_L]-1));A.F_CAP=D.Font(root=A.root,family=A._base_fam,size=max(8,B[_L]-2),weight=_C);A.F_TITLE=D.Font(root=A.root,family=A._base_fam,size=B[_L]+4,weight=_C);A.root.protocol('WM_DELETE_WINDOW',A.on_window_close);A.var_srv=tk.StringVar(value=A.engine.state.get(_v,''));A.var_dir=tk.StringVar(value=A.engine.state.get(_R,''));A.var_net_dir=tk.StringVar(value=A.engine.state.get(_j,''));A.var_cloud_path=tk.StringVar(value=A.engine.state.get(_p,_w));A.var_net=tk.StringVar(value='\u041d\u0435 \u043f\u0435\u0440\u0435\u0432\u0456\u0440\u0435\u043d\u043e');A.var_disk=tk.StringVar(value='0 \u0430\u0440\u0445\u0456\u0432\u0456\u0432 (0 \u041c\u0411)');A.var_last_bkp=tk.StringVar(value='\u041f\u0435\u0440\u0435\u0432\u0456\u0440\u043a\u0430...');A.var_last_bkp_sub=tk.StringVar(value='');A.var_strat=tk.StringVar(value='');A.var_stage=tk.StringVar(value=A.engine.stage);A.var_pct=tk.StringVar(value='0%')
		if C.platform==_X:A.root.bind_class(E,'<Command-v>',lambda e:e.widget.event_generate(G));A.root.bind_class(E,'<Command-c>',lambda e:e.widget.event_generate(H));A.root.bind_class(E,'<Command-x>',lambda e:e.widget.event_generate(I));A.root.bind_class(E,'<Command-a>',lambda e:(e.widget.select_range(0,_M),F)[1])
		elif C.platform.startswith(_d):
			def K(e):
				if not e.state&4:return
				A={54:H,55:G,53:I}
				if e.keycode in A:e.widget.event_generate(A[e.keycode]);return F
				if e.keycode==38:e.widget.select_range(0,_M);return F
			A.root.bind_class(E,'<KeyPress>',K,add='+')
		A._setup_native_menubar();A._build_ui();A.apply_theme_and_mode();A.root.deiconify();apply_rounded_window(A.root);A.root.resizable(_D,_D);A.root.minsize(620,420);A.root.update_idletasks();A._last_live_wh=A.root.winfo_width(),A.root.winfo_height();A.engine.log(f"\u0412\u0435\u0440\u0441\u0456\u044f \u043f\u0440\u043e\u0433\u0440\u0430\u043c\u0438: v{SCRIPT_VER} (\u0432\u0456\u0434 {BUILD_DATE})",_e);A.root.after(60,A._apply_window_icon);A.root.bind('<Configure>', A._queue_resize, add='+');A.root.after(300,A._poll_ui);A.root.after(220,A._run_gauge_sweep);A.root.after(30,A._pump_chart_results)
		if hasattr(A.engine,'start_dest_stats_worker'):A.root.after(150,A.engine.start_dest_stats_worker)
		if A.engine.state.get(_v)and not A.engine.state.get(_a,_F):A.root.after(450,lambda:fetch_server_inverter_image(A.engine,A.engine.state.get(_v,'')))
		if WINDOWS7_CLOUD_SYNC_PREVIEW and A.engine.state.get(_k):A.root.after(5000,A._retry_pending_cloud_sync)
	def _setup_native_menubar(A):
		import sys
		if sys.platform!=_X:
			try:A.root.configure(menu='')
			except Exception:0
			return
		try:
			D=A.engine.state.get(_U,_V);C=tk.Menu(A.root);B=tk.Menu(C,name='apple',tearoff=0)
			B.add_command(label=tr(_AI,D)+' HomeGrid Backup',command=A.open_about);B.add_separator()
			B.add_command(label=tr(_AJ,D)+'...',accelerator='Command+,',command=A.open_settings);C.add_cascade(label=_AK,menu=B)
			try:A.root.createcommand('tk::mac::Quit',A.confirm_exit)
			except Exception:0
			A.root.configure(menu=C)
		except Exception:0
	def open_burger_menu(A):
		C=A.engine.state.get(_U,_V);D=A._get_palette()
		B=tk.Menu(A.root,tearoff=0,bg=D[_A],fg=D[_H],activebackground=D[_f],activeforeground=_q,font=(A._base_fam,A.metrics[_L]))
		B.add_command(label='\u25b6  '+tr('\u0417\u0410\u041f\u0423\u0421\u0422\u0418\u0422\u0418 \u0411\u0415\u041a\u0410\u041f',C),command=A.do_backup)
		B.add_command(label='\U0001f50d  '+tr('\u0410\u0432\u0442\u043e\u043f\u043e\u0448\u0443\u043a',C),command=A.do_scan)
		B.add_command(label='\U0001f4c2  '+tr(_AL,C),command=A.open_backup_folder);B.add_separator()
		B.add_command(label='\U0001f4ca  '+tr('\u0421\u0442\u0430\u0442\u0438\u0441\u0442\u0438\u043a\u0430',C),command=A.open_stats_modal)
		B.add_command(label='\U0001f4cb  '+tr('\u0416\u0443\u0440\u043d\u0430\u043b \u043e\u043f\u0435\u0440\u0430\u0446\u0456\u0439',C),command=A.open_ops_history)
		B.add_command(label='\U0001f6e1  '+tr('\u0410\u043d\u0430\u043b\u0456\u0437 GFS / SHA-256',C),command=A.open_analyze);B.add_separator()
		B.add_command(label='\u2699  '+tr(_AJ,C),command=A.open_settings);B.add_command(label='\u2139  '+tr(_AI,C),command=A.open_about);B.add_separator()
		B.add_command(label='\u2716  '+tr('\u0412\u0438\u0445\u0456\u0434',C),command=A.confirm_exit)
		B.tk_popup(A.btn_burger.winfo_rootx(),A.btn_burger.winfo_rooty()+A.btn_burger.winfo_height())
	def _apply_window_icon(A):
		B=get_app_icon_path()
		if not B:return
		if os.name=='nt':
			try:A.root.iconbitmap(default=B)
			except Exception:0
		try:from PIL import Image as C,ImageTk as D;E=C.open(B).convert('RGBA');A._win_icons=[D.PhotoImage(E.resize((A,A),C.LANCZOS))for A in(16,32,48,64)];A.root.iconphoto(_D,*A._win_icons)
		except Exception:0
	def _warmup_ttk_styles(B):
		try:A=tk.Toplevel(B.root);A.withdraw();A.geometry('1x1+-100+-100');A.update_idletasks();A.destroy()
		except Exception:0
	def _queue_resize(self, event):
		if event.widget is not self.root or event.width < 500 or event.height < 350:return
		if self._resize_timer is not None:self.root.after_cancel(self._resize_timer)
		delay = max(160, int((self._ignore_resize_until - time.time()) * 1000) + 20)
		self._resize_timer = self.root.after(delay, self._on_live_resize_done)
	def _on_live_resize_done(self):
		self._resize_timer = None
		if self.root.state() in (_x, _y):return
		width, height = self.root.winfo_width(), self.root.winfo_height()
		if width < 500 or height < 350 or (width, height) == self._last_live_wh:return
		self._last_live_wh = width, height
		frame_width = self.metrics['outer_w'] - self.metrics[_n];frame_height = self.metrics['outer_h'] - self.metrics[_o]
		self.apply_theme_and_mode(live_outer_wh=(width + frame_width, height + frame_height))
	def show_window(A):
		B='-topmost';import sys;A._ignore_resize_until=time.time()+.7
		try:
			if A.root.state()in(_x,_y):A.root.deiconify();A.root.state(_Y)
			if not sys.platform.startswith(_d):A.root.attributes(B,_D);A.root.update_idletasks();A.root.attributes(B,_F)
			A.root.lift();A.root.focus_force()
		except Exception:0
	def on_window_close(A):
		F='minimize_to_tray';import sys
		if sys.platform==_X:
			if bool(A.engine.state.get(F,_D)):A.root.iconify();A.engine.log('\u0412\u0456\u043a\u043d\u043e \u0437\u0433\u043e\u0440\u043d\u0443\u0442\u043e \u0443 Dock (\u043f\u0440\u043e\u0433\u0440\u0430\u043c\u0430 \u043f\u0440\u043e\u0434\u043e\u0432\u0436\u0443\u0454 \u0440\u043e\u0431\u043e\u0442\u0443).',_e);return
			if getattr(A,'_exit_confirm_open',_F):from gui.tray import _force_quit_app as G;G(A.engine);return
			if not bool(A.engine.state.get('confirm_exit_prompt',_D)):from gui.tray import _force_quit_app as G;G(A.engine);return
			A._exit_confirm_open=_D;A.confirm_exit();return
		if NO_TRAY or not A.engine.state.get('tray_enabled',_D):A.root.iconify();A.engine.log('\u0412\u0456\u043a\u043d\u043e \u0437\u0433\u043e\u0440\u043d\u0443\u0442\u043e \u0432 \u043f\u0430\u043d\u0435\u043b\u044c \u0437\u0430\u0434\u0430\u0447 (\u0442\u0440\u0435\u0439 \u0432\u0438\u043c\u043a\u043d\u0435\u043d\u043e).',_e);return
		C=bool(A.engine.state.get(F,_D))
		if C:from gui.tray import HAS_TRAY as E,_start_tray_thread as H
		else:E=_F
		if C and E:
			try:
				if A.engine.tray_icon is _B:H(A.engine)
				D=getattr(A.engine,'tray_ready_event',_B);I=bool(A.engine.tray_icon is not _B and D is not _B and(D.is_set()or D.wait(2.5))and getattr(A.engine,'tray_ready',_F))
				if I:A.root.withdraw();A.engine.log('\u0417\u043d\u0430\u0447\u043e\u043a \u0441\u0438\u0441\u0442\u0435\u043c\u043d\u043e\u0433\u043e \u0442\u0440\u0435\u044e \u0437\u0430\u043f\u0443\u0449\u0435\u043d\u043e; \u0432\u0456\u043a\u043d\u043e \u043f\u0440\u0438\u0445\u043e\u0432\u0430\u043d\u043e.',_e);return
			except Exception as J:A.engine.tray_error=str(J);A.engine.log('\u041d\u0435 \u0432\u0434\u0430\u043b\u043e\u0441\u044f \u043f\u0435\u0440\u0435\u0432\u0456\u0440\u0438\u0442\u0438 \u0437\u0430\u043f\u0443\u0441\u043a \u0437\u043d\u0430\u0447\u043a\u0430 \u0441\u0438\u0441\u0442\u0435\u043c\u043d\u043e\u0433\u043e \u0442\u0440\u0435\u044e.',_z)
		if sys.platform.startswith(_d)and C:
			A.root.iconify();B=getattr(A.engine,'tray_error','')
			if not B:from gui.tray import _tray_problem as K;B=K()
			A.engine.log('\u0417\u0430\u043f\u0443\u0441\u043a \u0442\u0440\u0435\u044e \u043d\u0435 \u043f\u0456\u0434\u0442\u0432\u0435\u0440\u0434\u0436\u0435\u043d\u043e; \u0432\u0456\u043a\u043d\u043e \u0437\u0433\u043e\u0440\u043d\u0443\u0442\u043e \u043d\u0430 \u043f\u0430\u043d\u0435\u043b\u044c \u0437\u0430\u0434\u0430\u0447.',_S)
			if B:A.engine.log(f"[TRAY DETAIL] {B}",_S)
			return
		if not bool(A.engine.state.get('confirm_exit_prompt',_D)):from gui.tray import _force_quit_app as L;L(A.engine);return
		A.confirm_exit()
	def _get_palette(B):
		A='#000000';C=B.engine.state.get(_r,_Z)
		if B.engine.state.get(_a,_F):return{'bg':A,_A:'#050505',_N:'#0a0a0a',_O:'#4b5563',_H:'#f3f4f6',_I:'#9ca3af',_f:'#1d4ed8',_K:'#047857',_b:'#b45309',_T:'#b91c1c',_P:'#38bdf8',_A6:A,'log_bg':A,_A7:_q,_AM:_q,'font':_A5,'relief':_A0}
		return THEMES.get(C,THEMES[_Z])
	def _on_srv_key_release(A,event=_B):
		B=event
		if B and B.keysym in('BackSpace','Delete','Left','Right','Home','End','Shift_L','Shift_R','Control_L','Control_R'):return
		if A._srv_typing_timer:
			try:A.root.after_cancel(A._srv_typing_timer)
			except Exception:0
		A._srv_typing_timer=A.root.after(800,A._apply_srv_autofill)
	def _build_ui(A):
		g='<Return>';f='bottom';Y='top';Q='<FocusOut>';P='both';K='<Button-1>';I='nsew';H='ew';G='right';D='x'
		E,F=A.metrics['pad_y'],A.metrics['pad_x'];B=A.metrics[_L]
		A.var_cloud_st=tk.StringVar(value='pCloud: \u0432\u0438\u043c\u043a\u043d\u0435\u043d\u043e')
		A.header=RoundedPanel(A.root,padx=F,pady=max(4,E-1),radius=11);A.header.pack(side=Y,fill=D)
		L=tk.Frame(A.header.body);L.pack(side=_E,fill=D,expand=_D)
		A.btn_burger=AppleButton(L,text='\u2630',command=A.open_burger_menu,padx=8,pady=2,bd=0,cursor=_G);A.btn_burger.pack(side=_E,padx=(0,8))
		A.lbl_title=tk.Label(L,text=_AK,font=(A._base_fam,B+4,_C));A.lbl_title.pack(side=_E)
		A.lbl_sub=tk.Label(L,text='',font=(A._base_fam,1))
		M=tk.Frame(A.header.body);M.pack(side=G)
		A.btn_cloud_badge=AppleButton(M,textvariable=A.var_cloud_st,padx=10,pady=3,bd=0)
		A.btn_theme=AppleButton(M,text=_AN,command=A.toggle_theme_quick,padx=10,pady=3,bd=0,cursor=_G);A.btn_theme.pack(side=_E,padx=(0,6))
		A.btn_mode=AppleButton(M,text='\u0413\u0440\u0430\u0444\u0456\u043a\u0430 \u25be',command=A.open_mode_menu,padx=8,pady=3,bd=0,cursor=_G);A.btn_mode.pack(side=_E)
		A.footer=RoundedPanel(A.root,padx=F,pady=max(6,E+1),radius=11);A.footer.pack(side=f,fill=D)
		A.body=tk.Frame(A.root,padx=F,pady=E);A.body.pack(side=Y,fill=P,expand=_D)
		A.top_split=tk.Frame(A.body);A.top_split.pack(fill=P,expand=_D,pady=(0,E));A.top_split.rowconfigure(0,weight=0);A.top_split.rowconfigure(1,weight=1);A.top_split.columnconfigure(0,weight=50,uniform='top2');A.top_split.columnconfigure(1,weight=50,uniform='top2')
		A.card_conn=RoundedPanel(A.top_split,padx=F,pady=E,radius=12);A.card_conn.grid(row=0,column=0,sticky=I,padx=(0,max(6,F//2)))
		R=tk.Frame(A.card_conn.body,bd=0,highlightthickness=0);R.pack(fill=D,pady=(0,2))
		A.lbl_c1=tk.Label(R,text='\u041f\u0456\u0434\u043a\u043b\u044e\u0447\u0435\u043d\u043d\u044f',font=(A._base_fam,B,_C));A.lbl_c1.pack(side=_E)
		A.var_srv_badge=tk.StringVar(value='');A.lbl_srv_badge=tk.Label(R,textvariable=A.var_srv_badge,font=(A._base_fam,max(8,B-1),_C));A.lbl_srv_badge.pack(side='top',anchor='e')
		C=tk.Frame(A.card_conn.body,bd=0,highlightthickness=0);A._conn_grid=C;C.pack(fill=D)
		C.columnconfigure(0,minsize=max(106,B*11));C.columnconfigure(1,weight=1);C.columnconfigure(2,minsize=max(76,B*7),uniform='cc_mid');C.columnconfigure(3,minsize=max(128,B*13),uniform='cc_act')
		A.l_srv=tk.Label(C,text='\u0421\u0435\u0440\u0432\u0435\u0440:',anchor=_J,font=(A._base_fam,B));A.l_srv.grid(row=0,column=0,sticky=_J,padx=(0,6),pady=3)
		S=tk.Frame(C,bd=0,highlightthickness=0);S.grid(row=0,column=1,columnspan=2,sticky=H,padx=(0,4),pady=3)
		A.ent_srv=tk.Entry(S,width=14,textvariable=A.var_srv,bd=0,highlightthickness=1,font=(A._base_fam,B));A.ent_srv.pack(side=_E,fill=D,expand=_D,ipady=4)
		A.btn_scan=RoundedButton(S,text=_A8,command=A.on_scan_btn_click,padx=8,pady=0,bd=1,relief=_A0,highlightthickness=1,cursor=_G);A.btn_scan.pack(side=_E,padx=(6,0),fill='y')
		C.columnconfigure(4,minsize=0);A.btn_conn=RoundedButton(C,text='\u041f\u0456\u0434\u043a\u043b\u044e\u0447\u0438\u0442\u0438',command=A.do_connect,font=(A._base_fam,B,_C),pady=1,bd=0,cursor=_G);A.btn_conn.grid(row=0,column=3,sticky=I,padx=(4,0),pady=3);
		A.l_fav=tk.Label(C,text='\u041e\u0431\u0440\u0430\u043d\u0456:',anchor=_J,font=(A._base_fam,max(8,B-1)));A.l_fav.grid(row=1,column=0,sticky=_J,padx=(0,6),pady=3)
		A.fav_bar=tk.Frame(C,bd=0,highlightthickness=0);A.fav_bar.grid(row=1,column=1,columnspan=2,sticky=H,padx=(0,4),pady=3)
		A.btn_hist=RoundedButton(C,text='\u0406\u0441\u0442\u043e\u0440\u0456\u044f',command=A.open_history_modal,pady=0,bd=1,relief=_A0,highlightthickness=1,cursor=_G);A.btn_hist.grid(row=1,column=3,sticky=I,padx=(4,0),pady=3)
		A.l_copies_hdr=tk.Label(C,text='\u0421\u0445\u043e\u0432\u0438\u0449\u0430:',anchor=_J,font=(A._base_fam,max(8,B-1),_C))
		A.engine.state[_AO]=_D
		U=tk.Frame(C,bd=0,highlightthickness=0);A.var_net_en=tk.BooleanVar(value=bool(A.engine.state.get(_l,_F))and bool(A.var_net_dir.get().strip()))
		A.chk_net_tog=HomeGridToggle(U,variable=A.var_net_en,command=A.toggle_net_dir,compact=_D,palette=A._get_palette(),font_sz=max(8,B-1));A.chk_net_tog.pack(side=_E,padx=(0,5))
		A.l_net=tk.Label(U,text='\u041c\u0435\u0440\u0435\u0436\u0430',anchor=_J,font=(A._base_fam,max(8,B-1)),cursor=_G);A.l_net.pack(side=_E);A.l_net.bind(K,lambda _e:A.chk_net_tog._on_click_compact())
		A.ent_net=tk.Entry(C,width=1,textvariable=A.var_net_dir,state=_W,bd=0,highlightthickness=1,font=(A._base_fam,B))
		A.btn_net=AppleButton(C,text='\U0001f4c2',command=A.choose_net_dir,state=_W,pady=1,bd=0,highlightthickness=1,cursor=_G)
		A.var_net_st=tk.StringVar(value='\u2014');A.lbl_net_st=tk.Label(C,textvariable=A.var_net_st,anchor=_J,font=(A._base_fam,max(8,B-1)))
		Z=tk.Frame(C,bd=0,highlightthickness=0);A.var_cld_en=tk.BooleanVar(value=bool(A.engine.state.get(_k,_F)))
		A.chk_cld_tog=HomeGridToggle(Z,variable=A.var_cld_en,command=A.toggle_cloud_quick,compact=_D,palette=A._get_palette(),font_sz=max(8,B-1));A.chk_cld_tog.pack(side=_E,padx=(0,5))
		A.l_cld=tk.Label(Z,text='pCloud',anchor=_J,font=(A._base_fam,max(8,B-1)),cursor=_G);A.l_cld.pack(side=_E);A.l_cld.bind(K,lambda _e:A.chk_cld_tog._on_click_compact())
		A.ent_cld=tk.Entry(C,width=1,textvariable=A.var_cloud_path,state=_W,bd=0,highlightthickness=1,font=(A._base_fam,B))
		A.var_cld_st=tk.StringVar(value='\u25cf \u0432\u0438\u043c\u043a\u043d\u0435\u043d\u043e');A.lbl_cld_st=tk.Label(C,textvariable=A.var_cld_st,anchor=_J,font=(A._base_fam,max(8,B-1)))
		A.ent_srv.bind(g,lambda e:(A._apply_srv_autofill(),A.do_connect()));A.ent_srv.bind(Q,lambda e:(A._apply_srv_autofill(),A._render_fav_servers()));A.ent_srv.bind('<KeyRelease>',A._on_srv_key_release)
		A.ent_net.bind(Q,lambda e:A.save_net_manual());A.ent_cld.bind(Q,lambda e:A.save_cloud_path_manual());A.ent_cld.bind(g,lambda e:A.save_cloud_path_manual())
		A.card_stat=RoundedPanel(A.top_split,padx=F,pady=E,radius=12);A.card_stat.grid(row=0,column=1,rowspan=2,sticky=I,padx=(max(6,F//2),0))
		_st_hdr=tk.Frame(A.card_stat.body,bd=0,highlightthickness=0);_st_hdr.pack(fill=D,pady=(0,6));A.lbl_c2=tk.Label(_st_hdr,text='\u0421\u0445\u043e\u0432\u0438\u0449\u0435 \u0442\u0430 \u0430\u043d\u0430\u043b\u0456\u0442\u0438\u043a\u0430',font=(A._base_fam,B+1,_C),anchor=_J);A.lbl_c2.pack(side=_E);A.var_stat_kpi=tk.StringVar(value='');A.lbl_stat_kpi=tk.Label(_st_hdr,textvariable=A.var_stat_kpi,font=(A._base_fam,max(8,B-1),_C),anchor='e');A.lbl_stat_kpi.pack(side=G)
		A.var_spark_lbl=tk.StringVar(value='');A.lbl_spark=tk.Label(A.card_stat.body,width=1,textvariable=A.var_spark_lbl,anchor=_J,font=(A._base_fam,max(7,B-2)));A._chart_period=30;A.period_btns={}
		A.period_bar=tk.Frame(A.card_stat.body);A.period_bar.pack(fill=D,pady=(0,4))
		A.lbl_period=tk.Label(A.period_bar,text='Period:',font=(A._base_fam,max(8,B-1)));A.lbl_period.pack(side=_E,padx=(0,8))
		for _pd,_pl in((7,'7 days'),(30,'30 days'),(90,'90 days'),(0,'All')):
			_pb=RoundedButton(A.period_bar,text=_pl,command=lambda d=_pd:A._set_chart_period(d),bd=1,relief=_A0,padx=6,pady=2,cursor=_G);_pb.pack(side=_E,expand=_D,fill=D,padx=2);A.period_btns[_pd]=_pb
		A.spark_cv=tk.Canvas(A.card_stat.body,height=max(132,int(132*A.metrics.get('k',1.))),bd=0,highlightthickness=1);A.spark_cv.pack(fill=P,expand=_D,pady=(2,6));A.spark_cv.bind('<Configure>',lambda _e:setattr(A,'_last_spark_sig',_B));A._spark_nodes=[];A._spark_base_lbl='';A.spark_cv.bind('<Motion>',A._on_spark_hover);A.spark_cv.bind('<Button-1>',lambda _e:A.open_chart_modal());A.spark_cv.configure(cursor='hand2');A.spark_cv.bind('<Leave>',A._on_spark_leave)
		A.dest_rows={}
		for(a,i)in((_t,'МЕРЕЖА:'),(_g,'PCLOUD:')):
			N=tk.Frame(A.card_stat.body);b=tk.StringVar(value='—');c=tk.Label(N,text=i,font=(A._base_fam,max(8,B-2),_C));c.pack(side=_E,padx=(0,5));d=tk.Label(N,textvariable=b,font=(A._base_fam,max(8,B-1),_C));d.pack(side=_E)
			if a==_g:A.btn_refresh_cld=AppleButton(N,text=chr(8635),command=A._force_refresh_pcloud_stats,padx=5,pady=0,bd=0,highlightthickness=1,cursor=_G);A.btn_refresh_cld.pack(side=_E,padx=(6,0));ToolTip(A.btn_refresh_cld,'Оновити статистику pCloud')
			A.dest_rows[a]=N,c,d,b
		A.stat_btns=tk.Frame(A.card_stat.body);A.stat_btns.pack(fill=D,pady=(4,0));[A.stat_btns.columnconfigure(_ci,weight=1,uniform='st_b4')for _ci in range(4)]
		A.btn_stats=RoundedButton(A.stat_btns,text='\U0001f4ca Local Stats',command=A.open_stats_modal,pady=5,bd=1,relief=_A0,cursor=_G);A.btn_stats.grid(row=0,column=0,sticky=H,padx=(0,3),pady=1)
		A.btn_cstats=RoundedButton(A.stat_btns,text='\u26a1 Work Speed',command=A.open_cloud_stats_modal,pady=5,bd=1,relief=_A0,cursor=_G);A.btn_cstats.grid(row=0,column=1,sticky=H,padx=3,pady=1)
		A.btn_ops_hist=RoundedButton(A.stat_btns,text='\U0001f4cb Journal',command=A.open_ops_history,pady=5,bd=1,relief=_A0,cursor=_G);A.btn_ops_hist.grid(row=0,column=2,sticky=H,padx=3,pady=1)
		A.btn_analyze=RoundedButton(A.stat_btns,text='\u2714 Verify SHA',command=A.open_analyze,pady=5,bd=1,relief=_A0,cursor=_G);A.btn_analyze.grid(row=0,column=3,sticky=H,padx=(3,0),pady=1);A.card_prog=RoundedPanel(A.body,padx=F,pady=E,radius=12);A.card_prog.pack(side=f,fill=D,pady=(E,0));J=tk.Frame(A.card_prog.body);J.pack(fill=D,pady=(0,4));J.columnconfigure(0,weight=1,uniform='prog3');J.columnconfigure(1,weight=0);J.columnconfigure(2,weight=1,uniform='prog3');A.var_sched_info=tk.StringVar(value='');A.lbl_stage=tk.Label(J,width=1,textvariable=A.var_stage,anchor=_J,font=(A._base_fam,B+1,_C));A.lbl_stage.grid(row=0,column=0,sticky='ew',padx=(0,8));A.lbl_sched_info=tk.Label(J,width=1,textvariable=A.var_sched_info,anchor=_J,padx=10,pady=2,bd=0,highlightthickness=1,font=(A._base_fam,max(8,B-1)));A.lbl_sched_info.configure(cursor=_G);A.lbl_sched_info.bind(K,lambda _e:A.open_settings(initial_tab=1));ToolTip(A.lbl_sched_info,'\u041d\u0430\u0442\u0438\u0441\u043d\u0456\u0442\u044c, \u0449\u043e\u0431 \u0432\u0456\u0434\u043a\u0440\u0438\u0442\u0438 \u043d\u0430\u043b\u0430\u0448\u0442\u0443\u0432\u0430\u043d\u043d\u044f \u0440\u043e\u0437\u043a\u043b\u0430\u0434\u0443');A.lbl_sched_info.grid(row=2,column=0,sticky='ew',padx=(0,12),pady=(3,2));_bf_row=tk.Frame(J,bd=0,highlightthickness=0);_bf_row.grid(row=3,column=0,sticky='ew',padx=(0,12),pady=(3,2));A.l_dir=tk.Label(_bf_row,text='Локальна папка:',anchor=_J,font=(A._base_fam,max(8,B-1),_C));A.l_dir.pack(side=_E,padx=(0,5));A.ent_dir=tk.Entry(_bf_row,width=1,textvariable=A.var_dir,font=(A._base_fam,max(8,B-1)),bd=0,highlightthickness=1);A.ent_dir.pack(side=_E,fill=D,expand=_D,ipady=3);A.ent_dir.bind(Q,lambda e:A.save_dir_manual());A.ent_dir.bind(g,lambda e:A.save_dir_manual());A.btn_dir=RoundedButton(_bf_row,text='📂 Обрати',command=A.choose_dir,font=(A._base_fam,max(8,B-1)),padx=8,pady=1,radius=7,bd=1,relief=_A0,highlightthickness=1,cursor=_G);A.btn_dir.pack(side=_E,padx=(5,0));A.var_loc_st=tk.StringVar(value='—');A.lbl_loc_st=tk.Label(J,textvariable=A.var_loc_st);A.btn_open_dir=AppleButton(J,text='↗',command=A.open_backup_folder);A.disk_box=tk.Frame(J,bd=0,highlightthickness=0);A.disk_box.grid(row=4,column=0,sticky='ew',padx=(0,6),pady=(2,0));A.disk_arc=DiskHalfArc(A.disk_box,width=max(76,int(84*A.metrics.get('k',1.))),height=max(44,int(50*A.metrics.get('k',1.))),font_fam=A._base_fam);A.disk_arc.pack(side=_E,padx=(0,6));A.disk_arc.bind(K,lambda _e:A.open_backup_folder());_dh=tk.Frame(A.disk_box,bd=0,highlightthickness=0);_dh.pack(side=_E,padx=(0,4));_dl1=tk.Frame(_dh,bd=0,highlightthickness=0);_dl1.pack(fill=D);A.var_disk_pct=tk.StringVar(value='\u0414\u0438\u0441\u043a: \u2014');A.var_disk_det=tk.StringVar(value='');A.lbl_disk_pct=tk.Label(_dl1,textvariable=A.var_disk_pct,anchor=_J,font=(A._base_fam,max(8,B-1),_C));A.lbl_disk_pct.pack(side=_E,padx=(0,6));A.var_k_size=tk.StringVar(value='0 MB');A.var_k_cnt=tk.StringVar(value='0');A.var_k_free=tk.StringVar(value='\u2014');A.var_k_l1=tk.StringVar(value='Archives size');A.var_k_l2=tk.StringVar(value='Archives');A.var_k_l3=tk.StringVar(value='Free space');A._kpi_w=[];_kl=tk.Label(_dl1,textvariable=A.var_k_l1,font=(A._base_fam,max(8,B-2)));_kl.pack(side=_E,padx=(0,4));_kv=tk.Label(_dl1,textvariable=A.var_k_size,font=(A._base_fam,max(8,B-1),_C));_kv.pack(side=_E);A._kpi_w.append((_dl1,_kv,_kl));A.lbl_disk_det=tk.Label(_dh,textvariable=A.var_disk_det,anchor=_J,font=(A._base_fam,max(8,B-2)));A.lbl_disk_det.pack(fill=D);A.last_box=tk.Frame(A.disk_box,padx=6,pady=2,bd=0,highlightthickness=1);A.last_box.pack(side=_E,fill=D,expand=_D,padx=(4,0));A.last_stripe=tk.Frame(A.last_box,width=3);A.last_stripe.pack(side=_E,fill='y',padx=(0,5));A.last_inner=tk.Frame(A.last_box);A.last_inner.pack(side=_E,fill=D,expand=_D);W=tk.Frame(A.last_inner);W.pack(fill=D);A.t3_cap=tk.Label(W,text='\u041e\u0421\u0422\u0410\u041d\u041d\u0406\u0419:',font=(A._base_fam,max(7,B-2),_C));A.t3_cap.pack(side=_E,padx=(0,4));A.t3_val=tk.Label(W,textvariable=A.var_last_bkp,font=(A._base_fam,max(8,B-1),_C));A.t3_val.pack(side=_E);A.t3_sub=tk.Label(A.last_inner,textvariable=A.var_last_bkp_sub,anchor=_J,font=(A._base_fam,max(7,B-3)));A.t3_sub.pack(fill=D);A.gauge_center_box=tk.Frame(J,bd=0,highlightthickness=0);A.gauge_center_box.grid(row=0,column=1,rowspan=5,padx=14);A.gauge_main=ArcGauge(A.gauge_center_box,title='Загальний',size=146,font_fam=A._base_fam,accent='#10b981',command=A.do_backup);A.gauge_main.pack();A.gauge_box=tk.Frame(J,bd=0,highlightthickness=0);A.gauge_box.grid(row=0,column=2,rowspan=5,sticky='e',padx=(8,4));A.gauge_pack=ArcGauge(A.gauge_box,title='Стиснення',size=144,font_fam=A._base_fam);A.gauge_pack.pack(side=_E,padx=(0,18));A.gauge_dl=ArcGauge(A.gauge_box,title='Копіювання',size=144,font_fam=A._base_fam);A.gauge_dl.pack(side=_E);ToolTip(A.gauge_pack,'\u0428\u0432\u0438\u0434\u043a\u0456\u0441\u0442\u044c \u0441\u0442\u0438\u0441\u043d\u0435\u043d\u043d\u044f \u0430\u0440\u0445\u0456\u0432\u0443 \u043d\u0430 \u0441\u0435\u0440\u0432\u0435\u0440\u0456 (\u041c\u0411/\u0441)');ToolTip(A.gauge_dl,'\u0428\u0432\u0438\u0434\u043a\u0456\u0441\u0442\u044c \u0437\u0430\u0432\u0430\u043d\u0442\u0430\u0436\u0435\u043d\u043d\u044f \u0442\u0430 \u043a\u043e\u043f\u0456\u044e\u0432\u0430\u043d\u043d\u044f \u0430\u0440\u0445\u0456\u0432\u0443 (\u041c\u0411/\u0441)');JR=tk.Frame(J);JR.grid(row=1,column=0,sticky='w',pady=(4,0));A.lbl_pill=tk.Label(JR,text=_A9,padx=9,pady=2,bd=0,font=(A._base_fam,max(8,B-1),_C));A.lbl_pill.pack(side=_E,padx=(0,6));A.lbl_pct=tk.Label(JR,textvariable=A.var_pct,padx=9,pady=2,bd=0,highlightthickness=1,font=(A._base_fam,max(8,B-1),_C));A.lbl_pct.pack(side=_E);A.pbar=StyledProgressBar(A.card_prog.body,height=20);A.card_log=RoundedPanel(A.top_split,padx=F,pady=max(4,E-2),radius=12);A.card_log.grid(row=1,column=0,sticky=I,padx=(0,max(6,F//2)),pady=(E,0));O=tk.Frame(A.card_log.body);O.pack(fill=D,pady=(0,2));A.lbl_c4=tk.Label(O,text='Системний лог',font=(A._base_fam,B,_C));A.lbl_c4.pack(side=_E);A.btn_clear_log=AppleButton(O,text='Clear',command=A.clear_log_view,padx=8,pady=1,bd=0,cursor=_G);A.btn_clear_log.pack(side=G);A.btn_copy_err=AppleButton(O,text='Copy error',command=A._copy_last_error,padx=8,pady=1,bd=0,cursor=_G,state=_W);A.btn_copy_err.pack(side=G,padx=(0,6));A.btn_open_log=AppleButton(O,text='Open log',command=A.open_raw_log_file,padx=8,pady=1,bd=0,cursor=_G);A.btn_open_log.pack(side=G,padx=(0,6));A.btn_log_filter=AppleButton(O,text='Filter WARN + ERR',command=A._toggle_log_filter,padx=8,pady=1,bd=0,cursor=_G);A.btn_log_filter.pack(side=G,padx=(0,6));A.log_tgl_expanded=_D;A.log_filter_problems=_F;A.btn_log_tgl=AppleButton(O,text='▴',command=A._toggle_log,padx=6,pady=1,bd=0,cursor=_G);A.btn_log_tgl.pack(side=G,padx=(0,6));X=tk.Frame(A.card_log.body);X.pack(fill=P,expand=_D);S=tk.Frame(A.card_log.body);A.log_summary=S;A.log_summary_var=tk.StringVar(value='');A.log_result_var=tk.StringVar(value='');A.log_warn_var=tk.StringVar(value='WARN 0');A.log_err_var=tk.StringVar(value='ERR 0');A.log_msg_var=tk.StringVar(value='');SH=tk.Frame(S);SH.pack(fill=D,padx=8,pady=(4,2));A.log_result_label=tk.Label(SH,textvariable=A.log_result_var,anchor=_J,bd=0,highlightthickness=0);A.log_result_label.pack(side=_E);A.log_warn_badge=tk.Label(SH,textvariable=A.log_warn_var,anchor=_J,padx=4,pady=1,bd=0,highlightthickness=0);A.log_warn_badge.pack(side=_E,padx=(8,0));A.log_err_badge=tk.Label(SH,textvariable=A.log_err_var,anchor=_J,padx=4,pady=1,bd=0,highlightthickness=0);A.log_err_badge.pack(side=_E,padx=(4,0));A.log_summary_label=tk.Label(S,textvariable=A.log_msg_var,justify='left',anchor=_J,wraplength=420,bd=0,highlightthickness=0);A.log_summary_label.pack(fill=D,padx=8,pady=(0,4));A.log_summary_tooltip=ToolTip(A.log_summary_label,'');A.txt_log=tk.Text(X,height=3,wrap='word',state=_W,font=(A._base_fam,B),bd=0,highlightthickness=1,padx=10,pady=4,spacing1=1,spacing3=1);e=tk.Scrollbar(X,command=A.txt_log.yview);A.txt_log.configure(yscrollcommand=e.set);e.pack(side=G,fill='y');A.txt_log.pack(side=_E,fill=P,expand=_D);A.txt_log.bind('<Configure>',lambda _e:A._center_log_vertically(),add='+');A.btn_start=RoundedButton(A.footer.body,text='▶ ЗАПУСТИТИ БЕКАП',command=A.do_backup,font=(A._base_fam,B,_C),padx=18,pady=5,bd=0,cursor=_G);A.btn_strat=RoundedButton(A.footer.body,text='⚙ Налаштування',command=A.open_settings,padx=12,pady=5,bd=0,cursor=_G);A.btn_strat.pack(side=_E,padx=6);A.btn_about=RoundedButton(A.footer.body,text='ℹ Про програму',command=A.open_about,padx=12,pady=5,bd=0,cursor=_G);A.btn_about.pack(side=_E,padx=6);A.btn_exit=RoundedButton(A.footer.body,text='✖ Вихід',command=A.confirm_exit,padx=14,pady=5,bd=0,cursor=_G);A.btn_exit.pack(side=G);A.footer_inv=tk.Frame(A.footer.body,bd=0,highlightthickness=0);A.lbl_srv_logo=tk.Label(A.footer_inv,bd=0,highlightthickness=1);A.lbl_srv_hw=tk.Label(A.footer_inv,bd=0,justify='left',anchor='w',font=(A._base_fam,max(8,B-1)))
		for(j,k)in((A.btn_scan,'Автоматичний пошук серверів HomeGrid Monitor у локальній мережі'),(A.btn_hist,'Відкрити список раніше збережених адрес серверів'),(A.btn_dir,'Обрати папку'),(A.btn_open_dir,_AL),(A.btn_net,'Обрати мережеву папку'),(A.ent_cld,'Папка у хмарі pCloud (напр. HomeGridBackup)'),(A.btn_open_log,'Відкрити чистий знімок журналу backup.log')):ToolTip(j,k)
	def _update_log_summary(A,logs=None):
		if not hasattr(A,'log_summary_var'):return
		if logs is None:
			with A.engine.lock:logs=list(A.engine.logs)
		else:logs=list(logs)
		logs=[b for b in logs if isinstance(b,dict)]
		lang=A.engine.state.get(_U,_V);en=str(lang).lower()!='uk'
		warn_levels=('warn','warning');err_levels=('err','error','failed','fail')
		def _level(b):return str(b.get('level','info')or'info').strip().lower()
		warn_count=sum(1 for b in logs if _level(b) in warn_levels)
		err_count=sum(1 for b in logs if _level(b) in err_levels)
		problems=[b for b in logs if _level(b) in warn_levels+err_levels]
		source=problems[-1]if problems else(logs[-1]if logs else _B)
		no_messages='no messages'if en else'немає повідомлень'
		if source is _B:msg=no_messages;full_msg=msg
		else:
			raw=str(source.get('msg','')or'')
			msg=' '.join(raw.splitlines())
			ts=str(source.get('ts','')or'').strip()
			if ts and msg:msg=ts+'  '+msg;full_msg=ts+'  '+raw
			elif ts and not msg:msg=ts;full_msg=ts
			else:full_msg=raw
			msg=msg or no_messages;full_msg=full_msg or no_messages
		if len(msg)>120:msg=msg[:117].rstrip()+'...'
		pill=str(getattr(A.engine,'pill_type','idle')or'idle').strip().lower()
		if getattr(A.engine,'is_running',_F):result_key='running'
		elif pill in('err','error','failed','fail'):result_key='error'
		elif pill in('warn','warning','partial'):result_key='partial'
		elif pill in('ok','success','done','finished'):result_key='success'
		else:result_key='idle'
		labels={
			'success':('успіх','success'),
			'partial':('частковий','partial'),
			'error':('помилка','error'),
			'running':('виконується','running'),
			'idle':('очікування','idle'),
		}
		result=labels[result_key][1 if en else 0]
		result_label='Result'if en else'Результат'
		last_label='Last message'if en else'Останнє повідомлення'
		summary='%s: %s\nWARN: %s   ERR: %s\n%s: %s'%(result_label,result,warn_count,err_count,last_label,msg)
		A.log_summary_var.set(summary);A.log_result_var.set(result_label+': '+result);A.log_warn_var.set('WARN '+str(warn_count));A.log_err_var.set('ERR '+str(err_count));A.log_msg_var.set(last_label+': '+msg);A._log_msg_full=full_msg
		if hasattr(A,'log_summary_tooltip'):A.log_summary_tooltip.text=full_msg
		if hasattr(A,'btn_copy_err'):A.btn_copy_err.configure(state=_Y if err_count else _W)
		if hasattr(A,'btn_clear_log'):A.btn_clear_log.configure(text='Clear'if en else'Очистити')
		if hasattr(A,'btn_open_log'):A.btn_open_log.configure(text='Open log'if en else'Відкрити лог')
		if hasattr(A,'btn_copy_err'):A.btn_copy_err.configure(text='Copy error'if en else'Копіювати помилку')
		if hasattr(A,'btn_log_filter'):
			A.btn_log_filter.configure(text='Filter WARN + ERR'if en else'Фільтр WARN + ERR')
			try:A.btn_log_filter.configure(relief='solid'if getattr(A,'log_filter_problems',_F)else'flat')
			except Exception:0
		if hasattr(A,'log_result_label'):
			try:
				pal=A._get_palette();color=pal[_T]if result_key=='error'else pal[_b]if result_key=='partial'else pal[_K]if result_key=='success'else pal[_I];A.log_result_label.configure(fg=color)
			except Exception:0
	def _render_log_view(A,logs=None):
		if not hasattr(A,'txt_log')or not A.txt_log.winfo_exists():return
		if logs is None:
			with A.engine.lock:logs=list(A.engine.logs)
		else:logs=list(logs)
		source=[b for b in logs if isinstance(b,dict)];rendered=list(source)
		warn_levels=('warn','warning');err_levels=('err','error','failed','fail')
		def _level(b):return str(b.get('level','info')or'info').strip().lower()
		if getattr(A,'log_filter_problems',_F):rendered=[b for b in rendered if _level(b) in warn_levels+err_levels]
		levels={_Q:('OK','b_ok'),_S:('WARN','b_warn'),_z:('ERR','b_err'),_e:('INFO','b_info')}
		A.txt_log.configure(state=_Y);A.txt_log.delete(_c,_M)
		for b in rendered:
			y=_level(b);AH,AI=levels.get(y,('INFO','b_info'));ts=str(b.get('ts','')or'');msg=str(b.get('msg','')or'');A.txt_log.insert(_M,' %s '%AH,AI);A.txt_log.insert(_M,'  %s   '%ts,'dim');A.txt_log.insert(_M,msg+'\n',y if y in(levels)else _e)
		A.txt_log.configure(state=_W);A.txt_log.see(_M);A._center_log_vertically();A.last_log_len=len(source);A._last_log_item=source[-1]if source else _B
	def _toggle_log_filter(A):
		A.log_filter_problems=not getattr(A,'log_filter_problems',_F);A._render_log_view();A._update_log_summary()
	def _copy_last_error(A):
		with A.engine.lock:logs=list(A.engine.logs)
		for b in reversed(logs):
			if not isinstance(b,dict):continue
			if str(b.get('level','')or'').strip().lower()not in('err','error','failed','fail'):continue
			msg=str(b.get('msg','')or'');ts=str(b.get('ts','')or'').strip();text=ts+'  '+msg if ts else msg;text=text or'ERROR'
			try:A.root.clipboard_clear();A.root.clipboard_append(text);A.root.update()
			except Exception:0
			return
	def _toggle_log(A):
		A.log_tgl_expanded=not getattr(A,'log_tgl_expanded',_D)
		X=A.txt_log.master
		if A.log_tgl_expanded:
			if hasattr(A,'log_summary'):A.log_summary.pack_forget()
			X.pack(fill='both',expand=_D)
			A._render_log_view()
			A.card_log.grid(sticky='nsew')
			A.txt_log.configure(height=12)
			A.btn_log_tgl.configure(text='▴')
		else:
			X.pack_forget()
			if hasattr(A,'log_summary'):
				A.log_summary.pack(fill='x',expand=_D)
				A._update_log_summary()
			A.card_log.grid(sticky='nwe')
			A.txt_log.configure(height=3)
			A.btn_log_tgl.configure(text='▾')
		A.root.after(30,A._center_log_vertically)
	def open_raw_log_file(C):
		import subprocess as A,sys
		try:B=export_log_snapshot(C.engine.state)
		except Exception as F:C.engine.log(f"Не вдалося підготувати знімок backup.log: {F}",_S);return
		try:
			if os.name=='nt':os.startfile(B)
			elif sys.platform==_X:A.Popen(['open','-t',B])
			else:A.Popen(['xdg-open',B],stdin=A.DEVNULL,stdout=A.DEVNULL,stderr=A.DEVNULL)
		except Exception as F:C.engine.log(f"Не вдалося відкрити backup.log: {F}",_S)
	def apply_theme_and_mode(A,resize_win=_F,live_outer_wh=_B):
		Q=resize_win;A.metrics=_calc_screen_metrics(A.root,A.engine.state.get(_h,_i),A.engine.state.get(_m,0),live_outer_wh=live_outer_wh);E=A.metrics
		if Q:
			try:
				if A.root.state()=='zoomed':A.root.state(_Y)
			except Exception:0
			A.root.minsize(min(620,E[_n]),min(420,E[_o]));A.root.geometry(f"{E[_n]}x{E[_o]}+{E['pos_x']}+{E['pos_y']}")
		B=A._get_palette();C=E[_L];A.root._cur_font_sz=C;I,J=E['btn_px'],E['btn_py'];R,S=E['pad_x'],E['pad_y'];K=bool(A.engine.state.get(_a,_F));Z=A.engine.state.get(_r,_Z);import sys
		if sys.platform==_X:D='Menlo'if K else _AD
		elif sys.platform.startswith(_d):import tkinter.font as a;T=set(a.families(A.root))if not hasattr(A,'_lnx_f')else A._lnx_f;A._lnx_f=T;D=_AH if K else next((A for A in('Ubuntu',_AE,_AF,_AG)if A in T),'Sans')
		else:D=_A5 if K else B.get('font',_A4)
		if not K and A.engine.state.get('ui_font_family'):D=A.engine.state['ui_font_family']
		A._base_fam=D
		U=_A0 if K else B.get('relief',_A0);b=2 if U in('raised','groove')else 1;A.F_MAIN.configure(family=D,size=C);A.F_BOLD.configure(family=D,size=C);A.F_SUB.configure(family=D,size=max(8,C-1));A.F_CAP.configure(family=D,size=max(8,C-2));A.F_TITLE.configure(family=D,size=C+4);M,F,G,N=A.F_MAIN,A.F_BOLD,A.F_SUB,A.F_CAP
		try:A.root.option_add('*TCombobox*Listbox.font',M)
		except Exception:0
		A.root.configure(bg=B['bg']);A.body.configure(bg=B['bg'],padx=R,pady=S)
		if hasattr(A,'top_split'):A.top_split.configure(bg=B['bg'])
		if hasattr(A,'lbl_c2'):A.lbl_c2.configure(bg=B[_A],fg=B[_H],font=F)
		if hasattr(A,'lbl_stat_kpi'):A.lbl_stat_kpi.configure(bg=B[_A],fg=B[_P],font=G)
		if hasattr(A,'btn_burger'):A.btn_burger.configure(bg=B[_N],fg=B[_H],font=F)
		if hasattr(A,'btn_open_log'):A.btn_open_log.configure(bg=B[_N],fg=B[_P],font=G)
		if hasattr(A,'btn_cloud_badge'):V=bool(A.engine.state.get(_k));A.var_cloud_st.set('☁ pCloud: ON'if V else'☁ pCloud: OFF');A.btn_cloud_badge.configure(bg=B[_N],fg=B[_K]if V else B[_I],font=G)
		for c in(A.header,A.card_conn,A.card_stat,A.card_prog,A.card_log,A.footer):c.configure(bg=B[_A],outer_bg=B['bg'],highlightbackground=B[_O],padx=R,pady=S,relief=U,bd=b)
		def W(node):
			for C in node.winfo_children():
				if isinstance(C,tk.Frame)and not isinstance(C,HomeGridToggle):C.configure(bg=B[_O]if C is getattr(A,'conn_sep',_B)else B[_A],bd=0,highlightthickness=0);W(C)
		for d in(A.header,A.card_conn,A.card_stat,A.card_prog,A.card_log):W(d)
		A.lbl_title.configure(bg=B[_A],fg=B[_H],font=(D,C+4,_C));A.lbl_sub.configure(bg=B[_A],fg=B[_I],font=G);A.lbl_srv_badge.configure(bg=B[_A],bd=0,highlightthickness=0)
		for P in(A.lbl_c1,A.lbl_c4):P.configure(bg=B[_A],fg=B[_H],font=F)
		if hasattr(A,'log_summary_label'):A.log_summary_label.configure(bg=B[_A],fg=B[_I],font=G,wraplength=max(240,A.card_log.winfo_width()-32))
		if hasattr(A,'log_result_label'):A.log_result_label.configure(bg=B[_A],fg=B[_H],font=F)
		if hasattr(A,'log_warn_badge'):A.log_warn_badge.configure(bg='#fef3c7',fg='#b45309',font=G)
		if hasattr(A,'log_err_badge'):A.log_err_badge.configure(bg='#fee2e2',fg='#b91c1c',font=G)
		if hasattr(A,'log_summary'):A.log_summary.configure(bg=B[_A])
		A.lbl_stage.configure(bg=B[_A],fg=B[_H],font=(D,C+1,_C));A.lbl_sched_info.configure(bg=B[_N],fg=B[_I],highlightbackground=B[_O],font=G);A.lbl_pct.configure(bg=B[_N],fg=B[_K],highlightbackground=B[_O],font=F)
		for P in(A.l_srv,A.l_fav):P.configure(bg=B[_A],fg=B[_I],font=M)
		A.l_copies_hdr.configure(bg=B[_A],fg=B[_I],font=N)
		for e in(A.ent_srv,A.ent_dir,A.ent_net,A.ent_cld):e.configure(bg=B[_A6],fg=B[_H],insertbackground=B[_H],highlightbackground=B[_O],highlightcolor=B[_f],font=M)
		for(_ik,(_kf,_kv,_kl))in enumerate(getattr(A,'_kpi_w',[])):_kf.configure(bg=B[_A]);_kv.configure(bg=B[_A],fg=B[_P]if _ik==0 else B[_H]if _ik==1 else B[_K],font=F);_kl.configure(bg=B[_A],fg=B[_I],font=N)
		for(j,f,g,k)in getattr(A,_AQ,{}).values():f.configure(bg=B[_A],fg=B[_I],font=N);g.configure(bg=B[_A],fg=B[_P],font=G)
		if hasattr(A,'t3_cap'):A.t3_cap.configure(bg=B[_A],fg=B[_I],font=N);A.t3_val.configure(bg=B[_A],fg=B[_P],font=F)
		if hasattr(A,'t3_sub'):A.t3_sub.configure(bg=B[_N],fg=B[_H],font=(D,max(7,C-3)))
		if hasattr(A,'last_box'):A.last_box.configure(bg=B[_N],highlightbackground=B[_O]);A.last_inner.configure(bg=B[_N]);A.t3_cap.configure(bg=B[_N]);A.t3_val.configure(bg=B[_N]);A.last_stripe.configure(bg=B[_K])
		if hasattr(A,'disk_bar'):A.disk_bar.configure(bg=B[_N],highlightbackground=B[_O])
		if hasattr(A,'lbl_disk_pct'):A.lbl_disk_pct.configure(bg=B[_A],fg=B[_H],font=F);A.lbl_disk_det.configure(bg=B[_A],fg=B[_I],font=G)
		if hasattr(A,'lbl_spark'):A.lbl_spark.configure(bg=B[_A],fg=B[_I],font=N)
		if hasattr(A,'spark_cv'):A.spark_cv.configure(bg=B[_N],highlightbackground=B[_O])
		if hasattr(A,'lbl_pct'):A.lbl_pct.configure(bg=B[_N],fg=B[_K],highlightbackground=B[_O],font=F)
		A.pbar.configure(height=max(22,C*2+2));A.txt_log.configure(bg=B['log_bg'],fg=B[_H],font=(D,C));A.txt_log.tag_configure('dim',foreground=B[_I]);A.txt_log.tag_configure(_Q,foreground=B[_H]);A.txt_log.tag_configure(_S,foreground=B[_b]);A.txt_log.tag_configure(_z,foreground=B[_T]);A.txt_log.tag_configure(_e,foreground=B[_H]);A.txt_log.tag_configure('b_ok',background='#dcfce7',foreground='#15803d',font=(D,max(8,C-1),_C));A.txt_log.tag_configure('b_info',background=B[_N],foreground=B[_I],font=(D,max(8,C-1)));A.txt_log.tag_configure('b_warn',background='#fef3c7',foreground='#b45309',font=(D,max(8,C-1),_C));A.txt_log.tag_configure('b_err',background='#fee2e2',foreground='#b91c1c',font=(D,max(8,C-1),_C));H=B[_I]
		for O in(A.btn_scan,A.btn_hist,A.btn_dir,A.btn_open_dir,A.btn_net,A.btn_about):O.configure(highlightbackground=B[_O],relief=_A0,bd=1);O.configure(bg=B[_N],fg=B[_H],disabledforeground=H,activebackground=B[_O],activeforeground=B[_H],font=G,padx=max(6,I-2),pady=max(0,J-1))
		A.btn_clear_log.configure(bg=B[_N],fg=B[_I],disabledforeground=H,activebackground=B[_O],activeforeground=B[_H],font=G,padx=max(6,I-2),pady=1);A.btn_conn.configure(bg=B[_f],fg=_q,activebackground=B[_P],activeforeground=_q,disabledforeground=H,font=F,padx=I+8,pady=max(1,J-1));_fy=max(10,J+8);_ff=(D,C+1,_C);A.btn_start.configure(bg=B[_K],fg=B[_AM],activebackground='#34d399',activeforeground=B[_AM],disabledforeground=H,font=_ff,padx=I+20,pady=_fy)
		A._style_period_btns(B,G)
		for O in(A.btn_analyze,A.btn_ops_hist,A.btn_stats,A.btn_cstats):O.configure(bg=B[_N],fg=B[_H],activebackground=B[_O],activeforeground=B[_H],highlightbackground=B[_O],relief=_A0,bd=1,disabledforeground=H,font=G,padx=max(4,I-4),pady=max(5,J+1))
		for O in(A.btn_strat,A.btn_about):O.configure(bg=B[_N],fg=B[_I],activebackground=B[_O],activeforeground=B[_H],highlightbackground=B[_O],relief=_A0,bd=1,disabledforeground=H,font=(D,C+1),padx=I+14,pady=_fy)
		A.btn_exit.configure(bg=B[_N],fg=B[_T],activebackground=B[_T],activeforeground=_q,highlightbackground=B[_O],relief=_A0,bd=1,disabledforeground=H,font=(D,C+1),padx=I+14,pady=_fy)
		if hasattr(A,'btn_refresh_cld'):A.btn_refresh_cld.configure(bg=B[_N],fg=B[_P],highlightbackground=B[_O],font=G)
		if hasattr(A,'btn_pick_lan'):A.btn_pick_lan.configure(bg=B[_N],fg=B[_K],disabledforeground=H,font=F,padx=I,pady=J)
		if hasattr(A,'btn_theme'):h=_AN if Z==_Z else'🌙 Темна тема';A.btn_theme.configure(text=h,bg=B[_N],fg=B[_H],activebackground=B[_O],activeforeground=B[_H],relief=_A0,bd=1,font=G,padx=8,pady=2)
		Y=f"{E['outer_w']}×{E['outer_h']}";i=f"LITE ({Y}) ▾"if K else f"Графіка ({Y}) ▾";A.btn_mode.configure(text=i,bg=B[_A],fg=B[_I],relief='flat',bd=0,disabledforeground=H,font=G,padx=6,pady=2);A.btn_scan.configure(bg=B[_N],fg=B[_H],activebackground=B[_O],activeforeground=B[_H],highlightbackground=B[_O],relief=_A0,bd=1,font=G,padx=8,pady=0);A._render_fav_servers();A._update_mirror_btn()
		try:
			if Q:A._ignore_resize_until=time.time()+.5
			A.root.update_idletasks();A.root.minsize(620,420)
		except Exception:0
		L=A.engine.state.get(_U,_V);A.root._cur_lang=L;A.root.title(tr(f"HomeGrid Backup v{SCRIPT_VER} (від {BUILD_DATE})",L));apply_widget_i18n(A.root,L);A.btn_stats.configure(text='\U0001f4ca \u041b\u043e\u043a\u0430\u043b\u044c\u043d\u043e'if L=='uk'else'\U0001f4ca Local Stats');A.btn_cstats.configure(text='\u26a1 \u0428\u0432\u0438\u0434\u043a\u0456\u0441\u0442\u044c'if L=='uk'else'\u26a1 Work Speed');A.btn_ops_hist.configure(text='\U0001f4cb \u0416\u0443\u0440\u043d\u0430\u043b'if L=='uk'else'\U0001f4cb Journal');A.btn_analyze.configure(text='\u2714 \u041f\u0435\u0440\u0435\u0432\u0456\u0440\u043a\u0430 SHA'if L=='uk'else'\u2714 Verify SHA');A.l_dir.configure(text='\u041b\u043e\u043a\u0430\u043b\u044c\u043d\u0430 \u043f\u0430\u043f\u043a\u0430:'if L=='uk'else'Local Folder:');A.btn_conn.configure(text='Підключити'if L=='uk'else'Connect');A.btn_hist.configure(text='Історія'if L=='uk'else'History');A.btn_dir.configure(text='📂 Обрати'if L=='uk'else'📂 Choose');A.btn_strat.configure(text='⚙ Налаштування'if L=='uk'else'⚙ Settings');A.btn_about.configure(text='ℹ Про програму'if L=='uk'else'ℹ About');A.btn_exit.configure(text='✖ Вихід'if L=='uk'else'✖ Exit');A.lbl_c1.configure(text='\u041f\u0456\u0434\u043a\u043b\u044e\u0447\u0435\u043d\u043d\u044f'if L=='uk'else'Connection');A.lbl_c4.configure(text='Системний лог'if L=='uk'else'System log');fix_mac_buttons(A.root,B)
		if hasattr(A,'_setup_native_menubar'):A._setup_native_menubar()
		if hasattr(A,'_conn_grid')and A._conn_grid.winfo_exists():A._conn_grid.columnconfigure(0,minsize=max(106,C*11));A._conn_grid.columnconfigure(2,minsize=max(76,C*7));A._conn_grid.columnconfigure(3,minsize=max(128,C*13))
		for _sg in('_last_disk_sig','_last_spark_sig','_last_pill_sig','_last_lb_sig'):setattr(A,_sg,_B)
		def _reflow_now():
			try:
				if not A.root.winfo_exists():return
				A._ignore_resize_until=time.time()+.5;A.root.update_idletasks()
				if not Q and A.root.state()==_Y:
					_rw,_rh=A.root.winfo_width(),A.root.winfo_height();_rx,_ry=A.root.winfo_x(),A.root.winfo_y()
					if _rw>=500 and _rh>=350:A.root.geometry(f'{_rw+1}x{_rh}+{_rx}+{_ry}');A.root.update_idletasks();A.root.geometry(f'{_rw}x{_rh}+{_rx}+{_ry}')
				A._center_log_vertically()
			except Exception:0
		A.root.after(20,_reflow_now)
	def on_scan_btn_click(A):
		D=getattr(A.engine,_AR,[])or[]
		if not D:A.do_scan();return
		E=A.engine.state.get(_U,_V);C=A._get_palette();G=A.metrics[_L];B=tk.Menu(A.root,tearoff=0,bg=C[_A],fg=C[_H],activebackground=C[_f],activeforeground=_q,font=(A._base_fam,G))
		for(F,H,I)in D:B.add_command(label=tr(f"{F}   (TCP: {H} мс, API: {I} мс)",E),command=lambda u=F:A._select_discovered_server(u))
		B.add_separator();B.add_command(label=tr(_A8,E),command=A.do_scan);B.tk_popup(A.btn_scan.winfo_rootx(),A.btn_scan.winfo_rooty()+A.btn_scan.winfo_height())
	def _select_discovered_server(A,url):save_server_auth(A.engine.state,A.engine.state.get(_v));B=url;A.var_srv.set(B);A.engine.state[_v]=B;apply_server_auth(A.engine.state,B);A._last_synced_srv=B;commit_state(A.engine.state);A._render_fav_servers();A.engine.log(f"Обрано виявлений у мережі сервер: {B}",_Q)
	def _add_current_to_favs(A):
		A._apply_srv_autofill();B=A.var_srv.get().strip().rstrip('!').rstrip('/')
		if not B:return
		C=[A.strip().rstrip('!').rstrip('/')for A in A.engine.state.get(_u)or[]if A.strip()]
		if B not in C:C.append(B);A.engine.state[_u]=C[:8];save_server_auth(A.engine.state,B);commit_state(A.engine.state);A._render_fav_servers()
	def _remove_from_favs(A,url):B=(url or'').strip().rstrip('/');A.engine.state[_u]=[A for A in A.engine.state.get(_u)or[]if A.strip().rstrip('/')!=B];remove_server_auth(A.engine.state,B);commit_state(A.engine.state);A._render_fav_servers()
	def _pick_fav_server(A,url):save_server_auth(A.engine.state,A.engine.state.get(_v));B=url;A.var_srv.set(B);A.engine.state[_v]=B;apply_server_auth(A.engine.state,B);A._last_synced_srv=B;commit_state(A.engine.state);A._render_fav_servers()
	def _render_fav_servers(A):
		if not hasattr(A,'fav_bar')or not A.fav_bar.winfo_exists():return
		for J in A.fav_bar.winfo_children():J.destroy()
		B=A._get_palette();K=A.engine.state.get(_U,_V);I=max(8,A.metrics[_L]-1);F=(A.var_srv.get()or'').strip().rstrip('/');G=[A.strip().rstrip('/')for A in A.engine.state.get(_u)or[]if A.strip()]
		for C in G[:4]:D=C==F;E=C.replace('http://','').replace('https://','');E=E[:19]+'...'if len(E)>22 else E;L='★'if D else'☆';H=AppleButton(A.fav_bar,text=f"{L} {E}",command=lambda t=C:A._pick_fav_server(t),bg=B[_f]if D else B[_N],fg=B[_A7]if D else B[_H],activebackground=B[_O],activeforeground=B[_H],bd=1,relief=_A0,highlightthickness=1,highlightbackground=B[_P]if D else B[_O],font=(A._base_fam,I,_C if D else _Y),padx=8,pady=2,cursor=_G);H.pack(side=_E,padx=(0,4),pady=1);H.bind('<Button-3>',lambda _e,t=C:A._remove_from_favs(t));ToolTip(H,f"{C} (ПКМ — прибрати з обраних)")
		if F and F not in G and len(G)<8:M=AppleButton(A.fav_bar,text=tr('+ Додати',K),command=A._add_current_to_favs,bg=B[_N],fg=B[_P],activebackground=B[_O],activeforeground=B[_H],bd=1,relief=_A0,highlightthickness=1,highlightbackground=B[_O],font=(A._base_fam,I,_C),padx=8,pady=2,cursor=_G);M.pack(side=_E,padx=(0,4),pady=1)
	def toggle_theme_quick(A):B=A.engine.state.get(_r,_Z);A.engine.state[_r]='light'if B==_Z else _Z;A.engine.state[_a]=_F;commit_state(A.engine.state);A.apply_theme_and_mode(resize_win=_F)
	def open_mode_menu(A):
		D=A._get_palette();F=A.metrics[_L];B=tk.Menu(A.root,tearoff=0,bg=D[_A],fg=D[_H],activebackground=D[_f],activeforeground=_q,font=(A._base_fam,F));C=A.engine.state.get(_U,_V);B.add_command(label=tr('✨ Повна графіка (стандартний режим)',C),command=lambda:A._set_graphic_mode(_F));B.add_command(label=tr('⚡ Ультралегкий LITE-режим (швидкий текст)',C),command=lambda:A._set_graphic_mode(_D));B.add_separator();G=A.engine.state.get(_h,_i)
		for(E,H)in UI_SCALE_LABELS:I='✔ 'if E==G else'    ';B.add_command(label=f"{I}{tr(H,C)}",command=lambda c=E:A._set_screen_scale_quick(c))
		B.add_separator();B.add_command(label=tr('⚙️ Налаштування екрана та шрифту...',C),command=A.open_settings);J=A.btn_mode.winfo_rootx();K=A.btn_mode.winfo_rooty()+A.btn_mode.winfo_height();B.tk_popup(J,K)
	def _set_graphic_mode(A,is_lite):A.engine.state[_a]=bool(is_lite);commit_state(A.engine.state);A.apply_theme_and_mode(resize_win=_D)
	def _set_screen_scale_quick(A,scale_code):A.engine.state[_h]=scale_code;A.engine.state[_m]=0;commit_state(A.engine.state);A.apply_theme_and_mode(resize_win=_D)
	def _apply_srv_autofill(A):
		try:
			B=A.var_srv.get().strip()
			if not B or B.endswith(':'):return
			C,E=normalize_server_url(B)
			if C:
				D=f"{C}!"if E else C
				if D!=B:
					A.var_srv.set(D)
					try:A.ent_srv.icursor(_M)
					except Exception:0
		except Exception:0
	def _update_mirror_btn(A):
		Q='net';L='● офлайн';import shutil as R;F=A.engine.state.get(_U,_V);M=bool(getattr(A.engine,'is_running',_F));I=bool(A.engine.state.get(_AO,_D));J=bool(A.engine.state.get(_l,_F));S=(A.var_dir.get()or'').strip();T=(A.var_net_dir.get()or'').strip();B=A._get_palette();N=A.metrics[_L];C=getattr(A,'_base_fam',_A4),max(8,N-1);A.var_net_en.set(J);A.chk_net_tog.apply_style(palette=B,state=_W if M else _Y,font_sz=max(8,N-1))
		A.l_dir.configure(bg=B[_A],fg=B[_H]if I else B[_I],font=C);A.l_net.configure(bg=B[_A],fg=B[_H]if J else B[_I],font=C)
		with A.engine.lock:_ds_all=dict(getattr(A.engine,_A2,{})or{})
		for(V,O,W,X,D,E,K)in(('loc',I,A.ent_dir,A.btn_dir,A.var_loc_st,A.lbl_loc_st,S),(Q,J,A.ent_net,A.btn_net,A.var_net_st,A.lbl_net_st,T)):
			P=_W if M or not O else _Y;W.configure(state=P,bg=B[_A6],fg=B[_H],disabledbackground=B[_A],disabledforeground=B[_I]);X.configure(state=P)
			if not O or not K:D.set('?');E.configure(bg=B[_A],fg=B[_I],font=C)
			else:
				G=dict(_ds_all.get(V)or{})if _ds_all.get(V)is not _B else _B
				if G is _B:D.set('? ...');E.configure(bg=B[_A],fg=B[_I],font=C)
				elif G.get(_Q):H=G.get(_AA,-1);D.set(f"? {H} "+('??'if F=='uk'else'GB')if H>=0 else'? Online');E.configure(bg=B[_A],fg=B[_b]if G.get('stale')else B[_K],font=C)
				else:D.set(tr(L,F));E.configure(bg=B[_A],fg=B[_T],font=C)
		if hasattr(A.engine,_AB):A.engine.request_dest_stats_refresh()
	def open_backup_folder(A):B=A.var_dir.get().strip()or A.engine.state.get(_R)or DEFAULT_BACKUP_DIR;open_folder_native(B)
	def _center_log_vertically(A):
		B='vcenter'
		try:
			if not hasattr(A,'txt_log')or not A.txt_log.winfo_exists():return
			C=A.txt_log.winfo_height()
			if C<=24:return
			D=A.txt_log.get(_c,'end-1c')
			if not D.strip():A.txt_log.tag_remove(B,_c,_M);return
			G=D.splitlines();E=len(G);H=A.metrics.get(_L,10);I=max(18,int(H*1.9));F=E*I;A.txt_log.tag_remove(B,_c,_M);J=int(185*A.metrics.get('k',1.))
			if 0<E<=5 and F+14<C<=J:K=max(2,int((C-F)//2)-4);A.txt_log.tag_configure(B,spacing1=K);A.txt_log.tag_add(B,_c,'1.end')
		except Exception:0
	def clear_log_view(A):
		clear_ok=_D;clear_err=_B
		try:clear_file_log(get_logs_dir(A.engine.state),get_log_mirror_dir(A.engine.state))
		except Exception as F:clear_ok=_F;clear_err=F
		with A.engine.lock:
			A.engine.logs.clear()
			if clear_ok and hasattr(A.engine,'_file_log_buf'):A.engine._file_log_buf.clear()
		if clear_ok:
			if hasattr(A.engine,'_log_idx_path'):A.engine._log_idx_path=_B
			if hasattr(A.engine,'_log_idx_pos'):A.engine._log_idx_pos=0
			if hasattr(A.engine,'_log_idx_rows'):A.engine._log_idx_rows=[]
			if hasattr(A.engine,'_log_idx_seen'):A.engine._log_idx_seen=set()
			if hasattr(A.engine,'_file_log_last_flush'):A.engine._file_log_last_flush=time.monotonic()
			C=getattr(A,'_chart_cache',_B)
			if C:
				C['checked_mono']=0.;C['key']=_B;C['log_sig']=_B;C['retry_not_before']=0.
			A._last_spark_sig=_B
		A.last_log_len=-1;A._last_log_item=_B
		if clear_ok:
			A._render_log_view([]);A._update_log_summary([])
		else:
			A.engine.log('Не вдалося очистити backup.log: '+str(clear_err),_S);A._render_log_view();A._update_log_summary()
	def do_connect(A):A._apply_srv_autofill();threading.Thread(target=run_connect_task,args=(A.engine,A.var_srv.get(),_F),daemon=_D).start()
	def do_scan(A):threading.Thread(target=run_scan_task,args=(A.engine,),daemon=_D).start()
	def do_backup(A):A._apply_srv_autofill();A.save_net_manual();threading.Thread(target=run_backup_task,args=(A.engine,A.var_srv.get(),_F,_F,_F),daemon=_D).start()
	def reset_pins(A):
		if not A.engine.is_running:A.engine.state['session_token']=A.engine.state['login_pin']=A.engine.state['editor_pin']=A.engine.state['server_pins_json']='';commit_state(A.engine.state);A.engine.log('Збережені PIN-коди та токен сесії очищено (Keyring / .env).',_S)
	def choose_dir(A):
		B=choose_folder_native(A.engine.state[_R])
		if B:A.engine.state[_R]=B;A.var_dir.set(B);commit_state(A.engine.state);A.engine._chart_rev=getattr(A.engine,'_chart_rev',0)+1;A.engine._archive_snapshot_cache_time=0;A.engine.log(f"Папку збереження змінено на: {B}",_Q)
	def _pump_chart_results(A):
		if getattr(A,'_chart_shutdown',_F):return
		Q=getattr(A,'_chart_result_queue',_B)
		if Q is not _B:
			while _D:
				try:F=Q.get_nowait()
				except queue.Empty:break
				try:F()
				except Exception:0
		try:
			if A.root.winfo_exists():A.root.after(30,A._pump_chart_results)
		except Exception:0
	def _chart_log_sig(A):
		try:
			B=os.stat(os.path.join(get_logs_dir(A.engine.state),'backup.log'));return B.st_mtime_ns,B.st_size
		except Exception:return 0,0
	def _get_chart_series_async(A,limit=120,days=30):
		C=getattr(A,'_chart_cache',_B)
		if C is _B:
			C={'key':_B,'log_sig':_B,'series':[],'checked_mono':0.,'updated_mono':0.,'scheduled':_F,'request_seq':0,'retry_not_before':0.};A._chart_cache=C
		series=C.get('series')or[]
		if getattr(A,'_chart_shutdown',_F):return series
		if not hasattr(A.engine,'get_backup_size_series'):return series
		try:limit=int(limit);days=int(days)
		except Exception:return series
		rev=int(getattr(A.engine,'_chart_rev',0)or 0);backup_dir=str(A.engine.state.get(_R,'')or'');key=(limit,days,rev,backup_dir);log_sig=A._chart_log_sig();now=time.monotonic();checked=float(C.get('checked_mono',0.)or 0.);age=max(0.,now-checked)
		need=C.get('key')!=key or checked==0. or age>=30. or C.get('log_sig')!=log_sig
		retry_ok=now>=float(C.get('retry_not_before',0.)or 0.)
		if need and not C.get('scheduled',_F)and retry_ok:
			C['scheduled']=_D;C['request_seq']=int(C.get('request_seq',0)or 0)+1;seq=C['request_seq'];C['retry_not_before']=0.
			def _schedule(F):
				if getattr(A,'_chart_shutdown',_F):return _F
				try:
					A._chart_result_queue.put(F);return _D
				except Exception:return _F
			def _apply_result(ok,result):
				if seq!=C.get('request_seq',0):return
				C['scheduled']=_F
				if getattr(A,'_chart_shutdown',_F):return
				try:
					if not A.root.winfo_exists():return
				except Exception:return
				if not ok:
					C['retry_not_before']=time.monotonic()+5.;return
				C['key']=key;C['log_sig']=A._chart_log_sig();C['series']=result;C['checked_mono']=time.monotonic();C['updated_mono']=C['checked_mono'];C['retry_not_before']=0.;A._last_spark_sig=_B
				_schedule(A._poll_ui)
				if getattr(A,'_chart_modal',_B)is not _B and callable(getattr(A,'_chart_modal_redraw',_B)):_schedule(A._chart_modal_redraw)
			def _worker():
				ok=_D;result=_B
				try:result=list(A.engine.get_backup_size_series(limit=limit,days=days)or[]);ok=_D
				except Exception:ok=_F;result=_B
				if not _schedule(lambda:_apply_result(ok,result)):C['scheduled']=_F
			try:threading.Thread(target=_worker,name='chart-series-reader',daemon=_D).start()
			except Exception:C['scheduled']=_F;C['retry_not_before']=time.monotonic()+5.
		return series
	def _chart_series(A):
		pd=int(getattr(A,'_chart_period',30)or 0)
		return A._get_chart_series_async(limit=0 if pd==0 else 120,days=pd)if hasattr(A.engine,'get_backup_size_series')else()
	def open_chart_modal(A):
		old=getattr(A,'_chart_modal',None)
		if old is not None:
			try:
				if old.winfo_exists():old.lift();return
			except Exception:0
		A._get_chart_series_async(limit=0,days=0)
		lang=A.engine.state.get('lang','en');_tx=lambda s:tr(s,lang)
		dark=A.engine.state.get('theme','dark')!='light'
		bg='#0b1220'if dark else'#ffffff';card='#131c31'if dark else'#f1f5f9';txt='#e5e7eb'if dark else'#111827';sub='#94a3b8'if dark else'#64748b';grid='#1e293b'if dark else'#e2e8f0';fam=A._base_fam;_umb='\u041c\u0411'if lang=='uk'else'MB';_ugb='\u0413\u0411'if lang=='uk'else'GB'
		c_up='#22c55e';c_dn='#3b82f6';c_eq='#64748b';c_line='#7dd3fc';c_avg='#38bdf8';c_acc='#2563eb'
		RW,RH=A.root.winfo_width(),A.root.winfo_height();W=max(560,int(RW*0.8));H=max(420,int(RH*0.8))
		dlg=tk.Toplevel(A.root,bg=bg);dlg.title(_tx('\u0414\u0438\u043d\u0430\u043c\u0456\u043a\u0430 \u0440\u043e\u0437\u043c\u0456\u0440\u0456\u0432 \u0430\u0440\u0445\u0456\u0432\u0456\u0432'));dlg.transient(A.root)
		dlg.geometry(f"{W}x{H}+{A.root.winfo_rootx()+(RW-W)//2}+{A.root.winfo_rooty()+(RH-H)//2}")
		A._chart_modal=dlg
		def _close():
			A._chart_modal=None;A._chart_modal_redraw=_B;dlg.destroy()
		dlg.protocol('WM_DELETE_WINDOW',_close)
		hdr=tk.Frame(dlg,bg=bg,padx=16,pady=10);hdr.pack(fill='x')
		tk.Label(hdr,text='\U0001f4ca  '+_tx('\u0414\u0438\u043d\u0430\u043c\u0456\u043a\u0430 \u0440\u043e\u0437\u043c\u0456\u0440\u0456\u0432 \u0430\u0440\u0445\u0456\u0432\u0456\u0432'),bg=bg,fg=txt,font=(fam,14,'bold')).pack(side='left')
		pbar=tk.Frame(hdr,bg=bg);pbar.pack(side='right');pbtns={}
		def _set_p(d):
			A._chart_period=d;A._last_spark_sig=None;redraw()
		def _tog_y(_e=None):
			A.engine.state['chart_fixed_y']=not bool(A.engine.state.get('chart_fixed_y',False));commit_state(A.engine.state);A._last_spark_sig=None;redraw()
		btn_y=tk.Label(pbar,text='',font=(fam,10,'bold'),padx=10,pady=5,bg=card,fg='#38bdf8',highlightbackground=grid,highlightthickness=1,bd=0,relief='flat',cursor='hand2')
		btn_y.bind('<Button-1>',_tog_y);btn_y.pack(side='left',padx=(0,10))
		for pd,pl in((7,_tx('7 \u0434\u043d\u0456\u0432')),(30,_tx('30 \u0434\u043d\u0456\u0432')),(90,_tx('90 \u0434\u043d\u0456\u0432')),(0,_tx('\u0423\u0441\u0456'))):
			_ptips={7:_tx('\u041f\u043e\u043a\u0430\u0437\u0430\u0442\u0438 \u0430\u0440\u0445\u0456\u0432\u0438 \u0437\u0430 \u043e\u0441\u0442\u0430\u043d\u043d\u0456 7 \u0434\u043d\u0456\u0432'),30:_tx('\u041f\u043e\u043a\u0430\u0437\u0430\u0442\u0438 \u0430\u0440\u0445\u0456\u0432\u0438 \u0437\u0430 \u043e\u0441\u0442\u0430\u043d\u043d\u0456 30 \u0434\u043d\u0456\u0432'),90:_tx('\u041f\u043e\u043a\u0430\u0437\u0430\u0442\u0438 \u0430\u0440\u0445\u0456\u0432\u0438 \u0437\u0430 \u043e\u0441\u0442\u0430\u043d\u043d\u0456 90 \u0434\u043d\u0456\u0432'),0:_tx('\u041f\u043e\u043a\u0430\u0437\u0430\u0442\u0438 \u0432\u0441\u0456 \u0434\u043e\u0441\u0442\u0443\u043f\u043d\u0456 \u0430\u0440\u0445\u0456\u0432\u0438')};b=tk.Label(pbar,text=pl,font=(fam,10,'bold'),padx=12,pady=5,bg=card,fg=txt,highlightbackground=grid,highlightthickness=1,bd=0,relief='flat',cursor='hand2');b.bind('<Button-1>',lambda _e,d=pd:_set_p(d));b.pack(side='left',padx=3);pbtns[pd]=b;ToolTip(b,_ptips[pd])
		cards=tk.Frame(dlg,bg=bg,padx=16);cards.pack(fill='x');card_vars=[]
		for _k in range(4):
			f=tk.Frame(cards,bg=card,padx=14,pady=8);f.pack(side='left',fill='x',expand=True,padx=4)
			t=tk.Label(f,bg=card,fg=sub,font=(fam,9));t.pack(anchor='w')
			v=tk.Label(f,bg=card,fg=txt,font=(fam,14,'bold'));v.pack(anchor='w')
			card_vars.append((t,v))
		cv=tk.Canvas(dlg,bg=bg,highlightthickness=0);cv.pack(fill='both',expand=True,padx=16,pady=(10,0))
		leg=tk.Frame(dlg,bg=bg,padx=16);leg.pack(fill='x',pady=(6,12))
		tk.Label(leg,text='\u25a0 '+_tx('\u0417\u0431\u0456\u043b\u044c\u0448\u0435\u043d\u043d\u044f'),bg=bg,fg=c_up,font=(fam,10)).pack(side='left',padx=(0,12))
		tk.Label(leg,text='\u25a0 '+_tx('\u0417\u043c\u0435\u043d\u0448\u0435\u043d\u043d\u044f'),bg=bg,fg=c_dn,font=(fam,10)).pack(side='left',padx=(0,12))
		tk.Label(leg,text='\u25a0 '+('No change / first'if lang!='uk'else'\u0411\u0435\u0437 \u0437\u043c\u0456\u043d / \u043f\u0435\u0440\u0448\u0438\u0439 \u0430\u0440\u0445\u0456\u0432'),bg=bg,fg=c_eq,font=(fam,10)).pack(side='left',padx=(0,12))
		tk.Label(leg,text='--- '+('average size'if lang!='uk'else'\u0441\u0435\u0440\u0435\u0434\u043d\u0456\u0439 \u0440\u043e\u0437\u043c\u0456\u0440'),bg=bg,fg=c_avg,font=(fam,10)).pack(side='left')
		per_lbl=tk.Label(leg,text='',bg=bg,fg=sub,font=(fam,10,'bold'));per_lbl.pack(side='right')
		nodes=[]
		def redraw(_e=None):
			_fix_y=bool(A.engine.state.get('chart_fixed_y',False))
			_ylbl=('\u0428\u043a\u0430\u043b\u0430 Y: \u0424\u0456\u043a\u0441.'if _fix_y else'\u0428\u043a\u0430\u043b\u0430 Y: \u0410\u0432\u0442\u043e')if lang=='uk'else('Y-Scale: Fixed'if _fix_y else'Y-Scale: Auto')
			btn_y.configure(text=_ylbl,bg=c_acc if _fix_y else card,fg='#ffffff'if _fix_y else'#38bdf8',highlightbackground='#38bdf8'if _fix_y else grid)
			for pd,b in pbtns.items():
				on=pd==getattr(A,'_chart_period',30)
				b.configure(bg=c_acc if on else card,fg='#ffffff'if on else txt,highlightbackground='#38bdf8'if on else grid)
			rows=A._chart_series();cw,ch=cv.winfo_width(),cv.winfo_height()
			_per=int(getattr(A,'_chart_period',30)or 0)
			_ptxt=('\u0423\u0441\u0456'if lang=='uk'else'All')if _per<=0 else(f'{_per} \u0434\u043d\u0456\u0432'if lang=='uk'else f'{_per} days')
			_aunit='\u0430\u0440\u0445.'if lang=='uk'else'arch.'
			per_lbl.configure(text=f'{_ptxt} \u2022 {len(rows)} {_aunit}')
			if not rows:
				for(lt,lv),(tt,vv,vc)in zip(card_vars,[(_tx('\u041a\u0456\u043b\u044c\u043a\u0456\u0441\u0442\u044c \u0430\u0440\u0445\u0456\u0432\u0456\u0432'),'0',txt),(_tx('\u0417\u0430\u0433\u0430\u043b\u044c\u043d\u0438\u0439 \u0440\u043e\u0437\u043c\u0456\u0440'),f'0 {_umb}',txt),(_tx('\u0421\u0435\u0440\u0435\u0434\u043d\u0456\u0439 \u0440\u043e\u0437\u043c\u0456\u0440'),f'0 {_umb}',txt),(_tx('\u0417\u043c\u0456\u043d\u0430 \u0437\u0430 \u043f\u0435\u0440\u0456\u043e\u0434'),f'0 {_umb} (0.0%)',txt)]):lt.configure(text=tt);lv.configure(text=vv,fg=vc)
				cv.delete('all');nodes.clear()
				if cw>=200 and ch>=120:cv.create_text(cw//2,ch//2,text=_tx('\u041d\u0435\u043c\u0430\u0454 \u0430\u0440\u0445\u0456\u0432\u0456\u0432 \u0434\u043b\u044f \u0433\u0440\u0430\u0444\u0456\u043a\u0430'),fill=sub,font=(fam,11))
				return
			if cw<200 or ch<120:return
			mbs=[r[1] for r in rows];_all_mbs=[r[1] for r in A._get_chart_series_async(limit=0,days=0)]if _fix_y else mbs
			n=len(rows);total=sum(mbs);avg=total/n;chg=mbs[-1]-mbs[0] if n>1 else 0.0;pct=chg/mbs[0]*100 if n>1 and mbs[0]>0 else 0.0
			sg='+'if chg>=0 else'\u2212';ccol=c_up if chg>0 else c_dn if chg<0 else txt;tot_s=f"{total/1024:.2f} {_ugb}"if total>=1024 else f"{total:.1f} {_umb}"
			cvals=[(_tx('\u041a\u0456\u043b\u044c\u043a\u0456\u0441\u0442\u044c \u0430\u0440\u0445\u0456\u0432\u0456\u0432'),str(n),txt),(_tx('\u0417\u0430\u0433\u0430\u043b\u044c\u043d\u0438\u0439 \u0440\u043e\u0437\u043c\u0456\u0440'),tot_s,txt),(_tx('\u0421\u0435\u0440\u0435\u0434\u043d\u0456\u0439 \u0440\u043e\u0437\u043c\u0456\u0440'),f"{avg:.1f} {_umb}",txt),(_tx('\u0417\u043c\u0456\u043d\u0430 \u0437\u0430 \u043f\u0435\u0440\u0456\u043e\u0434'),f"{sg}{abs(chg):.1f} {_umb} ({sg}{abs(pct):.1f}%)",ccol)]
			for(lt,lv),(tt,vv,vc)in zip(card_vars,cvals):lt.configure(text=tt);lv.configure(text=vv,fg=vc)
			cv.delete('all');nodes.clear();L,R,T,Bm=64,20,30,40;base=ch-Bm;top=T;span=max(1,base-top);mx=max(_all_mbs or mbs)*1.15
			cv.create_text(L-8,8,text=_tx('\u0420\u043e\u0437\u043c\u0456\u0440')+f', {_umb}',anchor='nw',fill=sub,font=(fam,9))
			for g in range(5):y=base-span*g/4;cv.create_line(L,y,cw-R,y,fill=grid,dash=(2,3));cv.create_text(L-10,y,text=f"{mx*g/4:.0f}",anchor='e',fill=sub,font=(fam,9))
			slot=(cw-L-R)/n;bw=max(6,min(60,int(slot*0.64)));lbl_step=max(1,-(-n*40//max(60,int(cw-L-R))));tops=[];avg_y=base-span*avg/mx;prev=None
			for i,(lbl,mb,fn,ts)in enumerate(rows):
				cx=L+(i+0.5)*slot;h=max(2,span*mb/mx);y=base-h;tops.append((cx,y));d=mb-prev if prev is not None else None;col=c_eq if d is None or abs(d)<0.05 else(c_up if d>0 else c_dn)
				cv.create_rectangle(cx-bw/2,y,cx+bw/2,base,fill=col,outline='',tags=('bar',))
				if bw>=20:cv.create_text(cx,y-6,text=f"{mb:.1f}",anchor='s',fill=txt,font=(fam,9,'bold'))
				if i%lbl_step==0 or i==n-1:cv.create_text(cx,base+16,text=lbl,fill=sub,font=(fam,9))
				nodes.append((cx,y,mb,fn,ts,d,((d/prev*100)if(prev and prev>0 and d is not None)else None),slot));prev=mb
			if n>=3:cv.create_line(*[c for xy in tops for c in xy],fill=c_line,width=2,smooth=True)
			else:cv.create_line(*[c for xy in tops for c in xy],fill=c_line,width=2)
			for cx,y in tops:cv.create_oval(cx-3,y-3,cx+3,y+3,fill=c_line,outline=bg)
			cv.create_line(L,avg_y,cw-R,avg_y,fill=c_avg,dash=(6,4),width=1)
			avg_txt='avg'if lang!='uk'else'\u0441\u0435\u0440\u0435\u0434\u043d\u0456\u0439'
			cv.create_text(cw-R,avg_y-6,text=f"{avg_txt} {avg:.1f} {_umb}",anchor='e',fill=c_avg,font=(fam,9))
		def hover(e):
			cv.delete('tip')
			if not nodes:return
			near=min(nodes,key=lambda q:abs(next(iter(q))-e.x))
			cx,y,mb,fn,ts,d,pc,slot=near
			if abs(cx-e.x)>slot/2:return
			lines=[(ts,txt),(f"{_tx('Розмір')}: {mb:.2f} {_umb}",txt)]
			if d is not None:
				sg2='+'if d>=0 else'\u2212';col2=c_up if d>0.05 else c_dn if d<-0.05 else sub
				lines.append((f"{_tx('Зміна')}: {sg2}{abs(d):.2f} {_umb} ({sg2}{abs(pc or 0):.1f}%)",col2))
			tw=230;th=14+len(lines)*18+8
			tx=cx+12 if cx+tw+12<cv.winfo_width()else cx-tw-12;ty=max(4,min(y-th//2,cv.winfo_height()-th-4))
			cv.create_rectangle(tx,ty,tx+tw,ty+th,fill=card,outline=grid,tags=('tip',))
			for k,(s,c)in enumerate(lines):cv.create_text(tx+12,ty+10+k*18,text=s,anchor='nw',fill=c,font=(fam,9,'bold')if k==0 else(fam,9),tags=('tip',))
		cv.bind('<Configure>',redraw);cv.bind('<Motion>',hover);cv.bind('<Leave>',lambda _e:cv.delete('tip'))
		A._chart_modal_redraw=redraw;dlg.after(50,redraw)
	def reset_dir(A):A.engine.state[_R]=os.path.normpath(DEFAULT_BACKUP_DIR);A.var_dir.set(A.engine.state[_R]);commit_state(A.engine.state);A.engine._chart_rev=getattr(A.engine,'_chart_rev',0)+1;A.engine._archive_snapshot_cache_time=0;A.engine.log(f"Папку збереження встановлено: {A.engine.state[_R]}",_Q)
	def save_dir_manual(A):
		B=A.var_dir.get().strip()
		if B:_np=os.path.normpath(os.path.expanduser(B));(_np!=A.engine.state.get(_R))and setattr(A.engine,'_chart_rev',getattr(A.engine,'_chart_rev',0)+1);A.engine.state[_R]=_np;commit_state(A.engine.state)
	def choose_mirror(A):
		if not bool(A.var_mir_en.get()):return
		D=A.engine.state.get(_A3)or A.engine.state[_R];B=choose_folder_native(D)
		if B:
			A.engine.state[_A3]=B;A.engine.state[_AC]=_D;A.var_mirror.set(B);commit_state(A.engine.state);E=getattr(A,'_was_running_ui',_F);C=bool(A.engine.is_running)
			if E and not C:A._mir_btn_sig=_B
			A._was_running_ui=C;A._update_mirror_btn();A.engine.log(f"Папку дзеркального копіювання увімкнено: {B}",_Q)
	def toggle_mirror(A):
		B=bool(A.var_mir_en.get());A.engine.state[_AC]=B;commit_state(A.engine.state);A._update_mirror_btn()
		if B:
			try:A.ent_mir.focus_set();A.ent_mir.icursor(_M)
			except Exception:0
	def save_mirror_manual(A):B=A.var_mirror.get().strip();A.engine.state[_A3]=os.path.normpath(os.path.expanduser(B))if B else'';A.engine.state[_AC]=bool(A.var_mir_en.get())and bool(A.engine.state[_A3]);commit_state(A.engine.state);A._update_mirror_btn()
	def choose_net_dir(A):
		if not bool(A.var_net_en.get()):return
		B=choose_folder_native(A.engine.state.get(_j)or A.engine.state[_R])
		if B:A.engine.state[_j]=B;A.engine.state[_l]=_D;A.var_net_dir.set(B);commit_state(A.engine.state);A._update_mirror_btn();A.engine.log(f"Папку мережі змінено на: {B}",_Q)
	def toggle_net_dir(A):
		B=bool(A.var_net_en.get());A.engine.state[_l]=B;commit_state(A.engine.state);A._update_mirror_btn()
		if B and not A.var_net_dir.get().strip():A.choose_net_dir()
	def save_net_manual(A):B=A.var_net_dir.get().strip();A.engine.state[_j]=os.path.normpath(os.path.expanduser(B))if B else'';A.engine.state[_l]=bool(A.var_net_en.get())and bool(A.engine.state[_j]);commit_state(A.engine.state);A._update_mirror_btn()
	def _force_refresh_pcloud_stats(A):
		with A.engine.lock:
			if hasattr(A.engine,_A2):A.engine._dest_stats[_g]=_B
		if hasattr(A.engine,_AB):A.engine.request_dest_stats_refresh()
	def save_cloud_path_manual(A):
		C=(A.var_cloud_path.get()or'').strip();D=str(A.engine.state.get('cloud_remote')or _g).strip()
		try:from core.cloud import validate_cloud_settings as E;B=E(D,C or _w)
		except Exception as F:A.engine.log(str(F),_S);B=A.engine.state.get(_p)or _w
		A.var_cloud_path.set(B)
		if A.engine.state.get(_p)!=B:
			A.engine.state[_p]=B;commit_state(A.engine.state)
			if hasattr(A.engine,_AB):A.engine.request_dest_stats_refresh()
		A._update_mirror_btn()
	def toggle_cloud_quick(A):
		B=bool(A.var_cld_en.get());A.engine.state[_k]=B
		if B and not(A.var_cloud_path.get()or'').strip():A.var_cloud_path.set(A.engine.state.get(_p)or _w)
		commit_state(A.engine.state);A._update_mirror_btn()
		if B:
			try:A.ent_cld.focus_set();A.ent_cld.icursor(_M)
			except Exception:0
	def _retry_pending_cloud_sync(A):
		if not WINDOWS7_CLOUD_SYNC_PREVIEW or not A.engine.state.get(_k):return
		try:
			from core.cloud import cloud_sync_queue_state as B,start_cloud_sync_worker as C
			if B(A.engine)['total']:C(A.engine)
		except Exception as D:A.engine.log(f"Не вдалося перевірити чергу хмарної синхронізації: {D}",_S)
	def _get_sys_load(G):
		a='MemAvailable';Z='/proc/meminfo';Y='/proc/stat';X='_prv_cpu';M='0';H,F=0,0
		try:
			if os.name=='nt':
				import ctypes as A
				class N(A.Structure):_fields_=[('l',A.c_ulong),('m',A.c_ulong)]+[('u',A.c_ulonglong)]*7
				J=N();J.l=A.sizeof(N)
				if A.windll.kernel32.GlobalMemoryStatusEx(A.byref(J)):F=int(J.m)
				O,P,Q=A.c_ulonglong(),A.c_ulonglong(),A.c_ulonglong()
				if A.windll.kernel32.GetSystemTimes(A.byref(O),A.byref(P),A.byref(Q)):
					B=O.value,P.value+Q.value;C=getattr(G,X,_B);G._prv_cpu=B
					if C and B[1]>C[1]:H=max(0,min(100,int(round(1e2*(1.-(B[0]-C[0])/(B[1]-C[1]))))))
			elif os.path.exists(Y)and os.path.exists(Z):
				with open(Y,'r',encoding=_A1)as K:L=[int(A)for A in K.readline().split()[1:8]]
				B=L[3]+L[4],sum(L);C=getattr(G,X,_B);G._prv_cpu=B
				if C and B[1]>C[1]:H=max(0,min(100,int(round(1e2*(1.-(B[0]-C[0])/(B[1]-C[1]))))))
				with open(Z,'r',encoding=_A1)as K:D=dict(A.split(':',1)for A in K if':'in A)
				E=int(D['MemTotal'].split()[0])
				if a in D:I=int(D[a].split()[0])
				else:I=int(D.get('MemFree',M).split()[0])+int(D.get('Buffers',M).split()[0])+int(D.get('Cached',M).split()[0])
				F=max(0,min(100,int(round(1e2*(E-I)/max(1,E)))))
			else:
				if hasattr(os,'getloadavg'):H=max(0,min(100,int(round(os.getloadavg()[0]/max(1,os.cpu_count()or 1)*100))))
				import sys as b
				if b.platform==_X:import subprocess as R,re as S;T=int(R.check_output(['sysctl','-n','hw.memsize'],timeout=.3).decode().strip());U=R.check_output(['vm_stat'],timeout=.3).decode(_A1,errors='ignore');V=S.search('page size of (\\d+) bytes',U);c=int(V.group(1))if V else 4096;d=sum(int(e.group(1))for A in('Pages free','Pages inactive','Pages speculative')if(e:=S.search(rf"{A}:\s+(\d+)",U)));F=max(0,min(100,int(round(1e2*(T-d*c)/max(1,T)))))
				elif hasattr(os,'sysconf'):
					W=os.sysconf('SC_PAGE_SIZE');E=os.sysconf('SC_PHYS_PAGES')*W;I=os.sysconf('SC_AVPHYS_PAGES')*W
					if E>0:F=max(0,min(100,int(round(1e2*(E-I)/E))))
		except Exception:0
		return H,F
	def _tick_3s_loader(A):
		try:
			if not A.root.winfo_exists():return
			B=A._get_palette();C,D=A._get_sys_load();E=B[_T]if C>=85 or D>=90 else B[_b]if C>=60 or D>=75 else B[_P];A.lbl_load_3s.configure(text=f"CPU: {C}% | RAM: {D}%",bg=B[_A],fg=E)
		except Exception:0
		A.root.after(5000,A._tick_3s_loader)
	def _style_period_btns(A,B=_B,G=_B):
		B=B or A._get_palette();G=G or A.F_SUB;C=A.engine.state.get(_U,_V);cur=getattr(A,'_chart_period',30)
		if hasattr(A,'lbl_period'):A.lbl_period.configure(text='\u041f\u0435\u0440\u0456\u043e\u0434:'if C=='uk'else'Period:',bg=B[_A],fg=B[_I],font=G)
		lbls={7:'7 \u0434\u043d\u0456\u0432'if C=='uk'else'7 days',30:'30 \u0434\u043d\u0456\u0432'if C=='uk'else'30 days',90:'90 \u0434\u043d\u0456\u0432'if C=='uk'else'90 days',0:'\u0423\u0441\u0456'if C=='uk'else'All'}
		for pd,btn in getattr(A,'period_btns',{}).items():
			act=(pd==cur)
			btn.configure(text=lbls.get(pd,''),bg=B[_f]if act else B[_N],fg=_q if act else B[_H],activebackground=B[_f],activeforeground=_q,highlightbackground=B[_P]if act else B[_O],highlightthickness=1,bd=1,relief=_A0,font=(A._base_fam,max(8,A.metrics[_L]-1),_C if act else _Y))
	def _set_chart_period(A,days):
		A._chart_period=int(days);A._last_spark_sig=_B;A._style_period_btns()
	def _on_spark_hover(A,e):
		ns=getattr(A,'_spark_nodes',[])
		if not ns:return
		px,py,v,ds,d_txt=min(ns,key=lambda n:abs(next(iter(n))-e.x));P=A._get_palette();C=A.engine.state.get(_U,_V)
		ch_h=max(96,A.spark_cv.winfo_height()-max(22,int(A.metrics[_L]*1.8)))
		sw=max(180,A.spark_cv.winfo_width());_unit='\u041c\u0411'if C=='uk'else'MB'
		A.spark_cv.delete('hm')
		A.spark_cv.create_line(px,12,px,ch_h,fill=P[_P],dash=(2,2),tags='hm')
		A.spark_cv.create_oval(px-7,py-7,px+7,py+7,fill='',outline=P[_P],width=1,tags='hm')
		A.spark_cv.create_oval(px-4,py-4,px+4,py+4,fill=P[_P],outline=_q,width=1.2,tags='hm')
		d_only=str(ds).strip()
		bw,bh=max(134,int(A.metrics[_L]*13.5)),max(50,int(A.metrics[_L]*4.6))
		bx=min(sw-bw-6,max(54,px-bw//2));by=max(4,py-bh-12)
		A.spark_cv.create_rectangle(bx,by,bx+bw,by+bh,fill='#0f172a',outline='#334155',width=1,tags='hm')
		A.spark_cv.create_polygon(px-5,by+bh,px+5,by+bh,px,by+bh+6,fill='#0f172a',outline='#334155',tags='hm')
		A.spark_cv.create_line(px-4,by+bh,px+4,by+bh,fill='#0f172a',width=2,tags='hm')
		A.spark_cv.create_text(bx+bw//2,by+bh*0.24,text=f"{v:.1f} {_unit}",fill='#f8fafc',font=(A._base_fam,max(8,A.metrics[_L]-1),_C),tags='hm')
		A.spark_cv.create_text(bx+bw//2,by+bh*0.54,text=d_only,fill='#94a3b8',font=(A._base_fam,max(7,A.metrics[_L]-2)),tags='hm')
		if d_txt:A.spark_cv.create_text(bx+bw//2,by+bh*0.82,text=d_txt,fill='#38bdf8',font=(A._base_fam,max(7,A.metrics[_L]-2),_C),tags='hm')
	def _on_spark_leave(A,e=_B):
		A.spark_cv.delete('hm')
		if getattr(A,'_spark_base_lbl',''):A.var_spark_lbl.set(A._spark_base_lbl)
	def _run_gauge_sweep(A):
		if A.engine.state.get(_a,_F)or not hasattr(A,'gauge_box'):return
		A._gauge_sweeping=_D;steps=[0,18,42,70,92,100,82,54,26,8,0]
		def _step(idx=0):
			if not A.root.winfo_exists()or A.engine.is_running or idx>=len(steps):A._gauge_sweeping=_F;A._last_gsig=_B;return
			v=float(steps[idx]);C=A.engine.state.get(_U,_V);_gp=A._get_palette();_gu='МБ/с'if C=='uk'else'MB/s';_gu2=_gu;_ww=max(960,A.root.winfo_width()or 1366);_wh=max(620,A.root.winfo_height()or 768);_wk=min(_ww/1366.0,_wh/768.0);_gsz=max(122,min(210,int(136*max(A.metrics.get('k',1.),_wk))));_gmsz=_gsz
			_st='active'if v>0 else'idle';_stx=('Активно'if C=='uk'else'Active')if v>0 else('Очікування'if C=='uk'else'Idle')
			A.gauge_box.configure(bg=_gp[_A]);(hasattr(A,'gauge_center_box')and A.gauge_center_box.configure(bg=_gp[_A]));A.gauge_pack.set_data(v,v,'Стиснення'if C=='uk'else'Packing',_gu,_gp,A._base_fam,_gsz,_st,_stx,'#10b981');A.gauge_main.set_data(v,v,'Загальний'if C=='uk'else'Overall','',_gp,A._base_fam,_gmsz,_st,('ЗАПУСТИТИ'if C=='uk'else'START')if v==0 else f'{int(v)}%','#10b981',val_text=('▶'if v==0 else f'{int(v)}%'),enabled=_D);A.gauge_dl.set_data(v,v,'Копіювання'if C=='uk'else'Copy/DL',_gu2,_gp,A._base_fam,_gsz,_st,_stx,'#3b82f6')
			A.root.after(50,lambda:_step(idx+1))
		_step(0)
	def _poll_ui(A):
		A4='progress_style';A3='pending';A2='reason';e='pill_ok_bg';d='idle';O='id'
		try:
			if getattr(A.engine,'tray_icon',_B)is not _B:from gui.tray import drain_tray_ui_queue as A5;A5()
			if A.root.state()in(_x,_y):
				if A.engine.modal and A.engine.modal.get(O)!=A.last_modal_id:A.last_modal_id=A.engine.modal[O];A.show_window();A._show_engine_modal(A.engine.modal)
				A.root.after(450,A._poll_ui);return
			_bx=_W if A.engine.is_running else _Y
			for _bu in(A.btn_scan,A.btn_hist,A.btn_conn,A.btn_open_dir,A.btn_start,A.btn_strat):
				if str(_bu.cget('state'))!=_bx:_bu.configure(state=_bx)
			D=A.engine.state;J=(D.get(_v)or'').strip();A6=getattr(A,'_last_synced_srv',J)
			if J and J!=A6:
				A._last_synced_srv=J
				if A.root.focus_get()!=A.ent_srv:A.var_srv.set(J)
				A._render_fav_servers()
			f=time.monotonic()
			if f-getattr(A,'_last_disk_t',.0)>=5.5 or not A.engine.is_running:A._last_disk_t=f;A._cached_disk=A.engine.get_storage_stats()
			C=D.get(_U,_V);H=D.get(_r,_Z);P=bool(D.get(_a,_F));g=A.metrics[_L];h,i,Q=getattr(A,'_cached_disk',(0,.0,-1));j=h,i,Q,C
			j=h,i,Q,C,H,g
			if getattr(A,'_last_disk_sig',_B)!=j:
				A._last_disk_sig=j;sz_s=f"{round(i/1024.0,2)} {'ГБ'if C=='uk'else'GB'}"if i>=1024 else f"{round(i,1)} {'МБ'if C=='uk'else'MB'}";fr_s=f"{Q} {'ГБ'if C=='uk'else'GB'}"if Q>=0 else'—';A.var_k_size.set(sz_s);A.var_k_cnt.set(str(h));A.var_k_free.set(fr_s);A.var_k_l1.set('Обсяг архівів'if C=='uk'else'Archives size');A.var_k_l2.set('Архівів'if C=='uk'else'Archives');A.var_k_l3.set('Вільно'if C=='uk'else'Free space')
				B_p=A._get_palette();_lbl_d='Диск'if C=='uk'else'Disk';_lbl_b='Архіви'if C=='uk'else'Backups';_lbl_f='Вільно'if C=='uk'else'Free';_ug='ГБ'if C=='uk'else'GB'
				try:
					import shutil as _sh_u;_du=_sh_u.disk_usage(D.get(_R)or'.');_tot=max(1,_du.total);_pct_u=int(round(_du.used/_tot*100));_tot_g=round(_tot/1073741824.,1);_tot_g=int(_tot_g)if _tot_g.is_integer()else _tot_g
					A.var_disk_pct.set(f"{_lbl_d}: {_pct_u}%");A.var_disk_det.set(f"{_lbl_b}: {sz_s}  •  {_lbl_f}: {fr_s} / {_tot_g} {_ug}")
				except Exception:
					tot_gb=(i/1024.0)+max(0.0,float(Q));_pct_u=int(round((i/1024.0)/max(0.1,tot_gb)*100))if tot_gb>0 else 0
					A.var_disk_pct.set(f"{_lbl_b}: {_pct_u}%");A.var_disk_det.set(f"{_lbl_b}: {sz_s}  •  {_lbl_f}: {fr_s}")
				if hasattr(A,'disk_arc')and A.disk_arc.winfo_exists():
					_dw=max(96,int(108*A.metrics.get('k',1.)));_dh_a=max(56,int(64*A.metrics.get('k',1.)));_dcol=B_p[_T]if _pct_u>=95 else(B_p[_b]if _pct_u>=85 else B_p[_K])
					A.disk_arc.set_data(_pct_u,fr_s,_lbl_f.lower(),_dcol,B_p,A._base_fam,_dw,_dh_a)
			_per_d=getattr(A,'_chart_period',30)
			_sp_sig=(getattr(A.engine,'_chart_rev',0),_per_d,C,H,(A.spark_cv.winfo_width()if hasattr(A,'spark_cv')else 0),(A.spark_cv.winfo_height()if hasattr(A,'spark_cv')else 0))
			if getattr(A,'_last_spark_sig',_B)!=_sp_sig and hasattr(A,'spark_cv')and A.spark_cv.winfo_exists():
				A._last_spark_sig=_sp_sig;B_p=A._get_palette();_mser=A._get_chart_series_async(limit=0 if _per_d==0 else 120,days=_per_d)if hasattr(A.engine,'get_backup_size_series')else()
				A.spark_cv.delete('all');A._spark_nodes=[];sw=max(220,A.spark_cv.winfo_width());ch=max(126,A.spark_cv.winfo_height())
				cv_bg='#0b1324'if H==_Z else B_p[_N];grd_c='#152238'if H==_Z else B_p[_O]
				A.spark_cv.configure(bg=cv_bg,highlightbackground=grd_c)
				pad_l=max(64,int(g*6.2));pad_r=max(32,int(g*3.0));top_y=max(20,int(g*1.8));bot_y=ch-max(22,int(g*1.9));lbl_y=ch-max(10,int(g*0.9))
				ax_f=(A._base_fam,max(8,g-2));ax_fb=(A._base_fam,max(8,g-2),_C);u_mb='\u041c\u0411'if C=='uk'else'MB'
				for gy in(top_y,(top_y+bot_y)//2,bot_y):A.spark_cv.create_line(pad_l,gy,sw-pad_r,gy,fill=grd_c,width=1)
				A.spark_cv.create_line(pad_l,top_y,pad_l,bot_y,fill=grd_c,width=1)
				if _mser:
					vals=[v for (_,v,_,_)in _mser];_fxy=bool(D.get('chart_fixed_y',_F));_av=[v for (_,v,_,_)in A._get_chart_series_async(limit=0,days=0)]if _fxy else vals;raw_mx=max((_av or vals)+[1.0]);raw_mn=0.0 if _fxy else min(_av or vals);_rng=max(1.0,raw_mx-raw_mn);step_u=5.0 if(not _fxy and _rng<=25)else(10.0 if(not _fxy and _rng<=60)else(25.0 if(not _fxy and _rng<=150)else(50.0 if raw_mx<=250 else(100.0 if raw_mx<=600 else 250.0))));y_min=0.0 if(_fxy or raw_mn<=step_u*1.5)else max(0.0,((int(raw_mn-max(1.0,_rng*0.18))//int(step_u))*step_u));mx=max(y_min+step_u,((int(raw_mx+max(1.0,_rng*0.12))//int(step_u))+1)*step_u);y_span=max(1.0,mx-y_min)
					n_p=len(_mser);plot_w=max(40,sw-pad_l-pad_r);min_gap=max(62,g*6.5);step_x=max(1,-(-n_p*min_gap//max(60,plot_w)));coords=[];flat=[];last_lx=-999;end_x=pad_l+plot_w
					_tot_mb=sum(vals);_tr_pct=((vals[-1]-vals[0])/vals[0]*100.0)if(n_p>1 and vals[0]>0)else 0.0
					_tr_s=(f"{'+'if _tr_pct>=0 else''}{_tr_pct:.0f}%")if n_p>1 else''
					_albl='\u0430\u0440\u0445.'if C=='uk'else'arch.'
					if hasattr(A,'var_stat_kpi'):A.var_stat_kpi.set(f"{n_p} {_albl} \u2022 {round(_tot_mb,0):.0f} {u_mb}" + (f" ({_tr_s})"if _tr_s else'') + (f" \u2022 {_per_d} \u0434\u043d."if _per_d>0 and C=='uk'else(f" \u2022 {_per_d}d"if _per_d>0 else(' \u2022 \u0443\u0441\u0456'if C=='uk'else' \u2022 all'))))
					_med_v=sorted(vals)[n_p//2];_max_i=max(range(n_p),key=lambda ix:vals[ix]);_min_i=min(range(n_p),key=lambda ix:vals[ix])
					for k,(ml,v_mb,det_s,ts_s)in enumerate(_mser):
						px=pad_l+(plot_w//2 if n_p==1 else int(plot_w*(k/max(1,n_p-1))));py=bot_y-int((bot_y-top_y)*max(0.0,min(1.0,(v_mb-y_min)/y_span)))if v_mb>0 else bot_y
						_dv=(v_mb-vals[k-1])if k>0 else None;_dp=(_dv/vals[k-1]*100.0)if(k>0 and vals[k-1]>0 and _dv is not None)else 0.0
						_dt=(f"{'+'if _dv>=0 else''}{_dv:.1f} {u_mb} ({'+'if _dp>=0 else''}{_dp:.1f}%)")if _dv is not None else''
						coords.append((px,py));flat.extend((px,py));A._spark_nodes.append((px,py,v_mb,str(ts_s),_dt))
						is_last=(k==n_p-1);_xa='w'if k==0 else('e'if is_last else'center')
						if is_last or(k%step_x==0 and(px-last_lx)>=min_gap and(end_x-px)>=min_gap*0.85):
							last_lx=px;A.spark_cv.create_line(px,top_y,px,bot_y,fill=grd_c,width=1)
							A.spark_cv.create_text(px,lbl_y,text=ml,anchor=_xa,fill=B_p[_H]if is_last else B_p[_I],font=ax_fb if is_last else ax_f)
					if len(coords)>=2:
						x0,y0=next(iter(coords));xl,yl=coords[-1];poly=[x0,bot_y]+flat+[xl,bot_y]
						if __import__('sys').platform==_X:A.spark_cv.create_polygon(*poly,fill='#10213e'if H==_Z else'#dbeafe',outline='');A.spark_cv.create_line(pad_l,(top_y+bot_y)//2,sw-pad_r,(top_y+bot_y)//2,fill=grd_c,width=1)
						else:A.spark_cv.create_polygon(*poly,fill='#2563eb'if H==_Z else'#93c5fd',stipple='gray12',outline='')
						A.spark_cv.create_line(*flat,fill='#38bdf8',width=2.4)
					else:
						px,py=next(iter(coords));A.spark_cv.create_line(pad_l,py,sw-pad_r,py,fill='#38bdf8',width=2.2)
					avg_v=sum(vals)/max(1,len(vals))
					if avg_v>0:
						avg_y=bot_y-int((bot_y-top_y)*max(0.0,min(1.0,(avg_v-y_min)/y_span)))
						A.spark_cv.create_line(pad_l,avg_y,sw-pad_r,avg_y,fill='#0ea5e9'if H==_Z else'#0284c7',dash=(5,4),width=1.2)
						_atxt=f"~{round(avg_v,1)} {u_mb}";_ay=max(top_y+10,min(bot_y-10,avg_y-9));_aw=max(56,len(_atxt)*6+10);A.spark_cv.create_rectangle(pad_l+5,_ay-7,pad_l+5+_aw,_ay+7,fill=cv_bg,outline=grd_c,width=1);A.spark_cv.create_text(pad_l+9,_ay,text=_atxt,anchor='w',fill='#38bdf8'if H==_Z else'#0369a1',font=(A._base_fam,max(7,g-3),_C))
					for idx_p,(px,py)in enumerate(coords):
						_is_anom=(_med_v>0 and vals[idx_p]<_med_v*0.75)
						if _is_anom or idx_p in(_max_i,_min_i)or n_p<=28 or idx_p==n_p-1 or idx_p%max(1,n_p//16)==0:
							_oc='#f59e0b'if _is_anom else('#10b981'if idx_p==_max_i else'#38bdf8')
							A.spark_cv.create_oval(px-5,py-5,px+5,py+5,fill='#451a03'if _is_anom else('#1e3a8a'if H==_Z else'#dbeafe'),outline='')
							A.spark_cv.create_oval(px-3,py-3,px+3,py+3,fill=_oc,outline='#fef3c7'if _is_anom else'#e0f2fe',width=1)
					if n_p>=2:
						for _tag,_pi,_tcol,_above in(('MAX',_max_i,'#10b981',True),('MIN',_min_i,'#38bdf8',False)):
							if _tag=='MIN'and _min_i==_max_i:continue
							_mx_x,_mx_y=coords[_pi];_m_dt=_mser[_pi][0];_arr='\u25b2'if _above else'\u25bc';_m_txt=f"{_arr} {_tag} {vals[_pi]:.1f} ({_m_dt})"
							_mw=max(82,len(_m_txt)*6+10);_bx=min(sw-pad_r-_mw,max(pad_l+2,_mx_x-_mw//2))
							_by=max(top_y+2,_mx_y-21)if _above else min(bot_y-16,_mx_y+7)
							A.spark_cv.create_rectangle(_bx,_by,_bx+_mw,_by+14,fill=cv_bg,outline=_tcol,width=1)
							A.spark_cv.create_text(_bx+_mw//2,_by+7,text=_m_txt,fill=_tcol,font=(A._base_fam,max(7,g-3),_C))
					_mid_v=(mx+y_min)/2.0
					mx_s=f"{round(mx/1024.0,1)} GB"if mx>=1024 else f"{int(round(mx))} {u_mb}"
					md_s=f"{round(_mid_v/1024.0,1)} GB"if _mid_v>=1024 else f"{int(round(_mid_v))} {u_mb}"
					mn_s='0'if y_min<=0 else(f"{round(y_min/1024.0,1)} GB"if y_min>=1024 else f"{int(round(y_min))} {u_mb}")
					A.spark_cv.create_text(pad_l-8,top_y,text=mx_s,anchor='e',fill=B_p[_I],font=ax_f)
					A.spark_cv.create_text(pad_l-8,(top_y+bot_y)//2,text=md_s,anchor='e',fill=B_p[_I],font=ax_f)
					A.spark_cv.create_text(pad_l-8,bot_y,text=mn_s,anchor='e',fill=B_p[_I],font=ax_f)
				else:
					A.spark_cv.create_text(sw//2,(top_y+bot_y)//2,text=('\u041d\u0435\u043c\u0430\u0454 \u0437\u0430\u043f\u0438\u0441\u0456\u0432'if C=='uk'else'No records'),fill=B_p[_I],font=ax_f)
			if hasattr(A,_AQ):
				with A.engine.lock:A8=dict(getattr(A.engine,_A2,{})or{})
				A9={_t:_F,_g:_F};B=A._get_palette()
				for K in(_t,_g):
					I,AJ,R,S=A.dest_rows[K];k=A9[K];E=A8.get(K);l=k,repr(E),C,H
					if getattr(I,'_dsig',_B)!=l:
						I._dsig=l
						if not k:
							if I.winfo_ismapped():I.pack_forget()
						else:
							if not I.winfo_ismapped():I.pack(anchor=_s,pady=1,before=A.stat_btns)
							if E is _B:S.set(tr('оновлення...',C));R.configure(fg=B[_I])
							elif not E.get(_Q):AA=tr(E.get(A2)or'недоступно',C);S.set(AA);R.configure(fg=B[_b]if E.get(A2)else B[_T])
							else:AB=f" — Вільно: {E[_AA]} ГБ"if E.get(_AA,-1)>=0 else'';AC=f" ({tr('в черзі',C)})"if E.get(A3)else'';S.set(tr(f"{E['count']} архівів ({E['mb']} МБ){AB}",C)+AC);R.configure(fg=B[_b]if E.get(A3)else B[_K]if K==_g else B[_P])
			if hasattr(A,'footer_inv'):
				_lite_on=bool(D.get(_a,_F))
				_lsig=_B if _lite_on else getattr(A.engine,'server_logo_sig',_B)
				_lcur=(normalize_server_url(A.var_srv.get()or D.get(_v)or'')[0]or'').strip().rstrip('/')
				_lbase=next(iter(_lsig))if isinstance(_lsig,tuple)and _lsig else''
				if _lbase and _lcur and not _lcur.startswith(_lbase)and not _lbase.startswith(_lcur):_lsig=_B
				if getattr(A,'_last_srv_logo_sig',_B)!=_lsig:
					A._last_srv_logo_sig=_lsig;_lraw=getattr(A.engine,'server_logo_bytes',_B)if _lsig else _B
					if _lraw:
						_pimg=_B;_th_h=max(34,int(42*A.metrics.get('k',1.)))
						try:
							import io as _io;from PIL import Image as _PIL_I,ImageTk as _PIL_T
							_im=_PIL_I.open(_io.BytesIO(_lraw));_im.thumbnail((int(_th_h*2.2),_th_h),_PIL_I.LANCZOS);_pimg=_PIL_T.PhotoImage(_im)
						except Exception:
							try:import base64 as _b64;_raw_tk=tk.PhotoImage(data=_b64.b64encode(_lraw));_sub=max(1,int(round(_raw_tk.height()/max(1,_th_h))));_pimg=_raw_tk.subsample(_sub,_sub)if _sub>1 else _raw_tk
							except Exception:_pimg=_B
						if _pimg is not _B:
							_pal_l=A._get_palette();A._srv_logo_img=_pimg;A.footer_inv.configure(bg=_pal_l[_A]);A.footer_inv.pack(side=_E,padx=(8,4));A.lbl_srv_logo.configure(image=_pimg,bg=_pal_l[_N],highlightbackground=_pal_l[_O]);A.lbl_srv_logo.pack(side=_E,padx=(0,8))
						else:A.lbl_srv_logo.pack_forget()
					else:A.lbl_srv_logo.pack_forget()
				_raw_hw=''if _lite_on else(getattr(A.engine,'server_hw_status','')or'')
				_hws=tr(_raw_hw,C)if _raw_hw else'';_hws=_hws.replace('АКБ','BAT').replace(' Вт',' W')if C!='uk'else _hws
				if getattr(A,'_last_srv_hw_s',_B)!=_hws:
					A._last_srv_hw_s=_hws;_pal_h=A._get_palette()
					if _hws:A.footer_inv.configure(bg=_pal_h[_A]);A.footer_inv.pack(side=_E,padx=(8,4));A.lbl_srv_hw.configure(text=_hws,bg=_pal_h[_N],fg=_pal_h[_P],padx=8,pady=2);A.lbl_srv_hw.pack(side=_E)
					else:A.lbl_srv_hw.pack_forget()
				if not A.lbl_srv_logo.winfo_ismapped()and not A.lbl_srv_hw.winfo_ismapped()and A.footer_inv.winfo_ismapped():A.footer_inv.pack_forget()
			if hasattr(A,'lbl_srv_badge'):
				T=getattr(A.engine,'diag_net','')or'';U=getattr(A.engine,'diag_ping','')or'';AD_L=getattr(A.engine,'diag_adapter','')or'';SN_L=getattr(A.engine,'server_net_label','')or'';m=T,U,AD_L,SN_L,H
				if getattr(A,'_last_srv_b_sig',_B)!=m:
					A._last_srv_b_sig=m;G=A._get_palette()
					if'ОНЛАЙН'in T:_ad_full=(f"{AD_L} ({SN_L})"if(AD_L and SN_L)else(SN_L or AD_L));bd_p=[x for x in(_ad_full,U)if x];A.var_srv_badge.set(tr(f"● {' | '.join(bd_p)}",C)if bd_p else'● Online');A.lbl_srv_badge.configure(bg=G[_A],fg=G[_K])
					elif'ОФЛАЙН'in T:A.var_srv_badge.set('● Offline');A.lbl_srv_badge.configure(bg=G[_A],fg=G[_T])
			if hasattr(A.engine,'get_last_backup_info')and hasattr(A,'t3_val'):
				n,V=A.engine.get_last_backup_info();o=n,V,C,H,P
				if getattr(A,'_last_lb_sig',_B)!=o:
					A._last_lb_sig=o;W=n.split(chr(10));A.var_last_bkp.set(tr(W[0],C));_sub_t=tr(W[1],C).replace('Creation time:','Time:').replace('\u0427\u0430\u0441 \u0441\u0442\u0432\u043e\u0440\u0435\u043d\u043d\u044f:','\u0427\u0430\u0441:')if len(W)>1 else'';A.var_last_bkp_sub.set(_sub_t);B=A._get_palette();p=B[_K]if V==_Q else B[_b]if V==_S else B[_I];A.t3_val.configure(fg=p)
					if hasattr(A,'t3_sub'):A.t3_sub.configure(fg=B[_H])
					if hasattr(A,'last_stripe'):A.last_stripe.configure(bg=p)
			if hasattr(A,'lbl_pill'):
				L=getattr(A.engine,'pill_type',d);M=getattr(A.engine,'pill_text','')or _A9
				if' | 'in M and L==d:M=_A9
				q=L,M,C,H,P,g
				if getattr(A,'_last_pill_sig',_B)!=q:A._last_pill_sig=q;B=A._get_palette();AD={_Q:B.get('pill_ok_fg',B[_K]),'run':B[_P],_S:B[_b],_z:B[_T]}.get(L,B[_I]);AE=B.get(e,B[_N])if L in(_Q,d)and e in B else B[_N];AF=0 if e in B else 1;A.lbl_pill.configure(text=tr(M,C),bg=AE,fg=AD,bd=AF,highlightbackground=B[_O],font=(A._base_fam,g,_C))
			st_txt=tr(A.engine.stage,C);s_tm=(D.get('sched_time')or'').strip();avg_mb=(i/h)if(h>0 and i>0)else 0;est_c=int((Q*1024.0)/avg_mb)if(Q>0 and avg_mb>0)else 0;ex_p=[]
			if s_tm:ex_p.append(f"{'Розклад'if C=='uk'else'Schedule'}: {s_tm}")
			if est_c>0:ex_p.append(f"{'Місця на'if C=='uk'else'Space for'} ~{est_c} {'копій'if C=='uk'else'copies'}")
			mid_txt='  •  '.join(ex_p)if ex_p else'—'
			if getattr(A,'_last_stage_val',_B)!=(st_txt,mid_txt):A._last_stage_val=(st_txt,mid_txt);A.var_stage.set(st_txt);A.var_sched_info.set(mid_txt)
			r=A.engine.indeterminate,A.engine.progress,C
			if getattr(A,'_last_pct_sig',_B)!=r:A._last_pct_sig=r;A.var_pct.set(('\u0437\u0431\u0456\u0440\u043a\u0430...'if C=='uk'else'working...')if A.engine.indeterminate else f"{A.engine.progress}%")
			s=A.engine.progress,A.engine.indeterminate,A.engine.stage,D.get(A4,'v8'),bool(D.get(_a,_F))
			if getattr(A,'_last_psig',_B)!=s or A.engine.indeterminate:A._last_psig=s;A.pbar.set_state(A.engine.progress,A.engine.indeterminate,D.get(A4,'v8'),bool(D.get(_a,_F)),A._get_palette(),A.engine.stage,D.get(_U,_V))
			if hasattr(A,'gauge_box')and not getattr(A,'_gauge_sweeping',_F):
				if P:
					if A.gauge_box.winfo_ismapped():A.gauge_box.grid_remove()
					if hasattr(A,'gauge_center_box')and A.gauge_center_box.winfo_ismapped():A.gauge_center_box.grid_remove()
					if not A.pbar.winfo_ismapped():A.pbar.pack(fill=D,ipady=2)
					if not A.btn_start.winfo_ismapped():A.btn_start.pack(side=_E,padx=(0,10),before=A.btn_strat)
				else:
					if A.pbar.winfo_ismapped():A.pbar.pack_forget()
					if A.btn_start.winfo_ismapped():A.btn_start.pack_forget()
					if hasattr(A,'gauge_center_box')and not A.gauge_center_box.winfo_ismapped():A.gauge_center_box.grid(row=0,column=1,rowspan=5,padx=12)
					if not A.gauge_box.winfo_ismapped():A.gauge_box.grid(row=0,column=2,rowspan=5,sticky='e',padx=(8,4))
					_pk_v=float(getattr(A.engine,'live_pack_mbs',0.0)or 0.0);_dl_v=float(getattr(A.engine,'live_dl_mbs',0.0)or 0.0)
					_pk_p=float(getattr(A.engine,'live_pack_pct',0.0)or 0.0);_dl_p=float(getattr(A.engine,'live_dl_pct',0.0)or 0.0)
					_raw_p=float(A.engine.progress or 0.0);_tot_p=(100.0 if _raw_p>=100 and not A.engine.is_running else round(_pk_p*0.5+_dl_p*0.5,1))
					_is_err=(getattr(A.engine,'pill_type',d)==_z);_is_run=bool(A.engine.is_running)
					_s1='error'if(_is_err and _pk_p<100)else('active'if(_is_run and 0<_pk_p<100)else('done'if _pk_p>=100 else'idle'))
					_s2='error'if(_is_err and _pk_p>=100 and _dl_p<100)else('active'if(_is_run and 0<_dl_p<100)else('done'if _dl_p>=100 else'idle'))
					_sm='error'if _is_err else('active'if _is_run else('done'if _tot_p>=100 else'idle'))
					import ipaddress as _ipa;from urllib.parse import urlparse as _up
					_srv_raw=str(A.var_srv.get()or A.engine.state.get('server')or'');_gh=(_up(normalize_server_url(_srv_raw)[0]or _srv_raw).hostname or'').lower()
					try:_g_lan=_ipa.ip_address(_gh).is_private or _ipa.ip_address(_gh).is_loopback
					except Exception:_g_lan=(not _gh)or _gh.endswith('.local')or _gh in('localhost',)
					_dl_max=10.0 if _g_lan else 2.5;_dl_kb=(0.0<_dl_v<1.0);_dl_disp=round(_dl_v*1024.0,0)if _dl_kb else round(_dl_v,2);_dl_vtxt=(f'{int(_dl_disp)}'if _dl_kb else f'{_dl_disp:.2f}')if _dl_v>0 else _B
					if _is_run and not getattr(A,'_bkp_t0',0):A._bkp_t0=time.monotonic()
					elif not _is_run and getattr(A,'_bkp_t0',0):A._bkp_last_s=max(1,int(round(time.monotonic()-A._bkp_t0)));A._bkp_t0=0
					_el_s=int(time.monotonic()-A._bkp_t0)if _is_run else(getattr(A,'_bkp_last_s',0)if _tot_p>0 else 0)
					_el_txt=(f'{_el_s} с'if C=='uk'else f'{_el_s} s')if _el_s>0 else''
					_ww=max(960,A.root.winfo_width()or 1366);_wh=max(620,A.root.winfo_height()or 768);_wk=min(_ww/1366.0,_wh/768.0);_gsz=max(122,min(210,int(136*max(A.metrics.get('k',1.),_wk))));_gmsz=_gsz;_gsig=(round(_pk_v,2),round(_dl_v,3),round(_pk_p,1),round(_dl_p,1),round(_tot_p,1),_el_s,_s1,_s2,_sm,_is_run,_dl_max,_gsz,C,H,g)
					if getattr(A,'_last_gsig',_B)!=_gsig:
						A._last_gsig=_gsig;_gp=A._get_palette();_gu='МБ/с'if C=='uk'else'MB/s';_gu2=('КБ/с'if C=='uk'else'KB/s')if _dl_kb else _gu
						_st_m={'idle':'Очікування'if C=='uk'else'Idle','active':'Активно'if C=='uk'else'Active','done':'Готово'if C=='uk'else'Done','error':'Помилка'if C=='uk'else'Error'}
						_mv_txt=f'{int(round(_tot_p))}%'if(_is_run or _tot_p>0)else'▶'
						_ms_txt=('ВИКОНУЄТЬСЯ...'if C=='uk'else'RUNNING...')if _is_run else(('ПОВТОРИТИ БЕКАП'if C=='uk'else'RUN AGAIN')if _tot_p>=100 else('ЗАПУСТИТИ БЕКАП'if C=='uk'else'START BACKUP'))
						A.gauge_box.configure(bg=_gp[_A]);(hasattr(A,'gauge_center_box')and A.gauge_center_box.configure(bg=_gp[_A]));_pk_vtxt=('zstd...'if(_s1=='active'and _pk_v<=0)else _B);A.gauge_pack.set_data(_pk_v,_pk_p,'Стиснення'if C=='uk'else'Packing',''if _pk_vtxt else _gu,_gp,A._base_fam,_gsz,_s1,_st_m[_s1],'#10b981',20.0,val_text=_pk_vtxt);A.gauge_main.set_data(_tot_p,_tot_p,'Загальний'if C=='uk'else'Overall',_el_txt,_gp,A._base_fam,_gmsz,_sm,_ms_txt,'#10b981',val_text=_mv_txt,enabled=(not _is_run));A.gauge_dl.set_data(_dl_v,_dl_p,'Копіювання'if C=='uk'else'Copy/DL',_gu2,_gp,A._base_fam,_gsz,_s2,_st_m[_s2],'#3b82f6',_dl_max,val_text=_dl_vtxt)
			X=_W if A.engine.is_running else _Y;Y=_F;t=X,C,H,P
			if getattr(A,'_last_action_btn_sig',_B)!=t:
				A._last_action_btn_sig=t
				for u in(A.btn_scan,A.btn_hist,A.btn_conn,A.btn_open_dir,A.btn_start,A.btn_strat):
					if str(u.cget('state'))!=X:u.configure(state=X);Y=_D
			A._update_mirror_btn();N=getattr(A.engine,_AR,[])or[]
			if hasattr(A,'btn_scan'):
				v=len(N),H,C
				if getattr(A,'_last_lan_sig',_B)!=v:A._last_lan_sig=v;G=A._get_palette();w=tr(_A8,C);A.btn_scan.configure(text=f"{w} ({len(N)})"if N else w,fg=G[_K]if N else G[_H]);Y=_D
			if Y:fix_mac_buttons(A.root,A._get_palette())
			with A.engine.lock:F=list(A.engine.logs)
			A._update_log_summary(F)
			if not F:
				if A.last_log_len!=0:A._render_log_view([])
			elif len(F)!=A.last_log_len or F[-1]is not A._last_log_item:A._render_log_view(F)
			if getattr(A.engine,'show_hw_notice',_F)and not A.hw_notice_shown:
				A.hw_notice_shown=_D;A.engine.show_hw_notice=_F;c=A.engine.state.get('hw_auto_notice','')
				if c:A.engine.log(c.replace('\n\n',' ').replace('\n',' '),_e);A._show_engine_modal({'type':'alert','title':'Автоматичне налаштування теми',_H:c})
			if A.engine.modal and A.engine.modal.get(O)!=A.last_modal_id:
				A.last_modal_id=A.engine.modal[O]
				if A.root.state()in(_x,_y):A.show_window()
				A._show_engine_modal(A.engine.modal)
		except Exception:0
		A0=bool(A.engine.state.get(_a,_F))
		if A.engine.is_running:A1=650 if A0 else 450
		else:A1=1200 if A0 else 800
		A.root.after(A1,A._poll_ui)
