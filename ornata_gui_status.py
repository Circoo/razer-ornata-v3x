import tkinter as tk

_ACTIVE_ROOT = None

def _describe_widget_click(w, x=0):
    if w is None:
        return None
    cls = ""
    try:
        cls = w.winfo_class()
    except Exception:
        return None

    if cls in ("Button", "TButton"):
        txt = str(w.cget("text") or "").strip()
        return f"Clicked: {txt}" if txt else None

    if cls in ("Checkbutton", "TCheckbutton"):
        txt = str(w.cget("text") or "").strip()
        if not txt and getattr(w, "master", None) is not None:
            for sib in w.master.winfo_children():
                if sib is not w and sib.winfo_class() in ("Label", "TLabel"):
                    txt = str(sib.cget("text") or "").strip()
                    if txt:
                        break
        txt = txt.replace(" (Off recommended)", "").strip()
        return f"Toggled: {txt}" if txt else None

    if cls == "Canvas":
        seg = getattr(w, "_seg_bar", None)
        if seg is not None and getattr(seg, "options", None):
            try:
                width = max(1, w.winfo_width())
                idx = max(0, min(len(seg.options) - 1, int(x / (width / len(seg.options)))))
                return f"Selected: {seg.options[idx]}"
            except Exception:
                pass
        return None

    if cls in ("Label", "TLabel"):
        custom_desc = getattr(w, "_status_label", None)
        if custom_desc:
            return custom_desc
        parent = getattr(w, "master", None)
        if parent is not None:
            for sib in parent.winfo_children():
                if sib is not w and sib.winfo_class() in ("Checkbutton", "TCheckbutton"):
                    txt = str(w.cget("text") or "").strip()
                    txt = txt.replace(" (Off recommended)", "").strip()
        return f"Toggled: {txt}" if txt else None
    return None

def register_status_root(root, status_var):
    global _ACTIVE_ROOT
    _ACTIVE_ROOT = root
    root._status_var = status_var
    root.update_status = lambda msg: set_status(msg, root)

    import time

    def _on_global_click(ev):
        desc = _describe_widget_click(ev.widget, getattr(ev, "x", 0))
        if desc:
            root._status_lock_until = time.monotonic() + 0.35
            set_status(desc, root, force=True)

    root.bind_all("<Button-1>", _on_global_click, add="+")
    root.bind_class("Button", "<Button-1>", _on_global_click, add="+")
    root.bind_class("TButton", "<Button-1>", _on_global_click, add="+")
    _install_messagebox_hooks(root)

def set_status(message, root=None, force=False):
    import time
    target = root if root is not None else _ACTIVE_ROOT
    if target is None:
        return
    if not force and time.monotonic() < getattr(target, "_status_lock_until", 0.0):
        return
    sv = getattr(target, "_status_var", None)
    if sv is not None:
        sv.set(str(message))

def _install_messagebox_hooks(root):
    import time
    from tkinter import messagebox as _mb
    if getattr(_mb, "_ornata_hooked", False):
        return
    _mb._ornata_hooked = True

    _orig_yesno = _mb.askyesno
    def _wrapped_yesno(*a, **kw):
        res = _orig_yesno(*a, **kw)
        root._status_lock_until = time.monotonic() + 0.5
        set_status("Clicked: Yes" if res else "Clicked: No", root, force=True)
        return res
    _mb.askyesno = _wrapped_yesno

    _orig_okcancel = _mb.askokcancel
    def _wrapped_okcancel(*a, **kw):
        res = _orig_okcancel(*a, **kw)
        root._status_lock_until = time.monotonic() + 0.5
        set_status("Clicked: OK" if res else "Clicked: Cancel", root, force=True)
        return res
    _mb.askokcancel = _wrapped_okcancel

    def _format_alert(kind, a, kw):
        title = str(kw.get("title") if "title" in kw else (a[0] if len(a) >= 1 else "")).strip()
        msg = str(kw.get("message") if "message" in kw else (a[1] if len(a) >= 2 else title)).strip()
        clean = " ".join(part.strip() for part in msg.splitlines() if part.strip())
        if not clean:
            clean = title or "Notice"
        prefix = "Error" if kind == "showerror" else ("Warning" if kind == "showwarning" else "Info")
        if title and title not in ("Razer Ornata V3 X", prefix) and not clean.startswith(title):
            return f"{prefix} ({title}): {clean}"
        return f"{prefix}: {clean}"

    for _fn_name in ("showinfo", "showwarning", "showerror"):
        def _make_inline_alert(kind):
            def _wrapped(*a, **kw):
                target = root if root is not None else _ACTIVE_ROOT
                text = _format_alert(kind, a, kw)
                if target is not None:
                    target._status_lock_until = time.monotonic() + 2.5
                set_status(text, target, force=True)
                return "ok"
            return _wrapped
        setattr(_mb, _fn_name, _make_inline_alert(_fn_name))

_install_messagebox_hooks(None)
