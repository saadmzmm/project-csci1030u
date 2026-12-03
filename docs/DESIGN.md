# Gridworld Arena - Design

Two or more players share a board through one server. The first to reach the goal wins.

## How the parts work together

- `client.py` reads commands. `network.py` sends and receives messages.
  `display.py` shows the board and scores.
- `server.py` owns the shared game. It uses `Player` for movement and scoring
  and `World` for board rules and treasure.
- `world_commands.py` sends map checks and generation jobs to `MapJobWorker`.
  Results include a player ID so they reach the correct client.

## Sockets and concurrency

TCP sockets connect clients to the server. JSON text messages carry commands and
updates with one message per line. Incomplete messages wait for the remaining data.

Threads let work happen alongside other work. Clients receive updates while
waiting for input. The server handles connections separately and each has an
outgoing queue and writer thread. A map worker runs jobs and a result thread
delivers them without holding up player commands.

A shared lock protects game changes. Only the host can select maps before the
first move. Queued selections check that rule again when finished. All players
receive the new board and starting positions.

## Stacks and queues

- **Undo stack:** Saves game state before moves. Undo removes the latest entry
  and restores it. Only that move's owner can undo.
- **Map-job queue:** Processes requests in arrival order. A failed job returns
  an error and the worker continues.
- **Search stacks:** Remember paths so maze generation and hints can return
  from dead ends.

## Backtracking and Big-O

`maze.py` opens passages to unvisited cells. At dead ends it returns to a previous
cell and tries another direction. This creates a connected maze.

`route_hints.py` searches backward from the target toward the player. Treasure
hints avoid the goal first and check that it is reachable afterward. Routes are
valid but may not be the shortest.

**N** is the number of board cells. Big-O describes how work and memory grow
with board size.

| Algorithm | Time | Extra memory |
|---|---|---|
| Backtracking maze generation | O(N) | O(N) |
| Multiplayer hint request | O(N) | O(N) |

Each cell has at most four neighbors. Visited sets prevent repeated exploration
within a search. The bounds assume average O(1) set lookups. The older map
validator uses a list and takes O(N squared) worst-case time and O(N) extra memory.
