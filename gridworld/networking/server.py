# Concurrent Gridworld server with one shared match.
# A client sends one UTF-8 JSON object per line. The server owns the lobby.

import argparse
import json
import socket
import socketserver
import threading
from queue import Empty, SimpleQueue

from gridworld.networking.map_jobs import MAPS_FOLDER, MapJobWorker
from gridworld.networking.network import MAX_MESSAGE_BYTES
from gridworld.networking.world_commands import WorldCommands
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

    def __init__(self, address, world, maps_folder=MAPS_FOLDER):
        self.world = world
        # A connection is its player's identity. IDs keep increasing across departures.
        self.players = {}
        self.next_id = 1
        self.winner_id = None
        self.initial_grid = None
        self.history = []
        # Selection can check the lobby again inside a request handler
        self.lobby_lock = threading.RLock()
        self.map_worker = MapJobWorker(maps_folder)
        self.world_commands = WorldCommands(self.map_worker, self.select_world)
        self.map_results_stopped = threading.Event()
        self.map_result_thread = None
        super().__init__(address, ClientHandler)

        self.map_worker.start()
        self.map_result_thread = threading.Thread(
            target=self.deliver_map_results,
            name="Gridworld map results",
            daemon=True,
        )
        self.map_result_thread.start()

    def server_close(self):
        # Finish accepted jobs before stopping result delivery
        super().server_close()
        self.map_worker.stop()
        self.map_results_stopped.set()

        if self.map_result_thread is not None:
            self.map_result_thread.join()

    def find_peer(self, client_id):
        # Call this while holding the lobby lock
        for peer, record in self.players.items():

            if record["id"] == client_id:
                return peer

        return None

    def deliver_map_results(self):
        # Wait for completed work without holding the lobby lock
        while True:
            try:
                client_id, result = self.world_commands.get_result(timeout=0.1)
            except Empty:

                if self.map_results_stopped.is_set():
                    return

                continue

            with self.lobby_lock:
                peer = self.find_peer(client_id)

                if peer is None:
                    continue

                try:
                    frame = encode_message(result)
                except ValueError as error:
                    peer.send_error(str(error))
                    continue

                peer.send_frame(frame)

    def require_map_selection(self, client_id):
        # Only the current host can choose a board before the first move
        if not self.players:
            raise ValueError("The player is no longer connected.")

        host = next(iter(self.players.values()))

        if client_id != host["id"]:
            raise ValueError("Only the host may select a map.")

        if self.initial_grid is not None:
            raise ValueError("Select a map before the first move.")

    def select_world(self, client_id, world_data):
        # Recheck permissions when a queued selection is ready to apply
        with self.lobby_lock:
            self.require_map_selection(client_id)

            selected_world = World()
            selected_world.setup(world_data["grid"], world_data["start_position"])
            roster = []

            for record in self.players.values():
                selected_player = record.copy()
                selected_player["position"] = selected_world.start_position.copy()
                selected_player["score"] = 0
                roster.append(selected_player)

            # Check the complete update before changing the shared game
            state = self.state(roster)
            state["world"] = selected_world.get_data()
            state["message"] = "Map selected. " + state["message"]
            frame = encode_message(state)

            if len(frame) > MAX_MESSAGE_BYTES - 256:
                raise ValueError("This map is too large for the current lobby.")

            self.world = selected_world
            self.history.clear()
            self.initial_grid = None
            self.winner_id = None

            for peer, selected_player in zip(self.players, roster):
                self.players[peer].update(selected_player)
                peer.send_frame(frame)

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
        elif command in ("list_maps", "check_map", "generate_map", "select_map"):
            client_id = self.players[peer]["id"]

            if command == "select_map":
                self.require_map_selection(client_id)

            reply = self.world_commands.handle(client_id, request)
            peer.send_frame(encode_message(reply))
        else:
            raise ValueError("Unknown command.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Host the Gridworld multiplayer lobby.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--map-file", default="data/maps/default.json")
    args = parser.parse_args(argv)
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
