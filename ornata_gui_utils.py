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

def attach_dockable_window(root, child, match_height=True, slot=1):
    if not hasattr(root, "_docked_children"):
        root._docked_children = []
    root._docked_children = [w for w in root._docked_children if w.winfo_exists() and w is not child]
    root._docked_children.append(child)

    state = {"syncing": False, "side": "right", "order": float(slot), "snap_job": None, "last_root_move": 0.0}
    child._dock_state = state

    def _is_normal_onscreen(w):
        try:
            return w.winfo_exists() and w.state() == "normal" and w.winfo_x() > -10000 and w.winfo_y() > -10000
        except Exception:
            return False

    def _w_width(w):
        w.update_idletasks()
        cw = w.winfo_width()
        rw = w.winfo_reqwidth()
        return max(cw, rw) if cw > 1 else rw

    def _side_docked(side):
        valid = [w for w in getattr(root, "_docked_children", []) if w.winfo_exists()]
        root._docked_children = valid
        return sorted(
            [w for w in valid if getattr(w, "_dock_state", {}).get("side") == side],
            key=lambda w: getattr(w, "_dock_state", {}).get("order", 1.0)
        )

    def _expected_pos(side):
        y = root.winfo_y()
        if side == "left":
            exp_x = root.winfo_x()
            for prev in _side_docked("left"):
                exp_x -= _w_width(prev) + 2
                if prev is child:
                    break
            return exp_x, y
        exp_x = root.winfo_x() + _w_width(root) + 2
        for prev in _side_docked("right"):
            if prev is child:
                break
            exp_x += _w_width(prev) + 2
        return exp_x, y

    def _reflow_all():
        if not _is_normal_onscreen(root):
            return
        root.update_idletasks()
        y = root.winfo_y()
        rh = root.winfo_height() if root.winfo_height() > 1 else root.winfo_reqheight()
        sw = root.winfo_screenwidth()

        cur_r = root.winfo_x() + _w_width(root) + 2
        cur_l = root.winfo_x()

        for w in _side_docked("right"):
            if not _is_normal_onscreen(w):
                continue
            st = w._dock_state
            st["syncing"] = True
            try:
                cw = _w_width(w)
                ch = rh if match_height else (w.winfo_height() if w.winfo_height() > 1 else w.winfo_reqheight())
                # If right side would overflow screen edge, place cleanly on left side instead
                if cur_r + cw > sw and (cur_l - cw - 2) >= 0:
                    cur_l -= cw + 2
                    w.geometry(f"{cw}x{ch}+{cur_l}+{y}")
                else:
                    w.geometry(f"{cw}x{ch}+{cur_r}+{y}")
                    cur_r += cw + 2
            finally:
                st["syncing"] = False

        for w in _side_docked("left"):
            if not _is_normal_onscreen(w):
                continue
            st = w._dock_state
            st["syncing"] = True
            try:
                cw = _w_width(w)
                ch = rh if match_height else (w.winfo_height() if w.winfo_height() > 1 else w.winfo_reqheight())
                cur_l -= cw + 2
                w.geometry(f"{cw}x{ch}+{cur_l}+{y}")
            finally:
                st["syncing"] = False

    def _check_snap():
        state["snap_job"] = None
        if state["syncing"] or not _is_normal_onscreen(child) or not _is_normal_onscreen(root):
            return
        y = root.winfo_y()
        if abs(child.winfo_y() - y) > 90:
            return
        cw = _w_width(child)
        cx = child.winfo_x()

        targets = []
        r_list = [w for w in _side_docked("right") if _is_normal_onscreen(w) and w is not child]
        l_list = [w for w in _side_docked("left") if _is_normal_onscreen(w) and w is not child]

        targets.append((root.winfo_x() + _w_width(root) + 2, "right", (r_list[0]._dock_state["order"] - 1.0) if r_list else 0.0))
        targets.append((root.winfo_x() - cw - 2, "left", (l_list[0]._dock_state["order"] - 1.0) if l_list else 0.0))

        cur_r = root.winfo_x() + _w_width(root) + 2
        for w in r_list:
            cur_r += _w_width(w) + 2
            targets.append((cur_r, "right", w._dock_state["order"] + 1.0))

        cur_l = root.winfo_x()
        for w in l_list:
            cur_l -= _w_width(w) + 2
            targets.append((cur_l - cw - 2, "left", w._dock_state["order"] + 1.0))

        best = min(targets, key=lambda t: abs(cx - t[0]))
        if abs(cx - best[0]) <= 50:
            state["side"] = best[1]
            state["order"] = best[2]
            _reflow_all()

    def _on_root_cfg(event):
        if event.widget is root and _is_normal_onscreen(root):
            import time
            state["last_root_move"] = time.monotonic()
            _reflow_all()

    def _on_root_map(event):
        if event.widget is root:
            root.after(60, _reflow_all)

    def _on_child_cfg(event):
        import time
        if event.widget is not child or state["syncing"] or not _is_normal_onscreen(root) or not _is_normal_onscreen(child):
            return
        if (time.monotonic() - state["last_root_move"]) < 0.35:
            return
        if state["side"] is not None:
            exp_x, exp_y = _expected_pos(state["side"])
            if abs(child.winfo_x() - exp_x) > 45 or abs(child.winfo_y() - exp_y) > 45:
                state["side"] = None
                _reflow_all()
        if state["snap_job"] is not None:
            try:
                child.after_cancel(state["snap_job"])
            except Exception:
                pass
        state["snap_job"] = child.after(120, _check_snap)

    def _cleanup(_event=None):
        if hasattr(root, "_docked_children") and child in root._docked_children:
            root._docked_children.remove(child)
        try:
            root.unbind("<Configure>", bind_r)
            root.unbind("<Map>", bind_m)
        except Exception:
            pass
        if root.winfo_exists():
            root.after(10, _reflow_all)

    bind_r = root.bind("<Configure>", _on_root_cfg, add="+")
    bind_m = root.bind("<Map>", _on_root_map, add="+")
    child.bind("<Configure>", _on_child_cfg, add="+")
    child.bind("<ButtonRelease-1>", lambda _e: child.after(30, _check_snap), add="+")
    child.bind("<Destroy>", _cleanup, add="+")

    child.after(10, _reflow_all)
    child.after(90, _reflow_all)
    return _reflow_all