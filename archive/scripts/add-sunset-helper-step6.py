from pathlib import Path

path = Path("/home/niclas/src/razer-ornata-v3x/ornata-helper.cpp")

text = path.read_text()

marker = """    if (std::strcmp(operation, "brightness") == 0) {
"""

addition = """    if (std::strcmp(operation, "sunset") == 0) {
        char* speed =
            strtok_r(nullptr, " \\t\\r\\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing sunset speed\\n");
            return;
        }

        if (start_sunset(speed))
            send_reply(client_fd,
                "SUNSET_OK\\n");
        else
            send_reply(client_fd,
                "ERROR sunset failed\\n");

        return;
    }

    if (std::strcmp(operation, "sunset-stop") == 0) {
        stop_sunset();

        send_reply(client_fd,
            "SUNSET_STOP_OK\\n");

        return;
    }

"""

if marker not in text:
    raise SystemExit("Could not find brightness command handler")

if 'std::strcmp(operation, "sunset")' in text:
    raise SystemExit("Sunset command handlers already exist")

text = text.replace(marker, addition + marker, 1)

path.write_text(text)

print("Added sunset and sunset-stop command handlers.")
