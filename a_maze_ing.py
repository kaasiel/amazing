from display.ascii_renderer import animate_maze
import sys
from sys import argv
from mazegen import get_maze_config
from display.hexadecimal_wall import convert_grid_to_hex
# from display.hexadecimal_wall import output_file


def main() -> None:
    if len(argv) != 2:
        print("Usage a_maze_ing.py <config.txt>")
        sys.exit(1)

    values = get_maze_config(argv[1])
    # grid = generate_maze(values.width, values.height, True, 42)
    grid = animate_maze(values.width, values.height, values.entry, values.exit_maze)

    hexadecimal_maze = convert_grid_to_hex(grid)

    with open("output_maze.txt", "w") as file:
        for row in hexadecimal_maze:
            print("".join(row), file=file)


if __name__ == "__main__":
    main()
