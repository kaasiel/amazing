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
        self.x = x
        self.y = y
        self.walls = {"N": True,
                      "S": True,
                      "E": True,
                      "W": True}
        self.visited = False
        self.blocked = False


class MazeGenerator:
    def __init__(self) -> None:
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

        for direction, (dx, dy) in MOVES.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height:
                neighbor = grid[nx][ny]
                if not neighbor.visited and not neighbor.blocked:
                    neighbors.append((direction, neighbor))

        return neighbors

    def remove_wall(
            self, Current: Cell, direction: str, neighbor: Cell) -> None:
        """
        Args:
            Current:
            Direction:
            Neighbor:
        """
        Current.walls[direction] = False
        neighbor.walls[OPPOSITES[direction]] = False

    def dfs_maze(
            self, grid: list[list[Cell]], width: int, height: int,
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

    def verify_3x3(
            self, grid: list[list[Cell]], width: int, height: int) -> bool:
        """
        Args:
            grid: A 2D grid of Cell objects.
            width: The number of columns in the grid.
            height: The number of rows in the grid.

        Returns:

        """
        for x in range(width - 2):
            for y in range(height - 2):
                if self.is_open(grid, x, y):
                    return True
        return False

    def unperfect_the_maze(
            self, grid: list[list[Cell]], width: int, height: int) -> None:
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
                for direction, (dx, dy) in MOVES.items():
                    if not cell.walls[direction]:
                        continue
                    if random.random() >= ratio:
                        continue

                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < width and 0 <= ny < height):
                        continue

                    neighbor = grid[nx][ny]
                    self.remove_wall(cell, direction, neighbor)

                    if self.verify_3x3(grid, width, height):
                        cell.walls[direction] = True
                        neighbor.walls[OPPOSITES[direction]] = True

    def prim_maze(
            self, grid: list[list[Cell]], width: int, height: int,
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
        """Find the shortest path from entry to exit using breadth-first
        search.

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
