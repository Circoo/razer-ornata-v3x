#!/usr/bin/env python3
"""Dedicated 5-slot GUI skinning engine (Dark, Primary, Secondary, Accent 1, Accent 2)."""

from tkinter import ttk

WOW_DEFAULT_GRAYSCALE = {
    "dark": "#000000",
    "primary": "#404040",
    "secondary": "#808080",
    "accent1": "#C0C0C0",
    "accent2": "#FFFFFF",
}

def _luminance(hex_color):
    h = str(hex_color or "#404040").lstrip("#")
    if len(h) != 6:
        return 0.25
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def _contrast_fg(bg_hex, dark="#000000", light="#FFFFFF"):
    return dark if _luminance(bg_hex) > 0.45 else light

def apply_gui_skin(root, palette=None):
    """Apply a 5-slot (dark, primary, secondary, accent1, accent2) skin across the entire GUI."""
    pal = dict(WOW_DEFAULT_GRAYSCALE)
    if isinstance(palette, dict):
        for k in ("dark", "primary", "secondary", "accent1", "accent2"):
            if palette.get(k):
                pal[k] = palette[k]

    dark = pal["dark"]
    primary = pal["primary"]
    secondary = pal["secondary"]
    accent1 = pal["accent1"]
    accent2 = pal["accent2"]

    fg_primary = _contrast_fg(primary, dark, accent2)
    fg_secondary = _contrast_fg(secondary, dark, accent2)
    fg_accent1 = _contrast_fg(accent1, dark, accent2)
    fg_dark = _contrast_fg(dark, dark, accent2)
    link_fg = "#7cc4ff" if _luminance(primary) < 0.45 else "#1a66cc"
    warn_fg = "#fbbf24" if _luminance(primary) < 0.45 else "#b45309"

    root._active_gui_skin = pal

    # 1. Update SegmentedBar toggle colors
    try:
        from ornata_gui_theme import TOGGLE_BAR_STYLE
        TOGGLE_BAR_STYLE["bg"] = secondary
        TOGGLE_BAR_STYLE["active_bg"] = accent1
        TOGGLE_BAR_STYLE["fg"] = fg_secondary
        TOGGLE_BAR_STYLE["active_fg"] = fg_accent1
        TOGGLE_BAR_STYLE["border"] = dark
    except Exception:
        pass

    # 2. Style ttk widgets (TCombobox, TScale, TScrollbar)
    try:
        st = ttk.Style(root)
        st.theme_use("clam")
        st.configure("TCombobox", fieldbackground=dark, background=secondary, foreground=fg_dark, arrowcolor=fg_secondary, bordercolor=secondary, lightcolor=secondary, darkcolor=dark)
        st.map("TCombobox", fieldbackground=[("readonly", dark)], foreground=[("readonly", fg_dark)], selectbackground=[("readonly", accent1)], selectforeground=[("readonly", fg_accent1)])
        st.configure("Horizontal.TScale", background=primary, troughcolor=dark, bordercolor=secondary, lightcolor=accent1, darkcolor=dark)
        st.configure("Vertical.TScrollbar", background=secondary, troughcolor=dark, arrowcolor=fg_secondary, bordercolor=dark)
    except Exception:
        pass

    # 3. Walk all widgets recursively
    def _walk(w):
        cls = w.winfo_class()
        try:
            if cls in ("Tk", "Toplevel", "Frame"):
                if str(w.cget("height") or "") == "2" or str(w.cget("width") or "") == "2":
                    w.configure(bg=secondary)
                else:
                    w.configure(bg=primary)
            elif cls == "LabelFrame":
                w.configure(bg=primary, fg=fg_primary)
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
                w.configure(
                    bg=(accent1 if latched else secondary),
                    fg=(fg_accent1 if latched else fg_secondary),
                    activebackground=accent1,
                    activeforeground=fg_accent1,
                    highlightbackground=primary,
                )
            elif cls in ("Entry", "Spinbox"):
                w.configure(
                    bg=dark,
                    fg=fg_dark,
                    insertbackground=fg_dark,
                    selectbackground=accent1,
                    selectforeground=fg_accent1,
                    buttonbackground=secondary,
                )
            elif cls == "Listbox":
                w.configure(
                    bg=dark,
                    fg=fg_dark,
                    selectbackground=accent1,
                    selectforeground=fg_accent1,
                    highlightbackground=secondary,
                )
            elif cls == "Canvas":
                if getattr(w, "_is_color_swatch", False):
                    pass
                else:
                    w.configure(bg=primary, highlightbackground=primary)
                    sb = getattr(w, "_seg_bar", None)
                    if sb is not None and callable(getattr(sb, "draw", None)):
                        sb.draw()
                    # Restyle custom checkbox canvases
                    for iid in w.find_all():
                        if w.type(iid) == "rectangle":
                            w.itemconfigure(iid, fill=dark, outline=accent1)
                        elif w.type(iid) == "line":
                            w.itemconfigure(iid, fill=accent2)
        except Exception:
            pass
        for ch in w.winfo_children():
            _walk(ch)

    _walk(root)
