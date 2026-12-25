#!/usr/bin/env python3
"""Dedicated left/right attached drawer manager for Custom Effects (left) and Macros (right)."""

import tkinter as tk

def _atomic_move_resize(root, x, y, w, h):
    import sys
    if sys.platform == "win32":
        try:
            import ctypes
            u32 = ctypes.windll.user32
            hwnd = u32.GetParent(root.winfo_id()) or root.winfo_id()
            # SWP_NOZORDER(0x0004) | SWP_NOACTIVATE(0x0010) | SWP_NOREDRAW(0x0008)
            u32.SetWindowPos(hwnd, 0, int(x), int(y), int(w), int(h), 0x0004 | 0x0010 | 0x0008)
        except Exception:
            pass
    root.geometry(f"{int(w)}x{int(h)}+{int(x)}+{int(y)}")

def _set_root_resize_lock(root, locked, final_size=None):
    st = getattr(root, "_prop_resize_state", None)
    if isinstance(st, dict):
        st["syncing"] = bool(locked)
        if final_size is not None:
            st["last"] = final_size
    root._reflowing = bool(locked)

def _enable_composited(root):
    import sys
    if sys.platform != "win32" or getattr(root, "_ws_ex_composited", False):
        return
    try:
        import ctypes
        u32 = ctypes.windll.user32
        hwnd = u32.GetParent(root.winfo_id()) or root.winfo_id()
        GWL_EXSTYLE = -20
        WS_EX_COMPOSITED = 0x02000000
        style = u32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        u32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_COMPOSITED)
        root._ws_ex_composited = True
    except Exception:
        pass

def _ensure_drawer_host(root):
    _enable_composited(root)
    if not getattr(root, "_drawer_host_ready", False):
        root._drawer_host_ready = True
        root._drawers = {"left": None, "right": None}
    return root

def is_drawer_open(root, side):
    drawers = getattr(root, "_drawers", None) or {}
    entry = drawers.get(side)
    return bool(entry and entry.get("shown") and entry["outer"].winfo_exists())

def get_open_drawers_width(root, mult=1.0):
    drawers = getattr(root, "_drawers", None) or {}
    from ornata_gui_theme import BASE_HEIGHT, is_compact_mode
    from ornata_gui_window_manager import get_window_size
    is_c = is_compact_mode()
    return sum(
        get_window_size(root, drawers[s]["base_width"], BASE_HEIGHT, compact=is_c, normal_mult=mult)[0]
        for s in ("left", "right")
        if drawers.get(s) and drawers[s].get("shown") and drawers[s]["outer"].winfo_exists()
    )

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
    from ornata_gui_window_manager import _outer_xy
    cur_w = root.winfo_width()
    cur_h = root.winfo_height()
    cur_x, cur_y = _outer_xy(root)
    drawer_w = outer.winfo_width()
    target_w = max(1, cur_w - drawer_w)

    _set_root_resize_lock(root, True)
    entry["shown"] = False
    new_x = (cur_x + drawer_w) if side == "left" else cur_x
    outer.pack_forget()
    root.minsize(target_w, cur_h)
    root.maxsize(target_w, cur_h)
    _atomic_move_resize(root, new_x, cur_y, target_w, cur_h)
    root.after(80, lambda: _set_root_resize_lock(root, False, final_size=(target_w, cur_h)))
    if on_closed:
        on_closed()

def toggle_slide_drawer(root, side, build_fn, base_width, toggle_btn=None):
    """Toggle a cached left or right attached drawer synchronously without timer loops."""
    _ensure_drawer_host(root)
    if is_drawer_open(root, side):
        close_slide_drawer(root, side, animate=False)
        return None

    from ornata_gui_theme import BASE_HEIGHT, apply_dynamic_scale_factor, apply_even_padding, apply_ui_scale_fonts, is_compact_mode, load_ui_scale_name
    from ornata_gui_window_manager import _outer_xy, get_window_size
    is_c = is_compact_mode()
    mult = 0.72 if is_c else float(getattr(root, "_normal_scale_mult", 1.0))
    drawer_w, _ = get_window_size(root, base_width, BASE_HEIGHT, compact=is_c, normal_mult=mult)

    start_w = root.winfo_width()
    cur_h = root.winfo_height()
    start_x, cur_y = _outer_xy(root)

    _set_root_resize_lock(root, True)

    entry = root._drawers.get(side)
    if entry is None or not entry["outer"].winfo_exists():
        outer = tk.Frame(root, width=drawer_w, height=cur_h, bd=0, highlightthickness=0)
        outer.pack_propagate(False)

        sep = tk.Frame(outer, width=2, bd=1, relief="sunken", bg="#b8b8b8")
        sep.pack_propagate(False)
        content = tk.Frame(outer, bd=0, highlightthickness=0)

        if side == "left":
            sep.pack(side="right", fill="y", pady=8)
            content.pack(side="left", fill="both", expand=True)
        else:
            sep.pack(side="left", fill="y", pady=8)
            content.pack(side="right", fill="both", expand=True)

        entry = {"outer": outer, "sep": sep, "content": content, "btn": toggle_btn, "base_width": base_width, "cleanup": None, "shown": False}
        root._drawers[side] = entry

        cleanup_fn = build_fn(content, lambda: close_slide_drawer(root, side, animate=False))
        entry["cleanup"] = cleanup_fn
    else:
        outer = entry["outer"]
        content = entry["content"]
        entry["btn"] = toggle_btn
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

    target_w = start_w + drawer_w
    final_x = (start_x - drawer_w) if side == "left" else start_x
    root.minsize(target_w, cur_h)
    root.maxsize(target_w, cur_h)
    if side == "left":
        _atomic_move_resize(root, final_x, cur_y, target_w, cur_h)

    packed_kids = [c for c in root.winfo_children() if c is not outer and c.winfo_manager() == "pack"]
    pack_kw = {"side": side, "fill": "y"}
    if packed_kids:
        pack_kw["before"] = packed_kids[0]
    outer.pack(**pack_kw)
    entry["shown"] = True

    if side != "left":
        root.geometry(f"{target_w}x{cur_h}+{final_x}+{cur_y}")
    root.after(80, lambda: _set_root_resize_lock(root, False, final_size=(target_w, cur_h)))
    return content

def rescale_open_drawers(root, mult=1.0):
    """Keep open left/right drawers scaled in lockstep with Main when GUI scale changes."""
    drawers = getattr(root, "_drawers", None) or {}
    from ornata_gui_theme import BASE_HEIGHT, MAIN_BASE_WIDTH, apply_dynamic_scale_factor, apply_even_padding, apply_ui_scale_fonts, is_compact_mode, load_ui_scale_name
    from ornata_gui_window_manager import get_window_size
    from ornata_gui_footer import apply_footer_layout
    is_c = is_compact_mode()
    tier = load_ui_scale_name()
    total_extra_w = 0
    for side in ("left", "right"):
        entry = drawers.get(side)
        if not entry or not entry.get("shown") or not entry["outer"].winfo_exists():
            continue
        dw, dh = get_window_size(root, entry["base_width"], BASE_HEIGHT, compact=is_c, normal_mult=mult)
        entry["outer"].configure(width=dw, height=dh)
        content = entry["content"]
        apply_ui_scale_fonts(content, tier)
        apply_dynamic_scale_factor(content, 0.68 if is_c else getattr(root, "_font_scale_mult", 1.0))
        apply_even_padding(content, tier)
        for ch in content.winfo_children():
            apply_footer_layout(ch, mult)
        apply_footer_layout(content, mult)
        total_extra_w += dw
    if total_extra_w > 0:
        mw, mh = get_window_size(root, MAIN_BASE_WIDTH, BASE_HEIGHT, compact=is_c, normal_mult=mult)
        tw = mw + total_extra_w
        _set_root_resize_lock(root, True)
        root.minsize(tw, mh)
        root.maxsize(tw, mh)
        root.geometry(f"{tw}x{mh}")
        root.after(80, lambda: _set_root_resize_lock(root, False, final_size=(tw, mh)))
