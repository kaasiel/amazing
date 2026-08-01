from display.temporaryPrint import print_maze
import sys
from sys import argv
from mazegen import get_maze_config, generate_maze


def main() -> None:
    if len(argv) != 2:
        print("Usage a_maze_ing.py <config.txt>")
        sys.exit(1)

    values = get_maze_config(argv[1])
    grid = generate_maze(values.width, values.height)
    print_maze(grid, values.entry, values.exit_maze)


if __name__ == "__main__":
    main()
