#include <stdio.h>
#include <string.h>

#include <X11/Xlib.h>
#include <X11/keysym.h>
#include <X11/extensions/XTest.h>

static int toggle_key(Display *display, KeySym keysym)
{
    KeyCode keycode = XKeysymToKeycode(display, keysym);

    if (keycode == 0) {
        fprintf(stderr, "Could not find keycode for keysym 0x%lx\n",
                (unsigned long)keysym);
        return 1;
    }

    XTestFakeKeyEvent(display, keycode, True, CurrentTime);
    XTestFakeKeyEvent(display, keycode, False, CurrentTime);
    XFlush(display);

    return 0;
}

int main(int argc, char **argv)
{
    Display *display;
    KeySym keysym;

    if (argc != 2) {
        fprintf(stderr, "Usage: %s num|caps\n", argv[0]);
        return 1;
    }

    if (strcmp(argv[1], "num") == 0) {
        keysym = XK_Num_Lock;
    } else if (strcmp(argv[1], "caps") == 0) {
        keysym = XK_Caps_Lock;
    } else {
        fprintf(stderr, "Unknown lock: %s\n", argv[1]);
        return 1;
    }

    display = XOpenDisplay(NULL);

    if (!display) {
        fprintf(stderr, "Could not open X display\n");
        return 1;
    }

    int result = toggle_key(display, keysym);

    XCloseDisplay(display);
    return result;
}
