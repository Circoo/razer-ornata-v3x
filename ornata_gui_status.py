import tkinter as tk

_ACTIVE_ROOT = None

def register_status_root(root, status_var):
    global _ACTIVE_ROOT
    _ACTIVE_ROOT = root
    root._status_var = status_var
    root.update_status = lambda msg: set_status(msg, root)

def set_status(message, root=None):
    target = root if root is not None else _ACTIVE_ROOT
    if target is None:
        return
    sv = getattr(target, "_status_var", None)
    if sv is not None:
        sv.set(str(message))
