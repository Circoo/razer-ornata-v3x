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
    """Color individual rows inside a ttk.Combobox popdown Listbox via Tcl itemconfigure."""
    def _color_popdown(_ev=None):
        try:
            pop = combo.tk.eval(f"ttk::combobox::PopdownWindow {combo}")
            lb_path = f"{pop}.f.l"
            items = combo.cget("values") or ()
            for idx, item in enumerate(items):
                fg = preset_foreground(bool(is_custom_fn(item)))
                combo.tk.call(lb_path, "itemconfigure", idx, "-foreground", fg)
        except Exception:
            pass
    def _schedule(_ev=None):
        _color_popdown()
        combo.after(10, _color_popdown)
        combo.after(50, _color_popdown)
    combo.bind("<Button-1>", _schedule, add="+")
    combo.bind("<ButtonRelease-1>", _schedule, add="+")
    combo.bind("<Down>", _schedule, add="+")
    combo.bind("<KeyRelease>", _schedule, add="+")
    combo.bind("<<ComboboxSelected>>", _schedule, add="+")
    combo._color_preset_popdown = _color_popdown
