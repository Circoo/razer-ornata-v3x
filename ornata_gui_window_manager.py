import os
import re, sys, time

MAIN_BASE_WIDTH = 396
MACROS_BASE_WIDTH = 396
BASE_HEIGHT = 795
COMPACT_TIER = "Very Small"
COMPACT_SCALE = 0.68
COMPACT_FACTORS = {"window_w": 0.80, "window_h": 0.785, "font": 0.72, "padding": 0.50}
NORMAL_MIN_SCALE = 0.80
NORMAL_MAX_SCALE = 1.35

def _outer_xy(win):
    m = re.search(r"[+-](-?\d+)[+-](-?\d+)$", win.wm_geometry())
    return (int(m.group(1)), int(m.group(2))) if m else (win.winfo_x(), win.winfo_y())

def _is_onscreen(win):
    try:
        return win.winfo_exists() and win.state() == "normal" and win.winfo_x() > -10000
    except Exception:
        return False

def get_base_width(win):
    try:
        return MACROS_BASE_WIDTH if "Macros" in win.title() else MAIN_BASE_WIDTH
    except Exception:
        return MAIN_BASE_WIDTH


def _state_file_path():
    from ornata_gui_theme import UI_SCALE_FILE
    return os.path.join(os.path.dirname(UI_SCALE_FILE), "gui_window_state.json")

def load_gui_window_state():
    import json
    try:
        with open(_state_file_path(), "r", encoding="utf-8") as f:
            data = json.load(f)
        mult = float(data.get("scale_mult", 1.0))
        mult = max(NORMAL_MIN_SCALE, min(NORMAL_MAX_SCALE, round(mult, 3)))
        locked = bool(data.get("locked", False))
        return mult, locked
    except Exception:
        return 1.0, False

def save_gui_window_state(mult=None, locked=None):
    import json
    cur_m, cur_l = load_gui_window_state()
    if mult is not None:
        cur_m = max(NORMAL_MIN_SCALE, min(NORMAL_MAX_SCALE, round(float(mult), 3)))
    if locked is not None:
        cur_l = bool(locked)
    try:
        path = _state_file_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"scale_mult": cur_m, "locked": cur_l}, f)
    except Exception:
        pass

def get_effective_max_scale(root):
    scr_w = max(800, int(root.winfo_screenwidth() or 1280))
    scr_h = max(600, int(root.winfo_screenheight() or 1080))
    max_h_scale = (scr_h - 48) / float(BASE_HEIGHT)
    import tkinter as _tk
    open_sides = [w for w in root.winfo_children() if isinstance(w, _tk.Toplevel) and w.winfo_exists() and w.winfo_width() > 220]
    n_wins = 1 + len(open_sides)
    gap = 2 if sys.platform == "win32" else 13
    max_w_scale = (scr_w - max(0, n_wins - 1) * gap - n_wins * 10) / float(n_wins * MAIN_BASE_WIDTH)
    return max(NORMAL_MIN_SCALE, min(NORMAL_MAX_SCALE, max_h_scale, max_w_scale))

SCALE_STOPS = (0.85, 0.90, 1.00, 1.15, 1.30)

def _snap_scale_stop(root, raw_mult):
    max_s = get_effective_max_scale(root)
    stops = [min(max_s, s) for s in SCALE_STOPS]
    return min(stops, key=lambda s: abs(s - float(raw_mult)))

def _scale_child_layout(win, mult):
    m = float(mult)
    out_p = max(6, int(round(14 * m)))
    gap_p = max(3, int(round(8 * m)))
    lf_px = max(4, int(round(10 * m)))
    lf_py = max(2, int(round(5 * m)))
    for root_f in win.winfo_children():
        if root_f.winfo_class() == "Frame":
            try:
                root_f.configure(padx=out_p, pady=out_p)
                root_f.pack_configure(padx=0, pady=0, fill="both", expand=True)
            except Exception:
                pass
            for ch in root_f.winfo_children():
                cls = ch.winfo_class()
                if cls in ("LabelFrame", "Frame") and not getattr(ch, "_is_labelwidget", False):
                    try:
                        ch.pack_configure(fill="x", pady=(0, gap_p))
                    except Exception:
                        pass
                if cls == "LabelFrame":
                    try:
                        ch.configure(padx=lf_px, pady=lf_py)
                    except Exception:
                        pass
    def _unify_buttons(node):
        for w in node.winfo_children():
            if w.winfo_class() == "Button":
                try:
                    w.configure(pady=max(2, int(round(4 * m))))
                except Exception:
                    pass
            _unify_buttons(w)
    _unify_buttons(win)

def get_window_size(root, base_w=MAIN_BASE_WIDTH, base_h=BASE_HEIGHT, compact=False, normal_mult=1.0):
    if compact:
        return int(round(base_w * COMPACT_FACTORS["window_w"])), int(round(base_h * COMPACT_FACTORS["window_h"]))
    eff_mult = max(NORMAL_MIN_SCALE, min(get_effective_max_scale(root), float(normal_mult)))
    return int(round(base_w * eff_mult)), int(round(base_h * eff_mult))

def bind_proportional_resize(win, base_w=MAIN_BASE_WIDTH, base_h=BASE_HEIGHT):
    return
    from ornata_gui_theme import apply_dynamic_scale_factor, apply_even_padding, is_compact_mode
    win.minsize(w, h)
    win.maxsize(w, h)
    win.resizable(False, False)
    state = {"job": None, "last": (base_w, base_h), "syncing": False}
    win._prop_resize_state = state

    def _root():
        return win if win.master is None else win.master

    def _apply_scale_all():
        state["job"] = None
        rw = _root()
        if state["syncing"] or not win.winfo_exists() or is_compact_mode():
            return
        w, h = win.winfo_width(), win.winfo_height()
        if w <= 120 or h <= 120 or (w, h) == state["last"]:
            return
        lw, lh = state["last"]
        dw, dh = abs(w - lw) / float(base_w), abs(h - lh) / float(base_h)
        if dw < 0.008 and dh < 0.008:
            return
        mult = max(NORMAL_MIN_SCALE, min(NORMAL_MAX_SCALE, (w / float(base_w)) if dw >= dh else (h / float(base_h))))
        rw._normal_scale_mult = mult
        for target in [rw] + [c for c in getattr(rw, "_docked_children", []) if c.winfo_exists()]:
            tw, th = get_window_size(rw, get_base_width(target), BASE_HEIGHT, compact=False, normal_mult=mult)
            st, dst = getattr(target, "_prop_resize_state", None), getattr(target, "_dock_state", None)
            if st: st.update({"syncing": True, "last": (tw, th)})
            if dst: dst.update({"syncing": True, "sync_until": time.monotonic() + 0.35})
            if abs(target.winfo_width() - tw) > 2 or abs(target.winfo_height() - th) > 2:
                target.geometry(f"{tw}x{th}")
            apply_even_padding(target, "Very Small" if mult < 0.88 else "Normal")
            t_comp = max(0.0, min(1.0, (1.0 - mult) / 0.20))
            font_mult = (1.0 - (1.0 - COMPACT_FACTORS["font"]) * t_comp) if mult < 1.0 else mult
            apply_dynamic_scale_factor(target, font_mult)
            if target is root and callable(getattr(root, "_apply_continuous_scale", None)):
                root._apply_continuous_scale(mult)
            def _redraw_bars(node):
                for ch in node.winfo_children():
                    sb = getattr(ch, "_seg_bar", None)
                    if sb is not None and callable(getattr(sb, "draw", None)):
                        sb.draw()
                    _redraw_bars(ch)
            _redraw_bars(target)
            target.update_idletasks()
            if st: target.after(220, lambda s=st: s.update({"syncing": False}))
            if dst: target.after(220, lambda d=dst: d.update({"syncing": False}))
        if callable(getattr(rw, "_dock_reflow", None)):
            rw.after(60, rw._dock_reflow)

    def _on_cfg(event):
        rw = _root()
        if event.widget is not win or state["syncing"] or getattr(rw, "_reflowing", False) or is_compact_mode():
            return
        if state["job"]:
            try: win.after_cancel(state["job"])
            except Exception: pass
        state["job"] = win.after(180, _apply_scale_all)

    win.bind("<Configure>", _on_cfg, add="+")

def bring_window_to_front(win):
    try:
        if not win.winfo_exists():
            return
        if win.master is None and "--minimized" in sys.argv and not getattr(win, "_user_restored", False):
            return
        import time as _t
        now = _t.monotonic()
        if now - getattr(win, "_last_front_ts", 0.0) < 0.15:
            return
        win._last_front_ts = now
        if win.state() == "withdrawn" or win.state() == "iconic":
            win.deiconify()
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes
            u32 = ctypes.windll.user32
            u32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
            u32.SetForegroundWindow.argtypes = [wintypes.HWND]
            frame_hex = win.wm_frame()
            raw_hwnd = int(frame_hex, 16) if frame_hex and frame_hex != "0x0" else int(win.winfo_id())
            hwnd = wintypes.HWND(raw_hwnd)
            flags = 0x0002 | 0x0001 | 0x0010  # SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE
            u32.SetWindowPos(hwnd, wintypes.HWND(-1), 0, 0, 0, 0, flags)
            u32.SetWindowPos(hwnd, wintypes.HWND(-2), 0, 0, 0, 0, flags)
            if win.master is None:
                u32.SetForegroundWindow(hwnd)
        else:
            win.lift()
    except Exception:
        pass

def setup_uniform_window(win, base_w=MAIN_BASE_WIDTH, base_h=BASE_HEIGHT, tier=None):
    try:
        import os, tkinter as _tk
        _b = os.path.dirname(os.path.abspath(__file__))
        _ico = os.path.join(_b, "ornata.ico")
        _png = os.path.join(_b, "ornata.png")
        if sys.platform == "win32" and os.path.isfile(_ico):
            win.iconbitmap(_ico)
        if os.path.isfile(_png):
            _im = _tk.PhotoImage(master=win, file=_png)
            win._ornata_icon_img = _im
            win.iconphoto(False, _im)
    except Exception:
        pass
    from ornata_gui_theme import is_compact_mode
    compact = is_compact_mode(tier)
    rw = win if win.master is None else win.master
    mult = 1.0 if compact else getattr(rw, "_normal_scale_mult", 1.0)
    w, h = get_window_size(rw, base_w, base_h, compact=compact, normal_mult=mult)
    if win.master is None:
        from ornata_gui_drawers import get_open_drawers_width
        w += get_open_drawers_width(win, 0.72 if compact else mult)
        if not getattr(win, "_startup_centered", False):
            win._startup_centered = True
            x0 = max(0, (win.winfo_screenwidth() - w) // 2)
            y0 = max(36, (win.winfo_screenheight() - h) // 2)
            win.wm_positionfrom("user")
            win.geometry(f"{w}x{h}+{x0}+{y0}")
        elif win.winfo_ismapped() and win.state() == "normal":
            rx, ry = _outer_xy(win)
            win.geometry(f"{w}x{h}+{rx}+{ry}")
        else:
            win.geometry(f"{w}x{h}")
    else:
        win.geometry(f"{w}x{h}")
    win.minsize(w, h)
    win.maxsize(w, h)
    win.resizable(False, False)
    if win.master is not None: win.after(60, lambda w=win: bring_window_to_front(w))
    return w, h

def attach_dockable_window(root, child, match_height=True, slot=None, preferred_side=None):
    from ornata_gui_theme import apply_dynamic_scale_factor, apply_ui_scale_fonts, is_compact_mode
    docked = root.__dict__.setdefault("_docked_children", [])
    if child not in docked:
        docked.append(child)

    def _side_docked(side):
        root._docked_children = [w for w in getattr(root, "_docked_children", []) if w.winfo_exists()]
        return sorted([w for w in root._docked_children if getattr(w, "_dock_state", {}).get("side") == side],
                      key=lambda w: getattr(w, "_dock_state", {}).get("order", 1.0))

    def _slot_size(w):
        compact = is_compact_mode()
        return get_window_size(root, get_base_width(w), BASE_HEIGHT, compact=compact,
                               normal_mult=(1.0 if compact else getattr(root, "_normal_scale_mult", 1.0)))

    side0 = preferred_side if preferred_side in ("left", "right") else "right"
    state = {"side": side0, "order": float(slot) if slot is not None else float(len(_side_docked(side0)) + 1),
             "syncing": False, "sync_until": 0.0, "ready": False, "last_xy": None}
    child._dock_state = state

    def _win32_move_windows(moves):
        if sys.platform != "win32" or not moves:
            return False
        try:
            import ctypes
            u32 = ctypes.windll.user32
            hdwp = u32.BeginDeferWindowPos(len(moves))
            if not hdwp:
                return False
            SWP_NOSIZE = 0x0001
            SWP_NOZORDER = 0x0004
            SWP_NOACTIVATE = 0x0010
            for w, x_pos, y_pos, cw, ch in moves:
                hwnd = u32.GetParent(w.winfo_id()) or w.winfo_id()
                flags = SWP_NOZORDER | SWP_NOACTIVATE
                if abs(w.winfo_width() - cw) <= 1 and abs(w.winfo_height() - ch) <= 1:
                    flags |= SWP_NOSIZE
                hdwp = u32.DeferWindowPos(hdwp, hwnd, 0, int(x_pos), int(y_pos), int(cw), int(ch), flags)
                if not hdwp:
                    return False
            u32.EndDeferWindowPos(hdwp)
            return True
        except Exception:
            return False

    def _reflow_all():
        if getattr(root, "_reflowing", False) or not _is_onscreen(root):
            return
        root._reflowing = True
        try:
            rx, ry = _outer_xy(root)
            rw, rh = _slot_size(root)
            gap = 2 if sys.platform == "win32" else 13
            if abs(root.winfo_width() - rw) > 2 or abs(root.winfo_height() - rh) > 2:
                root.geometry(f"{rw}x{rh}")
            cur_r, cur_l = rx + rw + gap, rx
            moves = []
            for side in ("right", "left"):
                for w in _side_docked(side):
                    if not _is_onscreen(w):
                        continue
                    cw, ch = _slot_size(w)
                    if side == "left":
                        cur_l -= cw + gap
                    x_pos = cur_r if side == "right" else cur_l
                    w._dock_state.update({"syncing": True, "sync_until": time.monotonic() + 0.3})
                    moves.append((w, x_pos, ry, cw, ch))
                    if side == "right":
                        cur_r += cw + gap
            try:
                if not _win32_move_windows(moves):
                    for w, x_pos, y_pos, cw, ch in moves:
                        if abs(w.winfo_width() - cw) > 1 or abs(w.winfo_height() - ch) > 1:
                            w.minsize(cw, ch)
                            w.maxsize(cw, ch)
                            w.geometry(f"{cw}x{ch}+{x_pos}+{y_pos}")
                        else:
                            w.geometry(f"+{x_pos}+{y_pos}")
            finally:
                for w, *_ in moves:
                    w._dock_state["syncing"] = False
        finally:
            root._reflowing = False

    def _on_root_cfg(event):
        if event.widget is root and not getattr(root, "_reflowing", False):
            xy = _outer_xy(root)
            if getattr(root, "_last_dock_xy", None) != xy:
                root._last_dock_xy = xy
                _reflow_all()

    def _on_child_cfg(event):
        if event.widget is child and not state["syncing"] and state["ready"] and time.monotonic() >= state["sync_until"]:
            if state["side"] and abs(_outer_xy(child)[1] - _outer_xy(root)[1]) > 100:
                state["side"] = None

    def _cleanup(event):
        if event.widget is child:
            try: root.unbind("<Configure>", bind_r)
            except Exception: pass
            if child in getattr(root, "_docked_children", []):
                root._docked_children.remove(child)
            root.after(20, _reflow_all)

    bind_r = root.bind("<Configure>", _on_root_cfg, add="+")
    child.bind("<Configure>", _on_child_cfg, add="+")
    child.bind("<Destroy>", _cleanup, add="+")

    def _init_dock():
        compact = is_compact_mode()
        apply_ui_scale_fonts(child)
        _cur_m = COMPACT_SCALE if compact else getattr(root, "_normal_scale_mult", 1.0)
        apply_dynamic_scale_factor(child, _cur_m)
        if not compact:
            _scale_child_layout(child, _cur_m)
        child.update_idletasks()
        scr_w = root.winfo_screenwidth()
        gap = 2 if sys.platform == "win32" else 13
        cw, _ = _slot_size(child)
        rw, rh = _slot_size(root)
        rx, ry = _outer_xy(root)
        ry = max(36, ry)
        used_r = sum(_slot_size(w)[0] + gap for w in _side_docked("right") if w is not child and _is_onscreen(w))
        if state["side"] == "right" and rx + rw + gap + used_r + cw > scr_w:
            rx = max(0, scr_w - rw - gap - used_r - cw)
            root.geometry(f"{rw}x{rh}+{rx}+{ry}")
        elif state["side"] == "left" and rx - cw - gap < 0:
            rx = min(max(0, scr_w - rw - used_r), cw + gap)
            root.geometry(f"{rw}x{rh}+{rx}+{ry}")
        root._dock_reflow = _reflow_all
        if sys.platform == "win32":
            try:
                import ctypes
                u32 = ctypes.windll.user32
                dwm = getattr(ctypes.windll, "dwmapi", None)
                hwnd = u32.GetParent(child.winfo_id()) or child.winfo_id()
                if dwm is not None:
                    val = ctypes.c_int(1)
                    dwm.DwmSetWindowAttribute(hwnd, 3, ctypes.byref(val), ctypes.sizeof(val))
                    child._dwm_no_anim = True
            except Exception:
                pass
        _reflow_all()
        cw0, ch0 = _slot_size(child)
        rx0, ry0 = _outer_xy(root)
        rw0, _ = _slot_size(root)
        gap0 = 2 if sys.platform == "win32" else 13
        x0 = (rx0 + rw0 + gap0) if state["side"] == "right" else (rx0 - cw0 - gap0)
        child.geometry(f"{cw0}x{ch0}+{x0}+{ry0}")
        child.update_idletasks()
        from ornata_gui_windows import atomic_reveal_window, bind_group_raise
        bind_group_raise(child, root)
        atomic_reveal_window(child)
        _reflow_all()
        child.lift()
        child.after(200, lambda: state.update({"ready": True}))

    try:
        child.withdraw()
    except Exception:
        pass
    _init_dock()
    return _reflow_all

def attach_normal_resize_grip(root):
    import tkinter as tk
    from ornata_gui_theme import apply_dynamic_scale_factor, apply_even_padding, is_compact_mode

    grip = tk.Label(root, text="◢", font=("TkDefaultFont", 9), fg="#555555", cursor="bottom_right_corner", bd=0, padx=2, pady=0)
    drag = {"active": False, "x0": 0, "y0": 0, "m0": 1.0, "pending": None, "job": None, "last_font_m": 1.0}

    def _sync_visibility(*_a):
        grip.place_forget()
        if callable(getattr(root, "_sync_size_bar_lock", None)):
            root._sync_size_bar_lock(getattr(root, "_gui_locked", False))

    def _set_gui_locked(locked):
        root._gui_locked = bool(locked)
        save_gui_window_state(mult=getattr(root, "_normal_scale_mult", 1.0), locked=root._gui_locked)
        _sync_visibility()

    _save_job = [None]

    def _deferred_save(m):
        _save_job[0] = None
        save_gui_window_state(mult=m)

    def _apply_scale_step(mult, persist=True):
        mult = _snap_scale_stop(root, mult)
        root._normal_scale_mult = mult
        if persist:
            save_gui_window_state(mult=mult)
            if _save_job[0] is not None:
                try:
                    root.after_cancel(_save_job[0])
                except Exception:
                    pass
            _save_job[0] = root.after(150, lambda m=mult: _deferred_save(m))
        root._reflowing = True
        try:
            rx, ry = _outer_xy(root)
            rw, rh = get_window_size(root, MAIN_BASE_WIDTH, BASE_HEIGHT, compact=False, normal_mult=mult)
            gap = 2 if sys.platform == "win32" else 13
            seen = set()
            children = []
            for c in list(getattr(root, "_docked_children", [])) + [w for w in root.winfo_children() if isinstance(w, tk.Toplevel)]:
                if c.winfo_exists() and id(c) not in seen and c.winfo_width() > 220:
                    seen.add(id(c))
                    children.append(c)
            left_w = sum(get_window_size(root, get_base_width(w), BASE_HEIGHT, compact=False, normal_mult=mult)[0] + gap for w in children if (getattr(w, "_dock_state", {}).get("side") == "left" or "Custom Effects" in w.title()))
            right_w = sum(get_window_size(root, get_base_width(w), BASE_HEIGHT, compact=False, normal_mult=mult)[0] + gap for w in children if getattr(w, "_dock_state", {}).get("side", "right") != "left")
            scr_w = max(800, int(root.winfo_screenwidth() or 1280))
            scr_h = max(600, int(root.winfo_screenheight() or 1024))
            rx = max(left_w, min(rx, max(left_w, scr_w - rw - right_w)))
            ry = max(28, min(ry, max(28, scr_h - rh - 12)))
            cur_r, cur_l = rx + rw + gap, rx
            ordered = [root] + sorted(children, key=lambda w: (0 if getattr(w, "_dock_state", {}).get("side") == "right" else 1, getattr(w, "_dock_state", {}).get("order", 1.0)))
            hwnds = []
            child_hwnds = []
            u32 = None
            if sys.platform == "win32":
                try:
                    import ctypes
                    from ctypes import wintypes
                    u32 = ctypes.windll.user32
                    EnumProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
                    def _collect_child(ch_hwnd, _lp):
                        child_hwnds.append(ch_hwnd)
                        return True
                    cb = EnumProc(_collect_child)
                    dwm = getattr(ctypes.windll, "dwmapi", None)
                    for t in ordered:
                        h = u32.GetParent(t.winfo_id()) or t.winfo_id()
                        hwnds.append(h)
                        if dwm is not None and not getattr(t, "_dwm_no_anim", False):
                            try:
                                val = ctypes.c_int(1)
                                dwm.DwmSetWindowAttribute(h, 3, ctypes.byref(val), ctypes.sizeof(val))
                                t._dwm_no_anim = True
                            except Exception:
                                pass
                        u32.SendMessageW(h, 0x000B, 0, 0)
                except Exception:
                    u32 = None
            try:
                scale_moves = []
                t_comp = max(0.0, min(1.0, (1.0 - mult) / 0.20))
                font_mult = (1.0 - (1.0 - COMPACT_FACTORS["font"]) * t_comp) if mult < 1.0 else mult
                for target in ordered:
                    tw, th = get_window_size(root, get_base_width(target), BASE_HEIGHT, compact=False, normal_mult=mult)
                    if target is root:
                        from ornata_gui_drawers import get_open_drawers_width
                        tw += get_open_drawers_width(root, mult)
                        tx = rx
                    else:
                        side = "left" if (getattr(target, "_dock_state", {}).get("side") == "left" or "Custom Effects" in target.title()) else "right"
                        if side == "left":
                            cur_l -= tw + gap
                            tx = cur_l
                        else:
                            tx = cur_r
                            cur_r += tw + gap
                    apply_dynamic_scale_factor(target, font_mult)
                    if target is root and callable(getattr(root, "_apply_continuous_scale", None)):
                        root._skip_dup_dyn_scale = True
                        try:
                            root._apply_continuous_scale(mult)
                        finally:
                            root._skip_dup_dyn_scale = False
                    elif target is not root:
                        _scale_child_layout(target, mult)
                        _ce_f = getattr(target, "_ce_main_frame", None)
                        if _ce_f is not None and _ce_f.winfo_exists():
                            from ornata_gui_footer import apply_footer_layout
                            apply_footer_layout(_ce_f, mult)
                        _inl = getattr(target, "_ce_active_inline", None)
                        if _inl is not None and _inl.winfo_exists():
                            from ornata_gui_theme import _style_and_scale_popup_editor
                            _style_and_scale_popup_editor(_inl)
                    try:
                        _wa = _get_work_area()
                        if _wa and (_wa[3] - _wa[1]) > 300:
                            th = min(th, (_wa[3] - _wa[1]) - 8)
                    except Exception:
                        pass
                    if target is not root:
                        target.pack_propagate(False)
                    target.minsize(tw, th)
                    target.maxsize(tw, th)
                    target.resizable(False, False)
                    scale_moves.append((target, tx, ry, tw, th))
                batched = False
                if u32 is not None and scale_moves:
                    try:
                        hdwp = u32.BeginDeferWindowPos(len(scale_moves))
                        if hdwp:
                            for target, tx, ty, tw, th in scale_moves:
                                h = u32.GetParent(target.winfo_id()) or target.winfo_id()
                                hdwp = u32.DeferWindowPos(hdwp, h, 0, int(tx), int(ty), int(tw), int(th), 0x0004 | 0x0010)
                                if not hdwp:
                                    break
                            if hdwp:
                                u32.EndDeferWindowPos(hdwp)
                                batched = True
                    except Exception:
                        batched = False
                if not batched:
                    for target, tx, ty, tw, th in scale_moves:
                        target.geometry(f"{tw}x{th}+{tx}+{ty}")
                for target in ordered:
                    def _redraw_bars(node):
                        for ch in node.winfo_children():
                            sb = getattr(ch, "_seg_bar", None)
                            if sb is not None and callable(getattr(sb, "draw", None)):
                                sb.draw()
                            _redraw_bars(ch)
                    _redraw_bars(target)
                if u32 is not None and hwnds:
                    root.update_idletasks()
            finally:
                if u32 is not None and hwnds:

                    for h in hwnds:
                        try:
                            u32.SendMessageW(h, 0x000B, 1, 0)
                            u32.RedrawWindow(h, None, 0, 0x0001 | 0x0004 | 0x0080 | 0x0100)
                        except Exception:
                            pass

            drag["last_font_m"] = mult
            grip.lift()
            if not drag["active"]:
                for w in [root] + [c for c in root.winfo_children() if isinstance(c, tk.Toplevel) and c.winfo_exists()]:
                    if w.state() != "withdrawn": bring_window_to_front(w)
        finally:
            root._reflowing = False

    def _flush_drag():
        drag["job"] = None
        mult = drag["pending"]
        if mult is not None:
            drag["pending"] = None
            _apply_scale_step(mult)

    def _on_press(ev):
        if is_compact_mode() or getattr(root, "_gui_locked", False):
            return
        drag["active"] = True
        drag["x0"] = ev.x_root
        drag["y0"] = ev.y_root
        drag["m0"] = getattr(root, "_normal_scale_mult", 1.0)
        for target in [root] + [w for w in root.winfo_children() if isinstance(w, tk.Toplevel) and w.winfo_exists()]:
            min_w = int(round(get_base_width(target) * NORMAL_MIN_SCALE))
            min_h = int(round(BASE_HEIGHT * NORMAL_MIN_SCALE))
            max_w = int(round(get_base_width(target) * NORMAL_MAX_SCALE))
            max_h = int(round(BASE_HEIGHT * NORMAL_MAX_SCALE))
            target.minsize(min_w, min_h)
            target.maxsize(max_w, max_h)


    def _on_drag(ev):
        if not drag["active"] or is_compact_mode() or getattr(root, "_gui_locked", False):
            return
        dx = (ev.x_root - drag["x0"]) / float(MAIN_BASE_WIDTH)
        dy = (ev.y_root - drag["y0"]) / float(BASE_HEIGHT)
        delta = 0.5 * (dx + dy)
        raw_m = max(NORMAL_MIN_SCALE, min(get_effective_max_scale(root), drag["m0"] + delta))
        mult = _snap_scale_stop(root, raw_m)
        if abs(mult - getattr(root, "_normal_scale_mult", 1.0)) < 0.001:
            return
        drag["pending"] = None
        _apply_scale_step(mult)

    def _on_release(_ev):
        drag["active"] = False
        if drag["job"] is not None:
            try:
                root.after_cancel(drag["job"])
            except Exception:
                pass
            drag["job"] = None
        if drag["pending"] is not None:
            mult = drag["pending"]
            drag["pending"] = None
            _apply_scale_step(mult)
        save_gui_window_state(mult=getattr(root, "_normal_scale_mult", 1.0))

    grip.bind("<ButtonPress-1>", _on_press)
    grip.bind("<B1-Motion>", _on_drag)
    grip.bind("<ButtonRelease-1>", _on_release)
    root._sync_resize_grip = _sync_visibility
    root._set_gui_locked = _set_gui_locked
    root._apply_scale_step = _apply_scale_step
    from ornata_gui_theme import save_ui_scale_name
    save_ui_scale_name("Normal")
    saved_m, saved_l = load_gui_window_state()
    root._gui_locked = bool(saved_l)
    effective_m = saved_m if root._gui_locked else 1.0
    root._normal_scale_mult = effective_m
    def _restore_saved(m=effective_m):
        if callable(getattr(root, "_select_saved_scale_label", None)):
            root._select_saved_scale_label()
        else:
            _apply_scale_step(m, persist=False)
        rw, rh = get_window_size(root, MAIN_BASE_WIDTH, BASE_HEIGHT, compact=False, normal_mult=getattr(root, "_normal_scale_mult", m))
        sx = max(0, (root.winfo_screenwidth() - rw) // 2)
        sy = max(0, (root.winfo_screenheight() - rh) // 2)
        root.geometry(f"+{sx}+{sy}")
        if callable(getattr(root, "_dock_reflow", None)):
            root._dock_reflow()
    _restore_saved(effective_m)
    _sync_visibility()
    return grip
