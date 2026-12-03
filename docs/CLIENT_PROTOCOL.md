# Command-line client: first network step

Run the original local game with `python main.py`. Run the new network client with:

```powershell
python -m gridworld.networking.client --host 127.0.0.1 --port 5000 --name Irfan
```

The client needs a server implementing the contract below. A production server is
not included yet. Without one, the client prints a connection error and exits.

The client implementation uses focused files. Each uses separate checks, clear
steps, and extra spacing for readability instead of an 80-line limit:

- `gridworld/networking/client.py`: arguments, commands, and displaying received updates.
- `gridworld/networking/network.py`: TCP connection, JSON framing, receiver thread, and cleanup.
- `gridworld/networking/display.py`: board validation, player markers, scores, and messages.

The map-job service is in `gridworld/networking/map_jobs.py`. World commands and
server handlers are in `gridworld/networking/world_commands.py`.
See [MAP_JOBS.md](MAP_JOBS.md) and [WORLD_COMMANDS.md](WORLD_COMMANDS.md) for their APIs.

## Commands

| Terminal input | Request |
|---|---|
| Automatic on connection | `{"type":"join","name":"Irfan"}` |
| W / A / S / D | `{"type":"move","direction":"s"}` (example) |
| H or hint | `{"type":"hint"}` |
| state | `{"type":"get_state"}` |
| help | Displays local help; sends nothing |
| maps | `{"type":"list_maps"}` |
| check MAP_NAME | `{"type":"check_map","map_name":"MAP_NAME"}` |
| generate ROWS COLUMNS SEED | `{"type":"generate_map","rows":9,"columns":9,"seed":42,"treasure_count":3}` (example) |
| select MAP_NAME | `{"type":"select_map","map_name":"MAP_NAME"}` |
| select-generated JOB_ID | `{"type":"select_map","generated_job_id":7}` (example) |
| Q or quit, EOF, Ctrl+C at the prompt | `{"type":"quit"}`, then closes |

Movement directions are lowercase. The client requests actions; it never awards
points, moves a local player, or changes the authoritative world.

## TCP framing and replies

- Encode messages as UTF-8 JSON objects, followed by one newline (`\n`).
- Message size is at most 65,536 bytes, including the newline.
- The client buffers incoming bytes: fragmented packets and multiple messages in
  one TCP packet are supported. Raw TCP packet boundaries are not message boundaries.
- The first reply must answer join with a state, info, or error message.
- Send replies to move, hint, and get_state requests. State replies can also be
  broadcast to everyone after another player acts.
- Quit requires no reply.
- World requests can return maps or map_job_queued replies. Completed work arrives
  as map_job_result. Generated selection can return map_selected. See the world
  commands document for complete message fields and selection policy.
- After joining, a single background thread receives replies and unsolicited
  state/info/hint/error messages while the main thread reads terminal commands.
  The command loop only sends messages. It does not call synchronous `request()`.
- Connection timeout is 5 seconds; the initial join reply timeout is 10 seconds.
  After joining, short receive timeouts check for shutdown and then keep waiting.
  Quiet games stay connected, and partial messages survive these timeouts.
- Quit sends the request, stops further outgoing data, and allows up to two seconds
  for pending replies before shutting down the connection and joining the receiver.

## Board reply

Join, move, and get_state can return this structure. World data matches the
existing `World.get_data()` format. Each player extends `Player.get_data()` with
a unique positive integer `id` and a nonempty `name`.

```json
{
  "type": "state",
  "world": {
    "grid": [[".", "T", "G"], [".", "#", "."]],
    "start_position": [0, 0]
  },
  "players": [
    {"id": 1, "name": "Irfan", "position": [0, 0], "score": 0},
    {"id": 2, "name": "Saud", "position": [1, 0], "score": 0}
  ],
  "finished": false,
  "message": "Connected as P1."
}
```

The display uses P1/P2 markers and shows all scores and positions. A shared
square is marked `*`. The optional `finished` field defaults to false. A finished
state is displayed; the server decides which later commands it accepts.

## Text replies

```json
{"type":"hint","message":"Hint: Move RIGHT (D)"}
```

```json
{"type":"info","message":"Waiting for another player."}
```

```json
{"type":"error","message":"The match has not started."}
```

An error reply to join ends the session. Errors for later commands are displayed
and the player may enter another command. Malformed messages or disconnections
end the session cleanly.

## Background receiving and terminal input

Server messages appear without pressing Enter. Standard `input()` cannot be
cancelled portably by a receiver thread, so a disconnect or malformed update
prints an error and asks the player to press Enter to exit. After Enter, no
further command is sent and the client exits with an error status.

Updates can appear next to an unfinished command or prompt. The terminal client
does not implement an advanced input editor. Normal quit and EOF shut down the
socket first to wake the receiver. A short receive timeout also lets it notice
shutdown even when the operating system does not immediately interrupt a read.

## Tests

```powershell
python -m unittest discover -s tests -v
```

Tests use temporary loopback servers to check real socket communication,
updates while input is waiting, disconnects, invalid updates, and receiver cleanup. They
do not implement Saud's multiplayer server or establish milestone completion.
