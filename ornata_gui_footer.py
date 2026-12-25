#!/usr/bin/env python3
"""Dedicated unified window footer builder and scaler (Divider -> Action Buttons -> Status Row)."""

import tkinter as tk


def create_window_footer(parent, button_specs, status_row=None, padx=0, tier=None):
    """Create and pin a uniform footer at the bottom of any window or host frame."""
    from ornata_gui_theme import create_button_row, is_compact_mode
    is_c = is_compact_mode(tier)
    bot_pad = 6 if is_c else 14
    if status_row is None:
        status_row = tk.Frame(parent)
    status_row.pack(side="bottom", fill="x", padx=padx, pady=(2, bot_pad))

    btn_row, btns = create_button_row(parent, button_specs, pady=(0, 0))
    btn_row.pack_configure(side="bottom", fill="x", padx=padx, pady=(4, 4))

    sep = tk.Frame(parent, height=2, bd=1, relief="sunken", bg="#b8b8b8")
    sep.pack_propagate(False)
    sep.pack(side="bottom", fill="x", padx=padx, pady=(6, 4))

    info = {
        "sep": sep,
        "btn_row": btn_row,
        "btns": btns,
        "status_row": status_row,
        "has_outer_padx": bool(padx),
    }
    parent._unified_footer = info
    return sep, btn_row, btns, status_row


def apply_footer_layout(parent, mult=1.0):
    """Apply identical scaled padding and button height to any window with a unified footer."""
    info = getattr(parent, "_unified_footer", None)
    if not info:
        return
    from ornata_gui_theme import UNIFORM_LAYOUT, get_ui_font_sizes, is_compact_mode
    is_c = is_compact_mode()
    rw = parent.winfo_toplevel()
    while getattr(rw, "master", None) is not None:
        rw = rw.master
    m = 0.72 if is_c else float(getattr(rw, "_normal_scale_mult", mult))
    sizes = get_ui_font_sizes(parent)
    fam = sizes["family"]
    btn_pt = max(8, int(round(10 * (m if m >= 1.0 else (0.85 + 0.15 * ((m - 0.85) / 0.15))))))
    btn_font = (fam, btn_pt, "normal")
    btn_px = max(4, int(round(8 * m)))
    btn_py = max(1, int(round(3 * m)))
    b_gap = max(2, int(round(4 * m)))
    pad_x = max(6, int(round(UNIFORM_LAYOUT["outer_padx"] * m))) if info["has_outer_padx"] else 0
    bot_pad = max(6, int(round(14 * m)))

    sep = info["sep"]
    btn_row = info["btn_row"]
    btns = list(info["btns"].values())
    status_row = info["status_row"]

    if status_row.winfo_exists():
        status_row.pack_configure(padx=pad_x, pady=(2, bot_pad))
    if btn_row.winfo_exists():
        btn_row.pack_configure(padx=pad_x, pady=(4, 4))
    if sep.winfo_exists():
        sep.pack_configure(padx=pad_x, pady=(6, 4))
    for idx, btn in enumerate(btns):
        if btn.winfo_exists():
            lp = 0 if idx == 0 else b_gap
            rp = 0 if idx == len(btns) - 1 else b_gap
            btn.configure(width=1, font=btn_font, padx=btn_px, pady=btn_py)
            btn.pack_configure(side="left", expand=True, fill="x", padx=(lp, rp))
