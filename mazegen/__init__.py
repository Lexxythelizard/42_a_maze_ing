"""
mazegen: reusable maze generator

    from mazegen import MazeGenerator

    generator = MazeGenerator((20, 15), (0, 0), (19, 14), seed=42)
    generator.generate()
    print(generator.dom)        # the structure
    print(generator.path)       # the solution

This module is just the front door, the code itself is in the package maze.
More examples are in the README.md next to this file.
"""

from maze.generate import MazeGenerator

# has to be the same as in pyproject.toml
__version__ = "1.0.0"
__author__ = "adamasch & lenivorb"

__all__ = [
    "__version__", "__author__",
    "MazeGenerator"
]
