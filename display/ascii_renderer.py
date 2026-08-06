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
    # 0: Classique (Blanc & Gris)
    {
        "wall": "\033[38;5;255m",   # Blanc
        "block": "\033[38;5;250m",  # Bleue
        "entry": "\033[38;5;202m",  # Orange
        "exit": "\033[38;5;51m",    # cyan
        "path": "\033[38;5;226m",   # Jaune
    },
    # 1: Cyberpunk / Neon (Cyan & Magenta)
    {
        "wall": "\033[38;5;129m",    # Cyan
        "block": "\033[38;5;203m",  # Noir/Gris
        "entry": "\033[38;5;220m",  # Rose/Magenta
        "exit": "\033[38;5;198m",    # Vert fluo
        "path": "\033[38;5;159m",   # Jaune Or
    },
    # 2: INDIGO
    {
        "wall": "\033[38;5;63m",    # Vert fluo
        "block": "\033[38;5;197m",   # Vert foncé
        "entry": "\033[38;5;214m",  # Jaune
        "exit": "\033[38;5;207m",  # Rouge
        "path": "\033[38;5;141m",    # Cyan
    },
    # 3: Lave / Feu (Orange & Rouge)
    {
        "wall": "\033[38;5;208m",   # Orange
        "block": "\033[38;5;88m",   # Rouge foncé
        "entry": "\033[38;5;51m",   # Cyan
        "exit": "\033[38;5;46m",    # Vert
        "path": "\033[38;5;196m",   # Rouge vif
    },
    # 4: Royal
    {
        "wall": "\033[38;5;93m",    # Pourpre Royal
        "block": "\033[38;5;29m",   # Émeraude Profond (non fluo)
        "entry": "\033[38;5;178m",  # Or Vieux
        "exit": "\033[38;5;161m",   # Prune / Rubis
        "path": "\033[38;5;216m",  # Pêche / Saumon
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
                canvas[cy][cx + cell_w] = fill

            if not cell.walls["S"]:
                for i in range(cell_w):
                    canvas[cy + 1][cx + i] = fill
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
    """Animate a solved path being traced through the maze in the
    terminal, revealing one more cell of the path on each frame.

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
    """Open the maze's entry and exit points by removing the
    boundary walls at those cells.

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
        raise ValueError("Entry can not be in the 42 blocks!")


def animate_maze(
        width: int, height: int, entry: tuple[int, int],
        exit: tuple[int, int], seed: int | None, algo: str,
        index: int = 0) -> list[list[Cell]]:
    """Generate a maze step by step, animating each step in the
    terminal as it's built.

    Args:
        width: The number of columns in the grid.
        height: The number of rows in the grid.
        entry: The (x, y) coordinates of the maze's entry point.
        exit: The (x, y) coordinates of the maze's exit point.
        seed: Optional seed for the random number generator, to make
            maze generation reproducible. If None, generation is
            non-deterministic.
        algo: The generation algorithm to use (e.g. "prim" or "dfs").
        index: Starting index for the animation frame counter.
            Defaults to 0.

    Returns:
        The fully generated 2D grid of Cell objects.
    """

    delay: float = 0.03
    grid = generated.generate_grid(width, height)
    apply_pattern(grid, width, height)
    try:
        entry_exit_handler(grid, entry, exit)
        if algo == "DFS":
            print("\033[2J", end="")
            for _ in generated.dfs_maze(grid, width, height, seed):
                print("\033[2H", end="")
                print(render_maze(grid, width, height, entry, exit, index))
                time.sleep(delay)
        else:
            print("\033[2J", end="")
            for _ in generated.prim_maze(grid, width, height, seed):
                print("\033[2H", end="")
                print(render_maze(grid, width, height, entry, exit, index))
                time.sleep(delay)
    except ValueError as error:
        print(error)
        sys.exit(1)
    return grid
