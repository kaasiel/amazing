import sys
from .generator import load_config, ConfigLoadError, config_validator
from .generator import convert_conifg, validate_value
import random


opposites: dict[str, str] = {"N": "S", "S": "N", "E": "W", "W": "E"}
direction: dict[str, tuple[int, int]] = {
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
        )
        return validated

    except ConfigLoadError as error:
        print(error)
        sys.exit(1)
    except Exception as error:
        print(f"Validation error: {error}")
        sys.exit(1)


class Cell:
    def __init__(self) -> None:
        self.walls = {"N": 1, "S": 1, "E": 1, "O": 1}
        self.visited = False


def generate_maze(
        width: int, height: int, seed: int | None
        ) -> list[list[Cell]]:

    if seed is not None:
        random.seed(seed)
    grid = [[Cell() for _ in range(width)] for _ in range(height)]

    stack = [(0, 0)]
    grid[0][0].visited = True

    while stack:
        y, x = stack[-1]
        neighbors = []

        for direction, (dy, dx) in direction.items():
            ny, nx = y + dy, x + dx
            if (
                0 <= ny < height
                    and 0 <= nx < width and not grid[ny][nx].visited):
                neighbors.append((direction, ny, nx))

        if neighbors:
            direction, ny, nx = random.choice(neighbors)
            grid[y][x].walls[direction] = False
            grid[ny][nx].walls[opposites[direction]] = False
            grid[ny][nx].visited = True
            stack.append((ny, nx))
        else:
            stack.pop()

    return grid


def solve_maze(grid: list[list[Cell]], height: int, width: int) -> None:
    cell_to_explore: list[Cell] = []
    came_from: dict[tuple[int, int], Cell] = {}

    start_cell: Cell = grid[0][0]
    end_cell: Cell = grid[height - 1][width - 1]

    start_cell.visited = True
    cell_to_explore.append(start_cell)
    came_from[start_cell] = None

    while cell_to_explore:
        current = cell_to_explore.pop(0)
        if current == end_cell:
            break

        for direction, wall in current.walls.items():
            if wall == 1:
                continue
            dx, dy = direction[direction]
            neighbor_x = current.x + dx
            neighbor_y = current.y + dy
            if 0 <= neighbor_x < width and 0 <= neighbor_y < height:
                neighbor = grid[neighbor_x][neighbor_y]
                if neighbor.visited == True:
                    continue
                neighbor.visited = True
                came_from[(neighbor_x, neighbor_y)] = current
                cell_to_explore.append(neighbor)

    path: list[Cell] = []
    current == end_cell

    while current is not None:
            path.append(current)
            current = came_from[(current.x, current.y)]
    path.reverse()
