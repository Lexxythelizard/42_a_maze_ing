#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

# import typing
from maze.ui.cli.base import CLIContainer, MazeInterface
from maze.ui.cli.styles.base import CellStyleProto
import maze.cells as cells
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


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class Output(MazeInterface):

    """
    Output turns a maze into a string for the terminal

        .set_style()        selects the colors
        .set_compact()      selects the view
        .set_frame()        draws the walls
        .get_maze_output()  fills in the symbols and returns the result

    stats:

        __dom:              related Maze
        __frame_interface:  Utility Class see FrameInterface
        __frame:            the concatinated frame string with specifier %s
                            in the middle of each cell
        __settings:         container for settings

    -----------------------------------------------------------------------

    examples on a 4 x 4 Maze

    .frame

    <open and empty>                    <closed frame>

    '+   + +   + +   + +   +\\n'        '+ - + + - + + - + + - +\\n'
    '  %s     %s     %s     %s  \\n'    '| %s     %s     %s     %s |\\n'
    '+   + +   + +   + +   +\\n'        '+ - + + - + + - + + - +\\n'
    '+   + +   + +   + +   +\\n'        '+ - + + - + + - + + - +\\n'
    '  %s     %s     %s     %s  \\n'    '| %s     %s     %s     %s |\\n'
    '+   + +   + +   + +   +\\n'        '+ - + + - + + - + + - +\\n'
    '+   + +   + +   + +   +\\n'        '+ - + + - + + - + + - +\\n'
    '  %s     %s     %s     %s  \\n'    '| %s     %s     %s     %s |\\n'
    '+   + +   + +   + +   +\\n'        '+ - + + - + + - + + - +\\n'
    '+   + +   + +   + +   +\\n'        '+ - + + - + + - + + - +\\n'
    '  %s     %s     %s     %s  \\n'    '| %s     %s     %s     %s |\\n'
    '+   + +   + +   + +   +'           '+ - + + - + + - + + - +'

    <all cells closed>                  <etc>

    '+ - + + - + + - + + - +\\n'        ...
    '| %s | | %s | | %s | | %s |\\n'    ...
    '+ - + + - + + - + + - +\\n'        ...
    '+ - + + - + + - + + - +\\n'        ...
    '| %s | | %s | | %s | | %s |\\n'    ...
    '+ - + + - + + - + + - +\\n'        ...
    '+ - + + - + + - + + - +\\n'        ...
    '| %s | | %s | | %s | | %s |\\n'    ...
    '+ - + + - + + - + + - +\\n'        ...
    '+ - + + - + + - + + - +\\n'        ...
    '| %s | | %s | | %s | | %s |\\n'    ...
    '+ - + + - + + - + + - +'           ...

    -----------------------------------------------------------------------
    """

    def get_blank_maze_output(self) -> str:

        """
        just gets a maze output colored walls but empty cells
        """

        self.set_frame()
        return (self.frame % ((' ',) * (self.dom.width * self.dom.height)))

    def paint_symbol(self, symbol: str) -> str:

        """
        colors a symbol with the color of the 42, so it differs from the
        walls. Without a color (style 'default') it stays as it is
        """

        style: CellStyleProto

        style = self.settings.cell
        if (not style.ft_code):
            return (symbol)
        return (style.ft_code + symbol + CLIContainer.colors['reset'])

    def get_symbol(self, coord: tuple[int, int], show_path: bool) -> str:

        """
        gets the symbol for the middle of a cell, first match counts:

            42 cell                     X
            start (entry)               S
            goal (exit)                 G
            visited and show_path       *
            everything else             blank

        42 cells have to be the first ones: while the maze is generated
        they are visited as well
        """

        cell: cells.Cell
        style: CellStyleProto

        style = self.settings.cell
        cell = self.dom.cells[coord[0]][coord[1]]
        if (isinstance(cell, cells.FourtyTwoCell)):
            return (style.ft_symbol)
        if (coord == self.dom.start):
            return (self.paint_symbol(style.st_symbol))
        if (coord == self.dom.goal):
            return (self.paint_symbol(style.go_symbol))
        if (show_path and cell.visited):
            return (self.paint_symbol(style.vi_symbol))
        return (style.un_symbol)

    def get_maze_output(self, show_path: bool = True) -> str:

        """
        get maze output:
        walls according to style
        symbols according to style, see .get_symbol()

        param show_path:
            if False, visited cells look like all the others
            this just hides the path, the maze itself doesn't change
        """

        filling: list[str]

        filling = list()

        if (not self.frame):
            self.set_frame()

        # iterates through the whole array of cells
        for y in range(self.dom.height):
            for x in range(self.dom.width):
                filling.append(self.get_symbol((x, y), show_path))

        return (self.frame % tuple(filling))
