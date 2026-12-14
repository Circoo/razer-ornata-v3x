CXX = c++
CXXFLAGS = -std=c++17 -Wall -Wextra -Ithemes -I../razer-common
LDLIBS = -pthread
.PHONY: all ornata-helper test-theme
all: ornata-helper test-theme

THEME_SOURCES = \
    ../razer-common/usb.cpp \
    themes/engine.cpp \
    themes/device.cpp \
    themes/generated-themes.cpp \
    themes/aurora.cpp \
    themes/blue-white.cpp \
    themes/cyberpunk.cpp \
    themes/deep-sea.cpp \
    themes/electric.cpp \
    themes/emerald.cpp \
    themes/fire.cpp \
    themes/forest.cpp \
    themes/galaxy.cpp \
    themes/golden.cpp \
    themes/ice.cpp \
    themes/lava.cpp \
    themes/midnight.cpp \
    themes/neon.cpp \
    themes/ocean.cpp \
    themes/prism.cpp \
    themes/purple-magenta.cpp \
    themes/rainbow.cpp \
    themes/rose.cpp \
    themes/sunset.cpp \
    themes/violet.cpp \
    themes/test-theme.cpp

THEME_OBJECTS = $(THEME_SOURCES:.cpp=.o)

HELPER_SOURCES = \
	ornata-helper.cpp \
	../razer-common/evdev.cpp \
	../razer-common/usb.cpp \
	../razer-common/razer_report.cpp \
	helper/device.cpp \
	helper/macro.cpp \
	themes/lifecycle.cpp \
	themes/engine.cpp \
	themes/palette.cpp \
	themes/wow-combat.cpp \
	themes/device.cpp \
	themes/generated-themes.cpp \
	themes/cyberpunk.cpp \
	themes/neon.cpp \
	themes/fire.cpp \
	themes/aurora.cpp \
	themes/ocean.cpp \
	themes/rainbow.cpp \
	themes/blue-white.cpp \
	themes/purple-magenta.cpp \
	themes/prism.cpp \
	themes/sunset.cpp \
	themes/forest.cpp \
	themes/golden.cpp \
	themes/lava.cpp \
	themes/midnight.cpp \
	themes/deep-sea.cpp \
	themes/electric.cpp \
	themes/emerald.cpp \
	themes/galaxy.cpp \
	themes/rose.cpp \
	themes/violet.cpp \
	themes/ice.cpp

HELPER_OBJECTS = $(HELPER_SOURCES:.cpp=.o)

themes/generated-themes.cpp: themes/generate-themes.py
	cd themes && python3 generate-themes.py

ornata-helper: $(HELPER_OBJECTS)
	$(CXX) $(CXXFLAGS) $(HELPER_OBJECTS) -o ornata-helper $(LDLIBS)

test-theme: themes/test-theme

themes/test-theme: $(THEME_OBJECTS)
	$(CXX) $(CXXFLAGS) $(THEME_OBJECTS) -o themes/test-theme

clean:
	rm -f $(THEME_OBJECTS) $(HELPER_OBJECTS) themes/test-theme ornata-helper
