import os
import sys
import time
import tkinter.font as tkfont

UI_SCALE_FILE = os.path.expanduser("~/.config/razer-ornata-v3x/ui_scale")
UI_SCALE_TIERS = {"Normal": 1.00, "Small": 0.82, "Very Small": 0.68}

COMPACT_TIER = "Very Small"
COMPACT_SCALE = 0.68

MAIN_BASE_WIDTH = 396
MACROS_BASE_WIDTH = 396
BASE_HEIGHT = 795

COMPACT_MAIN_WIDTH = 326
COMPACT_MACROS_WIDTH = 354
COMPACT_HEIGHT = 615

FRAME_BORDER = 2
FRAME_RELIEF = "groove"
BASE_CONTROL_HEIGHT = 24

def get_control_height(tier=None):
    factor = COMPACT_FACTORS["window_h"] if is_compact_mode(tier) else 1.00
    return max(18, int(round(BASE_CONTROL_HEIGHT * factor)))

def pack_section_control(widget, tier=None, **pack_kwargs):
    cls = widget.winfo_class()
    if cls == "Canvas":
        try:
            widget.configure(height=get_control_height(tier))
        except Exception:
            pass
    elif cls in ("Entry", "TCombobox"):
        pack_kwargs.setdefault("ipady", 1 if is_compact_mode(tier) else 2)
    pack_kwargs.setdefault("fill", "x")
    widget.pack(**pack_kwargs)

BASE_PADDING = {
    "window_x": 18,
    "window_y": 14,
    "frame_x": 10,
    "frame_y": 7,
    "frame_gap": 10,
    "button_x": 8,
    "button_y": 4,
    "control_y": 2,
}

COMPACT_FACTORS = {
    "window_w": 0.785,
    "window_h": 0.80,
    "font": 0.72,
    "padding": 0.50,
}

def get_ui_padding(tier=None):
    factor = COMPACT_FACTORS["padding"] if is_compact_mode(tier) else 1.00
    return {
        k: max(1 if k in ("frame_x", "frame_y", "frame_gap", "button_y") else 0, int(round(v * factor)))
        for k, v in BASE_PADDING.items()
    }

SINGLE_ROW_SECTIONS = (
    "Effect",
    "Built in effects",
    "Theme name",
    "Palette Name",
    "Color",
    "Generator",
    "Speed",
    "Morse Speed",
    "Mode",
    "Message",
    "Audio Mode",
)


UNIFORM_LAYOUT = {
    "outer_padx": 14,
    "outer_pady": 10,
    "frame_padx": 10,
    "frame_pady": 6,
    "frame_gap": 8,
    "single_row_height": 46,
    "control_height": 22,
}

def get_uniform_layout(tier=None):
    is_c = is_compact_mode(tier)
    f_w = COMPACT_FACTORS["window_w"] if is_c else 1.00
    f_h = COMPACT_FACTORS["window_h"] if is_c else 1.00
    f_p = COMPACT_FACTORS["padding"] if is_c else 1.00
    return {
        "outer_padx": max(8, int(round(UNIFORM_LAYOUT["outer_padx"] * f_w))),
        "outer_pady": max(6, int(round(UNIFORM_LAYOUT["outer_pady"] * f_p))),
        "frame_padx": max(6, int(round(UNIFORM_LAYOUT["frame_padx"] * f_p))),
        "frame_pady": max(4, int(round(UNIFORM_LAYOUT["frame_pady"] * f_p))),
        "frame_gap": max(5, int(round(UNIFORM_LAYOUT["frame_gap"] * f_p))),
        "single_row_height": max(34, int(round(UNIFORM_LAYOUT["single_row_height"] * f_h))),
        "control_height": max(18, int(round(UNIFORM_LAYOUT["control_height"] * f_h))),
    }

def apply_window_layout(win, tier=None):
    lay = get_uniform_layout(tier)
    sizes = get_ui_font_sizes(win, tier)
    for ch in win.winfo_children():
        if ch.winfo_class() == "Frame" and ch.winfo_manager() == "pack":
            try:
                ch.configure(padx=lay["outer_padx"], pady=lay["outer_pady"])
            except Exception:
                pass
    def _walk(w):
        cls = w.winfo_class()
        if cls == "LabelFrame":
            try:
                w.configure(
                    font=(sizes["family"], sizes["frame"]),
                    bd=FRAME_BORDER,
                    relief=FRAME_RELIEF,
                    padx=lay["frame_padx"],
                    pady=lay["frame_pady"],
                )
                if w.winfo_manager() == "pack":
                    opx = lay["outer_padx"] if w.master is win else 0
                    w.pack_configure(padx=opx, pady=(0, lay["frame_gap"]))
                if str(w.cget("text") or "") in SINGLE_ROW_SECTIONS:
                    target_h = 33 if is_compact_mode(tier) else 48
                    ctrl_h = 18 if is_compact_mode(tier) else 24
                    w.pack_propagate(False)
                    w.configure(height=target_h)
                    for inner in w.winfo_children():
                        icls = inner.winfo_class()
                        if inner.winfo_manager() == "pack":
                            inner.pack_configure(
                                expand=True,
                                pady=0,
                                ipady=(2 if icls == "TCombobox" else (1 if icls == "Entry" else 0))
                            )
                        if icls == "Canvas":
                            inner.configure(height=ctrl_h)
                        for sub in inner.winfo_children():
                            if sub.winfo_class() == "Canvas":
                                sub.configure(height=ctrl_h)
            except Exception:
                pass
        elif cls == "Frame" and getattr(w, "_is_right_checkbox", False):
            try:
                pad = CHECKBOX_STYLE["label_pad_compact"] if is_compact_mode(tier) else CHECKBOX_STYLE["label_pad_normal"]
                for ch in w.winfo_children():
                    if ch.winfo_class() == "Label":
                        ch.pack_configure(padx=(0, pad))
            except Exception:
                pass
        elif cls == "Canvas" and getattr(w, "_is_toggle_bar", False):
            try:
                w.configure(height=get_toggle_bar_height(tier))
                sb = getattr(w, "_seg_bar", None)
                if sb is not None:
                    w.after_idle(sb.draw)
            except Exception:
                pass
        for child in w.winfo_children():
            _walk(child)
    _walk(win)

def apply_even_padding(root, tier=None):
    apply_window_layout(root, tier)

def load_ui_scale_name():
    try:
        v = open(UI_SCALE_FILE, "r", encoding="utf-8").read().strip()
        if v in UI_SCALE_TIERS:
            return v
    except OSError:
        pass
    return "Normal"


def save_ui_scale_name(name):
    if name not in UI_SCALE_TIERS:
        name = "Normal"
    try:
        os.makedirs(os.path.dirname(UI_SCALE_FILE), exist_ok=True)
        with open(UI_SCALE_FILE, "w", encoding="utf-8") as f:
            f.write(name + "\n")
    except OSError:
        pass


def is_compact_mode(tier=None):
    return (tier or load_ui_scale_name()) == COMPACT_TIER


def _is_low_res_display(root):
    sw = max(800, int(root.winfo_screenwidth() or 1920))
    sh = max(600, int(root.winfo_screenheight() or 1080))
    return sw <= 1440 or sh < 960


def get_display_scale(root, tier=None):
    return 0.78 if is_compact_mode(tier) else 1.00


def _pick_ui_font_family(root):
    if sys.platform == "win32":
        return "Segoe UI"
    try:
        fams = set(tkfont.families(root))
        for cand in ("DejaVu Sans", "Liberation Sans", "Noto Sans", "Helvetica"):
            if cand in fams:
                return cand
    except Exception:
        pass
    return "TkDefaultFont"


def get_ui_font_sizes(root, tier=None):
    is_c = is_compact_mode(tier)
    low_res = _is_low_res_display(root)
    return {
        "family": _pick_ui_font_family(root),
        "body": 7 if is_c else (9 if low_res else 10),
        "frame": 7 if is_c else (9 if low_res else 10),
        "button": 6 if is_c else (8 if low_res else 10),
        "small": 6 if is_c else 8,
        "canvas": 7 if is_c else 9,
    }


def get_scaled_window_size(root, base_w=MAIN_BASE_WIDTH, base_h=BASE_HEIGHT, tier=None):
    w = MACROS_BASE_WIDTH if base_w >= 500 else MAIN_BASE_WIDTH
    h = BASE_HEIGHT
    if is_compact_mode(tier):
        return int(round(w * COMPACT_FACTORS["window_w"])), int(round(h * COMPACT_FACTORS["window_h"]))
    return w, h


def style_labelframe(frame, tier=None):
    pad = get_ui_padding(tier)
    sizes = get_ui_font_sizes(frame, tier)
    try:
        frame.configure(
            font=(sizes["family"], sizes["frame"]),
            bd=FRAME_BORDER,
            relief=FRAME_RELIEF,
            padx=pad["frame_x"],
            pady=pad["frame_y"],
        )
    except Exception:
        pass

def create_section_frame(parent, text, outer_padx=0, tier=None):
    import tkinter as tk
    lf = tk.LabelFrame(parent, text=text, bd=FRAME_BORDER, relief=FRAME_RELIEF)
    pack_section_frame(lf, outer_padx=outer_padx, tier=tier)
    return lf

def pack_section_frame(frame, outer_padx=0, tier=None):
    style_labelframe(frame, tier)
    pad = get_ui_padding(tier)
    frame._outer_padx = outer_padx
    frame.pack(fill="x", padx=outer_padx, pady=(0, pad["frame_gap"]))


def style_push_button(button, tier=None):
    pad = get_ui_padding(tier)
    sizes = get_ui_font_sizes(button, tier)
    try:
        button.configure(
            font=(sizes["family"], sizes["button"], "normal"),
            pady=pad["button_y"],
        )
    except Exception:
        pass
    button.config(
        bg="#d9d9d9",
        fg="black",
        activebackground="#4a4a4a",
        activeforeground="white",
        relief="raised",
        bd=2,
    )
    button.bind("<Enter>", lambda e: button.config(bg="#4a4a4a", fg="white", relief="sunken"))
    button.bind("<Leave>", lambda e: button.config(bg="#d9d9d9", fg="black", relief="raised"))


def _apply_uniform_white_inputs(root):
    try:
        from tkinter import ttk
        style = ttk.Style(root)
        style.configure("TCombobox", fieldbackground="white", background="white", foreground="black")
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", "white"), ("disabled", "white")],
            foreground=[("readonly", "black")],
        )
        root.option_add("*Entry.background", "white")
        root.option_add("*Entry.foreground", "black")
        root.option_add("*Entry.insertBackground", "black")
        root.option_add("*Listbox.background", "white")
        root.option_add("*Listbox.foreground", "black")
        root.option_add("*Text.background", "white")
        root.option_add("*Text.foreground", "black")
    except Exception:
        pass

    def _walk(w):
        cls = w.winfo_class()
        if cls in ("Entry", "Listbox", "Text", "Spinbox"):
            try:
                w.configure(bg="white", fg="black")
                if cls in ("Entry", "Text", "Spinbox"):
                    w.configure(insertbackground="black")
            except Exception:
                pass
        for ch in w.winfo_children():
            _walk(ch)

    _walk(root)


def _scale_widget_tree_fonts(widget, mult, fam):
    if getattr(widget.winfo_toplevel(), "_fixed_popup_fonts", False):
        return
    cls = widget.winfo_class()
    try:
        fval = str(widget.cget("font"))
        if not hasattr(widget, "_orig_font_spec"):
            if fval and fval not in ("TkDefaultFont", "TkTextFont", "TkFixedFont", "TkMenuFont", "TkCaptionFont"):
                actual = tkfont.Font(root=widget, font=fval).actual()
                widget._orig_font_spec = (
                    abs(int(actual.get("size", 10))),
                    actual.get("weight", "normal"),
                    actual.get("slant", "roman"),
                )
            else:
                widget._orig_font_spec = (10, "normal", "roman")
        osz, wt, sl = widget._orig_font_spec
        nsz = max(7, int(round(9 * mult))) if getattr(widget, "_is_warning_label", False) else (7 if mult < 0.72 else max(8, int(round(osz * mult))))
        eff_wt = "normal" if (mult < 0.72 and cls == "Button") else wt
        _new_f = (fam, nsz, eff_wt) if sl == "roman" else (fam, nsz, eff_wt, sl)
        if getattr(widget, "_last_applied_font", None) != _new_f:
            widget._last_applied_font = _new_f
            widget.configure(font=_new_f)
    except Exception:
        pass

    if cls == "LabelFrame":
        try:
            m = float(mult)
            lf_pt = max(7, min(13, int(round(10 * m))))
            _lf_state = (fam, lf_pt, max(4, int(round(10 * m))), max(2, int(round(5 * m))))
            if getattr(widget, "_last_lf_state", None) != _lf_state:
                widget._last_lf_state = _lf_state
                widget.configure(
                    font=(fam, lf_pt, "normal"),
                    bd=FRAME_BORDER,
                    relief=FRAME_RELIEF,
                    padx=_lf_state[2],
                    pady=_lf_state[3],
                )
        except Exception:
            pass
    elif cls == "Button":
        try:
            if not hasattr(widget, "_orig_btn_geom"):
                widget._orig_btn_geom = (int(widget.cget("width") or 0), int(widget.cget("padx") or 0))
            ow, opx = widget._orig_btn_geom
            b_pt = 6 if mult < 0.72 else (8 if mult < 0.85 else 10)
            b_py = 2 if mult < 0.72 else 4
            nw = max(3, int(round(ow * (0.72 if mult < 0.8 else 1.0)))) if ow > 3 else None
            npx = max(2, int(round(opx * (0.35 if mult < 0.8 else 1.0)))) if opx > 2 else None
            _b_state = (fam, b_pt, b_py, nw, npx)
            if getattr(widget, "_last_btn_state", None) != _b_state:
                widget._last_btn_state = _b_state
                widget._last_applied_font = (fam, b_pt, "normal")
                kw = {"font": (fam, b_pt, "normal"), "pady": b_py}
                if nw is not None:
                    kw["width"] = nw
                if npx is not None:
                    kw["padx"] = npx
                widget.configure(**kw)
        except Exception:
            pass
    elif cls == "Canvas":
        try:
            c_pt = 7 if mult < 0.72 else (9 if mult < 0.90 else 10)
            for iid in widget.find_all():
                if widget.type(iid) == "text":
                    widget.itemconfigure(iid, font=(fam, c_pt, "normal"))
        except Exception:
            pass

    for ch in widget.winfo_children():
        _scale_widget_tree_fonts(ch, mult, fam)


def apply_ui_scale_fonts(root, name=None):
    tier = name or load_ui_scale_name()
    is_c = is_compact_mode(tier)
    mult = COMPACT_SCALE if is_c else 1.00
    pt = 7 if is_c else 10
    pad = 1 if is_c else 2
    fam = _pick_ui_font_family(root)
    try:
        for fn in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkCaptionFont"):
            tkfont.nametofont(fn).configure(family=fam, size=pt)
        tkfont.nametofont("TkFixedFont").configure(size=pt)
        root.option_add("*Button.pady", pad)
        root.option_add("*Checkbutton.pady", pad)
        root.option_add("*Label.pady", pad)
        _scale_widget_tree_fonts(root, mult, fam)
        apply_even_padding(root, tier)
        _apply_uniform_white_inputs(root)
    except Exception:
        pass


def apply_dynamic_scale_factor(win, mult):
    win._font_scale_mult = float(mult)
    mult = max(0.54, min(1.80, float(mult)))
    pt = 7 if mult < 0.72 else max(6, int(round(10 * mult)))
    pad = 0 if mult < 0.72 else (1 if mult < 0.90 else 2)
    fam = getattr(win.winfo_toplevel(), "_cached_ui_fam", None) or _pick_ui_font_family(win)
    try:
        win.winfo_toplevel()._cached_ui_fam = fam
    except Exception:
        pass
    try:
        _rt = win.winfo_toplevel()
        if getattr(_rt, "_last_named_font", None) is None:
            _rt._last_named_font = (fam, 10)
            for fn in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkCaptionFont"):
                tkfont.nametofont(fn).configure(family=fam, size=10)
            tkfont.nametofont("TkFixedFont").configure(size=10)
        _scale_widget_tree_fonts(win, mult, fam)
        _tier_tag = COMPACT_TIER if mult < 0.72 else "Normal"
        if getattr(win, "_last_even_pad_tier", None) != _tier_tag:
            win._last_even_pad_tier = _tier_tag
            apply_even_padding(win, _tier_tag)
            _apply_uniform_white_inputs(win)

        def _rescale_widgets(w):
            cls = w.winfo_class()
            if cls == "Scale" and not getattr(w, "_fixed_popup_scale", False):
                try:
                    w.configure(length=max(160, int(round(380 * mult))))
                except Exception:
                    pass
            elif cls == "Canvas" and not getattr(w, "_is_toggle_bar", False):
                try:
                    if not hasattr(w, "_orig_cw"):
                        w._orig_cw = int(w.cget("width") or 0)
                        w._orig_ch = int(w.cget("height") or 0)
                    if w._orig_cw > 20:
                        w.configure(width=max(56, int(round(w._orig_cw * mult))))
                    if w._orig_ch > 10:
                        w.configure(height=max(18, int(round(w._orig_ch * mult))))
                    c_pt = 6 if mult < 0.85 else max(6, int(round(10 * mult)))
                    for iid in w.find_all():
                        if w.type(iid) == "text":
                            w.itemconfigure(iid, font=(fam, c_pt, "normal"))
                except Exception:
                    pass
            for ch in w.winfo_children():
                _rescale_widgets(ch)

        _rescale_widgets(win)
        _wl_tier = COMPACT_TIER if mult < 0.72 else "Normal"
        if getattr(win, "_last_window_layout_tier", None) != _wl_tier:
            win._last_window_layout_tier = _wl_tier
            apply_window_layout(win, _wl_tier)
    except Exception:
        pass


from ornata_gui_window_manager import (
    BASE_HEIGHT,
    COMPACT_FACTORS,
    COMPACT_SCALE,
    COMPACT_TIER,
    MACROS_BASE_WIDTH,
    MAIN_BASE_WIDTH,
    attach_dockable_window,
    bind_proportional_resize,
    setup_uniform_window,
)

def _style_and_scale_popup_editor(editor):
    is_c = is_compact_mode()
    root_w = editor.winfo_toplevel()
    while getattr(root_w, "master", None) is not None:
        root_w = root_w.master
    mult = COMPACT_SCALE if is_c else float(getattr(root_w, "_normal_scale_mult", 1.0))
    t_comp = max(0.0, min(1.0, (1.0 - mult) / 0.20))
    font_mult = COMPACT_SCALE if is_c else ((1.0 - (1.0 - COMPACT_FACTORS["font"]) * t_comp) if mult < 1.0 else mult)
    sizes = get_ui_font_sizes(editor)
    fam = getattr(root_w, "_cached_ui_fam", None) or sizes["family"]
    body_pt = max(7, int(round(sizes["body"] * (mult if mult < 1.0 else font_mult))))
    btn_py = 0 if mult < 0.92 else (1 if mult < 1.0 else max(2, int(round(4 * mult))))
    btn_px = max(4, int(round(10 * mult)))

    def _walk(w):
        cls = w.winfo_class()
        if cls == "Button":
            is_swatch = (str(w.cget("text") or "").strip() == "")
            if is_swatch:
                w.configure(width=max(4, int(round(6 * mult))), pady=(0 if mult < 1.0 else max(1, int(round(2 * mult)))))
            else:
                style_push_button(w)
                w.configure(font=(fam, body_pt, "normal"), pady=btn_py, padx=btn_px)
                if str(w.cget("text")) == "Remove" and w.winfo_manager() == "pack":
                    w.configure(width=max(7, int(round(10 * mult))), padx=max(3, int(round(5 * mult))))
                    w.pack_configure(side="right", padx=(4, 0))
        elif cls == "Scale":
            try:
                w._fixed_popup_scale = True
                w.configure(length=max(160, int(round((MAIN_BASE_WIDTH - 76) * mult))))
                w.pack_configure(fill="x", expand=True, padx=0)
            except Exception:
                pass
        elif cls == "Entry":
            try:
                w.configure(font=(fam, body_pt))
                if not hasattr(w, "_orig_ew"):
                    w._orig_ew = int(w.cget("width") or 0)
                if w._orig_ew > 12:
                    w.configure(width=max(14, int(round(w._orig_ew * mult))))
            except Exception:
                pass
        elif cls == "Checkbutton":
            try:
                w.configure(padx=0, font=(fam, body_pt))
            except Exception:
                pass
        elif cls == "LabelFrame":
            style_labelframe(w)
            try:
                w.configure(
                    font=(fam, body_pt, "normal"),
                    padx=max(4, int(round(10 * mult))),
                    pady=max(2, int(round(5 * mult))),
                )
                w.pack_configure(pady=(0, (2 if mult < 1.0 else max(4, int(round(8 * mult))))))
            except Exception:
                pass
        elif cls == "Label":
            try:
                wl = int(w.cget("wraplength") or 0)
                if wl > 180:
                    w.configure(wraplength=max(180, int(round((MAIN_BASE_WIDTH - 44) * mult))), font=(fam, max(7, int(round(9 * font_mult)))))
                else:
                    w.configure(font=(fam, body_pt))
            except Exception:
                pass
        elif cls == "Canvas":
            try:
                sb = getattr(w, "_seg_bar", None)
                if sb is not None and callable(getattr(sb, "draw", None)):
                    w.configure(height=max(20, int(round(28 * mult))))
                    sb.draw()
            except Exception:
                pass
        for ch in w.winfo_children():
            _walk(ch)

    out_p = max(5, int(round((8 if mult < 1.0 else 14) * mult)))
    gap_p = max(2, int(round((4 if mult < 1.0 else 8) * mult)))
    for ch in editor.winfo_children():
        if ch.winfo_class() == "Frame":
            ch.configure(padx=out_p, pady=out_p)
            ch.pack_configure(padx=0, pady=0, fill="both", expand=True)
            for sub in ch.winfo_children():
                if sub.winfo_manager() == "pack" and sub.winfo_class() in ("LabelFrame", "Frame"):
                    try:
                        sub.pack_configure(fill="x", pady=(0, gap_p))
                    except Exception:
                        pass
                if sub.winfo_class() == "Frame":
                    for btn in sub.winfo_children():
                        if btn.winfo_class() == "Button" and str(btn.cget("text") or "").strip():
                            try:
                                btn.configure(width=0, font=(fam, body_pt, "normal"), padx=btn_px, pady=btn_py)
                            except Exception:
                                pass

    _walk(editor)
    editor._fixed_popup_fonts = True

    try:
        editor.update_idletasks()
        root_win = editor.winfo_toplevel()
        while getattr(root_win, "master", None) is not None:
            root_win = root_win.master
        pw = root_win.winfo_width() if root_win is not None else 0
        w = MAIN_BASE_WIDTH if pw <= 120 else pw
        def _fix_wraps(node):
            for ch in node.winfo_children():
                if ch.winfo_class() == "Label":
                    try:
                        if int(ch.cget("wraplength") or 0) > 0:
                            ch.configure(wraplength=max(180, w - 44))
                    except Exception:
                        pass
                elif ch.winfo_class() == "Scale":
                    try:
                        ch.configure(length=max(180, w - 76))
                    except Exception:
                        pass
                _fix_wraps(ch)
        _fix_wraps(editor)
        editor.update_idletasks()
        rh = root_win.winfo_height() if root_win is not None else 0
        h = max(120, editor.winfo_reqheight() + (8 if mult < 1.0 else 16))
        if rh > 200 and h > rh:
            h = rh
        top_master = editor.master.winfo_toplevel() if editor.master is not None else root_win
        px = top_master.winfo_x() if top_master is not None else 100
        py = top_master.winfo_y() if top_master is not None else 80
        editor.minsize(w, h)
        editor.maxsize(w, h)
        editor.geometry(f"{w}x{h}+{px}+{py}")
        editor.resizable(False, False)
    except Exception:
        pass


PHOTOSENSITIVITY_WARNING = "WARNING: Rapid flashes may trigger seizures in people with photosensitive epilepsy."

def create_warning_label(parent, text=PHOTOSENSITIVITY_WARNING, wraplength=330, **pack_kwargs):
    import tkinter as tk
    sizes = get_ui_font_sizes(parent)
    lbl = tk.Label(
        parent,
        text=text,
        fg="#b45309",
        wraplength=wraplength,
        justify="left",
        font=(sizes["family"], max(7, int(round(9 * (COMPACT_SCALE if is_compact_mode() else float(getattr(parent.winfo_toplevel(), "_normal_scale_mult", 1.0))))))),
    )
    lbl._is_warning_label = True
    if pack_kwargs:
        lbl.pack(**pack_kwargs)
    return lbl

def create_action_button(parent, text, command, state="normal", width=None, padx=None):
    import tkinter as tk
    btn = tk.Button(parent, text=text, command=command, state=state)
    style_push_button(btn)
    if width is not None:
        btn.configure(width=width)
    if padx is not None:
        btn.configure(padx=padx)
    return btn


def create_dialog_buttons(parent, on_save, on_cancel, on_apply=None, save_text="Save", cancel_text="Cancel", apply_text="Apply"):
    import tkinter as tk
    is_c = is_compact_mode()
    bar = tk.Frame(parent)
    bar.pack(fill="x", pady=(6 if is_c else 10, 0))
    buttons = {}
    items = []
    if on_apply is not None:
        items.append(("apply", apply_text, on_apply))
    items.append(("save", save_text, on_save))
    items.append(("cancel", cancel_text, on_cancel))
    for idx, (key, label, cmd) in enumerate(items):
        btn = create_action_button(bar, label, cmd)
        left_pad = 0 if idx == 0 else (3 if is_c else 5)
        right_pad = 0 if idx == len(items) - 1 else (3 if is_c else 5)
        btn.pack(side="left", expand=True, fill="x", padx=(left_pad, right_pad))
        buttons[key] = btn
    return bar, buttons

TOGGLE_BAR_STYLE = {
    "height_normal": 24,
    "height_compact": 18,
    "font_normal": 9,
    "font_compact": 7,
    "bg": "#d9d9d9",
    "active_bg": "#4a4a4a",
}

def get_toggle_bar_height(tier=None):
    return TOGGLE_BAR_STYLE["height_compact"] if is_compact_mode(tier) else TOGGLE_BAR_STYLE["height_normal"]

def get_toggle_bar_font(widget=None, tier=None):
    fam = _pick_ui_font_family(widget) if widget is not None else "DejaVu Sans"
    if is_compact_mode(tier):
        sz = TOGGLE_BAR_STYLE["font_compact"]
    else:
        mult = 1.0
        if widget is not None:
            try:
                mult = float(getattr(widget.winfo_toplevel(), "_font_scale_mult", 1.0))
            except Exception:
                mult = 1.0
        sz = 6 if mult < 0.85 else max(6, int(round(TOGGLE_BAR_STYLE["font_normal"] * mult)))
    return (fam, sz)

def create_toggle_bar(parent, tier=None):
    import tkinter as tk
    cv = tk.Canvas(
        parent,
        height=get_toggle_bar_height(tier),
        highlightthickness=0,
        bd=0,
    )
    cv._is_toggle_bar = True
    cv.pack(fill="x", expand=True)
    return cv

class SegmentedBar:
    def __init__(self, parent, options, variable=None, value=None, command=None):
        self.options = tuple(options)
        self.variable = variable
        self.value = variable.get() if variable is not None else value
        self.command = command
        self.canvas = create_toggle_bar(parent)
        self.canvas._seg_bar = self
        if self.variable is not None:
            self.variable.trace_add("write", self._on_var)
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Configure>", lambda e: self.draw())
        self.canvas.after(1, self.draw)

    def _on_var(self, *_args):
        self.value = self.variable.get()
        self.draw()

    def set_options(self, options):
        self.options = tuple(options)
        self.draw()

    def draw(self):
        c = self.canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w <= 1 or h <= 1 or not self.options:
            return
        seg_w = w / len(self.options)
        c.create_rectangle(0, 0, w, h, outline="", fill=TOGGLE_BAR_STYLE["bg"])
        sel = self.options.index(self.value) if self.value in self.options else -1
        if sel >= 0:
            c.create_rectangle(
                sel * seg_w, 0, (sel + 1) * seg_w, h,
                outline="", fill=TOGGLE_BAR_STYLE["active_bg"]
            )
        fam, base_sz = get_toggle_bar_font(c)
        longest = max((str(x) for x in self.options), key=len, default="")
        sz = base_sz
        _fcache = getattr(c.winfo_toplevel(), "_seg_font_cache", None)
        if _fcache is None:
            _fcache = {}
            c.winfo_toplevel()._seg_font_cache = _fcache
        while sz > 6:
            fobj = _fcache.get((fam, sz))
            if fobj is None:
                fobj = tkfont.Font(family=fam, size=sz)
                _fcache[(fam, sz)] = fobj
            if fobj.measure(longest) <= (seg_w - 6):
                break
            sz -= 1
        for idx, label in enumerate(self.options):
            c.create_text(
                idx * seg_w + seg_w / 2,
                h / 2,
                text=label,
                font=(fam, sz),
                fill=("white" if idx == sel else "black")
            )

    def _on_click(self, event):
        w = self.canvas.winfo_width()
        if w <= 1 or not self.options:
            return
        idx = max(0, min(len(self.options) - 1, int(event.x / (w / len(self.options)))))
        val = self.options[idx]
        self.value = val
        if self.variable is not None:
            self.variable.set(val)
        self.draw()
        if self.command is not None:
            self.command(val)

def create_segmented_section(parent, title, options, variable=None, value=None, command=None, outer_padx=0):
    frame = create_section_frame(parent, title, outer_padx=outer_padx)
    bar = SegmentedBar(frame, options, variable=variable, value=value, command=command)
    return frame, bar

CHECKBOX_STYLE = {
    "label_pad_normal": 6,
    "label_pad_compact": 4,
}

def create_right_checkbox(parent, text, variable, command=None, tier=None, info_sections=None, info_title=None):
    import tkinter as tk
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

def populate_button_row(row, specs):
    gap = 2 if is_compact_mode() else 4
    btns = {}
    for idx, item in enumerate(specs):
        key, label = item[0], item[1]
        cmd = item[2] if len(item) > 2 else None
        state = item[3] if len(item) > 3 else "normal"
        btn = create_action_button(row, label, cmd, state=state)
        lp = 0 if idx == 0 else gap
        rp = 0 if idx == len(specs) - 1 else gap
        btn.pack(side="left", expand=True, fill="x", padx=(lp, rp))
        btns[key] = btn
    return btns

def create_button_row(parent, specs, pady=(4, 0)):
    import tkinter as tk
    row = tk.Frame(parent)
    row.pack(fill="x", pady=pady)
    return row, populate_button_row(row, specs)

def apply_main_window_layout(root, mult):
    m = max(0.54, min(1.80, float(mult)))
    t_comp = max(0.0, min(1.0, (1.0 - m) / 0.20))
    font_mult = (1.0 - (1.0 - COMPACT_FACTORS["font"]) * t_comp) if m < 1.0 else m
    if not getattr(root, "_skip_dup_dyn_scale", False):
        apply_dynamic_scale_factor(root, font_mult)

    fam = getattr(root, "_cached_ui_fam", None) or _pick_ui_font_family(root)
    widgets = getattr(root, "_layout_refs", {})
    if not widgets:
        return

    title = widgets.get("title")
    if title is not None:
        title.configure(font=(fam, max(12, int(round(22 * m))), "bold"))
        title.pack_configure(pady=(max(3, int(round((6 if m < 1.0 else 12) * m))), max(3, int(round((5 if m < 1.0 else 10) * m)))))

    color_entry = widgets.get("color_entry")
    if color_entry is not None:
        color_entry.configure(width=min(15, max(8, int(round(14 * m)))))
    set_color_button = widgets.get("set_color_button")
    if set_color_button is not None:
        set_color_button.configure(width=min(9, max(6, int(round(9 * m)))), padx=max(4, int(round(8 * m))))
    choose_color_button = widgets.get("choose_color_button")
    if choose_color_button is not None:
        choose_color_button.configure(width=min(7, max(5, int(round(7 * m)))), padx=max(4, int(round(8 * m))))

    size_bar = widgets.get("size_bar")
    if size_bar is not None:
        size_bar.canvas.configure(height=max(20, int(round(24 * m))))
        size_bar.draw()
    lock_tip_pair = widgets.get("lock_tip_pair")
    if lock_tip_pair is not None:
        chk_pad = max(1, int(round(2 * m)))
        first_chk = True
        for ch in lock_tip_pair.winfo_children():
            if getattr(ch, "_ui_role", None) == "setup_checkbox" or getattr(ch, "_is_right_checkbox", False):
                ch.pack_configure(pady=(max(4, int(round(8 * m))) if first_chk else chk_pad, chk_pad))
                first_chk = False

    btn_font = (fam, max(8, int(round(10 * (m if m >= 1.0 else (0.85 + 0.15 * ((m - 0.85) / 0.15)))))), "normal")
    b_gap = max(2, int(round(4 * m)))
    for idx, key in enumerate(("custom_effects_button", "macros_button", "exit_button")):
        btn = widgets.get(key)
        if btn is not None:
            btn.configure(width=0, font=btn_font, padx=max(4, int(round(10 * m))), pady=(2 if m < 1.0 else max(2, int(round(4 * m)))))
            btn.grid_configure(padx=(0, b_gap) if idx == 0 else (b_gap if idx == 1 else (b_gap, 0)))

    out_p = max(6, int(round(UNIFORM_LAYOUT["outer_padx"] * m)))
    gap_p = max(2, int(round((3 if m < 1.0 else 6) * m)))
    for key in ("color_frame", "brightness_frame", "effect_frame", "control_frame"):
        frm = widgets.get(key)
        if frm is not None:
            frm.pack_configure(padx=out_p, pady=(0, gap_p))

    status_row = widgets.get("status_row")
    if status_row is not None:
        status_row.pack_configure(padx=out_p, pady=(0, (1 if m < 1.0 else max(2, int(round(4 * m))))))

    status_container = widgets.get("status_container")
    if status_container is not None:
        status_container.pack_configure(padx=out_p, pady=(0, gap_p), fill="x", expand=False)

    status_body = widgets.get("status_body")
    macro_pair = widgets.get("macro_pair")
    if status_body is not None:
        for sr in status_body.winfo_children():
            if not sr.winfo_ismapped():
                continue
            try:
                sr.pack_configure(pady=(0, (2 if m < 1.0 else max(4, int(round(6 * m))))) if sr is macro_pair else (0 if m < 1.0 else 1))
            except Exception:
                pass
        status_body.pack_configure(padx=max(4, int(round(8 * m))), pady=(1 if m < 1.0 else max(2, int(round(4 * m)))))

    bottom_frame = widgets.get("bottom_frame")
    if bottom_frame is not None:
        bottom_frame.pack_configure(padx=out_p, pady=((1 if m < 1.0 else max(2, int(round(4 * m)))), (4 if m < 1.0 else max(8, int(round(12 * m))))))

def show_uniform_info_popup(parent_win, title, sections):
    import os, sys
    import tkinter as tk
    root_w = parent_win.winfo_toplevel()
    dlg = tk.Toplevel(root_w)
    dlg.title(title)
    dlg.transient(root_w)
    dlg.resizable(False, False)
    dlg.grab_set()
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
    w_target = max(300, root_w.winfo_width() - 56)
    for idx, (sec_title, sec_body) in enumerate(sections):
        sec = create_section_frame(body, sec_title)
        sec.pack(fill="x", pady=(0, 10 if idx == len(sections) - 1 else 8))
        tk.Label(sec, text=sec_body, justify="left", anchor="w", wraplength=w_target).pack(fill="x", pady=2)
    ok_btn = tk.Button(body, text="OK", width=10, padx=12, pady=4, command=dlg.destroy)
    style_push_button(ok_btn)
    ok_btn.pack(anchor="center")
    def _sync_popup_pos(_ev=None):
        if not dlg.winfo_exists() or not root_w.winfo_exists():
            return
        rw = root_w.winfo_width()
        rx = root_w.winfo_x()
        ry = root_w.winfo_rooty() + max(20, (root_w.winfo_height() - dlg.winfo_reqheight()) // 2)
        dlg.geometry(f"{rw}x{dlg.winfo_reqheight()}+{rx}+{ry}")

    dlg.update_idletasks()
    _sync_popup_pos()
    _bind_id = root_w.bind("<Configure>", _sync_popup_pos, add="+")
    def _close_popup():
        try:
            root_w.unbind("<Configure>", _bind_id)
        except Exception:
            pass
        if dlg.winfo_exists():
            dlg.destroy()
    ok_btn.configure(command=_close_popup)
    dlg.protocol("WM_DELETE_WINDOW", _close_popup)

def attach_info_link(row_frame, parent_win, topic_label, popup_title, sections):
    import tkinter as tk
    info_lbl = tk.Label(row_frame, text="(?)", fg="#1a66cc", cursor="hand2")
    info_lbl._status_label = f"Viewed: {topic_label}"
    info_lbl.pack(side="left", padx=(0, 4))
    info_lbl.bind("<Button-1>", lambda _e: show_uniform_info_popup(parent_win, popup_title, sections))
    return info_lbl
