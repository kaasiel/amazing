"""A-Maze-ing: generates and solves ASCII mazes from a config file."""

from display import animate_maze, render_maze, animate_path
from display import path_cells_from_directions, get_maze_config
import sys
from sys import argv
from mazegen import MazeGenerator
import os
import random
from display.hexadecimal_wall import convert_grid_to_hex


def main() -> None:
    """Entry point for the A-Maze-ing program.

    Reads a maze configuration file from the command line, generates a maze
    using the specified algorithm, writes the maze (in hexadecimal wall
    format) along with its entry/exit coordinates and solved path to
    "output_maze.txt", then launches an interactive menu allowing the user to:
        1. Re-generate the maze with a new random layout
        2. Show or hide the solution path from entry to exit
        3. Rotate the maze's color scheme
        4. Switch the generation algorithm between DFS and PRIM
        5. Quit the program

    Args:
        None (reads the config path from sys.argv[1]).

    Raises:
        SystemExit: If the number of command-line arguments is incorrect.

    Returns:
        None
    """
    if len(argv) != 2:
        print("Usage a_maze_ing.py <config.txt>")
        sys.exit(1)

    to_use = MazeGenerator()
    values = get_maze_config(argv[1])
    grid = animate_maze(
        values.width, values.height, values.entry, values.exit_maze,
        values.seed, values.algo, values.perfect)

    hexadecimal_maze = convert_grid_to_hex(grid, values.width, values.height)

    with open(values.output_file, "w") as file:
        for row in hexadecimal_maze:
            print("".join(row), file=file)

    path_of_maze = to_use.solve_maze(
        grid, values.height, values.width, values.entry, values.exit_maze)
    path = "".join(path_of_maze)

    with open(values.output_file, "a") as file:
        entry = ",".join(str(value) for value in values.entry)
        exit_maze = ",".join(str(value) for value in values.exit_maze)
        file.write("\n" + entry + "\n")
        file.write(exit_maze)
        file.write(f"\n{path}")

    show_path = False
    soluce: list[tuple[int, int]] = []
    color = 0

    try:
        while True:
            print("\n=== A-Maze-ing===")
            print("1- Re-generate the maze")
            print("2- Show/Hide path from entry to exit")
            print("3- Rotate maze colors")
            print("4- Change algo")
            print("5- Quit")

            choice = input("Choice? (1-5):")

            if choice == "1":
                grid = animate_maze(
                        values.width, values.height, values.entry,
                        values.exit_maze,
                        None, values.algo, values.perfect, color)
                show_path = False
                soluce = []

            elif choice == "2":
                show_path = not show_path
                os.system("clear")
                if show_path:
                    direction = to_use.solve_maze(
                        grid, values.height,
                        values.width, values.entry, values.exit_maze)
                    soluce = path_cells_from_directions(values.entry,
                                                        direction)
                    animate_path(grid, values.width, values.height,
                                 values.entry, values.exit_maze,
                                 soluce, color)
                else:
                    soluce = []
                    print(render_maze(grid,
                                      values.width, values.height,
                                      values.entry,
                                      values.exit_maze, color))

            elif choice == "3":
                color = random.randint(0, 4)
                os.system("clear")
                print(render_maze(grid, values.width,
                                  values.height, values.entry,
                                  values.exit_maze, color,
                                  soluce if show_path else None))

            elif choice == "4":
                values.algo = "PRIM" if values.algo == "DFS" else "DFS"
                grid = animate_maze(
                                    values.width, values.height, values.entry,
                                    values.exit_maze,
                                    None, values.algo, values.perfect, color)
                show_path = False
                soluce = []

            elif choice == "5":
                os.system("clear")
                break
    except KeyboardInterrupt:
        print("\nOperation aborted")


if __name__ == "__main__":
    main()
