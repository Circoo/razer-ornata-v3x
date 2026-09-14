from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"

text = path.read_text()

old = '''    elif program == "ornata-game-led-on":
        command = "game-led on"

    else:
'''

new = '''    elif program == "ornata-game-led-on":
        command = "game-led on"

    elif program == "ornata-rainbow":
        command = f"rainbow {args[0]}"

    elif program == "ornata-rainbow-stop":
        command = "rainbow-stop"

    else:
'''

if old not in text:
    raise SystemExit("Target block not found; no changes made.")

backup = path.with_name("ornata-gui.py-before-rainbow-backend")
backup.write_text(text)

path.write_text(text.replace(old, new, 1))

print("Updated ornata-gui.py")
print(f"Backup: {backup}")
