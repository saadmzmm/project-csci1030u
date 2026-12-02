# Connect to the server and exchange JSON messages

import json
import socket
import threading


MAX_MESSAGE_BYTES = 65536
CONNECTION_TIMEOUT = 5
REPLY_TIMEOUT = 10
RECEIVE_POLL_TIMEOUT = 0.5


class GameClient:
    # Store the connection and the incoming message buffer

    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.connection = None
        self.incoming_bytes = b""
        self.receiver_thread = None
        self.receiving_stopped = threading.Event()
        self.receive_error = None
        self.quit_requested = False

    def connect(self):
        # Open the connection and clear old incoming bytes
        server_address = (self.host, self.port)
        self.connection = socket.create_connection(
            server_address,
            timeout=CONNECTION_TIMEOUT,
        )

        # Stop waiting if the server does not reply within ten seconds
        self.connection.settimeout(REPLY_TIMEOUT)

        self.incoming_bytes = b""
        self.receiving_stopped.clear()

    def send_message(self, message):
        # Convert a request into JSON and send it
        if self.connection is None:
            raise ConnectionError("The client is not connected.")

        json_text = json.dumps(message)
        json_line = json_text + "\n"
        message_bytes = json_line.encode("utf-8")

        if len(message_bytes) > MAX_MESSAGE_BYTES:
            raise ValueError("The outgoing message is too large.")

        # Send every byte or raise an error
        self.connection.sendall(message_bytes)
    # AI assistance: receiving complete JSON messages. See AI-USAGE.md
    def receive_message(self):
        # Read a complete JSON message and check its fields
        if self.connection is None:
            raise ConnectionError("The client is not connected.")

        # Save incomplete messages until a newline arrives
        while b"\n" not in self.incoming_bytes:
            if self.receiving_stopped.is_set():
                raise ConnectionError("The connection is closing.")

            if len(self.incoming_bytes) >= MAX_MESSAGE_BYTES:
                raise ValueError("The server message is too large.")

            try:
                chunk = self.connection.recv(4096)
            except socket.timeout:
                if self.receiver_thread is None:
                    raise  # The initial join reply took too long
                continue  # Check whether to stop then keep waiting for updates

            if chunk == b"":
                if self.incoming_bytes:
                    raise ConnectionError("The server disconnected during a message.")
                raise ConnectionError("The server disconnected.")

            self.incoming_bytes += chunk

        # Split off one line and keep later messages for the next receive call
        line, newline, remaining_bytes = self.incoming_bytes.partition(b"\n")
        self.incoming_bytes = remaining_bytes
        message_bytes = line + newline

        if len(message_bytes) > MAX_MESSAGE_BYTES:
            raise ValueError("The server message is too large.")

        json_text = message_bytes.decode("utf-8")
        message = json.loads(json_text)

        if not isinstance(message, dict):
            raise ValueError("The server message must be a JSON object.")

        if "type" not in message:
            raise ValueError("The server message needs a type field.")

        message_type = message["type"]

        if not isinstance(message_type, str):
            raise ValueError("The server message type must be text.")

        return message

    def request(self, message):
        # Send one request and wait for its reply before starting the receiver
        if self.receiver_thread is not None:
            raise RuntimeError("Use send_message after background receiving starts.")

        self.send_message(message)
        response = self.receive_message()
        return response
    # AI assistance: background receiver setup. See AI-USAGE.md
    def start_receiving(self, show_message, show_error):
        # Start a thread that receives server updates
        if self.connection is None:
            raise ConnectionError("The client is not connected.")

        if self.receiver_thread is not None:
            raise RuntimeError("Background receiving has already started.")

        # Check for shutdown regularly while waiting for updates
        self.connection.settimeout(RECEIVE_POLL_TIMEOUT)
        self.receiving_stopped.clear()
        self.receive_error = None
        self.quit_requested = False

        self.receiver_thread = threading.Thread(
            target=self.receive_updates,
            args=(show_message, show_error),
            name="Gridworld receiver",
            daemon=True,
        )
        self.receiver_thread.start()
    # AI assistance: background message loop. See AI-USAGE.md
    def receive_updates(self, show_message, show_error):
        # Receive updates while the main thread waits for player input
        try:
            while not self.receiving_stopped.is_set():
                message = self.receive_message()
                show_message(message)

        except (OSError, ValueError) as error:
            if self.receiving_stopped.is_set():
                return  # The main thread is closing the connection

            if self.quit_requested:
                if isinstance(error, ConnectionError):
                    return  # The server closed normally after our quit request

            self.receive_error = error
            show_error(error)

        finally:
            self.receiving_stopped.set()

    def quit_game(self):
        # Tell the server we are quitting and allow pending replies to arrive
        self.quit_requested = True
        self.send_message({"type": "quit"})

        # Stop sending commands but still allow server replies
        try:
            self.connection.shutdown(socket.SHUT_WR)
        except OSError:
            pass  # The server may already have closed after receiving quit

        if self.receiver_thread is not None:
            self.receiver_thread.join(timeout=2)

    def close(self):
        # Stop the receiver and close the connection
        self.receiving_stopped.set()

        if self.connection is not None:
            try:
                self.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass  # An already disconnected socket still needs closing

        if self.receiver_thread is not None:
            self.receiver_thread.join(timeout=2)

        try:
            if self.connection is not None:
                self.connection.close()
        finally:
            self.incoming_bytes = b""
            self.connection = None
            self.receiver_thread = None
