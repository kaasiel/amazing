import sys
from .load_configs import load_config, ConfigLoadError, config_validator
from .load_configs import convert_conifg, validate_value
import random
from typing import Generator

opposites: dict[str, str] = {"N": "S", "S": "N", "E": "W", "W": "E"}
moves: dict[str, tuple[int, int]] = {
    "N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)
    }


def get_maze_config(filename: str) -> validate_value:
    try:
        first_config = load_config(filename)
        config_validator(first_config)
        config_to_use = convert_conifg(first_config)

        validated = validate_value(
            width=config_to_use["WIDTH"],
            height=config_to_use["HEIGHT"],
            entry=config_to_use["ENTRY"],
            exit_maze=config_to_use["EXIT"],
            output_file=config_to_use["OUTPUT_FILE"],
            perfect=config_to_use.get("PERFECT", True),
            seed=config_to_use.get("SEED"),
            algo=config_to_use.get("ALGO", "DFS")
        )
        return validated

    except ConfigLoadError as error:
        print(error)
        sys.exit(1)
    except Exception as error:
        print(f"Validation error: {error}")
        sys.exit(1)


class Cell:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        self.walls = {"N": True,
                      "S": True,
                      "E": True,
                      "W": True}
        self.visited = False
        self.blocked = False


def generate_grid(width: int, height: int) -> list[list[Cell]]:
    grid = [[Cell(x, y) for y in range(height)] for x in range(width)]
    return grid


def get_unvisited(
        x: int, y: int, grid: list[list[Cell]],
        width: int, height: int) -> list[tuple[str, Cell]]:

    neighbors: list[tuple[str, Cell]] = []

    for direction, (dx, dy) in moves.items():
        nx, ny = x + dx, y + dy
        if 0 <= nx < width and 0 <= ny < height:
            neighbor = grid[nx][ny]
            if not neighbor.visited and not neighbor.blocked:
                neighbors.append((direction, neighbor))

    return neighbors


def remove_wall(
        Current: Cell, direction: str, neighbor: Cell
        ) -> None:
    Current.walls[direction] = False
    neighbor.walls[opposites[direction]] = False


def dfs_maze(
        grid: list[list[Cell]], width: int, height: int,
        seed: int | None) -> Generator[None, None, None]:

    if seed is not None:
        random.seed(seed)
    stack: list[Cell] = []
    start: Cell = grid[0][0]
    start.visited = True
    stack.append(start)

    while stack:
        current = stack[-1]
        neighbor_list = get_unvisited(
            current.x, current.y, grid, width, height)

        if neighbor_list:
            direction, neighbor = random.choice(neighbor_list)
            remove_wall(current, direction, neighbor)
            neighbor.visited = True
            stack.append(neighbor)
        else:
            stack.pop()

        yield


def is_open(grid: list[list[Cell]], x: int, y: int) -> bool:
    for i in range(3):
        for j in range(3):
            cx, cy = x + i, y + j
            cell = grid[cx][cy]

            if i < 2 and cell.walls["E"]:
                return False

            if j < 2 and cell.walls["S"]:
                return False
    return True


def verify_3x3(grid: list[list[Cell]], width: int, height: int) -> bool:

    for x in range(width - 2):
        for y in range(height - 2):
            if is_open(grid, x, y):
                return True
    return False


def unperfect_the_maze(
        grid: list[list[Cell]], width: int, height: int) -> None:
    ratio: float = 0.1
    for x in range(width):
        for y in range(height):
            cell = grid[x][y]
            for direction, (dx, dy) in moves.items():
                if not cell.walls[direction]:
                    continue
                if random.random() >= ratio:
                    continue

                nx, ny = x + dx, y + dy
                if not (0 <= nx < width and 0 <= ny < height):
                    continue

                neighbor = grid[nx][ny]
                remove_wall(cell, direction, neighbor)

                if verify_3x3(grid, width, height):
                    cell.walls[direction] = True
                    neighbor.walls[opposites[direction]] = True


def prim_maze(
        grid: list[list[Cell]], width: int, height: int,
        seed: int | None = None) -> Generator[None, None, None]:

    if seed is not None:
        random.seed(seed)

    start = grid[0][0]
    start.visited = True

    frontier: list[tuple[Cell, str, Cell]] = []

    def add_frontier(cell: Cell) -> None:
        for direction, (dx, dy) in moves.items():
            nx, ny = cell.x + dx, cell.y + dy
            if 0 <= nx < width and 0 <= ny < height:
                neighbor = grid[nx][ny]
                if not neighbor.visited and not neighbor.blocked:
                    frontier.append((cell, direction, neighbor))

    add_frontier(start)

    while frontier:
        index = random.randrange(len(frontier))
        cell, direction, neighbor = frontier.pop(index)

        if not neighbor.visited:
            remove_wall(cell, direction, neighbor)
            neighbor.visited = True
            add_frontier(neighbor)

        yield


# def generate_maze(
#         algo: str,
#         width: int, height: int,
#         perfect: bool = True,
#         seed: int | None = None) -> list[list[Cell]]:
#     from .pattern import apply_pattern
#     grid = generate_grid(width, height)
#     apply_pattern(grid, width, height)
#     if algo == "DFS":
#         for _ in dfs_maze(grid, width, height, seed):
#             pass
#     else:
#         for _ in prim_maze(grid, width, height, seed):
#             pass
#     if not perfect:
#         unperfect_the_maze(grid, width, height)

#     return grid
