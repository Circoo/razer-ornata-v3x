from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-helper.cpp")

text = path.read_text()

old = """static constexpr const char* PURPLE_MAGENTA_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-purple-magenta";

static pid_t rainbow_pid = -1;"""

new = """static constexpr const char* PURPLE_MAGENTA_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-purple-magenta";

static constexpr const char* SUNSET_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-sunset";

static pid_t rainbow_pid = -1;"""

if old not in text:
    raise SystemExit("Could not find program declaration area")

text = text.replace(old, new, 1)

old = """static pid_t fire_pid = -1;
static pid_t purple_magenta_pid = -1;

static void stop_ocean();"""

new = """static pid_t fire_pid = -1;
static pid_t purple_magenta_pid = -1;
static pid_t sunset_pid = -1;

static void stop_ocean();"""

if old not in text:
    raise SystemExit("Could not find PID declaration area")

text = text.replace(old, new, 1)

old = """static void stop_fire();
static void stop_purple_magenta();

struct RazerReport"""

new = """static void stop_fire();
static void stop_purple_magenta();
static void stop_sunset();

struct RazerReport"""

if old not in text:
    raise SystemExit("Could not find stop declaration area")

text = text.replace(old, new, 1)

path.write_text(text)

print("Added Sunset program, PID, and stop declaration.")
