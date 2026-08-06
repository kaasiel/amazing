from collections import deque

from mazegen import Cell
from mazegen import moves


def solve_maze(grid: list[list[Cell]],
               height: int,
               width: int,
               entry: tuple[int, int],
               exit_: tuple[int, int]) -> list[str]:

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

            dx, dy = moves[direction]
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
        return []  # exit is unreachable from entry, no path exists

    path: list[Cell] = []
    current = end_cell

    while current is not None:
        path.append(current)
        current = came_from[(current.x, current.y)]
    path.reverse()

    offset_to_direction = {v: k for k, v in moves.items()}
    directions: list[str] = []
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        dx = b.x - a.x
        dy = b.y - a.y
        directions.append(offset_to_direction[(dx, dy)])
    return directions
