#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import typing
import abc
import maze.cells as cell
# from maze.values.constants import Directions

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# ---------------------------- strings ----------------------------


class StringContainer:

    """
    contains the texts of all error messages of this module
    '%s' and '%d' get filled when the error is raised
    """

    coord_err = "Error: Coords must be 0 <= x < %d; 0 <= y < %d"
    coord_err += "; got x: %d, y: %d"
    size_err = "Error: Size (width, height) must be greater than 0"
    size_err += ", got (%d, %d)"
    cell_err = "Error: Expected instance of Cell got %s instead"

    coord_type_err_0 = "Error: Expected tuple[int, int], got %s"
    coord_type_err_1 = "Error: Expected tuple[int, int], got tuple[%s, %s]"


# ---------------------------- sniggle ----------------------------


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class BlueprintMaze(abc.ABC):

    """
    Maze Blueprint
    """

    __cells: list[list[cell.Cell]]
    __height: int
    __width: int

    def __init__(
        self,
        size: tuple[int, int],
    ) -> None:

        """
        checks the size and creates the cells
        start and goal are not set here, this is the job of the child class

        param size:
            (width, height), number of cells on the x axis and on the y axis

        raises TypeError if size is not a tuple of two integers
        raises ValueError if width or height is not greater than 0
        """

        width: int
        height: int

        self.__width = 0
        self.__height = 0
        self.__cells = []

        self._guard_coord_type(size)

        width, height = size
        if (width <= 0 or height <= 0):
            raise ValueError(StringContainer.size_err % size)

        self._init_empty(size)
        self.__width = width
        self.__height = height

    def __str__(self) -> str:

        """
        returns the maze as string:
        one hexadecimal digit per cell, one line per row
        there is no newline after the last row

        each digit contains the closed walls of a cell:
        north = 1, east = 2, south = 4, west = 8
        """

        field: str

        field = ""
        for y in range(self.__height):
            for x in range(self.__width):
                field += str(self.__cells[x][y])
            field += "\n" if y + 1 < self.__height else ''
        return (field)

    @property
    def cells(self) -> list[list[cell.Cell]]:

        """
        returns the two dimensional list of cells
        use it like .cells[x][y], so the first index is the column
        """

        return (self.__cells)

    @property
    def width(self) -> int:

        """
        returns the number of cells on the x axis
        """

        return (self.__width)

    @property
    def height(self) -> int:

        """
        returns the number of cells on the y axis
        """

        return (self.__height)

    @property
    def size(self) -> tuple[int, int]:

        """
        returns both dimensions as tuple (width, height)
        """

        return (self.__width, self.__height)

    def _get_cell(
        self, coord: tuple[int, int]
    ) -> cell.Cell:

        """
        returns a cell by its coords (x, y)
        if coords are invalid: raises error
        """

        x: int
        y: int

        self._guard_coord_type(coord)
        self._guard_coord_val(coord, self.get_width(), self.get_height())
        x, y = coord
        return (self.__cells[x][y])

    def _get_grid(self) -> list[list[cell.Cell]]:
        """
        does basicly the same as .cells:
        returns a two dimensional list of Cells
        but was implemented earlier
        """
        return (self.__cells)

    def _replace_cell(
        self, coord: tuple[int, int], new: cell.Cell
    ) -> cell.Cell:

        """
        picks any cell of the 2D list by its coordinates
        and replaces it with new cell
        returns new cell

        if invalid coord: raises Error
        if invalid new: raises Error
        """

        x: int
        y: int

        self._guard_coord_type(coord)
        self._guard_coord_val(coord, self.get_width(), self.get_height())

        if (not isinstance(new, cell.Cell)):
            raise TypeError(StringContainer.cell_err % type(new))

        x, y = coord
        self.__cells[x][y] = new
        return (self._get_cell(coord))

    def get_width(self) -> int:
        """
        does basicly the same as .width:
        returns width (lenghts x axis)
        but was implemented earlier
        """
        return (self.__width)

    def get_height(self) -> int:
        """
        does basicly the same as .heigh:
        returns height (length of y axis)
        but was implemented earlier
        """
        return (self.__height)

    def get_size(self) -> tuple[int, int]:
        """
        does basicly the same as .size:
        returns width and height as tuple (width, height)
        but was implemented earlier
        """
        return (self.__width, self.__height)

    def validate_coord(self, coord: tuple[int, int]) -> bool:

        """
        checks if passed coords are valid:
        returns True / False
        """

        x: int
        y: int

        if (not isinstance(coord, tuple)):
            return (False)
        if (len(coord) != 2):
            return (False)

        x, y = coord
        if (not (isinstance(x, int) and isinstance(y, int))):
            return (False)
        if (not ((0 <= x < self.__width) and (0 <= y < self.__height))):
            return (False)
        return (True)

    @abc.abstractmethod
    def open_wall(
        self,
        coord: tuple[int, int],
        wall: typing.Any,
        semipermeable: bool = False
    ) -> bool:

        """
        Blueprint: opens one wall of the cell on coord
        and the matching wall of its neighbour, except semipermeable is True
        returns True if success, else returns False
        """

        pass

    @abc.abstractmethod
    def open_mult_walls(
        self,
        coord: tuple[int, int],
        walls: typing.Any,
        semipermeable: bool = False
    ) -> bool:

        """
        Blueprint: opens several walls of the cell on coord
        returns True if success, else returns False
        """

        pass

    @abc.abstractmethod
    def close_wall(
        self,
        coord: tuple[int, int],
        wall: typing.Any,
        semipermeable: bool = False
    ) -> bool:

        """
        Blueprint: closes one wall of the cell on coord
        and the matching wall of its neighbour, except semipermeable is True
        returns True if success, else returns False
        """

        pass

    @abc.abstractmethod
    def close_mult_walls(
        self,
        coord: tuple[int, int],
        walls: typing.Any,
        semipermeable: bool = False
    ) -> bool:

        """
        Blueprint: closes several walls of the cell on coord
        returns True if success, else returns False
        """

        pass

    @staticmethod
    def _guard_coord_type(coord: tuple[int, int]) -> None:

        """
        raises error if coord type is invalid
        """

        x: int
        y: int

        if (not isinstance(coord, tuple)):
            raise TypeError(StringContainer.coord_type_err_0 % (coord,))
        if (len(coord) != 2):
            raise TypeError(StringContainer.coord_type_err_0 % (coord,))
        x, y = coord
        if (not (isinstance(x, int) and isinstance(y, int))):
            raise TypeError(
                StringContainer.coord_type_err_1 % (type(x), type(y))
            )

    @staticmethod
    def _guard_coord_val(
        coord: tuple[int, int], width: int, height: int
    ) -> None:

        """
        raises error if coords are invalid
        """

        x: int
        y: int

        x, y = coord
        if (not ((0 <= x < width) and (0 <= y < height))):
            raise IndexError(
                StringContainer.coord_err % ((width, height) + coord)
            )

    @abc.abstractmethod
    def _init_empty(self, size: tuple[int, int]) -> None:

        """
        Blueprint: fills .cells with new cells, all of their walls are open
        called automaticly by constructor
        """

        pass

    @abc.abstractmethod
    def set_start(self, coord: tuple[int, int]) -> None:

        """
        Blueprint: sets the coord of the start position (entry)
        """

        pass

    @abc.abstractmethod
    def set_goal(self, coord: tuple[int, int]) -> None:

        """
        Blueprint: sets the coord of the goal position (exit)
        """

        pass

    @abc.abstractmethod
    def get_start(self) -> tuple[int, int]:

        """
        Blueprint: returns the coord of the start position (entry)
        """

        pass

    @abc.abstractmethod
    def get_goal(self) -> tuple[int, int]:

        """
        Blueprint: returns the coord of the goal position (exit)
        """

        pass
