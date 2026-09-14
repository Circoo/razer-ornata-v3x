from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

# 1. Add program constant
marker = '''static constexpr const char* FIRE_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-fire";

'''

insert = '''static constexpr const char* PURPLE_MAGENTA_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-purple-magenta";

'''

if "PURPLE_MAGENTA_PROGRAM" not in text:
    if marker not in text:
        raise SystemExit("FIRE_PROGRAM marker not found")
    text = text.replace(marker, marker + insert, 1)

# 2. Add PID
marker = '''static pid_t fire_pid = -1;
'''

insert = '''static pid_t purple_magenta_pid = -1;
'''

if "purple_magenta_pid" not in text:
    if marker not in text:
        raise SystemExit("fire_pid marker not found")
    text = text.replace(marker, marker + insert, 1)

# 3. Add forward declaration
marker = '''static void stop_fire();
'''

insert = '''static void stop_purple_magenta();
'''

if "static void stop_purple_magenta();" not in text:
    if marker not in text:
        raise SystemExit("stop_fire declaration not found")
    text = text.replace(marker, marker + insert, 1)

# 4. Add stop function and start function after start_fire()
start_marker = '''static bool start_fire(const char* speed)
'''

start = text.find(start_marker)

if start == -1:
    raise SystemExit("start_fire not found")

next_function = text.find(
    '''static bool start_aurora(const char* speed)
''',
    start
)

if next_function == -1:
    raise SystemExit("start_aurora not found")

purple_block = '''static void stop_purple_magenta()
{
    if (purple_magenta_pid <= 0)
        return;

    if (kill(purple_magenta_pid, SIGTERM) == 0) {
        waitpid(purple_magenta_pid, nullptr, 0);
    }

    purple_magenta_pid = -1;
}

static bool start_purple_magenta(const char* speed)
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

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        execl(
            PURPLE_MAGENTA_PROGRAM,
            PURPLE_MAGENTA_PROGRAM,
            speed_arg,
            static_cast<char*>(nullptr)
        );

        _exit(127);
    }

    purple_magenta_pid = pid;

    return true;
}

'''

if "static bool start_purple_magenta" not in text:
    text = text[:next_function] + purple_block + text[next_function:]

# 5. Make every existing theme stop Purple-Magenta
functions = [
    "start_blue_white",
    "start_ocean",
    "start_fire",
    "start_aurora",
    "start_rainbow",
]

for function in functions:
    marker = f'''static bool {function}(const char* speed)
'''
    start = text.find(marker)

    if start == -1:
        raise SystemExit(f"{function} not found")

    fork_pos = text.find(
        "    pid_t pid = fork();",
        start
    )

    if fork_pos == -1:
        raise SystemExit(f"fork section not found in {function}")

    block = text[start:fork_pos]

    if "    stop_purple_magenta();" not in block:
        text = (
            text[:fork_pos]
            + "    stop_purple_magenta();\n\n"
            + text[fork_pos:]
        )

# 6. Add command handlers before brightness
brightness_marker = '''    if (std::strcmp(operation, "brightness") == 0) {
'''

if "std::strcmp(operation, \"purple-magenta\")" not in text:
    if brightness_marker not in text:
        raise SystemExit("brightness command marker not found")

    command_block = '''    if (std::strcmp(operation, "purple-magenta") == 0) {
        char* speed =
            strtok_r(nullptr, " \\t\\r\\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing purple-magenta speed\\n");
            return;
        }

        if (start_purple_magenta(speed))
            send_reply(client_fd,
                "PURPLE_MAGENTA_OK\\n");
        else
            send_reply(client_fd,
                "ERROR purple-magenta failed\\n");

        return;
    }

    if (std::strcmp(operation, "purple-magenta-stop") == 0) {
        stop_purple_magenta();

        send_reply(client_fd,
            "PURPLE_MAGENTA_STOP_OK\\n");

        return;
    }

'''

    text = text.replace(
        brightness_marker,
        command_block + brightness_marker,
        1
    )

path.write_text(text)

print("Purple-Magenta helper integration added.")
