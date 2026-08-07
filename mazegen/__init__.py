"""A-Maze-ing package initializer.

Used as initializer of the package mazegen, that holds all the Class
MazeGenerator, the global variables MOVES, OPPOSITEs adn the class Cell.
"""

from .MazeGenerator import MazeGenerator, MOVES, OPPOSITES, Cell


__all__ = ['MazeGenerator', 'MOVES', 'OPPOSITES', 'Cell']
