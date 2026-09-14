from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
s = p.read_text()

old = '''        elif palette == "Ice":
            run_backend(
                "ornata-ice-stop"
            )


    palette_buttons = tk.Frame(
'''

new = '''        elif palette == "Ice":
            run_backend(
                "ornata-ice-stop"
            )

        elif palette == "Neon":
            run_backend(
                "ornata-neon-stop"
            )


    palette_buttons = tk.Frame(
'''

assert old in s, "Ice stop branch not found"

p.write_text(s.replace(old, new, 1))

print("Neon stop branch added.")
