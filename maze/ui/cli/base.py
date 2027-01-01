#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import abc
import maze.cells as cells
import maze.ui.cli.styles as style
from maze.cells import FourtyTwoCell
from maze.obj import Maze
from maze.ui.cli.styles.base import MetaStyleProto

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
    maze_type_err = "Error: Expected Maze, got %s instead"


# ---------------------------- sniggle ----------------------------


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class CLIContainer:

    """
    contains everything a wall is made of: its characters and colors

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

    space = ' '
    wall_corner = '+'
    wall_vertical = '|'
    wall_horizontal = '-'
    wall_none = ' '

    wall_hori = "+ - +"
    prot_vert = "| x |"

    horizontal = "%s %s %s" % (wall_corner, "%s", wall_corner)
    vertical = "%s %s %s"


class CellInterface(abc.ABC):

    """
    CellInterface is not intended to be initalized and made as an
    utility class for CellInterface

    Cell could be colored or blank (default setting)
    specifier in the middle is always blank and made to be assinged/replaced
    or colored in a second step.

    for valid colors see: CLIContainer
    ------------------------------------------------------------
    Cell gets ASCII rendered in 3 lines:

    line\\cell   open cell:            close cell:

    top:         +   +$                + - +$
    middle:        %s  $               | %s |$
    bottom:      +   +$                + - +$
    ------------------------------------------------------------
    the specifier in the middle is meant to be used to fill it with
    any single character incl space which symbolized visited/unvisited/42
    """

    @staticmethod
    def get_cell_top(cell: cells.Cell, color: str = '') -> str:

        """
        gets the cell top as string, by default blank

        TOP:
        open:   +   +

        closed: + - +
        """

        wall_chr: str
        wall_str: str

        wall_chr = \
            CLIContainer.wall_horizontal \
            if cell.north_wall else CLIContainer.wall_none
        wall_str = CLIContainer.colors[color] if color else ''
        wall_str += CLIContainer.horizontal % wall_chr
        wall_str += CLIContainer.colors['reset'] if color else ''

        return (wall_str)

    @staticmethod
    def get_cell_middle(cell: cells.Cell, color: str = '') -> str:

        """
        DOCSTRING
        gets the cell middle as string, by default blank
        specifier is always blank

        MIDDLE:
        open:     %s  $

        closed: | %s  $    /  $ %s |    /  | %s |
        """

        wall_chr_left: str
        wall_chr_right: str
        wall_str: str

        wall_chr_right = CLIContainer.colors[color] if color else ''
        wall_chr_right += \
            CLIContainer.wall_vertical \
            if cell.east_wall else CLIContainer.wall_none
        wall_chr_right += CLIContainer.colors['reset'] if color else ''

        wall_chr_left = CLIContainer.colors[color] if color else ''
        wall_chr_left += \
            CLIContainer.wall_vertical \
            if cell.west_wall else CLIContainer.wall_none
        wall_chr_left += CLIContainer.colors['reset'] if color else ''

        wall_str = \
            CLIContainer.vertical % (wall_chr_left, "%s", wall_chr_right)
        return (wall_str)

    @staticmethod
    def get_cell_bottom(cell: cells.Cell, color: str = '') -> str:

        """
        gets the cell bottom as string, by default blank

        BOTTOM:
        open:   +   +

        closed: + - +
        """

        wall_chr: str
        wall_str: str

        wall_chr = \
            CLIContainer.wall_horizontal \
            if cell.south_wall else CLIContainer.wall_none
        wall_str = CLIContainer.colors[color] if color else ''
        wall_str += CLIContainer.horizontal % wall_chr
        wall_str += CLIContainer.colors['reset'] if color else ''

        return (wall_str)


class FrameInterface(abc.ABC):

    """
    FrameInterface is not intended to be initalized and made as an
    utility class for MazeInterface

    Cells could be colored or blank (default setting)
    regular cells and 42 cells have their own color
    specifier in the middle of each cell is always blank and
    made to be assinged/replaced or colored in a second step.

    for utility class CellInterface see: CellInterface
    ------------------------------------------------------------
    Row gets ASCII rendered in 3 lines:

    top:         get_cell_top()       of row y    x times
    middle:      get_cell_middle()    of row y    x times
    bottom:      get_cell_bottom()    of row y    x times
    ------------------------------------------------------------
    the specifier in the middle is meant to be used to fill it with
    any single character incl space which symbolized visited/unvisited/42
    """

    cell_interface: type[CellInterface] = CellInterface

    @classmethod
    def get_row_top(
        cls, maze: Maze, row: int, re_color: str = '', ft_color: str = ''
    ) -> str:

        """
        gets the row top as string, by default blank

        concatinates output of .cell_interface.get_cell_top()
        separated by space; line ended with newline

        params re_color, ft_color:
            names of the colors for regular cells and 42 cells,
            blank if empty
        """

        line: str

        line = ''
        for x in range(maze.width):
            cell = maze.cells[x][row]
            paint = ft_color if isinstance(cell, FourtyTwoCell) else re_color
            line += cls.cell_interface.get_cell_top(cell, paint)
            line += CLIContainer.space if ((x + 1) < maze.width) else '\n'

        return (line)

    @classmethod
    def get_row_middle(
        cls, maze: Maze, row: int, re_color: str = '', ft_color: str = ''
    ) -> str:

        """
        gets the row middle as string, by default blank
        specifier is always blank

        concatinates output of .cell_interface.get_cell_middle()
        separated by space; line ended with newline

        params re_color, ft_color:
            names of the colors for regular cells and 42 cells,
            blank if empty
        """

        line: str

        line = ''
        for x in range(maze.width):
            cell = maze.cells[x][row]
            paint = ft_color if isinstance(cell, FourtyTwoCell) else re_color
            line += cls.cell_interface.get_cell_middle(cell, paint)
            line += CLIContainer.space if ((x + 1) < maze.width) else '\n'

        return (line)

    @classmethod
    def get_row_bottom(
        cls, maze: Maze, row: int, re_color: str = '', ft_color: str = ''
    ) -> str:

        """
        gets the row bottom as string, by default blank

        concatinates output of .cell_interface.get_cell_bottom()
        separated by space; line ended with newline if not last row

        params re_color, ft_color:
            names of the colors for regular cells and 42 cells,
            blank if empty
        """

        line: str

        line = ''
        for x in range(maze.width):
            cell = maze.cells[x][row]
            paint = ft_color if isinstance(cell, FourtyTwoCell) else re_color
            line += cls.cell_interface.get_cell_bottom(cell, paint)
            line += CLIContainer.space if ((x + 1) < maze.width) else ''
        if (maze.height):
            line += '\n' if ((row + 1) < maze.height) else ''

        return (line)

    @classmethod
    def get_frame_one_color(cls, maze: Maze, color: str = '') -> str:

        """
        gets a uni-colored frame - blank by default
        specifiers are always blank

        param color:
            name of the color for all cells, blank if empty
        """

        frame: str

        frame = ''
        for y in range(maze.height):
            frame += cls.get_row_top(
                maze=maze, row=y, re_color=color, ft_color=color
            )
            frame += cls.get_row_middle(
                maze=maze, row=y, re_color=color, ft_color=color
            )
            frame += cls.get_row_bottom(
                maze=maze, row=y, re_color=color, ft_color=color
            )

        return (frame)

    @classmethod
    def get_frame(cls, maze: Maze, re_color: str, ft_color: str) -> str:

        """
        gets a frame with one color for regular cells and one for 42 cells
        specifiers are always blank

        params re_color, ft_color:
            names of the colors, blank if empty
        """

        frame: str

        frame = ''
        for y in range(maze.height):
            frame += cls.get_row_top(
                maze=maze, row=y, re_color=re_color, ft_color=ft_color
            )
            frame += cls.get_row_middle(
                maze=maze, row=y, re_color=re_color, ft_color=ft_color
            )
            frame += cls.get_row_bottom(
                maze=maze, row=y, re_color=re_color, ft_color=ft_color
            )

        return (frame)


class CompactFrame(FrameInterface):

    """
    CompactFrame is another way to draw the frame: neighbours share one
    wall instead of having their own one. It is made for big mazes and
    small terminals and can replace the FrameInterface at any time.

    20 x 15 cells need:
        FrameInterface:     119 columns, 45 lines
        CompactFrame:        81 columns, 31 lines
    ------------------------------------------------------------
    example with 2 x 2 cells:

    wall line 0:     +---+---+$
    cell line 0:     | %s   %s |$
    wall line 1:     +---+   +$
    cell line 1:     | %s   %s |$
    wall line 2:     +---+---+
    ------------------------------------------------------------
    It is enough to draw the north and the west wall of each cell, because
    the south wall of a cell is the north wall of the cell below
    (.open_wall() and .close_wall() of Maze always change both sides).
    Just the south and the east wall of the frame have to be added.

    A wall or corner which touches a 42 cell gets the color of the 42.
    """

    @staticmethod
    def paint(
        text: str,
        maze: Maze,
        neighbours: list[tuple[int, int]],
        re_color: str,
        ft_color: str
    ) -> str:

        """
        colors a wall or a corner, blank if the color is an empty string

        param neighbours:
            coords of all cells touching it, coords outside of the maze
            are allowed and get ignored
        """

        color: str

        color = re_color
        for x, y in neighbours:
            if (
                maze.validate_coord((x, y))
                and isinstance(maze.cells[x][y], FourtyTwoCell)
            ):
                color = ft_color

        if (not color):
            return (text)
        return (
            CLIContainer.colors[color] + text + CLIContainer.colors['reset']
        )

    @classmethod
    def get_wall_line(
        cls, maze: Maze, row: int, re_color: str = '', ft_color: str = ''
    ) -> str:

        """
        gets the line with the north walls of a row

        there is one more wall line than rows: if row is .height, it
        contains the south walls of the last row
        """

        line: str
        is_closed: bool

        line = ''
        for x in range(maze.width + 1):

            # up to four cells touch a corner
            line += cls.paint(
                CLIContainer.wall_corner, maze,
                [(x - 1, row - 1), (x, row - 1), (x - 1, row), (x, row)],
                re_color, ft_color
            )

            # the last corner has no wall on its right side
            if (x == maze.width):
                break

            if (row < maze.height):
                is_closed = maze.cells[x][row].north_wall
            else:
                is_closed = maze.cells[x][row - 1].south_wall
            line += cls.paint(
                (
                    CLIContainer.wall_horizontal
                    if is_closed else CLIContainer.wall_none
                ) * 3,
                maze, [(x, row - 1), (x, row)], re_color, ft_color
            )

        return (line)

    @classmethod
    def get_cell_line(
        cls, maze: Maze, row: int, re_color: str = '', ft_color: str = ''
    ) -> str:

        """
        gets the line with the west walls and the specifiers of a row
        and the east wall of the last cell
        """

        line: str
        is_closed: bool

        line = ''
        for x in range(maze.width + 1):

            if (x < maze.width):
                is_closed = maze.cells[x][row].west_wall
            else:
                is_closed = maze.cells[x - 1][row].east_wall
            line += cls.paint(
                (
                    CLIContainer.wall_vertical
                    if is_closed else CLIContainer.wall_none
                ),
                maze, [(x - 1, row), (x, row)], re_color, ft_color
            )

            if (x < maze.width):
                line += " %s "

        return (line)

    @classmethod
    def get_frame(cls, maze: Maze, re_color: str, ft_color: str) -> str:

        """
        gets the whole frame, wall lines and cell lines take turns
        specifiers are always blank
        """

        lines: list[str]

        lines = []
        for y in range(maze.height):
            lines.append(cls.get_wall_line(maze, y, re_color, ft_color))
            lines.append(cls.get_cell_line(maze, y, re_color, ft_color))
        lines.append(cls.get_wall_line(maze, maze.height, re_color, ft_color))
        return ('\n'.join(lines))

    @classmethod
    def get_frame_one_color(cls, maze: Maze, color: str = '') -> str:

        """
        gets a uni-colored frame - blank by default
        """

        return (cls.get_frame(maze, color, color))


class MazeInterface(abc.ABC):

    """
    MazeInterface is the Blueprint for Output

    stats:

        __dom:              related Maze
        __frame_interface:  Utility Class see FrameInterface
        __frame:            the concatinated frame string with specifier %s
                            in the middle of each cell
        __settings:         container for settings

    """

    __dom: Maze
    __frame_interface: type[FrameInterface] = FrameInterface
    __frame: str
    __settings: MetaStyleProto

    def __init__(
        self,
        dom: Maze,
    ) -> None:

        """
        creates an output for this maze with the style 'default'
        the frame is empty until .set_frame() was called

        param dom:
            the related Maze instance

        raises TypeError if dom is not a maze
        """

        if (not isinstance(dom, Maze)):
            raise TypeError(StringContainer.maze_type_err % type(dom))

        self.__dom = dom
        self.__frame = ''
        self.__settings = style.MetaStyle()

    @property
    def dom(self) -> Maze:

        """
        returns the related Maze instance
        """

        return (self.__dom)

    @property
    def frame_interface(self) -> type[FrameInterface]:

        """
        returns the class which draws the frame, see .set_compact()
        """

        return (self.__frame_interface)

    @property
    def frame(self) -> str:

        """
        returns the walls as string with a specifier (%s) for each cell
        """

        return (self.__frame)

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

    @property
    def size(self) -> tuple[int, int]:

        """
        returns the size of the related maze (width, height)
        """

        return (self.__dom.width, self.__dom.height)

    @property
    def settings(self) -> MetaStyleProto:

        """
        returns the selected style: .settings.wall and .settings.cell
        """

        return (self.__settings)

    def set_frame_blank(self) -> None:

        """
        gets a blank frame and assign it to .frame
        use .set_frame_blank() then use .frame to work with it
        """

        self.__frame = \
            self.__frame_interface.get_frame_one_color(maze=self.dom)

    def set_frame(self) -> None:

        """
        Sets the frame according to selected style,
        blank frame by default
        """

        if (self.settings.name == "default"):
            self.__frame = \
                self.__frame_interface.get_frame_one_color(maze=self.dom)

        self.__frame = \
            self.__frame_interface.get_frame(
                maze=self.dom,
                re_color=self.__settings.wall.re_color,
                ft_color=self.__settings.wall.ft_color
            )

    def set_style(self, style_name: str) -> None:

        """
        changes style by referending to string:
        <regular color><ft color>   example: 'greenred'
        if name does not exist: use 'default'
        """

        self.__settings = style.MetaStyle(style_name)

    def set_compact(self, compact: bool = True) -> None:

        """
        switches between the normal and the compact view
        works like .set_style(): call .set_frame() afterwards
        """

        self.__frame_interface = CompactFrame if compact else FrameInterface
