#!/usr/bin/env python3
"""Smooth tonal-interpolated 5-slot GUI skinning engine driven by WoW themes."""

import json, os, sys
from tkinter import ttk

SKIN_MODES = ("No Skin", "WoW Theme")
WOW_DEFAULT_GRAYSCALE = {"dark": "#1C1C1C", "primary": "#3A3A3A", "secondary": "#5C5C5C", "accent1": "#B8B8B8", "accent2": "#FFFFFF"}

def _skin_file_path():
    from ornata_gui_theme import UI_SCALE_FILE
    return os.path.join(os.path.dirname(UI_SCALE_FILE), "gui_skin.json")

def load_gui_skin_mode():
    try:
        with open(_skin_file_path(), "r", encoding="utf-8") as f:
            d = json.load(f)
        return "WoW Theme" if d.get("enabled", False) else "No Skin"
    except Exception:
        return "No Skin"

def save_gui_skin_mode(mode):
    try:
        p = _skin_file_path()
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"enabled": bool(mode == "WoW Theme")}, f)
    except Exception:
        pass

def get_selected_wow_theme_palette():
    try:
        from ornata_gui_custom_effects_ui import load_custom_effects_state
        from ornata_gui_wow_themes import load_wow_themes
        st = load_custom_effects_state()
        wow_name = (st.get("effects") or {}).get("Wow") or ""
        themes = load_wow_themes(include_skin_only=True)
        if wow_name in themes: return dict(themes[wow_name]["colors"])
        if themes: return dict(next(iter(themes.values()))["colors"])
    except Exception:
        pass
    return dict(WOW_DEFAULT_GRAYSCALE)

def _hex_rgb(h):
    h = str(h or "#3A3A3A").lstrip("#")
    return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)) if len(h)==6 else (58,58,58)

def _rgb_hex(r, g, b):
    return f"#{max(0,min(255,int(round(r)))):02X}{max(0,min(255,int(round(g)))):02X}{max(0,min(255,int(round(b)))):02X}"

def _lerp_hex(c1, c2, t):
    r1, g1, b1 = _hex_rgb(c1)
    r2, g2, b2 = _hex_rgb(c2)
    return _rgb_hex(r1 + (r2 - r1)*t, g1 + (g2 - g1)*t, b1 + (b2 - b1)*t)

def _lum(h):
    r, g, b = [c/255.0 for c in _hex_rgb(h)]
    return 0.2126*r + 0.7152*g + 0.0722*b

def _tint_titlebar(root, cap_hex, txt_hex, reset=False):
    if sys.platform != "win32": return
    try:
        import ctypes
        dwm, u32 = ctypes.windll.dwmapi, ctypes.windll.user32
        hwnd = u32.GetParent(root.winfo_id()) or root.winfo_id()
        if reset:
            v = ctypes.c_uint32(0xFFFFFFFF)
            dwm.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(v), 4)
            dwm.DwmSetWindowAttribute(hwnd, 36, ctypes.byref(v), 4)
        else:
            r, g, b = _hex_rgb(cap_hex)
            tr, tg, tb = _hex_rgb(txt_hex)
            vc = ctypes.c_uint32((b<<16)|(g<<8)|r)
            vt = ctypes.c_uint32((tb<<16)|(tg<<8)|tr)
            dwm.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(vc), 4)
            dwm.DwmSetWindowAttribute(hwnd, 36, ctypes.byref(vt), 4)
    except Exception:
        pass

def apply_gui_skin(root, mode=None):
    """Apply No Skin or a pure theme-interpolated 5-color ramp with zero stray default grays."""
    if mode is None or isinstance(mode, str):
        if isinstance(mode, str):
            enabled = (mode == "WoW Theme")
        else:
            enabled = getattr(root, "_gui_skin_enabled", None)
            if enabled is None:
                enabled = (load_gui_skin_mode() == "WoW Theme")
    else:
        enabled = bool(mode)
    root._gui_skin_enabled = enabled
    root._gui_skin_mode = "WoW Theme" if enabled else "No Skin"

    if not enabled:
        surface, control, active, well, text, muted_text, border = "#F0F0F0", "#E1E1E1", "#444444", "#FFFFFF", "#000000", "#000000", "#B8B8B8"
        fg_active, link_fg, warn_fg = "#FFFFFF", "#1A66CC", "#B45309"
        _tint_titlebar(root, surface, text, reset=True)
    else:
        raw = get_selected_wow_theme_palette()
        r_dark, r_pri, r_sec, r_acc1, r_acc2 = raw["dark"], raw["primary"], raw["secondary"], raw["accent1"], raw["accent2"]
        # Pure theme-interpolated ramp: every tone is blended from the theme's own 5 colors (zero default gray/white)
        surface = _lerp_hex(r_dark, r_pri, 0.72)
        while _lum(surface) < 0.14: surface = _lerp_hex(surface, r_sec, 0.25)
        while _lum(surface) > 0.78: surface = _lerp_hex(surface, r_dark, 0.25)

        control = _lerp_hex(surface, r_sec, 0.42)
        if abs(_lum(control) - _lum(surface)) < 0.06:
            control = _lerp_hex(surface, r_acc1 if _lum(surface) < 0.5 else r_dark, 0.24)

        active = _lerp_hex(control, r_acc1, 0.62)
        if abs(_lum(active) - _lum(control)) < 0.12:
            active = _lerp_hex(control, r_acc2 if _lum(control) < 0.5 else r_dark, 0.38)

        well = _lerp_hex(r_dark, surface, 0.35) if _lum(surface) < 0.5 else _lerp_hex(r_acc2, surface, 0.25)
        border = _lerp_hex(surface, r_sec, 0.65)
        text = _lerp_hex(r_acc2, surface, 0.08) if _lum(surface) < 0.46 else _lerp_hex(r_dark, surface, 0.08)
        muted_text = _lerp_hex(text, control, 0.22)
        fg_active = _lerp_hex(r_dark, active, 0.08) if _lum(active) > 0.46 else _lerp_hex(r_acc2, active, 0.08)
        link_fg = _lerp_hex(r_acc1, r_acc2, 0.45) if _lum(surface) < 0.46 else _lerp_hex(r_pri, r_dark, 0.45)
        warn_fg = _lerp_hex(r_acc1, r_acc2, 0.60) if _lum(surface) < 0.46 else _lerp_hex(r_sec, r_dark, 0.55)
        _tint_titlebar(root, surface, text, reset=False)

    try:
        from ornata_gui_theme import TOGGLE_BAR_STYLE
        TOGGLE_BAR_STYLE.update({
            "bg": control, "unselected_bg": control,
            "active_bg": active, "selected_bg": active,
            "fg": muted_text, "unselected_fg": muted_text,
            "active_fg": fg_active, "selected_fg": fg_active,
            "border": border, "outline": border,
        })
    except Exception:
        pass

    try:
        st = ttk.Style(root)
        st.theme_use("vista" if (not enabled and "vista" in st.theme_names()) else "clam")
        if enabled:
            st.configure("TCombobox", fieldbackground=well, background=control, foreground=text, arrowcolor=text, bordercolor=border, lightcolor=border, darkcolor=well)
            st.map("TCombobox", fieldbackground=[("readonly", well)], foreground=[("readonly", text)], selectbackground=[("readonly", well)], selectforeground=[("readonly", text)])
            st.configure("Horizontal.TScale", background=surface, troughcolor=well, bordercolor=border, lightcolor=active, darkcolor=border)
            st.configure("Vertical.TScrollbar", background=control, troughcolor=well, arrowcolor=text, bordercolor=border)
    except Exception:
        pass

    seen = set()
    def _walk(w):
        if w is None or id(w) in seen: return
        seen.add(id(w))
        try:
            if not w.winfo_exists(): return
        except Exception: return
        cls = w.winfo_class()
        try:
            if cls in ("Tk", "Toplevel", "Frame"):
                is_div = str(w.cget("height") or "") == "2" or str(w.cget("width") or "") == "2"
                w.configure(bg=(border if is_div else surface))
            elif cls == "LabelFrame":
                w.configure(bg=surface, fg=text, highlightbackground=border, highlightcolor=border)
                lw = getattr(w, "_guide_hdr", None)
                if lw is not None: _walk(lw)
            elif cls == "Label":
                t_str = str(w.cget("text") or "")
                w.configure(bg=surface)
                if t_str == "(?)": w.configure(fg=link_fg)
                elif getattr(w, "_is_warning_label", False): w.configure(fg=warn_fg)
                else: w.configure(fg=text)
            elif cls == "Button":
                latched = (str(w.cget("relief")) == "sunken")
                w.configure(
                    bg=(active if latched else control),
                    fg=(fg_active if latched else text),
                    activebackground=active, activeforeground=fg_active,
                    disabledforeground=_lerp_hex(text, control, 0.45),
                    highlightbackground=surface,
                )
            elif cls in ("Entry", "Spinbox"):
                w.configure(bg=well, fg=text, insertbackground=text, selectbackground=active, selectforeground=fg_active, buttonbackground=control, highlightbackground=border, highlightcolor=active)
            elif cls == "Listbox":
                w.configure(bg=well, fg=text, selectbackground=active, selectforeground=fg_active, highlightbackground=border)
            elif cls == "Scrollbar":
                w.configure(bg=control, troughcolor=well, activebackground=active, highlightbackground=border)
            elif cls == "Canvas" and not getattr(w, "_is_color_swatch", False):
                w.configure(bg=surface, highlightbackground=surface)
                sb = getattr(w, "_seg_bar", None)
                if sb is not None and callable(getattr(sb, "draw", None)): sb.draw()
                for iid in w.find_all():
                    if w.type(iid) == "rectangle": w.itemconfigure(iid, fill=well, outline=border)
                    elif w.type(iid) == "line": w.itemconfigure(iid, fill=text)
        except Exception:
            pass
        for ch in w.winfo_children():
            _walk(ch)

    _walk(root)
    for e in (getattr(root, "_drawers", None) or {}).values():
        if e and e.get("outer") is not None:
            _walk(e["outer"])
