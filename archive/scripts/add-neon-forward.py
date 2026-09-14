from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
s = p.read_text()

old = '''static void stop_forest();
static void stop_ice();
'''

new = '''static void stop_forest();
static void stop_ice();
static void stop_neon();
'''

assert old in s, "Ice forward declaration block not found"

p.write_text(s.replace(old, new, 1))

print("Neon forward declaration added.")
