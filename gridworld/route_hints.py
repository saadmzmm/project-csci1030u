"""Read-only route hints for the multiplayer board."""

# The last field is the move from a discovered neighbour BACK to its parent.
NEIGHBOURS = ((-1, 0, "s"), (1, 0, "w"), (0, -1, "d"), (0, 1, "a"))
LABELS = {"w": "UP (W)", "s": "DOWN (S)", "a": "LEFT (A)", "d": "RIGHT (D)"}


def next_step(world, start, target, blocked=None):
    """Search backwards from target. Return the first move from start toward it."""
    visited = {target}
    # Each frame remembers which direction to try when we backtrack to that cell.
    stack = [(target, iter(NEIGHBOURS))]
    while stack:
        cell, directions = stack[-1]
        step = next(directions, None)
        if step is None:
            stack.pop()
            continue
        dr, dc, toward_parent = step
        neighbour = (cell[0] + dr, cell[1] + dc)
        if neighbour == blocked or neighbour in visited or not world.is_valid_position(neighbour):
            continue
        if neighbour == start:
            return toward_parent
        visited.add(neighbour)
        stack.append((neighbour, iter(NEIGHBOURS)))
    return None


def route_hint(world, position, treasure=None):
    start = tuple(position)
    goal = next((r, c) for r, row in enumerate(world.grid)
                for c, tile in enumerate(row) if tile == "G")
    if start == goal:
        raise ValueError("You are already at the goal.")

    if treasure is None:
        direction = next_step(world, start, goal)
        if direction is None:
            raise ValueError("No route to the goal.")
    else:
        if not world.is_valid_position(treasure):
            raise ValueError("Choose a treasure on the board.")
        target = tuple(treasure)
        if world.grid[target[0]][target[1]] != "T":
            raise ValueError("There is no remaining treasure at that position.")
        if start == target:
            raise ValueError("You are already on the selected treasure.")
        # The two legs may reuse cells, so each search has its own visited set.
        direction = next_step(world, start, target, blocked=goal)
        if direction is None:
            raise ValueError("Cannot reach that treasure before the goal.")
        if next_step(world, target, goal) is None:
            raise ValueError("No route from that treasure to the goal.")

    return {"type": "hint", "direction": direction, "message": "Hint: Move " + LABELS[direction]}
