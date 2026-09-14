from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"

text = path.read_text()

old = '''    color_palettes = [
        ("Rainbow", "rainbow"),
    ]
'''

new = '''    color_palettes = [
        ("Rainbow", "rainbow"),
        ("Blue-White", "blue-white"),
    ]
'''

if old not in text:
    raise SystemExit("Color palette list not found.")

text = text.replace(old, new, 1)

old = '''    def apply_palette():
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
'''

new = '''    def apply_palette():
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
'''

if old not in text:
    raise SystemExit("Palette functions not found.")

text = text.replace(old, new, 1)

old = '''    tk.Button(
        custom_effects_frame,
        text="Close",
        command=window.destroy
    ).pack(
        pady=(20, 0)
    )
'''

new = '''    tk.Button(
        custom_effects_frame,
        text="Close",
        command=lambda: (
            stop_palette(),
            window.destroy()
        )
    ).pack(
        pady=(20, 0)
    )
'''

if old not in text:
    raise SystemExit("Close button block not found.")

text = text.replace(old, new, 1)

backup = path.with_name(
    "ornata-gui.py-before-blue-white"
)
backup.write_text(path.read_text())

path.write_text(text)

print("Added Blue-White to the Custom Effects GUI.")
print(f"Backup: {backup}")
