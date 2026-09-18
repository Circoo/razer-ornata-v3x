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
    toggle_backlight,
    toggle_game_led,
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

    color_frame = tk.Frame(root)
    color_frame.pack(
        fill="x",
        padx=30,
        pady=8
    )

    tk.Label(
        color_frame,
        text="Color",
        font=("TkDefaultFont", 12, "bold")
    ).pack(side="left")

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

    color_entry = ttk.Combobox(
        color_frame,
        values=color_names,
        width=16
    )

    color_entry.pack(
        side="left",
        padx=10
    )

    brightness_frame = tk.Frame(root)

    brightness_frame.pack(
        fill="x",
        padx=30,
        pady=8
    )

    tk.Label(
        brightness_frame,
        text="Brightness",
        font=("TkDefaultFont", 12, "bold")
    ).pack(side="left")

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
        length=220
    )

    brightness_scale.pack(
        side="left",
        padx=10
    )

    color_entry.bind(
        "<KeyRelease>",
        filter_colors
    )

    tk.Button(
        color_frame,
        text="Set Color",
        width=10,
        command=set_color
    ).pack(
        side="left"
    )

    tk.Button(
        color_frame,
        text="Choose",
        width=8,
        command=choose_color
    ).pack(
        side="left"
    )

    effect_frame = tk.Frame(root)

    effect_frame.pack(
        fill="x",
        padx=30,
        pady=8
    )

    tk.Label(
        effect_frame,
        text="Effect",
        font=("TkDefaultFont", 12, "bold")
    ).pack(side="left")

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
        fill="x"
    )

    for label in effect_positions.values():
        tk.Radiobutton(
            effect_buttons,
            text=label,
            variable=effect_var,
            value=label,
            command=set_builtin_effect
        ).pack(
            side="left",
            expand=True
        )

    tk.Frame(
        root,
        height=12
    ).pack()

    custom_button_frame = tk.Frame(root)

    custom_button_frame.pack(
        padx=30,
        pady=8
    )

    custom_effects_button = tk.Button(
        custom_button_frame,
        text="Custom Effects...",
        command=open_custom_effects
    )

    custom_effects_button.pack(
        side="left",
        padx=5
    )

    macro_button = tk.Button(
        custom_button_frame,
        text="Macros...",
        command=open_macros
    )

    macro_button.pack(
        side="left",
        padx=5
    )

    control_frame = tk.Frame(root)

    control_frame.pack(
        fill="x",
        padx=30,
        pady=8
    )

    backlight_button = tk.Button(
        control_frame,
        text="Backlight OFF",
        width=16,
        command=toggle_backlight
    )

    backlight_button.pack(
        side="left",
        padx=5
    )

    game_led_button = tk.Button(
        control_frame,
        text="Game LED ON",
        width=16,
        command=toggle_game_led
    )

    game_led_button.pack(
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
        font=("TkDefaultFont", 12, "bold")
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
        backlight_button,
        game_led_button,
    )
