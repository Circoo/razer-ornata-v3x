#!/usr/bin/env python3

import tkinter as tk
from tkinter import ttk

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
    root.geometry("480x650")
    root.resizable(False, False)

    title = tk.Label(
        root,
        text="Razer Ornata V3 X",
        font=("TkDefaultFont", 20, "bold")
    )
    title.pack(pady=(20, 15))

    color_frame = tk.LabelFrame(
        root,
        text="Color",
        height=60,
        bd=1,
        relief="ridge"
    )

    color_frame.pack(
        fill="x",
        padx=30,
        pady=8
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
        width=16
    )

    color_entry.pack(
        side="left",
        padx=10
    )

    tk.Button(
        color_controls,
        text="Set Color",
        width=10,
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        command=set_color
    ).pack(
        side="left"
    )

    tk.Button(
        color_controls,
        text="Choose",
        width=8,
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        command=choose_color
    ).pack(
        side="left",
        padx=5
    )

    color_entry.bind(
        "<KeyRelease>",
        filter_colors
    )

    brightness_frame = tk.LabelFrame(
        root,
        text="Brightness",
        height=60,
        bd=1,
        relief="ridge"
    )

    brightness_frame.pack(
        fill="x",
        padx=30,
        pady=8
    )

    brightness_frame.pack_propagate(False)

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
        height=60,
        bd=1,
        relief="ridge"
    )

    effect_frame.pack(
        fill="x",
        padx=30,
        pady=8
    )

    effect_frame.pack_propagate(False)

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
       # side="left",
        padx=10
    )

    for label in effect_positions.values():
        tk.Radiobutton(
            effect_buttons,
            text=label,
            variable=effect_var,
            value=label,
            command=set_builtin_effect
        ).pack(
            side="left"
        )

    tk.Frame(
        root,
        height=12
    ).pack()

    control_frame = tk.Frame(root)

    control_frame.pack(
        fill="x",
        padx=30,
        pady=8
    )

    backlight_frame = tk.Frame(control_frame)

    backlight_frame.pack(
        side="left",
        expand=True
    )

    tk.Label(
        backlight_frame,
        text="Backlight"
    ).pack()

    backlight_control = tk.Frame(backlight_frame)

    backlight_control.pack()

    tk.Label(
        backlight_control,
        text="OFF"
    ).pack(side="left")

    backlight_slider = tk.Scale(
        backlight_control,
        from_=0,
        to=1,
        orient="horizontal",
        showvalue=False,
        resolution=1,
        length=70,
        command=lambda value: set_backlight(
            int(float(value)) == 1
        )
    )

    backlight_slider.set(1)

    backlight_slider.pack(
        side="left"
    )

    tk.Label(
        backlight_control,
        text="ON"
    ).pack(side="left")


    game_led_frame = tk.Frame(control_frame)

    game_led_frame.pack(
        side="left",
        expand=True
    )

    tk.Label(
        game_led_frame,
        text="Game LED"
    ).pack()

    game_led_control = tk.Frame(game_led_frame)

    game_led_control.pack()

    tk.Label(
        game_led_control,
        text="OFF"
    ).pack(side="left")

    game_led_slider = tk.Scale(
        game_led_control,
        from_=0,
        to=1,
        orient="horizontal",
        showvalue=False,
        resolution=1,
        length=70,
        command=lambda value: set_game_led(
            int(float(value)) == 1
        )
    )

    game_led_slider.set(0)

    game_led_slider.pack(
        side="left"
    )

    tk.Label(
        game_led_control,
        text="ON"
    ).pack(side="left")

    lock_frame = tk.Frame(root)

    lock_frame.pack(
        fill="x",
        padx=30,
        pady=4
    )

    num_lock_frame = tk.Frame(lock_frame)

    num_lock_frame.pack(
        side="left",
        expand=True
    )

    tk.Label(
        num_lock_frame,
        text="Num Lock"
    ).pack()

    num_lock_control = tk.Frame(num_lock_frame)

    num_lock_control.pack()

    tk.Label(
        num_lock_control,
        text="OFF"
    ).pack(side="left")

    num_lock_slider = tk.Scale(
        num_lock_control,
        from_=0,
        to=1,
        orient="horizontal",
        showvalue=False,
        resolution=1,
        length=50,
        command=set_num_lock
    )

    num_lock_slider.set(
        1 if lock_states["num"] else 0
    )

    num_lock_slider.pack(
        side="left"
    )

    tk.Label(
        num_lock_control,
        text="ON"
    ).pack(side="left")


    caps_lock_frame = tk.Frame(lock_frame)

    caps_lock_frame.pack(
        side="left",
        expand=True
    )

    tk.Label(
        caps_lock_frame,
        text="Caps Lock"
    ).pack()

    caps_lock_control = tk.Frame(caps_lock_frame)

    caps_lock_control.pack()

    tk.Label(
        caps_lock_control,
        text="OFF"
    ).pack(side="left")

    caps_lock_slider = tk.Scale(
        caps_lock_control,
        from_=0,
        to=1,
        orient="horizontal",
        showvalue=False,
        resolution=1,
        length=50,
        command=set_caps_lock
    )

    caps_lock_slider.set(
        1 if lock_states["caps"] else 0
    )

    caps_lock_slider.pack(
        side="left"
    )

    tk.Label(
        caps_lock_control,
        text="ON"
    ).pack(side="left")


    scroll_lock_frame = tk.Frame(lock_frame)

    scroll_lock_frame.pack(
        side="left",
        expand=True
    )

    tk.Label(
        scroll_lock_frame,
        text="Scroll Lock"
    ).pack()

    scroll_lock_control = tk.Frame(scroll_lock_frame)

    scroll_lock_control.pack()

    tk.Label(
        scroll_lock_control,
        text="OFF"
    ).pack(side="left")

    scroll_lock_slider = tk.Scale(
        scroll_lock_control,
        from_=0,
        to=1,
        orient="horizontal",
        showvalue=False,
        resolution=1,
        length=50,
        command=set_scroll_lock
    )

    scroll_lock_slider.set(
        1 if lock_states["scroll"] else 0
    )

    scroll_lock_slider.pack(
        side="left"
    )

    tk.Label(
        scroll_lock_control,
        text="ON"
    ).pack(side="left")

    custom_button_frame = tk.Frame(root)

    custom_button_frame.pack(
        pady=4
    )

    custom_effects_button = tk.Button(
        custom_button_frame,
        text="Custom Effects...",
        width=16,
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        command=open_custom_effects
    )

    custom_effects_button.pack(
        side="left",
        padx=5
    )

    macro_button = tk.Button(
        custom_button_frame,
        text="Macros...",
        width=16,
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        command=open_macros
    )

    macro_button.pack(
        side="left",
        padx=5
    )

    status_var = tk.StringVar(
        value="Ready"
    )

    # Razer Ornata V3 X status

    status_container = tk.Frame(root)

    status_container.pack(
        pady=(8, 0)
    )

    status_title = tk.Label(
        status_container,
        text="Razer Ornata V3 X",
        font=("TkDefaultFont", 11)
    )

    status_title.pack()

    tk.Label(
        status_container,
        text="=================="
    ).pack()

    color_value_var = tk.StringVar()
    rgb_value_var = tk.StringVar()
    distance_value_var = tk.StringVar()
    brightness_value_var = tk.StringVar()
    effect_value_var = tk.StringVar()

    effect_value_var.set(
        effect_var.get()
    )

    status_content = tk.Frame(status_container)

    status_content.pack(
        pady=(4, 0)
    )

    color_pair = tk.Frame(status_content)

    color_pair.pack(
        anchor="w"
    )

    tk.Label(
        color_pair,
        text="Color:"
    ).pack(
        side="left"
    )

    tk.Label(
        color_pair,
        textvariable=color_value_var
    ).pack(
        side="left",
        padx=(5, 0)
    )

    rgb_pair = tk.Frame(status_content)

    rgb_pair.pack(
        anchor="w"
    )

    tk.Label(
        rgb_pair,
        text="RGB:"
    ).pack(
        side="left"
    )

    tk.Label(
        rgb_pair,
        textvariable=rgb_value_var
    ).pack(
        side="left",
        padx=(5, 0)
    )

    distance_pair = tk.Frame(status_content)

    distance_pair.pack(
        anchor="w"
    )

    tk.Label(
        distance_pair,
        text="Color Distance:"
    ).pack(
        side="left"
    )

    tk.Label(
        distance_pair,
        textvariable=distance_value_var
    ).pack(
        side="left",
        padx=(5, 0)
    )

    effect_pair = tk.Frame(status_content)

    effect_pair.pack(
        anchor="w"
    )

    tk.Label(
        effect_pair,
        text="Effect:"
    ).pack(
        side="left"
    )

    tk.Label(
        effect_pair,
        textvariable=effect_value_var
    ).pack(
        side="left",
        padx=(5, 0)
    )

    bottom_frame = tk.Frame(root)

    bottom_frame.pack(
        side="bottom",
        fill="x",
        padx=30,
        pady=15
    )

    bottom_button_frame = tk.Frame(bottom_frame)

    bottom_button_frame.pack(
        fill="x",
        pady=(10, 0)
    )

    tk.Button(
        bottom_button_frame,
        text="Exit",
        width=16,
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        command=exit_gui
    ).pack(
        side="right",
        padx=5
    )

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
        backlight_slider,
        game_led_slider,
        num_lock_slider,
        caps_lock_slider,
        scroll_lock_slider,
    )
