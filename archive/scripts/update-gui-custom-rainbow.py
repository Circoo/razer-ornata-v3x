from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"

text = path.read_text()

old = '''    color_palettes = [
        ("Rainbow", "rainbow"),
    ]


    palette_buttons = tk.Frame(
'''

new = '''    color_palettes = [
        ("Rainbow", "rainbow"),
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

        if palette == "Rainbow":
            speed = palette_speeds[
                palette_speed_var.get()
            ]

            run_backend(
                "ornata-rainbow",
                speed
            )


    def stop_palette():
        run_backend(
            "ornata-rainbow-stop"
        )


    palette_buttons = tk.Frame(
'''

if old not in text:
    raise SystemExit("Palette block not found; no changes made.")

text = text.replace(old, new, 1)

old = '''        tk.Radiobutton(
            palette_buttons,
            text=label,
            variable=palette_var,
            value=label
        ).pack(
'''

new = '''        tk.Radiobutton(
            palette_buttons,
            text=label,
            variable=palette_var,
            value=label,
            command=apply_palette
        ).pack(
'''

if old not in text:
    raise SystemExit("Palette radio block not found; no changes made.")

text = text.replace(old, new, 1)

old = '''        tk.Radiobutton(
            palette_speed_buttons,
            text=speed,
            variable=palette_speed_var,
            value=speed
        ).pack(
'''

new = '''        tk.Radiobutton(
            palette_speed_buttons,
            text=speed,
            variable=palette_speed_var,
            value=speed,
            command=apply_palette
        ).pack(
'''

if old not in text:
    raise SystemExit("Speed radio block not found; no changes made.")

text = text.replace(old, new, 1)

old = '''    tk.Button(
        custom_effects_frame,
        text="Close",
        command=window.destroy
    ).pack(
'''

new = '''    tk.Button(
        custom_effects_frame,
        text="Close",
        command=lambda: (
            stop_palette(),
            window.destroy()
        )
    ).pack(
'''

if old not in text:
    raise SystemExit("Close button block not found; no changes made.")

backup = path.with_name("ornata-gui.py-before-custom-rainbow-controls")
backup.write_text(path.read_text())

path.write_text(text)

print("Updated Custom Effects Rainbow controls.")
print(f"Backup: {backup}")
