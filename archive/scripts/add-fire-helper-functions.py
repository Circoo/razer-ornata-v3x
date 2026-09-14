from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

marker = '''static void stop_aurora()
{
    if (aurora_pid <= 0)
        return;

    if (kill(aurora_pid, SIGTERM) == 0) {
        waitpid(aurora_pid, nullptr, 0);
    }

    aurora_pid = -1;
}
'''

if marker not in text:
    raise SystemExit("stop_aurora() function not found")

addition = marker + '''
static void stop_fire()
{
    if (fire_pid <= 0)
        return;

    if (kill(fire_pid, SIGTERM) == 0) {
        waitpid(fire_pid, nullptr, 0);
    }

    fire_pid = -1;
}

static bool start_fire(const char* speed)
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

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            FIRE_PROGRAM,
            FIRE_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    fire_pid = pid;

    return true;
}
'''

text = text.replace(marker, addition, 1)

path.write_text(text)

print("Fire start/stop functions added.")
