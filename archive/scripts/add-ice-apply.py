from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"
s = p.read_text()

old = '''        elif palette == "Forest":
            run_backend(
                "ornata-forest",
                speed
            )


    def stop_palette():
'''

new = '''        elif palette == "Forest":
            run_backend(
                "ornata-forest",
                speed
            )

        elif palette == "Ice":
            run_backend(
                "ornata-ice",
                speed
            )


    def stop_palette():
'''

assert old in s, "Forest apply branch not found"

p.write_text(s.replace(old, new, 1))

print("Ice apply branch added.")
