from mazegen import Cell
from mazegen.maze import generate_grid, dfs_maze, prim_maze
from mazegen.pattern import apply_pattern
import time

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
        index: int = 0) -> str:

    pal = PALETTES[index % len(PALETTES)]
    WALL = f"{pal['wall']}█{RESET}"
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
                fill = f"{pal['block']}█{RESET}"
            elif (x, y) == entry:
                fill = f"{pal['entry']}█{RESET}"
            elif (x, y) == exit_pos:
                fill = f"{pal['exit']}█{RESET}"
            else:
                fill = " "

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
        exit: tuple[int, int], seed: int | None, algo: str,
        index: int = 0) -> list[list[Cell]]:
    delay: float = 0.03
    grid = generate_grid(width, height)
    apply_pattern(grid, width, height)

    if algo == "DFS":
        print("\033[2J", end="")
        for _ in dfs_maze(grid, width, height, seed):
            print("\033[2H", end="")
            print(render_maze(grid, width, height, entry, exit, index))
            time.sleep(delay)
    else:
        print("\033[2J", end="")
        for _ in prim_maze(grid, width, height, seed):
            print("\033[2H", end="")
            print(render_maze(grid, width, height, entry, exit, index))
            time.sleep(delay)

    return grid
