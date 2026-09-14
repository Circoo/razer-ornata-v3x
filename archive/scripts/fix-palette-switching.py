from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

old = '''    stop_rainbow();

    pid_t pid = fork();
'''

new = '''    stop_rainbow();
    stop_blue_white();
    stop_ocean();

    pid_t pid = fork();
'''

if old not in text:
    raise SystemExit("Rainbow stop block not found; no changes made.")

text = text.replace(old, new, 1)

old = '''    stop_rainbow();
    stop_blue_white();

    pid_t pid = fork();
'''

new = '''    stop_rainbow();
    stop_blue_white();
    stop_ocean();

    pid_t pid = fork();
'''

if old not in text:
    raise SystemExit("Blue-White stop block not found; no changes made.")

text = text.replace(old, new, 1)

path.write_text(text)
print("Palette switching now stops all other palette processes.")
