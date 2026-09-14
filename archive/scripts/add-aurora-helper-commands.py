from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

marker = '''    if (std::strcmp(operation, "brightness") == 0) {
'''

block = '''    if (std::strcmp(operation, "aurora") == 0) {
        char* speed =
            strtok_r(nullptr, " \\t\\r\\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing aurora speed\\n");
            return;
        }

        if (start_aurora(speed))
            send_reply(client_fd,
                "AURORA_OK\\n");
        else
            send_reply(client_fd,
                "ERROR aurora failed\\n");

        return;
    }

    if (std::strcmp(operation, "aurora-stop") == 0) {
        stop_aurora();

        send_reply(client_fd,
            "AURORA_STOP_OK\\n");

        return;
    }

'''

if marker not in text:
    raise SystemExit("Insertion marker not found.")

if 'std::strcmp(operation, "aurora")' in text:
    raise SystemExit("Aurora command handlers already exist.")

path.write_text(text.replace(marker, block + marker, 1))
print("Aurora command handlers added.")
