from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"

text = path.read_text()

old = '''    elif program == "ornata-rainbow":
        command = f"rainbow {args[0]}"

    elif program == "ornata-rainbow-stop":
        command = "rainbow-stop"
'''

new = '''    elif program == "ornata-rainbow":
        command = f"rainbow {args[0]}"

    elif program == "ornata-rainbow-stop":
        command = "rainbow-stop"

    elif program == "ornata-blue-white":
        command = f"blue-white {args[0]}"

    elif program == "ornata-blue-white-stop":
        command = "blue-white-stop"
'''

if old not in text:
    raise SystemExit("Rainbow backend mapping not found.")

backup = path.with_name(
    "ornata-gui.py-before-blue-white-backend"
)
backup.write_text(text)

text = text.replace(old, new, 1)

path.write_text(text)

print("Added Blue-White backend mapping.")
print(f"Backup: {backup}")
