from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
s = p.read_text()

old = '''        elif palette == "Forest":
            run_backend(
                "ornata-forest-stop"
            )


    palette_buttons = tk.Frame(
'''

new = '''        elif palette == "Forest":
            run_backend(
                "ornata-forest-stop"
            )

        elif palette == "Ice":
            run_backend(
                "ornata-ice-stop"
            )


    palette_buttons = tk.Frame(
'''

assert old in s, "Forest stop branch not found"

p.write_text(s.replace(old, new, 1))

print("Ice stop branch added.")
