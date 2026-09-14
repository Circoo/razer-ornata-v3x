from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"

text = path.read_text()

old = '''static constexpr const char* RAINBOW_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-rainbow";
'''

new = '''static constexpr const char* RAINBOW_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-rainbow";

static constexpr const char* BLUE_WHITE_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-blue-white";
'''

if old not in text:
    raise SystemExit("RAINBOW_PROGRAM block not found.")

text = text.replace(old, new, 1)

old = '''static pid_t rainbow_pid = -1;
'''

new = '''static pid_t rainbow_pid = -1;
static pid_t blue_white_pid = -1;
'''

if old not in text:
    raise SystemExit("rainbow_pid declaration not found.")

text = text.replace(old, new, 1)

old = '''static void stop_rainbow()
{
    if (rainbow_pid <= 0)
        return;

    if (kill(rainbow_pid, SIGTERM) == 0) {
        waitpid(rainbow_pid, nullptr, 0);
    }

    rainbow_pid = -1;
}
'''

new = '''static void stop_rainbow()
{
    if (rainbow_pid <= 0)
        return;

    if (kill(rainbow_pid, SIGTERM) == 0) {
        waitpid(rainbow_pid, nullptr, 0);
    }

    rainbow_pid = -1;
}

static void stop_blue_white()
{
    if (blue_white_pid <= 0)
        return;

    if (kill(blue_white_pid, SIGTERM) == 0) {
        waitpid(blue_white_pid, nullptr, 0);
    }

    blue_white_pid = -1;
}
'''

if old not in text:
    raise SystemExit("stop_rainbow block not found.")

text = text.replace(old, new, 1)

old = '''static bool start_rainbow(const char* speed)
'''

new = '''static bool start_blue_white(const char* speed)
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

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            BLUE_WHITE_PROGRAM,
            BLUE_WHITE_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    blue_white_pid = pid;

    return true;
}

static bool start_rainbow(const char* speed)
'''

if old not in text:
    raise SystemExit("start_rainbow declaration not found.")

text = text.replace(old, new, 1)

marker = '''    if (std::strcmp(operation, "rainbow-stop") == 0) {
'''

block = '''    if (std::strcmp(operation, "blue-white") == 0) {
        char* speed =
            strtok_r(nullptr, " \\t\\r\\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing blue-white speed\\n");
            return;
        }

        if (start_blue_white(speed))
            send_reply(client_fd,
                "BLUE_WHITE_OK\\n");
        else
            send_reply(client_fd,
                "ERROR blue-white failed\\n");

        return;
    }

'''

if marker not in text:
    raise SystemExit("rainbow-stop command not found.")

text = text.replace(marker, block + marker, 1)

old = '''    if (std::strcmp(operation, "rainbow-stop") == 0) {
        stop_rainbow();

        send_reply(client_fd,
            "RAINBOW_STOP_OK\\n");

        return;
    }
'''

new = '''    if (std::strcmp(operation, "rainbow-stop") == 0) {
        stop_rainbow();

        send_reply(client_fd,
            "RAINBOW_STOP_OK\\n");

        return;
    }

    if (std::strcmp(operation, "blue-white-stop") == 0) {
        stop_blue_white();

        send_reply(client_fd,
            "BLUE_WHITE_STOP_OK\\n");

        return;
    }
'''

if old not in text:
    raise SystemExit("rainbow-stop block not found.")

text = text.replace(old, new, 1)

backup = path.with_name(
    "ornata-helper.cpp-before-blue-white"
)
backup.write_text(path.read_text())

path.write_text(text)

print("Added Blue-White helper support.")
print(f"Backup: {backup}")
