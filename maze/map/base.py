#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import typing
import abc
import maze.cells as cell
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


class BlueprintRelativeMazeMap(abc.ABC):

    """
    The Blueprint for a map which belongs to one single cell
    it stores one key for each cell of the maze

    see help(RelativeMazeMap) for the meaning of the keys
    """

    __map: dict[tuple[int, int], int]
    __dom: blueprint.BlueprintMaze
    __coord: tuple[int, int]
    __ftcell: bool

    def __init__(
        self, dom: blueprint.BlueprintMaze, coord: tuple[int, int]
    ) -> None:

        """
        creates the map: everything is unknown (16) except
        the own cell (0) and the 42 cells (42)

        param dom:
            the related Maze instance
        param coord:
            the cell this map belongs to

        raises TypeError if dom is not a maze or coord is not a coord
        raises IndexError if coord is outside of the maze
        """

        self._guard_maze_type(dom)
        self.__dom = dom

        self.__dom._guard_coord_type(coord)
        self.__dom._guard_coord_val(
            coord,
            self.__dom.width,
            self.__dom.height
        )
        self.__coord = coord

        self.__map = dict()

        self._dim_map()
        self.init_unknown()
        self.init_position()
        self.init_ftcell()
        self.init_42()

    def __str__(self) -> str:

        """
        returns the map as string, one line per row
        keys with just one digit get a leading zero, so the columns fit
        """

        out: str

        out = ''
        for y in range(self.__dom.height):
            for x in range(self.__dom.width):
                out += " "
                out += '0' if 0 <= int(self.__map[(x, y)]) < 10 else ''
                out += str(self.__map[(x, y)])
            out += '\n' if ((y + 1) < self.__dom.height) else ''
        return (out)

    @property
    def map(self) -> dict[tuple[int, int], int]:

        """
        returns the keys of all cells {(x, y): key}
        """

        return (self.__map)

    @property
    def coord(self) -> tuple[int, int]:

        """
        returns the coord of the cell this map belongs to
        """

        return (self.__coord)

    @property
    def ftcell(self) -> bool:

        """
        returns True if the own cell is a 42 cell
        """

        return (self.__ftcell)

    @property
    def dom(self) -> blueprint.BlueprintMaze:

        """
        returns the related Maze instance
        """

        return (self.__dom)

    def set_coord(self, coord: tuple[int, int]) -> None:

        """
        set .coord member/attribute
        called automaticly by constructor
        """

        self.__coord = coord

    def init_position(self) -> None:

        """
        assigns the value 0 to own cell in RelativeMap.map
        """

        self.__map[self.coord] = const.Directions.none

    def init_42(self) -> None:

        """
        iterates through all cells in related Maze (.dom)
        and assigns the the value 42 to them - incl to own coords
        in RelativeMazeMap if related Cell is an instance of FourtyTwoCell
        """

        for x in range(self.__dom.width):
            for y in range(self.__dom.height):
                if (
                    isinstance(
                        self.__dom.cells[x][y], cell.FourtyTwoCell
                    )
                ):
                    self.__map[(x, y)] = const.Directions.ft_cell

    def init_unknown(self) -> None:

        """
        iterates through all cells in related Maze (.dom)
        and assigns the the value 16 (unknown / ?) to all of them
        """

        for x in range(self.__dom.width):
            for y in range(self.__dom.height):
                self.__map[(x, y)] = const.Directions.unknown

    def _dim_map(self) -> None:

        """
        dimensioning the member/atribute .map dict {coord: key}
        and assigns the the value -1 blocked to each of them
        handle with care, completely (re)assigning member/atribute .map
        should get called first by constructor
        """

        for x in range(self.__dom.width):
            for y in range(self.__dom.height):
                self.__map.update({(x, y): const.Directions.blocked})

    def init_ftcell(self) -> None:

        """
        checks if the own cell is a 42 cell and stores the result in .ftcell
        called automaticly by constructor, call it again if the cell changed
        """

        x: int
        y: int

        x, y = self.__coord
        self.__ftcell = False

        if (
            isinstance(
                self.__dom.cells[x][y], cell.FourtyTwoCell
            )
        ):
            self.__ftcell = True

    @abc.abstractmethod
    def get_neighbours(
        self, restricted: bool = False
    ) -> dict[tuple[int, int], cell.Cell]:

        """
        Blueprint: returns the neighbours of the own cell {(x, y): Cell}
        if restricted is True, just the ones without a wall in between
        """

        pass

    @abc.abstractmethod
    def set_map_cell(self, coord: tuple[int, int], key: int) -> None:

        """
        Blueprint: sets the key of the cell on coord
        """

        pass

    @staticmethod
    def _guard_maze_type(maze: typing.Any) -> None:

        """
        raises custumized TypeError if argument is not an instance of Maze
        """

        if (not isinstance(maze, blueprint.BlueprintMaze)):
            raise TypeError(StringContainer.maze_type_err % type(maze))


class BlueprintMazeMap(abc.ABC):

    """
    The Blueprint for a map of the whole maze
    it contains one RelativeMazeMap for each cell
    """

    __map: dict[tuple[int, int], BlueprintRelativeMazeMap]
    __dom: blueprint.BlueprintMaze

    def __init__(
        self,
        dom: blueprint.BlueprintMaze,
        empty: bool = False
    ) -> None:

        """
        creates a RelativeMazeMap for each cell of the maze

        param dom:
            the related Maze instance
        param empty:
            not used yet

        raises TypeError if dom is not a maze
        """

        BlueprintRelativeMazeMap._guard_maze_type(dom)
        self.__dom = dom
        self.__map = dict()

        self.map_init_unknown()

    @property
    def map(self) -> dict[tuple[int, int], BlueprintRelativeMazeMap]:

        """
        returns all the relative maps {(x, y): RelativeMazeMap}
        """

        return (self.__map)

    @property
    def dom(self) -> blueprint.BlueprintMaze:

        """
        returns the related Maze instance
        """

        return (self.__dom)

    @property
    def width(self) -> int:

        """
        returns the width of the related maze
        """

        return (self.__dom.width)

    @property
    def height(self) -> int:

        """
        returns the height of the related maze
        """

        return (self.__dom.height)

    @abc.abstractmethod
    def map_init_unknown(self) -> None:

        """
        Blueprint: creates a new relative map for each cell
        called automaticly by constructor
        """

        pass

    @abc.abstractmethod
    def get_relative_map(
        self, coord: tuple[int, int]
    ) -> BlueprintRelativeMazeMap:

        """
        Blueprint: returns the relative map which belongs to coord
        """

        pass

    @abc.abstractmethod
    def get_relative_neighbours(
        self, coord: tuple[int, int], restricted: bool = False
    ) -> dict[tuple[int, int], cell.Cell]:

        """
        Blueprint: returns the neighbours of the cell on coord {(x, y): Cell}
        if restricted is True, just the ones without a wall in between
        """

        pass

    @abc.abstractmethod
    def set_relative_map_cell(
        self,
        coord_map: tuple[int, int],
        coord_cell: tuple[int, int],
        key: int
    ) -> None:

        """
        Blueprint: sets one key in one of the relative maps
        coord_map selects the map, coord_cell the cell inside of this map
        """

        pass
