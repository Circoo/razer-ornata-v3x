#!/usr/bin/env python3
"""Dedicated left/right attached drawer manager for Custom Effects (left) and Macros (right)."""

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
    return root

def is_drawer_open(root, side):
    drawers = getattr(root, "_drawers", None) or {}
    entry = drawers.get(side)
    return bool(entry and entry["outer"].winfo_exists())

def get_open_drawers_width(root, mult=1.0):
    drawers = getattr(root, "_drawers", None) or {}
    from ornata_gui_theme import BASE_HEIGHT, is_compact_mode
    from ornata_gui_window_manager import get_window_size
    is_c = is_compact_mode()
    return sum(
        get_window_size(root, drawers[s]["base_width"], BASE_HEIGHT, compact=is_c, normal_mult=mult)[0]
        for s in ("left", "right")
        if drawers.get(s) and drawers[s]["outer"].winfo_exists()
    )

def close_slide_drawer(root, side, animate=False, on_closed=None):
    _ensure_drawer_host(root)
    entry = root._drawers.get(side)
    if not entry or not entry["outer"].winfo_exists():
        root._drawers[side] = None
        if on_closed:
            on_closed()
        return

    outer = entry["outer"]
    btn = entry.get("btn")
    if btn is not None and btn.winfo_exists():
        try:
            btn.configure(relief="raised")
        except Exception:
            pass

    if entry.get("closing"):
        return
    entry["closing"] = True

    root.update_idletasks()
    cur_w = root.winfo_width()
    cur_h = root.winfo_height()
    cur_x = root.winfo_x()
    cur_y = root.winfo_y()
    drawer_w = outer.winfo_width()
    target_w = max(260, cur_w - drawer_w)

    _set_root_resize_lock(root, True)
    root.minsize(1, 1)
    root.maxsize(10000, 10000)
    steps, idx = 12, [0]
    def _ctick():
        idx[0] += 1
        ease = 1.0 - ((1.0 - idx[0] / float(steps)) ** 3)
        dw_now = max(2, int(round(drawer_w * (1.0 - ease))))
        w_now = target_w + dw_now
        x_now = (cur_x + (cur_w - w_now)) if side == "left" else cur_x
        if outer.winfo_exists(): outer.configure(width=dw_now)
        root.geometry(f"{w_now}x{cur_h}+{x_now}+{cur_y}")
        if idx[0] < steps:
            root.after(15, _ctick)
        else:
            try:
                if callable(entry.get("cleanup")): entry["cleanup"]()
                if outer.winfo_exists(): outer.destroy()
            except Exception: pass
            root._drawers[side] = None
            new_x = (cur_x + (cur_w - target_w)) if side == "left" else cur_x
            root.geometry(f"{target_w}x{cur_h}+{new_x}+{cur_y}")
            root.minsize(target_w, cur_h)
            root.maxsize(target_w, cur_h)
            _set_root_resize_lock(root, False, final_size=(target_w, cur_h))
            if on_closed: on_closed()
    _ctick()

def toggle_slide_drawer(root, side, build_fn, base_width, toggle_btn=None):
    """Build and lay out a left or right attached drawer first, then reveal atomically."""
    _ensure_drawer_host(root)
    if is_drawer_open(root, side):
        close_slide_drawer(root, side, animate=False)
        return None

    from ornata_gui_theme import BASE_HEIGHT, apply_dynamic_scale_factor, apply_even_padding, apply_ui_scale_fonts, is_compact_mode, load_ui_scale_name
    from ornata_gui_window_manager import get_window_size
    is_c = is_compact_mode()
    mult = 0.72 if is_c else float(getattr(root, "_normal_scale_mult", 1.0))
    drawer_w, _ = get_window_size(root, base_width, BASE_HEIGHT, compact=is_c, normal_mult=mult)

    root.update_idletasks()
    start_w = root.winfo_width()
    cur_h = root.winfo_height()
    start_x = root.winfo_x()
    cur_y = root.winfo_y()

    _set_root_resize_lock(root, True)

    outer = tk.Frame(root, width=drawer_w, height=cur_h, bd=0, highlightthickness=0)
    outer.pack_propagate(False)

    sep = tk.Frame(outer, width=2, bd=1, relief="sunken", bg="#b8b8b8")
    sep.pack_propagate(False)
    content = tk.Frame(outer, bd=0, highlightthickness=0)

    if side == "left":
        sep.pack(side="right", fill="y", pady=8)
        content.place(x=0, y=0, width=max(10, drawer_w - 2), height=cur_h)
    else:
        sep.pack(side="left", fill="y", pady=8)
        content.place(x=2, y=0, width=max(10, drawer_w - 2), height=cur_h)

    entry = {"outer": outer, "content": content, "btn": toggle_btn, "base_width": base_width, "cleanup": None, "closing": False}
    root._drawers[side] = entry

    if toggle_btn is not None and toggle_btn.winfo_exists():
        try:
            toggle_btn.configure(relief="sunken")
        except Exception:
            pass

    # Build and style all widgets BEFORE packing/revealing so the drawer appears fully drawn in one step
    cleanup_fn = build_fn(content, lambda: close_slide_drawer(root, side, animate=False))
    entry["cleanup"] = cleanup_fn

    tier = load_ui_scale_name()
    apply_ui_scale_fonts(content, tier)
    apply_dynamic_scale_factor(content, 0.68 if is_c else getattr(root, "_font_scale_mult", 1.0))
    apply_even_padding(content, tier)
    from ornata_gui_footer import apply_footer_layout
    for ch in content.winfo_children():
        apply_footer_layout(ch, mult)
    apply_footer_layout(content, mult)
    content.update_idletasks()

    packed_kids = [c for c in root.winfo_children() if c is not outer and c.winfo_manager() == "pack"]
    pack_kw = {"side": side, "fill": "y"}
    if packed_kids:
        pack_kw["before"] = packed_kids[0]
    outer.pack(**pack_kw)

    outer.configure(width=2)
    root.minsize(1, 1)
    root.maxsize(10000, 10000)
    target_w = start_w + drawer_w
    steps, idx = 12, [0]
    def _otick():
        if not outer.winfo_exists(): return
        idx[0] += 1
        ease = 1.0 - ((1.0 - idx[0] / float(steps)) ** 3)
        dw_now = max(2, int(round(drawer_w * ease)))
        w_now = start_w + dw_now
        x_now = (start_x - dw_now) if side == "left" else start_x
        outer.configure(width=dw_now)
        root.geometry(f"{w_now}x{cur_h}+{x_now}+{cur_y}")
        if idx[0] < steps:
            root.after(15, _otick)
        else:
            outer.configure(width=drawer_w)
            final_x = (start_x - drawer_w) if side == "left" else start_x
            root.geometry(f"{target_w}x{cur_h}+{final_x}+{cur_y}")
            root.minsize(target_w, cur_h)
            root.maxsize(target_w, cur_h)
            _set_root_resize_lock(root, False, final_size=(target_w, cur_h))
    _otick()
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
        if not entry or not entry["outer"].winfo_exists():
            continue
        dw, dh = get_window_size(root, entry["base_width"], BASE_HEIGHT, compact=is_c, normal_mult=mult)
        entry["outer"].configure(width=dw, height=dh)
        content = entry["content"]
        content.place_configure(width=max(10, dw - 2), height=dh)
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
        _set_root_resize_lock(root, False, final_size=(tw, mh))
