# Send commands while a background thread displays server updates

import argparse

from gridworld.networking.display import display_message
from gridworld.networking.network import GameClient
from gridworld.networking.world_commands import build_world_request


def read_arguments(argv=None):
    # Read and check the server address and player name
    parser = argparse.ArgumentParser(description="Connect to a Gridworld server")
    parser.add_argument("--host", default="127.0.0.1", help="Server address")
    parser.add_argument("--port", type=int, default=5000, help="Server TCP port")
    parser.add_argument("--name", default="Player", help="Your player name")
    arguments = parser.parse_args(argv)

    if arguments.port < 1:
        parser.error("The port must be between 1 and 65535.")

    if arguments.port > 65535:
        parser.error("The port must be between 1 and 65535.")

    arguments.name = arguments.name.strip()

    if arguments.name == "":
        parser.error("The player name cannot be empty.")

    return arguments


def build_request(command):
    # Keep the original spelling for map names and use lowercase for controls.
    command = command.strip()
    action = command.lower()

    if action in ("w", "a", "s", "d"):
        return {"type": "move", "direction": action}

    if action in ("h", "hint"):
        return {"type": "hint"}

    words = action.split()
    if words and words[0] in ("h", "hint"):
        if len(words) != 3:
            raise ValueError("Use hint ROW COL with zero-based coordinates.")
        try:
            row, column = map(int, words[1:])
        except ValueError:
            raise ValueError("Row and column must be integers.") from None
        return {"type": "hint", "treasure": [row, column]}

    if action in ("u", "undo"):
        return {"type": "undo"}

    if action == "state":
        return {"type": "get_state"}

    if action in ("q", "quit"):
        return {"type": "quit"}

    return build_world_request(command)


def show_help():
    print("W/A/S/D: move | H: goal hint | hint ROW COL: treasure hint (zero-based)")
    print("U/undo: undo latest move | state: refresh | help: controls | Q: quit")
    print("maps | check MAP_NAME | select MAP_NAME | select-generated JOB_ID")
    print("generate [ROWS COLUMNS [SEED [TREASURES]]]")


def read_command():
    # Read a command or return q when input ends
    try:
        command = input("Command: ")
    except (EOFError, KeyboardInterrupt):
        return "q"

    command = command.strip()
    return command


def command_loop(client):
    # Read player commands until the client stops
    show_help()

    while not client.receiving_stopped.is_set():
        command = read_command()

        # Stop if the server disconnected while waiting for input
        if client.receiving_stopped.is_set():
            return

        if command.lower() == "help":
            show_help()
            continue

        try:
            request = build_request(command)
        except ValueError as error:
            print(error)
            continue

        if request["type"] == "quit":
            client.quit_game()
            print("Disconnected.")
            return

        # Let the receiver thread display server replies
        client.send_message(request)


def show_connection_error(error):
    # Show the error and ask the player to press Enter
    print(f"\nConnection error: {error}")
    print("Press Enter to leave the client.")

# AI assistance: connection and cleanup. See AI-USAGE.md for details
def main(argv=None):
    # Connect and join then run commands and close the connection
    arguments = read_arguments(argv)
    client = GameClient(arguments.host, arguments.port)

    try:
        print(f"Connecting to {arguments.host}:{arguments.port}...")
        client.connect()

        join_request = {"type": "join", "name": arguments.name}
        response = client.request(join_request)
        display_message(response)

        if response["type"] == "error":
            return 1
        # AI assistance: receiver startup. See AI-USAGE.md
        client.start_receiving(display_message, show_connection_error)
        command_loop(client)

        if client.receive_error is not None:
            return 1

    except KeyboardInterrupt:
        print("\nClient stopped.")
    except OSError as error:
        print(f"Connection error: {error}")
        return 1
    except ValueError as error:
        print(f"Connection error: {error}")
        return 1
    finally:
        # Always close the connection even when an error occurs
        client.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
