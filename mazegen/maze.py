import sys
from mazegen import load_config, ConfigLoadError, config_validator
from mazegen import convert_config, Validate_value
import random
from typing import Generator


opposites: dict[str, str] = {"N": "S", "S": "N", "E": "W", "W": "E"}
moves: dict[str, tuple[int, int]] = {
    "N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)
    }


def get_maze_config(filename: str) -> Validate_value:
    """Get the config needed to generate the maze.

    Load, validate and convert the config values. 

    Args:
        filename: Path to a .txt file containing configuration in
        key=value format, one pair per line.
        
    Returns:
        A validated Validate_value instance containing the 
        loaded config. 

    Raises:
        ConfigLoadError: If the file can't be loaded or contains invalid
            key=value formatting.
        ValidationError: If a configuration value fails model validation.
    """

    try:
        first_config = load_config(filename)
        config_validator(first_config)
        config_to_use = convert_config(first_config)

        validated = Validate_value(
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
    """A single cell in the maze grid, tracking its position and state.

    Attributes:
        x: Row coordinate of the cell.
        y: Column coordinate of the cell.
        walls: Dict mapping each direction ("N", "S", "E", "W") to a bool,
            True if a wall is present on that side.
        visited: True if the cell has been visited, False otherwise.
        blocked: True if the cell is blocked, False otherwise.
    """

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
    """Generate a width x height grid of cells.

    Args:
        width: The number of columns in the grid.
        height: The number of rows in the grid.

    Returns:
           A 2D grid of Cell objects, with height rows and width columns.
    """
    grid = [[Cell(x, y) for y in range(height)] for x in range(width)]
    return grid


def get_unvisited(
        x: int, y: int, grid: list[list[Cell]],
        width: int, height: int) -> list[tuple[str, Cell]]:
    """
    Args:
        x: Row coordinate of the cell.
        y: Column coordinate of the cell.
        grid: A 2D grid of Cell objects.
        width: The number of columns in the grid.
        height: The number of rows in the grid.

    Returns:

    """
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
    """ 
    Args:
        Current:
        Direction:
        Neighbor:
    """
    Current.walls[direction] = False
    neighbor.walls[opposites[direction]] = False


def dfs_maze(
        grid: list[list[Cell]], width: int, height: int,
        seed: int | None) -> Generator[None, None, None]:
    """
    Args:
        grid: A 2D grid of Cell objects.
        width: The number of columns in the grid.
        height: The number of rows in the grid.
        seed:
    
    Returns:

    """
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
    """
    Args:
        grid: A 2D grid of Cell objects.
        x: Row coordinate of the cell.
        y: Column coordinate of the cell.

    Returns:

    """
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
    """
    Args:
        grid: A 2D grid of Cell objects.
        width: The number of columns in the grid.
        height: The number of rows in the grid.

    Returns:

    """
    for x in range(width - 2):
        for y in range(height - 2):
            if is_open(grid, x, y):
                return True
    return False


def unperfect_the_maze(
        grid: list[list[Cell]], width: int, height: int) -> None:
    """
    Args:
        grid: A 2D grid of Cell objects.
        width: The number of columns in the grid.
        height: The number of rows in the grid.
    """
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
    """
    Args:
        grid: A 2D grid of Cell objects.
        width: The number of columns in the grid.
        height: The number of rows in the grid.
        
    Returns:
    
    """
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
