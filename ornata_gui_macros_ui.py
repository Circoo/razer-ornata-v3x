import copy
import tkinter as tk
from tkinter import messagebox, ttk

from ornata_gui_utils import _is_low_res_display, _pick_ui_font_family, load_ui_scale_name, apply_ui_scale_fonts, attach_dockable_window, get_scaled_window_size, style_push_button
from ornata_gui_macros import (
    KEYCODE_NAMES,
    delete_macro,
    load_macros_disabled,
    set_macros_disabled,
    keycode_to_name,
    keysym_to_keycode,
    list_macros,
    macro_play,
    macro_reload,
    macro_start_recording,
    macro_stop_playback,
    macro_stop_recording,
    read_macro_status,
    save_macro,
)

_macros_window = None


def open_macros_manager(root, status_callback=None):
    global _macros_window

    if _macros_window is not None and _macros_window.winfo_exists():
        try:
            _macros_window.destroy()
        except Exception:
            pass
        _macros_window = None
        return

    window = tk.Toplevel(root)
    _macros_window = window
    window.title("Razer Ornata V3 X - Macros")

    state = {
        "macros": [],
        "selected_index": None,
        "draft": None,
        "capturing_trigger": False,
        "poll_id": None,
        "last_helper_state": "idle",
    }

    main_frame = tk.Frame(window, padx=18, pady=14)
    main_frame.pack(fill="both", expand=True)

    top_bar = tk.LabelFrame(
        main_frame,
        text="Recorder & Playback (Hardware: Fn + F9)",
        bd=2,
        relief="groove",
        padx=10,
        pady=8,
    )
    top_bar.pack(fill="x", pady=(0, 10))

    live_status_var = tk.StringVar(value="Status: Idle")
    tk.Label(
        top_bar,
        textvariable=live_status_var,
        font=("DejaVu Sans", 7 if load_ui_scale_name() == "Very Small" else 9),
        anchor="w",
    ).pack(fill="x", pady=(0, 8))

    transport_row = tk.Frame(top_bar)
    transport_row.pack(fill="x")

    record_btn = tk.Button(transport_row, text="Record", width=12, pady=3)
    style_push_button(record_btn)
    record_btn.pack(side="left", padx=(0, 4))

    stop_btn = tk.Button(transport_row, text="Stop", width=12, pady=3)
    style_push_button(stop_btn)
    stop_btn.pack(side="left")

    body_frame = tk.Frame(main_frame)
    body_frame.pack(fill="both", expand=True)

    left_frame = tk.LabelFrame(
        body_frame,
        text="Saved Macros",
        bd=2,
        relief="groove",
        padx=8,
        pady=8,
    )
    left_frame.pack(side="left", fill="y", padx=(0, 10))

    macro_listbox = tk.Listbox(
        left_frame,
        width=9,
        height=15,
        bg="white",
        exportselection=False,
    )
    macro_listbox.pack(fill="both", expand=True)

    list_btn_row = tk.Frame(left_frame)
    list_btn_row.pack(fill="x", pady=(8, 0))

    new_btn = tk.Button(list_btn_row, text="New", width=6, pady=2)
    style_push_button(new_btn)
    new_btn.pack(side="left", padx=(0, 4))

    delete_macro_btn = tk.Button(list_btn_row, text="Delete", width=6, pady=2)
    style_push_button(delete_macro_btn)
    delete_macro_btn.pack(side="left")

    right_frame = tk.LabelFrame(
        body_frame,
        text="Macro Editor",
        bd=2,
        relief="groove",
        padx=10,
        pady=8,
    )
    right_frame.pack(side="left", fill="both", expand=True)

    meta_grid = tk.Frame(right_frame)
    meta_grid.pack(fill="x")

    tk.Label(meta_grid, text="Name:").grid(row=0, column=0, sticky="w", pady=3)
    name_var = tk.StringVar()
    name_entry = tk.Entry(meta_grid, textvariable=name_var, width=16, bg="white")
    name_entry.grid(
        row=0, column=1, columnspan=2, sticky="we", padx=(6, 0), pady=3
    )

    tk.Label(meta_grid, text="Trigger Key:").grid(
        row=1, column=0, sticky="w", pady=3
    )
    trigger_var = tk.StringVar(value="None")
    tk.Label(
        meta_grid,
        textvariable=trigger_var,
        width=14,
        anchor="w",
        relief="sunken",
        bg="white",
        padx=2,
        pady=2,
    ).grid(row=1, column=1, sticky="w", padx=(6, 4), pady=3)

    trigger_btn_box = tk.Frame(meta_grid)
    trigger_btn_box.grid(row=1, column=2, sticky="w", pady=3)

    capture_trigger_btn = tk.Button(
        trigger_btn_box, text="Set Key", width=6, pady=1
    )
    style_push_button(capture_trigger_btn)
    capture_trigger_btn.pack(side="left", padx=(0, 4))

    clear_trigger_btn = tk.Button(
        trigger_btn_box, text="Clear", width=5, pady=1
    )
    style_push_button(clear_trigger_btn)
    clear_trigger_btn.pack(side="left")

    tk.Label(meta_grid, text="Repeat Count:").grid(
        row=2, column=0, sticky="w", pady=3
    )
    repeat_var = tk.StringVar(value="1")
    repeat_spin = tk.Spinbox(
        meta_grid, from_=1, to=999, textvariable=repeat_var, width=7, bg="white"
    )
    repeat_spin.grid(row=2, column=1, sticky="w", padx=(6, 0), pady=3)

    start_row = tk.Frame(meta_grid)
    start_row.grid(row=2, column=2, sticky="w", pady=3)
    tk.Label(start_row, text="Start (ms):").pack(side="left")
    start_delay_var = tk.StringVar(value="25")
    start_delay_spin = tk.Spinbox(
        start_row,
        from_=0,
        to=10000,
        increment=5,
        textvariable=start_delay_var,
        width=7,
        bg="white",
    )
    start_delay_spin.pack(side="left", padx=(4, 0))

    tk.Label(meta_grid, text="Fixed (ms):").grid(
        row=3, column=0, sticky="w", pady=3
    )
    fixed_row = tk.Frame(meta_grid)
    fixed_row.grid(
        row=3, column=1, columnspan=2, sticky="w", padx=(6, 0), pady=3
    )
    fixed_delay_var = tk.StringVar(value="50")
    fixed_delay_spin = tk.Spinbox(
        fixed_row,
        from_=0,
        to=60000,
        increment=10,
        textvariable=fixed_delay_var,
        width=7,
        bg="white",
    )
    fixed_delay_spin.pack(side="left")

    def _apply_fixed_to_steps():
        if not state["draft"] or not state["draft"]["steps"]:
            return
        try:
            fix_ms = max(0, int(fixed_delay_var.get()))
        except ValueError:
            return
        for idx, step in enumerate(state["draft"]["steps"]):
            step["delay_ms"] = 0 if idx == 0 else fix_ms
        _refresh_steps_list()

    apply_fixed_btn = tk.Button(
        fixed_row, text="Apply", width=6, pady=1, command=_apply_fixed_to_steps
    )
    style_push_button(apply_fixed_btn)
    apply_fixed_btn.pack(side="left", padx=(6, 0))

    tk.Label(
        right_frame,
        text="Recorded Steps (Key, Action, Delay ms):",
        anchor="w",
    ).pack(fill="x", pady=(8, 2))

    steps_frame = tk.Frame(right_frame)
    steps_frame.pack(fill="both", expand=True)

    steps_scroll = tk.Scrollbar(steps_frame, orient="vertical")
    steps_listbox = tk.Listbox(
        steps_frame,
        width=40,
        height=9,
        bg="white",
        yscrollcommand=steps_scroll.set,
        exportselection=False,
    )
    steps_scroll.config(command=steps_listbox.yview)
    steps_listbox.pack(side="left", fill="both", expand=True)
    steps_scroll.pack(side="right", fill="y")

    step_btns = tk.Frame(right_frame)
    step_btns.pack(fill="x", pady=(6, 0))

    add_step_btn = tk.Button(step_btns, text="+ Step", width=5, padx=1, pady=2)
    style_push_button(add_step_btn)
    add_step_btn.pack(side="left", padx=(0, 2))

    edit_step_btn = tk.Button(step_btns, text="Edit", width=3, padx=1, pady=2)
    style_push_button(edit_step_btn)
    edit_step_btn.pack(side="left", padx=(0, 2))

    del_step_btn = tk.Button(step_btns, text="Del", width=3, padx=1, pady=2)
    style_push_button(del_step_btn)
    del_step_btn.pack(side="left", padx=(0, 2))

    up_step_btn = tk.Button(step_btns, text="Up", width=2, padx=1, pady=2)
    style_push_button(up_step_btn)
    up_step_btn.pack(side="left", padx=(0, 2))

    down_step_btn = tk.Button(step_btns, text="Dn", width=3, pady=2)
    style_push_button(down_step_btn)
    down_step_btn.pack(side="left")

    save_row = tk.Frame(right_frame)
    save_row.pack(fill="x", pady=(10, 0))

    save_btn = tk.Button(save_row, text="Save Changes", width=16, pady=3)
    style_push_button(save_btn)
    save_btn.pack(side="right")

    bottom_row = tk.Frame(main_frame)
    bottom_row.pack(fill="x", pady=(10, 0))

    disable_macros_var = tk.BooleanVar(value=load_macros_disabled())
    def _on_toggle_disable_macros():
        set_macros_disabled(bool(disable_macros_var.get()))
    disable_macros_chk = tk.Checkbutton(
        bottom_row,
        text="Disable Macro Triggers",
        variable=disable_macros_var,
        command=_on_toggle_disable_macros,
    )
    disable_macros_chk.pack(side="left")

    macro_status_row = tk.Frame(main_frame)
    macro_status_row.pack(fill="x", pady=(6, 0))

    macro_status_left = tk.Frame(macro_status_row)
    macro_status_left.pack(side="left", fill="x", expand=True)

    tk.Label(
        macro_status_left,
        text="Status",
        font=("TkDefaultFont", 10, "bold")
    ).pack(anchor="w", pady=(0, 1))

    macro_footer_status_var = tk.StringVar(value="Idle")
    tk.Label(
        macro_status_left,
        textvariable=macro_footer_status_var,
        anchor="w"
    ).pack(fill="x")

    fn_var = getattr(root, "fn_hotkeys_var", None)
    if fn_var is None:
        fn_var = tk.BooleanVar(value=False)
    fn_hotkeys_check = tk.Checkbutton(
        macro_status_row,
        text="Fn+F9/F10 hotkeys",
        variable=fn_var,
    )
    fn_hotkeys_check.pack(side="right", anchor="s")

    def _close_window():
        global _macros_window
        if state["poll_id"] is not None:
            try:
                window.after_cancel(state["poll_id"])
            except Exception:
                pass
        _macros_window = None
        window.destroy()



    window.protocol("WM_DELETE_WINDOW", _close_window)

    def _refresh_steps_list():
        steps_listbox.delete(0, tk.END)
        draft = state["draft"]
        if not draft:
            return
        for idx, step in enumerate(draft["steps"], start=1):
            action = "DOWN" if step["pressed"] else "UP  "
            key_label = keycode_to_name(step["code"])
            steps_listbox.insert(
                tk.END,
                f"{idx:02d}. {key_label:<13} {action}   +{step['delay_ms']} ms",
            )

    def _load_draft(profile):
        state["draft"] = copy.deepcopy(profile) if profile else None
        if not state["draft"]:
            name_var.set("")
            trigger_var.set("None")
            repeat_var.set("1")
            fixed_delay_var.set("50")
            steps_listbox.delete(0, tk.END)
            return

        d = state["draft"]
        name_var.set(d["name"])
        trigger_var.set(keycode_to_name(d["trigger_code"]))
        repeat_var.set(str(d["repeat"]))
        fixed_delay_var.set(str(d["fixed_delay_ms"]))
        _refresh_steps_list()

    def _reload_macro_list(select_name=None):
        state["macros"] = list_macros()
        macro_listbox.delete(0, tk.END)
        for m in state["macros"]:
            trig = (
                f" [{keycode_to_name(m['trigger_code'])}]"
                if m["trigger_code"]
                else ""
            )
            macro_listbox.insert(tk.END, f"{m['name']}{trig}")

        if not state["macros"]:
            state["selected_index"] = None
            _load_draft(None)
            return

        target_idx = 0
        if select_name:
            for idx, m in enumerate(state["macros"]):
                if m["name"] == select_name or m["filename"] == select_name:
                    target_idx = idx
                    break
        elif (
            state["selected_index"] is not None
            and state["selected_index"] < len(state["macros"])
        ):
            target_idx = state["selected_index"]

        macro_listbox.selection_clear(0, tk.END)
        macro_listbox.selection_set(target_idx)
        macro_listbox.activate(target_idx)
        state["selected_index"] = target_idx
        _load_draft(state["macros"][target_idx])

    def _on_select_macro(_event=None):
        sel = macro_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        state["selected_index"] = idx
        _load_draft(state["macros"][idx])

    macro_listbox.bind("<<ListboxSelect>>", _on_select_macro)

    def _start_trigger_capture():
        if not state["draft"]:
            return
        state["capturing_trigger"] = True
        trigger_var.set("Press any key...")
        window.focus_force()

    def _clear_trigger():
        if not state["draft"]:
            return
        state["capturing_trigger"] = False
        state["draft"]["trigger_code"] = 0
        trigger_var.set("None")

    def _on_window_keypress(event):
        if not state["capturing_trigger"] or not state["draft"]:
            return
        code = keysym_to_keycode(event.keysym, event)
        if code == 67:
            messagebox.showwarning(
                "Razer Ornata V3 X",
                "F9 is reserved for hardware Macro recording (Fn + F9).",
                parent=window,
            )
            return "break"
        if code == 0:
            messagebox.showwarning(
                "Razer Ornata V3 X",
                f"Unsupported trigger key: {event.keysym}",
                parent=window,
            )
            state["capturing_trigger"] = False
            trigger_var.set(keycode_to_name(state["draft"]["trigger_code"]))
            return "break"

        state["capturing_trigger"] = False
        state["draft"]["trigger_code"] = code
        trigger_var.set(keycode_to_name(code))
        return "break"

    window.bind("<KeyPress>", _on_window_keypress)
    capture_trigger_btn.config(command=_start_trigger_capture)
    clear_trigger_btn.config(command=_clear_trigger)

    def _open_step_dialog(existing_step=None):
        dlg = tk.Toplevel(window)
        dlg.title("Edit Macro Step" if existing_step else "Add Macro Key")
        dlg.resizable(False, False)
        dlg.transient(window)
        dlg.grab_set()

        frm = tk.Frame(dlg, padx=16, pady=12)
        frm.pack(fill="both", expand=True)

        try:
            default_gap = max(0, int(fixed_delay_var.get()))
        except ValueError:
            default_gap = 25

        step_state = {
            "code": existing_step["code"] if existing_step else 0,
            "capturing": existing_step is None,
        }

        tk.Label(frm, text="Key:").grid(row=0, column=0, sticky="w", pady=4)
        key_var = tk.StringVar(value="Press any key...")
        key_label = tk.Label(
            frm,
            textvariable=key_var,
            width=20,
            anchor="w",
            relief="sunken",
            bg="white",
            fg="gray",
            padx=2,
            pady=2,
        )
        key_label.grid(row=0, column=1, columnspan=2, sticky="w", padx=(8, 0), pady=4)

        def _on_dlg_key(event):
            if dlg.focus_get() is del_spin:
                return
            c = keysym_to_keycode(event.keysym, event)
            if c == 0:
                messagebox.showwarning(
                    "Razer Ornata V3 X",
                    f"Unsupported key: {event.keysym}",
                    parent=dlg,
                )
                return "break"
            step_state["code"] = c
            key_var.set(keycode_to_name(c))
            key_label.config(fg="black")
            return "break"

        dlg.bind("<KeyPress>", _on_dlg_key)

        tk.Label(
            frm,
            text="Delay (ms):" if existing_step else "Gap / Delay (ms):",
        ).grid(row=2, column=0, sticky="w", pady=4)
        del_var = tk.StringVar(
            value=str(
                existing_step["delay_ms"] if existing_step else default_gap
            )
        )
        del_spin = tk.Spinbox(
            frm,
            from_=0,
            to=60000,
            increment=5,
            textvariable=del_var,
            width=10,
            bg="white",
        )
        del_spin.grid(
            row=2, column=1, columnspan=2, sticky="w", padx=(8, 0), pady=4
        )

        result = {"steps": None}

        def _ok():
            try:
                delay_val = max(0, int(del_var.get()))
            except ValueError:
                messagebox.showerror(
                    "Razer Ornata V3 X", "Invalid delay value.", parent=dlg
                )
                return

            if step_state["code"] == 0:
                messagebox.showwarning(
                    "Razer Ornata V3 X",
                    "Press a key first before clicking OK.",
                    parent=dlg,
                )
                return

            if existing_step is None:
                result["steps"] = [
                    {
                        "code": step_state["code"],
                        "pressed": True,
                        "delay_ms": delay_val,
                    },
                    {
                        "code": step_state["code"],
                        "pressed": False,
                        "delay_ms": delay_val,
                    },
                ]
            else:
                result["steps"] = [
                     {
                         "code": step_state["code"],
                         "pressed": existing_step["pressed"],
                         "delay_ms": delay_val,
                     }
                 ]
            dlg.destroy()

        btn_row = tk.Frame(frm)
        btn_row.grid(row=3, column=0, columnspan=3, sticky="e", pady=(10, 0))
        ok_b = tk.Button(btn_row, text="OK", width=8, command=_ok)
        style_push_button(ok_b)
        ok_b.pack(side="left", padx=(0, 6))
        can_b = tk.Button(btn_row, text="Cancel", width=8, command=dlg.destroy)
        style_push_button(can_b)
        can_b.pack(side="left")

        dlg.focus_force()
        window.wait_window(dlg)

        return result["steps"]

    def _add_step():
        if not state["draft"]:
            return
        new_steps = _open_step_dialog(None)
        if not new_steps:
            return
        sel = steps_listbox.curselection()
        insert_at = sel[0] + 1 if sel else len(state["draft"]["steps"])
        for offset, st in enumerate(new_steps):
            state["draft"]["steps"].insert(insert_at + offset, st)
        _refresh_steps_list()
        steps_listbox.selection_set(insert_at + len(new_steps) - 1)

    def _edit_step():
        if not state["draft"]:
            return
        sel = steps_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        steps = state["draft"]["steps"]
        old_code = steps[idx]["code"]
        old_pressed = steps[idx]["pressed"]
        updated = _open_step_dialog(steps[idx])
        if not updated:
            return
        new_step = updated[0]
        steps[idx] = new_step
        if new_step["code"] != old_code:
            if old_pressed and idx + 1 < len(steps) and steps[idx + 1]["code"] == old_code and not steps[idx + 1]["pressed"]:
                steps[idx + 1]["code"] = new_step["code"]
            elif not old_pressed and idx - 1 >= 0 and steps[idx - 1]["code"] == old_code and steps[idx - 1]["pressed"]:
                steps[idx - 1]["code"] = new_step["code"]
        _refresh_steps_list()
        steps_listbox.selection_set(idx)

    def _remove_step():
        if not state["draft"]:
            return
        sel = steps_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        del state["draft"]["steps"][idx]
        _refresh_steps_list()
        if state["draft"]["steps"]:
            steps_listbox.selection_set(
                min(idx, len(state["draft"]["steps"]) - 1)
            )

    def _move_step(delta):
        if not state["draft"]:
            return
        sel = steps_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        new_idx = idx + delta
        steps = state["draft"]["steps"]
        if not (0 <= new_idx < len(steps)):
            return
        steps[idx], steps[new_idx] = steps[new_idx], steps[idx]
        _refresh_steps_list()
        steps_listbox.selection_set(new_idx)

    add_step_btn.config(command=_add_step)
    edit_step_btn.config(command=_edit_step)
    del_step_btn.config(command=_remove_step)
    up_step_btn.config(command=lambda: _move_step(-1))
    down_step_btn.config(command=lambda: _move_step(1))
    steps_listbox.bind("<Double-Button-1>", lambda _e: _edit_step())

    def _new_macro():
        dlg = tk.Toplevel(window)
        dlg.title("New Macro")
        dlg.resizable(False, False)
        dlg.transient(window)
        dlg.grab_set()

        frm = tk.Frame(dlg, padx=18, pady=14)
        frm.pack(fill="both", expand=True)

        tk.Label(frm, text="Enter macro name:").pack(anchor="w", pady=(0, 6))
        new_name_var = tk.StringVar()
        entry = tk.Entry(frm, textvariable=new_name_var, width=26, bg="white")
        entry.pack(fill="x", pady=(0, 12))
        entry.focus_set()

        result = {"name": None}

        def _ok(_event=None):
            val = new_name_var.get().strip()
            if not val:
                return
            result["name"] = val
            dlg.destroy()

        entry.bind("<Return>", _ok)
        dlg.bind("<Escape>", lambda _e: dlg.destroy())

        btn_row = tk.Frame(frm)
        btn_row.pack(anchor="e")
        ok_b = tk.Button(btn_row, text="OK", width=8, command=_ok)
        style_push_button(ok_b)
        ok_b.pack(side="left", padx=(0, 6))
        can_b = tk.Button(btn_row, text="Cancel", width=8, command=dlg.destroy)
        style_push_button(can_b)
        can_b.pack(side="left")

        window.wait_window(dlg)
        if not result["name"]:
            return

        profile = save_macro(
            {
                "name": result["name"],
                "trigger_code": 0,
                "repeat": 1,
                "delay_mode": "recorded",
                "fixed_delay_ms": 50,
                "start_delay_ms": 25,
                "steps": [],
            }
        )
        _reload_macro_list(profile["name"])
        if callable(status_callback):
            status_callback()

    def _save_current():
        if not state["draft"]:
            return
        clean_name = name_var.get().strip()
        if not clean_name:
            messagebox.showerror(
                "Razer Ornata V3 X",
                "Macro name cannot be empty.",
                parent=window,
            )
            return
        try:
            rep = max(1, int(repeat_var.get()))
            fix_ms = max(0, int(fixed_delay_var.get()))
        except ValueError:
            messagebox.showerror(
                "Razer Ornata V3 X",
                "Repeat count and fixed delay must be integers.",
                parent=window,
            )
            return

        state["draft"]["name"] = clean_name
        state["draft"]["repeat"] = rep
        state["draft"]["delay_mode"] = "recorded"
        state["draft"]["fixed_delay_ms"] = fix_ms
        saved = save_macro(state["draft"])
        _reload_macro_list(saved["name"])
        if callable(status_callback):
            status_callback()

    def _delete_selected():
        if not state["draft"]:
            return
        if not messagebox.askyesno(
            "Delete Macro",
            f"Delete macro '{state['draft']['name']}'?",
            parent=window,
        ):
            return
        delete_macro(state["draft"])
        _reload_macro_list()
        if callable(status_callback):
            status_callback()

    def _start_rec():
        if not macro_start_recording():
            messagebox.showerror(
                "Razer Ornata V3 X",
                "Could not start macro recording.",
                parent=window,
            )
            return
        _poll_status()

    def _stop_any():
        st, _count, _name = read_macro_status()
        if st == "recording":
            macro_stop_recording()
            macro_reload()
            _reload_macro_list()
        elif st == "playing":
            macro_stop_playback()
        _poll_status()

    new_btn.config(command=_new_macro)
    save_btn.config(command=_save_current)
    delete_macro_btn.config(command=_delete_selected)
    record_btn.config(command=_start_rec)
    stop_btn.config(command=_stop_any)

    def _poll_status():
        if not window.winfo_exists():
            return
        st, count, active_name = read_macro_status()
        if st == "recording":
            live_status_var.set(
                f"Status: RECORDING ({count} steps) — press Fn+F9 or Stop"
            )
            macro_footer_status_var.set(f"Recording ({count} steps)")
            record_btn.config(state="disabled")
            stop_btn.config(state="normal")
        elif st == "playing":
            live_status_var.set(f"Status: PLAYING '{active_name}'")
            macro_footer_status_var.set(f"Playing '{active_name}'")
            record_btn.config(state="disabled")
            stop_btn.config(state="normal")
        else:
            live_status_var.set(f"Status: Idle ({count} saved)")
            macro_footer_status_var.set(f"Idle ({count} saved)")
            record_btn.config(state="normal")
            stop_btn.config(state="disabled")

        if state["last_helper_state"] == "recording" and st == "idle":
            _reload_macro_list()

        state["last_helper_state"] = st
        if callable(status_callback):
            status_callback()
        state["poll_id"] = window.after(300, _poll_status)

    apply_ui_scale_fonts(window)
    mw, mh = get_scaled_window_size(root, 520, 770)
    window.geometry(f"{mw}x{mh}")
    bind_proportional_resize(window, 520, 770)
    attach_dockable_window(root, window, match_height=True, slot=1, preferred_side="right")
    _reload_macro_list()
    _poll_status()
