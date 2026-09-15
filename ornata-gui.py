#!/usr/bin/env python3

import math
import os
import socket
import subprocess
import tkinter as tk

from tkinter import colorchooser, messagebox, ttk

backlight_state = True
game_led_state = False

BASE = "/home/niclas/src/razer-ornata-v3x"
COLOR_DB = os.path.join(BASE, "ornata-colors.tsv")
COLOR_LIST = os.path.join(BASE, "ornata-english-colors.txt")

current_color = "#ffffff"
updating_controls = False

def toggle_backlight():
    global backlight_state

    if backlight_state:
        if run_backend("ornata-backlight-off"):
            backlight_state = False
            backlight_button.config(
                text="Backlight OFF"
            )
    else:
        if run_backend("ornata-backlight-on"):
            backlight_state = True
            backlight_button.config(
                text="Backlight ON"
            )


def toggle_game_led():
    global game_led_state

    if game_led_state:
        if run_backend("ornata-game-led-off"):
            game_led_state = False
            game_led_button.config(
                text="Game-LED OFF"
            )
    else:
        if run_backend("ornata-game-led-on"):
            game_led_state = True
            game_led_button.config(
                text="Game-LED ON"
            )

def load_colors():
    colors = {}
    color_names_by_hex = {}

    try:
        with open(COLOR_DB, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()

                if not line:
                    continue

                hex_value, name = line.split("\t", 1)
                hex_value = "#" + hex_value.strip().lower()
                name = name.strip()

                colors[name.casefold()] = hex_value
                color_names_by_hex.setdefault(hex_value, name)

    except Exception as e:
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Could not load color database:\n{e}"
        )

    return colors, color_names_by_hex


colors_db, color_names_by_hex = load_colors()


def pivot_rgb(value):
    value /= 255.0

    if value <= 0.04045:
        return value / 12.92

    return ((value + 0.055) / 1.055) ** 2.4


def rgb_to_lab(r, g, b):
    red = pivot_rgb(r)
    green = pivot_rgb(g)
    blue = pivot_rgb(b)

    x = red * 0.4124564 + green * 0.3575761 + blue * 0.1804375
    y = red * 0.2126729 + green * 0.7151522 + blue * 0.0721750
    z = red * 0.0193339 + green * 0.1191920 + blue * 0.9503041

    x /= 0.95047
    y /= 1.00000
    z /= 1.08883

    def pivot_xyz(value):
        if value > 0.008856:
            return value ** (1.0 / 3.0)

        return (7.787 * value) + (16.0 / 116.0)

    x = pivot_xyz(x)
    y = pivot_xyz(y)
    z = pivot_xyz(z)

    return (
        116.0 * y - 16.0,
        500.0 * (x - y),
        200.0 * (y - z),
    )


def ciede2000(first, second):
    pi = math.pi

    L1, a1, b1 = first
    L2, a2, b2 = second

    C1 = math.sqrt(a1 * a1 + b1 * b1)
    C2 = math.sqrt(a2 * a2 + b2 * b2)
    C_bar = (C1 + C2) / 2.0

    G = 0.5 * (
        1.0
        - math.sqrt(
            C_bar ** 7 /
            (C_bar ** 7 + 25.0 ** 7)
        )
    )

    a1_prime = (1.0 + G) * a1
    a2_prime = (1.0 + G) * a2

    C1_prime = math.sqrt(a1_prime ** 2 + b1 ** 2)
    C2_prime = math.sqrt(a2_prime ** 2 + b2 ** 2)

    h1_prime = math.atan2(b1, a1_prime)

    if h1_prime < 0.0:
        h1_prime += 2.0 * pi

    h2_prime = math.atan2(b2, a2_prime)

    if h2_prime < 0.0:
        h2_prime += 2.0 * pi

    delta_L_prime = L2 - L1
    delta_C_prime = C2_prime - C1_prime
    delta_h_prime = h2_prime - h1_prime

    if C1_prime * C2_prime == 0.0:
        delta_h_prime = 0.0
    elif delta_h_prime > pi:
        delta_h_prime -= 2.0 * pi
    elif delta_h_prime < -pi:
        delta_h_prime += 2.0 * pi

    delta_H_prime = (
        2.0
        * math.sqrt(C1_prime * C2_prime)
        * math.sin(delta_h_prime / 2.0)
    )

    L_bar_prime = (L1 + L2) / 2.0
    C_bar_prime = (C1_prime + C2_prime) / 2.0

    if C1_prime * C2_prime == 0.0:
        h_bar_prime = h1_prime + h2_prime
    elif abs(h1_prime - h2_prime) <= pi:
        h_bar_prime = (h1_prime + h2_prime) / 2.0
    elif h1_prime + h2_prime < 2.0 * pi:
        h_bar_prime = (
            h1_prime + h2_prime + 2.0 * pi
        ) / 2.0
    else:
        h_bar_prime = (
            h1_prime + h2_prime - 2.0 * pi
        ) / 2.0

    T = (
        1.0
        - 0.17 * math.cos(h_bar_prime - pi / 6.0)
        + 0.24 * math.cos(2.0 * h_bar_prime)
        + 0.32 * math.cos(3.0 * h_bar_prime + pi / 30.0)
        - 0.20 * math.cos(4.0 * h_bar_prime - 21.0 * pi / 60.0)
    )

    delta_theta = (
        (30.0 * pi / 180.0)
        * math.exp(
            -(
                (h_bar_prime * 180.0 / pi - 275.0)
                / 25.0
            ) ** 2
        )
    )

    R_C = 2.0 * math.sqrt(
        C_bar_prime ** 7 /
        (C_bar_prime ** 7 + 25.0 ** 7)
    )

    S_L = (
        1.0
        + (
            0.015 * (L_bar_prime - 50.0) ** 2
        )
        / math.sqrt(
            20.0 + (L_bar_prime - 50.0) ** 2
        )
    )

    S_C = 1.0 + 0.045 * C_bar_prime
    S_H = 1.0 + 0.015 * C_bar_prime * T

    R_T = -math.sin(2.0 * delta_theta) * R_C

    term_L = delta_L_prime / S_L
    term_C = delta_C_prime / S_C
    term_H = delta_H_prime / S_H

    return math.sqrt(
        term_L ** 2
        + term_C ** 2
        + term_H ** 2
        + R_T * term_C * term_H
    )


def find_closest_color(r, g, b):
    target = rgb_to_lab(r, g, b)

    best_name = "Unknown"
    best_hex = "#%02x%02x%02x" % (r, g, b)
    best_distance = float("inf")

    for hex_value, name in color_names_by_hex.items():
        value = hex_value.lstrip("#")

        if len(value) != 6:
            continue

        cr = int(value[0:2], 16)
        cg = int(value[2:4], 16)
        cb = int(value[4:6], 16)

        distance = ciede2000(
            target,
            rgb_to_lab(cr, cg, cb)
        )

        if distance < best_distance:
            best_distance = distance
            best_name = name
            best_hex = hex_value

    return best_name, best_hex, best_distance

def run_backend(program, *args):
    if program == "ornata-custom-mode":
        command = "custom-mode"

    elif program == "ornata-custom-frame":
        command = (
            f"custom-frame {args[0]} {args[1]} {args[2]}"
        )

    elif program == "ornata-set-custom":
        command = "set-custom"

    elif program == "ornata-effect":
        command = (
            f"effect {args[0]} {args[1]} {args[2]} {args[3]}"
    )

    elif program == "ornata-brightness":
        command = f"brightness {args[0]}"

    elif program == "ornata-none":
        command = "effect none"

    elif program == "ornata-spectrum":
        command = "effect spectrum"

    elif program == "ornata-breathing":
        command = "effect breathing"

    elif program == "ornata-backlight-off":
        command = "backlight off"

    elif program == "ornata-backlight-on":
        command = "backlight on"

    elif program == "ornata-game-led-off":
        command = "game-led off"

    elif program == "ornata-game-led-on":
        command = "game-led on"

    elif program == "ornata-rainbow":
        command = f"rainbow {args[0]}"

    elif program == "ornata-rainbow-stop":
        command = "rainbow-stop"

    elif program == "ornata-blue-white":
        command = f"blue-white {args[0]}"

    elif program == "ornata-blue-white-stop":
        command = "blue-white-stop"

    elif program == "ornata-ocean":
        command = f"ocean {args[0]}"

    elif program == "ornata-ocean-stop":
        command = "ocean-stop"

    elif program == "ornata-aurora":
        command = f"aurora {args[0]}"

    elif program == "ornata-aurora-stop":
        command = "aurora-stop"

    elif program == "ornata-fire":
        command = f"fire {args[0]}"

    elif program == "ornata-fire-stop":
        command = "fire-stop"

    elif program == "ornata-sunset":
        command = f"sunset {args[0]}"

    elif program == "ornata-sunset-stop":
        command = "sunset-stop"

    elif program == "ornata-forest":
        command = f"forest {args[0]}"

    elif program == "ornata-forest-stop":
        command = "forest-stop"

    elif program == "ornata-ice":
        command = f"ice {args[0]}"

    elif program == "ornata-ice-stop":
        command = "ice-stop"

    elif program == "ornata-neon":
        command = f"neon {args[0]}"

    elif program == "ornata-neon-stop":
        command = "neon-stop"

    elif program == "ornata-cyberpunk":
        command = f"cyberpunk {args[0]}"

    elif program == "ornata-cyberpunk-stop":
        command = "cyberpunk-stop"

    elif program == "ornata-purple-magenta":
        command = f"purple-magenta {args[0]}"

    elif program == "ornata-purple-magenta-stop":
        command = "purple-magenta-stop"

    else:
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Unknown backend operation: {program}"
        )
        return False

    try:
        with socket.socket(
            socket.AF_UNIX,
            socket.SOCK_STREAM
        ) as sock:
            sock.settimeout(5)
            sock.connect("/tmp/razer-ornata.sock")
            sock.sendall((command + "\n").encode())
            reply = sock.recv(256).decode().strip()

    except OSError as e:
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Could not contact Ornata helper:\n{e}"
        )
        return False

    if reply.startswith("ERROR") or not reply.endswith("_OK"):
        messagebox.showerror(
            "Razer Ornata V3 X",
            reply or f"{program} failed."
        )
        return False

    return True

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
    percent = int(float(value))

    brightness_var.set(
        f"{percent}%"
    )

    if updating_controls:
        return

    brightness = round(
        percent * 255 / 100
    )

    if not run_backend(
        "ornata-brightness",
        str(brightness)
    ):
        return

    brightness_value_var.set(
        f"{brightness} ({percent}%)"
    )

    status_var.set(
        f"Brightness set to {percent}%"
    )


def set_effect(event=None):
    effect = effect_var.get()

    if effect == "Static":
        r = current_color[1:3]
        g = current_color[3:5]
        b = current_color[5:7]

        if not run_backend(
            "ornata-effect",
            "static",
            r,
            g,
            b
        ):
            return

        effect_value_var.set(effect)
        status_var.set(
            f"Effect set to {effect}"
        )
        return

    if effect == "None":
        program = "ornata-none"
    elif effect == "Spectrum":
        program = "ornata-spectrum"
    elif effect == "Breathing":
        program = "ornata-breathing"
    else:
        return

    if not run_backend(program):
        return

    effect_value_var.set(effect)

    status_var.set(
        f"Effect set to {effect}"
    )


def update_status_color(r, g, b):
    global current_color

    color_name, color_hex, distance = (
        find_closest_color(r, g, b)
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
        f"{distance:.2f}"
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

    if not typed:
        matches = color_names
    else:
        matches = [
            name
            for name in color_names
            if name.casefold().startswith(typed)
        ]

    color_entry["values"] = matches

def ensure_helper():
    socket_path = "/tmp/razer-ornata.sock"

    try:
        with socket.socket(
            socket.AF_UNIX,
            socket.SOCK_STREAM
        ) as sock:
            sock.settimeout(0.5)
            sock.connect(socket_path)
            return True
    except OSError:
        pass

    try:
        subprocess.Popen(
            [
                "pkexec",
                f"{BASE}/ornata-helper"
            ],
        )
    except OSError as e:
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Could not start Ornata helper:\n{e}"
        )
        return False

    for _ in range(100):
        try:
            with socket.socket(
                socket.AF_UNIX,
                socket.SOCK_STREAM
            ) as sock:
                sock.settimeout(0.25)
                sock.connect(socket_path)
                return True
        except OSError:
            import time
            time.sleep(0.1)

    messagebox.showerror(
        "Razer Ornata V3 X",
        "Could not start the Ornata helper.\n\n"
        "Make sure the Razer Ornata V3 X is connected."
    )
    return False

if not ensure_helper():
    raise SystemExit(1)

root = tk.Tk()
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
    COLOR_LIST,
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
    side="left",
    padx=5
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
).pack(
    anchor="w"
)


brightness_var = tk.StringVar(
    value="50%"
)


brightness_scale = tk.Scale(
    brightness_frame,
    from_=0,
    to=100,
    orient="horizontal"
)

brightness_scale.pack(
    fill="x"
)

brightness_scale.config(
    command=set_brightness
)


tk.Label(
    brightness_frame,
    textvariable=brightness_var
).pack()


effect_frame = tk.Frame(root)
effect_frame.pack(
    fill="x",
    padx=30,
    pady=8
)


tk.Label(
    effect_frame,
    text="Built-in Effects",
    font=("TkDefaultFont", 12, "bold")
).pack(
    anchor="w"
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


def set_builtin_effect():
    set_effect()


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


# Custom Effects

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


    def apply_palette():
        palette = palette_var.get()

        speed = palette_speeds[
            palette_speed_var.get()
        ]

        if palette == "Rainbow":
            run_backend(
                "ornata-rainbow",
                speed
            )

        elif palette == "Blue-White":
            run_backend(
                "ornata-blue-white",
                speed
            )

        elif palette == "Ocean":
            run_backend(
                "ornata-ocean",
                speed
            )

        elif palette == "Aurora":
            run_backend(
                "ornata-aurora",
                speed
            )

        elif palette == "Fire":
            run_backend(
                "ornata-fire",
                speed
            )

        elif palette == "Purple-Magenta":
            run_backend(
                "ornata-purple-magenta",
                speed
            )

        elif palette == "Sunset":
            run_backend(
                "ornata-sunset",
                speed
            )

        elif palette == "Forest":
            run_backend(
                "ornata-forest",
                speed
            )

        elif palette == "Ice":
            run_backend(
                "ornata-ice",
                speed
            )

        elif palette == "Neon":
            run_backend(
                "ornata-neon",
                speed
            )

        elif palette == "Cyberpunk":
            run_backend(
                "ornata-cyberpunk",
                speed
            )


    def stop_palette():
        palette = palette_var.get()

        if palette == "Rainbow":
            run_backend(
                "ornata-rainbow-stop"
            )

        elif palette == "Blue-White":
            run_backend(
                "ornata-blue-white-stop"
            )

        elif palette == "Ocean":
            run_backend(
                "ornata-ocean-stop"
            )

        elif palette == "Aurora":
            run_backend(
                "ornata-aurora-stop"
            )

        elif palette == "Fire":
            run_backend(
                "ornata-fire-stop"
            )

        elif palette == "Sunset":
            run_backend(
                "ornata-sunset-stop"
            )

        elif palette == "Forest":
            run_backend(
                "ornata-forest-stop"
            )

        elif palette == "Ice":
            run_backend(
                "ornata-ice-stop"
            )

        elif palette == "Neon":
            run_backend(
                "ornata-neon-stop"
            )

        elif palette == "Cyberpunk":
            run_backend(
                "ornata-cyberpunk-stop"
            )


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
        text="The macro controls will be added here\\n"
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

update_status_color(
    int(current_color[1:3], 16),
    int(current_color[3:5], 16),
    int(current_color[5:7], 16)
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



# Bottom action buttons.
bottom_button_frame = tk.Frame(bottom_frame)

bottom_button_frame.pack(
    fill="x",
    pady=(10, 0)
)


tk.Button(
    bottom_button_frame,
    text="Exit",
    width=16,
    command=root.destroy
).pack(
    side="right",
    padx=5
)


status_var.set("Ready")

root.mainloop()
