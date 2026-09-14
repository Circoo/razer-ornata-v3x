from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-custom-blue-white.cpp"

source = r'''#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <thread>

#include <sys/types.h>
#include <sys/ioctl.h>
#include <fcntl.h>
#include <unistd.h>

#include <libusb.h>

static constexpr const char* DEVICE = "/dev/ugen1.4";

struct Color {
    int r;
    int g;
    int b;
};

static Color blue_white(double phase)
{
    double wave = (std::sin(phase) + 1.0) / 2.0;

    Color c;
    c.r = static_cast<int>(255.0 * wave);
    c.g = static_cast<int>(255.0 * wave);
    c.b = 255;

    return c;
}

static void usage(const char* program)
{
    std::printf(
        "Usage: %s [very-slow|slow|normal|fast|very-fast]\\n",
        program
    );
}

int main(int argc, char** argv)
{
    const char* speed = "normal";
    int delay_us = 100000;

    if (argc > 1)
        speed = argv[1];

    if (std::strcmp(speed, "very-slow") == 0)
        delay_us = 150000;
    else if (std::strcmp(speed, "slow") == 0)
        delay_us = 120000;
    else if (std::strcmp(speed, "normal") == 0)
        delay_us = 100000;
    else if (std::strcmp(speed, "fast") == 0)
        delay_us = 75000;
    else if (std::strcmp(speed, "very-fast") == 0)
        delay_us = 60000;
    else {
        usage(argv[0]);
        return 1;
    }

    std::printf(
        "Razer Ornata V3 X custom blue-white test\\n"
        "-----------------------------------------\\n"
        "Device: %s\\n"
        "Speed: %s\\n"
        "Delay: %d ms/frame\\n"
        "Press Ctrl-C to stop.\\n"
        "\\n",
        DEVICE,
        speed,
        delay_us / 1000
    );

    /*
     * This program will use the same frame-writing implementation
     * as the existing custom rainbow program.
     *
     * The animation logic is defined here first; the device-writing
     * section will be copied from the known-good rainbow implementation.
     */

    double phase = 0.0;
    const double phase_step = 0.12;

    while (true) {
        Color c = blue_white(phase);

        /*
         * Placeholder while the device-writing code is copied from
         * ornata-custom-rainbow.cpp.
         */
        (void)c;

        phase += phase_step;

        if (phase >= 2.0 * M_PI)
            phase -= 2.0 * M_PI;

        std::this_thread::sleep_for(
            std::chrono::microseconds(delay_us)
        );
    }

    return 0;
}
'''

path.write_text(source)

print(f"Created: {path}")
