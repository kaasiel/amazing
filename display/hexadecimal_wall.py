from mazegen import Cell
from mazegen.maze import moves

RESET = "\033[0m"
COLOR_PATH = "\033[93m"    # yellow  - cells the path crosses
COLOR_ENTRY = "\033[92m"   # green   - starting cell
COLOR_EXIT = "\033[91m"


def hexadecimal_wall(cell: Cell) -> str:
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
    hex_lines: list[str] = []

    for y in range(height):
        line = "".join(hexadecimal_wall(grid[x][y]) for x in range(width))
        hex_lines.append(line)

    return hex_lines


def path_cells_from_directions(
        entry: tuple[int, int], directions: list[str]
        ) -> list[tuple[int, int]]:
    x, y = entry
    cells: list[tuple[int, int]] = [(x, y)]
    for d in directions:
        dx, dy = moves[d]
        x, y = x + dx, y + dy
        cells.append((x, y))
    return cells


def render_path(
        grid: list[list[Cell]],
        width: int,
        height: int,
        entry: tuple[int, int],
        directions: list[str]) -> None:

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
