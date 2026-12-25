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

def mount_inline_custom_editor(parent, title=""):
    """Mount Add/Edit Palette or WoW Theme inline inside Custom Effects above Start/Stop, matching section width."""
    ce_host = getattr(parent, "_ce_main_frame", None)
    upper_frames = getattr(parent, "_ce_upper_frames", None)
    anchor = getattr(parent, "_ce_footer_anchor", None)
    if ce_host is not None and upper_frames and parent is not None and parent.winfo_exists() and ce_host.winfo_exists():
        old_inline = getattr(parent, "_ce_active_inline", None)
        if old_inline is not None:
            try:
                old_inline.destroy()
            except Exception:
                pass
        orig_title = "Razer Ornata V3 X - Custom Effects"
        try:
            orig_title = parent.title() or orig_title
        except Exception:
            pass

        saved_upper = []
        for ch in upper_frames:
            try:
                if ch.winfo_exists() and ch.winfo_manager() == "pack":
                    saved_upper.append((ch, dict(ch.pack_info())))
                    ch.pack_forget()
            except Exception:
                pass

        if title:
            try:
                parent.title(title)
            except Exception:
                pass

        holder = tk.Frame(ce_host)
        if anchor is not None and anchor.winfo_exists():
            holder.pack(fill="x", pady=0, before=anchor)
        else:
            holder.pack(fill="x", pady=0)
        parent._ce_active_inline = holder
        _orig_destroy = holder.destroy
        _restored = [False]

        def _restore_and_destroy():
            if not _restored[0]:
                _restored[0] = True
                parent._ce_active_inline = None
                try:
                    if parent.winfo_exists():
                        parent.title(orig_title)
                except Exception:
                    pass
                try:
                    _orig_destroy()
                except Exception:
                    pass
                for w, pinfo in saved_upper:
                    try:
                        if w.winfo_exists():
                            pinfo.pop("in", None)
                            if anchor is not None and anchor.winfo_exists():
                                pinfo["before"] = anchor
                            w.pack(**pinfo)
                    except Exception:
                        pass
            else:
                try:
                    _orig_destroy()
                except Exception:
                    pass

        holder.destroy = _restore_and_destroy
        return holder

    dlg = tk.Toplevel(parent)
    dlg.withdraw()
    if title:
        dlg.title(title)
    dlg.transient(parent)
    dlg.grab_set()
    from ornata_gui_utils import _style_and_scale_popup_editor
    dlg.after(10, lambda d=dlg: _style_and_scale_popup_editor(d) if d.winfo_exists() else None)
    return dlg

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


