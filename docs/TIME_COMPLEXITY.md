# Time Complexity - Irfan and Saad


## What the symbols mean

- **N** is the number of board cells. A 9 by 9 board has 81 cells.
- **P** is the number of connected players.
- **H** is the number of moves saved in undo history.
- **O(1)** means roughly constant work as the input grows.
- **O(N)** means the work grows roughly in proportion to the board size.
- **O(N squared)** means doubling the number of cells can mean about four times
  the work in the worst case.

These explanations assume ordinary fixed-size player details and average O(1)
checks in Python sets. Waiting for keyboard input, network data, or a lock is
separate from the processing costs below.

## Irfan - Maze generation and map requests

### Backtracking maze generation

**Time: O(N). Memory: O(N).**

The generator first creates a grid of walls. It then opens passages between
unvisited maze cells. Each cell has at most four directions to check. The path
stack remembers where the generator has been. At a dead end, it removes the
latest cell and goes backward instead of starting the whole search again.
Each exploration cell enters and leaves the stack once. Choosing treasure
positions and preparing the finished board also take at most O(N) work.

A larger board therefore needs proportionally more work. Doubling the number of
cells means roughly twice the work. The board, visited set, and stack also grow
with the board size, which explains the O(N) memory use.

**Code:** `generate_maze()` in [maze.py](../gridworld/maze.py).

### Map-job queue

**Add one request: O(1). Take the next request: O(1).**

Adding a request places it at the back of the queue. Taking a request removes
the item at the front. Neither action searches through every waiting request.
The work is roughly the same whether a few or many requests are waiting.
A full queue rejects a new request. An empty queue makes the worker wait.
Those conditions do not mean processing an entire map takes O(1).

**Code:** `submit_job()` and `run()` in [map_jobs.py](../gridworld/networking/map_jobs.py).

### Checking a map

**Worst-case time: O(N squared). Memory: O(N).**

The map worker uses the existing world's map validator. It checks whether the
goal and treasures can be reached. The validator stores visited cells in a
list. Checking whether a cell is already in that list may require looking
through up to N entries. Repeating these checks across N cells can require
N times N work. The visited list and recursive calls use O(N) memory.

This is a separate cost from maze generation. The worker uses this existing
validator to check file maps.

**Code:** `explore_cells()` and `check_reachability()` in [world.py](../gridworld/world.py).

**Irfan's presentation explanation:**

> My maze generator takes O(N) time and memory because it explores cells and
> returns from dead ends without starting over. Adding or removing a queued
> request takes O(1), but completing the request depends on its task. Creating
> a maze takes O(N), while the existing map validator can take O(N squared).

## Saad - Route hints and undo history

### Backtracking route hints

**Time per request: O(N). Memory: O(N).**

The hint code finds the goal and searches backward from the target toward the
player. A visited set prevents repeated exploration within a search. Each
cell has at most four neighboring cells to check. A stack remembers directions
that still need to be tried when a path reaches a dead end.

A goal hint uses one search. A treasure hint can use two searches: one for
reaching the treasure before the goal and another for reaching the goal
afterward. Two O(N) searches still give O(N), not O(N squared). The searches
run one after another rather than repeating a full search for every cell.
Their visited sets and stacks use O(N) memory.

**Code:** `next_step()` and `route_hint()` in [route_hints.py](../gridworld/route_hints.py).

### Undo history

| Action | Time | Why |
|---|---|---|
| Add an already prepared snapshot to the stack | O(1) on average | The program appends one entry to the end of the history list. |
| Remove the latest snapshot | O(1) | The program removes the last entry without searching through earlier moves. |
| Prepare a snapshot before a move | O(N + P) | The program copies the board and every player's position and score. |
| Restore a move and prepare its game update | O(N + P) | The program restores player details and prepares a board-and-player update. This excludes sending the update over the network. |

The stack operations are quick, but preparing the saved copy takes more work.
For example, saving a larger board requires copying more cells. This is why
the complete undo feature should not be described as O(1).

Each saved move keeps a board and player details, using O(N + P) memory.
Keeping H saved moves therefore uses **O(H times (N + P)) memory**. Longer
matches use more history memory.

**Code:** `move()` and `undo()` in [server.py](../gridworld/networking/server.py).

**Saad's presentation explanation:**

> My hint search takes O(N) time and memory because it checks cells without
> repeatedly exploring the same places. A treasure hint performs up to two
> searches, so its growth is still linear. Removing the latest undo entry is
> O(1), but saving the board and players before a move takes O(N + P).

## What threads change

Threads let the game receive updates and process map requests while other work
continues. They improve responsiveness. They do not change maze generation
from O(N) into O(1), and they do not remove the cost of searching a board or
copying a saved game state.
