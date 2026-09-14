from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
s = p.read_text()

old = '''static constexpr const char* NEON_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-neon";

static pid_t forest_pid = -1;
static pid_t ice_pid = -1;
static pid_t neon_pid = -1;
'''

new = '''static constexpr const char* NEON_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-neon";

static constexpr const char* CYBERPUNK_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-cyberpunk";

static pid_t forest_pid = -1;
static pid_t ice_pid = -1;
static pid_t neon_pid = -1;
static pid_t cyberpunk_pid = -1;
'''

assert old in s, "Current Neon declaration block not found"

p.write_text(s.replace(old, new, 1))

print("Cyberpunk declarations added.")
