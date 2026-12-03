# Start Gridworld Arena from the project directory

import sys

from gridworld.cli import main as play_single_player
from gridworld.networking.client import main as join_multiplayer
from gridworld.networking.server import main as host_multiplayer


def read_setting(prompt, default):
    # Pressing Enter keeps the value shown in the prompt
    value = input(prompt).strip()

    if value == "":
        return default

    return value


def read_port():
    # Check the port before starting the server or client
    while True:
        value = read_setting("Port [5000]: ", "5000")

        try:
            port = int(value)
        except ValueError:
            print("The port must be a whole number.")
            continue

        if port < 1:
            print("The port must be between 1 and 65535.")
            continue

        if port > 65535:
            print("The port must be between 1 and 65535.")
            continue

        return str(port)


def start_host():
    address = read_setting("Listen address [0.0.0.0]: ", "0.0.0.0")
    port = read_port()
    map_file = read_setting("Map file [data/maps/default.json]: ", "data/maps/default.json")

    print("Keep this terminal open for the server.")
    print("Join the game from another terminal or computer.")
    host_multiplayer(["--host", address, "--port", port, "--map-file", map_file])
    return 0


def start_client():
    address = read_setting("Server address [127.0.0.1]: ", "127.0.0.1")
    port = read_port()
    name = read_setting("Player name [Player]: ", "Player")

    return join_multiplayer(["--host", address, "--port", port, "--name", name])


def show_menu():
    print("\nGRIDWORLD ARENA")
    print("1 - Single-player")
    print("2 - Host multiplayer server")
    print("3 - Join multiplayer game")
    print("Q - Quit")


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]

    # Keep existing command-line options for single-player
    if argv:
        return play_single_player(argv)

    try:
        while True:
            show_menu()
            choice = input("Choose a mode: ").strip().lower()

            if choice == "1":
                play_single_player([])
                return 0

            if choice == "2":
                return start_host()

            if choice == "3":
                return start_client()

            if choice in ("q", "quit"):
                return 0

            print("Choose 1 to 3 or Q.")

    except (EOFError, KeyboardInterrupt):
        print("\nGame ended.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
