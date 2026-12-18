#!/usr/bin/env python3

import sys
import tkinter as tk
from tkinter import ttk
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
                font=("DejaVu Sans", 6 if load_ui_scale_name() == "Very Small" else (7 if True else 9)),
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

        self.canvas = tk.Canvas(
            parent,
            width=(270 if load_ui_scale_name() == "Very Small" else 360),
            height=24,
            highlightthickness=0,
            bd=0
        )

        self.canvas.pack(fill="x", padx=10, pady=8)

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
                font=("DejaVu Sans", 6 if load_ui_scale_name() == "Very Small" else (7 if True else 9)),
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
    mw, mh = (395, 600) if _tier == "Very Small" else (480, 770)
    root.geometry("395x600" if _tier == "Very Small" else "480x770")
    bind_proportional_resize(root, 480, 770)

    top_bar = tk.Frame(root)
    top_bar.pack(fill="x", padx=12, pady=(6 if _tier == "Very Small" else 10, 0))

    compact_scale_var = tk.BooleanVar(value=(_tier == "Very Small"))
    compact_scale_check = tk.Checkbutton(
        top_bar,
        text="Compact",
        variable=compact_scale_var,
    )
    compact_scale_check.pack(side="right")

    title = tk.Label(
        root,
        text="Razer Ornata V3 X",
        font=("DejaVu Sans", 16 if _tier == "Very Small" else 20, "bold")
    )
    title.pack(pady=(2 if _tier == "Very Small" else 6, 6 if _tier == "Very Small" else 14))

    color_frame = tk.LabelFrame(
        root,
        text="Color",
        font=(_pick_ui_font_family(root), 7 if load_ui_scale_name() == "Very Small" else (9 if _is_low_res_display(root) else 10)),
        height=60,
        bd=2,
        relief="groove"
    )

    color_frame.pack(
        fill="x",
        padx=30,
        pady=(3 if _tier == "Very Small" else 8)
    )

    color_frame.pack_propagate(False)

    with open(
        "/home/niclas/src/razer-ornata-v3x/ornata-english-colors.txt",
        "r",
        encoding="utf-8"
    ) as f:
        color_names = [
            line.strip()
            for line in f
            if line.strip()
        ]

    color_controls = tk.Frame(color_frame)

    color_controls.pack(
        anchor="center"
    )

    color_entry = ttk.Combobox(
        color_controls,
        values=color_names,
        width=(9 if _tier == "Very Small" else 16)
    )

    color_entry.pack(
        side="left",
        padx=(4 if _tier == "Very Small" else 10)
    )

    set_color_button = tk.Button(
        color_controls,
        text="Set Color",
        width=10,
        padx=10,
        pady=4,
        command=set_color
    )

    style_push_button(set_color_button)

    set_color_button.pack(
        side="left"
    )

    choose_color_button = tk.Button(
        color_controls,
        text="Choose",
        width=8,
        padx=10,
        pady=4,
        command=choose_color
    )

    style_push_button(choose_color_button)

    choose_color_button.pack(
        side="left",
        padx=(2 if _tier == "Very Small" else 5)
    )

    color_entry.bind(
        "<KeyRelease>",
        filter_colors
    )
    brightness_frame = tk.LabelFrame(
        root,
        text="Brightness",
        font=(_pick_ui_font_family(root), 7 if load_ui_scale_name() == "Very Small" else (9 if _is_low_res_display(root) else 10)),
        bd=2,
        relief="groove"
    )

    brightness_frame.pack(
        fill="x",
        padx=30,
        pady=(3 if _tier == "Very Small" else 8)
    )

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
        padx=10
    )


    effect_frame = tk.LabelFrame(
        root,
        text="Built in effects",
        font=(_pick_ui_font_family(root), 7 if load_ui_scale_name() == "Very Small" else (9 if _is_low_res_display(root) else 10)),
        bd=2,
        relief="groove"
    )

    effect_frame.pack(
        fill="x",
        padx=30,
        pady=(3 if _tier == "Very Small" else 8)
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

    effect_buttons = tk.Frame(effect_frame)

    effect_buttons.pack(
        padx=10
    )

    effect_selector = SegmentedSelector(
        effect_buttons,
        effect_positions.values(),
        variable=effect_var,
        command=set_builtin_effect
    )

    tk.Frame(
        root,
        height=12
    ).pack()

    control_frame = tk.Frame(root)

    control_frame.pack(
        fill="x",
        padx=30,
        pady=(3 if _tier == "Very Small" else 8)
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
        sticky="n",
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

    spacer_frame = tk.Frame(
        control_frame
    )

    spacer_frame.grid(
        row=0,
        column=2,
        sticky="n"
    )

    num_lock_frame = tk.Frame(control_frame)

    num_lock_frame.grid(
        row=1,
        column=0,
        sticky="n"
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
        sticky="n"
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

    status_container = tk.LabelFrame(
        root,
        text="Status",
        bd=2,
        relief="groove"
    )

    status_container.pack(
        fill="x",
        padx=30,
        pady=(3 if _tier == "Very Small" else 8)
    )

    status_body = tk.Frame(status_container)
    status_body.pack(fill="both", expand=True, padx=10, pady=8)

    tk.Label(
        status_body,
        text="Razer Ornata V3 X",
        font=(_pick_ui_font_family(root), 7 if load_ui_scale_name() == "Very Small" else (9 if _is_low_res_display(root) else 10)),
        anchor="w"
    ).pack(fill="x", pady=(0, 4))

    color_row = tk.Frame(status_body)
    color_row.pack(fill="x", pady=1)
    tk.Label(color_row, text="Color:", anchor="w").pack(side="left")
    tk.Label(color_row, textvariable=color_value_var, anchor="w").pack(side="left", padx=(5, 20))
    tk.Label(color_row, text="Color Distance:", anchor="w").pack(side="left")
    tk.Label(color_row, textvariable=distance_value_var, anchor="w").pack(side="left", padx=(5, 0))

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
        if message_value_var.get():
            if not message_pair.winfo_ismapped():
                message_pair.pack(before=output_pair, fill="x", pady=1)
        else:
            if message_pair.winfo_ismapped():
                message_pair.pack_forget()

    message_value_var.trace_add("write", _toggle_message_row)

    macro_pair = tk.Frame(status_body)
    macro_pair.pack(fill="x", pady=1)
    tk.Label(macro_pair, text="Macro:", anchor="w").pack(side="left")
    tk.Label(macro_pair, textvariable=macro_value_var, anchor="w").pack(side="left", padx=(5, 0))

    output_pair = tk.Frame(status_body)
    output_pair.pack(fill="x", pady=1)
    tk.Label(output_pair, text="Output:", anchor="w").pack(side="left")
    tk.Label(output_pair, textvariable=status_var, anchor="w").pack(side="left", padx=(5, 0))

    fn_hotkeys_var = tk.BooleanVar(value=False)
    fn_hotkeys_frame = tk.Frame(root)
    fn_hotkeys_frame.pack(fill="x", padx=30, pady=(2, 0))
    fn_hotkeys_check = tk.Checkbutton(
        fn_hotkeys_frame,
        text="Fn+F9/F10 hotkeys (Off recommended)",
        variable=fn_hotkeys_var
    )
    fn_hotkeys_check.pack(side="left")

    bottom_frame = tk.Frame(root)

    bottom_frame.pack(
        fill="x",
        padx=30,
        pady=(4 if _tier == "Very Small" else 10)
    )

    minimize_to_tray_var = tk.BooleanVar(value=True)

    tray_option_frame = tk.Frame(bottom_frame)
    tray_option_frame.pack(fill="x", pady=(0, 6))




    def _on_toggle_compact_scale():
        tier = "Very Small" if compact_scale_var.get() else "Normal"
        save_ui_scale_name(tier)
        apply_ui_scale_fonts(root, tier)
        apply_dynamic_scale_factor(root, 0.68 if tier == "Very Small" else 1.00)
        is_c = (tier == "Very Small")
        color_entry.configure(width=(9 if is_c else 16))
        def _set_scales_len(w, ln):
            if w.winfo_class() == "Scale":
                w.configure(length=ln)
            for ch in w.winfo_children():
                _set_scales_len(ch, ln)
        _set_scales_len(brightness_frame, 250 if tier == "Very Small" else (310 if is_c else 380))
        set_color_button.configure(width=(7 if is_c else 10), padx=(4 if is_c else 10))
        choose_color_button.configure(width=(6 if is_c else 8), padx=(4 if is_c else 10))
        custom_effects_button.master.pack_configure(fill="x")
        for _b in (custom_effects_button, macros_button, exit_button):
            _b.configure(width=0, padx=(4 if is_c else 10), pady=(2 if is_c else 4))
        root.update_idletasks()
        nw, nh = get_scaled_window_size(root, 480, 770, tier)
        top_bar.pack_configure(pady=(4 if is_c else 10, 0))
        title.pack_configure(pady=(2 if is_c else 6, 4 if is_c else 14))
        for _frm in (color_frame, brightness_frame, effect_frame, status_container, fn_hotkeys_frame):
            _frm.pack_configure(padx=(8 if is_c else 30), pady=(3 if is_c else 8))
        bottom_frame.pack_configure(padx=(8 if is_c else 30), pady=(4 if is_c else 15))
        for _eb in effect_frame.winfo_children():
            _eb.pack_configure(fill="x", padx=(6 if is_c else 10))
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
        root.resizable(True, True); root.minsize(310, 510); root.maxsize(9999, 9999); root.geometry(f"{nw}x{nh}+{root.winfo_x()}+{root.winfo_y()}")
        for w in list(getattr(root, "_docked_children", [])):
            if w.winfo_exists():
                apply_ui_scale_fonts(w, tier)
                apply_dynamic_scale_factor(w, 0.68 if tier == "Very Small" else 1.00)
                w.update_idletasks()
                cw = get_scaled_window_size(root, 520 if "Macros" in w.title() else 480, 770, tier)[0]
                w.minsize(310, 510); w.maxsize(9999, 9999); w.geometry(f"{cw}x{nh}")
        root.event_generate("<Configure>")

    compact_scale_check.configure(command=_on_toggle_compact_scale)

    if sys.platform == "win32":
        minimize_to_tray_check = tk.Checkbutton(
            tray_option_frame,
            text="Minimize to tray on Exit",
            variable=minimize_to_tray_var
        )
        minimize_to_tray_check.pack(side="right")

    bottom_button_frame = tk.Frame(bottom_frame)

    bottom_button_frame.pack(
        fill="x",
        pady=(4, 0)
    )
    for _col in (0, 1, 2):
        bottom_button_frame.columnconfigure(_col, weight=1, uniform="bottom_btns")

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

    _on_toggle_compact_scale()
    root.after(20, _on_toggle_compact_scale)

    return (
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
