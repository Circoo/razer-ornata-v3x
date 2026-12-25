#!/usr/bin/env python3
"""Uniform inline section mounting helper for Custom Effects, Macros, and Main windows."""

import tkinter as tk


def mount_inline_section(host_frame, replace_widgets, before_widget=None, parent_window=None, title=None, pady=(0, 4)):
    """Hide `replace_widgets` and pack an inline container before `before_widget`; restore on `.destroy()`."""
    if host_frame is None or not host_frame.winfo_exists():
        return None
    if parent_window is not None:
        old = getattr(parent_window, "_active_inline_section", None)
        if old is not None:
            try:
                old.destroy()
            except Exception:
                pass

    orig_title = None
    if parent_window is not None and title:
        try:
            orig_title = parent_window.title()
            parent_window.title(title)
        except Exception:
            pass

    saved = []
    for w in replace_widgets:
        try:
            if w is not None and w.winfo_exists() and w.winfo_manager() == "pack":
                saved.append((w, dict(w.pack_info())))
                w.pack_forget()
        except Exception:
            pass

    holder = tk.Frame(host_frame)
    if before_widget is not None and before_widget.winfo_exists():
        holder.pack(fill="x", pady=pady, before=before_widget)
    else:
        holder.pack(fill="x", pady=pady)

    if parent_window is not None:
        parent_window._active_inline_section = holder
        parent_window._ce_active_inline = holder

    orig_destroy = holder.destroy
    restored = [False]

    def _restore_and_destroy():
        if not restored[0]:
            restored[0] = True
            if parent_window is not None:
                if getattr(parent_window, "_active_inline_section", None) is holder:
                    parent_window._active_inline_section = None
                if getattr(parent_window, "_ce_active_inline", None) is holder:
                    parent_window._ce_active_inline = None
                if orig_title:
                    try:
                        if parent_window.winfo_exists():
                            parent_window.title(orig_title)
                    except Exception:
                        pass
            try:
                orig_destroy()
            except Exception:
                pass
            for w, pinfo in saved:
                try:
                    if w.winfo_exists():
                        pinfo.pop("in", None)
                        pinfo.pop("after", None)
                        if before_widget is not None and before_widget.winfo_exists():
                            pinfo["before"] = before_widget
                        w.pack(**pinfo)
                except Exception:
                    pass
        else:
            try:
                orig_destroy()
            except Exception:
                pass

    holder.destroy = _restore_and_destroy
    return holder
