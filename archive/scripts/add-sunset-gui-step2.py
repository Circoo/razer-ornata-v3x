from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-gui.py")

text = path.read_text()

marker = """        elif palette == "Fire":
            run_backend(
                "ornata-fire-stop"
            )


    palette_buttons = tk.Frame(
"""

addition = """        elif palette == "Sunset":
            run_backend(
                "ornata-sunset-stop"
            )


"""

if marker not in text:
    raise SystemExit("Could not find end of stop_palette()")

text = text.replace(marker, marker.replace(
    "\n\n\n    palette_buttons",
    "\n\n" + addition + "    palette_buttons"
), 1)

path.write_text(text)

print("Added Sunset stop action.")
