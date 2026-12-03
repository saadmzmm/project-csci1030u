# Gridworld Arena

**CSCI 1030U Group Project - Milestone 3: Final Product**

Gridworld Arena is a command-line Python game. Players navigate a shared board,
avoid walls, collect treasure, and race to the goal. A TCP server manages the
multiplayer game while background threads receive updates and process map jobs.
The original single-player mode is also available.

Route hints and maze generation use backtracking algorithms. There is no trained
AI model or computer-controlled opponent.

## Team

| Student | GitHub | Main responsibilities |
|---|---|---|
| Irfan Nasery | [@IR-Code4i6](https://github.com/IR-Code4i6) | World and maps, command-line client, background receiving, map-job queue, and maze generation |
| Saad Moazzam | [@saadmzmm](https://github.com/saadmzmm) | Player movement and scoring, multiplayer server, concurrent connections, undo history, and route hints |

See [CONTRIBUTIONS.md](CONTRIBUTIONS.md) for individual implementation commits.

## Requirements

- Python 3.11 was used for testing.
- Only the Python standard library is needed. There are no packages to install.
- Run the commands below from the repository root.
- On Windows, `py` can be used instead of `python`.

## Start from the main menu

```powershell
python main.py
```

```text
GRIDWORLD ARENA
1 - Single-player
2 - Host multiplayer server
3 - Join multiplayer game
Q - Quit
```

Choose `1` to open the original World Menu. Choose `2` to host a server and enter
its listen address, port, and map file. Press Enter to accept each default.
Keep the server terminal open and use another terminal to run `python main.py`
and choose `3` to join. Other computers also choose `3` and enter the host
computer's IPv4 address, the server port, and a player name.

After joining, use `maps`, `check MAP_NAME`, and `select MAP_NAME` to list,
preview, and select maps. Only the host can select a map before the first move.
The direct server and client commands below also remain available.

## Play multiplayer on one computer

Open three terminals in the project folder. Keep the server running while the
clients are connected.

**Terminal 1 - start the server:**

```powershell
python -m gridworld.networking.server
```

The default address is `127.0.0.1:5000`. The server loads
`data/maps/default.json`.

**Terminal 2 - connect the first player:**

```powershell
python -m gridworld.networking.client --name Irfan
```

**Terminal 3 - connect the second player:**

```powershell
python -m gridworld.networking.client --name Saad
```

The first connected player is the host. Movement, undo, and hints become available
when at least two players are connected. More than two players can join.

## Play on two computers

Both computers need the project code and must be on a local network that allows
them to communicate. On the computer hosting the server:

```powershell
python -m gridworld.networking.server --host 0.0.0.0 --port 5000
```

On Windows, run `ipconfig` to find that computer's local IPv4 address. For example,
if the address is `192.168.1.20`, the other computer connects with:

```powershell
python -m gridworld.networking.client --host 192.168.1.20 --port 5000 --name Saad
```

Replace the example address with the server computer's actual address. The host
computer can run its own client using `127.0.0.1`. Allow Python through the Windows
firewall on the private network if prompted. Clients connect to the server's IPv4
address rather than `0.0.0.0`.

When changing Wi-Fi networks, run `ipconfig` again because the server's IPv4
address may change. The other player should use the new address when joining.
The code and port can stay the same. University Wi-Fi may block connections
between devices even when both use the same Wi-Fi name. If this happens, use a
shared hotspot if permitted or run both clients on one computer with `127.0.0.1`.

## Multiplayer controls

| Command | Action |
|---|---|
| `W`, `A`, `S`, `D` | Move up, left, down, or right |
| `H` or `hint` | Request the next move toward the goal |
| `hint ROW COLUMN` | Request the next move toward a selected remaining treasure |
| `U` or `undo` | Undo your move if it is the latest move in the shared history |
| `state` | Request the current board and player information |
| `help` | Display the controls |
| `Q` or `quit` | Disconnect |

Coordinates start at zero. On the default map, `hint 2 0` targets the treasure at
row 2 and column 0. A treasure hint avoids entering the goal before reaching the
treasure and checks that the goal is reachable afterward. Hints provide a valid
route rather than a guaranteed shortest route. They do not move the player or
change the score.

The server broadcasts movement and undo updates to all players. Updates appear
even while a client is waiting for keyboard input.

### Match rules

- The first player to reach the goal wins. Collecting every treasure is optional.
- Treasure is shared. Once collected, another player cannot collect it again.
- Undo restores positions, scores, and treasure from before the latest move.
  Only the player responsible for that move may undo it. Blocked moves can also
  be undone because they change the score.
- Joining or leaving clears undo history because the player roster has changed.
- If fewer than two players remain, movement, undo, and hints pause.
- When the host leaves, the earliest remaining player becomes the host.
- After a win, movement, undo, and hints stop. All players must disconnect before
  a new group can join. When the lobby empties, the selected board's treasure is
  restored for the next match.

### Board symbols and scoring

| Symbol | Meaning |
|---|---|
| `.` | Open cell |
| `#` | Wall |
| `T` | Remaining treasure |
| `G` | Goal |
| `P1`, `P2`, ... | Player positions |
| `*` | Two or more players occupying the same cell |
| `S` | Starting position in a map preview |

| Action | Score change |
|---|---:|
| Move to an ordinary open cell | -1 |
| Hit a wall or board boundary | -5 |
| Collect treasure | +19 net: -1 movement and +20 treasure |
| Enter the goal | +100 instead of the ordinary movement penalty |
| Request a hint or enter an invalid command | 0 |

## Maps and generated mazes

Both players can list maps, check map files, and generate previews. Map checks and
generation run through a background FIFO queue so other players can continue
interacting with the server.

| Command | Action |
|---|---|
| `maps` | List JSON maps in the server's `data/maps/` folder |
| `check default.json` | Check a map and display its preview |
| `generate` | Preview a 9 by 9 maze with three treasures |
| `generate 9 11 42 2` | Preview a 9 by 11 maze using seed 42 and two treasures |
| `select default.json` | Select a file map as host |
| `select-generated JOB_ID` | Select a generated preview as host |

Generation syntax is `generate [ROWS COLUMNS [SEED [TREASURES]]]`. Dimensions must
be odd numbers from 5 to 31. The treasure count must fit the available cells.
Using the same dimensions, seed, and treasure count reproduces the same maze.

Wait for the completed generation result before selecting its job ID. For
example, if `generate 9 9 42` finishes as job 3, enter `select-generated 3`.
The host can select a preview generated by another player. The server retains
the latest 20 generated previews.

**Map selection is allowed only for the host before the first move.** Both
players may already be connected. Selection places every player at the new
starting position with a score of zero and broadcasts the new board. Undoing all
moves does not reopen selection. Checks and generation remain available during
gameplay because previews do not change the active board.

File selection checks permissions again when its background job finishes. A
delayed job cannot replace a game that has started or apply a selection for a
disconnected host. Map filenames refer to files on the server and preserve case.
These commands do not upload files from the client computer.

### Generate a map file separately

```powershell
python -m gridworld.maze --rows 9 --columns 9 --seed 42 --output data/maps/generated.json
```

Use the file when starting a server:

```powershell
python -m gridworld.networking.server --map-file data/maps/generated.json
```

The server also accepts `--host` and `--port`. The client accepts `--host`,
`--port`, and `--name`. Run either module with `--help` to see its options.

## Play the original single-player game

```powershell
python main.py
```

Choose `1` for single-player. The World Menu provides board selection, preview,
map validation, and starting the game. During play, use `W/A/S/D` to move,
`H` for a goal hint, `V` to save,
`L` to load, and `Q` to quit.

To choose a map and save-file location:

```powershell
python main.py --map-file data/maps/default.json --save-file data/saves/save.json
```

Passing `--map-file` or `--save-file` opens single-player directly without the
mode menu. The save contains the player's position and score plus the world grid
and start.
Collected treasure remains collected after loading. The save directory must
already exist. Saving and loading are single-player features.

## Code structure and course topics

| File | Responsibility |
|---|---|
| `main.py` | Mode menu for single-player, hosting, and joining |
| `gridworld/cli.py` | Single-player World Menu and controls |
| `gridworld/game.py` | Coordinates the local player and world |
| `gridworld/player.py` | Movement, scoring, and the original recursive route search |
| `gridworld/world.py` | Board data, map loading, treasure collection, and validation |
| `gridworld/storage.py` and `gridworld/hint_session.py` | Local save/load and cached local hints |
| `gridworld/networking/client.py` | Multiplayer command parsing and input loop |
| `gridworld/networking/network.py` | TCP/JSON messages and background receiving |
| `gridworld/networking/display.py` | Multiplayer board display and map previews |
| `gridworld/networking/server.py` | Shared match, concurrent clients, undo, map selection, and result delivery |
| `gridworld/networking/map_jobs.py` | Background FIFO map-job worker |
| `gridworld/networking/world_commands.py` | World request parsing and reusable handlers |
| `gridworld/maze.py` | Backtracking maze generation |
| `gridworld/route_hints.py` | Multiplayer goal and treasure hints |

The client sends one JSON object per line over TCP. The server owns the shared
game state. A lock protects changes to the lobby and board. Each connection has
an outgoing queue and writer thread. A separate map worker processes queued jobs
and a result thread delivers completed work to the requesting player.

| Milestone 3 topic | Implementation |
|---|---|
| Data structure | Undo history stack, maze exploration stack, and FIFO map-job queue |
| Algorithm strategy | Backtracking generates mazes and finds routes for hints |
| Sockets | TCP clients exchange JSON requests and responses with the server |
| Concurrency | Client receiver threads, server connection handlers, outgoing writers, map worker, and result dispatcher |

For N board cells, maze generation and a multiplayer hint request each take O(N)
time and O(N) extra space under average-case set operations. The older recursive
map validator uses a visited list and can take O(N squared) time. Large custom
maps can exceed Python's recursion limit. The supported generated maze sizes
have passed loading and reachability checks.

## Manual verification

1. Start the server and connect two clients.
2. Run `maps` and `check default.json`.
3. Run `generate 9 9 42` and wait for the completed preview.
4. As host, run `select-generated JOB_ID` using that preview's job ID.
5. Confirm both clients display the selected board.
6. Move one player and confirm both clients receive the update.
7. Request a hint from the other player.
8. Undo the latest move using the player who made it.

To finish, enter `Q` in each client and stop the server with Ctrl+C.

## Project documents

- [CONTRIBUTIONS.md](CONTRIBUTIONS.md) - Individual contributions and commit evidence.
- [AI-USAGE.md](AI-USAGE.md) - Coding assistance disclosure.
- [MILESTONES.md](MILESTONES.md) - Milestone requirements.
- [docs/DESIGN.md](docs/DESIGN.md) - Project structure and Big-O analysis.
- [docs/TIME_COMPLEXITY.md](docs/TIME_COMPLEXITY.md) -Time complexity.
