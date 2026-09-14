from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

# Rainbow
old = '''    stop_rainbow();
    stop_blue_white();
    stop_ocean();

    pid_t pid = fork();
'''

new = '''    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();

    pid_t pid = fork();
'''

if old not in text:
    raise SystemExit("Rainbow stop sequence not found.")

text = text.replace(old, new, 1)

# Blue-White
old = '''    stop_rainbow();
    stop_blue_white();
    stop_ocean();

    pid_t pid = fork();
'''

new = '''    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();

    pid_t pid = fork();
'''

if old not in text:
    raise SystemExit("Blue-White stop sequence not found.")

text = text.replace(old, new, 1)

# Ocean
old = '''    stop_rainbow();
    stop_blue_white();
    stop_ocean();

    pid_t pid = fork();
'''

new = '''    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();

    pid_t pid = fork();
'''

if old not in text:
    raise SystemExit("Ocean stop sequence not found.")

text = text.replace(old, new, 1)

path.write_text(text)
print("All existing palettes now stop Aurora when switching.")
