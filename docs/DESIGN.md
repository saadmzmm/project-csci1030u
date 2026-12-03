# Gridworld Arena - Design

Two or more players share a board through one server. The first to reach the goal wins.

## How the game works

- `main.py` offers single-player, hosting, or joining a multiplayer game.
- Single-player opens a World Menu to choose, preview, and check a board.
  `Game` connects the player and world. In multiplayer, the host selects the
  shared board before anyone moves.
- For each movement command, `Player` checks the destination through `World`.
  Valid moves change position. Walls and boundaries block movement. The score
  changes and collected treasure becomes an empty cell.
- Players can request hints. Multiplayer also supports undo. Single-player can
  save and load the board, position, and score through `storage.py`.
- Reaching the goal ends the game. In multiplayer, the server announces the
  winner to everyone.

## How the parts work together

- **Menus and display:** `main.py` chooses the mode. `cli.py` handles
  single-player menus and commands. For multiplayer, `client.py` reads commands
  and `display.py` shows the board and scores.
- **Game rules:** `World` stores the board and checks walls, boundaries, goals,
  and treasure. `Player` stores position and score and applies movement rules.
  `Game` brings them together for single-player. In multiplayer, `server.py`
  manages the shared world and players and reuses those rules.
- **Files and maps:** Maps are stored as JSON files. `storage.py` saves and
  loads single-player progress. `world_commands.py` sends map tasks to
  `MapJobWorker`, which checks maps or calls `maze.py` to create a new one.
- **Shared updates:** `network.py` carries commands to the server and returns
  updates. The server decides the result and sends the same game state to all
  players. Map-task results include a player ID to reach the requester.

This keeps menus, game rules, file handling, and network connections separate.
Both modes use the same movement rules and the server keeps multiplayer in sync.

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
