#!/usr/bin/env python3
"""Centralized window presentation and top-level window launchers."""

import sys
import tkinter as tk

def _get_win32_top_hwnd(win):
    import ctypes
    u32 = ctypes.windll.user32
    try:
        frame_hex = win.wm_frame()
        if frame_hex and frame_hex != "0x0":
            return int(frame_hex, 16)
    except Exception:
        pass
    return u32.GetParent(win.winfo_id()) or win.winfo_id()

def _disable_win32_dwm_anim(win):
    if sys.platform != "win32":
        return
    try:
        import ctypes
        dwm = getattr(ctypes.windll, "dwmapi", None)
        hwnd = _get_win32_top_hwnd(win)
        if dwm is not None and not getattr(win, "_dwm_no_anim", False):
            val = ctypes.c_int(1)
            dwm.DwmSetWindowAttribute(hwnd, 3, ctypes.byref(val), ctypes.sizeof(val))
            win._dwm_no_anim = True
    except Exception:
        pass

def atomic_reveal_window(win):
    """Deiconify and paint all widgets/canvases while alpha=0 so DWM never shows a blank canvas."""
    if win is None:
        return
    try:
        if not win.winfo_exists():
            return
        win.update_idletasks()
        _disable_win32_dwm_anim(win)
        if sys.platform == "win32":
            import ctypes
            u32 = ctypes.windll.user32
            hwnd = _get_win32_top_hwnd(win)
            GWL_EXSTYLE = -20
            WS_EX_LAYERED = 0x00080000
            LWA_ALPHA = 0x00000002
            orig_ex = u32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            u32.SetWindowLongW(hwnd, GWL_EXSTYLE, orig_ex | WS_EX_LAYERED)
            u32.SetLayeredWindowAttributes(hwnd, 0, 0, LWA_ALPHA)
            if win.state() == "withdrawn":
                win.deiconify()
            win.update()
            u32.SetLayeredWindowAttributes(hwnd, 0, 255, LWA_ALPHA)
        else:
            if win.state() == "withdrawn":
                win.deiconify()
            win.update_idletasks()
    except Exception:
        try:
            if win.state() == "withdrawn":
                win.deiconify()
        except Exception:
            pass

def create_docked_toplevel(root, title=""):
    """Create a Toplevel that stays withdrawn from frame 0 so it never flashes at (0,0)."""
    win = tk.Toplevel(root)
    win.withdraw()
    if title:
        win.title(title)
    _disable_win32_dwm_anim(win)
    return win

def bind_group_raise(win, root=None):
    """Bring all open windows in the 3-window group forward when any one of them is activated."""
    if win is None or getattr(win, "_group_raise_bound", False):
        return
    win._group_raise_bound = True
    rw = root if root is not None else (win if win.master is None else win.master)

    def _raise_group(event=None):
        try:
            if event is not None and event.widget is not win:
                return
            if not win.winfo_exists() or not rw.winfo_exists():
                return
            if win.grab_current() is not None:
                return
            import time
            now = time.monotonic()
            if now - getattr(rw, "_group_raise_ts", 0.0) < 0.25:
                return
            rw._group_raise_ts = now
            siblings = [w for w in ([rw] + list(getattr(rw, "_docked_children", []))) if w is not win and w.winfo_exists() and w.state() == "normal"]
            if not siblings:
                return
            if sys.platform == "win32":
                import ctypes
                from ctypes import wintypes
                u32 = ctypes.windll.user32
                u32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
                flags = 0x0002 | 0x0001 | 0x0010  # SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE
                anchor_hwnd = wintypes.HWND(_get_win32_top_hwnd(win))
                for w in siblings:
                    sib_hwnd = wintypes.HWND(_get_win32_top_hwnd(w))
                    u32.SetWindowPos(sib_hwnd, anchor_hwnd, 0, 0, 0, 0, flags)
                    anchor_hwnd = sib_hwnd
            else:
                for w in siblings:
                    w.lift()
                win.lift()
        except Exception:
            pass

    win.bind("<FocusIn>", _raise_group, add="+")
    win.bind("<Button-1>", _raise_group, add="+")
def present_main_window(root, hide_to_tray_fn=None):
    """Pre-render the main window and reveal it in front of all other windows."""
    bind_group_raise(root, root)
    if "--minimized" in sys.argv:
        root.withdraw()
        if callable(hide_to_tray_fn):
            root.after(50, hide_to_tray_fn)
        return

    root.update_idletasks()
    rw = root.winfo_width() if root.winfo_width() > 1 else root.winfo_reqwidth()
    rh = root.winfo_height() if root.winfo_height() > 1 else root.winfo_reqheight()
    sx = max(0, (root.winfo_screenwidth() - rw) // 2)
    sy = max(0, (root.winfo_screenheight() - rh) // 2)
    root.geometry(f"+{sx}+{sy}")
    root.update_idletasks()
    atomic_reveal_window(root)
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes
            u32 = ctypes.windll.user32
            k32 = ctypes.windll.kernel32
            u32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
            u32.SetForegroundWindow.argtypes = [wintypes.HWND]
            hwnd = wintypes.HWND(_get_win32_top_hwnd(root))
            fg = u32.GetForegroundWindow()
            cur_tid = k32.GetCurrentThreadId()
            fg_tid = u32.GetWindowThreadProcessId(fg, None) if fg else 0
            attached = bool(fg_tid and fg_tid != cur_tid and u32.AttachThreadInput(fg_tid, cur_tid, True))
            try:
                flags = 0x0001 | 0x0002 | 0x0040  # SWP_NOSIZE | SWP_NOMOVE | SWP_SHOWWINDOW
                u32.SetWindowPos(hwnd, wintypes.HWND(-1), 0, 0, 0, 0, flags)
                u32.SetWindowPos(hwnd, wintypes.HWND(-2), 0, 0, 0, 0, flags)
                u32.BringWindowToTop(hwnd)
                u32.SetForegroundWindow(hwnd)
            finally:
                if attached:
                    u32.AttachThreadInput(fg_tid, cur_tid, False)
        except Exception:
            root.lift()
    else:
        root.lift()
    root.focus_force()

def attach_modal_parent_dim(dialog, parent):
    """Mute/disable parent window controls and dim parent while a modal sub-dialog is open."""
    if dialog is None or parent is None:
        return
    try:
        top_parent = parent.winfo_toplevel()
    except Exception:
        return
    if top_parent is None or top_parent is dialog:
        return
    # Only dim/mute child windows (Custom Effects / Macros), not the primary Tk root
    if getattr(top_parent, "master", None) is None:
        return
    if getattr(dialog, "_modal_dim_attached", False):
        return
    dialog._modal_dim_attached = True

    saved_states = []
    def _walk_disable(w):
        for ch in w.winfo_children():
            if ch is dialog:
                continue
            try:
                cur_state = str(ch.cget("state"))
                if cur_state != "disabled":
                    saved_states.append((ch, cur_state))
                    ch.configure(state="disabled")
            except Exception:
                pass
            _walk_disable(ch)

    _walk_disable(top_parent)
    try:
        top_parent.attributes("-alpha", 0.74)
    except Exception:
        pass

    restored = [False]
    def _restore(event=None):
        if event is not None and event.widget is not dialog:
            return
        if restored[0]:
            return
        restored[0] = True
        try:
            if top_parent.winfo_exists():
                top_parent.attributes("-alpha", 1.0)
        except Exception:
            pass
        for w, st in saved_states:
            try:
                if w.winfo_exists():
                    w.configure(state=st)
            except Exception:
                pass

    dialog.bind("<Destroy>", _restore, add="+")

def reveal_child_window(win, root=None):
    """Ensure a docked child window is visible without extra topmost toggles."""
    atomic_reveal_window(win)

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


_orig_toplevel_grab_set = tk.Toplevel.grab_set
def _dimming_grab_set(self):
    try:
        attach_modal_parent_dim(self, getattr(self, "master", None))
    except Exception:
        pass
    return _orig_toplevel_grab_set(self)
tk.Toplevel.grab_set = _dimming_grab_set
