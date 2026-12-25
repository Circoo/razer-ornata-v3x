#!/usr/bin/env python3
"""Unified protected-preset vs. user-added item ordering and muted-grey styling."""

PRESET_FG_BUILTIN = "#666666"
PRESET_FG_CUSTOM = "#000000"

def preset_foreground(is_custom):
    return PRESET_FG_CUSTOM if is_custom else PRESET_FG_BUILTIN

def sort_custom_first(items, is_custom_fn):
    custom_items = [x for x in items if is_custom_fn(x)]
    builtin_items = [x for x in items if not is_custom_fn(x)]
    return custom_items + builtin_items

def style_preset_widget(widget, is_custom, index=None):
    fg = preset_foreground(is_custom)
    try:
        if index is not None and widget.winfo_class() == "Listbox":
            widget.itemconfig(index, fg=fg)
        else:
            widget.configure(foreground=fg)
    except Exception:
        pass

def bind_preset_combobox(combo, is_custom_fn):
    """Color individual rows inside a ttk.Combobox popdown Listbox (black for custom, #666666 for protected presets)."""
    def _color_popdown(_ev=None):
        try:
            pop = combo.tk.eval(f"ttk::combobox::PopdownWindow {combo}")
            lb = combo.nametowidget(f"{pop}.f.l")
            items = combo.cget("values") or ()
            for idx, item in enumerate(items):
                style_preset_widget(lb, bool(is_custom_fn(item)), index=idx)
        except Exception:
            pass
    combo.bind("<Button-1>", lambda _e: combo.after(1, _color_popdown), add="+")
    combo.bind("<Down>", lambda _e: combo.after(1, _color_popdown), add="+")
    combo.bind("<KeyRelease>", lambda _e: combo.after(1, _color_popdown), add="+")
    combo.bind("<<ComboboxSelected>>", lambda _e: combo.after(1, _color_popdown), add="+")
    combo._color_preset_popdown = _color_popdown
