#include "theme.h"

static const unsigned char colors[][3] = {
    { 20,   0,  50 },
    {100,   0, 220 },
    {220,   0, 180 },
    {255,  20, 120 },
    {  0, 220, 255 },
    {  0,  80, 255 },
    {100,   0, 220 },
    { 20,   0,  50 }
};

extern const Theme cyberpunk_theme = {
    "Cyberpunk",
    colors,
    8,
    nullptr
};
