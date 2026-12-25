#!/usr/bin/env python3
"""Dedicated left/right attached drawer manager: zero-redraw Main on both left and right toggles."""

import sys
import tkinter as tk

def _set_root_resize_lock(root, locked, final_size=None):
    st = getattr(root, "_prop_resize_state", None)
    if isinstance(st, dict):
        st["syncing"] = bool(locked)
        if final_size is not None:
            st["last"] = final_size
    root._reflowing = bool(locked)

def _ensure_drawer_host(root):
    if not getattr(root, "_drawer_host_ready", False):
        root._drawer_host_ready = True
        root._drawers = {"left": None, "right": None}
        def _sync_attached(_ev=None):
            entry = root._drawers.get("left")
            if entry and entry.get("shown") and entry["outer"].winfo_exists():
                from ornata_gui_window_manager import _outer_xy
                cx, cy = root.winfo_rootx(), root.winfo_rooty()
                _, ry = _outer_xy(root)
                tb_h = max(0, cy - ry)
                dw = entry["dw"]
                dh = root.winfo_height() + tb_h
                if entry.get("tb_bar") is not None and entry["tb_bar"].winfo_exists():
                    entry["tb_bar"].configure(height=tb_h)
                if root.state() == "normal":
                    entry["outer"].geometry(f"{dw}x{dh}+{cx - dw}+{ry}")
        root.bind("<Configure>", _sync_attached, add="+")
        root.bind("<Unmap>", lambda _e: root._drawers["left"]["outer"].withdraw() if (root._drawers.get("left") and root._drawers["left"]["outer"].winfo_exists()) else None, add="+")
        root.bind("<Map>", lambda _e: (root._drawers["left"]["outer"].deiconify(), _sync_attached()) if (root._drawers.get("left") and root._drawers["left"].get("shown") and root._drawers["left"]["outer"].winfo_exists()) else None, add="+")
    return root

def _sync_drawer_buttons(root):
    drawers = getattr(root, "_drawers", None) or {}
    for s in ("left", "right"):
        e = drawers.get(s)
        if not e:
            continue
        b = e.get("btn")
        if b is not None and b.winfo_exists():
            try:
                b.configure(relief=("sunken" if e.get("shown") else "raised"))
            except Exception:
                pass

def is_drawer_open(root, side):
    drawers = getattr(root, "_drawers", None) or {}
    entry = drawers.get(side)
    return bool(entry and entry.get("shown") and entry["outer"].winfo_exists())

def get_open_drawers_width(root, mult=1.0):
    drawers = getattr(root, "_drawers", None) or {}
    from ornata_gui_theme import BASE_HEIGHT, is_compact_mode
    from ornata_gui_window_manager import get_window_size
    is_c = is_compact_mode()
    # Only right drawer expands root width; left drawer attaches cleanly beside root without moving/redrawing Main
    entry = drawers.get("right")
    if entry and entry.get("shown") and entry["outer"].winfo_exists():
        return get_window_size(root, entry["base_width"], BASE_HEIGHT, compact=is_c, normal_mult=mult)[0]
    return 0

def close_slide_drawer(root, side, animate=False, on_closed=None):
    _ensure_drawer_host(root)
    entry = root._drawers.get(side)
    if not entry or not entry["outer"].winfo_exists():
        root._drawers[side] = None
        if on_closed:
            on_closed()
        return

    btn = entry.get("btn")
    if btn is not None and btn.winfo_exists():
        try:
            btn.configure(relief="raised")
        except Exception:
            pass

    if not entry.get("shown"):
        if on_closed:
            on_closed()
        return

    outer = entry["outer"]
    entry["shown"] = False
    _sync_drawer_buttons(root)

    if side == "left":
        outer.withdraw()
        if on_closed:
            on_closed()
        return

    from ornata_gui_window_manager import _outer_xy
    cur_w = root.winfo_width()
    cur_h = root.winfo_height()
    cur_x, cur_y = _outer_xy(root)
    drawer_w = outer.winfo_width()
    target_w = max(1, cur_w - drawer_w)

    _set_root_resize_lock(root, True)
    outer.pack_forget()
    root.minsize(target_w, cur_h)
    root.maxsize(target_w, cur_h)
    root.geometry(f"{target_w}x{cur_h}+{cur_x}+{cur_y}")
    root.after(60, lambda: _set_root_resize_lock(root, False, final_size=(target_w, cur_h)))
    if on_closed:
        on_closed()

def toggle_slide_drawer(root, side, build_fn, base_width, toggle_btn=None):
    """Toggle left or right attached drawer with zero Main redraw on either side."""
    _ensure_drawer_host(root)
    if is_drawer_open(root, side):
        close_slide_drawer(root, side, animate=False)
        return None

    from ornata_gui_theme import BASE_HEIGHT, apply_dynamic_scale_factor, apply_even_padding, apply_ui_scale_fonts, is_compact_mode, load_ui_scale_name
    from ornata_gui_window_manager import _outer_xy, get_window_size
    is_c = is_compact_mode()
    mult = 0.72 if is_c else float(getattr(root, "_normal_scale_mult", 1.0))
    drawer_w, drawer_h = get_window_size(root, base_width, BASE_HEIGHT, compact=is_c, normal_mult=mult)

    start_w = root.winfo_width()
    cur_h = root.winfo_height()
    start_x, cur_y = _outer_xy(root)

    entry = root._drawers.get(side)
    if entry is None or not entry["outer"].winfo_exists():
        tb_bar = None
        if side == "left":
            outer = tk.Toplevel(root)
            outer.withdraw()
            outer.overrideredirect(True)
            outer.transient(root)
            tb_h = max(0, root.winfo_rooty() - start_y)
            tb_bar = tk.Frame(outer, height=tb_h, bg="#ffffff", bd=0, highlightthickness=0)
            tb_bar.pack_propagate(False)
            tb_bar.pack(side="top", fill="x")
            tk.Frame(tb_bar, height=1, bg="#e5e5e5", bd=0).pack(side="bottom", fill="x")
        else:
            outer = tk.Frame(root, width=drawer_w, height=cur_h, bd=0, highlightthickness=0)
            outer.pack_propagate(False)

        sep = tk.Frame(outer, width=2, bd=1, relief="sunken", bg="#b8b8b8")
        sep.pack_propagate(False)
        content = tk.Frame(outer, bd=0, highlightthickness=0)

        if side == "left":
            sep.pack(side="right", fill="y", pady=(0, 8))
            content.pack(side="left", fill="both", expand=True)
        else:
            sep.pack(side="left", fill="y", pady=8)
            content.pack(side="right", fill="both", expand=True)

        entry = {"outer": outer, "sep": sep, "content": content, "tb_bar": tb_bar, "btn": toggle_btn, "base_width": base_width, "dw": drawer_w, "dh": cur_h, "cleanup": None, "shown": False}
        root._drawers[side] = entry

        cleanup_fn = build_fn(content, lambda: close_slide_drawer(root, side, animate=False))
        entry["cleanup"] = cleanup_fn
    else:
        outer = entry["outer"]
        content = entry["content"]
        entry["btn"] = toggle_btn
        entry["dw"] = drawer_w
        entry["dh"] = cur_h
        if side != "left":
            outer.configure(width=drawer_w, height=cur_h)

    tier = load_ui_scale_name()
    apply_ui_scale_fonts(content, tier)
    apply_dynamic_scale_factor(content, 0.68 if is_c else getattr(root, "_font_scale_mult", 1.0))
    apply_even_padding(content, tier)
    from ornata_gui_footer import apply_footer_layout
    for ch in content.winfo_children():
        apply_footer_layout(ch, mult)
    apply_footer_layout(content, mult)

    if toggle_btn is not None and toggle_btn.winfo_exists():
        try:
            toggle_btn.configure(relief="sunken")
        except Exception:
            pass

    if side == "left":
        outer.update_idletasks()
        cx, cy = root.winfo_rootx(), root.winfo_rooty()
        _, ry = _outer_xy(root)
        tb_h = max(0, cy - ry)
        if entry.get("tb_bar") is not None and entry["tb_bar"].winfo_exists():
            entry["tb_bar"].configure(height=tb_h)
        outer.geometry(f"{drawer_w}x{cur_h + tb_h}+{cx - drawer_w}+{ry}")
        outer.deiconify()
        entry["shown"] = True
        _sync_drawer_buttons(root)
        return content

    _set_root_resize_lock(root, True)
    packed_kids = [c for c in root.winfo_children() if c is not outer and c.winfo_manager() == "pack"]
    pack_kw = {"side": side, "fill": "y"}
    if packed_kids:
        pack_kw["before"] = packed_kids[0]
    outer.pack(**pack_kw)
    entry["shown"] = True
    _sync_drawer_buttons(root)

    target_w = start_w + drawer_w
    root.minsize(target_w, cur_h)
    root.maxsize(target_w, cur_h)
    root.geometry(f"{target_w}x{cur_h}+{start_x}+{cur_y}")
    root.after(60, lambda: _set_root_resize_lock(root, False, final_size=(target_w, cur_h)))
    return content

def rescale_open_drawers(root, mult=1.0):
    """Keep open left/right drawers scaled in lockstep with Main when GUI scale changes."""
    drawers = getattr(root, "_drawers", None) or {}
    from ornata_gui_theme import BASE_HEIGHT, MAIN_BASE_WIDTH, apply_dynamic_scale_factor, apply_even_padding, apply_ui_scale_fonts, is_compact_mode, load_ui_scale_name
    from ornata_gui_window_manager import _outer_xy, get_window_size
    from ornata_gui_footer import apply_footer_layout
    is_c = is_compact_mode()
    tier = load_ui_scale_name()
    rx, ry = _outer_xy(root)
    for side in ("left", "right"):
        entry = drawers.get(side)
        if not entry or not entry.get("shown") or not entry["outer"].winfo_exists():
            continue
        dw, dh = get_window_size(root, entry["base_width"], BASE_HEIGHT, compact=is_c, normal_mult=mult)
        entry["dw"] = dw
        entry["dh"] = dh
        content = entry["content"]
        apply_ui_scale_fonts(content, tier)
        apply_dynamic_scale_factor(content, 0.68 if is_c else getattr(root, "_font_scale_mult", 1.0))
        apply_even_padding(content, tier)
        for ch in content.winfo_children():
            apply_footer_layout(ch, mult)
        apply_footer_layout(content, mult)
        if side == "left":
            cx, cy = root.winfo_rootx(), root.winfo_rooty()
            _, ry = _outer_xy(root)
            tb_h = max(0, cy - ry)
            if entry.get("tb_bar") is not None and entry["tb_bar"].winfo_exists():
                entry["tb_bar"].configure(height=tb_h)
            entry["outer"].geometry(f"{dw}x{dh + tb_h}+{cx - dw}+{ry}")
        else:
            entry["outer"].configure(width=dw, height=dh)
    extra_r = get_open_drawers_width(root, mult)
    if extra_r > 0:
        mw, mh = get_window_size(root, MAIN_BASE_WIDTH, BASE_HEIGHT, compact=is_c, normal_mult=mult)
        tw = mw + extra_r
        _set_root_resize_lock(root, True)
        root.minsize(tw, mh)
        root.maxsize(tw, mh)
        root.geometry(f"{tw}x{mh}")
        root.after(60, lambda: _set_root_resize_lock(root, False, final_size=(tw, mh)))
