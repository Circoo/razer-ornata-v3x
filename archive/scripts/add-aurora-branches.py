from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
text = path.read_text()

apply_old = '''        elif palette == "Ocean":
            run_backend(
                "ornata-ocean",
                speed
            )


    def stop_palette():
'''

apply_new = '''        elif palette == "Ocean":
            run_backend(
                "ornata-ocean",
                speed
            )

        elif palette == "Aurora":
            run_backend(
                "ornata-aurora",
                speed
            )


    def stop_palette():
'''

if apply_old not in text:
    raise SystemExit("Apply section not found")

text = text.replace(apply_old, apply_new, 1)

stop_old = '''        elif palette == "Ocean":
            run_backend(
                "ornata-ocean-stop"
            )


    palette_buttons = tk.Frame(
'''

stop_new = '''        elif palette == "Ocean":
            run_backend(
                "ornata-ocean-stop"
            )

        elif palette == "Aurora":
            run_backend(
                "ornata-aurora-stop"
            )


    palette_buttons = tk.Frame(
'''

if stop_old not in text:
    raise SystemExit("Stop section not found")

text = text.replace(stop_old, stop_new, 1)

path.write_text(text)

print("Aurora Apply and Stop branches added.")
