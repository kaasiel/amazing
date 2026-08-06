"""Represent the maze into a hexadecimal wall."""

from mazegen import Cell
from mazegen import MOVES


RESET = "\033[0m"
COLOR_PATH = "\033[93m"
COLOR_ENTRY = "\033[92m"
COLOR_EXIT = "\033[91m"


def hexadecimal_wall(cell: Cell) -> str:
    """OR each value with 1 and format the result as uppercase hexadecimal.

    Args:
        cell: A cell object holding wall values.

    Returns:
        Corresponding value OR'd with 1, formatted as uppercase hexadecimal
        with no 'Ox' prefix.
    """
    value: int = 0
    if cell.walls["N"]:
        value |= 1
    if cell.walls["E"]:
        value |= 2
    if cell.walls["S"]:
        value |= 4
    if cell.walls["W"]:
        value |= 8
    return format(value, "X")


def convert_grid_to_hex(
        grid: list[list[Cell]], width: int, height: int) -> list[str]:
    """Convert each cell's wall value in a grid to uppercase hexadecimal.

    Iterates over each row and column in the grid, using height and width as
    bounds, and applies hexadecimal_wall() to each cell's wall value, and
    joins each row's results into a single string..

    Args:
        grid: A 2D grid of Cell objects, each holding wall values to convert.
        width: The number of columns in the grid.
        height: The number of rows in the grid.

    Returns:
        List of strings, one per row, where each string is theconcatenation
        of the uppercase hex wall values for that row.
    """
    hex_lines: list[str] = []

    for y in range(height):
        line = "".join(hexadecimal_wall(grid[x][y]) for x in range(width))
        hex_lines.append(line)

    return hex_lines


def path_cells_from_directions(
        entry: tuple[int, int], directions: list[str]
        ) -> list[tuple[int, int]]:
    """Compute the sequence of grid cells visited along a path.

    Starting from the entry point, applies each direction in order to
    derive the coordinates of every cell traversed.

    Args:
        entry: The (x, y) coordinates of the path's starting cell.
        directions: A sequence of directions describing the path
            taken from the entry point.

    Returns:
        A list of (x, y) coordinates, one for each cell visited,
        starting with entry and including every cell reached after
        applying each direction.
    """

    x, y = entry
    cells: list[tuple[int, int]] = [(x, y)]
    for d in directions:
        dx, dy = MOVES[d]
        x, y = x + dx, y + dy
        cells.append((x, y))
    return cells


def render_path(
        grid: list[list[Cell]],
        width: int,
        height: int,
        entry: tuple[int, int],
        directions: list[str]) -> None:
    """Print the maze grid, highlighting the cells along a given path.

    Each cell is printed as a hexadecimal digit representing its
    walls. Cells that lie on the path (derived from the entry point
    and a sequence of directions) are printed in color.

    Args:
        grid: A 2D grid of Cell objects.
        width: The number of columns in the grid.
        height: The number of rows in the grid.
        entry: The (x, y) coordinates of the path's starting cell.
        directions: A sequence of directions describing the path
            taken from the entry point.
    """
    path_set = set(path_cells_from_directions(entry, directions))

    for y in range(height):
        line = ""
        for x in range(width):
            digit = hexadecimal_wall(grid[x][y])

            if (x, y) in path_set:
                line += f"{COLOR_PATH}{digit}{RESET}"
            else:
                line += digit

        print(line)
