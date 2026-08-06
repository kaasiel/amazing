"""Draw a visible 42 in the maze.

Uses the global PATTERN_42 variable to determine which cells to
mark as blocked.
"""

from mazegen import Cell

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
    """Apply pattern 42 to the maze's visual representation.

    Uses the global PATTERN_42 constant — a grid of 0s and 1s — to
    determine which cells to mark. Modifies grid in place.

    Args:
        grid: A 2D grid of Cell objects.
        width: The number of columns in the grid.
        height: The number of rows in the grid.
    """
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
