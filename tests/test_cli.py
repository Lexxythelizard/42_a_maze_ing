#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import typing
import maze
from maze.ui.cli.obj import Output
from maze.cells import Cell, FourtyTwoCell
from maze.ui.cli.styles import MetaStyle
# import maze.ui.cli.base as sniggle

# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


def test_cell_interface_no_colors() -> None:

    """
    draws top, middle and bottom of a single cell with different walls
    """

    test: Output
    dom: maze.Maze
    cell: Cell

    dom = maze.Maze((4, 4))
    test = Output(
        dom=dom
    )
    cell = dom.cells[0][0]

    print("test CellInterface no colors :\t\t\t", end='')

    assert (test.dom == dom)
    assert (
        test.frame_interface.cell_interface.get_cell_top(cell) == "+   +"
    )
    assert (
        test.frame_interface.cell_interface.get_cell_middle(cell) == "  %s  "
    )
    assert (
        test.frame_interface.cell_interface.get_cell_bottom(cell) == "+   +"
    )
    dom.close_frame()
    assert (
        test.frame_interface.cell_interface.get_cell_top(cell) == "+ - +"
    )
    assert (
        test.frame_interface.cell_interface.get_cell_middle(cell) == "| %s  "
    )
    assert (
        test.frame_interface.cell_interface.get_cell_bottom(cell) == "+   +"
    )
    dom.close_wall((0, 0), 'east')
    dom.close_wall((0, 0), 'south')
    assert (
        test.frame_interface.cell_interface.get_cell_top(cell) == "+ - +"
    )
    assert (
        test.frame_interface.cell_interface.get_cell_middle(cell) == "| %s |"
    )
    assert (
        test.frame_interface.cell_interface.get_cell_bottom(cell) == "+ - +"
    )
    cell = dom.cells[0][1]
    assert (
        test.frame_interface.cell_interface.get_cell_top(cell) == "+ - +"
    )
    assert (
        test.frame_interface.cell_interface.get_cell_middle(cell) == "| %s  "
    )
    assert (
        test.frame_interface.cell_interface.get_cell_bottom(cell) == "+   +"
    )
    print("[O.K.]")


def test_cell_interface_colors() -> None:

    """
    the same with a color: each part starts with its code and ends with reset
    """

    test: Output
    dom: maze.Maze
    cell: Cell

    dom = maze.Maze((4, 4))
    test = Output(
        dom=dom
    )
    cell = dom.cells[0][0]

    print("test CellInterface with colors :\t\t", end='')

    assert (test.dom == dom)
    assert (
        test.frame_interface.cell_interface.get_cell_top(cell, 'green') ==
        "\033[32m+   +\033[0m"
    )
    assert (
        test.frame_interface.cell_interface.get_cell_middle(cell, 'green') ==
        "\033[32m \033[0m %s \033[32m \033[0m"
    )
    assert (
        test.frame_interface.cell_interface.get_cell_bottom(cell, 'green') ==
        "\033[32m+   +\033[0m"
    )

    dom.close_frame()
    assert (
        test.frame_interface.cell_interface.get_cell_top(cell, 'green') ==
        "\033[32m+ - +\033[0m"
    )
    assert (
        test.frame_interface.cell_interface.get_cell_middle(cell, 'green') ==
        "\033[32m|\033[0m %s \033[32m \033[0m"
    )
    assert (
        test.frame_interface.cell_interface.get_cell_bottom(cell, 'green') ==
        "\033[32m+   +\033[0m"
    )

    dom.close_wall((0, 0), 'east')
    dom.close_wall((0, 0), 'south')
    assert (
        test.frame_interface.cell_interface.get_cell_top(cell, 'green') ==
        "\033[32m+ - +\033[0m"
    )
    assert (
        test.frame_interface.cell_interface.get_cell_middle(cell, 'green') ==
        "\033[32m|\033[0m %s \033[32m|\033[0m"
    )
    assert (
        test.frame_interface.cell_interface.get_cell_bottom(cell, 'green') ==
        "\033[32m+ - +\033[0m"
    )
    print("[O.K.]")


def test_frame_interface_no_colors() -> None:

    """
    draws top, middle and bottom of whole rows
    """

    test: Output
    dom: maze.Maze

    dom = maze.Maze((4, 4))
    test = Output(
        dom=dom
    )

    print("test FrameInterface no colors :\t\t\t", end='')

    assert (test.dom == dom)
    assert (
        test.frame_interface.get_row_top(dom, 0) ==
        "+   + +   + +   + +   +\n"
    )
    assert (
        test.frame_interface.get_row_middle(dom, 0) ==
        "  %s     %s     %s     %s  \n"
    )
    assert (
        test.frame_interface.get_row_bottom(dom, 0) ==
        "+   + +   + +   + +   +\n"
    )
    assert (
        test.frame_interface.get_row_bottom(dom, 3) ==
        "+   + +   + +   + +   +"
    )
    dom.close_frame()
    assert (
        test.frame_interface.get_row_top(dom, 0) ==
        "+ - + + - + + - + + - +\n"
    )
    assert (
        test.frame_interface.get_row_middle(dom, 0) ==
        "| %s     %s     %s     %s |\n"
    )
    assert (
        test.frame_interface.get_row_bottom(dom, 0) ==
        "+   + +   + +   + +   +\n"
    )
    assert (
        test.frame_interface.get_row_bottom(dom, 3) ==
        "+ - + + - + + - + + - +"
    )
    dom.close_wall((1, 1), 'west')
    assert (
        test.frame_interface.get_row_middle(dom, 1) ==
        "| %s | | %s     %s     %s |\n"
    )
    print("[O.K.]")


def test_frame_interface_colors() -> None:

    """
    the same with colors: each part starts with its code and ends with reset
    42 cells get their own color
    """

    test: Output
    dom: maze.Maze

    dom = maze.Maze((4, 4))
    test = Output(
        dom=dom
    )

    print("test FrameInterface with colors :\t\t", end='')

    assert (test.dom == dom)
    assert (
        test.frame_interface.get_row_top(dom, 0, 'green', 'red') ==
        ' '.join(["\033[32m+   +\033[0m"] * 4) + '\n'
    )
    assert (
        test.frame_interface.get_row_middle(dom, 0, 'green', 'red') ==
        ' '.join(["\033[32m \033[0m %s \033[32m \033[0m"] * 4) + '\n'
    )
    assert (
        test.frame_interface.get_row_bottom(dom, 0, 'green', 'red') ==
        ' '.join(["\033[32m+   +\033[0m"] * 4) + '\n'
    )

    dom = maze.Maze((9, 7))
    assert (dom.set_fourty_two() is True)
    for y in range(dom.height):
        line = test.frame_interface.get_row_top(dom, y, 'green', 'red')
        for x in range(dom.width):
            is_42 = isinstance(dom.cells[x][y], FourtyTwoCell)
            part = "\033[31m+ - +\033[0m" if is_42 else "\033[32m"
            assert (line.startswith(part))
            line = line[len("\033[32m+   +\033[0m "):]
    print("[O.K.]")


def test_guards() -> None:

    """
    something else than a maze or a style leads to a TypeError
    an unknown style leads to 'default'
    """

    test: Output
    wrong: typing.Any

    print("test guards of output and styles :\t\t", end='')

    wrong = "maze"
    try:
        Output(dom=wrong)
        assert (False)
    except TypeError as error:
        assert ("Expected Maze" in str(error))

    for setter in (MetaStyle()._set_wall, MetaStyle()._set_cell):
        try:
            setter(wrong)
            assert (False)
        except TypeError as error:
            assert ("Expected a style" in str(error))

    test = Output(dom=maze.Maze((4, 4)))
    test.set_style("no style")
    assert (test.settings.name == "default")
    print("[O.K.]")


def test_maze_interface_no_colors() -> None:

    """
    draws whole mazes, changes are visible after .set_frame_blank()
    prints some examples in the end
    """

    test: Output
    dom: maze.Maze
    ctrl_1: str
    ctrl_2: str
    ctrl_3: str

    dom = maze.Maze((4, 4))
    test = Output(
        dom=dom
    )
    ctrl_1 = "+   + +   + +   + +   +\n"
    ctrl_1 += "  %s     %s     %s     %s  \n"
    ctrl_1 += "+   + +   + +   + +   +\n"
    ctrl_1 += "+   + +   + +   + +   +\n"
    ctrl_1 += "  %s     %s     %s     %s  \n"
    ctrl_1 += "+   + +   + +   + +   +\n"
    ctrl_1 += "+   + +   + +   + +   +\n"
    ctrl_1 += "  %s     %s     %s     %s  \n"
    ctrl_1 += "+   + +   + +   + +   +\n"
    ctrl_1 += "+   + +   + +   + +   +\n"
    ctrl_1 += "  %s     %s     %s     %s  \n"
    ctrl_1 += "+   + +   + +   + +   +"

    ctrl_2 = "+ - + + - + + - + + - +\n"
    ctrl_2 += "| %s     %s     %s     %s |\n"
    ctrl_2 += "+   + +   + +   + +   +\n"
    ctrl_2 += "+   + +   + +   + +   +\n"
    ctrl_2 += "| %s     %s     %s     %s |\n"
    ctrl_2 += "+   + +   + +   + +   +\n"
    ctrl_2 += "+   + +   + +   + +   +\n"
    ctrl_2 += "| %s     %s     %s     %s |\n"
    ctrl_2 += "+   + +   + +   + +   +\n"
    ctrl_2 += "+   + +   + +   + +   +\n"
    ctrl_2 += "| %s     %s     %s     %s |\n"
    ctrl_2 += "+ - + + - + + - + + - +"

    ctrl_3 = "+ - + + - + + - + + - +\n"
    ctrl_3 += "| %s     %s     %s     %s |\n"
    ctrl_3 += "+ - + +   + +   + +   +\n"
    ctrl_3 += "+ - + +   + +   + +   +\n"
    ctrl_3 += "| %s | | %s     %s     %s |\n"
    ctrl_3 += "+   + + - + + - + +   +\n"
    ctrl_3 += "+   + + - + + - + +   +\n"
    ctrl_3 += "| %s     %s     %s     %s |\n"
    ctrl_3 += "+   + +   + +   + +   +\n"
    ctrl_3 += "+   + +   + +   + +   +\n"
    ctrl_3 += "| %s     %s     %s     %s |\n"
    ctrl_3 += "+ - + + - + + - + + - +"

    print("test MazeInterface no colors :\t\t\t", end='')

    assert (test.dom == dom)
    test.set_frame_blank()
    assert (test.frame == ctrl_1)
    dom.close_frame()
    assert (test.frame == ctrl_1)
    test.set_frame_blank()
    assert (test.frame == ctrl_2)
    dom.close_wall((0, 0), 'south')
    dom.close_wall((1, 1), 'west')
    dom.close_wall((1, 1), 'south')
    dom.close_wall((2, 2), 'north')
    assert (test.frame == ctrl_2)
    test.set_frame_blank()
    assert (test.frame == ctrl_3)

    print("[O.K.]")

    print(
        test.frame_interface.cell_interface.get_cell_top(dom.cells[0][0])
    )
    print(
        test.frame_interface.cell_interface.get_cell_middle(dom.cells[0][0])
    )
    print(
        test.frame_interface.cell_interface.get_cell_bottom(dom.cells[0][0])
    )
    dom.close_frame()
    print(
        test.frame_interface.cell_interface.get_cell_top(dom.cells[0][0])
    )
    print(
        test.frame_interface.cell_interface.get_cell_middle(dom.cells[0][0])
    )
    print(
        test.frame_interface.cell_interface.get_cell_bottom(dom.cells[0][0])
    )
    print(
        test.frame_interface.cell_interface.get_cell_top(
            dom.cells[0][0],
            color='green'
        )
    )
    print(
        test.frame_interface.cell_interface.get_cell_middle(
            dom.cells[0][0],
            color='green'
        )
    )
    print(
        test.frame_interface.cell_interface.get_cell_bottom(
            dom.cells[0][0],
            color='green')
    )


# ---------------------------- utils ----------------------------

# def ...

# ---------------------------- run ----------------------------


def main() -> None:

    """
    runs all tests of this file, stops at the first failed assert
    """

    print("\n------------------------------------\n")
    test_cell_interface_no_colors()
    test_cell_interface_colors()
    test_frame_interface_no_colors()
    test_frame_interface_colors()
    test_guards()
    test_maze_interface_no_colors()
    print("\n------------------------------------")


# ++++++++++++++++++++++++++++ run ++++++++++++++++++++++++++++

if __name__ == '__main__':

    main()
