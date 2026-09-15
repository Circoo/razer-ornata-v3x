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

themes/generated-themes.cpp: themes/themes.txt themes/generate-themes.py
	cd themes && python3 generate-themes.py

test-theme: themes/test-theme

themes/test-theme: $(THEME_OBJECTS)
	$(CXX) $(CXXFLAGS) $(THEME_OBJECTS) -o themes/test-theme

clean:
	rm -f $(THEME_OBJECTS) themes/test-theme
