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
    setup_uniform_window(root, MAIN_BASE_WIDTH, BASE_HEIGHT, _tier)
    from ornata_gui_window_manager import attach_normal_resize_grip
    attach_normal_resize_grip(root)

    title = tk.Label(
        root,
        text="Razer Ornata V3 X",
        font=(_pick_ui_font_family(root), 14 if _tier == "Very Small" else 22, "bold")
    )
    title.pack(pady=(6 if _tier == "Very Small" else 12, 4 if _tier == "Very Small" else 10))

    color_frame = create_section_frame(root, "Color", outer_padx=14)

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
        width=(9 if _tier == "Very Small" else 15)
    )

    color_entry.pack(
        side="left",
        padx=(4 if _tier == "Very Small" else 8)
    )

    set_color_button = tk.Button(
        color_controls,
        text="Set Color",
        width=10,
        padx=8,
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
        padx=14,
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
    brightness_frame = create_section_frame(root, "Brightness", outer_padx=14)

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
    status_container.pack_configure(expand=False)

    status_body = tk.Frame(status_container)
    status_body.pack(fill="x", padx=12, pady=4)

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

    fn_hotkeys_var = tk.BooleanVar(value=False)
    root.fn_hotkeys_var = fn_hotkeys_var

    status_row = tk.Frame(root)

    status_left = tk.Frame(status_row)
    status_left.pack(side="left", anchor="n", fill="x", expand=True)

    tk.Label(
        status_left,
        text="Last Action",
        font=("TkDefaultFont", 8 if _tier == "Very Small" else 10, "bold")
    ).pack(anchor="w", pady=(0, 1))

    tk.Label(
        status_left,
        textvariable=status_var,
        anchor="w",
        width=1
    ).pack(fill="x", pady=(0, 2))

    compact_scale_var = tk.BooleanVar(value=False)
    _size_map = {"80%": 0.85, "90%": 0.90, "100%": 1.00, "115%": 1.15, "130%": 1.30}
    _rev_size_map = {0.85: "80%", 0.80: "80%", 0.90: "90%", 1.00: "100%", 1.15: "115%", 1.30: "130%"}
    _init_label = _rev_size_map.get(round(float(_init_m if _init_locked else 1.0), 2), "100%")
    gui_size_var = tk.StringVar(value=_init_label)

    right_col = tk.Frame(status_row)
    right_col.pack(side="right", anchor="n", before=status_left)

    size_box = tk.Frame(right_col)
    size_box.pack(side="top", anchor="e")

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

    size_bar = SegmentedBar(
        size_box,
        ("80%", "90%", "100%", "115%", "130%"),
        variable=gui_size_var,
        command=_on_gui_size_selected
    )
    size_bar.canvas.configure(width=205)

    minimize_to_tray_var = tk.BooleanVar(value=True)
    minimize_to_tray_check = None
    if sys.platform == "win32":
        minimize_to_tray_check = tk.Frame(right_col)
        _tray_lbl = tk.Label(minimize_to_tray_check, text="Minimize to tray on Exit", cursor="hand2")
        _tray_lbl.pack(side="left")
        _tray_box = tk.Checkbutton(minimize_to_tray_check, text=" ", width=2, variable=minimize_to_tray_var, padx=0, pady=0, highlightthickness=0, takefocus=False)
        _tray_box.pack(side="right", padx=(4, 0))
        _tray_lbl.bind("<Button-1>", lambda _e: _tray_box.invoke())

    def _sync_size_bar_lock(locked):
        if locked:
            if size_box.winfo_ismapped():
                size_box.pack_forget()
            if minimize_to_tray_check is not None and not minimize_to_tray_check.winfo_ismapped():
                minimize_to_tray_check.pack(side="top", anchor="e", pady=(0, 0))
        else:
            if minimize_to_tray_check is not None and minimize_to_tray_check.winfo_ismapped():
                minimize_to_tray_check.pack_forget()
            if not size_box.winfo_ismapped():
                size_box.pack(side="top", anchor="e")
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
            root._normal_scale_mult = 1.0
        setup_uniform_window(root, MAIN_BASE_WIDTH, BASE_HEIGHT, tier)
        if callable(getattr(root, "_sync_resize_grip", None)):
            root._sync_resize_grip()
        if callable(getattr(root, "_dock_reflow", None)):
            root.after(20, root._dock_reflow)
        for w in list(getattr(root, "_docked_children", [])):
            if w.winfo_exists():
                apply_ui_scale_fonts(w, tier)
                apply_dynamic_scale_factor(w, 0.68 if tier == "Very Small" else 1.00)
                apply_even_padding(w, tier)
                setup_uniform_window(w, (MACROS_BASE_WIDTH if "Macros" in w.title() else MAIN_BASE_WIDTH), BASE_HEIGHT, tier)
        if not is_c and callable(getattr(root, "_apply_continuous_scale", None)):
            root._apply_continuous_scale(getattr(root, "_normal_scale_mult", 1.0))
        root.event_generate("<Configure>")

    def _apply_continuous_scale(mult):
        m = float(mult)
        title.configure(font=(_pick_ui_font_family(root), max(12, int(round(22 * m))), "bold"))
        title.pack_configure(pady=(max(3, int(round((6 if m < 1.0 else 12) * m))), max(3, int(round((5 if m < 1.0 else 10) * m)))))
        color_entry.configure(width=min(15, max(8, int(round(14 * m)))))
        set_color_button.configure(width=min(9, max(6, int(round(9 * m)))), padx=max(4, int(round(8 * m))))
        choose_color_button.configure(width=min(7, max(5, int(round(7 * m)))), padx=max(4, int(round(8 * m))))
        size_bar.canvas.configure(width=max(165, int(round(205 * m))))
        _btn_font = (_pick_ui_font_family(root), max(8, int(round(10 * (m if m >= 1.0 else (0.85 + 0.15 * ((m - 0.85) / 0.15)))))), "normal")
        for _b in (custom_effects_button, macros_button, exit_button):
            _b.configure(width=0, font=_btn_font, padx=max(4, int(round(10 * m))), pady=(2 if m < 1.0 else max(2, int(round(4 * m)))))
        _b_gap = max(2, int(round(4 * m)))
        custom_effects_button.grid_configure(padx=(0, _b_gap))
        macros_button.grid_configure(padx=_b_gap)
        exit_button.grid_configure(padx=(_b_gap, 0))
        out_p = max(6, int(round(14 * m)))
        gap_p = max(2, int(round((3 if m < 1.0 else 6) * m)))
        for _frm in (color_frame, brightness_frame, effect_frame, control_frame):
            _frm.pack_configure(padx=out_p, pady=(0, gap_p))
        status_row.pack_configure(padx=out_p, pady=(0, (1 if m < 1.0 else max(2, int(round(4 * m))))))
        status_container.pack_configure(padx=out_p, pady=(0, gap_p), fill="x", expand=False)
        for _sr in status_body.winfo_children():
            if _sr is message_pair and not _sr.winfo_ismapped():
                continue
            try:
                _sr.pack_configure(pady=(0, (2 if m < 1.0 else max(4, int(round(6 * m))))) if _sr is macro_pair else (0 if m < 1.0 else 1))
            except Exception:
                pass
        status_body.pack_configure(padx=max(4, int(round(8 * m))), pady=(1 if m < 1.0 else max(2, int(round(4 * m)))))
        bottom_frame.pack_configure(padx=out_p, pady=((1 if m < 1.0 else max(2, int(round(4 * m)))), (4 if m < 1.0 else max(8, int(round(12 * m))))))

    root._apply_continuous_scale = _apply_continuous_scale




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
