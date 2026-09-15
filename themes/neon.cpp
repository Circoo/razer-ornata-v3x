#include "theme.h"

#include <cmath>

static void neon(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double wave1 =
        (std::sin(phase) + 1.0) / 2.0;

    double wave2 =
        (std::sin(phase + 2.1) + 1.0) / 2.0;

    double wave3 =
        (std::sin(phase + 4.2) + 1.0) / 2.0;

    r = static_cast<uint8_t>(
        70.0 + 185.0 * wave1);

    g = static_cast<uint8_t>(
        60.0 + 195.0 * wave2);

    b = static_cast<uint8_t>(
        80.0 + 175.0 * wave3);
}

extern const Theme neon_theme = {
    "Neon",
    nullptr,
    0,
    neon
};
