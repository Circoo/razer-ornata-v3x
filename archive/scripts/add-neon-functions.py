from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
s = p.read_text()

marker = 'static bool start_purple_magenta(const char* speed)\n'

addition = '''static void stop_neon()
{
    if (neon_pid <= 0)
        return;

    if (kill(neon_pid, SIGTERM) == 0) {
        waitpid(neon_pid, nullptr, 0);
    }

    neon_pid = -1;
}

static bool start_neon(const char* speed)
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
    stop_forest();
    stop_ice();
    stop_neon();

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            NEON_PROGRAM,
            NEON_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    neon_pid = pid;

    return true;
}

'''

assert marker in s, "Purple-Magenta start marker not found"

p.write_text(s.replace(marker, addition + marker, 1))

print("Neon stop/start functions added.")
