from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-helper.cpp")

text = path.read_text()

marker = """static void stop_purple_magenta()
{
    if (purple_magenta_pid <= 0)
        return;

    if (kill(purple_magenta_pid, SIGTERM) == 0) {
        waitpid(purple_magenta_pid, nullptr, 0);
    }

    purple_magenta_pid = -1;
}
"""

addition = """
static void stop_sunset()
{
    if (sunset_pid <= 0)
        return;

    if (kill(sunset_pid, SIGTERM) == 0) {
        waitpid(sunset_pid, nullptr, 0);
    }

    sunset_pid = -1;
}
"""

if marker not in text:
    raise SystemExit("Could not find stop_purple_magenta()")

text = text.replace(marker, marker + addition, 1)

path.write_text(text)

print("Added stop_sunset().")
