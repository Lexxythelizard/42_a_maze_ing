#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import typing

# ---------------------------- sniggle ----------------------------


# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# ---------------------------- strings ----------------------------

class StringContainer:

    """
    contains the texts of all error messages of this module
    '%s' and '%d' get filled when the error is raised
    """

    map_key_error = "ValueError: Invalid map key! expected one of %s got %s"
    direction_err = "Error: Invalid direction, expected one of %s got %s"

# ---------------------------- sniggle ----------------------------


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++

# ---------------------------- abstr/par ----------------------------

class Directions:

    """
    contains everything about directions and the keys of the maze maps

    each direction is a power of two, so several closed walls of a cell
    fit into one integer: north + east = 1 + 2 = 3

        directions:                     any valid name --> its value
        opposite_directions:            any valid name --> opposite value
        relative_directions:            any valid name --> step (x, y)
        relative_directions_reversed:   step (x, y) --> name
        hierarchy:                      order in which directions are tried
        valid_map_keys:                 all keys a RelativeMazeMap may contain
    """

    north = 1
    east = 2
    south = 4
    west = 8

    none = 0
    unknown = 16
    blocked = -1
    ft_cell = 42

    directions = {
        "n": 1, "north": 1, 1: 1,
        "e": 2, "east": 2, 2: 2,
        "s": 4, "south": 4, 4: 4,
        "w": 8, "west": 8, 8: 8
    }

    opposite_directions = {
        "n": 4, "north": 4, 1: 4,
        "e": 8, "east": 8, 2: 8,
        "s": 1, "south": 1, 4: 1,
        "w": 2, "west": 2, 8: 2
    }

    relative_directions = {
        "n": (0, -1), "north": (0, -1), 1: (0, -1),
        "e": (1, 0), "east": (1, 0), 2: (1, 0),
        "s": (0, 1), "south": (0, 1), 4: (0, 1),
        "w": (-1, 0), "west": (-1, 0), 8: (-1, 0)
    }

    relative_directions_reversed = {
        (0, -1): "north",
        (1, 0): "east",
        (0, 1): "south",
        (-1, 0): "west"
    }

    hierarchy = [
        "east", "south", "west", "north"
    ]

    valid_map_keys = [
        north, east, south, west,
        none, unknown, blocked, ft_cell
    ]

    @classmethod
    def guard_map_key(cls, key: int) -> None:

        """
        raises ValueError if key is not a valid key for a RelativeMazeMap
        """

        if (key not in cls.valid_map_keys):
            raise ValueError(
                StringContainer.map_key_error %
                (cls.valid_map_keys, key)
            )

    @classmethod
    def guard_direction(cls, direction: typing.Any) -> None:

        """
        raises ValueError if direction is not a valid name or value

        valid directions are:
        [1, 2, 4, 8, 'n', 'e', 's', 'w', "north", "east", "south", "west"]
        """

        if (direction not in list(cls.directions)):
            raise ValueError(
                StringContainer.direction_err %
                (list(cls.directions), direction)
            )

    @classmethod
    def get_direction_by_coord(
        cls,
        position_coord: tuple[int, int],
        neighbour_coord: tuple[int, int]
    ) -> int:

        """
        returns the direction from a cell to its neighbour: 1 / 2 / 4 / 8
        returns 0 if the two cells are not direct neighbours
        """

        x1: int
        y1: int
        x2: int
        y2: int

        x1, y1 = position_coord
        x2, y2 = neighbour_coord
        return (
            cls.directions.get(
                cls.relative_directions_reversed.get(
                    (x2 - x1, y2 - y1),
                    'NULL'
                ),
                0b0000
            )
        )


class FourtyTwoSymbol:

    """
    contains the shape of the 42 pattern

        ft_width, ft_height:    size of the pattern in cells
        relative_coords:        coords of its cells, seen from its upper
                                left corner
        walls_to_close:         all four directions
    """

    ft_width = 7
    ft_height = 5

    relative_coords = [
        (0, 0), (0, 1), (0, 2),
        (1, 2), (1, 2), (2, 2),
        (2, 3), (2, 4),
        (4, 0), (5, 0), (6, 0),
        (6, 1), (6, 2), (5, 2),
        (4, 2), (4, 3), (4, 4),
        (5, 4), (6, 4)
    ]

    walls_to_close = Directions.hierarchy

    @classmethod
    def fits_in(cls, width: int, height: int) -> bool:
        """
        checks if the symbol fits in with at least one free cell on each
        side, otherwise it could cut off cells from the rest of the maze
        smallest possible maze: 9 x 7
        """
        return (
            (width >= cls.ft_width + 2) and (height >= cls.ft_height + 2)
        )

    @classmethod
    def get_start_coord(cls, width: int, height: int) -> tuple[int, int]:
        """
        returns the coord of the upper left corner of the symbol
        column width // 2 always hits the gap between "4" and "2",
        so the center of the maze stays free
        """
        return (
            (
                width // 2 - cls.ft_width // 2,
                (height - cls.ft_height) // 2
            )
        )
