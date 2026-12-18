# patch-id: stats-kpi-hbars-cloud-4.41.70
# patch-id: smart-bottleneck-4.06
# patch-id: stats-3d-bars-3.81
# [\u0424\u0410\u0419\u041b: gui/stats_view.py (v2.29 | 26.11.2026 17:45)
# patch-id: stats-compact-x-labels-3.80
# [\u0424\u0410\u0419\u041b: gui/stats_view.py (v2.25 | 26.11.2026 17:35)
# patch-id: stats-dynamic-cols-3.79
# [\u0424\u0410\u0419\u041b: gui/stats_view.py (v2.24 | 26.11.2026 17:30)
# patch-id: stats-sort-desc-3.78
# [\u0424\u0410\u0419\u041b: gui/stats_view.py (v2.23 | 26.11.2026 17:25)
# patch-id: stats-view-exact-filters-3.70
# [\u0424\u0410\u0419\u041b: gui/stats_view.py (v2.22 | 26.11.2026 12:35)
# patch-id: d1-sync-keys-fix-3.61
# patch-id: d1-log-events-3.60
# [\u0424\u0410\u0419\u041b: gui/stats_view.py (v2.20 | 26.11.2026 11:20)
# patch-id: d1-cache-toggle-setting-3.58
# patch-id: stats-full-parent-width-3.55
# [\u0424\u0410\u0419\u041b: gui/stats_view.py (v2.18 | 26.11.2026 10:36)
# patch-id: stats-short-x-os-3.54
# [\u0424\u0410\u0419\u041b: gui/stats_view.py (v2.17 | 26.11.2026 10:33)
# patch-id: stats-cols-widen-3.53
# [\u0424\u0410\u0419\u041b: gui/stats_view.py (v2.16 | 26.11.2026 10:28)
# patch-id: ubuntu-stats-repaint-3.61
import threading, queue, tkinter as tk
from tkinter import ttk
from gui.widgets import AppleButton

def show_three_tab_stats(dlg, root, engine, p, k, fs, fam, lang, _w, _p):
    sec_var = tk.StringVar(value='server')
    who_var = tk.StringVar(value='ALL')
    lag_var = tk.BooleanVar(value=False)
    pc_var = tk.StringVar(value='ALL')
    net_var = tk.StringVar(value='ALL')
    srv_var = tk.StringVar(value='ALL')
    os_var = tk.StringVar(value='ALL')
    state_data = {'server': [], 'network': [], 'hardware': [], 'bottleneck': None}
    tab_btns, who_btns = {}, {}

    bf = tk.Frame(dlg, bg=p['bg'])
    bf.pack(side='bottom', fill='x', padx=14, pady=(4, 10))
    AppleButton(bf, text=_w if lang == 'uk' else 'Close', command=dlg.destroy, bg=p['panel'], fg=p['text'], font=(fam, fs, 'bold'), padx=18, pady=5, cursor='hand2').pack(side='right')
    leg = tk.Frame(bf, bg=p['bg'])
    leg.pack(side='left')
    for ltxt, lcol in (('\u041c\u043e\u0457 (\u043c\u0435\u0434\u0456\u0430\u043d\u0430)' if lang == 'uk' else 'Mine (median)', '#38bdf8'), ('\u0427\u0443\u0436\u0456 D1 (\u043c\u0435\u0434\u0456\u0430\u043d\u0430)' if lang == 'uk' else 'Others D1 (median)', '#f59e0b')):
        tk.Label(leg, text='\u25a0', bg=p['bg'], fg=lcol, font=(fam, fs, 'bold')).pack(side='left', padx=(0, 3))
        tk.Label(leg, text=ltxt, bg=p['bg'], fg=p['muted'], font=(fam, max(8, fs - 1))).pack(side='left', padx=(0, 14))

    top_bar = tk.Frame(dlg, bg=p['bg'])
    top_bar.pack(fill='x', padx=14, pady=(8, 4))
    act_bar = tk.Frame(dlg, bg=p['bg'])
    act_bar.pack(fill='x', padx=14, pady=(0, 4))
    lbl_st = tk.Label(act_bar, text='', bg=p['bg'], fg=p['muted'], font=(fam, max(8, fs - 1)))
    lbl_st.pack(side='right')
    flt_bar = tk.Frame(dlg, bg=p['bg'])
    flt_bar.pack(fill='x', padx=14, pady=(0, 4))

    chart_f = tk.Frame(dlg, bg=p['panel'], bd=1, relief='solid', padx=10, pady=6)
    chart_f.pack(fill='x', padx=14, pady=(2, 6))
    lbl_desc = tk.Label(chart_f, text='', bg=p['panel'], fg=p['cyan'], font=(fam, max(8, fs - 1), 'bold'))
    lbl_desc.pack(anchor='w', pady=(0, 2))
    lbl_kpi = tk.Label(chart_f, text='', bg=p['panel'], fg=p['muted'], font=(fam, max(8, fs - 1)), justify='left', anchor='w')
    lbl_kpi.pack(anchor='w', fill='x', pady=(0, 3))
    lbl_bn = tk.Label(chart_f, text='', bg=p['panel'], fg=p['muted'], font=(fam, max(8, fs - 1)), justify='left', anchor='w')
    cv = tk.Canvas(chart_f, height=int(205 * k), bg=p['log_bg'], highlightthickness=1, highlightbackground='#1e293b')
    cv.pack(fill='x')
    _tip = {'win': None, 'txt': ''}
    def _hide_tip(_e=None):
        if _tip.get('win'):
            try: _tip['win'].destroy()
            except Exception: pass
            _tip['win'] = None; _tip['txt'] = ''
    def _show_tip(txt, xr, yr):
        if _tip.get('win') and _tip.get('txt') == txt:
            try: _tip['win'].wm_geometry(f'+{xr + 14}+{yr + 10}')
            except Exception: pass
            return
        _hide_tip()
        try:
            tw = tk.Toplevel(dlg)
            tw.wm_overrideredirect(True)
            tw.configure(bg='#0b1220')
            tk.Label(tw, text=txt, justify='left', bg='#0b1220', fg=p['text'], font=(fam, max(8, fs - 1)), padx=8, pady=5, bd=1, relief='solid', highlightbackground='#1e293b').pack()
            tw.wm_geometry(f'+{xr + 14}+{yr + 10}')
            _tip['win'] = tw; _tip['txt'] = txt
        except Exception:
            pass
    def _on_motion(e):
        for hx0, hy0, hx1, hy1, txt in (getattr(cv, '_hit', []) or []):
            if hx0 <= e.x <= hx1 and hy0 <= e.y <= hy1:
                _show_tip(txt, e.x_root, e.y_root); return
        _hide_tip()
    cv.bind('<Leave>', _hide_tip)
    cv.bind('<Motion>', _on_motion)

    tbl_f = tk.Frame(dlg, bg=p['panel'], bd=1, relief='solid', padx=10, pady=6)
    tbl_f.pack(fill='both', expand=True, padx=14, pady=(0, 4))
    st_tv = ttk.Style()
    try: st_tv.theme_use('clam')
    except Exception: pass
    st_tv.configure('HGB3.Treeview', background=p['log_bg'], foreground=p['text'], fieldbackground=p['log_bg'], rowheight=max(26, int((fs + 16) * k)), font=(fam, fs))
    st_tv.configure('HGB3.Treeview.Heading', background=p['panel'], foreground=p['cyan'], font=(fam, max(8, fs - 1), 'bold'))
    tv = ttk.Treeview(tbl_f, columns=('c1', 'delta', 'my', 'd1', 'n'), show='headings', height=6, style='HGB3.Treeview')
    for cid, ht, wc, anc in (('c1', '\u041f\u0430\u0440\u0430\u043c\u0435\u0442\u0440' if lang == 'uk' else 'Parameter', 400, 'w'), ('delta', '\u0394 D1', 88, 'center'), ('my', '\u041c\u043e\u0457 (\u043c\u0435\u0434\u0456\u0430\u043d\u0430)' if lang == 'uk' else 'Mine (median)', 160, 'center'), ('d1', '\u0427\u0443\u0436\u0456 D1 (\u043c\u0435\u0434\u0456\u0430\u043d\u0430)' if lang == 'uk' else 'Others D1 (median)', 160, 'center'), ('n', 'n (\u043c\u043e\u0457 / D1)' if lang == 'uk' else 'n (mine / D1)', 92, 'center')):
        tv.heading(cid, text=ht)
        tv.column(cid, width=int(wc * k), minwidth=60, anchor=anc, stretch=(cid == 'c1'))
    tv.tag_configure('own', background='#132a3a', foreground='#38bdf8')
    tv.tag_configure('slow', background='#3a1a1a', foreground='#fca5a5')
    tv.pack(fill='both', expand=True)

    def _short_x(raw):
        parts = [x.strip() for x in str(raw or '').split(chr(8226))]
        if len(parts) >= 2:
            p0 = parts[0].split(':')[0].split('(')[0].strip()
            if len(p0) > 13:
                p0 = p0[:12] + chr(8230)
            mid = ' '.join(parts[1:-1])
            net_t = 'WAN' if 'Internet' in mid else ('Wi-Fi' if 'Wi-Fi' in mid else ('Eth 1G' if '1 Gbps' in mid else ('Ethernet' if 'Ethernet' in mid else '')))
            p1 = parts[-1].replace('buf ', '').strip()[:12]
            os_raw = parts[1].split('(')[0].strip()
            os_s = os_raw.replace('Windows ', 'W').replace('Linux', 'Lin').replace('macOS', 'Mac').split()[0][:10] if os_raw else ''
            if net_t:
                top = f"{net_t} ({os_s})" if os_s else net_t
            else:
                top = (os_raw[:11] + chr(8230) if len(os_raw) > 12 else os_raw) or p1
            p0_s = (p0[:9] + chr(8230)) if len(p0) > 10 else p0
            return f"{top}\n{p0_s}"
        t = str(raw or '')
        return (t[:24] + chr(8230)) if len(t) > 25 else t

    def _fmt_v(val, n):
        u = '\u041c\u0411/\u0441' if lang == 'uk' else 'MB/s'
        low = '\u043c\u0430\u043b\u043e \u0434\u0430\u043d\u0438\u0445' if lang == 'uk' else 'low data'
        if n <= 0 or float(val or 0) <= 0: return '\u2014'
        return f"{val} {u}" + (f" ({low})" if n < 3 else "")
    def _median(xs):
        ys = sorted(float(x) for x in xs if float(x or 0) > 0)
        if not ys: return 0.0
        n = len(ys); mid = n // 2
        return ys[mid] if n % 2 else round((ys[mid - 1] + ys[mid]) / 2.0, 2)
    def _fnum(v):
        try: v = float(v or 0)
        except Exception: return '\u2014'
        if v <= 0: return '\u2014'
        return (f"{v:.1f}" if v < 100 else f"{v:.0f}")
    def _fmt_delta(r):
        try: my, d1 = float(r.get('my') or 0), float(r.get('d1') or 0)
        except Exception: return '\u2014'
        if my <= 0 or d1 <= 0 or r.get('pct') is None: return '\u2014'
        d = (my - d1) / d1 * 100.0
        return ('\u25b2+' if d >= 0 else '\u25bc') + f"{d:.0f}%"
    def _hbar_label(r, lkey):
        raw = str(r.get(lkey) or '')
        parts = [x.strip() for x in raw.split(chr(8226))]
        if lkey == 'group' and len(parts) >= 2:
            srv = parts[0].split(':')[0].strip()
            if len(srv) > 16: srv = srv[:15] + chr(8230)
            os_p = parts[1].split('(')[0].strip()
            if len(os_p) > 13: os_p = os_p[:12] + chr(8230)
            link = 'WAN' if 'Internet' in raw else next((x for x in parts[2:] if 'bps' in x), '')
            if len(link) > 16: link = link[:15] + chr(8230)
            return f"{srv} / {os_p}" + (f" / {link}" if link else '')
        if len(parts) >= 2:
            srv = parts[0].split(':')[0].strip()
            if len(srv) > 18: srv = srv[:17] + chr(8230)
            os_p = parts[1].split('(')[0].strip()
            if len(os_p) > 14: os_p = os_p[:13] + chr(8230)
            return f"{srv} / {os_p}"
        return (raw[:34] + chr(8230)) if len(raw) > 35 else raw
    def _draw_3d_col(bx, by_top, bx_r, by_bot, theme_c):
        dx = max(4, int(7 * k))
        dy = max(3, int(5 * k))
        if theme_c == 'zero':
            cv.create_polygon(bx, by_bot - 2, bx + dx, by_bot - 2 - dy, bx_r + dx, by_bot - 2 - dy, bx_r, by_bot - 2, fill='#334155', outline='')
            return
        pal3d = {
            'blue':  ('#38bdf8', '#0284c7', '#7dd3fc', '#bae6fd'),
            'amber': ('#f59e0b', '#b45309', '#fbbf24', '#fde68a'),
        }
        c_front, c_side, c_top, c_hi = pal3d[theme_c]
        cv.create_polygon(bx_r, by_bot, bx_r + dx + 4, by_bot - dy + 2, bx_r + dx + 4, by_top - dy + 4, bx_r, by_top + 2, fill='#05080f', outline='')
        cv.create_polygon(bx_r, by_top, bx_r + dx, by_top - dy, bx_r + dx, by_bot - dy, bx_r, by_bot, fill=c_side, outline='')
        cv.create_polygon(bx, by_top, bx + dx, by_top - dy, bx_r + dx, by_top - dy, bx_r, by_top, fill=c_top, outline='')
        cv.create_rectangle(bx, by_top, bx_r, by_bot, fill=c_front, outline='')
        cv.create_line(bx + 1, by_top + 1, bx_r - 1, by_top + 1, fill=c_hi)
    def _draw_hbars(rows, lkey):
        cv.delete('all')
        try: cv._hit = []
        except Exception: pass
        w, h = max(420, cv.winfo_width() or int(880 * k)), max(150, cv.winfo_height() or int(205 * k))
        if not rows:
            cv.create_text(w // 2, h // 2, text='\u041d\u0435\u043c\u0430\u0454 \u0434\u0430\u043d\u0438\u0445' if lang == 'uk' else 'No data', fill=p['muted'], font=(fam, fs))
            return
        who = who_var.get()
        u = '\u041c\u0411/\u0441' if lang == 'uk' else 'MB/s'
        low_lbl = '\u043c\u0430\u043b\u043e \u0434\u0430\u043d\u0438\u0445' if lang == 'uk' else 'low data'
        pad_t, pad_b = int(8 * k), int(8 * k)
        name_w = int(min(w * 0.44, 360 * k))
        x0 = 8 + name_w
        x1 = w - int(78 * k)
        if x1 - x0 < 40:
            x0 = int(w * 0.5); x1 = w - int(56 * k)
        avail = max(1, h - pad_t - pad_b)
        max_rows = max(3, int(avail // max(20, int(24 * k))))
        vis = rows[:max_rows]
        mx = max([float(r.get('my') or 0) for r in vis] + [float(r.get('d1') or 0) for r in vis] + [1.0])
        row_h = avail / max(1, len(vis))
        hits = []
        for i, r in enumerate(vis):
            cy = int(pad_t + row_h * i + row_h / 2)
            y0, y1 = int(pad_t + row_h * i), int(pad_t + row_h * (i + 1))
            v_my, v_d1 = float(r.get('my') or 0), float(r.get('d1') or 0)
            nm = _hbar_label(r, lkey)
            cv.create_text(8, cy, text=nm, anchor='w', fill=p['text'], font=(fam, max(8, fs - 1)))
            cv.create_rectangle(x0, cy - int(7 * k), x1, cy + int(7 * k), fill='#0b1220', outline='#1e293b')
            if who == 'D1':
                v = v_d1
                bw = int((v / mx) * (x1 - x0)) if v > 0 else 0
                if bw > 1: cv.create_rectangle(x0, cy - int(7 * k), x0 + bw, cy + int(7 * k), fill='#f59e0b', outline='')
            else:
                v = v_my
                bw = int((v / mx) * (x1 - x0)) if v > 0 else 0
                if bw > 1: cv.create_rectangle(x0, cy - int(7 * k), x0 + bw, cy + int(7 * k), fill='#38bdf8', outline='')
                if who == 'ALL' and v_d1 > 0:
                    dxm = x0 + int((v_d1 / mx) * (x1 - x0))
                    cv.create_line(dxm, cy - int(9 * k), dxm, cy + int(9 * k), fill='#f59e0b', width=2)
            val_txt = _fnum(v) if who != 'ALL' else f"{_fnum(v_my)} / {_fnum(v_d1)}"
            cv.create_text(x1 + int(6 * k), cy, text=val_txt, anchor='w', fill=p['text'], font=(fam, max(8, fs - 1), 'bold'))
            tt = [(_fnum(v_my) + f' {u} (' + ('\u043c\u043e\u0457' if lang == 'uk' else 'mine') + f', n={int(r.get("n_my") or 0)})' + (f' \u2022 {low_lbl}' if int(r.get('n_my') or 0) < 3 else '')),
                  ('D1: ' + (f"{_fnum(v_d1)} {u} (n={int(r.get('n_d1') or 0)})" if int(r.get('n_d1') or 0) > 0 else '\u2014'))]
            if r.get('pct') is not None and v_my > 0 and v_d1 > 0:
                tt.append(('\u043a\u0440\u0430\u0449\u0435 \u0437\u0430 ' if lang == 'uk' else 'faster than ') + f"{int(r.get('pct'))}% D1")
            if int(r.get('link') or 0) > 0:
                tt.append('Link: ' + f"{int(r.get('link'))} Mbit")
            hits.append((0, y0, w, y1, nm + '\n' + '\n'.join(tt)))
        cv._hit = hits
    def _draw_hw_cards(rows):
        cv.delete('all')
        w, h = max(420, cv.winfo_width() or int(880 * k)), max(150, cv.winfo_height() or int(195 * k))
        if not rows:
            cv.create_text(w // 2, h // 2, text='Немає даних' if lang == 'uk' else 'No data', fill=p['muted'], font=(fam, fs))
            return
        who = who_var.get()
        u = 'МБ/с' if lang == 'uk' else 'MB/s'
        vis = rows[:4]
        _rat = [(float(r.get('my') or 0) / float(r.get('d1') or 0), i) for i, r in enumerate(vis) if float(r.get('my') or 0) > 0 and float(r.get('d1') or 0) > 0]
        _weak_idx = min(_rat)[1] if _rat else -1
        _hits = []
        pad = int(10 * k)
        cw = (w - pad * (len(vis) + 1)) // max(1, len(vis))
        for idx_c, r in enumerate(vis):
            x0 = pad + idx_c * (cw + pad)
            x1 = x0 + cw
            _is_weak = (idx_c == _weak_idx)
            cv.create_rectangle(x0, pad, x1, h - pad, fill='#0b1220', outline=(p['red'] if _is_weak else '#1e293b'), width=(2 if _is_weak else 1))
            pts = [x.strip() for x in str(r.get('metric') or '').split(chr(8226))]
            m_name = pts.pop()[:22] if pts else ''
            if _is_weak: m_name = '⚠ ' + m_name
            pc_short = pts.pop(0).split('(').pop(0).strip()[:20] if pts else ''
            cv.create_text((x0 + x1) // 2, pad + int(14 * k), text=m_name, fill=(p['red'] if _is_weak else '#f8fafc'), font=(fam, max(8, fs - 1), 'bold'))
            cv.create_text((x0 + x1) // 2, pad + int(30 * k), text=pc_short, fill=p['muted'], font=(fam, max(7, fs - 2)))
            v_my, v_d1 = float(r.get('my') or 0), float(r.get('d1') or 0)
            mx = max(v_my, v_d1, 1.0)
            y_bot = h - pad - int(34 * k)
            ch = max(30, y_bot - (pad + int(52 * k)))
            bw = max(18, min(int(36 * k), cw // 4))
            cx = (x0 + x1) // 2
            bars = [('my', v_my, '#38bdf8', '#7dd3fc', 'Мої' if lang == 'uk' else 'Mine')] if who == 'MY' else ([('d1', v_d1, '#f59e0b', '#fbbf24', 'D1')] if who == 'D1' else [('my', v_my, '#38bdf8', '#7dd3fc', 'Мої' if lang == 'uk' else 'Mine'), ('d1', v_d1, '#f59e0b', '#fbbf24', 'D1')])
            for bi, (_, val, c1, c2, blbl) in enumerate(bars):
                bx = (cx - bw // 2) if len(bars) == 1 else (cx - bw - 4 if bi == 0 else cx + 4)
                dy = max(4, int((val / mx) * ch)) if val > 0 else 2
                _draw_3d_col(bx, y_bot - dy, bx + bw, y_bot, ('blue' if bi == 0 and bars[0][0] == 'my' else 'amber') if val > 0 else 'zero')
                if val > 0:
                    cv.create_text(bx + bw // 2 + int(3 * k), y_bot - dy - int(12 * k), text=f"{val}", fill=c2, font=(fam, max(7, fs - 2), 'bold'))
                cv.create_text(bx + bw // 2, y_bot + int(10 * k), text=blbl, fill=p['muted'], font=(fam, max(7, fs - 2)))
            _dlt, _dcol = '—', p['muted']
            if v_my > 0 and v_d1 > 0:
                _dv = (v_my - v_d1) / v_d1 * 100.0
                _dlt = ('▲+' if _dv >= 0 else '▼') + f"{_dv:.0f}%"
                _dcol = p['green'] if _dv >= 0 else (p['red'] if _dv <= -15 else p['amber'])
            cv.create_text(cx, h - pad - int(8 * k), text=_dlt, fill=_dcol, font=(fam, max(8, fs - 2), 'bold'))
            _hits.append((x0, pad, x1, h - pad, m_name.strip() + '\n' + ('Мої' if lang == 'uk' else 'Mine') + f": {_fnum(v_my)} {u} (n={int(r.get('n_my') or 0)})\nD1: {_fnum(v_d1)} {u} (n={int(r.get('n_d1') or 0)})"))
        cv._hit = _hits

    def _render_sec():
        sk, who = sec_var.get(), who_var.get()
        meta = {
            'server': ('name', '1. \u0421\u0415\u0420\u0412\u0415\u0420: \u0448\u0432\u0438\u0434\u043a\u0456\u0441\u0442\u044c \u0437\u0431\u0456\u0440\u043a\u0438 \u043d\u0430 HGM \u043f\u043e \u041e\u0421 \u043a\u043b\u0456\u0454\u043d\u0442\u0430 (\u041c\u0411/\u0441, \u043c\u0435\u0434\u0456\u0430\u043d\u0430)' if lang == 'uk' else '1. SERVER: HGM build speed by client OS (MB/s, median)', '\u0421\u0435\u0440\u0432\u0435\u0440 / \u041e\u0421 \u043a\u043b\u0456\u0454\u043d\u0442\u0430' if lang == 'uk' else 'Server / Client OS'),
            'network': ('group', '2. \u041c\u0415\u0420\u0415\u0416\u0410: \u0447\u0438\u0441\u0442\u0435 \u0441\u043a\u0430\u0447\u0443\u0432\u0430\u043d\u043d\u044f, \u0442\u0430 \u0441\u0430\u043c\u0430 \u041e\u0421/\u0431\u0443\u0444\u0435\u0440 \u0456 \u00b120% \u0440\u043e\u0437\u043c\u0456\u0440 (\u041c\u0411/\u0441)' if lang == 'uk' else '2. NETWORK: pure download, same OS/buffer & \u00b120% size (MB/s)', '\u041f\u0430\u0440\u0430 \u0441\u0435\u0440\u0432\u0435\u0440 / \u041e\u0421 / \u043b\u0456\u043d\u043a' if lang == 'uk' else 'Server / OS / Link'),
            'hardware': ('metric', '3. \u0417\u0410\u041b\u0406\u0417\u041e: \u0435\u0442\u0430\u043b\u043e\u043d\u043d\u0438\u0439 \u0442\u0435\u0441\u0442 \u041f\u041a \u0442\u0430 \u0434\u0438\u0441\u043a\u0430 (\u041c\u0411/\u0441, \u043c\u0435\u0434\u0456\u0430\u043d\u0430)' if lang == 'uk' else '3. HARDWARE: PC & disk benchmark (MB/s, median)', '\u041c\u0435\u0442\u0440\u0438\u043a\u0430' if lang == 'uk' else 'Metric')
        }
        lkey, d_txt, h1 = meta[sk]
        lbl_desc.configure(text=d_txt)
        bn = state_data.get('bottleneck')
        if isinstance(bn, dict) and bn.get('enabled') and bn.get('text'):
            cm = {'ok': p['green'], 'warn': p['amber'], 'err': p['red']}
            _snl = str(getattr(engine, 'server_net_label', '') or '').strip()
            _btxt = bn['text'] + ((f"  |  Канал сервера: {_snl}" if lang == 'uk' else f"  |  Server link: {_snl}") if _snl else '')
            lbl_bn.configure(text=_btxt, fg=cm.get(bn.get('level'), p['muted']), wraplength=max(420, (chart_f.winfo_width() or int(860 * k)) - 24))
            if not lbl_bn.winfo_ismapped(): lbl_bn.pack(anchor='w', fill='x', pady=(0, 4))
        elif lbl_bn.winfo_ismapped(): lbl_bn.pack_forget()
        tv.heading('c1', text=h1)
        for rid in tv.get_children(): tv.delete(rid)
        all_r = state_data.get(sk, [])
        sf = srv_var.get()
        if sf and sf != 'ALL' and sk in ('server', 'network'):
            all_r = [r for r in all_r if str(r.get(lkey) or '').partition('\u2022')[0].strip() == sf]
        nf = net_var.get()
        if nf and nf != 'ALL' and sk == 'network':
            all_r = [r for r in all_r if nf in str(r.get('group') or '')]
        pf = pc_var.get()
        if pf and pf != 'ALL' and sk == 'hardware':
            all_r = [r for r in all_r if str(r.get('pc') or '') == pf]
        osf = os_var.get()
        if osf and osf != 'ALL':
            all_r = [r for r in all_r if str(r.get('os') or '').strip().lower() == osf.lower()]
        if lag_var.get() and who != 'D1':
            all_r = [r for r in all_r if float(r.get('my') or 0) > 0 and float(r.get('d1') or 0) > 0 and float(r.get('my') or 0) < float(r.get('d1') or 0)]
        if who == 'MY':
            rows = [r for r in all_r if r.get('n_my', 0) > 0]
        elif who == 'D1':
            _d1_only = {}
            for r in all_r:
                if r.get('n_d1', 0) <= 0: continue
                _raw_k = str(r.get(lkey) or '')
                _pts = [x.strip() for x in _raw_k.split("•")]
                _clean_k = ("Cloud D1 • " + " • ".join(_pts[1:])) if len(_pts) >= 2 else _raw_k
                _d1_only[_clean_k] = dict(r, **{lkey: _clean_k, 'n_my': 0, 'my': 0.0})
            rows = list(_d1_only.values())
        else:
            rows = all_r
        _vals_my = [float(r.get('my') or 0) for r in all_r if int(r.get('n_my') or 0) > 0 and float(r.get('my') or 0) > 0]
        _vals_d1 = [float(r.get('d1') or 0) for r in all_r if int(r.get('n_d1') or 0) > 0 and float(r.get('d1') or 0) > 0]
        _mmy, _md1 = _median(_vals_my), _median(_vals_d1)
        _u_k = '\u041c\u0411/\u0441' if lang == 'uk' else 'MB/s'
        _pcts = [(float(r.get('pct')), int(r.get('n_d1') or 0)) for r in all_r if r.get('pct') is not None and int(r.get('n_d1') or 0) > 0]
        _better = round(sum(a * b for a, b in _pcts) / sum(b for _, b in _pcts)) if _pcts else None
        _kparts = []
        if _mmy > 0 or _md1 > 0:
            _kparts.append(('\u041c\u0435\u0434\u0456\u0430\u043d\u0430: ' if lang == 'uk' else 'Median: ') + (f"{_fnum(_mmy)} {_u_k}" if _mmy > 0 else '\u2014'))
            _kparts.append('D1: ' + (f"{_fnum(_md1)} {_u_k}" if _md1 > 0 else '\u2014'))
        _kcol = p['muted']
        if _mmy > 0 and _md1 > 0:
            _dv_k = (_mmy - _md1) / _md1 * 100.0
            _kparts.append(('\u25b2+' if _dv_k >= 0 else '\u25bc') + f"{_dv_k:.0f}%")
            _kcol = p['green'] if _dv_k >= 0 else (p['red'] if _dv_k <= -15 else p['amber'])
        elif _mmy > 0 and _md1 <= 0:
            _kparts.append('D1: \u043d\u0435\u043c\u0430\u0454 \u0434\u0430\u043d\u0438\u0445' if lang == 'uk' else 'D1: no data')
        if _better is not None:
            _kparts.append((f"\u043a\u0440\u0430\u0449\u0435 \u0437\u0430 {_better}% D1" if lang == 'uk' else f"faster than {_better}% of D1"))
        _kparts.append(f"n: {sum(1 for r in all_r if int(r.get('n_my') or 0) > 0)} / {sum(1 for r in all_r if int(r.get('n_d1') or 0) > 0)}")
        _extra = ''
        if sk == 'network':
            _link_r = max(all_r, key=lambda r: int(r.get('n_my') or 0)) if all_r else None
            if _link_r:
                _lk = int(_link_r.get('link') or 0)
                _my_l = float(_link_r.get('my') or 0)
                _ad_l = str(_link_r.get('adapter') or '').lower()
                if _lk > 0:
                    _cap = round(_lk * (0.55 if ('wifi' in _ad_l or 'wi-fi' in _ad_l or 'wlan' in _ad_l) else 0.90) / 8.0, 1)
                    _used = int(round(_my_l / _cap * 100)) if _cap > 0 and _my_l > 0 else 0
                    _extra = (' \u2022 \u041a\u0430\u043d\u0430\u043b: ' if lang == 'uk' else ' \u2022 Link: ') + f"{_lk} Mbit \u2248 {_cap} {_u_k}" + (f" \u2022 {_used}%" if _used else '')
                elif bool(_link_r.get('wan')):
                    _extra = (' \u2022 \u041a\u0430\u043d\u0430\u043b: WAN, \u043b\u0456\u043c\u0456\u0442 \u043d\u0435\u0432\u0456\u0434\u043e\u043c\u0438\u0439' if lang == 'uk' else ' \u2022 Link: WAN, limit unknown')
                else:
                    _extra = (' \u2022 \u041a\u0430\u043d\u0430\u043b \u043d\u0435 \u0432\u043a\u0430\u0437\u0430\u043d\u043e' if lang == 'uk' else ' \u2022 Link not reported')
        elif sk == 'hardware':
            _cand = [(float(r.get('my') or 0) / float(r.get('d1') or 0), str(r.get('metric') or '').split(chr(8226))[-1].strip()) for r in all_r if float(r.get('my') or 0) > 0 and float(r.get('d1') or 0) > 0]
            if _cand:
                _ratio, _nm = min(_cand)
                _dv_h = (_ratio - 1.0) * 100.0
                _arr_h = '\u25b2+' if _dv_h >= 0 else '\u25bc'
                _extra = (' \u2022 \u0412\u0443\u0437\u044c\u043a\u0435 \u043c\u0456\u0441\u0446\u0435: ' if lang == 'uk' else ' \u2022 Weakest: ') + _nm + f" ({_arr_h}{_dv_h:.0f}%)"
        lbl_kpi.configure(text=' \u2022 '.join(_kparts) + _extra, fg=_kcol)
        if sk != 'hardware':
            rows = sorted(rows, key=lambda r: (float(r.get('my') or 0) if who == 'MY' else (float(r.get('d1') or 0) if who == 'D1' else max(float(r.get('my') or 0), float(r.get('d1') or 0)))), reverse=True)
        for r in rows:
            _tag = ()
            if r.get('n_my', 0) > 0:
                _tag = ('slow',) if (r.get('pct') is not None and float(r.get('my') or 0) < float(r.get('d1') or 0)) else ('own',)
            tv.insert('', 'end', values=(r[lkey], _fmt_delta(r), _fmt_v(r['my'], r['n_my']), _fmt_v(r['d1'], r['n_d1']), f"{r['n_my']} / {r['n_d1']}"), tags=_tag)
        _draw_hw_cards(rows) if sk == 'hardware' else _draw_hbars(rows, lkey)

    def _sync_filters():
        nf, sf, sk = net_var.get(), srv_var.get(), sec_var.get()
        if sk == 'network' and nf and nf != 'ALL':
            srvs = sorted({next(iter(str(r.get('group') or '').split('\u2022'))).strip() for r in state_data.get('network', []) if nf in str(r.get('group') or '') and r.get('group')})
        else:
            srvs = sorted({str(r.get('name') or '').split('\u2022')[0].strip() for r in state_data.get('server', []) if r.get('name')} | {str(r.get('group') or '').split('\u2022')[0].strip() for r in state_data.get('network', []) if r.get('group')})
        cb_srv.configure(values=[all_lbl] + srvs, width=max(26, min(44, max((len(x) for x in [all_lbl] + srvs), default=26) + 2)))
        if sf != 'ALL' and sf not in srvs:
            srv_var.set('ALL'); cb_srv.set(all_lbl); sf = 'ALL'
        if sk == 'network':
            avail_nets = [v_o for _, v_o in n_opts]
            cb_net.configure(values=avail_nets)
            if cb_net.get() not in avail_nets:
                net_var.set('ALL'); cb_net.set(next(v for _, v in n_opts))
        all_os = sorted({str(r.get('os') or '').strip() for sec_k in ('server', 'network', 'hardware') for r in state_data.get(sec_k, []) if r.get('os')})
        os_vals = [os_all_lbl] + all_os
        cb_os.configure(values=os_vals)
        if cb_os.get() not in os_vals:
            os_var.set('ALL'); cb_os.set(os_all_lbl)

    def _set_sec(sk):
        sec_var.set(sk)
        for key_b, b_w in tab_btns.items():
            b_w.configure(bg=p['cyan'] if key_b == sk else p['panel'], fg='#0f172a' if key_b == sk else p['text'])
        cb_srv.pack_forget(); cb_net.pack_forget(); cb_pc.pack_forget(); cb_os.pack_forget()
        if sk == 'server':
            _sync_filters(); cb_srv.pack(side='left', padx=(8, 4)); cb_os.pack(side='left', padx=(4, 4))
        elif sk == 'network':
            _sync_filters(); cb_srv.pack(side='left', padx=(8, 4)); cb_net.pack(side='left', padx=(4, 4)); cb_os.pack(side='left', padx=(4, 4))
        elif sk == 'hardware':
            _sync_filters(); cb_pc.pack(side='left', padx=(8, 4)); cb_os.pack(side='left', padx=(4, 4))
        _render_sec()

    def _set_who(wk):
        who_var.set(wk)
        for key_w, b_w in who_btns.items():
            b_w.configure(bg=p['green'] if key_w == wk else p['panel'], fg='#0f172a' if key_w == wk else p['text'])
        _render_sec()
    for sk, suk, sen in (('server', '\U0001f5a5 1. \u0421\u0435\u0440\u0432\u0435\u0440', '\U0001f5a5 1. Server'), ('network', '\U0001f310 2. \u041c\u0435\u0440\u0435\u0436\u0430', '\U0001f310 2. Network'), ('hardware', '\u26a1 3. \u0417\u0430\u043b\u0456\u0437\u043e', '\u26a1 3. Hardware')):
        b_t = AppleButton(top_bar, text=suk if lang == 'uk' else sen, command=lambda m=sk: _set_sec(m), bg=p['cyan'] if sk == 'server' else p['panel'], fg='#0f172a' if sk == 'server' else p['text'], font=(fam, fs, 'bold'), padx=10, pady=3, cursor='hand2')
        b_t.pack(side='left', padx=(0, 6))
        tab_btns[sk] = b_t

    cv.bind('<Configure>', lambda e: _render_sec())

    _q_res = queue.Queue()
    def _apply_res(res, err):
        try:
            if not dlg.winfo_exists(): return
        except Exception:
            return
        if err:
            lbl_st.configure(text=err, fg=p['red'])
            return
        state_data.update(res)
        pcs = sorted({str(r.get('pc') or '') for r in res.get('hardware', []) if r.get('pc')})
        cb_pc.configure(values=[pc_all_lbl] + pcs)
        _sync_filters()
        _render_sec()
        _cl = (res or {}).get('cloud') or {}
        _d1_s = str(_cl.get('source') or 'none')
        _d1_n = int(_cl.get('fetched') or 0)
        _d1_t = int(_cl.get('total') or 0)
        _d1_e = str(_cl.get('error') or '')
        _d1_up = str(_cl.get('updated') or '')
        _src_lbl = {'live': ('D1 \u043c\u0435\u0440\u0435\u0436\u0430' if lang == 'uk' else 'D1 live'), 'cache': ('\u043b\u043e\u043a\u0430\u043b\u044c\u043d\u0438\u0439 \u043a\u0435\u0448' if lang == 'uk' else 'local cache')}.get(_d1_s, ('\u043d\u0435\u043c\u0430\u0454 \u0434\u0430\u043d\u0438\u0445' if lang == 'uk' else 'no data'))
        if _d1_e:
            lbl_st.configure(text=f"D1: {_d1_e}", fg=p['red'])
        else:
            _st_t = (f"D1: {_d1_n} \u0437\u0430\u043f\u0438\u0441\u0456\u0432 \u2022 {_src_lbl}" if lang == 'uk' else f"D1: {_d1_n} records \u2022 {_src_lbl}")
            if _d1_t and _d1_t != _d1_n:
                _st_t += f" ({_d1_t} total)"
            if _d1_up:
                _st_t += (' \u2022 \u043e\u043d\u043e\u0432\u043b\u0435\u043d\u043e ' if lang == 'uk' else ' \u2022 updated ') + _d1_up
            lbl_st.configure(text=_st_t, fg=(p['green'] if _d1_s == 'live' else (p['amber'] if _d1_s == 'cache' else p['red'])))
        if hasattr(engine, 'log'):
            if _d1_e:
                engine.log(f'[D1] \u041f\u043e\u043c\u0438\u043b\u043a\u0430 \u0447\u0438\u0442\u0430\u043d\u043d\u044f \u0437 \u0445\u043c\u0430\u0440\u0438: {_d1_e}', 'err')
            else:
                engine.log(f'[D1] \u0427\u0438\u0442\u0430\u043d\u043d\u044f \u0437 \u0445\u043c\u0430\u0440\u0438: \u043e\u0442\u0440\u0438\u043c\u0430\u043d\u043e {_d1_n} \u0437\u0430\u043f\u0438\u0441\u0456\u0432 (\u0434\u0436\u0435\u0440\u0435\u043b\u043e: {_src_lbl})', 'ok')
    def _poll_res():
        try:
            while True:
                _res, _err = _q_res.get_nowait()
                _apply_res(_res, _err)
        except queue.Empty:
            pass
        try:
            if dlg.winfo_exists():
                root.after(80, _poll_res)
        except Exception:
            pass
    def _load(refresh=True):
        lbl_st.configure(text='\u041e\u043d\u043e\u0432\u043b\u0435\u043d\u043d\u044f...' if lang == 'uk' else 'Refreshing...', fg=p['cyan'])
        def _w_fn():
            try:
                from core.cloud import build_three_section_stats
                res, err = build_three_section_stats(engine, refresh=refresh), ''
            except Exception as ex:
                res, err = None, str(ex)
            _q_res.put((res, err))
        threading.Thread(target=_w_fn, daemon=True).start()
    root.after(80, _poll_res)

    AppleButton(act_bar, text='\U0001f504 \u041e\u043d\u043e\u0432\u0438\u0442\u0438' if lang == 'uk' else '\U0001f504 Refresh', command=lambda: _load(True), bg=p['panel'], fg=p['cyan'], font=(fam, fs), padx=10, pady=2, cursor='hand2').pack(side='left', padx=(0, 8))
    AppleButton(act_bar, text='\u26a1 \u0422\u0435\u0441\u0442 \u041f\u041a/\u0414\u0438\u0441\u043a\u0430' if lang == 'uk' else '\u26a1 PC/Disk Test', command=lambda: __import__('core.speed_bench', fromlist=['open_compact_bench_popup']).open_compact_bench_popup(dlg, engine.state, p, fs, fam, lambda: engine.state.get(_p, ''), on_done=lambda: _load(True)), bg=p['panel'], fg=p['green'], font=(fam, fs, 'bold'), padx=10, pady=2, cursor='hand2').pack(side='left', padx=(0, 8))
    for wk, wuk, wen in (('ALL', '\u0423\u0441\u0456', 'All'), ('MY', '\u041c\u043e\u0457', 'Mine'), ('D1', '\u0427\u0443\u0436\u0456 D1', 'Others D1')):
        bw_btn = AppleButton(act_bar, text=wuk if lang == 'uk' else wen, command=lambda m=wk: _set_who(m), bg=p['green'] if wk == 'ALL' else p['panel'], fg='#0f172a' if wk == 'ALL' else p['text'], font=(fam, max(8, fs - 1), 'bold'), padx=9, pady=2, cursor='hand2')
        bw_btn.pack(side='left', padx=(0, 4))
        who_btns[wk] = bw_btn

    all_lbl = '\u0423\u0441\u0456 \u0441\u0435\u0440\u0432\u0435\u0440\u0438' if lang == 'uk' else 'All servers'
    cb_srv = ttk.Combobox(flt_bar, state='readonly', width=36, font=(fam, max(8, fs - 1)), values=[all_lbl])
    cb_srv.set(all_lbl)
    cb_srv.pack(side='left', padx=(8, 4))
    def _on_srv(e=None):
        v = cb_srv.get()
        srv_var.set('ALL' if (not v or v == all_lbl) else v)
        _sync_filters(); _render_sec()
    cb_srv.bind('<<ComboboxSelected>>', _on_srv)

    n_opts = [
        ('ALL', '\u0423\u0441\u0456 \u043a\u0430\u043d\u0430\u043b\u0438 (Wi-Fi / LAN / Gbps)' if lang == 'uk' else 'All channels (Wi-Fi / LAN / Gbps)'),
        ('Wi-Fi', 'LAN \u2022 Wi-Fi'),
        ('1 Gbps', 'LAN \u2022 \u0413\u0456\u0433\u0430\u0431\u0456\u0442 (1 Gbps)' if lang == 'uk' else 'LAN \u2022 Gigabit (1 Gbps)'),
        ('LAN \u2022 Ethernet', 'LAN \u2022 \u041f\u0440\u043e\u0432\u0456\u0434 (Ethernet)' if lang == 'uk' else 'LAN \u2022 Ethernet'),
        ('Internet', '\u0406\u043d\u0442\u0435\u0440\u043d\u0435\u0442 (WAN)' if lang == 'uk' else 'Internet (WAN)')
    ]
    cb_net = ttk.Combobox(flt_bar, state='readonly', width=28, font=(fam, max(8, fs - 1)), values=[v for _, v in n_opts])
    cb_net.set(next(v for _, v in n_opts))
    def _on_net(e=None):
        sel = cb_net.get()
        net_var.set(next((k_o for k_o, v_o in n_opts if v_o == sel), 'ALL'))
        _sync_filters(); _render_sec()
    cb_net.bind('<<ComboboxSelected>>', _on_net)

    pc_all_lbl = '\u0423\u0441\u0456 \u041f\u041a' if lang == 'uk' else 'All PCs'
    cb_pc = ttk.Combobox(flt_bar, state='readonly', width=28, font=(fam, max(8, fs - 1)), values=[pc_all_lbl])
    cb_pc.set(pc_all_lbl)
    def _on_pc(e=None):
        v = cb_pc.get()
        pc_var.set('ALL' if (not v or v == pc_all_lbl) else v)
        _render_sec()
    cb_pc.bind('<<ComboboxSelected>>', _on_pc)

    os_all_lbl = '\u0423\u0441\u0456 \u041e\u0421 \u043a\u043b\u0456\u0454\u043d\u0442\u0430' if lang == 'uk' else 'All client OS'
    cb_os = ttk.Combobox(flt_bar, state='readonly', width=26, font=(fam, max(8, fs - 1)), values=[os_all_lbl])
    cb_os.set(os_all_lbl)
    def _on_os(e=None):
        v = cb_os.get()
        os_var.set('ALL' if (not v or v == os_all_lbl) else v)
        _render_sec()
    cb_os.bind('<<ComboboxSelected>>', _on_os)
    cb_os.pack(side='left', padx=(4, 4))
    tk.Checkbutton(flt_bar, text=('\u041b\u0438\u0448\u0435 \u0432\u0456\u0434\u0441\u0442\u0430\u0432\u0430\u043d\u043d\u044f' if lang == 'uk' else 'Only behind'), variable=lag_var, command=lambda: _render_sec(), bg=p['bg'], fg=p['amber'], selectcolor=p['panel'], activebackground=p['bg'], activeforeground=p['amber'], font=(fam, max(8, fs - 1)), cursor='hand2').pack(side='right', padx=(4, 2))

    _load(False)
    try:
        dlg.update_idletasks()
        dlg.lift()
        root.after(80, lambda: dlg.winfo_exists() and (dlg.update_idletasks(), dlg.lift(), _render_sec()))
    except Exception:
        pass
    dlg.after(120, lambda: dlg.winfo_exists() and _load(True))