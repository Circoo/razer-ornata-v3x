#!/usr/bin/env python3
"""Dedicated 5-slot GUI skinning engine (Dark, Primary, Secondary, Accent 1, Accent 2)."""

from tkinter import ttk

WOW_DEFAULT_GRAYSCALE = {
    "dark": "#181818",
    "primary": "#383838",
    "secondary": "#565656",
    "accent1": "#C0C0C0",
    "accent2": "#FFFFFF",
}

def _luminance(hex_color):
    h = str(hex_color or "#383838").lstrip("#")
    if len(h) != 6:
        return 0.25
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def _contrast_fg(bg_hex, dark="#111111", light="#FFFFFF"):
    return dark if _luminance(bg_hex) > 0.45 else light

def apply_gui_skin(root, palette=None):
    """Apply a cohesive 5-slot (dark, primary, secondary, accent1, accent2) skin across all panels."""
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

    fg_primary = _contrast_fg(primary, "#111111", accent2)
    fg_secondary = _contrast_fg(secondary, "#111111", accent2)
    fg_accent1 = _contrast_fg(accent1, "#111111", accent2)
    fg_dark = _contrast_fg(dark, "#111111", accent2)
    link_fg = "#7CC4FF" if _luminance(primary) < 0.45 else "#1a66cc"
    warn_fg = "#FBBF24" if _luminance(primary) < 0.45 else "#b45309"

    root._active_gui_skin = pal

    # 1. Update ALL SegmentedBar toggle style keys so both active and inactive labels are crisp
    try:
        from ornata_gui_theme import TOGGLE_BAR_STYLE
        TOGGLE_BAR_STYLE.update({
            "bg": dark,
            "unselected_bg": dark,
            "active_bg": accent1,
            "selected_bg": accent1,
            "fg": fg_dark,
            "unselected_fg": fg_dark,
            "active_fg": fg_accent1,
            "selected_fg": fg_accent1,
            "border": secondary,
            "outline": secondary,
        })
    except Exception:
        pass

    # 2. Style ttk widgets cleanly under clam theme
    try:
        st = ttk.Style(root)
        st.theme_use("clam")
        st.configure(
            "TCombobox",
            fieldbackground=dark,
            background=secondary,
            foreground=fg_dark,
            arrowcolor=fg_secondary,
            bordercolor=secondary,
            lightcolor=secondary,
            darkcolor=dark,
            padding=3,
        )
        st.map(
            "TCombobox",
            fieldbackground=[("readonly", dark), ("disabled", primary)],
            foreground=[("readonly", fg_dark), ("disabled", secondary)],
            selectbackground=[("readonly", dark)],
            selectforeground=[("readonly", fg_dark)],
        )
        st.configure(
            "Horizontal.TScale",
            background=primary,
            troughcolor=dark,
            bordercolor=secondary,
            lightcolor=accent1,
            darkcolor=secondary,
            sliderthickness=14,
        )
        st.configure(
            "Vertical.TScrollbar",
            background=secondary,
            troughcolor=dark,
            arrowcolor=fg_secondary,
            bordercolor=dark,
        )
    except Exception:
        pass

    # 3. Walk every widget in root, drawers, and labelwidgets
    def _walk(w):
        cls = w.winfo_class()
        try:
            if cls in ("Tk", "Toplevel", "Frame"):
                if str(w.cget("height") or "") == "2" or str(w.cget("width") or "") == "2":
                    w.configure(bg=secondary)
                else:
                    w.configure(bg=primary)
            elif cls == "LabelFrame":
                w.configure(bg=primary, fg=fg_primary, highlightbackground=secondary, highlightcolor=secondary)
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
                w.configure(
                    bg=(accent1 if latched else secondary),
                    fg=(fg_accent1 if latched else fg_secondary),
                    activebackground=accent1,
                    activeforeground=fg_accent1,
                    disabledforeground="#8E8E8E",
                    bd=1,
                    highlightthickness=1,
                    highlightbackground=secondary,
                )
            elif cls in ("Entry", "Spinbox"):
                w.configure(
                    bg=dark,
                    fg=fg_dark,
                    insertbackground=fg_dark,
                    selectbackground=accent1,
                    selectforeground=fg_accent1,
                    buttonbackground=secondary,
                    bd=1,
                    relief="solid",
                    highlightthickness=1,
                    highlightbackground=secondary,
                    highlightcolor=accent1,
                )
            elif cls == "Listbox":
                w.configure(
                    bg=dark,
                    fg=fg_dark,
                    selectbackground=accent1,
                    selectforeground=fg_accent1,
                    bd=1,
                    relief="solid",
                    highlightthickness=1,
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
