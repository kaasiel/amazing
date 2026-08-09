*This project has been created as part of the 42 curriculum by belaindr, vrahariv.*

# A-Maze-ing

## Description

**A-Maze-ing** is a maze generator and solver that runs in the terminal. It builds a maze cell by cell, animates the construction live using ASCII art and ANSI colors, carves out a "42" logo pattern inside the grid, solves the maze to find the shortest path from the entry to the exit, and can also export the maze as a hexadecimal wall representation.

The project relies on three classic graph/search algorithms:

- **DFS (Depth-First Search)** — used to *generate* the maze. Starting from one cell, it keeps digging forward into a random unvisited neighbor, going as deep as possible, and only backs up (backtracks) when it hits a dead end. In a maze this produces long, winding corridors with few dead ends near the path.
- **Prim's algorithm** — the second maze generation method. Instead of digging one long path, it grows the maze outward from a starting cell: at every step it looks at all the unvisited cells bordering the maze so far (the "frontier") and randomly picks one to connect. This tends to produce more branching, evenly spread-out mazes compared to DFS.
- **BFS (Breadth-First Search)** — used to *solve* the maze. It explores the grid level by level (all cells one step away, then all cells two steps away, and so on) instead of going deep first. This guarantees that the first time it reaches the exit, it has found the shortest possible path from the entry.

### How the animation works

Both maze-generation algorithms (`dfs_maze` and `prim_maze`) are written as Python **generators**: instead of building the whole maze in one go, they carve a single wall and then `yield`, pausing execution and handing control back to the caller. The display loop repeatedly resumes the generator, and after every single step it:

1. Redraws the maze as an ASCII grid (`render_maze`), turning each cell's walls into block characters (`█`) with colors from a palette (walls, entry, exit, path, "42" blocks).
2. Moves the terminal cursor back to the top and reprints the grid using ANSI escape codes (`\033[2J` to clear, `\033[2H` to reposition the cursor), instead of scrolling the terminal.
3. Waits a small delay (`time.sleep`) before the next step.

The result is a stop-motion style animation where you watch the maze being carved out wall by wall in real time. The same technique is reused to animate the solution path being revealed cell by cell (`animate_path`).

## Instructions

The project ships with a `Makefile` that wraps the common commands.

```bash
# install dependencies (pip, from requirements.txt)
make install

# run the program with the default config.txt
make run

# run the program under Python's debugger
make debug

# run linters (flake8 + mypy)
make lint
make lint-strict

# remove Python/tooling cache files
make clean

# also remove build artifacts
make fclean

# fclean + reinstall
make re
```

You can also run it manually once dependencies are installed:

```bash
python3 a_maze_ing.py <config.txt>
```

### Configuration file

The maze is configured through a `key=value` text file (see `config.txt`). Mandatory keys: `WIDTH`, `HEIGHT`, `ENTRY`, `EXIT`, `OUTPUT_FILE`, `PERFECT`. Optional keys: `SEED` (for a reproducible maze) and `ALGO` (`DFS` or `PRIM`).

```
WIDTH=20
HEIGHT=20
ENTRY=1,1
EXIT=19,19
OUTPUT_FILE=mazepath.txt
PERFECT=true
```

Once the maze is generated and solved, an `output_maze.txt` file is written containing the hexadecimal wall representation of the maze, the entry/exit coordinates, and the solution path. During execution, an interactive menu lets you regenerate the maze, show/hide the solution path, rotate the color palette, and switch between DFS and Prim generation.

## Reusable module (`mazegen`)

The maze-generation logic is decoupled from the terminal app and packaged as a standalone module, `mazegen`, so it can be reused in another project independently of the CLI, the config file, or the ASCII renderer. It is built as a pip-installable package (`mazegen-*.whl` / `.tar.gz`, at the root of this repository, built from `pyproject.toml`).

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

### Basic usage

```python
from mazegen import MazeGenerator

mg = MazeGenerator()

width, height = 10, 10
grid = mg.generate_grid(width, height)

# dfs_maze / prim_maze are generators: each step yields once a wall is
# carved, which is what lets the CLI animate the build. To build the
# whole maze at once, just exhaust the generator:
for _ in mg.dfs_maze(grid, width, height, seed=42):
    pass
```

### Custom parameters

- `generate_grid(width, height)` — grid size.
- `dfs_maze(grid, width, height, seed)` / `prim_maze(grid, width, height, seed)` — pick the generation algorithm; `seed` makes the maze reproducible (`None` for a random one each run).
- `unperfect_the_maze(grid, width, height)` — optional, removes extra walls to introduce loops (non-perfect maze), while still avoiding 3x3+ open areas.

### Accessing the generated structure and a solution

The maze is returned as a `grid: list[list[Cell]]`. Each `Cell` has `x`, `y`, and a `walls` dict (`{"N": bool, "S": bool, "E": bool, "W": bool}`, `True` meaning the wall is closed):

```python
grid[0][0].walls  # e.g. {'N': True, 'S': False, 'E': True, 'W': True}
```

The shortest path between two cells is obtained with `solve_maze`, which returns a list of `"N"/"E"/"S"/"W"` moves:

```python
path = mg.solve_maze(grid, height, width, entry=(0, 0), exit_=(width - 1, height - 1))
print("".join(path))  # e.g. "SSENNESS..."
```

Note that this in-memory `Cell`-based structure is not the same format as the `output_maze.txt` hexadecimal file written by the CLI — that conversion is handled separately by `display/hexadecimal_wall.py`.

## Project management

- **Roles**: 
*belaindr* was the group lead and took charge of the research/algorithm side, the ASCII printing, and the frame-by-frame animation. Beyond the file-by-file split listed under Contributors, this was the main division of work between the two members.
*vrahariv* role was in debugging and doing the documentation of th eentire project, she made sure all varaible was in the right place and all the converter worked fine.
- **Planning and how it evolved**: the initial plan was to use MLX with 2D pixel-art assets for the visual rendering. As the deadline approached, the team dropped MLX in favor of a simpler terminal-based ASCII renderer to make sure a working, polishable version could be delivered in time.
- **What worked well / what could be improved**: the ASCII rendering works and delivers the required animation and interactivity, but it still has a few bugs that a graphical MLX renderer would likely avoid or make easier to fix.
- **Tools used**: Claude was used specifically to research and compare maze-generation algorithms, and to research frame-by-frame animation techniques for the terminal renderer (see AI usage above).

## Resources

- [Codeacademy — Depth-First Search (DFS) Algorithm Explained](https://www.codecademy.com/article/depth-first-search-dfs-algorithm) — overview of DFS-based ("recursive backtracker") and Prim's-algorithm-based maze generation.
- [Red Blob Games — Maze Generation](https://www.redblobgames.com/) — visual, interactive explanations of maze algorithms.
- [freeCodeCamp — Prim's algorithm](https://www.freecodecamp.org/news/prims-algorithm-explained-with-pseudocode/) — the original minimum-spanning-tree algorithm this project's generator is adapted from.
- [Programiz — Breadth-first search](https://www.programiz.com/dsa/graph-bfs) — reference for the shortest-path solver.
- [Pydantic documentation](https://docs.pydantic.dev/) — used for configuration validation.
- [ANSI escape code reference](https://www.dev-toolbox.tech/tools/ansi-color-reference) — used for the terminal colors and cursor control behind the animation.

### AI usage

AI (Claude) was used as a learning assistant during development — for example to help discuss algorithmic trade-offs (DFS vs. Prim's for maze generation) and to understand some core concept durimg the development. All core logic (maze generation, solving, rendering, and configuration handling) was designed and written by the project's contributors.

## Contributors

- **belaindr** — DFS maze generation, Prim's maze generation, the configuration loader (`load_configs.py`), and the `display`, the `Makefile` module (rendering and animation) with the exception of the hexadecimal wall conversion.
- **vrahariv** — the hexadecimal wall conversion (`hexadecimal_wall.py`),  the maze solver,the data conversion in (`load_configs.py`) and the main entry point (`a_maze_ing.py`).

## Technical choices

- **Python generators** for the maze-building algorithms, so each carving step can be paused and rendered independently — this is what makes the live animation possible without rewriting the algorithms around a rendering callback.
- **Pydantic** for strict configuration validation (types, bounds, coordinate consistency) with clear error messages instead of silent failures.
- **ANSI escape sequences** for in-place terminal redraw and colored output, avoiding external UI/animation libraries.
- **Type hints** throughout the codebase, checked with `mypy`, plus `flake8` for style — both wired into the `Makefile` (`make lint` / `make lint-strict`).
- A hardcoded **"42" pattern** carved into the grid as blocked cells, purely as a nod to the school.

## Feature list

- Two maze generation algorithms (DFS and Prim's), switchable at runtime.
- Live ASCII animation of maze generation and of the solution path being revealed.
- Shortest-path solving via BFS.
- Multiple color palettes, rotatable at runtime.
- Reproducible mazes via an optional random seed.
- Export of the maze to a hexadecimal wall-encoding text file, along with entry/exit coordinates and the solution path.