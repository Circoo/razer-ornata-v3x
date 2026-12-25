#!/usr/bin/env python3
"""Unified left/right attached drawer manager inside one single OS titlebar window."""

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

def _sync_drawer_buttons(root):
    drawers = getattr(root, "_drawers", None) or {}
    for s in ("left", "right"):
        e = drawers.get(s)
        if not e:
            continue
        b = e.get("btn")
        if b is not None and b.winfo_exists():
            latched = bool(e.get("shown"))
            try:
                b.configure(
                    relief=("sunken" if latched else "raised"),
                    bg=("#444444" if latched else "#e1e1e1"),
                    fg=("#ffffff" if latched else "#000000"),
                    activebackground=("#333333" if latched else "#d5d5d5"),
                    activeforeground=("#ffffff" if latched else "#000000"),
                )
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

    if not entry.get("shown"):
        _sync_drawer_buttons(root)
        if on_closed:
            on_closed()
        return

    from ornata_gui_window_manager import _outer_xy
    outer = entry["outer"]
    cur_w = root.winfo_width()
    cur_h = root.winfo_height()
    cur_x, cur_y = _outer_xy(root)
    drawer_w = outer.winfo_width()
    target_w = max(1, cur_w - drawer_w)
    new_x = (cur_x + drawer_w) if side == "left" else cur_x

    _set_root_resize_lock(root, True)
    entry["shown"] = False
    from ornata_gui_skin import apply_gui_skin
    apply_gui_skin(root, getattr(root, "_active_gui_skin", None))
    _sync_drawer_buttons(root)
    root.after(15, lambda: _sync_drawer_buttons(root))
    outer.pack_forget()
    root.minsize(target_w, cur_h)
    root.maxsize(target_w, cur_h)
    root.geometry(f"{target_w}x{cur_h}+{new_x}+{cur_y}")
    root.after(60, lambda: _set_root_resize_lock(root, False, final_size=(target_w, cur_h)))
    if on_closed:
        on_closed()

def toggle_slide_drawer(root, side, build_fn, base_width, toggle_btn=None):
    """Toggle left or right drawer inside the single unified OS window."""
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

    target_w = start_w + drawer_w
    final_x = (start_x - drawer_w) if side == "left" else start_x
    root.minsize(target_w, cur_h)
    root.maxsize(target_w, cur_h)
    root.geometry(f"{target_w}x{cur_h}+{final_x}+{cur_y}")

    packed_kids = [c for c in root.winfo_children() if c is not outer and c.winfo_manager() == "pack"]
    pack_kw = {"side": side, "fill": "y"}
    if packed_kids:
        pack_kw["before"] = packed_kids[0]
    outer.pack(**pack_kw)
    entry["shown"] = True
    from ornata_gui_skin import apply_gui_skin
    apply_gui_skin(root, getattr(root, "_active_gui_skin", None))
    _sync_drawer_buttons(root)
    root.after(20, lambda: _sync_drawer_buttons(root))
    root.after(15, lambda: _sync_drawer_buttons(root))

    root.after(60, lambda: _set_root_resize_lock(root, False, final_size=(target_w, cur_h)))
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
        root.after(60, lambda: _set_root_resize_lock(root, False, final_size=(tw, mh)))
