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


def _win_outer_inset(w):
    try:
        import os, ctypes
        from ctypes import wintypes
        if os.name != "nt":
            return 0, 0
        hwnd = int(w.winfo_id())
        ga_root = ctypes.windll.user32.GetAncestor(hwnd, 2)
        if ga_root:
            hwnd = ga_root
        rect = wintypes.RECT()
        if ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            left_pad = w.winfo_x() - rect.left
            right_pad = rect.right - (w.winfo_x() + w.winfo_width())
            return max(0, left_pad), max(0, right_pad)
    except Exception:
        pass
    return 0, 0


def attach_dockable_window(root, child, match_height=True, slot=1):
    if not hasattr(root, "_docked_children"):
        root._docked_children = []
    root._docked_children = [w for w in root._docked_children if w.winfo_exists() and w is not child]
    root._docked_children.append(child)

    state = {"syncing": False, "side": "right", "user_moved": False}
    child._dock_state = state

    def _is_normal_onscreen(w):
        try:
            return w.winfo_exists() and w.state() == "normal" and w.winfo_x() > -10000 and w.winfo_y() > -10000
        except Exception:
            return False

    def _w_size(w):
        w.update_idletasks()
        cw = max(w.winfo_width(), w.winfo_reqwidth())
        ch = max(w.winfo_height(), w.winfo_reqheight())
        return cw, ch

    def _step_x(w):
        cw, _ = _w_size(w)
        lp, rp = _win_outer_inset(w)
        vis_pad = -(lp + rp) + 14 if (lp + rp) >= 14 else 2
        return cw + vis_pad

    def _place_child(w):
        if not _is_normal_onscreen(root) or not w.winfo_exists():
            return
        st = getattr(w, "_dock_state", None)
        if not st or st["side"] is None or st["syncing"]:
            return
        st["syncing"] = True
        try:
            rw, rh = _w_size(root)
            cw, ch0 = _w_size(w)
            ch = rh if match_height else ch0
            rx, ry = root.winfo_x(), root.winfo_y()
            sw = root.winfo_screenwidth()

            if st["side"] == "left":
                tx = rx - _step_x(w)
                if tx < 0 and (rx + _step_x(root) + _step_x(w)) <= sw:
                    st["side"] = "right"
                    tx = rx + _step_x(root)
            else:
                tx = rx + _step_x(root)
                if (tx + _step_x(w)) > sw and (rx - _step_x(w)) >= 0:
                    st["side"] = "left"
                    tx = rx - _step_x(w)

            w.geometry(f"{cw}x{ch}+{tx}+{ry}")
        finally:
            st["syncing"] = False

    def _reflow_all():
        for w in list(getattr(root, "_docked_children", [])):
            if not w.winfo_exists():
                root._docked_children.remove(w)
                continue
            _place_child(w)

    def _on_root_cfg(event):
        if event.widget is root and _is_normal_onscreen(root):
            _reflow_all()

    def _on_root_map(event):
        if event.widget is root:
            root.after(60, _reflow_all)

    state["snap_job"] = None
    def _on_child_cfg(event):
        if event.widget is not child or state["syncing"] or not _is_normal_onscreen(root):
            return
        if state["side"] is not None:
            rx, ry = root.winfo_x(), root.winfo_y()
            exp_x = (rx - _step_x(child)) if state["side"] == "left" else (rx + _step_x(root))
            if abs(child.winfo_x() - exp_x) > 35 or abs(child.winfo_y() - ry) > 35:
                state["side"] = None
        if state["side"] is None:
            if state["snap_job"] is not None:
                try:
                    child.after_cancel(state["snap_job"])
                except Exception:
                    pass
            state["snap_job"] = child.after(140, _check_snap)

    def _check_snap(_event=None):
        if state["syncing"] or not _is_normal_onscreen(child) or not _is_normal_onscreen(root):
            return
        rx, ry = root.winfo_x(), root.winfo_y()
        if abs(child.winfo_y() - ry) > 85:
            return
        cx = child.winfo_x()
        right_x = rx + _step_x(root)
        left_x = rx - _step_x(child)
        if abs(cx - right_x) <= 55:
            state["side"] = "right"
            _place_child(child)
        elif abs(cx - left_x) <= 55:
            state["side"] = "left"
            _place_child(child)

    def _cleanup(_event=None):
        if hasattr(root, "_docked_children") and child in root._docked_children:
            root._docked_children.remove(child)
        try:
            root.unbind("<Configure>", bind_r)
            root.unbind("<Map>", bind_m)
        except Exception:
            pass

    bind_r = root.bind("<Configure>", _on_root_cfg, add="+")
    bind_m = root.bind("<Map>", _on_root_map, add="+")
    child.bind("<Configure>", _on_child_cfg, add="+")
    child.bind("<ButtonRelease-1>", lambda _e: child.after(30, _check_snap), add="+")
    child.bind("<Destroy>", _cleanup, add="+")

    child.after(15, lambda: (_place_child(child), child.lift()))
    child.after(120, lambda: (_place_child(child), child.lift()))
    return _reflow_all