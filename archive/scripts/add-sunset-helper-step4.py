from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-helper.cpp")

text = path.read_text()

functions = [
    "start_blue_white",
    "start_ocean",
    "start_fire",
    "start_purple_magenta",
    "start_aurora",
    "start_rainbow",
]

for function in functions:
    marker = f"static bool {function}(const char* speed)"
    start = text.find(marker)

    if start < 0:
        raise SystemExit(f"Could not find {function}()")

    stop_block = text.find("    stop_purple_magenta();", start)

    if stop_block < 0:
        raise SystemExit(
            f"Could not find stop_purple_magenta() inside {function}()"
        )

    line_end = text.find("\n", stop_block)

    if line_end < 0:
        raise SystemExit(
            f"Could not find end of stop_purple_magenta() line in {function}()"
        )

    existing = text[stop_block:line_end]

    if "stop_sunset();" in text[stop_block:line_end + 100]:
        print(f"{function}(): stop_sunset() already present")
        continue

    text = (
        text[:line_end + 1]
        + "    stop_sunset();\n"
        + text[line_end + 1:]
    )

path.write_text(text)

print("Added stop_sunset() to all existing theme starters.")
