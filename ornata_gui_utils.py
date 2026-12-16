def style_push_button(button):
    button.config(
        bg="#d9d9d9",
        fg="black",
        activebackground="#4a4a4a",
        activeforeground="white",
        relief="raised",
        bd=2
    )

    button.bind(
        "<Enter>",
        lambda event: button.config(
            bg="#4a4a4a",
            fg="white",
            relief="sunken"
        )
    )

    button.bind(
        "<Leave>",
        lambda event: button.config(
            bg="#d9d9d9",
            fg="black",
            relief="raised"
        )
    )

def attach_dockable_window(root, child, dock_var=None, match_height=True):
    import tkinter as tk
    if dock_var is None:
        dock_var = tk.BooleanVar(value=True)
    state = {"syncing": False}

    def _sync(*_args):
        if state["syncing"] or not child.winfo_exists() or not root.winfo_exists():
            return
        state["syncing"] = True
        try:
            root.update_idletasks()
            child.update_idletasks()
            cw = child.winfo_width()
            if cw <= 1:
                cw = child.winfo_reqwidth()
            rh = root.winfo_height()
            if rh <= 1:
                rh = root.winfo_reqheight()
            ch = rh if match_height else (child.winfo_height() if child.winfo_height() > 1 else child.winfo_reqheight())
            if dock_var.get():
                x = root.winfo_x() + root.winfo_width() + 2
                y = root.winfo_y()
                child.geometry(f"{cw}x{ch}+{x}+{y}")
            elif match_height:
                child.geometry(f"{cw}x{ch}")
        finally:
            state["syncing"] = False

    def _on_root_cfg(event):
        if event.widget is root and dock_var.get():
            _sync()

    def _on_child_cfg(event):
        if event.widget is not child or state["syncing"] or not root.winfo_exists():
            return
        if not dock_var.get():
            target_x = root.winfo_x() + root.winfo_width() + 2
            target_y = root.winfo_y()
            if abs(child.winfo_x() - target_x) <= 24 and abs(child.winfo_y() - target_y) <= 24:
                dock_var.set(True)

    bind_r = root.bind("<Configure>", _on_root_cfg, add="+")
    bind_c = child.bind("<Configure>", _on_child_cfg, add="+")
    dock_var.trace_add("write", lambda *_: _sync() if dock_var.get() else None)

    def _cleanup(_event=None):
        try:
            root.unbind("<Configure>", bind_r)
        except Exception:
            pass

    child.bind("<Destroy>", _cleanup, add="+")
    child.after(10, _sync)
    return dock_var, _sync