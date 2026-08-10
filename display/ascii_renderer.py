"""Ascii_renderer contains all the function related to the Maze animation."""

from mazegen import Cell
from mazegen import MazeGenerator, MOVES
from .pattern import apply_pattern
import time
import sys

generated = MazeGenerator()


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


RESET = "\033[0m"
PALETTES = [
    {
        "wall": "\033[38;5;255m",
        "block": "\033[38;5;250m",
        "entry": "\033[38;5;202m",
        "exit": "\033[38;5;51m",
        "path": "\033[38;5;226m",
    },
    {
        "wall": "\033[38;5;129m",
        "block": "\033[38;5;203m",
        "entry": "\033[38;5;220m",
        "exit": "\033[38;5;198m",
        "path": "\033[38;5;159m",
    },
    {
        "wall": "\033[38;5;63m",
        "block": "\033[38;5;197m",
        "entry": "\033[38;5;214m",
        "exit": "\033[38;5;207m",
        "path": "\033[38;5;141m",
    },
    {
        "wall": "\033[38;5;208m",
        "block": "\033[38;5;88m",
        "entry": "\033[38;5;51m",
        "exit": "\033[38;5;46m",
        "path": "\033[38;5;196m",
    },
    {
        "wall": "\033[38;5;93m",
        "block": "\033[38;5;29m",
        "entry": "\033[38;5;178m",
        "exit": "\033[38;5;161m",
        "path": "\033[38;5;216m",
    },
]


def render_maze(
        grid: list[list[Cell]], width: int, height: int,
        entry: tuple[int, int], exit_pos: tuple[int, int],
        index: int = 0,
        path: list[tuple[int, int]] | None = None) -> str:
    """Render the maze grid as a string.

    Args:
        grid: A 2D grid of Cell objects.
        width: The number of columns in the grid.
        height: The number of rows in the grid.
        entry: The (x, y) coordinates of the maze's entry point.
        exit_pos: The (x, y) coordinates of the maze's exit point.
        index: Optional index of the current generation step, for
            rendering intermediate states during animation. Defaults
            to 0.
        path: Optional list of (x, y) coordinates to highlight as a
            solved path. If None, no path is highlighted.

    Returns:
        A string representation of the rendered maze.
    """
    pal = PALETTES[index % len(PALETTES)]
    WALL = f"{pal['wall']}█{RESET}"
    PATH_FILL = f"{pal['path']}█{RESET}"
    cell_w = 2
    out_h = height * 2 + 1
    out_w = width * (cell_w + 1) + 1

    path_set = set(path) if path else set()

    canvas = [[WALL] * out_w for _ in range(out_h)]

    for x in range(width):
        for y in range(height):
            cell = grid[x][y]
            cy = y * 2 + 1
            cx = x * (cell_w + 1) + 1

            if cell.blocked:
                fill = f"{pal['block']}█{RESET}"
            elif (x, y) == entry:
                fill = f"{pal['entry']}█{RESET}"
            elif (x, y) == exit_pos:
                fill = f"{pal['exit']}█{RESET}"
            elif (x, y) in path_set:
                fill = PATH_FILL
            else:
                fill = " "

            for i in range(cell_w):
                canvas[cy][cx + i] = fill

            if not cell.walls["E"]:
                canvas[cy][cx + cell_w] = " "

            if not cell.walls["S"]:
                for i in range(cell_w):
                    canvas[cy + 1][cx + i] = " "
    if path:
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            dx, dy = x2 - x1, y2 - y1
            if dx == 1 or dx == -1:
                left_x = min(x1, x2)
                cy = y1 * 2 + 1
                cx = left_x * (cell_w + 1) + 1
                canvas[cy][cx + cell_w] = PATH_FILL
            elif dy == 1 or dy == -1:
                top_y = min(y1, y2)
                cy = top_y * 2 + 1
                cx = x1 * (cell_w + 1) + 1
                for i in range(cell_w):
                    canvas[cy + 1][cx + i] = PATH_FILL

    return "\n".join("".join(row) for row in canvas)


def animate_path(
        grid: list[list[Cell]], width: int, height: int,
        entry: tuple[int, int], exit_pos: tuple[int, int],
        path: list[tuple[int, int]],
        index: int = 0, delay: float = 0.05) -> None:
    """Animate the solution of the maze.

    Args:
        grid: A 2D grid of Cell objects.
        width: The number of columns in the grid.
        height: The number of rows in the grid.
        entry: The (x, y) coordinates of the maze's entry point.
        exit_pos: The (x, y) coordinates of the maze's exit point.
        path: The (x, y) coordinates of the solved path to animate.
        index: Current generation step index, for rendering
            intermediate states. Defaults to 0.
        delay: Seconds to pause between animation frames. Defaults
            to 0.05.
    """
    print("\033[2J", end="")
    for i in range(1, len(path) + 1):
        print("\033[2H", end="")
        print(render_maze(
            grid, width, height, entry, exit_pos, index, path[:i]))
        time.sleep(delay)


def entry_exit_handler(
        grid: list[list[Cell]],
        entry: tuple[int, int], exit: tuple[int, int]) -> None:
    """Handle the overlaping of entry and exit with 42 blocks.

    Args:
        grid: A 2D grid of Cell objects.
        entry: The (x, y) coordinates of the maze's entry point.
        exit: The (x, y) coordinates of the maze's exit point.
    """
    e_x, e_y = entry
    o_x, o_y = exit

    if grid[e_x][e_y].blocked:
        raise ValueError("Entry can not be in the 42 blocks!")
    if grid[o_x][o_y].blocked:
        raise ValueError("Exit can not be in the 42 blocks!")


def animate_maze(
        width: int, height: int, entry: tuple[int, int],
        exit_maze: tuple[int, int], seed: int | None, algo: str,
        perfect: bool = True,
        index: int = 0) -> list[list[Cell]]:
    """Animate frame by frame the building of the maze.

    Args:
        width: The number of columns in the grid.
        height: The number of rows in the grid.
        entry: The (x, y) coordinates of the maze's entry point.
        exit_maze: The (x, y) coordinates of the maze's exit point.
        seed: Optional seed for the random number generator, to make
            maze generation reproducible. If None, generation is
            non-deterministic.
        algo: The generation algorithm to use (e.g. "prim" or "dfs").
        perfect: If False, extra walls are removed after generation
            to introduce loops (non-perfect maze). Defaults to True.
        index: Starting index for the animation frame counter.
            Defaults to 0.

    Returns:
        The fully generated 2D grid of Cell objects.
    """
    delay: float = 0.03
    grid = generated.generate_grid(width, height)
    if width >= 7 and height >= 7:
        apply_pattern(grid, width, height)
    else:
        print("Dimentions too small to apply 42 pattern")
    try:
        entry_exit_handler(grid, entry, exit_maze)
        if algo == "DFS":
            print("\033[2J", end="")
            for _ in generated.dfs_maze(grid, width, height, seed):
                print("\033[2H", end="")
                print(render_maze(
                    grid, width, height, entry, exit_maze, index))
                time.sleep(delay)
            if not perfect:
                print("\033[2H", end="")
                print("\033[2J", end="")
                generated.unperfect_the_maze(grid, width, height)
                print(render_maze(
                    grid, width, height, entry, exit_maze, index))
        else:
            print("\033[2J", end="")
            for _ in generated.prim_maze(grid, width, height, seed):
                print("\033[2H", end="")
                print(render_maze(
                    grid, width, height, entry, exit_maze, index))
                time.sleep(delay)
            if not perfect:
                print("\033[2H", end="")
                print("\033[2J", end="")
                generated.unperfect_the_maze(grid, width, height)
                print(render_maze(
                        grid, width, height, entry, exit_maze, index))
    except Exception as error:
        print(error)
        sys.exit(1)
    return grid
