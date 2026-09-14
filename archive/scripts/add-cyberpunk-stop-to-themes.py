from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
s = p.read_text()

old = '''    stop_ice();
    stop_neon();

    pid_t pid = fork();
'''

new = '''    stop_ice();
    stop_neon();
    stop_cyberpunk();

    pid_t pid = fork();
'''

count = s.count(old)

assert count >= 10, f"Expected at least 10 theme start blocks, found {count}"

p.write_text(s.replace(old, new))

print(f"Added stop_cyberpunk() to {count} theme start functions.")
