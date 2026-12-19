import os
import sys
import time
import tkinter.font as tkfont

UI_SCALE_FILE = os.path.expanduser("~/.config/razer-ornata-v3x/ui_scale")
UI_SCALE_TIERS = {"Normal": 1.00, "Small": 0.82, "Very Small": 0.68}

COMPACT_TIER = "Very Small"
COMPACT_SCALE = 0.68

MAIN_BASE_WIDTH = 415
MACROS_BASE_WIDTH = 415
BASE_HEIGHT = 755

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
        nsz = 7 if mult < 0.72 else max(8, int(round(osz * mult)))
        eff_wt = "normal" if (mult < 0.72 and cls == "Button") else wt
        widget.configure(font=(fam, nsz, eff_wt) if sl == "roman" else (fam, nsz, eff_wt, sl))
    except Exception:
        pass

    if cls == "LabelFrame":
        try:
            is_c = mult < 0.72
            widget.configure(
                bd=FRAME_BORDER,
                relief=FRAME_RELIEF,
                padx=(6 if is_c else 10),
                pady=(2 if is_c else 5),
            )
        except Exception:
            pass
    elif cls == "Button":
        try:
            if not hasattr(widget, "_orig_btn_geom"):
                widget._orig_btn_geom = (int(widget.cget("width") or 0), int(widget.cget("padx") or 0))
            ow, opx = widget._orig_btn_geom
            if ow > 3:
                widget.configure(width=max(3, int(round(ow * (0.72 if mult < 0.8 else 1.0)))))
            if opx > 2:
                widget.configure(padx=max(2, int(round(opx * (0.35 if mult < 0.8 else 1.0)))))
            b_pt = 6 if mult < 0.72 else (8 if mult < 0.85 else 10)
            widget.configure(font=(fam, b_pt, "normal"), pady=(2 if mult < 0.72 else 4))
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
    mult = max(0.54, min(1.80, float(mult)))
    pt = 7 if mult < 0.72 else max(7, int(round(10 * mult)))
    pad = 0 if mult < 0.72 else (1 if mult < 0.90 else 2)
    fam = _pick_ui_font_family(win)
    try:
        for fn in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkCaptionFont"):
            tkfont.nametofont(fn).configure(family=fam, size=pt)
        tkfont.nametofont("TkFixedFont").configure(size=pt)
        win.option_add("*Button.pady", pad)
        win.option_add("*Checkbutton.pady", pad)
        win.option_add("*Label.pady", pad)
        _scale_widget_tree_fonts(win, mult, fam)
        apply_even_padding(win, COMPACT_TIER if mult < 0.72 else "Normal")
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
                    c_pt = max(7, int(round(10 * mult)))
                    for iid in w.find_all():
                        if w.type(iid) == "text":
                            w.itemconfigure(iid, font=(fam, c_pt, "normal"))
                except Exception:
                    pass
            for ch in w.winfo_children():
                _rescale_widgets(ch)

        _rescale_widgets(win)
        apply_window_layout(win, COMPACT_TIER if mult < 0.72 else "Normal")
    except Exception:
        pass


def bind_proportional_resize(win, base_w=MAIN_BASE_WIDTH, base_h=BASE_HEIGHT):
    win.resizable(True, True)
    win.minsize(base_w, base_h)
    win.maxsize(int(base_w * 1.35), int(base_h * 1.35))
    state = {"job": None, "last": (base_w, base_h), "syncing": False}

    def _root_win():
        return win if win.master is None else win.master

    def _do_scale():
        state["job"] = None
        if state["syncing"] or not win.winfo_exists() or is_compact_mode():
            return
        w, h = win.winfo_width(), win.winfo_height()
        if w < base_w or h < base_h or (w, h) == state["last"]:
            return
        lw, lh = state["last"]
        dw = abs(w - lw) / float(base_w)
        dh = abs(h - lh) / float(base_h)
        if dw < 0.01 and dh < 0.01:
            return
        mult = (w / float(base_w)) if dw >= dh else (h / float(base_h))
        mult = max(1.00, min(1.35, mult))
        root_w = _root_win()
        root_w._normal_scale_mult = mult
        all_wins = [root_w] + [c for c in getattr(root_w, "_docked_children", []) if c.winfo_exists()]
        for target in all_wins:
            t_bw = MACROS_BASE_WIDTH if "Macros" in target.title() else MAIN_BASE_WIDTH
            tw = int(round(t_bw * mult))
            th = int(round(BASE_HEIGHT * mult))
            st = getattr(target, "_prop_resize_state", None)
            dst = getattr(target, "_dock_state", None)
            if st is not None:
                st["syncing"] = True
                st["last"] = (tw, th)
            if dst is not None:
                dst["syncing"] = True
                dst["sync_until"] = time.monotonic() + 0.4
            if abs(target.winfo_width() - tw) > 2 or abs(target.winfo_height() - th) > 2:
                target.geometry(f"{tw}x{th}")
            apply_dynamic_scale_factor(target, mult)
            if st is not None:
                target.after(250, lambda s=st: s.update({"syncing": False}))
            if dst is not None:
                target.after(250, lambda d=dst: d.update({"syncing": False}))
        if callable(getattr(root_w, "_dock_reflow", None)):
            root_w.after(80, root_w._dock_reflow)

    win._prop_resize_state = state

    def _on_cfg(event):
        root_w = _root_win()
        if event.widget is not win or state["syncing"] or getattr(root_w, "_reflowing", False) or is_compact_mode():
            return
        if state["job"] is not None:
            try:
                win.after_cancel(state["job"])
            except Exception:
                pass
        state["job"] = win.after(260, _do_scale)

    win.bind("<Configure>", _on_cfg, add="+")


def _style_and_scale_popup_editor(editor):
    is_c = is_compact_mode()
    mult = COMPACT_SCALE if is_c else 1.00
    sizes = get_ui_font_sizes(editor)
    fam = sizes["family"]
    body_pt = sizes["body"]
    small_pt = sizes["small"]

    def _walk(w):
        cls = w.winfo_class()
        if cls == "Button":
            is_swatch = (str(w.cget("text") or "").strip() == "")
            if is_swatch:
                w.configure(width=5 if is_c else 6)
            else:
                style_push_button(w)
                if str(w.cget("text")) == "Remove":
                    w.configure(width=9 if is_c else 10, padx=5)
                    w.pack_configure(side="right", padx=(4, 0))
        elif cls == "Scale":
            try:
                w._fixed_popup_scale = True
                w.configure(length=(300 if is_c else 430))
                w.pack_configure(fill="x", expand=True, padx=0)
            except Exception:
                pass
        elif cls == "Entry":
            try:
                w.configure(font=(fam, body_pt))
                if is_c and int(w.cget("width") or 0) > 22:
                    w.configure(width=22)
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
                w.pack_configure(pady=(0, 4 if is_c else 8))
            except Exception:
                pass
        elif cls == "Label":
            try:
                wl = int(w.cget("wraplength") or 0)
                if wl > 180:
                    w.configure(wraplength=(265 if is_c else 410), font=(fam, small_pt))
                else:
                    w.configure(font=(fam, body_pt))
            except Exception:
                pass
        for ch in w.winfo_children():
            _walk(ch)

    for ch in editor.winfo_children():
        if ch.winfo_class() == "Frame":
            ch.pack_configure(padx=(8 if is_c else 20), pady=(6 if is_c else 16))

    apply_ui_scale_fonts(editor)
    apply_dynamic_scale_factor(editor, mult)
    apply_even_padding(editor)
    _walk(editor)
    editor._fixed_popup_fonts = True

    try:
        editor.update_idletasks()
        top_master = editor.master.winfo_toplevel() if editor.master is not None else None
        pw = top_master.winfo_width() if top_master is not None else 0
        w = (COMPACT_MAIN_WIDTH if is_c else MAIN_BASE_WIDTH) if pw <= 120 else pw
        h = max(255 if is_c else 320, editor.winfo_reqheight() + (65 if is_c else 80))
        px = top_master.winfo_x() if top_master is not None else 100
        py = top_master.winfo_y() if top_master is not None else 80
        editor.resizable(True, True)
        editor.minsize(280, 220)
        editor.maxsize(9999, 9999)
        editor.geometry(f"{w}x{h}+{px}+{py}")
        bind_proportional_resize(editor, w, h)
    except Exception:
        pass


def attach_dockable_window(root, child, match_height=True, slot=1, preferred_side="right"):
    if not hasattr(root, "_docked_children"):
        root._docked_children = []
    root._docked_children = [w for w in root._docked_children if w.winfo_exists() and w is not child]
    root._docked_children.append(child)

    state = {"syncing": False, "side": preferred_side, "order": float(slot), "ready": False, "snap_job": None}
    child._dock_state = state

    def _is_normal_onscreen(w):
        try:
            return w.winfo_exists() and w.state() == "normal" and w.winfo_x() > -10000 and w.winfo_y() > -10000
        except Exception:
            return False

    def _w_width(w):
        if match_height:
            base_w = MACROS_BASE_WIDTH if "Macros" in w.title() else MAIN_BASE_WIDTH
            bw = get_scaled_window_size(root, base_w, BASE_HEIGHT)[0]
            if not is_compact_mode():
                bw = int(round(bw * getattr(root, "_normal_scale_mult", 1.0)))
            return bw
        w.update_idletasks()
        cw = w.winfo_width()
        return cw if cw > 1 else w.winfo_reqwidth()

    def _side_docked(side):
        valid = [w for w in getattr(root, "_docked_children", []) if w.winfo_exists()]
        root._docked_children = valid
        return sorted(
            [w for w in valid if getattr(w, "_dock_state", {}).get("side") == side],
            key=lambda w: getattr(w, "_dock_state", {}).get("order", 1.0),
        )

    def _slot_w(w):
        base_w = MACROS_BASE_WIDTH if "Macros" in w.title() else MAIN_BASE_WIDTH
        return get_scaled_window_size(root, base_w, BASE_HEIGHT)[0] if match_height else _w_width(w)

    def _expected_pos(side):
        gap = 2 if sys.platform == "win32" else 6
        y = max(0, root.winfo_y() - (max(0, root.winfo_rooty() - root.winfo_y()) if sys.platform != "win32" else 0))
        if side == "left":
            exp_x = root.winfo_x()
            for prev in _side_docked("left"):
                exp_x -= _slot_w(prev) + gap
                if prev is child:
                    break
            return exp_x, y
        exp_x = root.winfo_x() + _w_width(root) + gap
        for prev in _side_docked("right"):
            if prev is child:
                break
            exp_x += _slot_w(prev) + gap
        return exp_x, y

    def _reflow_all():
        if getattr(root, "_reflowing", False) or not _is_normal_onscreen(root):
            return
        root._reflowing = True
        try:
            _reflow_all_inner()
        finally:
            root._reflowing = False

    def _outer_xy(w):
        import re as _re
        m = _re.search(r"[+-](-?\d+)[+-](-?\d+)$", w.wm_geometry())
        if m:
            return int(m.group(1)), int(m.group(2))
        return w.winfo_x(), w.winfo_y()

    def _reflow_all_inner():
        root.update_idletasks()
        rx, y = _outer_xy(root)
        _, _scaled_h = get_scaled_window_size(root, MAIN_BASE_WIDTH, BASE_HEIGHT)
        if not is_compact_mode():
            _scaled_h = int(round(_scaled_h * getattr(root, "_normal_scale_mult", 1.0)))
        rh = _scaled_h if match_height else (root.winfo_height() if root.winfo_height() > 1 else root.winfo_reqheight())
        if match_height and abs(root.winfo_height() - rh) > 2:
            root.geometry(f"{_w_width(root)}x{rh}+{rx}+{y}")

        gap = 2 if sys.platform == "win32" else 12
        cur_r = rx + _w_width(root) + gap
        for w in list(_side_docked("right")):
            if not _is_normal_onscreen(w):
                continue
            st = w._dock_state
            cw = _slot_w(w)
            st["syncing"] = True
            st["sync_until"] = time.monotonic() + 0.25
            try:
                w.update_idletasks()
                ch = rh if match_height else (w.winfo_height() if w.winfo_height() > 1 else w.winfo_reqheight())
                if is_compact_mode():
                    w.minsize(cw, ch)
                    w.maxsize(cw, ch)
                    w.resizable(False, False)
                else:
                    w.resizable(True, True)
                    w.minsize(1, 1)
                    w.maxsize(9999, 9999)
                w.geometry(f"{cw}x{ch}+{cur_r}+{y}")
                cur_r += cw + gap
            finally:
                st["syncing"] = False

        cur_l = rx
        for w in _side_docked("left"):
            if not _is_normal_onscreen(w):
                continue
            st = w._dock_state
            st["syncing"] = True
            st["sync_until"] = time.monotonic() + 0.25
            try:
                w.update_idletasks()
                cw = _slot_w(w)
                ch = rh if match_height else (w.winfo_height() if w.winfo_height() > 1 else w.winfo_reqheight())
                cur_l -= cw + gap
                if is_compact_mode():
                    w.minsize(cw, ch)
                    w.maxsize(cw, ch)
                    w.resizable(False, False)
                else:
                    w.resizable(True, True)
                    w.minsize(1, 1)
                    w.maxsize(9999, 9999)
                w.geometry(f"{cw}x{ch}+{cur_l}+{y}")
            finally:
                st["syncing"] = False

    def _check_snap():
        state["snap_job"] = None
        if state["syncing"] or state["side"] is not None or not _is_normal_onscreen(child) or not _is_normal_onscreen(root):
            return
        y = root.winfo_y()
        if abs(child.winfo_y() - y) > 90:
            return
        cw = _slot_w(child)
        cx = child.winfo_x()
        gap = 2 if sys.platform == "win32" else 6
        targets = []
        r_list = [w for w in _side_docked("right") if _is_normal_onscreen(w) and w is not child]
        l_list = [w for w in _side_docked("left") if _is_normal_onscreen(w) and w is not child]

        targets.append((root.winfo_x() + _w_width(root) + gap, "right", (r_list[0]._dock_state["order"] - 1.0) if r_list else 0.0))
        targets.append((root.winfo_x() - cw - gap, "left", (l_list[0]._dock_state["order"] - 1.0) if l_list else 0.0))

        for other in [w for w in getattr(root, "_docked_children", []) if _is_normal_onscreen(w) and w is not child]:
            ox = other.winfo_x()
            ow = _w_width(other)
            ost = getattr(other, "_dock_state", {})
            oside = ost.get("side") or ("left" if ox < root.winfo_x() else "right")
            oorder = ost.get("order", 1.0)
            targets.append((ox + ow + gap, oside, oorder + (1.0 if oside == "right" else -1.0)))
            targets.append((ox - cw - gap, oside, oorder + (-1.0 if oside == "right" else 1.0)))

        cur_r = root.winfo_x() + _w_width(root) + gap
        for w in r_list:
            cur_r += _w_width(w) + gap
            targets.append((cur_r, "right", w._dock_state["order"] + 1.0))

        cur_l = rx
        for w in l_list:
            cur_l -= _w_width(w) + gap
            targets.append((cur_l - cw - gap, "left", w._dock_state["order"] + 1.0))

        best = min(targets, key=lambda t: abs(cx - t[0]))
        if abs(cx - best[0]) <= 60:
            state["side"] = best[1]
            state["order"] = best[2]
            _reflow_all()

    def _on_root_cfg(event):
        if event.widget is root and _is_normal_onscreen(root):
            _reflow_all()

    def _on_root_map(event):
        if event.widget is root:
            root.after(40, _reflow_all)

    def _on_child_cfg(event):
        if (
            event.widget is not child
            or state["syncing"]
            or time.monotonic() < state.get("sync_until", 0.0)
            or not state["ready"]
            or not _is_normal_onscreen(root)
            or not _is_normal_onscreen(child)
        ):
            return
        if state["side"] is not None:
            exp_x, exp_y = _expected_pos(state["side"])
            dx = abs(child.winfo_x() - exp_x)
            dy = abs(child.winfo_y() - exp_y)
            if dx > 140 or dy > 110:
                state["side"] = None
                _reflow_all()
            elif dx > 4 or dy > 4:
                _reflow_all()
        else:
            if state["snap_job"] is not None:
                try:
                    child.after_cancel(state["snap_job"])
                except Exception:
                    pass
            state["snap_job"] = child.after(120, _check_snap)

    def _cleanup(_event=None):
        if hasattr(root, "_docked_children") and child in root._docked_children:
            root._docked_children.remove(child)
        try:
            root.unbind("<Configure>", bind_r)
            root.unbind("<Map>", bind_m)
        except Exception:
            pass
        if root.winfo_exists():
            root.after(10, _reflow_all)

    bind_r = root.bind("<Configure>", _on_root_cfg, add="+")
    bind_m = root.bind("<Map>", _on_root_map, add="+")
    child.bind("<Configure>", _on_child_cfg, add="+")
    child.bind("<Destroy>", _cleanup, add="+")

    def _init_dock():
        apply_ui_scale_fonts(child)
        apply_dynamic_scale_factor(child, 0.68 if is_compact_mode() else 1.00)
        child.update_idletasks()
        scr_w = root.winfo_screenwidth() or 1280
        gap = 2 if sys.platform == "win32" else 6
        cw = _slot_w(child)
        used_r = sum(_slot_w(w) + gap for w in _side_docked("right") if w is not child and _is_normal_onscreen(w))
        if state["side"] == "right" and root.winfo_x() + _w_width(root) + gap + used_r + cw > scr_w:
            new_rx = max(0, scr_w - _w_width(root) - gap - used_r - cw)
            root.geometry(f"{_w_width(root)}x{root.winfo_height()}+{new_rx}+{root.winfo_y()}")
        elif state["side"] == "left" and root.winfo_x() - cw - gap < 0:
            new_rx = min(max(0, scr_w - _w_width(root) - used_r), cw + gap)
            root.geometry(f"{_w_width(root)}x{root.winfo_height()}+{new_rx}+{root.winfo_y()}")
        root._dock_reflow = _reflow_all
        _reflow_all()
        child.after(120, _reflow_all)
        child.after(400, lambda: state.update({"ready": True}))

    child.after(20, _init_dock)
    return _reflow_all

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
    sz = TOGGLE_BAR_STYLE["font_compact"] if is_compact_mode(tier) else TOGGLE_BAR_STYLE["font_normal"]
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
        max_len = max((len(str(x)) for x in self.options), default=0)
        sz = max(6, base_sz - 1) if max_len >= 11 else base_sz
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

def setup_uniform_window(win, base_w=MAIN_BASE_WIDTH, base_h=BASE_HEIGHT, tier=None):
    w, h = get_scaled_window_size(win, base_w, base_h, tier)
    win.geometry(f"{w}x{h}")
    if is_compact_mode(tier):
        win.minsize(w, h)
        win.maxsize(w, h)
        win.resizable(False, False)
    else:
        win.resizable(True, True)
        bind_proportional_resize(win, base_w, base_h)
    return w, h

CHECKBOX_STYLE = {
    "label_pad_normal": 6,
    "label_pad_compact": 4,
}

def create_right_checkbox(parent, text, variable, command=None, tier=None):
    import tkinter as tk
    is_c = is_compact_mode(tier)
    pad = CHECKBOX_STYLE["label_pad_compact"] if is_c else CHECKBOX_STYLE["label_pad_normal"]
    row = tk.Frame(parent)
    row._is_right_checkbox = True
    lbl = tk.Label(row, text=text, anchor="e")
    lbl.pack(side="left", padx=(0, pad))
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
