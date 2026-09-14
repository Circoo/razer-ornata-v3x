from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
s = p.read_text()

old = '''static void stop_ice();
static void stop_neon();
'''

new = '''static void stop_ice();
static void stop_neon();
static void stop_cyberpunk();
'''

assert old in s, "Neon forward declaration block not found"

p.write_text(s.replace(old, new, 1))

print("Cyberpunk forward declaration added.")
