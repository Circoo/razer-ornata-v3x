from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

old = '''static pid_t rainbow_pid = -1;
static pid_t blue_white_pid = -1;
static pid_t ocean_pid = -1;

struct RazerReport {
'''

new = '''static pid_t rainbow_pid = -1;
static pid_t blue_white_pid = -1;
static pid_t ocean_pid = -1;

static void stop_ocean();

struct RazerReport {
'''

if old not in text:
    raise SystemExit("PID block not found; no changes made.")

if "static void stop_ocean();" in text:
    raise SystemExit("Forward declaration already exists; no changes made.")

path.write_text(text.replace(old, new, 1))
print("Added stop_ocean forward declaration.")
