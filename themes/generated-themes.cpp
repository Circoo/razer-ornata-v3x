#include "theme.h"

#include <cstdio>
#include <cstring>
#include <strings.h>

extern const Theme aurora_theme;
extern const Theme blue_white_theme;
extern const Theme cyberpunk_theme;
extern const Theme fire_theme;
extern const Theme forest_theme;
extern const Theme ice_theme;
extern const Theme neon_theme;
extern const Theme ocean_theme;
extern const Theme purple_magenta_theme;
extern const Theme prism_theme;
extern const Theme rainbow_theme;
extern const Theme sunset_theme;
extern const Theme lava_theme;
extern const Theme midnight_theme;
extern const Theme deep_sea_theme;
extern const Theme electric_theme;
extern const Theme emerald_theme;
extern const Theme galaxy_theme;
extern const Theme golden_theme;
extern const Theme rose_theme;
extern const Theme violet_theme;

static const Theme* themes[] = {
    &aurora_theme,
    &blue_white_theme,
    &cyberpunk_theme,
    &fire_theme,
    &forest_theme,
    &ice_theme,
    &neon_theme,
    &ocean_theme,
    &purple_magenta_theme,
    &prism_theme,
    &rainbow_theme,
    &sunset_theme,
    &lava_theme,
    &midnight_theme,
    &deep_sea_theme,
    &electric_theme,
    &emerald_theme,
    &galaxy_theme,
    &golden_theme,
    &rose_theme,
    &violet_theme,
};

const Theme* find_theme(const char* name)
{
    for (const auto* theme : themes) {
        if (strcasecmp(name, theme->name) == 0)
            return theme;
    }

    return nullptr;
}

void list_themes()
{
    for (const auto* theme : themes)
        std::printf(" %s", theme->name);

    std::printf("\n");
}
