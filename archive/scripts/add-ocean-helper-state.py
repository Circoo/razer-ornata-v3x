from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

old = '''static constexpr const char* BLUE_WHITE_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-blue-white";

static pid_t rainbow_pid = -1;
static pid_t blue_white_pid = -1;
'''

new = '''static constexpr const char* BLUE_WHITE_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-blue-white";

static constexpr const char* OCEAN_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-ocean";

static pid_t rainbow_pid = -1;
static pid_t blue_white_pid = -1;
static pid_t ocean_pid = -1;
'''

if old not in text:
    raise SystemExit("Target block not found; no changes made.")

path.write_text(text.replace(old, new, 1))
print("Ocean program constant and PID added.")
