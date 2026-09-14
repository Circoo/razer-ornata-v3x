from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
text = path.read_text()

changes = 0

old = '''    elif program == "ornata-ocean-stop":
        command = "ocean-stop"
'''

new = '''    elif program == "ornata-ocean-stop":
        command = "ocean-stop"

    elif program == "ornata-aurora":
        command = f"aurora {args[0]}"

    elif program == "ornata-aurora-stop":
        command = "aurora-stop"
'''

if old in text and "ornata-aurora" not in text:
    text = text.replace(old, new, 1)
    changes += 1

old = '''    color_palettes = [
        ("Rainbow", "rainbow"),
        ("Blue-White", "blue-white"),
        ("Ocean", "ocean"),
    ]
'''

new = '''    color_palettes = [
        ("Rainbow", "rainbow"),
        ("Blue-White", "blue-white"),
        ("Ocean", "ocean"),
        ("Aurora", "aurora"),
    ]
'''

if old in text:
    text = text.replace(old, new, 1)
    changes += 1

old = '''    elif palette == "Ocean":
        run_backend(
            "ornata-ocean",
            speed
        )
'''

new = '''    elif palette == "Ocean":
        run_backend(
            "ornata-ocean",
            speed
        )

    elif palette == "Aurora":
        run_backend(
            "ornata-aurora",
            speed
        )
'''

if old in text:
    text = text.replace(old, new, 1)
    changes += 1

old = '''    elif palette == "Ocean":
        run_backend(
            "ornata-ocean-stop"
        )
'''

new = '''    elif palette == "Ocean":
        run_backend(
            "ornata-ocean-stop"
        )

    elif palette == "Aurora":
        run_backend(
            "ornata-aurora-stop"
        )
'''

if old in text:
    text = text.replace(old, new, 1)
    changes += 1

path.write_text(text)

print(f"Changes made: {changes}")
