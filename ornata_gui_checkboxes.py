#!/usr/bin/env python3
"""Dedicated unified checkbox builders for Razer Ornata V3 X GUI."""

import tkinter as tk

CHECKBOX_STYLE = {
    "label_pad_normal": 6,
    "label_pad_compact": 4,
}


def create_right_checkbox(parent, text, variable, command=None, tier=None, info_sections=None, info_title=None):
    """Create a uniform right-aligned checkbox row: [Label] [(?)] [Box]."""
    from ornata_gui_theme import is_compact_mode, show_uniform_info_popup
    is_c = is_compact_mode(tier)
    pad = CHECKBOX_STYLE["label_pad_compact"] if is_c else CHECKBOX_STYLE["label_pad_normal"]
    row = tk.Frame(parent)
    row._is_right_checkbox = True
    lbl = tk.Label(row, text=text, anchor="e")
    lbl.pack(side="left", padx=(0, 4 if info_sections else pad))
    if info_sections:
        info_lbl = tk.Label(row, text="(?)", fg="#1a66cc", cursor="hand2")
        info_lbl._status_label = f"Viewed: {text}"
        info_lbl.pack(side="left", padx=(0, pad))
        info_lbl.bind("<Button-1>", lambda _e, t=(info_title or text), s=info_sections: show_uniform_info_popup(row, t, s))
    chk = tk.Checkbutton(row, variable=variable, command=command, bd=0, highlightthickness=0, padx=0, pady=0)
    chk.pack(side="right")
    lbl.bind("<Button-1>", lambda _e: chk.invoke())
    return row, chk, lbl


def create_inline_checkbox(parent, text, variable, command=None, tier=None):
    """Create a uniform inline checkbox row: [Label] [Box] for compact horizontal header bars."""
    from ornata_gui_theme import is_compact_mode
    is_c = is_compact_mode(tier)
    pad = CHECKBOX_STYLE["label_pad_compact"] if is_c else CHECKBOX_STYLE["label_pad_normal"]
    row = tk.Frame(parent)
    row._is_right_checkbox = True
    lbl = tk.Label(row, text=text, anchor="w")
    lbl.pack(side="left", padx=(0, pad))
    chk = tk.Checkbutton(row, variable=variable, command=command, bd=0, highlightthickness=0, padx=0, pady=0)
    chk.pack(side="left")
    lbl.bind("<Button-1>", lambda _e: chk.invoke())
    return row, chk, lbl
