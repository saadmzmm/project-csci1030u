# Generate a maze by exploring cells and backtracking from dead ends

import argparse
import json
from pathlib import Path
import random

from gridworld.world import World


def validate_dimension(size):
    # Small odd dimensions leave room for walls between passages
    if type(size) is not int:
        raise ValueError("Maze dimensions must be integers.")

    if size < 5:
        raise ValueError("Maze dimensions must be at least 5.")

    if size > 31:
        raise ValueError("Maze dimensions must be at most 31.")

    if size % 2 == 0:
        raise ValueError("Maze dimensions must be odd.")


def validate_maze_options(rows, columns, seed, treasure_count):
    # Check each setting before building the maze
    validate_dimension(rows)
    validate_dimension(columns)

    if seed is not None:

        if type(seed) is not int:
            raise ValueError("The seed must be an integer.")

    if type(treasure_count) is not int:
        raise ValueError("The treasure count must be an integer.")

    if treasure_count < 0:
        raise ValueError("The treasure count cannot be negative.")

    cell_rows = (rows - 1) // 2
    cell_columns = (columns - 1) // 2
    cell_count = cell_rows * cell_columns
    open_cell_count = cell_count * 2 - 1
    available_treasure_spaces = open_cell_count - 2

    if treasure_count > available_treasure_spaces:
        raise ValueError("There are too many treasures for this maze.")


def create_wall_grid(rows, columns):
    # Give each row its own list so changing one row cannot change another
    grid = []
    for _ in range(rows):
        wall_row = ["#"] * columns
        grid.append(wall_row)
    return grid


def find_unvisited_neighbors(position, rows, columns, visited):
    # Look two squares away because one wall separates neighboring cells
    row, column = position
    directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]
    neighbors = []

    for row_step, column_step in directions:
        next_row = row + row_step
        next_column = column + column_step

        if next_row <= 0:
            continue

        if next_row >= rows - 1:
            continue

        if next_column <= 0:
            continue

        if next_column >= columns - 1:
            continue

        next_position = (next_row, next_column)

        if next_position in visited:
            continue

        neighbors.append(next_position)

    return neighbors


def carve_passage(grid, current_position, next_position):
    # Open the new cell and the wall halfway between the two cells
    current_row, current_column = current_position
    next_row, next_column = next_position
    wall_row = (current_row + next_row) // 2
    wall_column = (current_column + next_column) // 2

    grid[wall_row][wall_column] = "."
    grid[next_row][next_column] = "."

    return wall_row, wall_column


def place_treasures(grid, open_cells, start, goal, treasure_count, random_generator):
    # Keep the start and goal free of treasure
    treasure_spaces = []

    for position in open_cells:

        if position == start:
            continue

        if position == goal:
            continue

        treasure_spaces.append(position)

    chosen_spaces = random_generator.sample(treasure_spaces, treasure_count)

    for row, column in chosen_spaces:
        grid[row][column] = "T"


def generate_maze(rows=9, columns=9, seed=None, treasure_count=3):

    # Prepare a board and a repeatable random generator
    validate_maze_options(rows, columns, seed, treasure_count)
    random_generator = random.Random(seed)
    grid = create_wall_grid(rows, columns)

    start = (1, 1)
    grid[1][1] = "."
    visited = {start}
    open_cells = [start]
    path_stack = [start]
    goal = start
    longest_path_length = 1

    # Explore from the most recent cell on the stack
    while path_stack:
        current_position = path_stack[-1]
        neighbors = find_unvisited_neighbors(current_position, rows, columns, visited)

        if not neighbors:
            # This dead end is finished so return to the previous cell
            path_stack.pop()
            continue

        next_position = random_generator.choice(neighbors)
        wall_position = carve_passage(grid, current_position, next_position)

        visited.add(next_position)
        open_cells.append(wall_position)
        open_cells.append(next_position)
        path_stack.append(next_position)

        # A farthest cell is a leaf so the goal does not block other treasures
        current_path_length = len(path_stack)

        if current_path_length > longest_path_length:
            longest_path_length = current_path_length
            goal = next_position

    # Finish the board after all passages have been carved
    goal_row, goal_column = goal
    grid[goal_row][goal_column] = "G"
    place_treasures(grid, open_cells, start, goal, treasure_count, random_generator)

    world = World()
    world.setup(grid, list(start))
    return world.get_data()


def main(argv=None):
    # Print a generated map as JSON for inspection or redirection to a file
    parser = argparse.ArgumentParser(description="Generate a backtracking maze")
    parser.add_argument("--rows", type=int, default=9)
    parser.add_argument("--columns", type=int, default=9)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--treasures", type=int, default=3)
    parser.add_argument("--output", help="Optional JSON map file to write")
    arguments = parser.parse_args(argv)

    try:
        world_data = generate_maze(
            rows=arguments.rows,
            columns=arguments.columns,
            seed=arguments.seed,
            treasure_count=arguments.treasures,
        )
    except ValueError as error:
        parser.error(str(error))

    json_text = json.dumps(world_data, indent=2)

    if arguments.output is None:
        print(json_text)
    else:
        output_path = Path(arguments.output)
        output_text = json_text + "\n"

        try:
            output_path.write_text(output_text, encoding="utf-8")
        except OSError as error:
            parser.error(str(error))

        print(f"Maze saved to {arguments.output}")


if __name__ == "__main__":
    main()
