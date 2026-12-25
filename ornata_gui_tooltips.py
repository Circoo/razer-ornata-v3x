#!/usr/bin/env python3
"""Centralized inline (?) tooltip/guide widgets, uniform info popups, and guide catalog."""

import os
import sys
import tkinter as tk

GUIDES = {}


def get_guide(key):
    return GUIDES[key]


def show_uniform_info_popup(parent_win, title, sections):
    from ornata_gui_theme import create_section_frame, style_push_button
    root_w = parent_win.winfo_toplevel()
    dlg = tk.Toplevel(root_w)
    dlg.withdraw()
    dlg.title(title)
    dlg.transient(root_w)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ico_p = os.path.join(base_dir, "ornata.ico")
    png_p = os.path.join(base_dir, "ornata.png")
    try:
        if sys.platform == "win32" and os.path.isfile(ico_p):
            dlg.iconbitmap(ico_p)
        elif os.path.isfile(png_p):
            img = tk.PhotoImage(file=png_p)
            dlg._icon_ref = img
            dlg.iconphoto(False, img)
    except Exception:
        pass
    body = tk.Frame(dlg, padx=14, pady=12)
    body.pack(fill="both", expand=True)
    w_target = max(320, root_w.winfo_width() - 40)
    for idx, (sec_title, sec_body) in enumerate(sections):
        sec = create_section_frame(body, sec_title)
        sec.configure(padx=10, pady=6)
        sec.pack(fill="x", pady=(0, 10 if idx == len(sections) - 1 else 8))
        tk.Label(sec, text=sec_body, justify="left", anchor="w", wraplength=max(280, w_target - 28)).pack(fill="x", pady=2)
    ok_btn = tk.Button(body, text="OK", width=10, padx=12, pady=4)
    style_push_button(ok_btn)
    ok_btn.pack(anchor="center", pady=(4, 0))

    dlg.update_idletasks()
    pop_w = max(w_target + 28, body.winfo_reqwidth(), 340)
    pop_h = max(body.winfo_reqheight(), 160)

    def _sync_pos(_ev=None):
        if not dlg.winfo_exists() or not root_w.winfo_exists():
            return
        rx = root_w.winfo_x() + max(0, (root_w.winfo_width() - pop_w) // 2)
        ry = root_w.winfo_rooty() + max(20, (root_w.winfo_height() - pop_h) // 2)
        dlg.geometry(f"{pop_w}x{pop_h}+{rx}+{ry}")

    if sys.platform == "win32":
        dlg.resizable(False, False)
    _sync_pos()
    dlg.update_idletasks()
    dlg.deiconify()
    dlg.grab_set()
    bind_id = root_w.bind("<Configure>", _sync_pos, add="+")

    def _close():
        try:
            root_w.unbind("<Configure>", bind_id)
        except Exception:
            pass
        if dlg.winfo_exists():
            dlg.destroy()

    ok_btn.configure(command=_close)
    dlg.protocol("WM_DELETE_WINDOW", _close)


def attach_info_link(row_frame, parent_win, topic_label, popup_title=None, sections=None, guide_key=None):
    if guide_key and (popup_title is None or sections is None):
        popup_title, sections = get_guide(guide_key)
    info_lbl = tk.Label(row_frame, text="(?)", fg="#1a66cc", cursor="hand2")
    info_lbl._status_label = f"Viewed: {topic_label}"
    info_lbl.pack(side="left", padx=(0, 4))
    info_lbl.bind("<Button-1>", lambda _e: show_uniform_info_popup(parent_win, popup_title, sections))
    return info_lbl


def attach_section_guide(section_frame, parent_win, topic_label, popup_title=None, sections=None, guide_key=None, guide_text=None):
    if guide_key and (popup_title is None or sections is None):
        popup_title, sections = get_guide(guide_key)
    existing = getattr(section_frame, "_guide_hdr", None)
    if existing is not None and existing.winfo_exists():
        section_frame.configure(labelwidget=existing)
        return getattr(section_frame, "_guide_lbl", None)
    base_title = str(section_frame.cget("text") or topic_label).strip()
    hdr = tk.Frame(section_frame.master, bd=0, highlightthickness=0)
    hdr._is_labelwidget = True
    tk.Label(hdr, text=base_title, bd=0, padx=0, pady=0).pack(side="left")
    info_lbl = tk.Label(hdr, text="(?)", fg="#1a66cc", cursor="hand2", bd=0, padx=0, pady=0)
    info_lbl._status_label = f"Viewed: {topic_label}"
    info_lbl.pack(side="left", padx=(3, 0))
    info_lbl.bind("<Button-1>", lambda _e: show_uniform_info_popup(parent_win, popup_title, sections))
    section_frame._guide_hdr = hdr
    section_frame._guide_lbl = info_lbl
    section_frame.configure(text="", labelwidget=hdr)
    return info_lbl

GUIDES.update({
    "slide_drawers": (
        "Slide-Out Drawers & Main Controls",
        [
            ("Left & Right Slide-Out Drawers", "- Custom Effects...: Toggles the Custom Effects drawer smoothly to the left of the main panel (press again to slide it closed).\n- Macros...: Toggles the Macro Recorder & Editor drawer smoothly to the right of the main panel (press again to slide it closed)."),
            ("Protected Presets & Inline Editors", "- Built-in color, palette, and WoW theme presets appear in muted grey (#666666) and are protected from accidental deletion or overwrite.\n- Editing a built-in preset displays Create Custom to clone an unlocked copy and open it immediately for editing."),
        ],
    ),
})
