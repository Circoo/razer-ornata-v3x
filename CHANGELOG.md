# Changelog

All notable releases for the Ornata V3 X native control suite.

## Unreleased
- Eliminated Windows GUI startup flicker, early icon-load blink in the upper-left corner, and delayed scale jump.
- Updated uild-windows.bat to auto-detect a supported LLVM-MinGW (MartinStorsjo.LLVM-MinGW.UCRT) compiler and prompt to install it via winget when missing.

## v1.3.0
- Added unified UI facade and centralized section tooltips across all windows.
- Added flash-free window raising on launch, scaling, and single-instance activation.
- Improved Color Manager with custom preset add/remove, exact-hex auto-fill, and built-in protection.
- Added signal responsiveness engine with 33-entry hue LUT and key-release recovery.
- Extracted modular Win32 Fn hotkey and LED state machine (`win32/win32_fn_hotkeys.cpp`).
- Fixed 360-degree hue wrap in procedural Rainbow, Tray on Exit behavior, and `--minimized` startup forwarding.
- Added stuck-key release guard after macro playback and auto-stop for active recordings when Fn hotkeys turn off.

## v1.2.0
- Added real-time Audio Reactive lighting with 4 modes across Windows Core Audio and FreeBSD PulseAudio.
- Added 5-step GUI scaling, Lock GUI persistence, and 3-window left/right docking.
- Added opt-in Fn hotkeys, Windows Startup tray shortcut, and Tray on Exit controls.

## v1.1.0
- Added Fn + F9 and GUI macro recorder, JSON profiles, step editor, and native key injection.

## v1.0.0
- Added native USB HID control, 21 custom themes, palettes, WoW combat themes, Typing, and Morse effects.
