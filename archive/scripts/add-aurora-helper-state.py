from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

old = '''static constexpr const char* OCEAN_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-ocean";

static pid_t rainbow_pid = -1;
static pid_t blue_white_pid = -1;
static pid_t ocean_pid = -1;

static void stop_ocean();
'''

new = '''static constexpr const char* OCEAN_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-ocean";

static constexpr const char* AURORA_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-aurora";

static pid_t rainbow_pid = -1;
static pid_t blue_white_pid = -1;
static pid_t ocean_pid = -1;
static pid_t aurora_pid = -1;

static void stop_ocean();
static void stop_aurora();
'''

if old not in text:
    raise SystemExit("Expected helper state block not found; no changes made.")

if "AURORA_PROGRAM" in text:
    raise SystemExit("Aurora program constant already exists; no changes made.")

path.write_text(text.replace(old, new, 1))
print("Aurora program constant and PID added.")
