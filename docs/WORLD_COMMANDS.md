# World commands and server integration

The terminal client can send these commands after joining a compatible server:

| Input | JSON request |
|---|---|
| `maps` | `{"type":"list_maps"}` |
| `check default.json` | `{"type":"check_map","map_name":"default.json"}` |
| `generate` | `{"type":"generate_map","rows":9,"columns":9,"seed":null,"treasure_count":3}` |
| `generate 9 11 42 2` | `{"type":"generate_map","rows":9,"columns":11,"seed":42,"treasure_count":2}` |
| `select default.json` | `{"type":"select_map","map_name":"default.json"}` |
| `select-generated 7` | `{"type":"select_map","generated_job_id":7}` |

Map filename case is preserved. A command such as `check My Board.JSON` uses
the entire remaining text as the filename. Only filenames inside the server's
configured maps folder are accepted. These commands do not upload local files.

## Requests and results

`WorldCommands` in `gridworld/networking/world_commands.py` provides reusable
server handlers. The multiplayer server itself remains Saud's task.

- `handle(client_id, request)` returns an immediate reply for that client.
- `list_maps` returns `{"type":"maps","maps":["default.json"]}`.
- Map checks and generation return a `map_job_queued` acknowledgement with a job ID.
- `get_result(timeout=...)` returns `(client_id, result)` for one completed job.
- A result dispatcher must route each result to the matching connection.
- Both immediate replies and job results use the same newline-separated JSON protocol.
- The server must use one send lock per connection to prevent interleaved JSON writes.

Queued operations return the existing `map_job_result` structure from
[MAP_JOBS.md](MAP_JOBS.md). Successful checks and generation include a world
preview. Failed jobs include an error message and do not stop the worker.
Acknowledgements and results can arrive in either order because jobs run
concurrently with the request handler.

The client displays available maps and queued acknowledgements. It also draws
successful previews with S for the start and displays failed-job messages.

## Selecting a board

The server supplies a `select_world(client_id, world_data)` callback. It must
acquire the session lock and verify the requester is the current host and the
match is still in the lobby. It should raise `ValueError` or `RuntimeError` if
selection is not allowed. It must perform checks before modifying session state.

The handler does not own the session and cannot infer those permissions itself.
Without the callback it rejects selection requests. It never silently replaces
a live game. After selecting a board the actual server can broadcast its updated
lobby or game state using the existing `state` message.

File selection is queued to validate the file first. The callback runs when the
result is collected so lobby permissions are checked at application time.
Selecting a generated preview uses the cached validated world and returns a
`map_selected` reply. The latest 20 generated previews are retained by job ID.
Expired IDs are rejected. Callback data and preview data are separate copies.

## Server setup example

The following illustrates selection policy with a small lobby dictionary.
Saud's actual server should connect the callback to its session model.

```python
import threading
from gridworld.networking.map_jobs import MapJobWorker
from gridworld.networking.world_commands import WorldCommands

lobby = {"host_id": 1, "started": False, "world": None}
session_lock = threading.Lock()

def select_world(client_id, world_data):
    with session_lock:
        if client_id != lobby["host_id"]:
            raise ValueError("Only the host may select a map.")
        if lobby["started"]:
            raise ValueError("Select maps only in the lobby.")
        lobby["world"] = world_data

worker = MapJobWorker()
worker.start()
commands = WorldCommands(worker, select_world)
```

In each connection handler pass only world requests to `commands.handle()` and
send its reply to that connection. Movement and session commands remain with
Saud's game handlers. One background dispatcher should call `commands.get_result()`
and send results to the returned client ID. Discard results for disconnected
clients. Stop the worker during server shutdown.

## Tests and remaining work

```powershell
python -m unittest discover -s tests -p test_world_commands.py -v
```

Tests cover command parsing and queued results plus selection policy and preview
isolation. A temporary TCP server exercises listing and checking plus generation
and both selection forms with the real background-receiving client.

The production multiplayer server and a live two-client gameplay demo remain
pending. This module supplies the world handlers for that future server.
