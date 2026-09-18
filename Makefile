CXX = c++
CXXFLAGS = -std=c++17 -Wall -Wextra -Ithemes

THEME_SOURCES = \
	themes/engine.cpp \
	themes/device.cpp \
	themes/generated-themes.cpp \
	themes/cyberpunk.cpp \
	themes/neon.cpp \
	themes/fire.cpp \
	themes/aurora.cpp \
	themes/ocean.cpp \
	themes/rainbow.cpp \
	themes/test-theme.cpp

THEME_OBJECTS = $(THEME_SOURCES:.cpp=.o)

HELPER_SOURCES = \
	ornata-helper.cpp \
	helper/device.cpp \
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
	themes/sunset.cpp \
	themes/forest.cpp \
	themes/ice.cpp

HELPER_OBJECTS = $(HELPER_SOURCES:.cpp=.o)

themes/generated-themes.cpp: themes/themes.txt themes/generate-themes.py
	cd themes && python3 generate-themes.py

ornata-helper: $(HELPER_OBJECTS)
	$(CXX) $(CXXFLAGS) $(HELPER_OBJECTS) -o ornata-helper

test-theme: themes/test-theme

themes/test-theme: $(THEME_OBJECTS)
	$(CXX) $(CXXFLAGS) $(THEME_OBJECTS) -o themes/test-theme

clean:
	rm -f $(THEME_OBJECTS) $(HELPER_OBJECTS) themes/test-theme ornata-helper
