# Backtracking maze generation

`gridworld/maze.py` builds a maze using iterative depth-first backtracking.
It returns the existing `World.get_data()` format with a grid and start position.

## Try it without a server

Print a repeatable maze as JSON:

```powershell
python -m gridworld.maze --rows 9 --columns 9 --seed 42
```

Save a map and play it with the original local game:

```powershell
python -m gridworld.maze --rows 9 --columns 9 --seed 42 --output data/maps/generated.json
python main.py --map-file data/maps/generated.json
```

The output directory must exist. The generator writes the named file when
`--output` is supplied. Without that option it only prints JSON.

## Algorithm

1. Fill the grid with walls and open the starting cell at `[1, 1]`.
2. Keep the current exploration path in a stack and visited cells in a set.
3. Randomly choose an unvisited cell two squares away.
4. Open that cell and the wall separating it from the current cell.
5. Push the new cell onto the path.
6. If no unvisited neighbor remains then pop the path to backtrack.
7. Stop when the path is empty.
8. Place the goal at a farthest discovered cell and place treasures on other open cells.

Each new cell connects to the existing maze through one passage. This creates
a connected tree rather than disconnected regions or loops. The goal is a leaf
so reaching a treasure never requires passing through the goal first.

The algorithm backtracks with an explicit stack rather than recursive calls.
A local `random.Random(seed)` makes generation reproducible without changing
the application's global random state.

## Options and complexity

- Rows and columns must be odd integers from 5 through 31.
- Seed must be an integer when supplied.
- Treasure count defaults to 3 and must fit on open cells excluding start and goal.
- `--treasures 0` creates a maze without treasures.

Let N be the number of grid cells. Initializing the grid is O(N). Each maze cell
is visited once and has at most four neighbors to examine. Backtracking and
treasure placement also take O(N) total time. Generation therefore takes O(N)
time and O(N) extra space. This assumes ordinary average-case set operations.

This analysis covers generation and structural validation. The existing
`World.check_reachability()` uses visited lists and can take O(N²). File-map
loading still uses that separate validation algorithm.

Run the generator tests with:

```powershell
python -m unittest discover -s tests -p test_maze.py -v
```
