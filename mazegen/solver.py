from mazegen.maze import Cell

moves: dict[str, tuple[int, int]] = {
    "N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)
    }

def solve_maze(grid: list[list[Cell]], height: int, width: int) -> list[str]:
    cell_to_explore: list[Cell] = []
    came_from: dict[tuple[int, int], Cell] = {}

    start_cell: Cell = grid[0][0]
    end_cell: Cell = grid[height - 1][width - 1]

    start_cell.visited = True
    cell_to_explore.append(start_cell)
    came_from[start_cell] = None

    while cell_to_explore:
        current = cell_to_explore.pop(0)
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
                if neighbor.visited == True:
                    continue
                neighbor.visited = True
                came_from[(neighbor_x, neighbor_y)] = current
                cell_to_explore.append(neighbor)

    path: list[Cell] = []
    current == end_cell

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