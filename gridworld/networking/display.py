# Show the board and player details from the server

from gridworld.player import Player
from gridworld.world import World


def validate_player(player_data, world, used_ids):
    # Check the player details before using them
    # Reuse the existing checks for position and score fields
    player = Player()
    player.load_data(player_data)

    player_id = player_data.get("id")

    if type(player_id) is not int:
        raise ValueError("Player ID must be an integer.")

    if player_id < 1:
        raise ValueError("Player ID must be positive.")

    if player_id in used_ids:
        raise ValueError("Player ID is already used.")

    name = player_data.get("name")

    if not isinstance(name, str):
        raise ValueError("Player name must be text.")

    if name.strip() == "":
        raise ValueError("Player name cannot be empty.")

    if type(player.score) is not int:
        raise ValueError("Player score must be an integer.")

    if not world.is_valid_position(player.position):
        raise ValueError("Player position must be on an open board cell.")

    used_ids.add(player_id)


def display_state(message):
    # Check the state then place player markers and print the board
    # Check the world data before creating a board
    world_data = message.get("world")

    if not isinstance(world_data, dict):
        raise ValueError("A state message needs world data.")

    if "grid" not in world_data:
        raise ValueError("World data needs a grid.")

    if "start_position" not in world_data:
        raise ValueError("World data needs a starting position.")

    world = World()
    world.setup(world_data["grid"], world_data["start_position"])

    players = message.get("players")

    if not isinstance(players, list):
        raise ValueError("A state message needs a players list.")

    finished = message.get("finished", False)

    if type(finished) is not bool:
        raise ValueError("The finished field must be true or false.")

    # Validate every player before printing anything or placing markers
    used_ids = set()

    for player in players:
        validate_player(player, world, used_ids)

    # Draw markers on the copied grid to keep the server data unchanged
    board = world.grid
    occupied_positions = set()

    for player in players:
        row, column = player["position"]
        position = (row, column)
        player_marker = "P" + str(player["id"])

        if position in occupied_positions:
            board[row][column] = "*"
        else:
            board[row][column] = player_marker

        occupied_positions.add(position)

    # Print the board before printing player details
    print("\nGRIDWORLD ARENA")

    for row in board:
        display_row = []

        for tile in row:
            display_row.append(tile.rjust(2))

        print(" ".join(display_row))

    print("# = wall | T = treasure | G = goal | * = shared player position")

    for player in players:
        player_id = player["id"]
        name = player["name"]
        score = player["score"]
        position = player["position"]
        print(f"P{player_id} {name}: score {score}, position {position}")

    if finished:
        print("The match has finished.")


def display_message(message):
    # Show the board or text sent by the server
    message_type = message["type"]

    if message_type not in ("state", "info", "hint", "error"):
        raise ValueError(f"Unknown server message type: {message_type}")

    text = message.get("message", "")

    if not isinstance(text, str):
        raise ValueError("The server message text must be a string.")

    if message_type == "state":
        display_state(message)

    if message_type == "error":
        print("Server error: " + text)
    elif text:
        print(text)
