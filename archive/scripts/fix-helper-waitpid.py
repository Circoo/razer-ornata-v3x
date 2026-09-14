from pathlib import Path

path = Path.home() / "src" / "razer-ornata-v3x" / "ornata-helper.cpp"

text = path.read_text()

old = "#include <signal.h>\n"

if old not in text:
    raise SystemExit("ERROR: Could not find signal.h include.")

if "#include <sys/wait.h>" in text:
    print("sys/wait.h is already present.")
else:
    text = text.replace(
        old,
        old + "#include <sys/wait.h>\n",
        1
    )
    path.write_text(text)
    print("Added <sys/wait.h>.")
