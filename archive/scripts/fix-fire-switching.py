from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

functions = [
    "start_blue_white",
    "start_ocean",
    "start_aurora",
    "start_rainbow",
]

for function in functions:
    marker = f'''static bool {function}(const char* speed)
'''
    start = text.find(marker)

    if start == -1:
        raise SystemExit(f"{function} not found")

    block_start = text.find("    stop_rainbow();", start)

    if block_start == -1:
        raise SystemExit(f"stop section not found in {function}")

    block_end = text.find("    pid_t pid = fork();", block_start)

    if block_end == -1:
        raise SystemExit(f"fork section not found in {function}")

    block = text[block_start:block_end]

    if "    stop_fire();" not in block:
        text = (
            text[:block_end]
            + "    stop_fire();\n\n"
            + text[block_end:]
        )

path.write_text(text)

print("Fire stop added to all existing theme start functions.")
