# Map-job queue and worker

`gridworld/networking/map_jobs.py` provides a map-checking service for the future
server. It does not need a socket connection to run. It also queues backtracking
maze generation and file validation for selection. The world-command handlers
connect this service to the network protocol described in [WORLD_COMMANDS.md](WORLD_COMMANDS.md).

## Try it locally

From the project root:

```powershell
python -m gridworld.networking.map_jobs
```

Queue more than one map:

```powershell
python -m gridworld.networking.map_jobs default.json default.json
```

Expected output:

```text
Queued job 1: default.json
Queued job 2: default.json
Job 1: Map check passed.
Job 2: Map check passed.
```

Try a failed job followed by a successful one:

```powershell
python -m gridworld.networking.map_jobs missing.json default.json
```

The missing map produces an error result. The worker continues and checks the
next map. The demo exits with status 1 when any job fails.

## How it works

1. Start one `MapJobWorker` when the server starts.
2. Client handlers call `submit_check(client_id, map_name)`.
3. Each accepted job receives a unique ID and enters a FIFO `queue.Queue`.
4. One worker thread removes and processes jobs in acceptance order.
5. A result enters the results queue with both the job ID and requester ID.
6. The server's result dispatcher calls `get_result()` and routes each result.

Client handlers do not wait for validation. A lock protects job IDs and lifecycle
changes when multiple handlers submit at once. The default limit is 20 waiting
jobs plus one active job. A full queue raises `queue.Full` without waiting.

Each check creates a separate `World` and calls its existing map loader. This
validates JSON structure and reachability without modifying a running match.
Only JSON filenames inside the configured maps folder are accepted. Missing or
invalid files become failed results. A processing error does not kill the worker.

## Integration example

```python
from gridworld.networking.map_jobs import MapJobWorker

worker = MapJobWorker()
worker.start()

try:
    job_id = worker.submit_check(client_id=1, map_name="default.json")
    result = worker.get_result(timeout=5)
    print(result)
finally:
    worker.stop()
```

The example waits for a result to demonstrate the API. In the future server a
separate result dispatcher should receive completed results so request handlers
remain responsive. One dispatcher can route results using `client_id`. If that
client has disconnected the dispatcher can discard the result.

A successful result contains:

```json
{
  "type": "map_job_result",
  "job_id": 1,
  "client_id": 1,
  "operation": "check_map",
  "map_name": "default.json",
  "ok": true,
  "message": "Map check passed.",
  "world": {"grid": [[".", "G"]], "start_position": [0, 0]}
}
```

The grid above is an abbreviated example. Actual results include the loaded
map's full world data. A failed result has `ok: false` and an error message but
no `world` field.

The terminal client accepts these results as network messages. `WorldCommands`
collects completed results and caches generated previews. For selection jobs it
calls the server's selection callback. A server dispatcher must deliver the
returned result to the client ID. The production server remains pending.

`submit_generation(client_id, rows, columns, seed, treasure_count)` queues a
backtracking maze. `submit_selection(client_id, map_name)` queues validation of
a file before the world handler applies lobby selection rules. `list_maps()`
returns available JSON filenames. Generated jobs use `operation: generate_map`
and do not require a `map_name` field. See [MAZE_GENERATION.md](MAZE_GENERATION.md)
for generator options and complexity.

`get_result(timeout=...)` raises `queue.Empty` if the wait expires. Call it again
when ready to collect more results. Drain results regularly so completed boards
do not accumulate in memory.

## Shutdown and limits

`stop()` rejects new submissions and adds a `None` marker after accepted jobs.
The worker finishes those jobs before exiting. This is graceful shutdown and
does not cancel active validation. Calling `stop()` again is safe. A worker can
be started only once. Create a new worker if another service instance is needed.

Queue insertion and removal are O(1) operations excluding waiting for a lock or
an available item. The bounded jobs queue stores O(J) pending requests for J
jobs. Map validation still uses the existing recursive search with list-based
visited checks. Its worst-case time is O(N²) for N cells and its recursion depth
can reach O(N). Recursion errors are returned as failed jobs. Each retained
successful result also stores a copied grid of O(N) size.

## Tests

```powershell
python -m unittest discover -s tests -p test_map_jobs.py -v
```

These tests cover result ordering and requester IDs plus concurrent submissions.
They also cover full queues and invalid maps and graceful shutdown.
