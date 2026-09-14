from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
s = p.read_text()

old = '''    elif program == "ornata-ice-stop":
        command = "ice-stop"

    elif program == "ornata-purple-magenta":
'''

new = '''    elif program == "ornata-ice-stop":
        command = "ice-stop"

    elif program == "ornata-neon":
        command = f"neon {args[0]}"

    elif program == "ornata-neon-stop":
        command = "neon-stop"

    elif program == "ornata-purple-magenta":
'''

assert old in s, "Ice backend block not found"

p.write_text(s.replace(old, new, 1))

print("Neon GUI backend mapping added.")
