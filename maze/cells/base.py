#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import abc
import typing
from maze.values.constants import Directions

# ---------------------------- sniggle ----------------------------


# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# ---------------------------- strings ----------------------------


class StringContainer:

    """
    contains the texts of all error messages of this module
    '%s' and '%d' get filled when the error is raised
    """

    wall_type_err = "Error: Expected str or int as wall, got %s instead"
    walls_type_err = "Error: Expected int or list as walls, got %s instead"
    wall_err = "Error: Invalid wall, expected one of %s"
    walls_err = "Error: Walls must be 0 - 15, got %d"

    valid_walls = "1, 2, 4, 8, n, e, s, w, north, east, south, west"


# ---------------------------- sniggle ----------------------------


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++

# ---------------------------- abstr/par ----------------------------

class Cell(abc.ABC):

    """
    Generic maze Cell
    """

    __walls: int
    __visited: bool
    __locked: bool

    def __init__(self, walls: int = 0b0) -> None:

        """
        creates a cell which is neither visited nor locked

        param walls:
            the closed walls as sum of their values, all open by default
            north = 1, east = 2, south = 4, west = 8
        """

        self.__walls = walls
        self.__visited = False
        self.__locked = False

    def __int__(self) -> int:

        """
        returns the closed walls as integer between 0 and 15
        """

        return (self.__walls)

    def __str__(self) -> str:

        """
        returns the closed walls as one hexadecimal digit: 0 - f
        """

        return (str(hex(self.__walls))[-1])

    def _get_walls(self) -> int:
        """
        does basicly the same as .walls:
        returns the closed walls as integer between 0 and 15
        """
        return (self.__walls)

    def _set_walls(self, walls: int) -> None:
        """
        assigns any int value to .walls
        not guarded: don't touch
        use .open_wall(), .close_wall() instead
        """
        self.__walls = walls

    def _set_visited(self, arg: typing.Any) -> None:
        """
        assigns either True or False to .visited
        depends on if arg was True or false, while arg could be anything
        for more safety use .visit() / .unvisit()
        """
        if (arg):
            self.__visited = True
        else:
            self.__visited = False

    def _set_locked(self, arg: typing.Any) -> None:
        """
        assigns either True or False to .locked
        depends on if arg was True or false, while arg could be anything
        for more safety use .lock() / .unlock()
        """
        if (arg):
            self.__locked = True
        else:
            self.__locked = False

    @property
    def walls(self) -> int:

        """
        returns the closed walls as integer between 0 and 15
        each wall is one bit: north = 1, east = 2, south = 4, west = 8
        """

        return (self.__walls)

    @property
    def locked(self) -> bool:

        """
        returns True if the cell is locked
        what this means depends on the kind of cell, see .lock()
        """

        return (self.__locked)

    @property
    def visited(self) -> bool:

        """
        returns True if somebody has visited this cell
        """

        return (self.__visited)

    @property
    def east_wall(self) -> bool:

        """
        returns True if the wall to the east is closed
        """

        return (bool(self.__walls & Directions.east))

    @property
    def south_wall(self) -> bool:

        """
        returns True if the wall to the south is closed
        """

        return (bool(self.__walls & Directions.south))

    @property
    def west_wall(self) -> bool:

        """
        returns True if the wall to the west is closed
        """

        return (bool(self.__walls & Directions.west))

    @property
    def north_wall(self) -> bool:

        """
        returns True if the wall to the north is closed
        """

        return (bool(self.__walls & Directions.north))

    @abc.abstractmethod
    def close_wall(self, wall: typing.Any) -> bool:

        """
        Blueprint: closes one wall
        returns True if success, else returns False
        """

        pass

    @abc.abstractmethod
    def close_mult_walls(self, wall: typing.Any) -> bool:

        """
        Blueprint: closes several walls at once
        returns True if success, else returns False
        """

        pass

    @abc.abstractmethod
    def open_wall(self, wall: typing.Any) -> bool:

        """
        Blueprint: opens one wall
        returns True if success, else returns False
        """

        pass

    @abc.abstractmethod
    def open_mult_walls(self, wall: typing.Any) -> bool:

        """
        Blueprint: opens several walls at once
        returns True if success, else returns False
        """

        pass

    @abc.abstractmethod
    def visit(self) -> None:

        """
        Blueprint: sets the cell to visited
        """

        pass

    @abc.abstractmethod
    def unvisit(self) -> None:

        """
        Blueprint: sets the cell to unvisited
        """

        pass

    @abc.abstractmethod
    def lock(self) -> None:

        """
        Blueprint: protects the walls against changes
        """

        pass

    @abc.abstractmethod
    def unlock(self) -> None:

        """
        Blueprint: allows changes of the walls again
        """

        pass

    @staticmethod
    def parse_wall_param(wall: typing.Any) -> int:

        """
        translates any valid direction into its integer value

        valid directions-args are:
        [1, 2, 4, 8, 'n', 'e', 's', 'w', "north", "east", "south", "west"]

        an integer is returned as it is, an unknown string leads to -1
        call .value_guard_wall() afterwards, it sorts out invalid values

        raises TypeError if wall is neither a string nor an integer
        """

        if (not isinstance(wall, (str, int))):
            raise TypeError(StringContainer.wall_type_err % type(wall))

        if (isinstance(wall, str)):
            return (Directions.directions.get(wall.strip().lower(), -1))

        return (wall)

    @staticmethod
    def value_guard_wall(wall: int) -> None:

        """
        raises ValueError if wall is not the value of a single wall
        0 is allowed as well, it means: no wall at all
        """

        if (wall == 0):
            return
        if (wall in Directions.directions.values()):
            return
        raise ValueError(
            StringContainer.wall_err % StringContainer.valid_walls
        )

    @staticmethod
    def parse_walls_param(walls: typing.Any) -> int:

        """
        translates several directions into one integer: the sum of their values

        param walls:
            an integer, it is returned as it is
            or a list of directions, see .parse_wall_param()
            duplicates just count once: ['west', 'w', 8] leads to 8

        returns -1 if the list contains an unknown string
        call .value_guard_walls() afterwards, it sorts out invalid values

        raises TypeError if walls is neither an integer nor a list
        """

        if (isinstance(walls, int)):
            return (walls)

        if (not isinstance(walls, list)):
            raise TypeError(StringContainer.walls_type_err % type(walls))

        walls = list(set(walls))
        walls = [Cell.parse_wall_param(wall) for wall in walls]
        walls = list(set(walls))
        if (-1 in walls):
            return (-1)
        return (sum(walls))

    @staticmethod
    def value_guard_walls(wall: int) -> None:

        """
        raises ValueError if wall is not a combination of walls
        valid is each integer between 0 (none) and 15 (all four)
        """

        if (wall < 0 or wall > 15):
            raise ValueError(StringContainer.walls_err % wall)
