#!/usr/bin/env python3

import sys
import tkinter as tk
from tkinter import ttk
from ornata_gui_theme import BASE_HEIGHT, MACROS_BASE_WIDTH, MAIN_BASE_WIDTH, get_uniform_layout, SegmentedBar, apply_even_padding, create_right_checkbox, create_section_frame, create_segmented_section, create_toggle_bar, get_toggle_bar_font, setup_uniform_window
from ornata_gui_utils import _is_low_res_display, _pick_ui_font_family, apply_dynamic_scale_factor, apply_ui_scale_fonts, bind_proportional_resize, get_scaled_window_size, load_ui_scale_name, save_ui_scale_name, style_push_button

class SegmentedToggle:
    def __init__(
        self,
        parent,
        left_text,
        right_text,
        value=False,
        command=None
    ):
        self.command = command
        self.value = bool(value)

        self.modes = (
            left_text,
            right_text
        )

        self.canvas = tk.Canvas(
            parent,
            width=90,
            height=24,
            highlightthickness=0,
            bd=0
        )

        self.canvas.pack()

        self.canvas.bind(
            "<Button-1>",
            self._click
        )

        self.canvas.bind(
            "<Configure>",
            lambda event: self._draw()
        )

        self.canvas.after(
            1,
            self._draw
        )

    def _draw(self):
        self.canvas.delete("all")

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width <= 1:
            return

        segment_width = width / 2

        self.canvas.create_rectangle(
            0,
            0,
            width,
            height,
            outline="",
            fill="#d9d9d9"
        )

        selected = 1 if self.value else 0

        self.canvas.create_rectangle(
            selected * segment_width,
            0,
            (selected + 1) * segment_width,
            height,
            outline="",
            fill="#4a4a4a"
        )

        for index, text in enumerate(self.modes):
            self.canvas.create_text(
                index * segment_width + segment_width / 2,
                height / 2,
                text=text,
                font=get_toggle_bar_font(self.canvas),
                fill=(
                    "white"
                    if index == selected
                    else "black"
                )
            )

    def _click(self, event):
        width = self.canvas.winfo_width()

        if width <= 1:
            return

        self.value = event.x >= width / 2

        self._draw()

        if self.command is not None:
            self.command(self.value)

    def set(self, value):
        self.value = bool(value)
        self._draw()

    def get(self):
        return self.value

class SegmentedSelector:
    def __init__(
        self,
        parent,
        options,
        value=None,
        variable=None,
        command=None
    ):
        self.command = command
        self.options = tuple(options)
        self.variable = variable
        self.value = (
            variable.get()
            if variable is not None
            else value
        )

        if self.variable is not None:
            self.variable.trace_add(
                "write",
                self._variable_changed
            )

        self.canvas = create_toggle_bar(parent)

        self.canvas.bind(
            "<Button-1>",
            self._click
        )

        self.canvas.bind(
            "<Configure>",
            lambda event: self._draw()
        )

        self.canvas.after(
            1,
            self._draw
        )

    def _variable_changed(
        self,
        *args
    ):
        self.value = self.variable.get()
        self._draw()

    def _draw(self):
        self.canvas.delete("all")

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width <= 1:
            return

        segment_width = width / len(self.options)

        self.canvas.create_rectangle(
            0,
            0,
            width,
            height,
            outline="",
            fill="#d9d9d9"
        )

        if self.value in self.options:
            selected = self.options.index(
                self.value
            )

            self.canvas.create_rectangle(
                selected * segment_width,
                0,
                (selected + 1) * segment_width,
                height,
                outline="",
                fill="#4a4a4a"
            )
        else:
            selected = -1

        for index, text in enumerate(self.options):
            self.canvas.create_text(
                index * segment_width + segment_width / 2,
                height / 2,
                text=text,
                font=get_toggle_bar_font(self.canvas),
                fill=(
                    "white"
                    if index == selected
                    else "black"
                )
            )

    def _click(self, event):
        width = self.canvas.winfo_width()

        if width <= 1:
            return

        segment_width = width / len(self.options)

        index = int(event.x / segment_width)

        if index < 0:
            index = 0
        elif index >= len(self.options):
            index = len(self.options) - 1

        self.value = self.options[index]

        if self.variable is not None:
            self.variable.set(
                self.value
            )
        else:
            self._draw()

        if self.command is not None:
            self.command()

    def set(self, value):
        self.value = value
        self._draw()

    def get(self):
        return self.value

def build_gui(
    root,
    current_color,
    update_status_color,
    set_color,
    choose_color,
    filter_colors,
    set_brightness,
    set_effect,
    set_builtin_effect,
    open_custom_effects,
    open_macros,
    set_backlight,
    set_game_led,
    set_num_lock,
    set_caps_lock,
    set_scroll_lock,
    lock_states,
    exit_gui,
):

    root.title("Razer Ornata V3 X")
    _tier = "Very Small" if load_ui_scale_name() == "Very Small" else "Normal"
    apply_ui_scale_fonts(root, _tier)
    from ornata_gui_window_manager import load_gui_window_state as _early_load_state
    _em, _el = _early_load_state()
    root._gui_locked = bool(_el)
    root._normal_scale_mult = (_em if _el else 1.0)
    setup_uniform_window(root, MAIN_BASE_WIDTH, BASE_HEIGHT, _tier)
    from ornata_gui_window_manager import attach_normal_resize_grip, bring_window_to_front
    attach_normal_resize_grip(root)

    title = tk.Label(
        root,
        text="Razer Ornata V3 X",
        font=(_pick_ui_font_family(root), 14 if _tier == "Very Small" else 22, "bold")
    )
    title.pack(pady=(6 if _tier == "Very Small" else 12, 4 if _tier == "Very Small" else 10))

    color_frame = create_section_frame(root, "Color", outer_padx=14)
    from ornata_gui_ui import attach_section_guide
    attach_section_guide(color_frame, root, "Color", "Static Color Selection", [
        ("Preset Dropdown, Set Color & Choose", "- Dropdown: Pick from named presets (WoW, Razer-Style, W3C CSS, ISCC-NBS).\n- Set Color: Applies the selected preset immediately across all keyboard zones.\n- Choose: Opens the RGB color picker and custom preset manager (Add / Edit / Remove)."),
    ])

    from ornata_gui_colors import load_colors as _load_colors_ref
    color_names = list(getattr(_load_colors_ref, "dropdown_names", []))
    if not color_names:
        _load_colors_ref()
        color_names = list(getattr(_load_colors_ref, "dropdown_names", []))

    color_controls = tk.Frame(color_frame)
    color_controls.pack(fill="x", padx=(2 if _tier == "Very Small" else 4))

    color_entry = ttk.Combobox(
        color_controls,
        values=color_names,
        width=(13 if _tier == "Very Small" else 20)
    )
    color_entry.pack(
        side="left",
        fill="x",
        expand=True,
        padx=(0, 4 if _tier == "Very Small" else 6)
    )

    set_color_button = tk.Button(
        color_controls,
        text="Set Color",
        width=8,
        padx=6,
        pady=4,
        command=set_color
    )
    style_push_button(set_color_button)
    set_color_button.pack(side="left")

    choose_color_button = tk.Button(
        color_controls,
        text="Choose",
        width=6,
        padx=6,
        pady=4,
        command=choose_color
    )
    style_push_button(choose_color_button)
    choose_color_button.pack(
        side="left",
        padx=(3 if _tier == "Very Small" else 5, 0)
    )

    color_entry.bind("<KeyRelease>", filter_colors)
    color_entry.bind("<Return>", lambda _e: set_color())
    brightness_frame = create_section_frame(root, "Brightness", outer_padx=14)
    attach_section_guide(brightness_frame, root, "Brightness", "Keyboard Brightness (0 - 100)", [
        ("Hardware & Effect Brightness", "- Controls the keyboard LED intensity from 0 (dark) to 100 (full output).\n- Also scales Typing and Audio Reactive effects proportionally, and syncs live with Fn + F11 / F12."),
    ])

    brightness_var = tk.StringVar(
        value="100"
    )

    brightness_scale = tk.Scale(
        brightness_frame,
        from_=0,
        to=100,
        orient="horizontal",
        variable=brightness_var,
        command=set_brightness,
        showvalue=True,
        length=320
    )

    brightness_scale.pack(
       # side="left",
        padx=14
    )


    effect_var = tk.StringVar(
        value="Static"
    )

    effect_positions = {
        0: "None",
        1: "Static",
        2: "Breathing",
        3: "Spectrum"
    }

    effect_frame, effect_selector = create_segmented_section(
        root,
        "Built in effects",
        effect_positions.values(),
        variable=effect_var,
        command=set_builtin_effect,
        outer_padx=14
    )
    attach_section_guide(effect_frame, root, "Built in effects", "Built-in Keyboard Effects", [
        ("Hardware Lighting Modes", "- None: Turns active lighting effects off.\n- Static: Holds your chosen solid color across all zones.\n- Breathing: Pulses the keyboard's fixed built-in blue breathing effect in hardware.\n- Spectrum: Cycles continuously through the full RGB spectrum in hardware."),
    ])

    tk.Frame(
        root,
        height=2 if _tier == "Very Small" else 4
    ).pack()

    control_frame = tk.Frame(root)

    control_frame.pack(
        fill="x",
        padx=14,
        pady=4
    )

    control_frame.grid_columnconfigure(
        0,
        weight=1
    )

    control_frame.grid_columnconfigure(
        1,
        weight=1
    )

    control_frame.grid_columnconfigure(
        2,
        weight=1
    )

    backlight_frame = tk.Frame(control_frame)

    backlight_frame.grid(
        row=0,
        column=0,
        sticky="nw",
        pady=(0, 5)
    )

    tk.Label(
        backlight_frame,
        text="Backlight"
    ).pack()

    backlight_control = tk.Frame(backlight_frame)

    backlight_control.pack()

    backlight_slider = SegmentedToggle(
        backlight_control,
        "OFF",
        "ON",
        value=True,
        command=set_backlight
    )

    game_led_frame = tk.Frame(control_frame)

    game_led_frame.grid(
        row=0,
        column=1,
        sticky="n",
        pady=(0, 5)
    )

    tk.Label(
        game_led_frame,
        text="Game LED"
    ).pack()

    game_led_control = tk.Frame(game_led_frame)

    game_led_control.pack()

    game_led_slider = SegmentedToggle(
        game_led_control,
        "OFF",
        "ON",
        value=False,
        command=set_game_led
    )

    lock_gui_frame = tk.Frame(control_frame)

    lock_gui_frame.grid(
        row=0,
        column=2,
        sticky="ne",
        pady=(0, 5)
    )

    tk.Label(
        lock_gui_frame,
        text="Lock GUI"
    ).pack()

    lock_gui_control = tk.Frame(lock_gui_frame)

    lock_gui_control.pack()

    def _on_lock_gui_toggle(val):
        locked = bool(val)
        if callable(getattr(root, "_set_gui_locked", None)):
            root._set_gui_locked(locked)
        from ornata_gui_status import set_status
        set_status(f"Lock GUI: {'ON' if locked else 'OFF'}", root, force=True)

    from ornata_gui_window_manager import load_gui_window_state
    _init_m, _init_locked = load_gui_window_state()
    root._gui_locked = bool(_init_locked)
    root._normal_scale_mult = (_init_m if _init_locked else 1.0)
    lock_gui_slider = SegmentedToggle(
        lock_gui_control,
        "OFF",
        "ON",
        value=_init_locked,
        command=_on_lock_gui_toggle
    )

    num_lock_frame = tk.Frame(control_frame)

    num_lock_frame.grid(
        row=1,
        column=0,
        sticky="nw"
    )

    tk.Label(
        num_lock_frame,
        text="Num Lock"
    ).pack()

    num_lock_control = tk.Frame(num_lock_frame)

    num_lock_control.pack()

    num_lock_slider = SegmentedToggle(
        num_lock_control,
        "OFF",
        "ON",
        value=lock_states["num"],
        command=set_num_lock
    )


    caps_lock_frame = tk.Frame(control_frame)

    caps_lock_frame.grid(
        row=1,
        column=1,
        sticky="n"
    )

    tk.Label(
        caps_lock_frame,
        text="Caps Lock"
    ).pack()

    caps_lock_control = tk.Frame(caps_lock_frame)

    caps_lock_control.pack()

    caps_lock_slider = SegmentedToggle(
        caps_lock_control,
        "OFF",
        "ON",
        value=lock_states["caps"],
        command=set_caps_lock
    )


    scroll_lock_frame = tk.Frame(control_frame)

    scroll_lock_frame.grid(
        row=1,
        column=2,
        sticky="ne"
    )

    tk.Label(
        scroll_lock_frame,
        text="Scroll Lock"
    ).pack()

    scroll_lock_control = tk.Frame(scroll_lock_frame)

    scroll_lock_control.pack()

    scroll_lock_slider = SegmentedToggle(
        scroll_lock_control,
        "OFF",
        "ON",
        value=lock_states["scroll"],
        command=set_scroll_lock
    )

    custom_button_frame = tk.Frame(root)

    custom_button_frame.pack(
        pady=4
    )


    status_var = tk.StringVar(
        value="Ready"
    )

    color_value_var = tk.StringVar()
    rgb_value_var = tk.StringVar()
    distance_value_var = tk.StringVar()
    brightness_value_var = tk.StringVar()
    effect_value_var = tk.StringVar()
    device_value_var = tk.StringVar(value="Checking...")
    message_value_var = tk.StringVar(value="")
    macro_value_var = tk.StringVar(value="Idle")

    effect_value_var.set(
        f"Built-in: {effect_var.get()}"
    )

    # Razer Ornata V3 X status

    status_container = create_section_frame(root, "Status", outer_padx=14)
    attach_section_guide(status_container, root, "Status", "Status & First-Run Setup", [
        ("Lock GUI OFF (Setup Mode)", "- Adjust GUI Size (80% - 130%) and configure Fn hotkeys, Windows startup, and Tray on Exit.\n- Set Lock GUI to ON to save your window layout and switch Status to live telemetry."),
        ("Lock GUI ON (Live Telemetry)", "- Displays real-time Color, Device connection, active Effect, Speed, and Macro status."),
    ])
    status_container.pack_configure(expand=False)

    status_body = tk.Frame(status_container)
    status_body.pack(fill="x", padx=12, pady=4)

    color_pair = tk.Frame(status_body)
    color_pair.pack(fill="x", pady=1)
    tk.Label(color_pair, text="Color:", anchor="w").pack(side="left")
    tk.Label(color_pair, textvariable=color_value_var, anchor="w").pack(side="left", padx=(5, 0))

    color_distance_pair = tk.Frame(status_body)
    color_distance_pair.pack(fill="x", pady=1)
    tk.Label(color_distance_pair, text="Color Distance:", anchor="w").pack(side="left")
    tk.Label(color_distance_pair, textvariable=distance_value_var, anchor="w").pack(side="left", padx=(5, 0))

    device_pair = tk.Frame(status_body)
    device_pair.pack(fill="x", pady=1)
    tk.Label(device_pair, text="Device:", anchor="w").pack(side="left")
    tk.Label(device_pair, textvariable=device_value_var, anchor="w").pack(side="left", padx=(5, 0))

    effect_display_var = tk.StringVar()
    def _sync_effect_display(*_args):
        txt = effect_value_var.get().strip()
        if "Audio Reactive" in txt and "(" in txt and ")" in txt:
            inner = txt.split("(", 1)[1].rsplit(")", 1)[0]
            parts = [x.strip() for x in inner.split(",")]
            mode_or_theme = parts[-1] if parts else ""
            if mode_or_theme == "Effect Pulse":
                try:
                    from ornata_gui_audio import get_last_target_effect
                    _, mode_or_theme = get_last_target_effect()
                except Exception:
                    pass
            txt = f"Custom: Audio Reactive ({mode_or_theme})" if mode_or_theme else "Custom: Audio Reactive"
        else:
            for sp_name in ("Very Slow", "Very Fast", "Slow", "Normal", "Fast"):
                txt = (
                    txt.replace(f" ({sp_name})", "")
                    .replace(f"({sp_name}, ", "(")
                    .replace(f", {sp_name})", ")")
                    .replace(f"({sp_name})", "")
                )
        effect_display_var.set(txt.strip())
    effect_value_var.trace_add("write", _sync_effect_display)
    _sync_effect_display()

    effect_pair = tk.Frame(status_body)
    effect_pair.pack(fill="x", pady=1)
    tk.Label(effect_pair, text="Effect:", anchor="w").pack(side="left")
    tk.Label(effect_pair, textvariable=effect_display_var, anchor="w").pack(side="left", padx=(5, 0))

    speed_role_var = tk.StringVar(value="Normal Theme Speed")
    def _sync_speed_role(*_args):
        eff_txt = effect_value_var.get().strip()
        if eff_txt.startswith("Built-in:") or eff_txt in ("", "None"):
            speed_role_var.set("Built-in speed")
            return
        found = "Normal"
        for sp_name in ("Very Slow", "Very Fast", "Slow", "Normal", "Fast"):
            if sp_name in eff_txt:
                found = sp_name
                break
        role = "Audio Sampling" if "Audio Reactive" in eff_txt else "Theme Speed"
        speed_role_var.set(f"{found} {role}")
    effect_value_var.trace_add("write", _sync_speed_role)
    _sync_speed_role()
    speed_role_pair = tk.Frame(status_body)
    speed_role_pair.pack(fill="x", pady=1)
    tk.Label(speed_role_pair, text="Speed:", anchor="w").pack(side="left")
    tk.Label(speed_role_pair, textvariable=speed_role_var, anchor="w").pack(side="left", padx=(5, 0))

    message_pair = tk.Frame(status_body)
    tk.Label(message_pair, text="Message:", anchor="w").pack(side="left")
    tk.Label(
        message_pair,
        textvariable=message_value_var,
        wraplength=340,
        justify="left",
        anchor="w"
    ).pack(side="left", padx=(5, 0))

    def _toggle_message_row(*_args):
        if not getattr(root, "_gui_locked", False):
            if message_pair.winfo_ismapped():
                message_pair.pack_forget()
            return
        if message_value_var.get():
            if not message_pair.winfo_ismapped():
                message_pair.pack(before=macro_pair, fill="x", pady=1)
        else:
            if message_pair.winfo_ismapped():
                message_pair.pack_forget()

    message_value_var.trace_add("write", _toggle_message_row)

    macro_pair = tk.Frame(status_body)
    macro_pair.pack(fill="x", pady=1)
    tk.Label(macro_pair, text="Macro:", anchor="w").pack(side="left")
    tk.Label(macro_pair, textvariable=macro_value_var, anchor="w").pack(side="left", padx=(5, 0))

    compact_scale_var = tk.BooleanVar(value=False)
    _size_map = {"80%": 0.85, "90%": 0.90, "100%": 1.00, "115%": 1.15, "130%": 1.30}
    _rev_size_map = {0.85: "80%", 0.80: "80%", 0.90: "90%", 1.00: "100%", 1.15: "115%", 1.30: "130%"}
    _target_m = float(_init_m if _init_locked else 1.0)
    _init_label = _rev_size_map[min(_rev_size_map, key=lambda k: abs(k - _target_m))]
    gui_size_var = tk.StringVar(value=_init_label)

    def _on_gui_size_selected(lbl):
        if getattr(root, "_gui_locked", False):
            return
        mult = _size_map.get(lbl, 1.0)
        if callable(getattr(root, "_apply_scale_step", None)):
            root._apply_scale_step(mult, persist=True)
        from ornata_gui_status import set_status
        import time
        set_status(f"GUI Size: {lbl}", root, force=True)
        root._status_lock_until = time.monotonic() + 0.25

    lock_tip_pair = tk.Frame(status_body)
    lock_setup_hdr = tk.Label(
        lock_tip_pair,
        text="Setup Required:",
        fg="#b45309",
        font=(_pick_ui_font_family(root), 8 if _tier == "Very Small" else 9, "bold"),
        anchor="w",
    )
    lock_setup_hdr._is_warning_label = True
    lock_setup_hdr.pack(side="top", fill="x")

    lock_tip_lbl = tk.Label(
        lock_tip_pair,
        text="Configure options below, then set Lock GUI ON.",
        fg="#b45309",
        font=(_pick_ui_font_family(root), 8 if _tier in ("Very Small", "Small") else 9),
        anchor="w",
    )
    lock_tip_lbl._is_warning_label = True
    lock_tip_lbl._base_font_size = 8 if _tier in ("Very Small", "Small") else 9
    lock_tip_lbl.pack(side="top", fill="x", pady=(0, 4))

    size_box = tk.Frame(lock_tip_pair)
    size_box.pack(side="top", fill="x")

    size_bar = SegmentedBar(
        size_box,
        ("80%", "90%", "100%", "115%", "130%"),
        variable=gui_size_var,
        command=_on_gui_size_selected
    )

    from ornata_gui_theme import create_right_checkbox
    fn_hotkeys_var = tk.BooleanVar(master=root, value=False)
    root.fn_hotkeys_var = fn_hotkeys_var
    minimize_to_tray_var = tk.BooleanVar(master=root, value=True)
    root.minimize_to_tray_var = minimize_to_tray_var

    status_row = tk.Frame(root)

    status_top = tk.Frame(status_row)
    status_top.pack(side="top", fill="x", pady=(0, 2))

    tk.Label(
        status_top,
        text="Last Action:",
        font=("TkDefaultFont", 8 if _tier == "Very Small" else 10, "bold")
    ).pack(side="left", anchor="w", padx=(0, 6))

    _last_action_lbl = tk.Label(
        status_top,
        textvariable=status_var,
        anchor="w",
        justify="left"
    )
    _last_action_lbl.pack(side="left", fill="x", expand=True)
    _last_action_lbl.bind("<Configure>", lambda e, l=_last_action_lbl: l.config(wraplength=max(140, e.width - 4)))

    status_bottom = tk.Frame(status_row)
    if sys.platform == "win32":
        status_bottom.pack(side="top", fill="x", pady=(1, 2))

    right_col = tk.Frame(status_bottom)
    right_col.pack(side="right", fill="x", expand=True)

    def _win_startup_lnk_path():
        import os
        appdata = os.environ.get("APPDATA", os.path.expanduser("~\\AppData\\Roaming"))
        return os.path.join(appdata, "Microsoft", "Windows", "Start Menu", "Programs", "Startup", "Razer Ornata V3 X.lnk")

    def _get_win_startup_enabled():
        if sys.platform != "win32":
            return False
        try:
            import os
            return os.path.isfile(_win_startup_lnk_path())
        except Exception:
            return False

    def _set_win_startup_enabled(enabled):
        if sys.platform != "win32":
            return
        try:
            import os, subprocess, winreg
            lnk_path = _win_startup_lnk_path()
            app_dir = os.path.dirname(os.path.abspath(__file__))
            bat_path = os.path.join(app_dir, "start-ornata-windows.bat")
            ico_path = os.path.join(app_dir, "ornata.ico")
            try:
                with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run") as k:
                    winreg.DeleteValue(k, "RazerOrnataV3X")
            except Exception:
                pass
            if enabled:
                os.makedirs(os.path.dirname(lnk_path), exist_ok=True)
                ps_cmd = (
                    f'$ws = New-Object -ComObject WScript.Shell; '
                    f'$s = $ws.CreateShortcut("{lnk_path}"); '
                    f'$s.TargetPath = "{bat_path}"; '
                    f'$s.Arguments = "--minimized"; '
                    f'$s.WorkingDirectory = "{app_dir}"; '
                    f'$s.IconLocation = "{ico_path},0"; '
                    f'$s.WindowStyle = 7; '
                    f'$s.Save()'
                )
                subprocess.run(
                    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_cmd],
                    check=False,
                    creationflags=0x08000000,
                )
            else:
                if os.path.isfile(lnk_path):
                    os.remove(lnk_path)
        except Exception:
            pass

    _startup_init = _get_win_startup_enabled()
    if _startup_init:
        _set_win_startup_enabled(True)
    win_startup_var = tk.BooleanVar(master=root, value=_startup_init)
    root.win_startup_var = win_startup_var
    import threading
    win_startup_var.trace_add("write", lambda *_: threading.Thread(target=_set_win_startup_enabled, args=(bool(win_startup_var.get()),), daemon=True).start())
    win_startup_check = None
    minimize_to_tray_check = None
    from ornata_gui_theme import attach_info_link
    _fn_sections = [
        (
            "Supported Fn Key Combinations (F1-F12)",
            "- Fn + F1: Mute / Unmute audio\n"
            "- Fn + F2 / F3: Volume Down / Volume Up\n"
            "- Fn + F5 / F6 / F7: Previous / Play-Pause / Next Track\n"
            "- Fn + F8: Toggle Keyboard Backlight ON / OFF\n"
            "- Fn + F9: Start / Stop Macro Recording (M LED)\n"
            "- Fn + F10: Toggle Game Mode (G LED)\n"
            "- Fn + F11 / F12: Brightness Down / Up (10% steps)",
        ),
        (
            "When Off (Native Firmware Mode)",
            "- Keeps the keyboard in native hardware mode without activating the software vendor HID Fn listener.\n"
            "- Fn + F9 and Fn + F10 only trigger onboard firmware indicators (which automatically turn back off within ~2 seconds when Fn hotkeys is OFF).\n"
            "- Turn Fn hotkeys ON if you want Fn + F9 macro recording and live GUI synchronization for Fn + F8-F12.",
        ),
    ]
    _startup_sections = [
        (
            "Launch at Windows Startup",
            "- Creates a Windows Startup folder shortcut that launches Razer Ornata V3 X minimized in the system tray when you sign in.\n"
            "- Restores your saved lighting effect, color, and brightness automatically at login.",
        ),
    ]
    _tray_sections = [
        (
            "Minimize to System Tray on Exit",
            "- When ON, clicking the window close button (X) or Exit hides the GUI to the system tray instead of stopping the background helper.\n"
            "- Keeps Fn hotkeys, global macro triggers, and active lighting running cleanly in the background.",
        ),
    ]

    setup_checkbox_specs = [
        ("Fn hotkeys", fn_hotkeys_var, "fn_hotkeys"),
    ]
    if sys.platform == "win32":
        setup_checkbox_specs.append(("Windows startup", win_startup_var, "win_startup"))
        setup_checkbox_specs.append(("Tray on Exit", minimize_to_tray_var, "tray_exit"))

    setup_checkbox_rows = {}
    for idx, (lbl_txt, var_obj, key_name) in enumerate(setup_checkbox_specs):
        row_w, chk_w, lbl_w = create_right_checkbox(lock_tip_pair, lbl_txt, var_obj, tier=_tier)
        if key_name == "fn_hotkeys":
            attach_info_link(row_w, root, "Fn Hotkeys", "Fn Hotkeys (F1-F12)", _fn_sections)
        elif key_name == "win_startup":
            attach_info_link(row_w, root, "Windows startup", "Windows Startup", _startup_sections)
        elif key_name == "tray_exit":
            attach_info_link(row_w, root, "Tray on Exit", "Tray on Exit", _tray_sections)
        row_w._ui_role = "setup_checkbox"
        row_w.pack(side="top", anchor="e", pady=(8 if idx == 0 else 2, 2))
        setup_checkbox_rows[key_name] = row_w

    win_startup_check = None

    minimize_to_tray_check = None
    from ornata_gui_theme import attach_info_link
    _fn_sections = [
        (
            "Supported Fn Key Combinations (F1-F12)",
            "- Fn + F1: Mute / Unmute audio\n"
            "- Fn + F2 / F3: Volume Down / Volume Up\n"
            "- Fn + F5 / F6 / F7: Previous / Play-Pause / Next Track\n"
            "- Fn + F8: Toggle Keyboard Backlight ON / OFF\n"
            "- Fn + F9: Start / Stop Macro Recording (M LED)\n"
            "- Fn + F10: Toggle Game Mode (G LED)\n"
            "- Fn + F11 / F12: Brightness Down / Up (10% steps)",
        ),
        (
            "Why Off Is Recommended",
            "- Keeps the keyboard in native hardware mode without activating the global keyboard hook or vendor HID Fn listener.\n"
            "- Avoids driver-mode conflicts with other Razer utilities (the system tray icon remains active and event-driven).",
        ),
    ]
    _tray_sections = [
        (
            "Minimize to System Tray on Exit",
            "- When ON, clicking the window close button (X) or Exit hides the GUI to the system tray instead of stopping the background helper.\n"
            "- Keeps Fn hotkeys, global macro triggers, and active lighting running cleanly in the background.",
        ),
    ]


    win_startup_check = setup_checkbox_rows.get("win_startup")
    minimize_to_tray_check = setup_checkbox_rows.get("tray_exit")

    _normal_status_rows = (color_pair, color_distance_pair, device_pair, effect_pair, speed_role_pair, macro_pair)
    for _sr in _normal_status_rows:
        _sr._lock_view = "status"
    message_pair._lock_view = "status_message"
    lock_tip_pair._lock_view = "setup"

    def _sync_size_bar_lock(locked):
        if locked:
            if lock_tip_pair.winfo_ismapped():
                lock_tip_pair.pack_forget()
            for sr in _normal_status_rows:
                if not sr.winfo_ismapped():
                    sr.pack(fill="x", pady=1)
            _toggle_message_row()
        else:
            for sr in _normal_status_rows + (message_pair,):
                if sr.winfo_ismapped():
                    sr.pack_forget()
            if not lock_tip_pair.winfo_ismapped():
                lock_tip_pair.pack(fill="x", pady=2)
    def _select_saved_scale_label():
        _was_locked = bool(getattr(root, "_gui_locked", False))
        root._gui_locked = False
        try:
            _on_gui_size_selected(_init_label)
        finally:
            root._gui_locked = _was_locked
    root._select_saved_scale_label = _select_saved_scale_label
    root._sync_size_bar_lock = _sync_size_bar_lock
    _sync_size_bar_lock(bool(_init_locked))

    bottom_frame = tk.Frame(root)

    status_row.pack(
        after=status_container,
        fill="x",
        padx=14,
        pady=(2, 4)
    )

    bottom_frame.pack(
        after=status_row,
        fill="x",
        padx=14,
        pady=(2, 6)
    )






    def _on_toggle_compact_scale():
        tier = "Very Small" if compact_scale_var.get() else "Normal"
        save_ui_scale_name(tier)
        apply_ui_scale_fonts(root, tier)
        apply_dynamic_scale_factor(root, 0.68 if tier == "Very Small" else 1.00)
        apply_even_padding(root, tier)
        is_c = (tier == "Very Small")
        color_entry.configure(width=(9 if is_c else 16))
        def _set_scales_len(w, ln):
            if w.winfo_class() == "Scale":
                w.configure(length=ln)
            for ch in w.winfo_children():
                _set_scales_len(ch, ln)
        _set_scales_len(brightness_frame, 270 if is_c else 400)
        set_color_button.configure(width=(7 if is_c else 10), padx=(4 if is_c else 10))
        choose_color_button.configure(width=(6 if is_c else 8), padx=(4 if is_c else 10))
        custom_effects_button.master.pack_configure(fill="x")
        for _b in (custom_effects_button, macros_button, exit_button):
            _b.configure(width=0, padx=(4 if is_c else 10), pady=(2 if is_c else 4))
        root.update_idletasks()
        nw, nh = get_scaled_window_size(root, MAIN_BASE_WIDTH, BASE_HEIGHT, tier)
        title.configure(font=(_pick_ui_font_family(root), 14 if is_c else 22, "bold"))
        title.pack_configure(pady=(6 if is_c else 12, 6 if is_c else 10))
        _lay = get_uniform_layout(tier)
        for _frm in (color_frame, brightness_frame, effect_frame, control_frame, status_container, status_row):
            _frm.pack_configure(padx=_lay["outer_padx"], pady=(0, _lay["frame_gap"]))
        bottom_frame.pack_configure(padx=_lay["outer_padx"], pady=(2 if is_c else 4, 4 if is_c else 6))
        for _eb in effect_frame.winfo_children():
            _eb.pack_configure(fill="x", padx=0)
            for _btn in (_eb.winfo_children() if _eb.winfo_class() == "Frame" else [_eb]):
                if _btn.winfo_class() == "Button":
                    _btn.configure(width=0, padx=(2 if is_c else 10))
                    _btn.pack_configure(side="left", expand=True, fill="x", padx=2)
        bottom_frame.pack_configure(pady=(4 if is_c else 15))
        def _resize_360_widgets(w, target_w):
            try:
                if int(w.cget("width") or 0) in (270, 360):
                    w.configure(width=target_w)
            except Exception:
                pass
            for ch in w.winfo_children():
                _resize_360_widgets(ch, target_w)
        def _scale_toggle_btns(w):
            try:
                if w.winfo_class() == "Canvas":
                    sz = 8 if tier == "Very Small" else (7 if is_c else 9)
                    _wt = "normal" if tier == "Very Small" else "bold"
                    _fam = _pick_ui_font_family(root)
                    for iid in w.find_all():
                        if w.type(iid) == "text":
                            w.itemconfigure(iid, font=(_fam, sz, _wt))
            except Exception:
                pass
            for ch in w.winfo_children():
                _scale_toggle_btns(ch)
        _scale_toggle_btns(root)
        _resize_360_widgets(root, 270 if tier == "Very Small" else 360)
        root.update_idletasks()
        if not is_c:
            _sm, _sl = load_gui_window_state()
            root._normal_scale_mult = (_sm if (_sl or getattr(root, "_gui_locked", False)) else 1.0)
        setup_uniform_window(root, MAIN_BASE_WIDTH, BASE_HEIGHT, tier)
        if callable(getattr(root, "_sync_resize_grip", None)):
            root._sync_resize_grip()
        if callable(getattr(root, "_dock_reflow", None)):
            def _reflow_and_raise():
                from ornata_gui_ui import bring_app_group_to_front
                root._dock_reflow()
                bring_app_group_to_front(root)
            root.after(20, _reflow_and_raise)
        for w in list(getattr(root, "_docked_children", [])):
            if w.winfo_exists():
                apply_ui_scale_fonts(w, tier)
                apply_dynamic_scale_factor(w, 0.68 if tier == "Very Small" else 1.00)
                apply_even_padding(w, tier)
                setup_uniform_window(w, (MACROS_BASE_WIDTH if "Macros" in w.title() else MAIN_BASE_WIDTH), BASE_HEIGHT, tier)
        if not is_c and callable(getattr(root, "_apply_continuous_scale", None)):
            root._apply_continuous_scale(getattr(root, "_normal_scale_mult", 1.0))
        root.event_generate("<Configure>")

    root._layout_refs = {
        "title": title,
        "color_entry": color_entry,
        "set_color_button": set_color_button,
        "choose_color_button": choose_color_button,
        "size_bar": size_bar,
        # ... keep the rest of root._layout_refs unchanged ...
        "custom_effects_button": None,
        "macros_button": None,
        "exit_button": None,
        "color_frame": color_frame,
        "brightness_frame": brightness_frame,
        "effect_frame": effect_frame,
        "control_frame": control_frame,
        "status_row": status_row,
        "status_container": status_container,
        "status_body": status_body,
        "message_pair": message_pair,
        "macro_pair": macro_pair,
        "lock_tip_pair": lock_tip_pair,
        "bottom_frame": bottom_frame,
    }
    from ornata_gui_theme import apply_main_window_layout
    root._apply_continuous_scale = lambda mult: apply_main_window_layout(root, mult)




    bottom_button_frame = tk.Frame(bottom_frame)

    bottom_button_frame.pack(
        fill="x",
        pady=(0, 0)
    )
    for _col in (0, 1, 2):
        bottom_button_frame.columnconfigure(_col, weight=1)

    custom_effects_button = tk.Button(
        bottom_button_frame,
        text="Custom Effects...",
        padx=(2 if _tier == "Very Small" else 10),
        pady=4,
        command=open_custom_effects
    )

    style_push_button(custom_effects_button)

    custom_effects_button.grid(row=0, column=0, sticky="ew", padx=(0, 4))


    macros_button = tk.Button(
        bottom_button_frame,
        text="Macros...",
        padx=(2 if _tier == "Very Small" else 10),
        pady=4,
        command=open_macros
    )

    style_push_button(macros_button)

    macros_button.grid(row=0, column=1, sticky="ew", padx=4)


    exit_button = tk.Button(
        bottom_button_frame,
        text="Exit",
        padx=(2 if _tier == "Very Small" else 10),
        pady=4,
        command=exit_gui
    )

    style_push_button(exit_button)

    exit_button.grid(row=0, column=2, sticky="ew", padx=(4, 0))
    root._layout_refs.update({"custom_effects_button": custom_effects_button, "macros_button": macros_button, "exit_button": exit_button})


    _on_toggle_compact_scale()
    root.after(20, _on_toggle_compact_scale)

    from types import SimpleNamespace
    _res = (
        color_entry,
        brightness_var,
        effect_var,
        status_var,
        color_value_var,
        rgb_value_var,
        distance_value_var,
        brightness_value_var,
        effect_value_var,
        device_value_var,
        message_value_var,
        macro_value_var,
        backlight_slider,
        game_led_slider,
        num_lock_slider,
        caps_lock_slider,
        scroll_lock_slider,
        minimize_to_tray_var,
        fn_hotkeys_var,
    )
    root.ui = SimpleNamespace(
        color_entry=color_entry,
        brightness_var=brightness_var,
        effect_var=effect_var,
        status_var=status_var,
        color_value_var=color_value_var,
        rgb_value_var=rgb_value_var,
        distance_value_var=distance_value_var,
        brightness_value_var=brightness_value_var,
        effect_value_var=effect_value_var,
        device_value_var=device_value_var,
        message_value_var=message_value_var,
        macro_value_var=macro_value_var,
        backlight_slider=backlight_slider,
        game_led_slider=game_led_slider,
        num_lock_slider=num_lock_slider,
        caps_lock_slider=caps_lock_slider,
        scroll_lock_slider=scroll_lock_slider,
        minimize_to_tray_var=minimize_to_tray_var,
        fn_hotkeys_var=fn_hotkeys_var,
        setup_checkbox_rows=setup_checkbox_rows,
    )
    return _res
