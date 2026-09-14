from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

old = '''static constexpr const char* AURORA_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-aurora";

static pid_t rainbow_pid = -1;
static pid_t blue_white_pid = -1;
static pid_t ocean_pid = -1;
static pid_t aurora_pid = -1;

static void stop_ocean();
static void stop_aurora();
'''

new = '''static constexpr const char* AURORA_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-aurora";

static constexpr const char* FIRE_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-fire";

static pid_t rainbow_pid = -1;
static pid_t blue_white_pid = -1;
static pid_t ocean_pid = -1;
static pid_t aurora_pid = -1;
static pid_t fire_pid = -1;

static void stop_ocean();
static void stop_aurora();
static void stop_fire();
'''

if old not in text:
    raise SystemExit("Helper header section not found")

path.write_text(text.replace(old, new, 1))

print("Fire helper base added.")
