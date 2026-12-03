import argparse
import json
import socketserver

from gridworld.networking.network import MAX_MESSAGE_BYTES
from gridworld.player import Player
from gridworld.world import World


def encode_message(message):
    # Irfan's client reads one UTF-8 JSON message per line.
    line = (json.dumps(message, separators=(",", ":")) + "\n").encode("utf-8")
    if len(line) > MAX_MESSAGE_BYTES:
        raise ValueError("The board and player list are too large for one state update.")
    return line


class ClientHandler(socketserver.StreamRequestHandler):
    """Read commands from one client and send its replies."""

    def send_frame(self, frame):
        self.request.sendall(frame)

    def send_error(self, text):
        self.send_frame(encode_message({"type": "error", "message": text}))

    def handle(self):
        while True:
            try:
                # TCP can split one message across packets. Read through the newline.
                line = self.rfile.readline(MAX_MESSAGE_BYTES + 1)
                if not line:
                    return  # The client closed its connection.

                if len(line) > MAX_MESSAGE_BYTES or not line.endswith(b"\n"):
                    self.send_error("Each request needs a newline and must fit within 65536 bytes.")
                    return

                try:
                    request = json.loads(line.decode("utf-8"))
                    if not isinstance(request, dict) or not isinstance(request.get("type"), str):
                        raise ValueError("Send a JSON object with a text type field.")

                    if request["type"] == "quit":
                        return

                    self.server.dispatch(self, request)
                except (ValueError, RecursionError) as error:
                    self.send_error(str(error))
            except OSError:
                return  # A dropped connection also goes through finish().

    def finish(self):
        try:
            self.server.leave(self)
        finally:
            super().finish()


class LobbyServer(socketserver.TCPServer):
    allow_reuse_address = True

    def __init__(self, address, world):
        self.world = world
        # Each connection gets its own player record, even if two names match.
        self.players = {}
        self.next_id = 1
        super().__init__(address, ClientHandler)

    def state(self, roster):
        # The earliest player still connected is the host.
        host_id = roster[0]["id"]
        ready = len(roster) >= 2
        status = "Lobby ready." if ready else "Waiting for a second player."
        return {
            "type": "state",
            "world": self.world.get_data(),
            "players": roster,
            "finished": False,
            "phase": "ready" if ready else "waiting",
            "host_id": host_id,
            "message": f"Host: P{host_id}. {status}",
        }

    def join(self, peer, name):
        if peer in self.players:
            raise ValueError("This connection already has a player.")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Choose a nonempty player name.")

        # Reuse the project's starting position and initial player data.
        player = Player()
        player.setup(self.world.start_position)
        record = {"id": self.next_id, "name": name.strip(), **player.get_data()}

        # Make sure the updated roster fits in a message before accepting the player.
        roster = list(self.players.values()) + [record]
        state = self.state(roster)
        summary = state["message"]
        state["message"] = f"Connected as P{self.next_id}. {summary}"
        welcome = encode_message(state)
        state["message"] = f"P{self.next_id} joined. {summary}"
        announcement = encode_message(state)

        self.players[peer] = record
        self.next_id += 1

        # The new player sees their ID. Existing players see who joined.
        for client in self.players:
            client.send_frame(welcome if client is peer else announcement)

    def leave(self, peer):
        departing = self.players.pop(peer, None)
        if departing is None or not self.players:
            return

        state = self.state(list(self.players.values()))
        state["message"] = f"P{departing['id']} left. " + state["message"]
        frame = encode_message(state)
        for client in self.players:
            client.send_frame(frame)

    def dispatch(self, peer, request):
        command = request["type"]
        if command == "join":
            self.join(peer, request.get("name", f"Player {self.next_id}"))
            return
        if peer not in self.players:
            raise ValueError("Join the lobby first.")

        if command == "get_state":
            peer.send_frame(encode_message(self.state(list(self.players.values()))))
        elif command == "move":
            if request.get("direction") not in ("w", "a", "s", "d"):
                raise ValueError("Use a movement direction of w, a, s, or d.")
            raise ValueError("Movement is not enabled at this server checkpoint.")
        elif command == "hint":
            raise ValueError("Hints are not enabled at this server checkpoint.")
        else:
            raise ValueError("Unknown command.")


def main():
    parser = argparse.ArgumentParser(description="Host the Gridworld multiplayer lobby.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--map-file", default="data/maps/default.json")
    args = parser.parse_args()

    world = World()
    try:
        world.load_map(args.map_file)
        with LobbyServer((args.host, args.port), world) as server:
            host, port = server.server_address
            print(f"Gridworld lobby listening on {host}:{port}", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass  # Ctrl+C stops the server during the demo.
    except (OSError, ValueError, OverflowError) as error:
        parser.exit(1, f"Server could not start: {error}\n")


if __name__ == "__main__":
    main()