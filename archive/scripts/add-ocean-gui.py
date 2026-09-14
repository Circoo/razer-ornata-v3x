from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
text = path.read_text()

# 1. Backend mapping
old = '''    elif program == "ornata-blue-white-stop":
        command = "blue-white-stop"

    else:
'''

new = '''    elif program == "ornata-blue-white-stop":
        command = "blue-white-stop"

    elif program == "ornata-ocean":
        command = f"ocean {args[0]}"

    elif program == "ornata-ocean-stop":
        command = "ocean-stop"

    else:
'''

if old not in text:
    raise SystemExit("Backend insertion point not found.")

text = text.replace(old, new, 1)

# 2. Palette list
old = '''    color_palettes = [
        ("Rainbow", "rainbow"),
        ("Blue-White", "blue-white"),
    ]
'''

new = '''    color_palettes = [
        ("Rainbow", "rainbow"),
        ("Blue-White", "blue-white"),
        ("Ocean", "ocean"),
    ]
'''

if old not in text:
    raise SystemExit("Palette list not found.")

text = text.replace(old, new, 1)

# 3. Apply palette
old = '''        elif palette == "Blue-White":
            run_backend(
                "ornata-blue-white",
                speed
            )


    def stop_palette():
'''

new = '''        elif palette == "Blue-White":
            run_backend(
                "ornata-blue-white",
                speed
            )

        elif palette == "Ocean":
            run_backend(
                "ornata-ocean",
                speed
            )


    def stop_palette():
'''

if old not in text:
    raise SystemExit("Apply palette insertion point not found.")

text = text.replace(old, new, 1)

# 4. Stop palette
old = '''        elif palette == "Blue-White":
            run_backend(
                "ornata-blue-white-stop"
            )


    palette_buttons = tk.Frame(
'''

new = '''        elif palette == "Blue-White":
            run_backend(
                "ornata-blue-white-stop"
            )

        elif palette == "Ocean":
            run_backend(
                "ornata-ocean-stop"
            )


    palette_buttons = tk.Frame(
'''

if old not in text:
    raise SystemExit("Stop palette insertion point not found.")

text = text.replace(old, new, 1)

path.write_text(text)
print("Ocean GUI integration added.")
