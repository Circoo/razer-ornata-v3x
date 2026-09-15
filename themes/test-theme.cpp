#include "engine.h"

#include <cstdio>
#include <cstring>

const Theme* find_theme(const char* name);
void list_themes();

int main(int argc, char* argv[])
{
    if (argc < 2) {
        std::fprintf(
        stderr,
        "Usage: %s <theme> [speed]\n"
        "Themes:",
        argv[0]);

    list_themes();

    std::fprintf(
        stderr,
        "Speeds: very-slow, slow, normal, fast, very-fast\n");

        return 1;
    }

    const char* speed =
        argc > 2 ? argv[2] : "normal";

    const Theme* theme =
        find_theme(argv[1]);

    if (!theme) {
        std::fprintf(
            stderr,
            "Unknown theme: %s\n",
            argv[1]);

        return 1;
    }

    return run_theme(*theme, speed) ? 0 : 1;
}
