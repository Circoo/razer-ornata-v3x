from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

marker = '''    if (std::strcmp(operation, "aurora-stop") == 0) {
        stop_aurora();

        send_reply(client_fd,
            "AURORA_STOP_OK\\n");

        return;
    }
'''

if marker not in text:
    raise SystemExit("Aurora command section not found")

addition = marker + '''
    if (std::strcmp(operation, "fire") == 0) {
        char* speed =
            strtok_r(nullptr, " \\t\\r\\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing fire speed\\n");
            return;
        }

        if (start_fire(speed))
            send_reply(client_fd,
                "FIRE_OK\\n");
        else
            send_reply(client_fd,
                "ERROR fire failed\\n");

        return;
    }

    if (std::strcmp(operation, "fire-stop") == 0) {
        stop_fire();

        send_reply(client_fd,
            "FIRE_STOP_OK\\n");

        return;
    }
'''

text = text.replace(marker, addition, 1)

path.write_text(text)

print("Fire helper commands added.")
