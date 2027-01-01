#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import abc

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# ---------------------------- strings ----------------------------


class StringContainer:

    """
    contains the texts of all error messages of this module
    '%s' and '%d' get filled when the error is raised
    """

    coord_err = "Error: Coords must be 0 < x %d; 0 < y < %d; got x: %d, y: %d"
    size_err = "Error: Size (width, height) must be greater than 0"
    size_err += ", got (%d, %d)"
    cell_err = "Error: Expected instance of Cell got %s instead"
    str_err = "Error: Expected str got %s instead"
    style_err = "Error: Expected a style, got %s instead"
    len_err = "Error: Expected a single character, got '%s'"

    coord_type_err_0 = "Error: Expected tuple[int, int], got %s"
    coord_type_err_1 = "Error: Expected tuple[int, int], got tuple[%s, %s]"


# ---------------------------- sniggle ----------------------------


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class ColorCodes:

    """
    translates the names of the colors into ANSI codes, which change the
    color of everything the terminal prints afterwards

    valid colors:

        - red
        - green
        - blue
        - yellow

    'reset' is not a color, it switches back to the default of the terminal
    """

    colors = {
        'red': '\033[31m',
        'green': '\033[32m',
        'blue': '\033[34m',
        'yellow': '\033[33m',
        'reset': '\033[0m'
    }


class WallStyleProto(abc.ABC):

    """
    Blueprint for Wall style
    """

    __name: str
    __ft_color: str
    __re_color: str

    @abc.abstractmethod
    def __init__(self, key: str) -> None:

        """
        Blueprint: selects the style by its name, e.g. 'greenred'
        """

        pass

    @property
    def name(self) -> str:

        """
        returns the name of the style
        """

        return (self.__name)

    @property
    def re_color(self) -> str:

        """
        returns the name of the color for regular cells
        empty if the style has no color
        """

        return (self.__re_color)

    @property
    def ft_color(self) -> str:

        """
        returns the name of the color for 42 cells
        empty if the style has no color
        """

        return (self.__ft_color)

    @property
    def re_code(self) -> str:

        """
        returns the ANSI code of .re_color, empty if there is no color
        """

        return (
            '' if not self.__re_color else ColorCodes.colors[self.__re_color]
        )

    @property
    def ft_code(self) -> str:

        """
        returns the ANSI code of .ft_color, empty if there is no color
        """

        return (
            '' if not self.__ft_color else ColorCodes.colors[self.__ft_color]
        )

    def _set_name(self, key: str) -> None:
        """
        stores the name of the style
        raises TypeError if key is not a string
        """
        if (not isinstance(key, str)):
            raise TypeError(StringContainer.str_err % type(key))
        self.__name = key

    def _init_values(self, values: dict[str, str]) -> None:
        """
        stores the colors of the walls

        param values:
            an entry of the StyleSheet {'re_color': ..., 'ft_color': ...}
        """
        self.__re_color = values['re_color']
        self.__ft_color = values['ft_color']


class CellStyleProto(abc.ABC):

    """
    Blueprint Cell style
    """

    __name: str
    __ft_color: str
    __re_color: str
    __ft_symbol: str
    __un_symbol: str
    __vi_symbol: str
    __tr_symbol: str
    __st_symbol: str
    __go_symbol: str

    @abc.abstractmethod
    def __init__(self, key: str) -> None:

        """
        Blueprint: selects the style by its name, e.g. 'greenred'
        """

        pass

    @property
    def name(self) -> str:

        """
        returns the name of the style
        """

        return (self.__name)

    @property
    def re_color(self) -> str:

        """
        returns the name of the color for regular cells
        empty if the style has no color
        """

        return (self.__re_color)

    @property
    def ft_color(self) -> str:

        """
        returns the name of the color for 42 cells
        empty if the style has no color
        """

        return (self.__ft_color)

    @property
    def re_code(self) -> str:

        """
        returns the ANSI code of .re_color, empty if there is no color
        """

        return (
            '' if not self.__re_color else ColorCodes.colors[self.__re_color]
        )

    @property
    def ft_code(self) -> str:

        """
        returns the ANSI code of .ft_color, empty if there is no color
        """

        return (
            '' if not self.__ft_color else ColorCodes.colors[self.__ft_color]
        )

    @property
    def ft_symbol(self) -> str:

        """
        returns the symbol for a 42 cell
        """

        return (self.__ft_symbol)

    @property
    def un_symbol(self) -> str:

        """
        returns the symbol for a cell which is not visited
        """

        return (self.__un_symbol)

    @property
    def vi_symbol(self) -> str:

        """
        returns the symbol for a visited cell, e.g. the path
        """

        return (self.__vi_symbol)

    @property
    def tr_symbol(self) -> str:

        """
        returns the symbol for a trace, not used yet
        """

        return (self.__tr_symbol)

    @property
    def st_symbol(self) -> str:

        """
        returns the symbol for the start of the maze
        """

        return (self.__st_symbol)

    @property
    def go_symbol(self) -> str:

        """
        returns the symbol for the goal of the maze
        """

        return (self.__go_symbol)

    def set_ft_symbol(self, symbol: str) -> None:
        """
        sets the symbol for a 42 cell
        raises TypeError or ValueError if it is not a single character
        """
        if (not isinstance(symbol, str)):
            raise TypeError(StringContainer.str_err % type(symbol))
        if (len(symbol) != 1):
            raise ValueError(StringContainer.len_err % symbol)

        self.__ft_symbol = symbol

    def set_un_symbol(self, symbol: str) -> None:
        """
        sets the symbol for a cell which is not visited
        raises TypeError or ValueError if it is not a single character
        """
        if (not isinstance(symbol, str)):
            raise TypeError(StringContainer.str_err % type(symbol))
        if (len(symbol) != 1):
            raise ValueError(StringContainer.len_err % symbol)

        self.__un_symbol = symbol

    def set_vi_symbol(self, symbol: str) -> None:
        """
        sets the symbol for a visited cell, e.g. the path
        raises TypeError or ValueError if it is not a single character
        """
        if (not isinstance(symbol, str)):
            raise TypeError(StringContainer.str_err % type(symbol))
        if (len(symbol) != 1):
            raise ValueError(StringContainer.len_err % symbol)

        self.__vi_symbol = symbol

    def set_tr_symbol(self, symbol: str) -> None:
        """
        sets the symbol for a trace, not used yet
        raises TypeError or ValueError if it is not a single character
        """
        if (not isinstance(symbol, str)):
            raise TypeError(StringContainer.str_err % type(symbol))
        if (len(symbol) != 1):
            raise ValueError(StringContainer.len_err % symbol)

        self.__tr_symbol = symbol

    def set_st_symbol(self, symbol: str) -> None:
        """
        sets the symbol for the start of the maze
        raises TypeError or ValueError if it is not a single character
        """
        if (not isinstance(symbol, str)):
            raise TypeError(StringContainer.str_err % type(symbol))
        if (len(symbol) != 1):
            raise ValueError(StringContainer.len_err % symbol)

        self.__st_symbol = symbol

    def set_go_symbol(self, symbol: str) -> None:
        """
        sets the symbol for the goal of the maze
        raises TypeError or ValueError if it is not a single character
        """
        if (not isinstance(symbol, str)):
            raise TypeError(StringContainer.str_err % type(symbol))
        if (len(symbol) != 1):
            raise ValueError(StringContainer.len_err % symbol)

        self.__go_symbol = symbol

    def _set_name(self, key: str) -> None:
        """
        stores the name of the style
        raises TypeError if key is not a string
        """
        if (not isinstance(key, str)):
            raise TypeError(StringContainer.str_err % type(key))
        self.__name = key

    def _init_values(self, values: dict[str, str]) -> None:
        """
        stores the colors of the symbols

        param values:
            an entry of the StyleSheet {'re_color': ..., 'ft_color': ...}
        """
        self.__re_color = values['re_color']
        self.__ft_color = values['ft_color']


class MetaStyleProto(abc.ABC):

    """
    Blueprint for Style, holds everything which belongs to one style

    stats:

        __name:     name of the style, e.g. 'greenred'
        __wall:     the style of the walls, see WallStyleProto
        __cell:     the style of the symbols, see CellStyleProto
    """

    __name: str
    __wall: WallStyleProto
    __cell: CellStyleProto

    @property
    def name(self) -> str:

        """
        returns the name of the style
        """

        return (self.__name)

    @property
    def wall(self) -> WallStyleProto:

        """
        returns the style of the walls
        """

        return (self.__wall)

    @property
    def cell(self) -> CellStyleProto:

        """
        returns the style of the symbols inside of the cells
        """

        return (self.__cell)

    @abc.abstractmethod
    def __init__(
        self, wall_style: str, cell_style: str
    ) -> None:

        """
        Blueprint: selects the styles of walls and cells by their names
        """

        pass

    def _set_name(self, key: str) -> None:
        """
        stores the name of the style
        raises TypeError if key is not a string
        """
        if (not isinstance(key, str)):
            raise TypeError(StringContainer.str_err % type(key))
        self.__name = key

    def _set_wall(self, wall_style: WallStyleProto) -> None:

        """
        stores the style of the walls
        raises TypeError if wall_style is not a style for walls
        """

        if (not isinstance(wall_style, WallStyleProto)):
            raise TypeError(StringContainer.style_err % type(wall_style))
        self.__wall = wall_style

    def _set_cell(self, cell_style: CellStyleProto) -> None:

        """
        stores the style of the symbols inside of the cells
        raises TypeError if cell_style is not a style for cells
        """

        if (not isinstance(cell_style, CellStyleProto)):
            raise TypeError(StringContainer.style_err % type(cell_style))
        self.__cell = cell_style
