
# Contributions

This file records each Gridworld Arena team member's **assigned feature slice**, their implementation work, and the Git commits supporting each milestone's required topics. The commit references are provided so the lab instructor can inspect the actual changes and their authors.

The project uses a single shared Git repository. Both members collaborate on integration and testing, while the required per-student evidence is tied to **commits authored by that student**, rather than merge commits alone.

## Team and feature slices

| Student | Owned slice |
|---|---|
| **Saad Moazzam** | Player movement, scoring, session state, saves/loads, route hints, and future agent behaviour |
| **Irfan Nasery** | World, obstacles, goals, treasures, map configuration, validation, and board-selection interface |

Team usernames are listed in [README.md](README.md). The historical [Milestone 2 plan](docs/MILESTONE_2_PLAN.md) describes the intended division of work.

## Milestone 1 — Core Prototype (Units 01–02)

| Student | Planning | Control flow | Collections | Functions |
|---|---|---|---|---|
| Saad Moazzam | `9da08e0` | `c37753d` | `c37753d` | `c37753d` |
| Irfan Nasery | `9da08e0` | `c37753d` | `c37753d` | `c37753d` |

**Saad's prototype work:** Initial board display, player movement, boundary/wall checks, action results, and scoring. Relevant history includes `a7ec4cf` (grid display/movement) and `c37753d` (player movement/reward system). Commit `9da08e0` records the shared project plan and assigned slices.

**Milestone 1 collaboration and commit history:** Both Saad Moazzam and Irfan Nasery contributed to the prototype. At that stage, the program was contained in one Python file. We communicated and shared our changes through Discord, and Saad committed and pushed the combined work to GitHub. This is why both students' rows show the same commit IDs: they point to the shared prototype containing our work. Git records Saad as the author of those commits because he created them. The shared IDs describe our collaboration, rather than separate commits authored by each student.

## Milestone 2 — Practical Application (Unit 03)

The Lab 08 checkpoint requires one non-trivial, individually authored commit demonstrating each of five topics within each member's slice: OOP, file I/O, recursion, command-line arguments, and interface.

### Contribution matrix

| Student | OOP | File I/O | Recursion | Command-line args | Interface (TUI/GUI) |
|---|---|---|---|---|---|
| **Saad Moazzam** | `a8b4dd3` | `38ef25a` | `38ef25a` | `38ef25a` | `38ef25a` |
| **Irfan Nasery** | `4ad4e80` | `b5be40c` | `b5be40c` | `b5be40c` | `97fcf95` |

A commit may appear in multiple columns when it contains substantive work for multiple concepts. The implementation details below identify the work in each referenced commit. The TA can verify the changes through Git history.

### Saad Moazzam — Player and session features

| Unit 03 topic | Implementation in Saad's slice | Supporting commit(s) |
|---|---|---|
| **OOP** | Added the `HintSession` class in `gridworld/hint_session.py`, with instance state (`self.route`) and methods `__init__()`, `reset()`, and `get_next_hint()`. Integrated the class into `cli.py` so hints persist between requests and reset after loading. Earlier work added state serialization and route methods to `Player`. | `a8b4dd3`; earlier OOP methods: `38ef25a` |
| **File I/O** | Implemented combined JSON saving/loading in `gridworld/storage.py`, including player position/score and world grid; added validation and file-error handling. | `38ef25a`, `4e96d06` |
| **Recursion** | Implemented `Player.find_route()` / `_search_route()` with depth-first exploration, base cases, and visited-position tracking. | `38ef25a` |
| **Command-line args** | Added `--save-file` using `argparse`, including a default save path. | `38ef25a` |
| **Interface (TUI)** | Added `H` for hints, `V` to save, and `L` to load; displayed directions and handled file errors in the game loop. | `38ef25a`, `4e96d06` |

**Class evidence:** Commit `a8b4dd3` (Git author: `saadmzmm`) adds the new, stateful `HintSession` class and integrates it into the terminal interface. This is the primary OOP evidence in Saad's Milestone 2 matrix. The earlier `Player` class was originally introduced in `4ad4e80` by Irfan; Saad's subsequent `Player` methods are supporting work rather than a claim to the original class declaration. Git authorship and disclosure of any coding assistance are separate matters; see [AI-USAGE.md](AI-USAGE.md).

**Additional commits:**

- `601169c` — Connect player movement to treasure rewards.
- `38ef25a` — Add save load and recursive hint features.
- `4e96d06` — Improve save and load error handling.
- `a8b4dd3` — Add HintSession class for player navigation.

### Irfan Nasery — World and map features

| Unit 03 topic | Implementation in Irfan's slice | Supporting commit |
|---|---|---|
| **OOP** | Introduced the class-based structure, including a stateful `World` class with methods to manage the grid and world behaviour. | `4ad4e80` |
| **File I/O** | Added JSON map loading and world serialization/restoration functionality (`load_map`, `get_data`, and `load_data`). | `b5be40c` |
| **Recursion** | Added recursive checking of accessible cells to verify reachability of the goal and treasures. | `b5be40c` |
| **Command-line args** | Added `--map-file` to load a JSON board using `argparse`. | `b5be40c` |
| **Interface (TUI)** | Added the World Menu, board selection, preview, and map-validation controls. | `97fcf95` |

**Supporting commits:**

- `4ad4e80` — Restructure into classes.
- `b5be40c` — Add and loading recursion and option.
- `97fcf95` — Added board selection preview and map check menu.

### Integration and observed tests

The members' functionality was integrated through the shared `Game` and terminal interface. Commit `0111e56` records the merge of board-selection features with save/load and hints; merge commits document integration rather than replacing individually authored implementation evidence.

The team exercised the following scenarios during development:

- World Menu board preview, recursive map validation, and starting gameplay.
- Player movement, score updates, and one-time treasure collection (`+19` net).
- Recursive routes containing valid adjacent positions and reaching the goal without altering player score.
- `HintSession` retaining directional hints along the same route, then resetting/recalculating the route after a successful load.
- Saving and loading player position, score, and collected-treasure state through JSON.
- **Restart persistence:** saved the game at `[2, 0]` with score `18`, exited the program, restarted it, and successfully restored that position, score, and collected treasure.
- Missing or malformed save files, invalid saved player positions (while preserving active state), and unavailable save destinations.
- Combined world-selection and player-session features after the merge.

These are the cases tested; they are not a claim of exhaustive test coverage.

## Milestone 3 — Final Product (Units 04–05)

The final checkpoint requires two or more players using the same server. Each member must demonstrate meaningful work in four topics: data structures, an algorithm strategy, sockets, and concurrency.

### Contribution matrix

| Student | Data structure | Algorithm strategy | Sockets | Concurrency |
|---|---|---|---|---|
| **Saad Moazzam** | [35f3799](https://github.com/saadmzmm/project-csci1030u/commit/35f379978b4247b61f61e6226bce30b8640b7c15) | [db40e8c](https://github.com/saadmzmm/project-csci1030u/commit/db40e8cb838d94efca82bd296ad2bfa02748b075) | [581ff8b](https://github.com/saadmzmm/project-csci1030u/commit/581ff8bcbc5fc96ae5c888a341de77d5614d7f8b) | [d760872](https://github.com/saadmzmm/project-csci1030u/commit/d7608729a3ebc25e2830f36976f6dd19e4cd867d) |
| **Irfan Nasery** | [24066d6](https://github.com/saadmzmm/project-csci1030u/commit/24066d6f8cb11673fea008c91de7c09fbc30afc8) [69b192f](https://github.com/saadmzmm/project-csci1030u/commit/69b192f7be95991d83c905aa41c667bf1183b6fb) | [69b192f](https://github.com/saadmzmm/project-csci1030u/commit/69b192f7be95991d83c905aa41c667bf1183b6fb) | [dc826ab](https://github.com/saadmzmm/project-csci1030u/commit/dc826ab70904f307dc4c17a2bee8cbc7f3d8601b) [e79c5d0](https://github.com/saadmzmm/project-csci1030u/commit/e79c5d0787de3638fb24b42403069b6ee0f6902a) | [dc826ab](https://github.com/saadmzmm/project-csci1030u/commit/dc826ab70904f307dc4c17a2bee8cbc7f3d8601b) [24066d6](https://github.com/saadmzmm/project-csci1030u/commit/24066d6f8cb11673fea008c91de7c09fbc30afc8) [e79c5d0](https://github.com/saadmzmm/project-csci1030u/commit/e79c5d0787de3638fb24b42403069b6ee0f6902a) |

A commit may appear in more than one column when it contains substantial work for several topics. The sections below explain each member's implementation. The linked commits show the individual work rather than relying on merge commits alone.

### Saad Moazzam — Player and server features

| Units 04–05 topic | Implementation in Saad's slice | Supporting commit(s) |
|---|---|---|
| **Data structure** | Added a move-history stack in `gridworld/networking/server.py`. Before a move, the server saves the board, positions, and scores. `undo()` removes the latest entry and restores it after checking which player made the move. | `35f3799` |
| **Algorithm strategy** | Added backtracking hints in `gridworld/route_hints.py`. The search remembers visited cells and returns from dead ends. It finds a route to the goal or through a selected treasure before the goal. A hint request takes O(N) time and O(N) memory for N board cells. | `db40e8c` |
| **Sockets** | Built the TCP lobby server and JSON request handlers in `gridworld/networking/server.py`. Added player IDs, shared movement and scoring, winner updates, and requests for goal and treasure hints. | `581ff8b`, `f928e50`, `db40e8c` |
| **Concurrency** | Added separate connection handlers, outgoing queues, and writer threads so one waiting player does not block others. A shared lock protects changes to the board and player records. | `d760872` |

**Supporting commits:**

- `581ff8b` — Add TCP lobby server for the Gridworld client.
- `d760872` — Handle simultaneous clients and disconnects safely.
- `f928e50` — Share player movement, treasure scoring and match completion.
- `35f3799` — Restore the latest eligible move using an undo history stack.
- `7e1e3b6` — Support undo in the terminal client.
- `db40e8c` — Add treasure-aware backtracking route hints.

### Irfan Nasery — World and client features

| Units 04–05 topic | Implementation in Irfan's slice | Supporting commit(s) |
|---|---|---|
| **Data structure** | Added a FIFO queue in `gridworld/networking/map_jobs.py` to process map requests in arrival order. Each request includes its task ID and player ID. Added a path stack in `gridworld/maze.py` so maze generation can return from dead ends. | `24066d6`, `69b192f` |
| **Algorithm strategy** | Added backtracking maze generation in `gridworld/maze.py`. It opens passages to unvisited cells and goes backward when stuck. A seed allows the same maze to be recreated. Generation takes O(N) time and O(N) memory for N board cells. | `69b192f` |
| **Sockets** | Built the TCP/JSON client in `gridworld/networking/client.py` and `network.py`. Added board display, incomplete-message handling, connection errors, and cleanup. Added world commands and connected their handlers to the multiplayer server. | `dc826ab`, `69b192f`, `e79c5d0` |
| **Concurrency** | Added a client receiving thread so updates appear while a player types. Added a background map worker and a result-delivery thread on the server. Completed map requests are sent to the correct player without holding up gameplay. | `dc826ab`, `24066d6`, `e79c5d0` |

**Supporting commits:**

- `dc826ab` — Add command-line networking client and protocol documentation.
- `24066d6` — Add map-job queue and background worker.
- `69b192f` — Add backtracking mazes and world commands with undo integration.
- `e79c5d0` — Complete server integration and update Milestone 3 documentation.
- `3935da5` — Add game mode menu and update README instructions.
- `db306a0` — Add time complexity documentation and README link.

### Integration and observed tests

The client and server were connected so both players use one shared board. The `main.py` menu provides single-player, host, and join choices. The design is described in [docs/DESIGN.md](docs/DESIGN.md), and both members' time-complexity explanations are in [docs/TIME_COMPLEXITY.md](docs/TIME_COMPLEXITY.md).

The following scenarios were checked during development:

- Hosting a server and joining with two clients through the main menu.
- Playing from two computers on the same local network and receiving each other's updates while waiting for input.
- Movement penalties, treasure rewards, shared treasure collection, and announcing the winner.
- Undoing the latest move, rejecting another player's undo, and restoring positions, scores, and treasure.
- Goal hints and treasure hints using the current board, including treasure restored by undo.
- Checking map files, generating repeatable mazes, and selecting a board before the first move.
- Rejecting map selection from a non-host or after the match has started.
- Keeping player commands working while a map check waits in the background.
- Reporting invalid requests and map errors, handling disconnects, transferring the host role, and stopping worker threads.

The full local development suite passed 69 automated tests. Six hint tests are stored in the repository. The remaining development tests were kept locally. These results describe the checks performed rather than a guarantee that every possible input has been tested.
