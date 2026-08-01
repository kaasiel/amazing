# grid of size (WIDTH x HEIGHT)

class Cell:
    def __init__(
            self,
            x,
            y,
            wall: list[int]
    ) -> None:
        self.x = x
        self.y = y
        self.wall: list[int] = [1, 1, 1, 1]


#creating list of cells
def generate_cells(height: int, width: int) -> list[Cell]:
    cells: list[Cell] = []

    for i in range(height):
        for j in range(width):
            cells.append(Cell(j, i, [1, 1, 1 ,1]))
    return cells

"""
Each cell has 4 walls
(top_wall, left_mid_wall, bottom_wall, right_mid_wall).
"""
def print_cells(cells: list[Cell],height: int, width: int) -> None:
    top_row: str = ""
    mid_row: str = ""
    bottom_row: str = ""

    for cell in cells:
        if cell.wall[0] == 1:
            top_row += "+---"
        else:
            top_row += "+   "

        if cell.wall[3] == 1:
            mid_row += "|   "
        else:
            mid_row += "    "

        if cell.x == (width - 1):
            top_row += "+"
            if cell.wall[1] == 1:
                mid_row += "|"
            else:
                mid_row += " "
            print(top_row)
            print(mid_row)

            top_row = ""
            mid_row = ""
    for cell in cells[-width:]:
        if cell.wall[2] == 1:
            bottom_row += "+---"
        else:
            bottom_row += "+   "
    bottom_row += "+"
    print(bottom_row)



# top/bottom walls (+---), left/right walls (|), and corners (+).
if __name__ == "__main__":
    cells = generate_cells(4, 4)
    print()
    print_cells(cells, 4, 4)