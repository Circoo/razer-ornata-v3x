from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-gui.py")

text = path.read_text()

marker = """    elif program == "ornata-fire-stop":
        command = "fire-stop"

"""

addition = """    elif program == "ornata-sunset":
        command = f"sunset {args[0]}"

    elif program == "ornata-sunset-stop":
        command = "sunset-stop"

"""

if marker not in text:
    raise SystemExit("Could not find Fire backend mappings")

if 'program == "ornata-sunset"' in text:
    raise SystemExit("Sunset backend mappings already exist")

text = text.replace(marker, marker + addition, 1)

path.write_text(text)

print("Added Sunset backend mappings.")
