from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"

text = path.read_text()

replacements = {
    '" \\\\t\\\\r\\\\n"': '" \\t\\r\\n"',
    '"ERROR missing rainbow speed\\\\n"': '"ERROR missing rainbow speed\\n"',
    '"RAINBOW_OK\\\\n"': '"RAINBOW_OK\\n"',
    '"ERROR rainbow failed\\\\n"': '"ERROR rainbow failed\\n"',
    '"RAINBOW_STOP_OK\\\\n"': '"RAINBOW_STOP_OK\\n"',
}

changed = 0

for old, new in replacements.items():
    count = text.count(old)
    if count:
        text = text.replace(old, new)
        changed += count

if changed == 0:
    raise SystemExit("No matching Rainbow strings found; no changes made.")

backup = path.with_name(
    "ornata-helper.cpp-before-rainbow-escape-fix"
)
backup.write_text(path.read_text())

path.write_text(text)

print(f"Fixed {changed} Rainbow string occurrence(s).")
print(f"Backup: {backup}")
