from mazegen import Cell
from mazegen.maze import generate_grid, dfs_maze
from mazegen.pattern import apply_pattern
import time
RESET = "\033[0m"
BLOCK_COLOR = "\033[48;5;250m"
WALL_COLOR = "\033[38;5;255m"
ENTRY_COLOR = "\033[48;5;202m"
EXIT_COLOR = "\033[48;5;21m"
WALL = f"{WALL_COLOR}█{RESET}"
PATH = " "


def render_maze(
        grid: list[list[Cell]], width: int, height: int,
        entry: tuple[int, int], exit_pos: tuple[int, int]) -> str:

    cell_w = 2
    out_h = height * 2 + 1
    out_w = width * (cell_w + 1) + 1

    canvas = [[WALL] * out_w for _ in range(out_h)]

    for x in range(width):
        for y in range(height):
            cell = grid[x][y]
            cy = y * 2 + 1
            cx = x * (cell_w + 1) + 1

            if cell.blocked:
                fill = f"{BLOCK_COLOR} {RESET}"
            elif (x, y) == entry:
                fill = f"{ENTRY_COLOR} {RESET}"
            elif (x, y) == exit_pos:
                fill = f"{EXIT_COLOR} {RESET}"
            else:
                fill = PATH

            for i in range(cell_w):
                canvas[cy][cx + i] = fill

            if not cell.walls["E"]:
                canvas[cy][cx + cell_w] = fill

            if not cell.walls["S"]:
                for i in range(cell_w):
                    canvas[cy + 1][cx + i] = fill

    return "\n".join("".join(row) for row in canvas)


def animate_maze(
        width: int, height: int, entry: tuple[int, int],
        exit: tuple[int, int]):
    delay: float = 0.03
    grid = generate_grid(width, height)
    apply_pattern(grid, width, height)

    print("\033[2J", end="")
    for _ in dfs_maze(grid, width, height, seed=None):
        print("\033[2H", end="")
        print(render_maze(grid, width, height, entry, exit))
        time.sleep(delay)

    return grid
