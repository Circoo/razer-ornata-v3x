from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/themes/themes.txt"

themes = {
    line.strip().lower()
    for line in path.read_text(encoding="utf-8").splitlines()
    if line.strip()
}

path.write_text(
    "\n".join(sorted(themes)) + "\n",
    encoding="utf-8"
)
