from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-helper.cpp")

text = path.read_text()

marker = """static bool start_aurora(const char* speed)
"""

addition = """static bool start_sunset(const char* speed)
{
    const char* speed_arg = nullptr;

    if (std::strcmp(speed, "very-slow") == 0)
        speed_arg = "very-slow";
    else if (std::strcmp(speed, "slow") == 0)
        speed_arg = "slow";
    else if (std::strcmp(speed, "normal") == 0)
        speed_arg = "normal";
    else if (std::strcmp(speed, "fast") == 0)
        speed_arg = "fast";
    else if (std::strcmp(speed, "very-fast") == 0)
        speed_arg = "very-fast";
    else
        return false;

    stop_rainbow();
    stop_blue_white();
    stop_ocean();
    stop_aurora();
    stop_fire();
    stop_purple_magenta();
    stop_sunset();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            SUNSET_PROGRAM,
            SUNSET_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    sunset_pid = pid;

    return true;
}

"""

if marker not in text:
    raise SystemExit("Could not find start_aurora()")

if "static bool start_sunset(const char* speed)" in text:
    raise SystemExit("start_sunset() already exists")

text = text.replace(marker, addition + marker, 1)

path.write_text(text)

print("Added start_sunset().")
