"""Grid-based maze generation and manipulation.

Provides the MazeGenerator class, which builds mazes using randomized
Prim's algorithm or randomized depth-first search (recursive
backtracking), and can "unperfect" a generated maze by introducing
loops while avoiding overly large open areas.
"""

import random
from typing import Generator
from collections import deque

OPPOSITES: dict[str, str] = {"N": "S", "S": "N", "E": "W", "W": "E"}
MOVES: dict[str, tuple[int, int]] = {
    "N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)
    }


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
        """Initialize a Cell with coordinates, walls, and default state.

        Args:
            x: The column index of the cell in the grid.
            y: The row index of the cell in the grid.
        """
        self.x = x
        self.y = y
        self.walls = {"N": True,
                      "S": True,
                      "E": True,
                      "W": True}
        self.visited = False
        self.blocked = False


class MazeGenerator:
    """Generates and manipulates grid-based mazes.

    Builds a maze using either randomized Prim's algorithm or
    randomized depth-first search (recursive backtracking); both are
    implemented as generators so the maze can be built and animated
    step by step. Also supports "unperfecting" a generated maze by
    randomly removing extra walls to introduce loops, while avoiding
    overly large open areas.
    """

    def __init__(self) -> None:
        """Initialize self in Mazegenerator."""
        pass

    def generate_grid(self, width: int, height: int) -> list[list[Cell]]:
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
            self,
            x: int, y: int, grid: list[list[Cell]],
            width: int, height: int) -> list[tuple[str, Cell]]:
        """Find all unvisited neighboring cells of the cell at (x, y).

        Args:
            x: Row coordinate of the cell.
            y: Column coordinate of the cell.
            grid: A 2D grid of Cell objects.
            width: The number of columns in the grid.
            height: The number of rows in the grid.

        Returns:
            A list of (direction, cell) pairs, one for each neighboring
            cell that has not yet been visited and lies within the grid
            bounds.
        """
        neighbors: list[tuple[str, Cell]] = []

        for direction, (dx, dy) in MOVES.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height:
                neighbor = grid[nx][ny]
                if not neighbor.visited and not neighbor.blocked:
                    neighbors.append((direction, neighbor))

        return neighbors

    def remove_wall(
            self, Current: Cell, direction: str, neighbor: Cell) -> None:
        """Remove the wall between two adjacent cells on both sides.

        Args:
            Current: The current cell.
            direction: The direction from Current to neighbor (e.g. "N",
                "S", "E", "W").
            neighbor: The cell adjacent to Current in the given direction.
        """
        Current.walls[direction] = False
        neighbor.walls[OPPOSITES[direction]] = False

    def dfs_maze(
            self, grid: list[list[Cell]], width: int, height: int,
            seed: int | None) -> Generator[None, None, None]:
        """Generate a maze using randomized depth-first search (DFS).

        removing walls as it visits each cell.
        Yields after each step so the generation can be animated.

        Args:
            grid: A 2D grid of Cell objects.
            width: The number of columns in the grid.
            height: The number of rows in the grid.
            seed: Optional seed for reproducible generation.

        Yields:
            None after each step of the algorithm.
        """
        if seed is not None:
            random.seed(seed)
        stack: list[Cell] = []
        start: Cell = grid[0][0]
        start.visited = True
        stack.append(start)

        while stack:
            current = stack[-1]
            neighbor_list = self.get_unvisited(
                current.x, current.y, grid, width, height)

            if neighbor_list:
                direction, neighbor = random.choice(neighbor_list)
                self.remove_wall(current, direction, neighbor)
                neighbor.visited = True
                stack.append(neighbor)
            else:
                stack.pop()

            yield

    def is_open(self, grid: list[list[Cell]], x: int, y: int) -> bool:
        """Check 3x3 block of cells starting at (x, y).

        verify that the 3x3 are has no internal walls between them,
        forming a single open area.

        Args:
            grid: A 2D grid of Cell objects.
            x: Row coordinate of the cell.
            y: Column coordinate of the cell.

        Returns:
            True if all cells in the 3x3 block are mutually connected
            (no walls between them), False otherwise.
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

    def verify_3x3(
            self, grid: list[list[Cell]], width: int, height: int) -> bool:
        """Check whether the grid contains any fully open 3x3 area.

        Args:
            grid: A 2D grid of Cell objects.
            width: The number of columns in the grid.
            height: The number of rows in the grid.

        Returns:
            True if a 3x3 open area exists anywhere in the grid, False
            otherwise.
        """
        for x in range(width - 2):
            for y in range(height - 2):
                if self.is_open(grid, x, y):
                    return True
        return False

    def unperfect_the_maze(
            self, grid: list[list[Cell]], width: int, height: int) -> None:
        """Remove extra walls to mane the maze not perfect.

        Randomly removes some walls from a perfect maze to introduce
        loops, turning it into an imperfect maze. Each wall has
        a small chance of being removed, unless doing so would create a
        fully open 3x3 area, in which case the wall is restored.

        Args:
            grid: A 2D grid of Cell objects.
            width: The number of columns in the grid.
            height: The number of rows in the grid.
        """
        ratio: float = 0.3
        for x in range(width):
            for y in range(height):
                cell = grid[x][y]
                if cell.blocked:
                    continue
                for direction, (dx, dy) in MOVES.items():
                    if not cell.walls[direction]:
                        continue
                    if random.random() >= ratio:
                        continue

                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < width and 0 <= ny < height):
                        continue

                    neighbor = grid[nx][ny]
                    if neighbor.blocked:
                        continue
                    self.remove_wall(cell, direction, neighbor)

                    if self.verify_3x3(grid, width, height):
                        cell.walls[direction] = True
                        neighbor.walls[OPPOSITES[direction]] = True

    def prim_maze(
            self, grid: list[list[Cell]], width: int, height: int,
            seed: int | None = None) -> Generator[None, None, None]:
        """Generate a maze in-place using randomized Prim's algorithm.

        This is a generator so that each step of the algorithm can be
        yielded individually, rather than computing the entire maze
        before returning.

        Args:
            grid: A 2D grid of Cell objects.
            width: The number of columns in the grid.
            height: The number of rows in the grid.
            seed: Optional seed for the random number generator, to make
                maze generation reproducible. If None, generation is
                non-deterministic.

        Yields:
            None after each step of the algorithm (e.g. each time a wall
            is removed), allowing the caller to observe the maze being
            built incrementally.
        """
        if seed is not None:
            random.seed(seed)

        start = grid[0][0]
        start.visited = True

        frontier: list[tuple[Cell, str, Cell]] = []

        def add_frontier(cell: Cell) -> None:
            for direction, (dx, dy) in MOVES.items():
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
                self.remove_wall(cell, direction, neighbor)
                neighbor.visited = True
                add_frontier(neighbor)

            yield

    def solve_maze(self,
                   grid: list[list[Cell]],
                   height: int,
                   width: int,
                   entry: tuple[int, int],
                   exit_: tuple[int, int]) -> list[str]:
        """Find the shortest path from entry to exit using BFS.

        Args:
            grid: A 2D grid of Cell objects representing the maze layout.
            width: The number of columns in the grid.
            entry: Entry coordinates  (x, y)
            exit_: Exit coordinates (x, y)

        Returns:
            A list of directions ("N", "E", "S", "W") representing
        the shortest path from entry to exit.
        """
        for row in grid:
            for cell in row:
                cell.visited = False

        cell_to_explore: deque[Cell] = deque()
        came_from: dict[tuple[int, int], Cell | None] = {}
        current: Cell | None
        start_x, start_y = entry
        end_x, end_y = exit_

        start_cell: Cell = grid[start_x][start_y]
        end_cell: Cell = grid[end_x][end_y]

        start_cell.visited = True
        cell_to_explore.append(start_cell)
        came_from[(start_cell.x, start_cell.y)] = None

        while cell_to_explore:
            current = cell_to_explore.popleft()
            if current == end_cell:
                break

            for direction, wall in current.walls.items():
                if wall == 1:
                    continue

                dx, dy = MOVES[direction]
                neighbor_x = current.x + dx
                neighbor_y = current.y + dy

                if 0 <= neighbor_x < width and 0 <= neighbor_y < height:
                    neighbor = grid[neighbor_x][neighbor_y]
                    if neighbor.visited:
                        continue

                    neighbor.visited = True
                    came_from[(neighbor_x, neighbor_y)] = current
                    cell_to_explore.append(neighbor)

        if not end_cell.visited:
            return []

        path: list[Cell] = []
        current = end_cell

        while current is not None:
            path.append(current)
            current = came_from[(current.x, current.y)]
        path.reverse()

        offset_to_direction = {v: k for k, v in MOVES.items()}
        directions: list[str] = []
        for i in range(len(path) - 1):
            a, b = path[i], path[i + 1]
            dx = b.x - a.x
            dy = b.y - a.y
            directions.append(offset_to_direction[(dx, dy)])
        return directions
