from pathlib import Path

path = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
text = path.read_text()

marker = '''    if (std::strcmp(operation, "brightness") == 0) {
'''

block = '''    if (std::strcmp(operation, "ocean") == 0) {
        char* speed =
            strtok_r(nullptr, " \\t\\r\\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing ocean speed\\n");
            return;
        }

        if (start_ocean(speed))
            send_reply(client_fd,
                "OCEAN_OK\\n");
        else
            send_reply(client_fd,
                "ERROR ocean failed\\n");

        return;
    }

    if (std::strcmp(operation, "ocean-stop") == 0) {
        stop_ocean();

        send_reply(client_fd,
            "OCEAN_STOP_OK\\n");

        return;
    }

'''

if marker not in text:
    raise SystemExit("Insertion marker not found; no changes made.")

if 'std::strcmp(operation, "ocean")' in text:
    raise SystemExit("Ocean command handlers already exist; no changes made.")

path.write_text(text.replace(marker, block + marker, 1))
print("Ocean command handlers added.")
