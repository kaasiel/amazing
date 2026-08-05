from mazegen import Cell


def hexadecimal_wall(cell: Cell) -> str:
    value: int = 0
    if cell.walls["W"]:
        value |= 1
    if cell.walls["N"]:
        value |= 2
    if cell.walls["E"]:
        value |= 4
    if cell.walls["S"]:
        value |= 8
    return format(value, "X")


def convert_grid_to_hex(grid: list[list[Cell]]) -> list[str]:
    hex_lines: list[str] = []

    for row in grid:
        line: str = ""
        line = "".join(hexadecimal_wall(cell) for cell in row)
        hex_lines.append(line)

    return hex_lines


def output_file(hexadecimal: list[str]) -> None:
    ...
