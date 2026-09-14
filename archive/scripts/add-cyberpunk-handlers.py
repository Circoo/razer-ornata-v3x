from pathlib import Path

p = Path.home() / "src/razer-ornata-v3x/ornata-helper.cpp"
s = p.read_text()

old = r'''    if (std::strcmp(operation, "sunset") == 0) {
'''

new = r'''    if (std::strcmp(operation, "cyberpunk") == 0) {
        char* speed =
            strtok_r(nullptr, " \t\r\n", &saveptr);

        if (speed == nullptr) {
            send_reply(client_fd,
                "ERROR missing cyberpunk speed\n");
            return;
        }

        if (start_cyberpunk(speed))
            send_reply(client_fd,
                "CYBERPUNK_OK\n");
        else
            send_reply(client_fd,
                "ERROR cyberpunk failed\n");

        return;
    }

    if (std::strcmp(operation, "cyberpunk-stop") == 0) {
        stop_cyberpunk();

        send_reply(client_fd,
            "CYBERPUNK_STOP_OK\n");

        return;
    }

    if (std::strcmp(operation, "sunset") == 0) {
'''

assert old in s, "Sunset handler not found"

p.write_text(s.replace(old, new, 1))

print("Cyberpunk command handlers added.")
