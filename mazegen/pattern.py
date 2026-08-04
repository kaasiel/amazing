from .maze import Cell

PATTERN_42 = [
    [1, 0, 1, 0, 1, 1, 1],
    [1, 0, 1, 0, 0, 0, 1],
    [1, 1, 1, 0, 1, 1, 1],
    [0, 0, 1, 0, 1, 0, 0],
    [0, 0, 1, 0, 1, 1, 1],
]


def apply_pattern(
        grid: list[list[Cell]], width: int, height: int
        ) -> None:
    pattern_h = len(PATTERN_42)
    pattern_w = len(PATTERN_42[0])

    offset_x = (width - pattern_w) // 2
    offset_y = (height - pattern_h) // 2

    for row in range(pattern_h):
        for col in range(pattern_w):
            if PATTERN_42[row][col] == 1:
                x = offset_x + col
                y = offset_y + row
                grid[x][y].blocked = True
