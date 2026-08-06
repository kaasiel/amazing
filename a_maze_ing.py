from display.ascii_renderer import animate_maze, render_maze
import sys
from sys import argv
from mazegen import get_maze_config
import os
import random
from display.hexadecimal_wall import convert_grid_to_hex
from mazegen.solver import solve_maze


def main() -> None:
    if len(argv) != 2:
        print("Usage a_maze_ing.py <config.txt>")
        sys.exit(1)

    values = get_maze_config(argv[1])
    grid = animate_maze(
        values.width, values.height, values.entry, values.exit_maze,
        values.seed, values.algo)

    hexadecimal_maze = convert_grid_to_hex(grid, values.width, values.height)

    with open("output_maze.txt", "w") as file:
        for row in hexadecimal_maze:
            print("".join(row), file=file)

    path_of_maze = solve_maze(
        grid, values.height, values.width, values.entry, values.exit_maze)
    path = "".join(path_of_maze)

    with open("output_maze.txt", "a") as file:
        entry = ",".join(str(value) for value in values.entry)
        exit_maze = ",".join(str(value) for value in values.exit_maze)
        file.write("\n" + entry + "\n")
        file.write(exit_maze)
        file.write(f"\n{path}")

    while True:
        print("\n=== A-Maze-ing===")
        print("1- Re-generate the maze")
        # print("2- Show/Hide path from entry to exit")
        print("2- Rotate maze colors")
        print("3- Quit")

        choice = input("Choice? (1-4):")

        if choice == "1":
            animate_maze(
                    values.width, values.height, values.entry,
                    values.exit_maze,
                    None, values.algo)
        elif choice == "2":
            color = random.randint(0, 4)
            os.system("clear")
            print(render_maze(grid, values.width,
                              values.height, values.entry,
                              values.exit_maze, color))
        elif choice == "3":
            os.system("clear")
            break


if __name__ == "__main__":
    main()
