#include "theme.h"

#include <cmath>

static void hsv_to_rgb(
    double h,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double c = 1.0;

    double x =
        1.0 - std::fabs(
            std::fmod(h / 60.0, 2.0) - 1.0);

    double rd = 0;
    double gd = 0;
    double bd = 0;

    if (h < 60) {
        rd = c;
        gd = x;
    } else if (h < 120) {
        rd = x;
        gd = c;
    } else if (h < 180) {
        gd = c;
        bd = x;
    } else if (h < 240) {
        gd = x;
        bd = c;
    } else if (h < 300) {
        rd = x;
        bd = c;
    } else {
        rd = c;
        bd = x;
    }

    r = static_cast<uint8_t>(rd * 255.0);
    g = static_cast<uint8_t>(gd * 255.0);
    b = static_cast<uint8_t>(bd * 255.0);
}

static void rainbow(
    double phase,
    uint8_t& r,
    uint8_t& g,
    uint8_t& b)
{
    double hue = std::fmod(
        phase * 180.0 / 3.14159265358979323846,
        360.0);
    if (hue < 0.0) {
        hue += 360.0;
    }

    hsv_to_rgb(hue, r, g, b);
}

extern const Theme rainbow_theme = {
    "Rainbow",
    nullptr,
    0,
    rainbow
};
