#include "theme.h"

#include <cstdio>
#include <cstring>
#include <strings.h>

extern const Theme cyberpunk_theme;
extern const Theme neon_theme;
extern const Theme fire_theme;
extern const Theme aurora_theme;
extern const Theme ocean_theme;
extern const Theme rainbow_theme;
extern const Theme blue_white_theme;
extern const Theme neon_theme;
extern const Theme purple_magenta_theme;
extern const Theme sunset_theme;
extern const Theme forest_theme;
extern const Theme ice_theme;

static const Theme* themes[] = {
    &cyberpunk_theme,
    &neon_theme,
    &fire_theme,
    &aurora_theme,
    &ocean_theme,
    &rainbow_theme,
    &blue_white_theme,
    &neon_theme,
    &purple_magenta_theme,
    &sunset_theme,
    &forest_theme,
    &ice_theme,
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
