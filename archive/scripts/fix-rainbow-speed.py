from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"

text = path.read_text()

old = '''static bool start_rainbow(const char* speed)
{
    stop_rainbow();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            RAINBOW_PROGRAM,
            RAINBOW_PROGRAM,
            speed,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    rainbow_pid = pid;

    return true;
}
'''

new = '''static bool start_rainbow(const char* speed)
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

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            RAINBOW_PROGRAM,
            RAINBOW_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    rainbow_pid = pid;

    return true;
}
'''

if old not in text:
    raise SystemExit("start_rainbow block not found; no changes made.")

backup = path.with_name("ornata-helper.cpp-before-rainbow-speed-fix")
backup.write_text(text)

path.write_text(text.replace(old, new, 1))

print("Updated start_rainbow() speed handling.")
print(f"Backup: {backup}")
