import sys, time
def style_push_button(button):
    try:
        t = load_ui_scale_name()
        fam = _pick_ui_font_family(button)
        is_vs = (t == "Very Small")
        pt = 6 if is_vs else (8 if _is_low_res_display(button) else 10)
        button.configure(font=(fam, pt, "normal"), pady=(2 if is_vs else 4))
    except Exception:
        pass
    button.config(
        bg="#d9d9d9",
        fg="black",
        activebackground="#4a4a4a",
        activeforeground="white",
        relief="raised",
        bd=2
    )

    button.bind(
        "<Enter>",
        lambda event: button.config(
            bg="#4a4a4a",
            fg="white",
            relief="sunken"
        )
    )

    button.bind(
        "<Leave>",
        lambda event: button.config(
            bg="#d9d9d9",
            fg="black",
            relief="raised"
        )
    )

import os

UI_SCALE_FILE = os.path.expanduser("~/.config/razer-ornata-v3x/ui_scale")
UI_SCALE_TIERS = {"Normal": 1.00, "Small": 0.82, "Very Small": 0.68}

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
            f.write(name + chr(10))
    except OSError:
        pass

def _pick_ui_font_family(root):
    if sys.platform == "win32":
        return "Segoe UI"
    try:
        import tkinter.font as tkfont
        fams = set(tkfont.families(root))
        for cand in ("DejaVu Sans", "Liberation Sans", "Noto Sans", "Helvetica"):
            if cand in fams:
                return cand
    except Exception:
        pass
    return "TkDefaultFont"

def _scale_widget_tree_fonts(widget, mult, fam):
    try:
        fval = str(widget.cget("font"))
        if not hasattr(widget, "_orig_font_spec"):
            if fval and fval not in ("TkDefaultFont", "TkTextFont", "TkFixedFont", "TkMenuFont", "TkCaptionFont"):
                import tkinter.font as tkfont
                actual = tkfont.Font(root=widget, font=fval).actual()
                widget._orig_font_spec = (abs(int(actual.get("size", 10))), actual.get("weight", "normal"), actual.get("slant", "roman"))
            else:
                widget._orig_font_spec = (10, "normal", "roman")
        osz, wt, sl = widget._orig_font_spec
        nsz = 8 if mult < 0.60 else max(8, int(round(osz * mult)))
        eff_wt = "normal" if (mult < 0.60 and widget.winfo_class() == "Button") else wt
        widget.configure(font=(fam, nsz, eff_wt) if sl == "roman" else (fam, nsz, eff_wt, sl))
    except Exception:
        pass
    if widget.winfo_class() == "Button":
        try:
            if not hasattr(widget, "_orig_btn_geom"):
                widget._orig_btn_geom = (int(widget.cget("width") or 0), int(widget.cget("padx") or 0))
            ow, opx = widget._orig_btn_geom
            if ow > 3:
                widget.configure(width=max(3, int(round(ow * (0.72 if mult < 0.8 else 1.0)))))
            if opx > 2:
                widget.configure(padx=max(2, int(round(opx * (0.35 if mult < 0.8 else 1.0)))))
        except Exception:
            pass
    if widget.winfo_class() == "Button":
        try:
            b_pt = 6 if mult < 0.60 else (8 if mult < 0.80 else 10)
            widget.configure(font=(fam, b_pt, "normal"), pady=(2 if mult < 0.60 else 4))
        except Exception:
            pass
    elif widget.winfo_class() == "Canvas":
        try:
            c_pt = 7 if mult < 0.72 else (9 if mult < 0.90 else 10)
            for iid in widget.find_all():
                if widget.type(iid) == "text":
                    widget.itemconfigure(iid, font=(fam, c_pt, "normal"))
        except Exception:
            pass
    for ch in widget.winfo_children():
        _scale_widget_tree_fonts(ch, mult, fam)

def _is_low_res_display(root):
    sw = max(800, int(root.winfo_screenwidth() or 1920))
    sh = max(600, int(root.winfo_screenheight() or 1080))
    return sw <= 1440 or sh < 960

def get_display_scale(root, tier=None):
    t = tier or load_ui_scale_name()
    return 0.78 if t == "Very Small" else 1.00


def _apply_uniform_white_inputs(root):
    try:
        from tkinter import ttk
        style = ttk.Style(root)
        style.configure("TCombobox", fieldbackground="white", background="white", foreground="black")
        style.map("TCombobox", fieldbackground=[("readonly", "white"), ("disabled", "white")], foreground=[("readonly", "black")])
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

def apply_ui_scale_fonts(root, name=None):
    tier = name or load_ui_scale_name()
    is_c = (tier == "Very Small")
    mult = 0.78 if is_c else 1.00
    pt = 8 if is_c else 10
    pad = 1 if is_c else 2
    fam = _pick_ui_font_family(root)
    try:
        import tkinter.font as tkfont
        for fn in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkCaptionFont"):
            tkfont.nametofont(fn).configure(family=fam, size=pt)
        tkfont.nametofont("TkFixedFont").configure(size=pt)
        root.option_add("*Button.pady", pad)
        root.option_add("*Checkbutton.pady", pad)
        root.option_add("*Label.pady", pad)
        _scale_widget_tree_fonts(root, mult, fam)
        _apply_uniform_white_inputs(root)
    except Exception:
        pass

def get_scaled_window_size(root, base_w=480, base_h=770, tier=None):
    t = tier or load_ui_scale_name()
    if t == "Very Small":
        return (354 if base_w >= 500 else 326), 615
    return (520 if base_w >= 500 else 480), 770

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
        w.update_idletasks()
        cw = w.winfo_width()
        return cw if cw > 1 else w.winfo_reqwidth()

    def _side_docked(side):
        valid = [w for w in getattr(root, "_docked_children", []) if w.winfo_exists()]
        root._docked_children = valid
        return sorted(
            [w for w in valid if getattr(w, "_dock_state", {}).get("side") == side],
            key=lambda w: getattr(w, "_dock_state", {}).get("order", 1.0)
        )

    def _slot_w(w):
        sw = get_scaled_window_size(root, 520 if "Macros" in w.title() else 480, 770)[0] if match_height else _w_width(w)
        return sw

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

    def _reflow_all_inner():
        root.update_idletasks()
        y = root.winfo_y()
        _, _scaled_h = get_scaled_window_size(root, 480, 770)
        rh = _scaled_h if match_height else (root.winfo_height() if root.winfo_height() > 1 else root.winfo_reqheight())
        if match_height and abs(root.winfo_height() - rh) > 2:
            root.geometry(f"{_w_width(root)}x{rh}+{root.winfo_x()}+{y}")
        if False and match_height:
            reqs = [w.winfo_reqheight() for w in (_side_docked("right") + _side_docked("left")) if _is_normal_onscreen(w)]
            if reqs and max([rh] + reqs) > rh + (2 if sys.platform == "win32" else 6):
                rh = max([rh] + reqs)
                root.geometry(f"{_w_width(root)}x{rh}+{root.winfo_x()}+{y}")

        scr_w = root.winfo_screenwidth() or 1280
        cur_r = root.winfo_x() + _w_width(root) + (2 if sys.platform == "win32" else 6)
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
                w.minsize(1, 1); w.maxsize(9999, 9999); w.geometry(f"{cw}x{ch}+{cur_r}+{y}")
                cur_r += cw + (2 if sys.platform == "win32" else 6)
            finally:
                st["syncing"] = False

        cur_l = root.winfo_x()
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
                cur_l -= cw + (2 if sys.platform == "win32" else 6)
                w.minsize(1, 1); w.maxsize(9999, 9999); w.geometry(f"{cw}x{ch}+{cur_l}+{y}")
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

        cur_r = root.winfo_x() + _w_width(root) + (2 if sys.platform == "win32" else 6)
        for w in r_list:
            cur_r += _w_width(w) + (2 if sys.platform == "win32" else 6)
            targets.append((cur_r, "right", w._dock_state["order"] + 1.0))

        cur_l = root.winfo_x()
        for w in l_list:
            cur_l -= _w_width(w) + (2 if sys.platform == "win32" else 6)
            targets.append((cur_l - cw - (2 if sys.platform == "win32" else 6), "left", w._dock_state["order"] + 1.0))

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
        if event.widget is not child or state["syncing"] or time.monotonic() < state.get("sync_until", 0.0) or not state["ready"] or not _is_normal_onscreen(root) or not _is_normal_onscreen(child):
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
        child.update_idletasks()
        scr_w = root.winfo_screenwidth() or 1280
        gap = 2 if sys.platform == "win32" else 6
        cw = _slot_w(child)
        used_r = sum(_slot_w(w) + gap for w in _side_docked("right") if w is not child and _is_normal_onscreen(w))
        if state["side"] == "right" and root.winfo_x() + _w_width(root) + gap + used_r + cw > scr_w:
            new_rx = max(0, scr_w - _w_width(root) - gap - used_r - cw)
            root.geometry(f"{_w_width(root)}x{root.winfo_height()}+{new_rx}+{root.winfo_y()}")
        elif state["side"] == "left" and root.winfo_x() - cw - gap < 0 and root.winfo_x() + _w_width(root) + gap + used_r + cw <= scr_w:
            state["side"] = "right" 
        _reflow_all()
        child.after(120, _reflow_all)
        child.after(400, lambda: state.update({"ready": True}))

    child.after(20, _init_dock)
    return _reflow_all
def apply_dynamic_scale_factor(win, mult):
    mult = max(0.54, min(1.80, float(mult)))
    pt = max(6, int(round(10 * mult)))
    pad = 0 if mult < 0.72 else (1 if mult < 0.90 else 2)
    fam = _pick_ui_font_family(win)
    try:
        import tkinter.font as tkfont
        for fn in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkCaptionFont"):
            tkfont.nametofont(fn).configure(family=fam, size=pt)
        tkfont.nametofont("TkFixedFont").configure(size=pt)
        win.option_add("*Button.pady", pad)
        win.option_add("*Checkbutton.pady", pad)
        win.option_add("*Label.pady", pad)
        _scale_widget_tree_fonts(win, mult, fam)
        _apply_uniform_white_inputs(win)
        def _rescale_widgets(w):
            cls = w.winfo_class()
            if cls == "Scale" and not getattr(w, "_fixed_popup_scale", False):
                try:
                    w.configure(length=max(160, int(round(380 * mult))))
                except Exception:
                    pass
            elif cls == "Canvas":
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
    except Exception:
        pass

def bind_proportional_resize(win, base_w=480, base_h=770):
    win.resizable(True, True)
    win.minsize(310, 510)
    win.maxsize(9999, 9999)
    state = {"job": None, "last": (0, 0)}
    def _do_scale():
        state["job"] = None
        if not win.winfo_exists():
            return
        w, h = win.winfo_width(), win.winfo_height()
        if w <= 120 or h <= 120 or (w, h) == state["last"]:
            return
        state["last"] = (w, h)
        mult = min(w / float(base_w), h / float(base_h))
        apply_dynamic_scale_factor(win, mult)
    def _on_cfg(event):
        if event.widget is not win:
            return
        if state["job"] is not None:
            try:
                win.after_cancel(state["job"])
            except Exception:
                pass
        state["job"] = win.after(60, _do_scale)
    win.bind("<Configure>", _on_cfg, add="+")

def _style_and_scale_popup_editor(editor):
    is_c = (load_ui_scale_name() == "Very Small")
    apply_ui_scale_fonts(editor)
    apply_dynamic_scale_factor(editor, 0.68 if is_c else 1.00)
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
                w.configure(length=(52 if is_c else 185))
            except Exception:
                pass
        elif cls == "Entry":
            try:
                if is_c and int(w.cget("width") or 0) > 22:
                    w.configure(width=22)
            except Exception:
                pass
        elif cls == "Checkbutton":
            try:
                w.configure(padx=0)
            except Exception:
                pass
        elif cls == "Label":
            try:
                wl = int(w.cget("wraplength") or 0)
                if wl > 180:
                    w.configure(wraplength=(260 if is_c else 410))
                txt = str(w.cget("text") or "")
                if is_c and txt in ("Accent 1", "Accent 2", "Interpolation"):
                    w.configure(width=11 if txt == "Interpolation" else 8)
                elif is_c and int(w.cget("width") or 0) >= 4 and not txt:
                    w.configure(width=4)
            except Exception:
                pass
        for ch in w.winfo_children():
            _walk(ch)
    _walk(editor)
    try:
        for ch in editor.winfo_children():
            if ch.winfo_class() == "Frame":
                ch.pack_configure(padx=(8 if is_c else 20), pady=(6 if is_c else 16))
        editor.update_idletasks()
        pw = editor.master.winfo_width() if editor.master is not None else 0
        w = pw if pw > 120 else get_scaled_window_size(editor, 480, 770)[0]
        h = max(295 if is_c else 350, editor.winfo_reqheight() + (36 if is_c else 48))
        px = editor.master.winfo_x() if editor.master is not None else 100
        py = editor.master.winfo_y() + (35 if is_c else 60) if editor.master is not None else 100
        editor.resizable(True, True)
        editor.minsize(260, 220)
        editor.maxsize(9999, 9999)
        editor.geometry(f"{w}x{h}+{px}+{py}")
        editor.after(80, lambda d=editor, ew=w, eh=h: (d.geometry(f"{ew}x{eh}+{px}+{py}"), apply_dynamic_scale_factor(d, 0.68 if is_c else 1.00)) if d.winfo_exists() else None)
        bind_proportional_resize(editor, 480, 520)
    except Exception:
        pass

def get_display_scale(root, tier=None):
    t = tier or load_ui_scale_name()
    return 0.78 if t == "Very Small" else 1.00


def _apply_uniform_white_inputs(root):
    try:
        from tkinter import ttk
        style = ttk.Style(root)
        style.configure("TCombobox", fieldbackground="white", background="white", foreground="black")
        style.map("TCombobox", fieldbackground=[("readonly", "white"), ("disabled", "white")], foreground=[("readonly", "black")])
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

def apply_ui_scale_fonts(root, name=None):
    tier = name or load_ui_scale_name()
    is_c = (tier == "Very Small")
    mult = 0.78 if is_c else 1.00
    pt = 8 if is_c else 10
    pad = 1 if is_c else 2
    fam = _pick_ui_font_family(root)
    try:
        import tkinter.font as tkfont
        for fn in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkCaptionFont"):
            tkfont.nametofont(fn).configure(family=fam, size=pt)
        tkfont.nametofont("TkFixedFont").configure(size=pt)
        root.option_add("*Button.pady", pad)
        root.option_add("*Checkbutton.pady", pad)
        root.option_add("*Label.pady", pad)
        _scale_widget_tree_fonts(root, mult, fam)
        _apply_uniform_white_inputs(root)
    except Exception:
        pass

def get_scaled_window_size(root, base_w=480, base_h=770, tier=None):
    t = tier or load_ui_scale_name()
    if t == "Very Small":
        return (354 if base_w >= 500 else 326), 615
    return (520 if base_w >= 500 else 480), 770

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
        w.update_idletasks()
        cw = w.winfo_width()
        return cw if cw > 1 else w.winfo_reqwidth()

    def _side_docked(side):
        valid = [w for w in getattr(root, "_docked_children", []) if w.winfo_exists()]
        root._docked_children = valid
        return sorted(
            [w for w in valid if getattr(w, "_dock_state", {}).get("side") == side],
            key=lambda w: getattr(w, "_dock_state", {}).get("order", 1.0)
        )

    def _slot_w(w):
        sw = get_scaled_window_size(root, 520 if "Macros" in w.title() else 480, 770)[0] if match_height else _w_width(w)
        return sw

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

    def _reflow_all_inner():
        root.update_idletasks()
        y = root.winfo_y()
        _, _scaled_h = get_scaled_window_size(root, 480, 770)
        rh = _scaled_h if match_height else (root.winfo_height() if root.winfo_height() > 1 else root.winfo_reqheight())
        if match_height and abs(root.winfo_height() - rh) > 2:
            root.geometry(f"{_w_width(root)}x{rh}+{root.winfo_x()}+{y}")
        if False and match_height:
            reqs = [w.winfo_reqheight() for w in (_side_docked("right") + _side_docked("left")) if _is_normal_onscreen(w)]
            if reqs and max([rh] + reqs) > rh + (2 if sys.platform == "win32" else 6):
                rh = max([rh] + reqs)
                root.geometry(f"{_w_width(root)}x{rh}+{root.winfo_x()}+{y}")

        scr_w = root.winfo_screenwidth() or 1280
        cur_r = root.winfo_x() + _w_width(root) + (2 if sys.platform == "win32" else 6)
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
                w.minsize(1, 1); w.maxsize(9999, 9999); w.geometry(f"{cw}x{ch}+{cur_r}+{y}")
                cur_r += cw + (2 if sys.platform == "win32" else 6)
            finally:
                st["syncing"] = False

        cur_l = root.winfo_x()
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
                cur_l -= cw + (2 if sys.platform == "win32" else 6)
                w.minsize(1, 1); w.maxsize(9999, 9999); w.geometry(f"{cw}x{ch}+{cur_l}+{y}")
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

        cur_r = root.winfo_x() + _w_width(root) + (2 if sys.platform == "win32" else 6)
        for w in r_list:
            cur_r += _w_width(w) + (2 if sys.platform == "win32" else 6)
            targets.append((cur_r, "right", w._dock_state["order"] + 1.0))

        cur_l = root.winfo_x()
        for w in l_list:
            cur_l -= _w_width(w) + (2 if sys.platform == "win32" else 6)
            targets.append((cur_l - cw - (2 if sys.platform == "win32" else 6), "left", w._dock_state["order"] + 1.0))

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
        if event.widget is not child or state["syncing"] or time.monotonic() < state.get("sync_until", 0.0) or not state["ready"] or not _is_normal_onscreen(root) or not _is_normal_onscreen(child):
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
        child.update_idletasks()
        scr_w = root.winfo_screenwidth() or 1280
        gap = 2 if sys.platform == "win32" else 6
        cw = _slot_w(child)
        used_r = sum(_slot_w(w) + gap for w in _side_docked("right") if w is not child and _is_normal_onscreen(w))
        if state["side"] == "right" and root.winfo_x() + _w_width(root) + gap + used_r + cw > scr_w:
            new_rx = max(0, scr_w - _w_width(root) - gap - used_r - cw)
            root.geometry(f"{_w_width(root)}x{root.winfo_height()}+{new_rx}+{root.winfo_y()}")
        elif state["side"] == "left" and root.winfo_x() - cw - gap < 0 and root.winfo_x() + _w_width(root) + gap + used_r + cw <= scr_w:
            state["side"] = "right" 
        _reflow_all()
        child.after(120, _reflow_all)
        child.after(400, lambda: state.update({"ready": True}))

    child.after(20, _init_dock)
    return _reflow_all
def apply_dynamic_scale_factor(win, mult):
    mult = max(0.54, min(1.80, float(mult)))
    pt = max(6, int(round(10 * mult)))
    pad = 0 if mult < 0.72 else (1 if mult < 0.90 else 2)
    fam = _pick_ui_font_family(win)
    try:
        import tkinter.font as tkfont
        for fn in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkCaptionFont"):
            tkfont.nametofont(fn).configure(family=fam, size=pt)
        tkfont.nametofont("TkFixedFont").configure(size=pt)
        win.option_add("*Button.pady", pad)
        win.option_add("*Checkbutton.pady", pad)
        win.option_add("*Label.pady", pad)
        _scale_widget_tree_fonts(win, mult, fam)
        _apply_uniform_white_inputs(win)
        def _rescale_widgets(w):
            cls = w.winfo_class()
            if cls == "Scale":
                try:
                    w.configure(length=max(160, int(round(380 * mult))))
                except Exception:
                    pass
            elif cls == "Canvas":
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
    except Exception:
        pass

def bind_proportional_resize(win, base_w=480, base_h=770):
    win.resizable(True, True)
    win.minsize(310, 510)
    win.maxsize(9999, 9999)
    state = {"job": None, "last": (0, 0)}
    def _do_scale():
        state["job"] = None
        if not win.winfo_exists():
            return
        w, h = win.winfo_width(), win.winfo_height()
        if w <= 120 or h <= 120 or (w, h) == state["last"]:
            return
        state["last"] = (w, h)
        mult = min(w / float(base_w), h / float(base_h))
        apply_dynamic_scale_factor(win, mult)
    def _on_cfg(event):
        if event.widget is not win:
            return
        if state["job"] is not None:
            try:
                win.after_cancel(state["job"])
            except Exception:
                pass
        state["job"] = win.after(60, _do_scale)
    win.bind("<Configure>", _on_cfg, add="+")

def _style_and_scale_popup_editor(editor):
    is_c = (load_ui_scale_name() == "Very Small")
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
                w.configure(length=(52 if is_c else 175))
                w.pack_configure(side="left", fill="x", expand=True, padx=(2, 4))
            except Exception:
                pass
        elif cls == "Entry":
            try:
                if is_c and int(w.cget("width") or 0) > 22:
                    w.configure(width=22)
            except Exception:
                pass
        elif cls == "Checkbutton":
            try:
                w.configure(padx=0)
                w.pack_configure(side="right", padx=(2, 0))
            except Exception:
                pass
        elif cls == "Label":
            try:
                wl = int(w.cget("wraplength") or 0)
                if wl > 180:
                    w.configure(wraplength=(265 if is_c else 410))
                txt = str(w.cget("text") or "")
                if is_c and txt in ("Accent 1", "Accent 2", "Interpolation"):
                    w.configure(width=11 if txt == "Interpolation" else 8)
                elif is_c and int(w.cget("width") or 0) >= 4 and not txt:
                    w.configure(width=4)
            except Exception:
                pass
        for ch in w.winfo_children():
            _walk(ch)
    _walk(editor)
    apply_ui_scale_fonts(editor)
    try:
        for ch in editor.winfo_children():
            if ch.winfo_class() == "Frame":
                ch.pack_configure(padx=(8 if is_c else 20), pady=(6 if is_c else 16))
        editor.update_idletasks()
        pw = editor.master.winfo_width() if editor.master is not None else 0
        w = pw if pw > 120 else get_scaled_window_size(editor, 480, 770)[0]
        h = max(295 if is_c else 350, editor.winfo_reqheight() + (36 if is_c else 48))
        px = editor.master.winfo_x() if editor.master is not None else 100
        py = editor.master.winfo_y() + (35 if is_c else 60) if editor.master is not None else 100
        editor.resizable(True, True)
        editor.minsize(280, 220)
        editor.maxsize(9999, 9999)
        editor.geometry(f"{w}x{h}+{px}+{py}")
        bind_proportional_resize(editor, w, h)
    except Exception:
        pass

def get_display_scale(root, tier=None):
    t = tier or load_ui_scale_name()
    return 0.78 if t == "Very Small" else 1.00


def _apply_uniform_white_inputs(root):
    try:
        from tkinter import ttk
        style = ttk.Style(root)
        style.configure("TCombobox", fieldbackground="white", background="white", foreground="black")
        style.map("TCombobox", fieldbackground=[("readonly", "white"), ("disabled", "white")], foreground=[("readonly", "black")])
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

def apply_ui_scale_fonts(root, name=None):
    tier = name or load_ui_scale_name()
    is_c = (tier == "Very Small")
    mult = 0.78 if is_c else 1.00
    pt = 8 if is_c else 10
    pad = 1 if is_c else 2
    fam = _pick_ui_font_family(root)
    try:
        import tkinter.font as tkfont
        for fn in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkCaptionFont"):
            tkfont.nametofont(fn).configure(family=fam, size=pt)
        tkfont.nametofont("TkFixedFont").configure(size=pt)
        root.option_add("*Button.pady", pad)
        root.option_add("*Checkbutton.pady", pad)
        root.option_add("*Label.pady", pad)
        _scale_widget_tree_fonts(root, mult, fam)
        _apply_uniform_white_inputs(root)
    except Exception:
        pass

def get_scaled_window_size(root, base_w=480, base_h=770, tier=None):
    t = tier or load_ui_scale_name()
    if t == "Very Small":
        return (354 if base_w >= 500 else 326), 615
    return (520 if base_w >= 500 else 480), 770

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
        w.update_idletasks()
        cw = w.winfo_width()
        return cw if cw > 1 else w.winfo_reqwidth()

    def _side_docked(side):
        valid = [w for w in getattr(root, "_docked_children", []) if w.winfo_exists()]
        root._docked_children = valid
        return sorted(
            [w for w in valid if getattr(w, "_dock_state", {}).get("side") == side],
            key=lambda w: getattr(w, "_dock_state", {}).get("order", 1.0)
        )

    def _slot_w(w):
        sw = get_scaled_window_size(root, 520 if "Macros" in w.title() else 480, 770)[0] if match_height else _w_width(w)
        return sw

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

    def _reflow_all_inner():
        root.update_idletasks()
        y = root.winfo_y()
        _, _scaled_h = get_scaled_window_size(root, 480, 770)
        rh = _scaled_h if match_height else (root.winfo_height() if root.winfo_height() > 1 else root.winfo_reqheight())
        if match_height and abs(root.winfo_height() - rh) > 2:
            root.geometry(f"{_w_width(root)}x{rh}+{root.winfo_x()}+{y}")
        if False and match_height:
            reqs = [w.winfo_reqheight() for w in (_side_docked("right") + _side_docked("left")) if _is_normal_onscreen(w)]
            if reqs and max([rh] + reqs) > rh + (2 if sys.platform == "win32" else 6):
                rh = max([rh] + reqs)
                root.geometry(f"{_w_width(root)}x{rh}+{root.winfo_x()}+{y}")

        scr_w = root.winfo_screenwidth() or 1280
        cur_r = root.winfo_x() + _w_width(root) + (2 if sys.platform == "win32" else 6)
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
                w.minsize(1, 1); w.maxsize(9999, 9999); w.geometry(f"{cw}x{ch}+{cur_r}+{y}")
                cur_r += cw + (2 if sys.platform == "win32" else 6)
            finally:
                st["syncing"] = False

        cur_l = root.winfo_x()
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
                cur_l -= cw + (2 if sys.platform == "win32" else 6)
                w.minsize(1, 1); w.maxsize(9999, 9999); w.geometry(f"{cw}x{ch}+{cur_l}+{y}")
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

        cur_r = root.winfo_x() + _w_width(root) + (2 if sys.platform == "win32" else 6)
        for w in r_list:
            cur_r += _w_width(w) + (2 if sys.platform == "win32" else 6)
            targets.append((cur_r, "right", w._dock_state["order"] + 1.0))

        cur_l = root.winfo_x()
        for w in l_list:
            cur_l -= _w_width(w) + (2 if sys.platform == "win32" else 6)
            targets.append((cur_l - cw - (2 if sys.platform == "win32" else 6), "left", w._dock_state["order"] + 1.0))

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
        if event.widget is not child or state["syncing"] or time.monotonic() < state.get("sync_until", 0.0) or not state["ready"] or not _is_normal_onscreen(root) or not _is_normal_onscreen(child):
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
        child.update_idletasks()
        scr_w = root.winfo_screenwidth() or 1280
        gap = 2 if sys.platform == "win32" else 6
        cw = _slot_w(child)
        used_r = sum(_slot_w(w) + gap for w in _side_docked("right") if w is not child and _is_normal_onscreen(w))
        if state["side"] == "right" and root.winfo_x() + _w_width(root) + gap + used_r + cw > scr_w:
            new_rx = max(0, scr_w - _w_width(root) - gap - used_r - cw)
            root.geometry(f"{_w_width(root)}x{root.winfo_height()}+{new_rx}+{root.winfo_y()}")
        elif state["side"] == "left" and root.winfo_x() - cw - gap < 0 and root.winfo_x() + _w_width(root) + gap + used_r + cw <= scr_w:
            state["side"] = "right" 
        _reflow_all()
        child.after(120, _reflow_all)
        child.after(400, lambda: state.update({"ready": True}))

    child.after(20, _init_dock)
    return _reflow_all
def apply_dynamic_scale_factor(win, mult):
    mult = max(0.54, min(1.80, float(mult)))
    pt = max(6, int(round(10 * mult)))
    pad = 0 if mult < 0.72 else (1 if mult < 0.90 else 2)
    fam = _pick_ui_font_family(win)
    try:
        import tkinter.font as tkfont
        for fn in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkCaptionFont"):
            tkfont.nametofont(fn).configure(family=fam, size=pt)
        tkfont.nametofont("TkFixedFont").configure(size=pt)
        win.option_add("*Button.pady", pad)
        win.option_add("*Checkbutton.pady", pad)
        win.option_add("*Label.pady", pad)
        _scale_widget_tree_fonts(win, mult, fam)
        _apply_uniform_white_inputs(win)
        def _rescale_widgets(w):
            cls = w.winfo_class()
            if cls == "Scale":
                try:
                    w.configure(length=max(160, int(round(380 * mult))))
                except Exception:
                    pass
            elif cls == "Canvas":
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
    except Exception:
        pass

def bind_proportional_resize(win, base_w=480, base_h=770):
    win.resizable(True, True)
    win.minsize(310, 510)
    win.maxsize(9999, 9999)
    state = {"job": None, "last": (0, 0)}
    def _do_scale():
        state["job"] = None
        if not win.winfo_exists():
            return
        w, h = win.winfo_width(), win.winfo_height()
        if w <= 120 or h <= 120 or (w, h) == state["last"]:
            return
        state["last"] = (w, h)
        mult = min(w / float(base_w), h / float(base_h))
        apply_dynamic_scale_factor(win, mult)
    def _on_cfg(event):
        if event.widget is not win:
            return
        if state["job"] is not None:
            try:
                win.after_cancel(state["job"])
            except Exception:
                pass
        state["job"] = win.after(60, _do_scale)
    win.bind("<Configure>", _on_cfg, add="+")

def _style_and_scale_popup_editor(editor):
    is_c = (load_ui_scale_name() == "Very Small")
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
                w.configure(length=(115 if is_c else 190))
            except Exception:
                pass
        elif cls == "Entry":
            try:
                if is_c and int(w.cget("width") or 0) > 22:
                    w.configure(width=22)
            except Exception:
                pass
        elif cls == "Label":
            try:
                wl = int(w.cget("wraplength") or 0)
                if wl > 180:
                    w.configure(wraplength=(245 if is_c else 410))
                pass
            except Exception:
                pass
        for ch in w.winfo_children():
            _walk(ch)
    _walk(editor)
    apply_ui_scale_fonts(editor)
    try:
        for ch in editor.winfo_children():
            if ch.winfo_class() == "Frame":
                ch.pack_configure(padx=(8 if is_c else 20), pady=(6 if is_c else 16))
        editor.update_idletasks()
        pw = editor.master.winfo_width() if editor.master is not None else 0
        w = max(pw if pw > 120 else get_scaled_window_size(editor, 480, 770)[0], editor.winfo_reqwidth() + (12 if is_c else 20))
        h = max(295 if is_c else 350, editor.winfo_reqheight() + (38 if is_c else 48))
        px = editor.master.winfo_x() if editor.master is not None else 100
        py = editor.master.winfo_y() + (35 if is_c else 60) if editor.master is not None else 100
        editor.resizable(True, True)
        editor.minsize(280, 220)
        editor.maxsize(9999, 9999)
        editor.geometry(f"{w}x{h}+{px}+{py}")
        bind_proportional_resize(editor, w, h)
    except Exception:
        pass

