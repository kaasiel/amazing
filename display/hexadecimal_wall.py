from mazegen import Cell


def hexadecimal_wall(cell: Cell) -> str:
    value: int = 0
    if cell.walls["N"]:
        value |= 1
    if cell.walls["E"]:
        value |= 2
    if cell.walls["S"]:
        value |= 4
    if cell.walls["W"]:
        value |= 8
    return format(value, "X")


def convert_grid_to_hex(
        grid: list[list[Cell]], width: int, height: int) -> list[str]:
    hex_lines: list[str] = []

    for y in range(height):
        line = "".join(hexadecimal_wall(grid[x][y]) for x in range(width))
        hex_lines.append(line)

    return hex_lines
