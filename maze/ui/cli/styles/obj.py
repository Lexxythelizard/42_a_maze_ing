#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

# import typing
from maze.ui.cli.styles.base \
    import WallStyleProto, CellStyleProto, MetaStyleProto
# import maze.cells as cells
# from maze.obj import Maze
# from maze.values.constants import Directions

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

    coord_type_err_0 = "Error: Expected tuple[int, int], got %s"
    coord_type_err_1 = "Error: Expected tuple[int, int], got tuple[%s, %s]"


# ---------------------------- sniggle ----------------------------


class StyleSheet:

    """
    contains all the styles and the default symbols

    the name of a style is made of two colors: <regular color><ft color>
        example: 'greenred' means green walls and a red 42

    how to add another style:
        create a dict like the ones below and add it to color_styles
        a new color has to be added to ColorCodes and CLIContainer before
    """

    default = {'re_color': '', 'ft_color': ''}

    redred = {'re_color': 'red', 'ft_color': 'red'}
    redgreen = {'re_color': 'red', 'ft_color': 'green'}
    redblue = {'re_color': 'red', 'ft_color': 'blue'}
    redyellow = {'re_color': 'red', 'ft_color': 'yellow'}

    greenred = {'re_color': 'green', 'ft_color': 'red'}
    greengreen = {'re_color': 'green', 'ft_color': 'green'}
    greenblue = {'re_color': 'green', 'ft_color': 'blue'}
    greenyellow = {'re_color': 'green', 'ft_color': 'yellow'}

    bluered = {'re_color': 'blue', 'ft_color': 'red'}
    bluegreen = {'re_color': 'blue', 'ft_color': 'green'}
    blueblue = {'re_color': 'blue', 'ft_color': 'blue'}
    blueyellow = {'re_color': 'blue', 'ft_color': 'yellow'}

    yellowred = {'re_color': 'yellow', 'ft_color': 'red'}
    yellowgreen = {'re_color': 'yellow', 'ft_color': 'green'}
    yellowblue = {'re_color': 'yellow', 'ft_color': 'blue'}
    yellowyellow = {'re_color': 'yellow', 'ft_color': 'yellow'}

    color_styles = {
        'default': default,
        'redred': redred,
        'redgreen': redgreen,
        'redblue': redblue,
        'redyellow': redyellow,
        'greenred': greenred,
        'greengreen': greengreen,
        'greenblue': greenblue,
        'greenyellow': greenyellow,
        'bluered': bluered,
        'bluegreen': bluegreen,
        'blueblue': blueblue,
        'blueyellow': blueyellow,
        'yellowred': yellowred,
        'yellowgreen': yellowgreen,
        'yellowblue': yellowblue,
        'yellowyellow': yellowyellow
    }

    un_symbol_default = ' '
    vi_symbol_default = '*'
    tr_symbol_default = 'O'
    ft_symbol_default = 'X'
    st_symbol_default = 'S'
    go_symbol_default = 'G'


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class WallStyle(WallStyleProto):

    """
    WallStyle contains the colors of the walls
    """

    def __init__(self, key: str = 'default') -> None:

        """
        looks up the colors in the StyleSheet
        if the name does not exist: use 'default'
        """

        name = key if key in StyleSheet.color_styles.keys() else 'default'
        self._set_name(name)
        self._init_values(StyleSheet.color_styles[self.name])


class CellStyle(CellStyleProto):

    """
    CellStyle contains the symbols inside of the cells and their colors
    """

    def __init__(self, key: str = 'default') -> None:

        """
        looks up the colors in the StyleSheet and sets the default symbols
        if the name does not exist: use 'default'
        """

        name = key if key in StyleSheet.color_styles.keys() else 'default'
        self._set_name(name)
        self._init_values(StyleSheet.color_styles[self.name])
        self.set_ft_symbol(StyleSheet.ft_symbol_default)
        self.set_un_symbol(StyleSheet.un_symbol_default)
        self.set_vi_symbol(StyleSheet.vi_symbol_default)
        self.set_tr_symbol(StyleSheet.tr_symbol_default)
        self.set_st_symbol(StyleSheet.st_symbol_default)
        self.set_go_symbol(StyleSheet.go_symbol_default)


class MetaStyle(MetaStyleProto):

    """
    MetaStyle combines the WallStyle and the CellStyle with the same name
    so one name is enough to select everything
    """

    def __init__(self, key: str = 'default') -> None:

        """
        creates both styles
        if the name does not exist: use 'default'
        """

        name = key if key in StyleSheet.color_styles.keys() else 'default'
        self._set_name(name)
        self._set_wall(WallStyle(self.name))
        self._set_cell(CellStyle(self.name))
