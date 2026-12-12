#!/usr/bin/env python3

from pathlib import Path

OUTPUT_FILE = Path("generated-themes.cpp")

THEMES = [
    "aurora",
    "blue-white",
    "cyberpunk",
    "fire",
    "forest",
    "ice",
    "neon",
    "ocean",
    "purple-magenta",
    "prism",
    "rainbow",
    "sunset",
    "lava",
    "midnight",
    "deep-sea",
    "electric",
    "emerald",
    "galaxy",
    "golden",
    "rose",
    "violet",
]

def main():
    symbols = [
        name.lower().replace(" ", "_").replace("-", "_")
        for name in THEMES
    ]

    externs = "\n".join(
        f"extern const Theme {symbol}_theme;"
        for symbol in symbols
    )

    entries = "\n".join(
        f"    &{symbol}_theme,"
        for symbol in symbols
    )

    output = f"""#include "theme.h"

#include <cstdio>
#include <cstring>
#include <strings.h>

{externs}

static const Theme* themes[] = {{
{entries}
}};

const Theme* find_theme(const char* name)
{{
    for (const auto* theme : themes) {{
        if (strcasecmp(name, theme->name) == 0)
            return theme;
    }}

    return nullptr;
}}

void list_themes()
{{
    for (const auto* theme : themes)
        std::printf(" %s", theme->name);

    std::printf("\\n");
}}
"""

    OUTPUT_FILE.write_text(output)


if __name__ == "__main__":
    main()
