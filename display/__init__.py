"""A-Maze-ing package initializer.

Used as initializer of the package display, that holds all the functions
realted to printing an danimating the maze.
"""

from .ascii_renderer import animate_maze, render_maze, animate_path
from .hexadecimal_wall import path_cells_from_directions
from .pattern import PATTERN_42, apply_pattern
from .load_configs import get_maze_config


__all__ = ['animate_maze', 'animate_path', 'render_maze',
           'path_cells_from_directions', 'PATTERN_42', 'apply_pattern',
           'get_maze_config']
