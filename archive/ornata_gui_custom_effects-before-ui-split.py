import tkinter as tk
from tkinter import colorchooser, ttk

from ornata_gui_device import run_backend


THEMES = {
    "Rainbow": "rainbow",
    "Blue-White": "blue-white",
    "Ocean": "ocean",
    "Aurora": "aurora",
    "Fire": "fire",
    "Purple-Magenta": "purple-magenta",
    "Sunset": "sunset",
    "Forest": "forest",
    "Ice": "ice",
    "Neon": "neon",
    "Cyberpunk": "cyberpunk",
}

SPEEDS = {
    "Very Slow": "very-slow",
    "Slow": "slow",
    "Normal": "normal",
    "Fast": "fast",
    "Very Fast": "very-fast",
}


def open_custom_effects(root):
    window = tk.Toplevel(root)

    window.title(
        "Razer Ornata V3 X - Custom Effects"
    )

    window.resizable(
        False,
        False
    )

    frame = tk.Frame(
        window,
        padx=25,
        pady=20
    )

    frame.pack(
        fill="both",
        expand=True
    )

    tk.Label(
        frame,
        text="Custom Effects",
        font=("TkDefaultFont", 12, "bold")
    ).pack()

    tk.Label(
        frame,
        text="Effect",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w",
        pady=(15, 5)
    )

    effect_var = tk.StringVar(
        value="Rainbow"
    )

    effect_combo = ttk.Combobox(
        frame,
        textvariable=effect_var,
        values=[
            "Rainbow",
            "Blue-White",
            "Ocean",
            "Aurora",
            "Fire",
            "Purple-Magenta",
            "Sunset",
            "Forest",
            "Ice",
            "Neon",
            "Cyberpunk",
            "Single Color",
            "None",
            "Spectrum",
            "Breathing",
        ],
        state="readonly",
        width=24
    )

    effect_combo.pack(
        fill="x"
    )

    settings_frame = tk.Frame(frame)

    settings_frame.pack(
        fill="x",
        pady=(15, 0)
    )

    color_var = tk.StringVar(
        value="#ffffff"
    )

    speed_var = tk.StringVar(
        value="Normal"
    )

    status_var = tk.StringVar(
        value="Ready"
    )

    def clear_settings():
        for child in settings_frame.winfo_children():
            child.destroy()

    color_button = None

    def choose_color():
        color = colorchooser.askcolor(
            color=color_var.get(),
            title="Choose Color"
        )

        if color[1]:
            color_var.set(color[1])

            color_button.config(
                bg=color[1]
            )

    def build_speed_controls():
        tk.Label(
            settings_frame,
            text="Speed",
            font=("TkDefaultFont", 11, "bold")
        ).pack(
            anchor="w",
            pady=(0, 5)
        )

        speed_frame = tk.Frame(
            settings_frame
        )

        speed_frame.pack(
            fill="x"
        )

        for label in SPEEDS:
            tk.Radiobutton(
                speed_frame,
                text=label,
                variable=speed_var,
                value=label
            ).pack(
                side="left",
                expand=True
            )

    def build_color_control():
        tk.Label(
            settings_frame,
            text="Color",
            font=("TkDefaultFont", 11, "bold")
        ).pack(
            anchor="w",
            pady=(0, 5)
        )

        color_row = tk.Frame(
            settings_frame
        )

        color_row.pack(
            fill="x"
        )

        nonlocal color_button

        color_button = tk.Button(
            color_row,
            width=8,
            height=1,
            bg=color_var.get(),
            command=choose_color
        )

        color_button.pack(
            side="left"
        )

        tk.Label(
            color_row,
            textvariable=color_var
        ).pack(
            side="left",
            padx=(10, 0)
        )

    def build_effect_settings():
        clear_settings()

        effect = effect_var.get()

        if effect in THEMES:
            build_speed_controls()

        elif effect == "Single Color":
            build_color_control()

        elif effect == "Breathing":
            build_color_control()

        status_var.set(
            f"Selected: {effect}"
        )

    def apply_effect():
        effect = effect_var.get()

        if effect in THEMES:
            speed = SPEEDS[
                speed_var.get()
            ]

            if run_backend(
                "ornata-theme",
                THEMES[effect],
                speed
            ):
                status_var.set(
                    f"{effect} — {speed_var.get()}"
                )

            return

        if effect == "Single Color":
            color = color_var.get()

            r = color[1:3]
            g = color[3:5]
            b = color[5:7]

            if run_backend(
                "ornata-effect",
                "static",
                r,
                g,
                b
            ):
                status_var.set(
                    f"Single Color — {color}"
                )

            return

        if effect == "None":
            if run_backend("ornata-none"):
                status_var.set(
                    "Effect set to None"
                )

            return

        if effect == "Spectrum":
            if run_backend("ornata-spectrum"):
                status_var.set(
                    "Effect set to Spectrum"
                )

            return

        if effect == "Breathing":
            if run_backend("ornata-breathing"):
                status_var.set(
                    f"Breathing — {color_var.get()}"
                )

            return

    def stop_effect():
        if run_backend("ornata-stop"):
            status_var.set(
                "Effect stopped"
            )

    effect_combo.bind(
        "<<ComboboxSelected>>",
        lambda event: build_effect_settings()
    )

    build_effect_settings()

    tk.Label(
        frame,
        text="Status",
        font=("TkDefaultFont", 11, "bold")
    ).pack(
        anchor="w",
        pady=(18, 5)
    )

    tk.Label(
        frame,
        textvariable=status_var,
        anchor="w"
    ).pack(
        fill="x"
    )

    button_frame = tk.Frame(
        frame
    )

    button_frame.pack(
        fill="x",
        pady=(20, 0)
    )

    tk.Button(
        button_frame,
        text="Apply",
        command=apply_effect
    ).pack(
        side="left",
        expand=True,
        fill="x",
        padx=(0, 5)
    )

    tk.Button(
        button_frame,
        text="Stop",
        command=stop_effect
    ).pack(
        side="left",
        expand=True,
        fill="x",
        padx=5
    )

    tk.Button(
        button_frame,
        text="Close",
        command=lambda: (
            stop_effect(),
            window.destroy()
        )
    ).pack(
        side="left",
        expand=True,
        fill="x",
        padx=(5, 0)
    )
