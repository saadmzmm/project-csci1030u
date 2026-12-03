# Concurrent Gridworld server with one shared match.
# A client sends one UTF-8 JSON object per line. The server owns the lobby.

import argparse
import json
import socket
import socketserver
import threading
from queue import SimpleQueue

from gridworld.networking.network import MAX_MESSAGE_BYTES
from gridworld.player import Player
from gridworld.route_hints import route_hint
from gridworld.world import World


def encode_message(message):
    # Count bytes, including the newline, using the limit from the client protocol.
    line = (json.dumps(message, separators=(",", ":")) + "\n").encode("utf-8")
    if len(line) > MAX_MESSAGE_BYTES:
        raise ValueError("The board and player list are too large for one state update.")
    return line


class ClientHandler(socketserver.StreamRequestHandler):
    def setup(self):
        super().setup()
        # One writer owns this socket. Replies and broadcasts share its FIFO queue.
        self.outbox = SimpleQueue()
        self.writer = threading.Thread(target=self.write_messages, daemon=True)
        self.writer.start()

    def interrupt_socket(self):
        # Wake a blocked socket read or write when a connection fails.
        try:
            self.request.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass  # The peer may already have disconnected.

    def send_frame(self, frame):
        # A slow reader must not stall the lobby or accumulate output indefinitely.
        if self.outbox.qsize() >= 64:
            self.interrupt_socket()
            return
        self.outbox.put(frame)

    def write_messages(self):
        try:
            while True:
                frame = self.outbox.get()
                if frame is None:
                    return
                self.request.sendall(frame)
        except OSError:
            self.interrupt_socket()

    def send_error(self, text):
        self.send_frame(encode_message({"type": "error", "message": text}))

    def handle(self):
        # readline buffers fragmented packets and leaves later lines for the next pass.
        while True:
            try:
                line = self.rfile.readline(MAX_MESSAGE_BYTES + 1)
                if not line:
                    return
                if len(line) > MAX_MESSAGE_BYTES or not line.endswith(b"\n"):
                    self.send_error("Each request needs a newline and must fit within 65536 bytes.")
                    return
                try:
                    request = json.loads(line.decode("utf-8"))
                    if not isinstance(request, dict) or not isinstance(request.get("type"), str):
                        raise ValueError("Send a JSON object with a text type field.")
                    if request["type"] == "quit":
                        return  # Quit closes the connection without a reply.
                    # One handler at a time updates the roster and queues its snapshot.
                    # Waiting for keyboard input and writing to sockets happen outside this lock.
                    with self.server.lobby_lock:
                        self.server.dispatch(self, request)
                except (ValueError, RecursionError) as error:
                    self.send_error(str(error))
            except OSError:
                return  # A disconnected socket also reaches finish().

    def finish(self):
        try:
            with self.server.lobby_lock:
                self.server.leave(self)
        finally:
            # The player is off the broadcast list. The sentinel follows any queued replies.
            self.outbox.put(None)
            self.writer.join(timeout=1)
            if self.writer.is_alive():
                self.interrupt_socket()
                self.writer.join()
            super().finish()


class LobbyServer(socketserver.ThreadingTCPServer):
    # socketserver runs a separate ClientHandler thread for each accepted connection.
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, world):
        self.world = world
        # A connection is its player's identity. IDs keep increasing across departures.
        self.players = {}
        self.next_id = 1
        self.winner_id = None
        self.initial_grid = None
        self.history = []
        self.lobby_lock = threading.Lock()
        super().__init__(address, ClientHandler)

    def state(self, roster):
        # The earliest player still connected is the host. The CLI has no start command.
        host_id = roster[0]["id"]
        ready = len(roster) >= 2
        status = "Lobby ready." if ready else "Waiting for a second player."
        if self.winner_id is not None:
            status = f"P{self.winner_id} won."
        return {
            "type": "state",
            "world": self.world.get_data(),
            "players": roster,
            "finished": self.winner_id is not None,
            "winner_id": self.winner_id,
            "phase": "finished" if self.winner_id is not None else ("ready" if ready else "waiting"),
            "host_id": host_id,
            "message": f"Host: P{host_id}. {status}",
        }

    def join(self, peer, name):
        if peer in self.players:
            raise ValueError("This connection already has a player.")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Choose a nonempty player name.")
        if self.winner_id is not None:
            raise ValueError("Match finished. Wait for the lobby to empty.")
        player = Player()
        player.setup(self.world.start_position)
        record = {"id": self.next_id, "name": name.strip(), **player.get_data()}

        # Check that both messages fit the protocol before changing the lobby.
        roster = list(self.players.values()) + [record]
        state = self.state(roster)
        summary = state["message"]
        state["message"] = f"Connected as P{self.next_id}. {summary}"
        welcome = encode_message(state)
        state["message"] = f"P{self.next_id} joined. {summary}"
        announcement = encode_message(state)

        if max(len(welcome), len(announcement)) > MAX_MESSAGE_BYTES - 256:
            raise ValueError("The lobby is full for this map.")
        # Snapshots are valid for exactly one roster.
        self.history.clear()
        self.players[peer] = record
        self.next_id += 1
        # The newly joined client must receive its own join reply first.
        for client in self.players:
            client.send_frame(welcome if client is peer else announcement)

    def leave(self, peer):
        departing = self.players.pop(peer, None)
        if departing is None:
            return
        self.history.clear()
        if not self.players:
            # Restore treasures for the next group after the last player leaves.
            if self.initial_grid is not None:
                self.world.grid = self.initial_grid
            self.initial_grid = None
            self.winner_id = None
            return
        state = self.state(list(self.players.values()))
        state["message"] = f"P{departing['id']} left. " + state["message"]
        frame = encode_message(state)
        for client in self.players:
            client.send_frame(frame)

    def require_active_match(self):
        if self.winner_id is not None:
            raise ValueError("The match has finished.")
        if len(self.players) < 2:
            raise ValueError("Waiting for a second player.")

    def move(self, peer, direction):
        self.require_active_match()
        record = self.players[peer]
        player = Player()
        player.load_data(record)

        if direction not in ("w", "a", "s", "d"):
            raise ValueError("Use a movement direction of w, a, s, or d.")
        if self.initial_grid is None:
            self.initial_grid = [row.copy() for row in self.world.grid]

        # Player.move applies the original wall, treasure and goal scoring rules.
        # dispatch holds the lobby lock through the move and the broadcast.
        # A wall collision also changes state because it costs five points.
        # Store independent copies before applying any valid direction.
        positions_scores = {
            member["id"]: (member["position"].copy(), member["score"])
            for member in self.players.values()
        }
        grid = [row.copy() for row in self.world.grid]
        self.history.append((record["id"], positions_scores, grid))
        reward = player.move(direction, self.world)
        record.update(player.get_data())
        if self.world.is_goal(player.position):
            self.winner_id = record["id"]

        state = self.state(list(self.players.values()))
        state["message"] = f"P{record['id']} moved ({reward:+d}). " + state["message"]
        frame = encode_message(state)
        for client in self.players:
            client.send_frame(frame)

    def undo(self, peer):
        self.require_active_match()
        if not self.history:
            raise ValueError("No move to undo.")
        owner, positions_scores, grid = self.history[-1]
        if self.players[peer]["id"] != owner:
            raise ValueError("Only the player who made the latest move can undo it.")

        # Pop only after checking ownership. Earlier moves stay in stack order.
        self.history.pop()
        self.world.grid = grid
        for member in self.players.values():
            member["position"], member["score"] = positions_scores[member["id"]]

        state = self.state(list(self.players.values()))
        state["message"] = f"P{owner} undid the latest move. " + state["message"]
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
            self.move(peer, request.get("direction"))
        elif command == "undo":
            self.undo(peer)
        elif command == "hint":
            self.require_active_match()
            if "treasure" in request and request["treasure"] is None:
                raise ValueError("Use [row, column] for a selected treasure.")
            hint = route_hint(self.world, self.players[peer]["position"], request.get("treasure"))
            peer.send_frame(encode_message(hint))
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
        pass  # Ctrl+C in the server terminal ends the demo.
    except (OSError, ValueError, OverflowError) as error:
        parser.exit(1, f"Server could not start: {error}\n")


if __name__ == "__main__":
    main()
