#include "palette.h"

#include "../helper/device.h"

#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <signal.h>
#include <unistd.h>
#include <sys/wait.h>
#include <string>

static pid_t palette_pid = -1;

static unsigned int speed_delay(const char* speed)
{
    if (std::strcmp(speed, "very-slow") == 0)
        return 150000;

    if (std::strcmp(speed, "slow") == 0)
        return 120000;

    if (std::strcmp(speed, "normal") == 0)
        return 100000;

    if (std::strcmp(speed, "fast") == 0)
        return 75000;

    if (std::strcmp(speed, "very-fast") == 0)
        return 60000;

    return 0;
}

bool run_palette(
    const PaletteColor* colors,
    unsigned int count,
    const char* speed)
{
    if (colors == nullptr ||
        count < 1 ||
        count > 5)
        return false;

    unsigned int delay = speed_delay(speed);

    if (delay == 0)
        return false;

    if (!set_custom_mode())
        return false;

    if (count == 1) {
        for (;;) {
            if (!set_custom_frame(
                    colors[0].r,
                    colors[0].g,
                    colors[0].b))
                return false;

            usleep(delay);
        }
    }

    for (;;) {
        for (unsigned int segment = 0;
             segment < count;
             ++segment) {

            unsigned int next =
                (segment + 1) % count;

            for (unsigned int step = 0;
                 step <= 50;
                 ++step) {

                double t =
                    static_cast<double>(step) / 50.0;

                uint8_t r = static_cast<uint8_t>(
                    colors[segment].r +
                    (colors[next].r -
                     colors[segment].r) * t);

                uint8_t g = static_cast<uint8_t>(
                    colors[segment].g +
                    (colors[next].g -
                     colors[segment].g) * t);

                uint8_t b = static_cast<uint8_t>(
                    colors[segment].b +
                    (colors[next].b -
                     colors[segment].b) * t);

                if (!set_custom_frame(r, g, b))
                    return false;

                usleep(delay);
            }
        }
    }
}

bool start_palette(
    const PaletteColor* colors,
    unsigned int count,
    const char* speed)
{
    stop_palette();

    if (colors == nullptr ||
        count < 1 ||
        count > 5)
        return false;

    if (speed_delay(speed) == 0)
        return false;

    pid_t pid = fork();

    if (pid < 0)
        return false;

    if (pid == 0) {
        if (run_palette(colors, count, speed))
            _exit(0);

        _exit(1);
    }

    palette_pid = pid;

    return true;
}

void stop_palette()
{
    if (palette_pid <= 0)
        return;

    kill(palette_pid, SIGTERM);
    waitpid(palette_pid, nullptr, 0);

    palette_pid = -1;
}
