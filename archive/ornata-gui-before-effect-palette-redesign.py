#!/usr/bin/env python3

import os
import tkinter as tk

from tkinter import colorchooser, messagebox, ttk
from ornata_gui_device import run_backend, ensure_helper
from ornata_gui_controls import (
    toggle_backlight as control_toggle_backlight,
    toggle_game_led as control_toggle_game_led,
    set_brightness as control_set_brightness,
    set_effect as control_set_effect,
)
from ornata_gui_colors import (
    load_colors,
    pivot_rgb,
    rgb_to_lab,
    ciede2000,
    find_closest_color,
)
from ornata_gui_layout import build_gui

backlight_state = True
game_led_state = False

BASE = "/home/niclas/src/razer-ornata-v3x"
COLOR_DB = os.path.join(BASE, "ornata-colors.tsv")
COLOR_LIST = os.path.join(BASE, "ornata-english-colors.txt")

current_color = "#ffffff"
updating_controls = False
brightness_after_id = None
theme_running = False

def toggle_backlight():
    global backlight_state

    backlight_state = control_toggle_backlight(
        backlight_state,
        backlight_button
)

def toggle_game_led():
    global game_led_state

    game_led_state = control_toggle_game_led(
        game_led_state,
        game_led_button
)

colors_db, color_names_by_hex = load_colors()

def stop_palette():
    global theme_running

    if not theme_running:
        return

    if run_backend("ornata-stop"):
        theme_running = False

def set_color():
    global current_color

    color_name = color_entry.get().strip()

    if not color_name:
        messagebox.showerror(
            "Razer Ornata V3 X",
            "Enter a color name or hex color."
        )
        return

    hex_color = colors_db.get(
        color_name.casefold()
    )

    if hex_color is None:
        if color_name.startswith("#") and len(color_name) == 7:
            try:
                int(color_name[1:], 16)
                hex_color = color_name.lower()
            except ValueError:
                hex_color = None

    if hex_color is None:
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Unknown color: {color_name}"
        )
        return

    r = hex_color[1:3]
    g = hex_color[3:5]
    b = hex_color[5:7]

    status_var.set(
        f"Setting color to {hex_color}..."
    )
    stop_palette()
    root.update_idletasks()

    if not run_backend("ornata-custom-mode"):
        return

    if not run_backend(
        "ornata-custom-frame",
        r,
        g,
        b
    ):
        return

    if not run_backend("ornata-set-custom"):
        return

    current_color = hex_color

    color_entry.delete(0, tk.END)

    if color_name.casefold() in colors_db:
        color_entry.insert(0, color_name)

    status_var.set(
        f"Color set to {hex_color}"
    )

    update_status_color(
        int(r, 16),
        int(g, 16),
        int(b, 16)
    )

def set_brightness(value):
    global brightness_after_id

    percent = int(float(value))

    brightness_var.set(percent)

    if updating_controls:
        return

    if brightness_after_id is not None:
        root.after_cancel(brightness_after_id)

    brightness_after_id = root.after(
        100,
        lambda: control_set_brightness(
            percent,
            brightness_var,
            brightness_value_var,
            status_var,
            updating_controls
        )
)

def set_effect(event=None):
    effect = effect_var.get()

    control_set_effect(
        effect,
        current_color,
        effect_value_var,
        status_var,
        stop_palette
    )

def update_status_color(r, g, b):
    global current_color

    color_name, color_hex, color_distance = (
        find_closest_color(r, g, b, colors_db)
    )

    current_color = color_hex

    color_entry.delete(0, tk.END)
    color_entry.insert(0, color_name)

    rgb_value_var.set(
        f"{r} {g} {b}"
    )

    color_value_var.set(
        f"{color_name} ({color_hex})"
    )

    distance_value_var.set(
        f"{color_distance:.2f}"
    )


def choose_color():
    global current_color

    color = colorchooser.askcolor(
        title="Choose Ornata V3 X color",
        initialcolor=current_color
    )

    if not color[1]:
        return

    hex_color = color[1].lower()

    color_name = color_names_by_hex.get(
        hex_color,
        ""
    )

    color_entry.delete(0, tk.END)

    if color_name:
        color_entry.insert(0, color_name)
    else:
        color_entry.insert(0, hex_color)

    current_color = hex_color

    set_color()


def filter_colors(event=None):
    typed = (
        color_entry.get()
        .strip()
        .casefold()
    )

    color_names = sorted(
    {
        name.casefold(): name
        for name in color_names_by_hex.values()
        }.values(),
        key=str.casefold
    )

    if not typed:
        matches = color_names
    else:
        matches = [
            name
            for name in color_names
            if name.casefold().startswith(typed)
        ]

    color_entry["values"] = matches
    if not typed:
        matches = color_names
    else:
        matches = [
            name
            for name in color_names
            if name.casefold().startswith(typed)
        ]

    color_entry["values"] = matches

def open_custom_effects():
    window = tk.Toplevel(root)

    window.title(
        "Razer Ornata V3 X - Custom Effects"
    )

    window.resizable(
        False,
        False
    )

    custom_effects_frame = tk.Frame(
        window,
        padx=25,
        pady=20
    )

    custom_effects_frame.pack(
        fill="both",
        expand=True
    )


    tk.Label(
        custom_effects_frame,
        text="Custom Effects",
        font=("TkDefaultFont", 12, "bold")
    ).pack()


    tk.Label(
        custom_effects_frame,
        text="Color Palette",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w",
        pady=(15, 5)
    )


    palette_var = tk.StringVar(
        value="Rainbow"
    )


    color_palettes = [
        ("Rainbow", "rainbow"),
        ("Blue-White", "blue-white"),
        ("Ocean", "ocean"),
        ("Aurora", "aurora"),
        ("Fire", "fire"),
        ("Purple-Magenta", "purple-magenta"),
        ("Sunset", "sunset"),
        ("Forest", "forest"),
        ("Ice", "ice"),
        ("Neon", "neon"),
        ("Cyberpunk", "cyberpunk"),
    ]


    palette_speeds = {
        "Very Slow": "very-slow",
        "Slow": "slow",
        "Normal": "normal",
        "Fast": "fast",
        "Very Fast": "very-fast",
    }

    with open(
        f"{BASE}/themes/themes.txt",
        "r",
        encoding="utf-8"
    ) as f:
        themes = {
            line.strip().lower()
            for line in f
            if line.strip()
    }

    def apply_palette():
        palette = palette_var.get()

        speed = palette_speeds[
            palette_speed_var.get()
        ]

        if palette.lower() in themes:
            run_backend(
                "ornata-theme",
                palette,
                speed
        )

        def stop_palette():
            run_backend("ornata-stop")


    palette_buttons = tk.Frame(
        custom_effects_frame
    )

    palette_buttons.pack(
        fill="x"
    )


    for label, palette_id in color_palettes:
        tk.Radiobutton(
            palette_buttons,
            text=label,
            variable=palette_var,
            value=label,
            command=apply_palette
        ).pack(
            side="left",
            expand=True
        )


    tk.Label(
        custom_effects_frame,
        text="Color Palette Speed",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w",
        pady=(18, 5)
    )


    palette_speed_var = tk.StringVar(
        value="Normal"
    )


    palette_speed_buttons = tk.Frame(
        custom_effects_frame
    )

    palette_speed_buttons.pack(
        fill="x"
    )


    for speed in (
        "Very Slow",
        "Slow",
        "Normal",
        "Fast",
        "Very Fast"
    ):
        tk.Radiobutton(
            palette_speed_buttons,
            text=speed,
            variable=palette_speed_var,
            value=speed,
            command=apply_palette
        ).pack(
            side="left",
            expand=True
        )


    tk.Button(
        custom_effects_frame,
        text="Close",
        command=lambda: (
            stop_palette(),
            window.destroy()
        )
    ).pack(
        pady=(20, 0)
    )


def open_macros():
    window = tk.Toplevel(root)

    window.title(
        "Razer Ornata V3 X - Macros"
    )

    window.resizable(
        False,
        False
    )

    macros_frame = tk.Frame(
        window,
        padx=25,
        pady=20
    )

    macros_frame.pack(
        fill="both",
        expand=True
    )

    tk.Label(
        macros_frame,
        text="Macros",
        font=("TkDefaultFont", 12, "bold")
    ).pack()

    tk.Label(
        macros_frame,
        text="Macro support is under investigation.",
        justify="center"
    ).pack(
        pady=(15, 5)
    )

    tk.Label(
        macros_frame,
        text="The macro controls will be added here\n"
             "once the native USB protocol is understood.",
        justify="center"
    ).pack(
        pady=(0, 15)
    )

    tk.Button(
        macros_frame,
        text="Close",
        command=window.destroy
    ).pack()

if not ensure_helper():
    raise SystemExit(1)

def set_builtin_effect():
    set_effect()

def exit_gui():
    run_backend("ornata-shutdown")
    root.destroy()

root = tk.Tk()
root.protocol("WM_DELETE_WINDOW", exit_gui)

(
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
) = build_gui(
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
)

update_status_color(
    int(current_color[1:3], 16),
    int(current_color[3:5], 16),
    int(current_color[5:7], 16)
)

status_var.set("Ready")

root.mainloop()
