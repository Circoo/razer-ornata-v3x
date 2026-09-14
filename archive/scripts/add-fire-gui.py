from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
text = path.read_text()

old = '''    elif program == "ornata-aurora-stop":
        command = "aurora-stop"
'''

new = '''    elif program == "ornata-aurora-stop":
        command = "aurora-stop"

    elif program == "ornata-fire":
        command = f"fire {args[0]}"

    elif program == "ornata-fire-stop":
        command = "fire-stop"
'''

if old not in text:
    raise SystemExit("Backend Aurora section not found")

text = text.replace(old, new, 1)

old = '''        ("Ocean", "ocean"),
        ("Aurora", "aurora"),
'''

new = '''        ("Ocean", "ocean"),
        ("Aurora", "aurora"),
        ("Fire", "fire"),
'''

if old not in text:
    raise SystemExit("Palette list section not found")

text = text.replace(old, new, 1)

old = '''        elif palette == "Aurora":
            run_backend(
                "ornata-aurora",
                speed
            )


    def stop_palette():
'''

new = '''        elif palette == "Aurora":
            run_backend(
                "ornata-aurora",
                speed
            )

        elif palette == "Fire":
            run_backend(
                "ornata-fire",
                speed
            )


    def stop_palette():
'''

if old not in text:
    raise SystemExit("Apply Aurora section not found")

text = text.replace(old, new, 1)

old = '''        elif palette == "Aurora":
            run_backend(
                "ornata-aurora-stop"
            )


    palette_buttons = tk.Frame(
'''

new = '''        elif palette == "Aurora":
            run_backend(
                "ornata-aurora-stop"
            )

        elif palette == "Fire":
            run_backend(
                "ornata-fire-stop"
            )


    palette_buttons = tk.Frame(
'''

if old not in text:
    raise SystemExit("Stop Aurora section not found")

text = text.replace(old, new, 1)

path.write_text(text)

print("Fire GUI integration added.")
