from .maze import Cell
from .maze import moves


def solve_maze(grid: list[list[Cell]], width: int, height: int) -> list[Cell]:
    cell_to_explore: list[Cell] = []
    came_from: dict[tuple[int, int], tuple[int, int] | None] = {}
    explored: set[tuple[int, int]] = set()

    start_cell: Cell = grid[0][0]
    end_cell: Cell = grid[width - 1][height - 1]

    explored.add((start_cell.x, start_cell.y))
    cell_to_explore.append(start_cell)
    came_from[(start_cell.x, start_cell.y)] = None

    while cell_to_explore:
        current = cell_to_explore.pop(0)
        if current == end_cell:
            break

        for direction, wall in current.walls.items():
            if wall:
                continue
            dx, dy = moves[direction]
            neighbor_x = current.x + dx
            neighbor_y = current.y + dy
            if 0 <= neighbor_x < width and 0 <= neighbor_y < height:
                if (neighbor_x, neighbor_y) in explored:
                    continue
                neighbor = grid[neighbor_x][neighbor_y]
                explored.add((neighbor_x, neighbor_y))
                came_from[(neighbor_x, neighbor_y)] = (current.x, current.y)
                cell_to_explore.append(neighbor)

    path: list[Cell] = []
    current = end_cell
    while current is not None:
        path.append(current)
        prev_coords = came_from.get((current.x, current.y))
        current = grid[prev_coords[0]][prev_coords[1]] if prev_coords else None

    path.reverse()
    return path

# def solve_maze(grid: list[list[Cell]], height: int, width: int) -> None:
#     cell_to_explore: list[Cell] = []
#     came_from: dict[tuple[int, int], Cell] = {}

#     start_cell: Cell = grid[0][0]
#     end_cell: Cell = grid[height - 1][width - 1]

#     start_cell.visited = True
#     cell_to_explore.append(start_cell)
#     came_from[start_cell] = None

#     while cell_to_explore:
#         current = cell_to_explore.pop(0)
#         if current == end_cell:
#             break

#         for direction, wall in current.walls.items():
#             if wall == 1:
#                 continue
#             dx, dy = moves[direction]
#             neighbor_x = current.x + dx
#             neighbor_y = current.y + dy
#             if 0 <= neighbor_x < width and 0 <= neighbor_y < height:
#                 neighbor = grid[neighbor_x][neighbor_y]
#                 if neighbor.visited == True:
#                     continue
#                 neighbor.visited = True
#                 came_from[(neighbor_x, neighbor_y)] = current
#                 cell_to_explore.append(neighbor)

#     path: list[Cell] = []
#     current == end_cell

#     while current is not None:
#             path.append(current)
#             current = came_from[(current.x, current.y)]
#     path.reverse()