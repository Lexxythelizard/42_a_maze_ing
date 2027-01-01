#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import typing
from typing import cast
import abc
from maze.cells import Cell
import maze.base as blueprint
import maze.values.constants as const

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# ---------------------------- strings ----------------------------


class StringContainer:

    """
    contains the texts of all error messages of this module
    '%s' and '%d' get filled when the error is raised
    """

    maze_type_err = "TypeError: expected Maze, got %s instead"


# ---------------------------- sniggle ----------------------------


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class Orientation(abc.ABC):

    """
    The Blueprint for orientation and movement in the maze
    """

    @staticmethod
    def get_neighbours_coord(
        coord: tuple[int, int],
        maze: blueprint.BlueprintMaze,
        raw: bool = False
    ) -> list[tuple[int, int]]:

        """
        gets a list of all neighbours coords according to the hierarchy
        defined in .maze.values.constants.Directions.hierarchy
        by default nonexisting (cell) coords got filtered out
        if raw=True return unfiltered list
        """

        neighbours: list[tuple[int, int]]
        x1: int
        y1: int
        x2: int
        y2: int

        neighbours = list()
        x1, y1 = coord
        for direction in const.Directions.hierarchy:
            x2, y2 = const.Directions.relative_directions[direction]
            neighbours.append((x1 + x2, y1 + y2))

        if (raw):
            return (neighbours)
        return ([el for el in neighbours if maze.validate_coord(el)])

    @staticmethod
    def get_neighbour_by_direction(
        coord: tuple[int, int],
        maze: blueprint.BlueprintMaze,
        direction: typing.Any
    ) -> list[tuple[int, int]]:

        """
        takes a direction and return the neighbour in [direction]
        if neighbour exists
        valid directions are:
        [1, 2, 4, 8, 'n', 'e', 's', 'w', "north", "east", "south", "west"]
        raises ValueError if the direction is invalid
        """

        x1: int
        y1: int
        x2: int
        y2: int
        neighbours: list[tuple[int, int]]
        neighbour_coord: tuple[int, int]

        neighbours = list()

        x1, y1 = coord
        const.Directions.guard_direction(direction)
        x2, y2 = const.Directions.relative_directions[direction]
        neighbour_coord = (x1 + x2, y1 + y2)
        if (maze.validate_coord(neighbour_coord)):
            neighbours.append(neighbour_coord)
        return (neighbours)

    @staticmethod
    def get_opposite_direction(direction: typing.Any) -> int:

        """
        takes any direction and return the power-of-two-key of its opposite
        valid directions are:
        [1, 2, 4, 8, 'n', 'e', 's', 'w', "north", "east", "south", "west"]
        if invalid input: return 0
        if valid input: return 1 / 2 / 4 / 8
        """

        return (
            const.Directions.opposite_directions.get(
                const.Directions.directions.get(direction, 0), 0
            )
        )

    @staticmethod
    def is_neighbour_east(
        coord: tuple[int, int],
        maze: blueprint.BlueprintMaze
    ) -> bool:

        """
        takes coords (x, y) and an instance of Maze
        checks if neighbour cell/coords (x + 1, y) exists
        """

        x: int
        y: int

        x, y = coord
        return ((0 <= x < (maze.width - 1)) and (0 <= y < maze.height))

    @staticmethod
    def is_neighbour_south(
        coord: tuple[int, int],
        maze: blueprint.BlueprintMaze
    ) -> bool:

        """
        takes coords (x, y) and an instance of Maze
        checks if neighbour cell/coords (x, y + 1) exists
        """

        x: int
        y: int

        x, y = coord
        return ((0 <= x < maze.width) and (0 <= y < (maze.height - 1)))

    @staticmethod
    def is_neighbour_west(
        coord: tuple[int, int],
        maze: blueprint.BlueprintMaze
    ) -> bool:

        """
        takes coords (x, y) and an instance of Maze
        checks if neighbour cell/coords (x - 1, y) exists
        """

        x: int
        y: int

        x, y = coord
        return ((1 <= x < maze.width) and (0 <= y < maze.height))

    @staticmethod
    def is_neighbour_north(
        coord: tuple[int, int],
        maze: blueprint.BlueprintMaze
    ) -> bool:

        """
        takes coords (x, y) and an instance of Maze
        checks if neighbour cell/coords (x, y - 1) exists
        """

        x: int
        y: int

        x, y = coord
        return ((0 <= x < maze.width) and (1 <= y < maze.height))

    @staticmethod
    def is_neighbour(
        coord: tuple[int, int],
        direction: typing.Any,
        maze: blueprint.BlueprintMaze
    ) -> bool:

        """
        takes coords (x, y), str or int as direction and an instance of Maze
        checks if neighbour cell/coords (x1 + x2, y1 + y2) exists

        valid directions are:
        [1, 2, 4, 8, 'n', 'e', 's', 'w', "north", "east", "south", "west"]
        raises ValueError if the direction is invalid
        """

        x: int
        y: int
        relative_direction: tuple[int, int]
        neighbour_coord: tuple[int, int]

        const.Directions.guard_direction(direction)
        relative_direction = const.Directions.relative_directions[direction]
        neighbour_coord = cast(
            tuple[int, int],
            tuple(map(sum, zip(coord, relative_direction)))
        )
        x, y = neighbour_coord
        return ((0 <= x < maze.width) and (0 <= y < maze.height))

    @staticmethod
    def get_neighbour_coord_east(coord: tuple[int, int]) -> tuple[int, int]:

        """
        takes coords (x, y) and returns the coords of its hypothetical
        neighbour to the east indepentently from their existence
        return -> (x + 1, y)
        """

        relative_direction: tuple[int, int]
        neighbour_coord: tuple[int, int]

        relative_direction = const.Directions.relative_directions['east']
        neighbour_coord = cast(
            tuple[int, int],
            tuple(map(sum, zip(coord, relative_direction)))
        )
        return (neighbour_coord)

    @staticmethod
    def get_neighbour_coord_south(coord: tuple[int, int]) -> tuple[int, int]:

        """
        takes coords (x, y) and returns the coords of its hypothetical
        neighbour to the south indepentently from their existence
        return -> (x, y + 1)
        """

        relative_direction: tuple[int, int]
        neighbour_coord: tuple[int, int]

        relative_direction = const.Directions.relative_directions['south']
        neighbour_coord = cast(
            tuple[int, int],
            tuple(map(sum, zip(coord, relative_direction)))
        )
        return (neighbour_coord)

    @staticmethod
    def get_neighbour_coord_west(coord: tuple[int, int]) -> tuple[int, int]:

        """
        takes coords (x, y) and returns the coords of its hypothetical
        neighbour to the west indepentently from their existence
        return -> (x - 1, y)
        """

        relative_direction: tuple[int, int]
        neighbour_coord: tuple[int, int]

        relative_direction = const.Directions.relative_directions['west']
        neighbour_coord = cast(
            tuple[int, int],
            tuple(map(sum, zip(coord, relative_direction)))
        )
        return (neighbour_coord)

    @staticmethod
    def get_neighbour_coord_north(coord: tuple[int, int]) -> tuple[int, int]:

        """
        takes coords (x, y) and returns the coords of its hypothetical
        neighbour to the north indepentently from their existence
        return -> (x, y - 1)
        """

        relative_direction: tuple[int, int]
        neighbour_coord: tuple[int, int]

        relative_direction = const.Directions.relative_directions['north']
        neighbour_coord = cast(
            tuple[int, int],
            tuple(map(sum, zip(coord, relative_direction)))
        )
        return (neighbour_coord)

    @staticmethod
    def get_neighbour_coord(
        coord: tuple[int, int], direction: typing.Any
    ) -> tuple[int, int]:

        """
        takes coords (x, y) and returns the coords of its hypothetical
        neighbour to the [direction] indepentently from their existence
        return -> (x1 + x2, y1 + y2)
        raises ValueError if the direction is invalid
        """

        relative_direction: tuple[int, int]
        neighbour_coord: tuple[int, int]

        const.Directions.guard_direction(direction)
        relative_direction = const.Directions.relative_directions[direction]
        neighbour_coord = cast(
            tuple[int, int],
            tuple(map(sum, zip(coord, relative_direction)))
        )
        return (neighbour_coord)

    @staticmethod
    def get_ordererd_directions() -> list[str]:
        """
        returns the unfiltered direction (strings) as lsit in hieraical order
        """
        return (const.Directions.hierarchy)

    @staticmethod
    def add_coords(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
        """
        returns the sum of (x1 + x2, y1 + y2)
        """
        return (
            cast(
                tuple[int, int],
                tuple(map(sum, zip(a, b)))
            )
        )


class BlueprintMazeRunner(abc.ABC):

    """
    The Blueprint for orientation and movement in the maze
    """

    __dom: blueprint.BlueprintMaze
    __position: tuple[int, int]

    def __init__(
        self,
        dom: blueprint.BlueprintMaze,
        position: tuple[int, int] = (0, 0)
    ) -> None:

        """
        places the runner inside of the maze and sets this cell to visited

        param dom:
            the related Maze instance
        param position:
            coord of the first cell, upper left corner by default

        raises TypeError if dom is not a maze or position is not a coord
        raises IndexError if position is outside of the maze
        """

        if (not isinstance(dom, blueprint.BlueprintMaze)):
            raise TypeError(StringContainer.maze_type_err % type(dom))

        self.__dom = dom
        self._set_position(position)
        self.cell.visit()

    @property
    def dom(self) -> blueprint.BlueprintMaze:

        """
        returns the related Maze instance
        """

        return (self.__dom)

    @property
    def position(self) -> tuple[int, int]:

        """
        returns the current position (x, y)
        """

        return (self.__position)

    @property
    def cell(self) -> Cell:

        """
        returns the cell on the current position
        """

        return (self.dom._get_cell(self.__position))

    def _set_position(self, coord: tuple[int, int]) -> None:

        """
        jumps to coord, no matter if there are walls in between
        doesn't set the cell to visited, use .move() for walking instead

        raises TypeError if coord is not a coord
        raises IndexError if coord is outside of the maze
        """

        self.__dom._guard_coord_type(coord)
        self.__dom._guard_coord_val(
            coord, self.__dom.width, self.__dom.height
        )
        self.__position = coord

    def is_open_east(self) -> bool:

        """
        Checks if wall to the east (in related cell) is open
        indepentendly of neighbours existence
        returns True if open False if closed
        """

        return (not self.cell.east_wall)

    def is_open_south(self) -> bool:

        """
        Checks if wall to the south (in related cell) is open
        indepentendly of neighbours existence
        returns True if open False if closed
        """

        return (not self.cell.south_wall)

    def is_open_west(self) -> bool:

        """
        Checks if wall to the west (in related cell) is open
        indepentendly of neighbours existence
        returns True if open False if closed
        """

        return (not self.cell.west_wall)

    def is_open_north(self) -> bool:

        """
        Checks if wall to the north (in related cell) is open
        indepentendly of neighbours existence
        returns True if open False if closed
        """

        return (not self.cell.north_wall)

    def is_open(self, direction: typing.Any) -> bool:

        """
        Checks if wall to the direction (in related cell) is open
        indepentendly of neighbours existence
        returns True if open False if closed

        direction have to be:
        [1, 2, 4, 8, 'n', 'e', 's', 'w', "north", "east", "south", "west"]
        raises ValueError if the direction is invalid
        """

        side: int

        const.Directions.guard_direction(direction)
        side = const.Directions.directions[direction]
        return (not bool(int(self.cell) & side))

    @abc.abstractmethod
    def is_visited_east(self) -> bool:

        """
        Blueprint: returns True if the neighbour to the east was visited
        """

        pass

    @abc.abstractmethod
    def move_east(self) -> bool:

        """
        Blueprint: moves one cell to the east
        returns True if success, else returns False
        """

        pass

    @abc.abstractmethod
    def move_south(self) -> bool:

        """
        Blueprint: moves one cell to the south
        returns True if success, else returns False
        """

        pass

    @abc.abstractmethod
    def move_west(self) -> bool:

        """
        Blueprint: moves one cell to the west
        returns True if success, else returns False
        """

        pass

    @abc.abstractmethod
    def move_north(self) -> bool:

        """
        Blueprint: moves one cell to the north
        returns True if success, else returns False
        """

        pass

    @abc.abstractmethod
    def move(self, direction: typing.Any) -> bool:

        """
        Blueprint: moves one cell into the direction
        returns True if success, else returns False
        """

        pass
