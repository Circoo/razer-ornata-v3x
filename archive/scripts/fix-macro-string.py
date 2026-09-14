from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-gui.py"

text = path.read_text()

old = '''    tk.Label(
        macros_frame,
        text="The macro controls will be added here
"
             "once the native USB protocol is understood.",
        justify="center"
    ).pack(
'''

new = '''    tk.Label(
        macros_frame,
        text="The macro controls will be added here\\\\n"
             "once the native USB protocol is understood.",
        justify="center"
    ).pack(
'''

if old not in text:
    raise SystemExit("ERROR: Could not find the broken macro label block.")

path.write_text(text.replace(old, new, 1))

print("Fixed macro window string.")
