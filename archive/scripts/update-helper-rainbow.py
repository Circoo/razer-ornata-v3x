from pathlib import Path
import shutil

base = Path.home() / "src" / "razer-ornata-v3x"
path = base / "ornata-helper.cpp"
archive = base / "archive"

text = path.read_text()

archive.mkdir(
    parents=True,
    exist_ok=True
)

backup = archive / "ornata-helper-before-rainbow-process.cpp"

shutil.copy2(
    path,
    backup
)

old_includes = '''#include <unistd.h>
'''

new_includes = '''#include <unistd.h>
#include <signal.h>
'''

if old_includes not in text:
    raise SystemExit(
        "ERROR: Could not find the expected include block."
    )

text = text.replace(
    old_includes,
    new_includes,
    1
)

old_constant = '''static constexpr const char* CONTROL_DEVICE =
    "/dev/ugen1.4";

'''

new_constant = '''static constexpr const char* CONTROL_DEVICE =
    "/dev/ugen1.4";

static constexpr const char* RAINBOW_PROGRAM =
    "/home/niclas/src/razer-ornata-v3x/ornata-custom-rainbow";

static pid_t rainbow_pid = -1;

'''

if old_constant not in text:
    raise SystemExit(
        "ERROR: Could not find the expected device constants."
    )

text = text.replace(
    old_constant,
    new_constant,
    1
)

marker = '''// ============================================================
// Socket / command utilities
// ============================================================

'''

process_code = '''// ============================================================
// Custom Rainbow process
// ============================================================

static void stop_rainbow()
{
    if (rainbow_pid <= 0)
        return;

    if (kill(rainbow_pid, SIGTERM) == 0) {
        waitpid(rainbow_pid, nullptr, 0);
    }

    rainbow_pid = -1;
}

static bool start_rainbow(const char* speed)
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


// ============================================================
// Socket / command utilities
// ============================================================

'''

if marker not in text:
    raise SystemExit(
        "ERROR: Could not find the socket utilities marker."
    )

text = text.replace(
    marker,
    process_code,
    1
)

old_command_marker = '''    if (std::strcmp(operation, "brightness") == 0) {
'''

new_command_block = '''    if (std::strcmp(operation, "rainbow") == 0) {
        char* speed =
            strtok_r(nullptr, " \\\\t\\\\r\\\\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing rainbow speed\\\\n");
            return;
        }

        if (start_rainbow(speed))
            send_reply(client_fd,
                "RAINBOW_OK\\\\n");
        else
            send_reply(client_fd,
                "ERROR rainbow failed\\\\n");

        return;
    }

    if (std::strcmp(operation, "rainbow-stop") == 0) {
        stop_rainbow();

        send_reply(client_fd,
            "RAINBOW_STOP_OK\\\\n");

        return;
    }


    if (std::strcmp(operation, "brightness") == 0) {
'''

if old_command_marker not in text:
    raise SystemExit(
        "ERROR: Could not find the brightness command marker."
    )

text = text.replace(
    old_command_marker,
    new_command_block,
    1
)

text = text.replace(
    "#include <signal.h>\\n",
    "#include <signal.h>\\n#include <sys/wait.h>\\n",
    1
)

path.write_text(text)

print(f"Updated: {path}")
print(f"Backup:  {backup}")
