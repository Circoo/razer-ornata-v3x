from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
s = p.read_text()

old = '''    elif program == "ornata-forest":
        command = f"forest {args[0]}"

    elif program == "ornata-forest-stop":
        command = "forest-stop"

    elif program == "ornata-purple-magenta":
'''

new = '''    elif program == "ornata-forest":
        command = f"forest {args[0]}"

    elif program == "ornata-forest-stop":
        command = "forest-stop"

    elif program == "ornata-ice":
        command = f"ice {args[0]}"

    elif program == "ornata-ice-stop":
        command = "ice-stop"

    elif program == "ornata-purple-magenta":
'''

assert old in s, "Forest backend block not found"

p.write_text(s.replace(old, new, 1))

print("Ice backend mapping added.")
