#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import contextlib
import io
import os
import re
import tempfile
from unittest import mock
import maze.ui as ui
from maze.cells import FourtyTwoCell
from maze.generate import MazeGenerator
from maze.output import format_output
from maze.ui.menu.obj import Settings

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

SIZES = [(1, 9), (4, 5), (9, 7), (20, 15)]

# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


def create(size: tuple[int, int], seed: int = 42) -> MazeGenerator:

    """
    generates a maze from the upper left to the lower right corner
    """

    generator: MazeGenerator

    generator = MazeGenerator(
        size, (0, 0), (size[0] - 1, size[1] - 1), min(size) == 1, seed
    )
    generator.generate()
    return (generator)


def draw(
    generator: MazeGenerator,
    compact: bool,
    show_path: bool,
    style: str = "default"
) -> str:

    """
    returns the maze as string, drawn with these settings
    """

    cli: ui.CLIOutput

    cli = ui.CLIOutput(generator.dom)
    cli.set_style(style)
    cli.set_compact(compact)
    cli.set_frame()
    return (cli.get_maze_output(show_path))


def remove_colors(text: str) -> str:

    """
    returns the text without the ANSI codes of the colors
    """

    return (re.sub(r"\033\[\d*m", '', text))


def play(generator: MazeGenerator, output_file: str, *inputs: str) -> str:

    """
    runs the menu, each input is one answer of the user
    returns everything the menu has printed
    """

    screen: io.StringIO

    screen = io.StringIO()
    with (
        contextlib.redirect_stdout(screen),
        mock.patch("builtins.input", side_effect=inputs)
    ):
        ui.Menu(generator, output_file).run()
    return (screen.getvalue())


def read(path: str) -> str:

    """
    returns the content of a file
    """

    with open(path, 'r') as f:
        return (f.read())


# ---------------------------- tests ----------------------------


def test_symbols() -> None:

    """
    checks each wall and each symbol in the normal and the compact view
    """

    print("test walls and symbols in both views :\t", end='')

    for size in SIZES:
        generator = create(size)
        dom = generator.dom
        before = (str(dom), [[c.visited for c in col] for col in dom.cells])

        for compact in [True, False]:
            # distance between two cells and position of the first one
            step_x, step_y = (4, 2) if compact else (6, 3)
            for show_path in [True, False]:
                lines = draw(generator, compact, show_path).split('\n')

                for x in range(size[0]):
                    for y in range(size[1]):
                        cell = dom.cells[x][y]
                        column = 2 + x * step_x
                        row = 1 + y * step_y

                        # each wall of each cell
                        assert (
                            [
                                lines[row - 1][column] != ' ',
                                lines[row][column + 2] != ' ',
                                lines[row + 1][column] != ' ',
                                lines[row][column - 2] != ' '
                            ] == [
                                cell.north_wall, cell.east_wall,
                                cell.south_wall, cell.west_wall
                            ]
                        )

                        # the symbol in the middle
                        symbol = ' '
                        if (isinstance(cell, FourtyTwoCell)):
                            symbol = 'X'
                        elif ((x, y) == dom.start):
                            symbol = 'S'
                        elif ((x, y) == dom.goal):
                            symbol = 'G'
                        elif (show_path and cell.visited):
                            symbol = '*'
                        assert (lines[row][column] == symbol)

                # path has one step less than cells, S and G aren't stars
                assert (
                    ''.join(lines).count('*')
                    == (len(generator.path) - 1 if show_path else 0)
                )

        # drawing doesn't change the maze
        assert (
            before
            == (str(dom), [[c.visited for c in col] for col in dom.cells])
        )

    print("[O.K.]")


def test_colors() -> None:

    """
    colors don't change the characters, 'default' has no colors at all
    """

    print("test colours :\t\t\t\t", end='')

    generator = create((20, 15))
    for compact in [True, False]:
        blank = draw(generator, compact, True)
        assert ("\033" not in blank)
        for style in Settings.styles[:-1]:
            output = draw(generator, compact, True, style)
            assert (output != blank)
            assert (remove_colors(output) == blank)

        # green walls, red 42, red path
        output = draw(generator, compact, True, "greenred")
        assert ("\033[32m" in output and "\033[31m*\033[0m" in output)

    print("[O.K.]")


def test_menu() -> None:

    """
    tries out each item of the menu, wrong inputs and a broken output file
    """

    print("test menu :\t\t\t\t", end='')

    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "maze.txt")

        # new maze: next seed, and the file fits to the maze
        generator = create((20, 15))
        screen = play(generator, path, '1', ' 1 ', '7')
        assert (generator.seed == 44)
        assert ("seed: 42 " in screen and "seed: 44 " in screen)
        assert (read(path) == format_output(generator))
        assert (remove_colors(draw(generator, True, False)) in
                remove_colors(screen))

        # renew: same seed, same maze, and the file gets written again
        before = format_output(generator)
        os.remove(path)
        screen = play(generator, path, '2', '7')
        assert ("same seed (44), same maze" in screen)
        assert (generator.seed == 44)
        assert (format_output(generator) == before == read(path))

        # show / hide path
        assert ('*' not in play(generator, path, '7'))
        assert ('*' in play(generator, path, '3', '7'))
        assert (play(generator, path, '3', '3', '7').count('*')
                == len(generator.path) - 1)

        # colours: after the last style it starts again
        count = len(Settings.styles)
        screen = play(generator, path, *['4'] * count, '7')
        first = draw(generator, True, False, Settings.styles[0])
        assert (screen.count(first) == 2)

        # normal view
        screen = play(generator, path, '6', '7')
        assert (draw(generator, False, False, Settings.styles[0]) in screen)

        # wrong input
        for choice in ['', '0', '8', '-1', "abc", '²', "1 1"]:
            screen = play(generator, path, choice, '7')
            assert ("please choose 1 - 7" in screen)
        assert (generator.seed == 44)

        # a problem with the file: message, but no crash
        screen = play(generator, os.path.join(folder, "nope", "a"), '1', '7')
        assert ("Error: can't write OUTPUT_FILE" in screen)
        assert ("seed: 45 " in screen)

    print("[O.K.]")


def test_animation() -> None:

    """
    an animation leads to the same maze, a small terminal just to a message
    """

    print("test animation :\t\t\t", end='')

    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "maze.txt")
        generator = create((20, 15))

        # same maze as without an animation
        with (
            mock.patch("time.sleep") as sleep,
            mock.patch.dict(os.environ, {"COLUMNS": "100", "LINES": "50"})
        ):
            screen = play(generator, path, '3', '5', '1', '7')
        assert (200 < sleep.call_count < 400)
        assert (str(generator.dom) == str(create((20, 15), 43).dom))
        assert (read(path) == format_output(generator))

        # no stars while generating: 2 drawings contain the path
        assert (
            screen.count('*')
            == len(create((20, 15)).path) * 2 + len(generator.path) - 3
        )

        # terminal is too small: message, but still a new maze
        with (
            mock.patch("time.sleep") as sleep,
            mock.patch.dict(os.environ, {"COLUMNS": "80", "LINES": "24"})
        ):
            screen = play(generator, path, '5', '1', '7')
        assert (sleep.call_count == 0 and generator.seed == 44)
        assert ("needs 81 x 32" in screen)

    print("[O.K.]")


# ---------------------------- run ----------------------------


def main() -> None:

    """
    runs all tests of this file, stops at the first failed assert
    """

    print("\n------------------------------------\n")
    test_symbols()
    test_colors()
    test_menu()
    test_animation()
    print("\n------------------------------------")


# ++++++++++++++++++++++++++++ run ++++++++++++++++++++++++++++

if __name__ == '__main__':

    main()
