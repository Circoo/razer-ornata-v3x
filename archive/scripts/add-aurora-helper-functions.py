from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

marker = '''static bool start_rainbow(const char* speed)
'''

block = '''static void stop_aurora()
{
    if (aurora_pid <= 0)
        return;

    if (kill(aurora_pid, SIGTERM) == 0) {
        waitpid(aurora_pid, nullptr, 0);
    }

    aurora_pid = -1;
}

static bool start_aurora(const char* speed)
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

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            AURORA_PROGRAM,
            AURORA_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    aurora_pid = pid;

    return true;
}

'''

if marker not in text:
    raise SystemExit("Insertion marker not found; no changes made.")

if "static bool start_aurora(const char* speed)" in text:
    raise SystemExit("start_aurora already exists; no changes made.")

path.write_text(text.replace(marker, block + marker, 1))
print("Aurora start/stop functions added.")
