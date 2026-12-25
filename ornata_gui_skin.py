#!/usr/bin/env python3
"""Dedicated 5-slot GUI skinning engine: No Skin (default), Grayscale, or active WoW Theme."""

import json
import os
from tkinter import ttk

SKIN_MODES = ("No Skin", "WoW Theme")

WOW_DEFAULT_GRAYSCALE = {
    "dark": "#181818",
    "primary": "#383838",
    "secondary": "#565656",
    "accent1": "#C0C0C0",
    "accent2": "#FFFFFF",
}

NO_SKIN_PALETTE = {
    "dark": "#FFFFFF",
    "primary": "#F0F0F0",
    "secondary": "#E1E1E1",
    "accent1": "#444444",
    "accent2": "#FFFFFF",
}

def _skin_file_path():
    from ornata_gui_theme import UI_SCALE_FILE
    return os.path.join(os.path.dirname(UI_SCALE_FILE), "gui_skin.json")

def load_gui_skin_mode():
    try:
        with open(_skin_file_path(), "r", encoding="utf-8") as f:
            mode = "WoW Theme" if json.load(f).get("enabled", False) else "No Skin"
        if mode in SKIN_MODES:
            return mode
    except Exception:
        pass
    return "No Skin"

def save_gui_skin_mode(mode):
    if mode not in SKIN_MODES:
        mode = "No Skin"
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
        themes = load_wow_themes()
        if wow_name in themes and isinstance(themes[wow_name].get("colors"), dict):
            return dict(themes[wow_name]["colors"])
        if themes:
            first_key = next(iter(themes))
            return dict(themes[first_key]["colors"])
    except Exception:
        pass
    return dict(WOW_DEFAULT_GRAYSCALE)

def _luminance(hex_color):
    h = str(hex_color or "#F0F0F0").lstrip("#")
    if len(h) != 6:
        return 0.5
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def _shift_tone(h, d):
    h = str(h or "#3A3A3A").lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    if d >= 0: r, g, b = r + (255 - r) * d, g + (255 - g) * d, b + (255 - b) * d
    else: r, g, b = r * (1 + d), g * (1 + d), b * (1 + d)
    return f"#{max(0,min(255,int(round(r)))):02X}{max(0,min(255,int(round(g)))):02X}{max(0,min(255,int(round(b)))):02X}"

def _clamp_lum(h, lo, hi):
    for _ in range(12):
        l = _luminance(h)
        if l < lo: h = _shift_tone(h, 0.14)
        elif l > hi: h = _shift_tone(h, -0.14)
        else: break
    return h

def _contrast_fg(bg_hex, dark="#111111", light="#FFFFFF"):
    return dark if _luminance(bg_hex) > 0.45 else light

def _tint_titlebar(root, cap_hex, txt_hex, reset=False):
    import sys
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
            hc, ht = cap_hex.lstrip("#"), txt_hex.lstrip("#")
            vc = ctypes.c_uint32((int(hc[4:6],16)<<16)|(int(hc[2:4],16)<<8)|int(hc[0:2],16))
            vt = ctypes.c_uint32((int(ht[4:6],16)<<16)|(int(ht[2:4],16)<<8)|int(ht[0:2],16))
            dwm.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(vc), 4)
            dwm.DwmSetWindowAttribute(hwnd, 36, ctypes.byref(vt), 4)
    except Exception:
        pass

def apply_gui_skin(root, mode=None):
    """Apply 'No Skin' (default), 'Grayscale', or 'WoW Theme' across all open panels."""
    if mode is None or isinstance(mode, dict):
        mode = getattr(root, "_gui_skin_mode", None) or load_gui_skin_mode()
    if mode not in SKIN_MODES:
        mode = "No Skin"
    root._gui_skin_mode = mode

    if mode == "No Skin":
        pal = dict(NO_SKIN_PALETTE)
        is_custom = False
    elif mode == "WoW Theme":
        pal = get_selected_wow_theme_palette()
        is_custom = True
    else:
        pal = dict(WOW_DEFAULT_GRAYSCALE)
        is_custom = True

    if not is_custom:
        dark, primary, secondary, accent1, accent2 = pal["dark"], pal["primary"], pal["secondary"], pal["accent1"], pal["accent2"]
    else:
        primary = _clamp_lum(pal["primary"], 0.13, 0.82)
        dark = _clamp_lum(pal["dark"], 0.05, 0.22) if _luminance(primary) < 0.55 else _clamp_lum(pal["dark"], 0.78, 0.96)
        secondary = _clamp_lum(pal["secondary"], 0.18, 0.85)
        if abs(_luminance(secondary) - _luminance(primary)) < 0.09:
            secondary = _shift_tone(primary, 0.18 if _luminance(primary) < 0.55 else -0.18)
        accent1 = _clamp_lum(pal["accent1"], 0.22, 0.88)
        if abs(_luminance(accent1) - _luminance(secondary)) < 0.12:
            accent1 = _shift_tone(secondary, 0.26 if _luminance(secondary) < 0.55 else -0.26)
        accent2 = pal["accent2"]

    _tint_titlebar(root, primary, _contrast_fg(primary, '#111111', '#FFFFFF'), reset=(not is_custom))
    fg_primary = _contrast_fg(primary, "#000000", "#FFFFFF")
    fg_secondary = _contrast_fg(secondary, "#000000", "#FFFFFF")
    fg_accent1 = _contrast_fg(accent1, "#000000", "#FFFFFF")
    fg_dark = _contrast_fg(dark, "#000000", "#FFFFFF")
    link_fg = "#1A66CC" if not is_custom else ("#7CC4FF" if _luminance(primary) < 0.45 else "#1A66CC")
    warn_fg = "#B45309" if not is_custom else ("#FBBF24" if _luminance(primary) < 0.45 else "#B45309")

    try:
        from ornata_gui_theme import TOGGLE_BAR_STYLE
        if not is_custom:
            TOGGLE_BAR_STYLE.update({
                "bg": "#E1E1E1",
                "unselected_bg": "#E1E1E1",
                "active_bg": "#444444",
                "selected_bg": "#444444",
                "fg": "#000000",
                "unselected_fg": "#000000",
                "active_fg": "#FFFFFF",
                "selected_fg": "#FFFFFF",
                "border": "#B8B8B8",
                "outline": "#B8B8B8",
            })
        else:
            TOGGLE_BAR_STYLE.update({
                "bg": secondary,
                "unselected_bg": secondary,
                "active_bg": accent1,
                "selected_bg": accent1,
                "fg": fg_secondary,
                "unselected_fg": fg_secondary,
                "active_fg": fg_accent1,
                "selected_fg": fg_accent1,
                "border": dark,
                "outline": dark,
            })
    except Exception:
        pass

    try:
        st = ttk.Style(root)
        if not is_custom:
            st.theme_use("vista" if "vista" in st.theme_names() else "clam")
        else:
            st.theme_use("clam")
            st.configure("TCombobox", fieldbackground=dark, background=secondary, foreground=fg_dark, arrowcolor=fg_secondary, bordercolor=secondary)
            st.map("TCombobox", fieldbackground=[("readonly", dark)], foreground=[("readonly", fg_dark)], selectbackground=[("readonly", dark)], selectforeground=[("readonly", fg_dark)])
            st.configure("Horizontal.TScale", background=primary, troughcolor=dark, bordercolor=secondary, lightcolor=accent1, darkcolor=secondary)
            st.configure("Vertical.TScrollbar", background=secondary, troughcolor=dark, arrowcolor=fg_secondary, bordercolor=dark)
    except Exception:
        pass

    def _walk(w):
        cls = w.winfo_class()
        try:
            if cls in ("Tk", "Toplevel", "Frame"):
                if str(w.cget("height") or "") == "2" or str(w.cget("width") or "") == "2":
                    w.configure(bg=("#B8B8B8" if not is_custom else secondary))
                else:
                    w.configure(bg=primary)
            elif cls == "LabelFrame":
                w.configure(bg=primary, fg=fg_primary)
                lw = getattr(w, "_guide_hdr", None)
                if lw is not None and lw.winfo_exists():
                    _walk(lw)
            elif cls == "Label":
                txt = str(w.cget("text") or "")
                w.configure(bg=primary)
                if txt == "(?)":
                    w.configure(fg=link_fg)
                elif getattr(w, "_is_warning_label", False):
                    w.configure(fg=warn_fg)
                else:
                    w.configure(fg=fg_primary)
            elif cls == "Button":
                latched = (str(w.cget("relief")) == "sunken")
                if not is_custom:
                    w.configure(
                        bg=("#444444" if latched else "#E1E1E1"),
                        fg=("#FFFFFF" if latched else "#000000"),
                        activebackground=("#333333" if latched else "#D5D5D5"),
                        activeforeground=("#FFFFFF" if latched else "#000000"),
                    )
                else:
                    w.configure(
                        bg=(accent1 if latched else secondary),
                        fg=(fg_accent1 if latched else fg_secondary),
                        activebackground=accent1,
                        activeforeground=fg_accent1,
                    )
            elif cls in ("Entry", "Spinbox"):
                w.configure(bg=dark, fg=fg_dark, insertbackground=fg_dark, selectbackground=accent1, selectforeground=fg_accent1)
            elif cls == "Listbox":
                w.configure(bg=dark, fg=fg_dark, selectbackground=accent1, selectforeground=fg_accent1)
            elif cls == "Canvas":
                if not getattr(w, "_is_color_swatch", False):
                    w.configure(bg=primary, highlightbackground=primary)
                    sb = getattr(w, "_seg_bar", None)
                    if sb is not None and callable(getattr(sb, "draw", None)):
                        sb.draw()
                    for iid in w.find_all():
                        if w.type(iid) == "rectangle":
                            w.itemconfigure(iid, fill=("#FFFFFF" if not is_custom else dark), outline=("#888888" if not is_custom else accent1))
                        elif w.type(iid) == "line":
                            w.itemconfigure(iid, fill=("#111111" if not is_custom else accent2))
        except Exception:
            pass
        for ch in w.winfo_children():
            _walk(ch)

    _walk(root)
    for e in (getattr(root, "_drawers", None) or {}).values():
        if e and e.get("outer") is not None:
            _walk(e["outer"])
