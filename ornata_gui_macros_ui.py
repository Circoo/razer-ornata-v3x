import copy
import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

from ornata_gui_theme import create_right_checkbox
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

    from ornata_gui_drawers import toggle_slide_drawer
    from ornata_gui_theme import MACROS_BASE_WIDTH
    mac_btn = getattr(root, "_layout_refs", {}).get("macros_button")
    def _build_mac_drawer(host_frame, close_cb):
        global _macros_window
        window = host_frame
        window.master = root
        _macros_window = window

        state = {
            "macros": [],
            "selected_index": None,
            "draft": None,
            "capturing_trigger": False,
            "poll_id": None,
            "last_helper_state": "idle",
        }

        from ornata_gui_theme import create_button_row, create_section_frame
        lay = get_uniform_layout() if "get_uniform_layout" in dir() else __import__("ornata_gui_theme").get_uniform_layout()

        main_frame = tk.Frame(window, padx=lay["outer_padx"], pady=lay["outer_padx"])
        main_frame.pack(fill="both", expand=True)

        top_bar = create_section_frame(main_frame, "Recorder & Playback (Hardware: Fn + F9)")
        from ornata_gui_ui import attach_section_guide
        attach_section_guide(top_bar, window, "Recorder & Playback", "Macro Recorder & Playback", [
            ("Live Recording & Stop", "- Record (or Fn + F9 when Fn hotkeys are enabled): Captures live keystrokes and millisecond delays while the keyboard's M LED blinks.\n- Stop (or Fn + F9 again): Finishes recording and saves the macro, or halts active macro playback immediately."),
        ])
        _, _tbtns = create_button_row(top_bar, [("record", "Record"), ("stop", "Stop")], pady=(0, 0))
        record_btn, stop_btn = _tbtns["record"], _tbtns["stop"]

        left_frame = create_section_frame(main_frame, "Saved Macros")
        attach_section_guide(left_frame, window, "Saved Macros", "Saved Macro Profiles", [
            ("Managing Macro Profiles", "- Click any macro in the list (showing its assigned [Trigger Key]) to load it into the editor.\n- New creates a blank macro profile in macros/, and Delete removes the selected macro."),
        ])
        saved_row = tk.Frame(left_frame)
        saved_row.pack(fill="x")
        macro_list_frame = tk.Frame(saved_row)
        macro_list_frame.pack(side="left", fill="both", expand=True, padx=(0, lay["frame_gap"]))
        macro_scroll = tk.Scrollbar(macro_list_frame, orient="vertical")
        macro_listbox = tk.Listbox(macro_list_frame, height=4, bg="white", yscrollcommand=macro_scroll.set, exportselection=False)
        macro_scroll.config(command=macro_listbox.yview)
        macro_listbox.pack(side="left", fill="both", expand=True)
        macro_scroll.pack(side="right", fill="y")
        list_btn_col = tk.Frame(saved_row)
        list_btn_col.pack(side="right", fill="y")
        new_btn = tk.Button(list_btn_col, text="New", width=7)
        style_push_button(new_btn)
        new_btn.pack(fill="x", pady=(0, 3))
        delete_macro_btn = tk.Button(list_btn_col, text="Delete", width=7)
        style_push_button(delete_macro_btn)
        delete_macro_btn.pack(fill="x")

        new_macro_inline = tk.Frame(left_frame)
        tk.Label(new_macro_inline, text="New macro name:", anchor="w").pack(fill="x", pady=(0, 4))
        new_macro_name_var = tk.StringVar()
        new_macro_entry = tk.Entry(new_macro_inline, textvariable=new_macro_name_var, bg="white")
        new_macro_entry.pack(fill="x", pady=(0, 6))
        _nm_btns = tk.Frame(new_macro_inline)
        _nm_btns.pack(fill="x")
        create_macro_ok_btn = tk.Button(_nm_btns, text="Create")
        style_push_button(create_macro_ok_btn)
        create_macro_ok_btn.pack(side="left", fill="x", expand=True, padx=(0, 4))
        create_macro_cancel_btn = tk.Button(_nm_btns, text="Cancel")
        style_push_button(create_macro_cancel_btn)
        create_macro_cancel_btn.pack(side="left", fill="x", expand=True)

        right_frame = create_section_frame(main_frame, "Macro Editor")
        _bsd_numlock_tip = "\n- GhostBSD / FreeBSD Numpad Tip: Keep NumLock ON when using Numpad 0-9 as a Trigger Key (when NumLock is OFF, X11 sends cursor keys like End/Home before playback)." if sys.platform != "win32" else ""
        attach_section_guide(right_frame, window, "Macro Editor", "Macro Trigger, Timing & Step Editor", [
            ("Trigger Key, Repeat & Delays", "- Trigger Key (Set Key / Clear): Assigns a global hotkey that fires the macro when pressed." + _bsd_numlock_tip + "\n- Repeat & Start (ms): Sets how many times the macro runs and the initial settle delay before step 1.\n- Fixed (ms) + Apply: Replaces every recorded step delay with a uniform millisecond interval."),
            ("Step List & Save Changes", "- Use + Step, Edit, Del, Up, and Dn to add, modify, remove, or reorder individual DOWN/UP key events.\n- Click Save Changes to write updates to disk and reload triggers in the helper."),
        ])
        right_frame.pack_configure(fill="both", expand=True)

        meta_grid = tk.Frame(right_frame)
        meta_grid.pack(fill="x")
        meta_grid.columnconfigure(1, weight=1)

        tk.Label(meta_grid, text="Name:").grid(row=0, column=0, sticky="w", pady=2)
        name_var = tk.StringVar()
        name_entry = tk.Entry(meta_grid, textvariable=name_var, bg="white")
        name_entry.grid(row=0, column=1, columnspan=2, sticky="we", padx=(6, 0), pady=2)

        tk.Label(meta_grid, text="Trigger Key:").grid(row=1, column=0, sticky="w", pady=2)
        trigger_var = tk.StringVar(value="None")
        tk.Label(meta_grid, textvariable=trigger_var, anchor="w", relief="sunken", bg="white", padx=4).grid(row=1, column=1, sticky="we", padx=(6, 4), pady=2)
        tbox = tk.Frame(meta_grid)
        tbox.grid(row=1, column=2, sticky="e", pady=2)
        capture_trigger_btn = tk.Button(tbox, text="Set Key")
        style_push_button(capture_trigger_btn)
        capture_trigger_btn.pack(side="left", padx=(0, 3))
        clear_trigger_btn = tk.Button(tbox, text="Clear")
        style_push_button(clear_trigger_btn)
        clear_trigger_btn.pack(side="left")

        tk.Label(meta_grid, text="Repeat:").grid(row=2, column=0, sticky="w", pady=2)
        rrow = tk.Frame(meta_grid)
        rrow.grid(row=2, column=1, columnspan=2, sticky="we", padx=(6, 0), pady=2)
        repeat_var = tk.StringVar(value="1")
        tk.Spinbox(rrow, from_=1, to=999, textvariable=repeat_var, width=5, bg="white").pack(side="left")
        tk.Label(rrow, text="Start (ms):").pack(side="left", padx=(8, 4))
        start_delay_var = tk.StringVar(value="25")
        tk.Spinbox(rrow, from_=0, to=10000, increment=5, textvariable=start_delay_var, width=6, bg="white").pack(side="left")

        tk.Label(meta_grid, text="Fixed (ms):").grid(row=3, column=0, sticky="w", pady=2)
        frow = tk.Frame(meta_grid)
        frow.grid(row=3, column=1, columnspan=2, sticky="we", padx=(6, 0), pady=2)
        fixed_delay_var = tk.StringVar(value="50")
        tk.Spinbox(frow, from_=0, to=60000, increment=10, textvariable=fixed_delay_var, width=6, bg="white").pack(side="left")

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

        apply_fixed_btn = tk.Button(frow, text="Apply", command=_apply_fixed_to_steps)
        style_push_button(apply_fixed_btn)
        apply_fixed_btn.pack(side="left", padx=(6, 0))

        tk.Label(right_frame, text="Recorded Steps (Key, Action, Delay ms):", anchor="w").pack(fill="x", pady=(4, 2))
        steps_frame = tk.Frame(right_frame)
        steps_frame.pack(fill="both", expand=True)
        steps_scroll = tk.Scrollbar(steps_frame, orient="vertical")
        steps_listbox = tk.Listbox(steps_frame, height=6, bg="white", yscrollcommand=steps_scroll.set, exportselection=False)
        steps_scroll.config(command=steps_listbox.yview)
        steps_listbox.pack(side="left", fill="both", expand=True)
        steps_scroll.pack(side="right", fill="y")

        step_btns_row, _sbtns = create_button_row(right_frame, [("add", "+ Step"), ("edit", "Edit"), ("del", "Del"), ("up", "Up"), ("dn", "Dn")])
        add_step_btn, edit_step_btn, del_step_btn, up_step_btn, down_step_btn = _sbtns["add"], _sbtns["edit"], _sbtns["del"], _sbtns["up"], _sbtns["dn"]

        step_inline_frame = tk.Frame(right_frame, relief="groove", bd=1, padx=6, pady=6)
        step_inline_title_var = tk.StringVar(value="Add Macro Key")
        tk.Label(step_inline_frame, textvariable=step_inline_title_var, anchor="w", font=("TkDefaultFont", 9, "bold")).pack(fill="x", pady=(0, 4))
        _sig = tk.Frame(step_inline_frame)
        _sig.pack(fill="x")
        _sig.columnconfigure(1, weight=1)
        tk.Label(_sig, text="Key:").grid(row=0, column=0, sticky="w", pady=2)
        step_inline_key_var = tk.StringVar(value="Press any key...")
        step_inline_key_lbl = tk.Label(_sig, textvariable=step_inline_key_var, anchor="w", relief="sunken", bg="white", fg="gray", padx=4, pady=2)
        step_inline_key_lbl.grid(row=0, column=1, sticky="we", padx=(6, 0), pady=2)
        tk.Label(_sig, text="Delay (ms):").grid(row=1, column=0, sticky="w", pady=2)
        step_inline_del_var = tk.StringVar(value="25")
        step_inline_spin = tk.Spinbox(_sig, from_=0, to=60000, increment=5, textvariable=step_inline_del_var, width=10, bg="white")
        step_inline_spin.grid(row=1, column=1, sticky="w", padx=(6, 0), pady=2)
        _sib = tk.Frame(step_inline_frame)
        _sib.pack(fill="x", pady=(6, 0))
        step_inline_ok_btn = tk.Button(_sib, text="OK")
        style_push_button(step_inline_ok_btn)
        step_inline_ok_btn.pack(side="left", fill="x", expand=True, padx=(0, 4))
        step_inline_cancel_btn = tk.Button(_sib, text="Cancel")
        style_push_button(step_inline_cancel_btn)
        step_inline_cancel_btn.pack(side="left", fill="x", expand=True)

        _, _save_btns = create_button_row(right_frame, [("save", "Save Changes")])
        save_btn = _save_btns["save"]

        macro_footer_status_var = tk.StringVar(value="Idle")

        footer_bottom_row = tk.Frame(main_frame)
        footer_bottom_row.pack(fill="x", pady=(6, 0))

        def _ensure_bsd_numlock_on():
            if sys.platform == "win32":
                return
            try:
                numpad_codes = {71, 72, 73, 75, 76, 77, 79, 80, 81, 82, 83}
                if not any(int(m.get("trigger_code", 0) or 0) in numpad_codes for m in list_macros()):
                    return
                import shutil, subprocess
                nl = shutil.which("numlockx") or ("/usr/local/bin/numlockx" if os.path.exists("/usr/local/bin/numlockx") else None)
                if nl:
                    subprocess.Popen([nl, "on"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass

        disable_macros_var = tk.BooleanVar(value=load_macros_disabled())
        if not disable_macros_var.get():
            _ensure_bsd_numlock_on()
        def _on_toggle_disable_macros():
            dis = bool(disable_macros_var.get())
            set_macros_disabled(dis)
            if not dis:
                _ensure_bsd_numlock_on()
        _bsd_dis_note = "\n- GhostBSD / FreeBSD: Automatically turns NumLock ON when Macros opens with triggers active or when re-enabled if any macro uses a Numpad 0-9 trigger (you can still toggle NumLock off manually anytime)." if sys.platform != "win32" else ""
        _dis_sections = [
            (
                "Disable Macro Triggers",
                "- Temporarily pauses all assigned macro trigger keys so typing, chatting, or browsing does not accidentally fire macros.\n"
                "- Preserves all saved trigger key assignments so you can re-enable them with one click.\n"
                "- Hardware Fn + F9 macro recording still works whenever Fn hotkeys are enabled." + _bsd_dis_note,
            ),
        ]
        _dis_row, disable_macros_chk, _ = create_right_checkbox(
            footer_bottom_row,
            "Disable Macro Triggers",
            disable_macros_var,
            command=_on_toggle_disable_macros,
            info_sections=_dis_sections,
        )
        _dis_row.pack(side="right", anchor="e")

        def _close_window():
            global _macros_window
            if state["poll_id"] is not None:
                try:
                    window.after_cancel(state["poll_id"])
                except Exception:
                    pass
            _macros_window = None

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

        def _finish_trigger_capture(code):
            if not state["capturing_trigger"] or not state["draft"]:
                return
            state["capturing_trigger"] = False
            state["pending_mod_id"] = None
            if not state.get("was_disabled_before_capture", False):
                set_macros_disabled(False)
            state["draft"]["trigger_code"] = code
            trigger_var.set(keycode_to_name(code))

        def _start_trigger_capture():
            if not state["draft"]:
                return
            macro_stop_playback()
            state["capturing_trigger"] = True
            state["pending_mod_id"] = None
            state["was_disabled_before_capture"] = load_macros_disabled()
            if not state["was_disabled_before_capture"]:
                set_macros_disabled(True)
            trigger_var.set("Press any key...")
            window.focus_force()

        def _clear_trigger():
            if not state["draft"]:
                return
            if state.get("pending_mod_id"):
                try:
                    window.after_cancel(state["pending_mod_id"])
                except Exception:
                    pass
                state["pending_mod_id"] = None
            if state["capturing_trigger"] and not state.get("was_disabled_before_capture", False):
                set_macros_disabled(False)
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
                if not state.get("was_disabled_before_capture", False):
                    set_macros_disabled(False)
                trigger_var.set(keycode_to_name(state["draft"]["trigger_code"]))
                return "break"

            # Windows sends a phantom Shift_L (42) / Shift_R (54) before Numpad keys when NumLock is toggled
            if code in (42, 54, 29, 97, 56, 100):
                if state.get("pending_mod_id"):
                    try:
                        window.after_cancel(state["pending_mod_id"])
                    except Exception:
                        pass
                state["pending_mod_id"] = window.after(80, lambda c=code: _finish_trigger_capture(c))
                return "break"

            if state.get("pending_mod_id"):
                try:
                    window.after_cancel(state["pending_mod_id"])
                except Exception:
                    pass
                state["pending_mod_id"] = None

            _finish_trigger_capture(code)
            return "break"

        window.bind("<KeyPress>", _on_window_keypress)
        capture_trigger_btn.config(command=_start_trigger_capture)
        clear_trigger_btn.config(command=_clear_trigger)

        step_inline_state = {"active": False, "edit_idx": None, "code": 0, "old_code": 0, "old_pressed": True}

        def _close_inline_step():
            step_inline_state["active"] = False
            step_inline_state["edit_idx"] = None
            try:
                window.unbind("<KeyPress>", step_inline_state.get("bind_id", ""))
            except Exception:
                pass
            step_inline_frame.pack_forget()
            step_btns_row.pack(fill="x", pady=(4, 0), before=save_btn.master)

        def _open_inline_step(edit_idx=None):
            if not state["draft"]:
                return
            if step_inline_state["active"]:
                _close_inline_step()
            try:
                default_gap = max(0, int(fixed_delay_var.get()))
            except ValueError:
                default_gap = 25
            existing_step = state["draft"]["steps"][edit_idx] if edit_idx is not None else None
            step_inline_state.update({"active": True, "edit_idx": edit_idx, "code": existing_step["code"] if existing_step else 0, "old_code": existing_step["code"] if existing_step else 0, "old_pressed": existing_step["pressed"] if existing_step else True})
            step_inline_title_var.set("Edit Macro Step" if existing_step else "Add Macro Key")
            if existing_step:
                step_inline_key_var.set(keycode_to_name(existing_step["code"]))
                step_inline_key_lbl.config(fg="black")
                step_inline_del_var.set(str(existing_step["delay_ms"]))
            else:
                step_inline_key_var.set("Press any key...")
                step_inline_key_lbl.config(fg="gray")
                step_inline_del_var.set(str(default_gap))

            def _on_key(event):
                if not step_inline_state["active"] or window.focus_get() in (step_inline_spin, name_entry, repeat_entry, start_delay_entry, fixed_delay_entry, new_macro_entry):
                    return
                c = keysym_to_keycode(event.keysym, event)
                if c == 0:
                    messagebox.showwarning("Razer Ornata V3 X", f"Unsupported key: {event.keysym}")
                    return "break"
                step_inline_state["code"] = c
                step_inline_key_var.set(keycode_to_name(c))
                step_inline_key_lbl.config(fg="black")
                return "break"

            step_inline_state["bind_id"] = window.bind("<KeyPress>", _on_key, add="+")
            step_btns_row.pack_forget()
            step_inline_frame.pack(fill="x", pady=(4, 0), before=save_btn.master)
            window.focus_force()

        def _commit_inline_step():
            if not state["draft"] or not step_inline_state["active"]:
                return
            try:
                delay_val = max(0, int(step_inline_del_var.get()))
            except ValueError:
                messagebox.showerror("Razer Ornata V3 X", "Invalid delay value.")
                return
            if step_inline_state["code"] == 0:
                messagebox.showwarning("Razer Ornata V3 X", "Press a key first before clicking OK.")
                return
            edit_idx, code_val = step_inline_state["edit_idx"], step_inline_state["code"]
            if edit_idx is None:
                new_steps = [{"code": code_val, "pressed": True, "delay_ms": delay_val}, {"code": code_val, "pressed": False, "delay_ms": delay_val}]
                sel = steps_listbox.curselection()
                ins = sel[0] + 1 if sel else len(state["draft"]["steps"])
                for off, st in enumerate(new_steps):
                    state["draft"]["steps"].insert(ins + off, st)
                _close_inline_step()
                _refresh_steps_list()
                steps_listbox.selection_set(ins + 1)
            else:
                steps = state["draft"]["steps"]
                oc, op = step_inline_state["old_code"], step_inline_state["old_pressed"]
                steps[edit_idx] = {"code": code_val, "pressed": op, "delay_ms": delay_val}
                if code_val != oc:
                    if op and edit_idx + 1 < len(steps) and steps[edit_idx + 1]["code"] == oc and not steps[edit_idx + 1]["pressed"]:
                        steps[edit_idx + 1]["code"] = code_val
                    elif not op and edit_idx - 1 >= 0 and steps[edit_idx - 1]["code"] == oc and steps[edit_idx - 1]["pressed"]:
                        steps[edit_idx - 1]["code"] = code_val
                _close_inline_step()
                _refresh_steps_list()
                steps_listbox.selection_set(edit_idx)

        step_inline_ok_btn.config(command=_commit_inline_step)
        step_inline_cancel_btn.config(command=_close_inline_step)
        def _add_step(): _open_inline_step(None)
        def _edit_step():
            sel = steps_listbox.curselection()
            if state["draft"] and sel:
                _open_inline_step(sel[0])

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

        def _close_inline_new_macro(_event=None):
            new_macro_inline.pack_forget()
            saved_row.pack(fill="x")

        def _commit_inline_new_macro(_event=None):
            val = new_macro_name_var.get().strip()
            if not val:
                messagebox.showwarning("Razer Ornata V3 X", "Enter a macro name.")
                return
            _close_inline_new_macro()
            profile = save_macro({"name": val, "trigger_code": 0, "repeat": 1, "delay_mode": "recorded", "fixed_delay_ms": 50, "start_delay_ms": 25, "steps": []})
            _reload_macro_list(profile["name"])
            if callable(status_callback):
                status_callback()

        def _new_macro():
            new_macro_name_var.set("")
            saved_row.pack_forget()
            new_macro_inline.pack(fill="x")
            new_macro_entry.focus_set()

        new_macro_entry.bind("<Return>", _commit_inline_new_macro)
        new_macro_entry.bind("<Escape>", _close_inline_new_macro)
        create_macro_ok_btn.config(command=_commit_inline_new_macro)
        create_macro_cancel_btn.config(command=_close_inline_new_macro)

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

        def _on_recording_finished():
            # Uniform refresh called by BOTH the Stop button AND hardware Fn + F9
            before_files = {m["filename"] for m in state["macros"]}
            _reload_macro_list()
            added = [m for m in state["macros"] if m["filename"] not in before_files]
            if added:
                _reload_macro_list(select_name=added[-1]["filename"])
            elif state["macros"]:
                import os
                newest = max(state["macros"], key=lambda m: os.path.getmtime(m["path"]))
                _reload_macro_list(select_name=newest["filename"])

        def _start_rec():
            if not macro_start_recording():
                messagebox.showerror(
                    "Razer Ornata V3 X",
                    "Could not start macro recording.",
                    parent=window,
                )
                return
            state["last_helper_state"] = "recording"
            _poll_status()

        def _stop_any():
            st, _count, _name = read_macro_status()
            if st == "recording":
                macro_stop_recording()
                macro_reload()
                state["last_helper_state"] = "idle"
                _on_recording_finished()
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
            if state["poll_id"] is not None:
                try:
                    window.after_cancel(state["poll_id"])
                except Exception:
                    pass
                state["poll_id"] = None

            st, count, active_name = read_macro_status()
            if st == "recording":
                macro_footer_status_var.set(f"Recording ({count} steps)")
                record_btn.config(state="disabled")
                stop_btn.config(state="normal")
            elif st == "playing":
                macro_footer_status_var.set(f"Playing '{active_name}'")
                record_btn.config(state="disabled")
                stop_btn.config(state="normal")
            else:
                macro_footer_status_var.set(f"Idle ({count} saved)")
                record_btn.config(state="normal")
                stop_btn.config(state="disabled")

            if st == "idle" and (state["last_helper_state"] == "recording" or count != len(state["macros"])):
                _on_recording_finished()

            state["last_helper_state"] = st
            if callable(status_callback):
                status_callback()
            state["poll_id"] = window.after(300, _poll_status)

        _reload_macro_list()
        _poll_status()
        return _close_window

    return toggle_slide_drawer(root, "right", _build_mac_drawer, MACROS_BASE_WIDTH, toggle_btn=mac_btn)
