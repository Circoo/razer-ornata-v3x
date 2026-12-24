#!/usr/bin/env python3
"""Centralized window presentation, off-screen pre-rendering, and top-level window launchers."""

import sys


def present_main_window(root, hide_to_tray_fn=None):
    """Pre-render the main window off-screen and reveal it in a single atomic pass."""
    if "--minimized" in sys.argv:
        root.withdraw()
        if callable(hide_to_tray_fn):
            root.after(50, hide_to_tray_fn)
        return

    root.geometry("+-10000+-10000")
    root.deiconify()
    root.update()

    if callable(getattr(root, "_dock_reflow", None)):
        root._dock_reflow()
    root.update()

    rw = root.winfo_width() if root.winfo_width() > 1 else root.winfo_reqwidth()
    rh = root.winfo_height() if root.winfo_height() > 1 else root.winfo_reqheight()
    sx = max(0, (root.winfo_screenwidth() - rw) // 2)
    sy = max(0, (root.winfo_screenheight() - rh) // 2)
    root.geometry(f"+{sx}+{sy}")
    root.lift()
    root.focus_force()


def prepare_child_window(win):
    """Keep a newly created Toplevel off-screen and withdrawn until its widgets are built."""
    try:
        win.withdraw()
        win.geometry("+-10000+-10000")
    except Exception:
        pass
    return win


def reveal_child_window(win, root=None):
    """Flush layout and docking off-screen, then reveal the finished child window once."""
    if win is None:
        return
    try:
        if not win.winfo_exists():
            return
        win.update_idletasks()
        master = root if root is not None else win.master
        if master is not None and callable(getattr(master, "_dock_reflow", None)):
            master._dock_reflow()
        win.deiconify()
        win.lift()
    except Exception:
        pass


def open_custom_effects_window(
    root,
    get_current_color,
    get_backlight_state,
    get_brightness,
    on_custom_effect_applied,
):
    """Launch or focus the Custom Effects window via the unified UI path."""
    from ornata_gui_custom_effects_ui import open_custom_effects
    return open_custom_effects(
        root,
        get_current_color,
        get_backlight_state,
        get_brightness,
        on_custom_effect_applied,
    )


def open_macros_window(root, refresh_status_callback=None):
    """Launch or focus the Macros window via the unified UI path."""
    from ornata_gui_macros_ui import open_macros_manager
    return open_macros_manager(root, refresh_status_callback)
