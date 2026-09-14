from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
text = path.read_text()

# 1. Add backend commands
marker = '''    elif program == "ornata-fire-stop":
        command = "fire-stop"

'''

insert = '''    elif program == "ornata-purple-magenta":
        command = f"purple-magenta {args[0]}"

    elif program == "ornata-purple-magenta-stop":
        command = "purple-magenta-stop"

'''

if "ornata-purple-magenta" not in text:
    if marker not in text:
        raise SystemExit("Fire backend marker not found")
    text = text.replace(marker, marker + insert, 1)

# 2. Add palette
marker = '''        ("Fire", "fire"),
'''

insert = '''        ("Purple-Magenta", "purple-magenta"),
'''

if '("Purple-Magenta", "purple-magenta")' not in text:
    if marker not in text:
        raise SystemExit("Fire palette marker not found")
    text = text.replace(marker, marker + insert, 1)

# 3. Add Apply handling
marker = '''        elif palette == "Fire":
            run_backend(
                "ornata-fire",
                speed
            )

'''

insert = '''        elif palette == "Purple-Magenta":
            run_backend(
                "ornata-purple-magenta",
                speed
            )

'''

if 'palette == "Purple-Magenta"' not in text:
    if marker not in text:
        raise SystemExit("Fire apply block not found")
    text = text.replace(marker, marker + insert, 1)

# 4. Add Stop handling
marker = '''        elif palette == "Fire":
            run_backend(
                "ornata-fire-stop"
            )

'''

insert = '''        elif palette == "Purple-Magenta":
            run_backend(
                "ornata-purple-magenta-stop"
            )

'''

if 'ornata-purple-magenta-stop' not in text:
    if marker not in text:
        raise SystemExit("Fire stop block not found")
    text = text.replace(marker, marker + insert, 1)

path.write_text(text)

print("Purple-Magenta GUI integration added.")
