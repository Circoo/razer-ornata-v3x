#!/usr/bin/env python3
"""Dedicated smooth left/right slide-out drawer manager for Custom Effects (left) and Macros (right)."""

import tkinter as tk

def _set_root_resize_lock(root, locked, final_size=None):
    st = getattr(root, "_prop_resize_state", None)
    if isinstance(st, dict):
        st["syncing"] = bool(locked)
        if final_size is not None:
            st["last"] = final_size
    root._reflowing = bool(locked)

def _ensure_drawer_host(root):
    if getattr(root, "_drawer_host_ready", False):
        return root._drawer_center
    # Move all existing root children into a stationary center frame so left/right drawers slide cleanly beside it
    center = tk.Frame(root, bd=0, highlightthickness=0)
    existing = list(root.winfo_children())
    # Repack existing top-level packed widgets into center while preserving pack order
    # Note: In Tkinter a widget's master cannot change after creation, so we mount left/right drawers directly on root
    # using pack(side="left"/"right", before=first_child) and animate root.geometry smoothly!
    root._drawer_host_ready = True
    root._drawers = {"left": None, "right": None}
    return root

def is_drawer_open(root, side):
    drawers = getattr(root, "_drawers", None) or {}
    entry = drawers.get(side)
    return bool(entry and entry["outer"].winfo_exists())

def close_slide_drawer(root, side, animate=True, on_closed=None):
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

    if getattr(entry, "closing", False) or entry.get("closing"):
        return
    entry["closing"] = True

    root.update_idletasks()
    cur_w = root.winfo_width()
    cur_h = root.winfo_height()
    cur_x = root.winfo_x()
    cur_y = root.winfo_y()
    drawer_w = outer.winfo_width()
    target_w = max(260, cur_w - drawer_w)

    if not animate or drawer_w <= 10:
        try:
            if callable(entry.get("cleanup")):
                entry["cleanup"]()
            outer.destroy()
        except Exception:
            pass
        root._drawers[side] = None
        new_x = (cur_x + (cur_w - target_w)) if side == "left" else cur_x
        root.minsize(target_w, cur_h)
        root.maxsize(target_w, cur_h)
        root.geometry(f"{target_w}x{cur_h}+{new_x}+{cur_y}")
        if on_closed:
            on_closed()
        return

    _set_root_resize_lock(root, True)
    steps = 6
    step_idx = [0]
    def _tick():
        step_idx[0] += 1
        t = step_idx[0] / float(steps)
        # Ease-out cubic
        ease = 1.0 - ((1.0 - t) ** 3)
        w_now = int(round(cur_w - (cur_w - target_w) * ease))
        x_now = (cur_x + (cur_w - w_now)) if side == "left" else cur_x
        root.minsize(w_now, cur_h)
        root.maxsize(w_now, cur_h)
        root.geometry(f"{w_now}x{cur_h}+{x_now}+{cur_y}")
        if step_idx[0] < steps:
            root.after(14, _tick)
        else:
            try:
                if callable(entry.get("cleanup")):
                    entry["cleanup"]()
                outer.destroy()
            except Exception:
                pass
            root._drawers[side] = None
            _set_root_resize_lock(root, False, final_size=(target_w, cur_h))
            if on_closed:
                on_closed()
    _tick()

def toggle_slide_drawer(root, side, build_fn, base_width, toggle_btn=None):
    """Toggle a smooth slide-out drawer on the left or right side of root."""
    _ensure_drawer_host(root)
    if is_drawer_open(root, side):
        close_slide_drawer(root, side, animate=True)
        return None

    from ornata_gui_theme import BASE_HEIGHT, MAIN_BASE_WIDTH, apply_dynamic_scale_factor, apply_even_padding, apply_ui_scale_fonts, is_compact_mode, load_ui_scale_name
    from ornata_gui_window_manager import get_window_size
    is_c = is_compact_mode()
    mult = 0.72 if is_c else float(getattr(root, "_normal_scale_mult", 1.0))
    drawer_w, _ = get_window_size(root, base_width, BASE_HEIGHT, compact=is_c, normal_mult=mult)

    root.update_idletasks()
    start_w = root.winfo_width()
    cur_h = root.winfo_height()
    start_x = root.winfo_x()
    cur_y = root.winfo_y()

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

    # Pack outer before the first packed child of root so side="left"/"right" spans full window height
    packed_kids = [c for c in root.winfo_children() if c is not outer and c.winfo_manager() == "pack"]
    pack_kw = {"side": side, "fill": "y"}
    if packed_kids:
        pack_kw["before"] = packed_kids[0]
    outer.pack(**pack_kw)

    entry = {"outer": outer, "content": content, "btn": toggle_btn, "base_width": base_width, "cleanup": None, "closing": False}
    root._drawers[side] = entry

    if toggle_btn is not None and toggle_btn.winfo_exists():
        try:
            toggle_btn.configure(relief="sunken")
        except Exception:
            pass

    cleanup_fn = build_fn(content, lambda: close_slide_drawer(root, side, animate=True))
    entry["cleanup"] = cleanup_fn

    tier = load_ui_scale_name()
    apply_ui_scale_fonts(content, tier)
    apply_dynamic_scale_factor(content, 0.68 if is_c else getattr(root, "_font_scale_mult", 1.0))
    apply_even_padding(content, tier)
    from ornata_gui_footer import apply_footer_layout
    for ch in content.winfo_children():
        apply_footer_layout(ch, mult)
    apply_footer_layout(content, mult)

    target_w = start_w + drawer_w
    _set_root_resize_lock(root, True)
    steps = 6
    step_idx = [0]
    def _tick():
        if not outer.winfo_exists():
            return
        step_idx[0] += 1
        t = step_idx[0] / float(steps)
        ease = 1.0 - ((1.0 - t) ** 3)
        w_now = int(round(start_w + (target_w - start_w) * ease))
        x_now = (start_x - (w_now - start_w)) if side == "left" else start_x
        root.minsize(w_now, cur_h)
        root.maxsize(w_now, cur_h)
        root.geometry(f"{w_now}x{cur_h}+{x_now}+{cur_y}")
        if step_idx[0] < steps:
            root.after(14, _tick)
        else:
            _set_root_resize_lock(root, False, final_size=(target_w, cur_h))
    _tick()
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
        root.minsize(tw, mh)
        root.maxsize(tw, mh)
        root.geometry(f"{tw}x{mh}")
