#!/usr/bin/python3

"""
Small CLI to test the mazes visually with different sizes and seeds.

    python3 visual_test.py
    python3 visual_test.py 25 20
    python3 visual_test.py 25 20 --seed 7 --compact
"""

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
import maze.ui as ui
from maze.base import BlueprintMaze
from maze.cells import FourtyTwoCell
from maze.construct import ConstructionWorker, Foreman
from maze.obj import Maze
from test5 import carve_perfect, count_loops, get_exits

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++


class Settings:

    """
    contains the values to play with
    """

    max_size = 100
    delay = 0.15
    analyzer = "maze_analyzer.py"
    styles = ["greenred", "blueyellow", "yellowblue", "redgreen", "default"]


class Symbols:

    """
    contains the symbols for the middle of a cell
    """

    empty = ' '
    fourty_two = 'X'
    dead_end = 'D'
    worker = 'O'


class StringContainer:

    """
    contains the legend and the menu
    """

    legend = "  X: 42 cell    D: dead end    O: worker"
    menu = """
  1. next seed (or just press enter)
  2. choose seed
  3. choose size
  4. perfect / imperfect
  5. watch tear_down_perfection step by step
  6. change colours
  7. normal / compact view
  8. run maze_analyzer.py
  9. quit
"""


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class VisualTest:

    """
    Holds the current settings and the current maze

    stats:
        size:       (width, height)
        seed:       seed for the worker
        perfect:    if True, tear_down_perfection is skipped
        compact:    if True, neighbours share one wall in the output
        style:      index of the selected style in Settings.styles
        worker:     the worker who carved the current maze
        message:    printed once below the maze
    """

    def __init__(
        self, size: tuple[int, int], seed: int, perfect: bool, compact: bool
    ) -> None:

        """
        stores the settings and generates the first maze
        """

        self.size = size
        self.seed = seed
        self.perfect = perfect
        self.compact = compact
        self.style = 0
        self.message = ''
        self.worker = self.generate()

    @property
    def dom(self) -> BlueprintMaze:

        """
        returns the current maze
        """

        return (self.worker.dom)

    # ------------------------- generate -------------------------

    def generate(self) -> ConstructionWorker:

        """
        phase one, and if not .perfect phase two as well
        """

        worker: ConstructionWorker

        worker = carve_perfect(self.size, self.seed)
        if (not self.perfect):
            worker.init_tear_down()
            while (worker.tear_down_perfection()):
                pass
        return (worker)

    def animate(self) -> None:

        """
        starts with the perfect maze and draws each step of phase two
        """

        self.perfect = False
        self.worker = carve_perfect(self.size, self.seed)
        self.worker.init_tear_down()
        while (self.worker.tear_down_perfection()):
            self.draw(show_worker=True)
            print("\n  dead ends to check: %d" % len(self.worker.work_stack))
            time.sleep(Settings.delay)

    # ------------------------- output -------------------------

    def get_symbols(self, show_worker: bool) -> list[str]:

        """
        returns one symbol per cell, row by row
        """

        symbols: list[str]
        position: tuple[int, int]

        symbols = []
        position = self.worker.position
        for y in range(self.dom.height):
            for x in range(self.dom.width):
                self.worker._set_position((x, y))
                if (show_worker and (x, y) == position):
                    symbols.append(Symbols.worker)
                elif (isinstance(self.dom.cells[x][y], FourtyTwoCell)):
                    symbols.append(Symbols.fourty_two)
                elif (self.worker.count_exits() == 1):
                    symbols.append(Symbols.dead_end)
                else:
                    symbols.append(Symbols.empty)
        self.worker._set_position(position)
        return (symbols)

    def get_normal(self, symbols: list[str]) -> str:

        """
        uses CLIOutput, each cell is drawn with its own four walls
        """

        cli: ui.CLIOutput

        assert (isinstance(self.dom, Maze))
        cli = ui.CLIOutput(self.dom)
        cli.set_style(Settings.styles[self.style])
        cli.set_frame()
        return (cli.frame % tuple(symbols))

    def get_compact(self, symbols: list[str]) -> str:

        """
        neighbours share one wall, for big mazes and small terminals
        """

        width: int
        lines: list[str]

        width = self.dom.width
        lines = []
        for y in range(self.dom.height):
            top = ''
            middle = ''
            for x in range(width):
                cell = self.dom.cells[x][y]
                top += "+---" if cell.north_wall else "+   "
                middle += '|' if cell.west_wall else ' '
                middle += " %s " % symbols[y * width + x]
            lines += [top + '+', middle + '|']
        lines.append("+---" * width + '+')
        return ('\n'.join(lines))

    def draw(self, show_worker: bool = False) -> None:

        """
        clears the screen and draws the maze with its legend
        if show_worker is True, the position of the worker is marked
        """

        symbols: list[str]

        symbols = self.get_symbols(show_worker)
        os.system("clear")
        if (self.compact):
            print(self.get_compact(symbols))
        else:
            print(self.get_normal(symbols))
        print(StringContainer.legend)

    def print_stats(self) -> None:

        """
        prints settings, dead ends, loops and 3x3 caves of the current maze
        and the message, if there is one
        """

        exits: list[int]
        needed: int

        exits = get_exits(self.worker)
        print(
            "\n  size: %d x %d    seed: %d    %s" % (
                *self.size, self.seed,
                "perfect" if self.perfect else "imperfect"
            )
        )
        print(
            "  dead ends: %d    loops: %d    3x3 caves: %s" % (
                exits.count(1), count_loops(exits),
                Foreman(self.dom).contains_3x3_caves()
            )
        )

        needed = self.dom.width * (4 if self.compact else 6)
        if (needed > shutil.get_terminal_size().columns):
            print(
                "  NOTE: terminal is too small, needs %d columns%s" % (
                    needed, '' if self.compact else " (try 7. compact view)"
                )
            )
        if (self.message):
            print("\n" + self.message)
            self.message = ''

    def analyze(self) -> None:

        """
        writes the maze to a temporary file and runs the analyzer from 42
        """

        path: str

        if (not os.path.isfile(Settings.analyzer)):
            self.message = "  %s not found, please put it next to this file"
            self.message %= Settings.analyzer
            return

        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "maze.txt")
            with open(path, 'w') as f:
                f.write("%s\n" % str(self.dom).upper())
            self.message = subprocess.run(
                [sys.executable, Settings.analyzer, path],
                capture_output=True, text=True
            ).stdout

    # ------------------------- menu -------------------------

    def choose_seed(self) -> None:

        """
        asks the user for a seed, keeps the old one if it is invalid
        """

        try:
            self.seed = int(input("  seed: "))
        except ValueError:
            self.message = "  seed has to be an integer"

    def choose_size(self) -> None:

        """
        asks the user for width and height, keeps the old size if one of them
        is invalid
        """

        width: int
        height: int

        try:
            width = int(input("  width: "))
            height = int(input("  height: "))
        except ValueError:
            self.message = "  width and height have to be integers"
            return
        if (not is_valid_size(width, height)):
            self.message = "  width and height: 1 - %d" % Settings.max_size
            return
        self.size = (width, height)

    def execute(self, choice: str) -> bool:

        """
        executes one menu item, returns False if user wants to quit
        """

        if (choice in ['', '1']):
            self.seed += 1
        elif (choice == '2'):
            self.choose_seed()
        elif (choice == '3'):
            self.choose_size()
        elif (choice == '4'):
            self.perfect = not self.perfect
        elif (choice == '5'):
            self.animate()
        elif (choice == '6'):
            self.style = (self.style + 1) % len(Settings.styles)
        elif (choice == '7'):
            self.compact = not self.compact
        elif (choice == '8'):
            self.analyze()
        elif (choice == '9'):
            return (False)
        else:
            self.message = "  please choose 1 - 9"

        # just generate again if size, seed or mode has changed
        if (choice in ['', '1', '2', '3', '4']):
            self.worker = self.generate()
        return (True)

    def run(self) -> None:

        """
        draws the maze and executes the choices until the user quits
        """

        running: bool

        running = True
        while (running):
            self.draw()
            self.print_stats()
            print(StringContainer.menu)
            running = self.execute(input("  Choice? (1-9): ").strip())


# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


def is_valid_size(width: int, height: int) -> bool:

    """
    returns True if both are between 1 and Settings.max_size
    """

    return (
        1 <= width <= Settings.max_size and 1 <= height <= Settings.max_size
    )


def main() -> None:

    """
    reads the arguments and starts the menu
    """

    parser: argparse.ArgumentParser

    parser = argparse.ArgumentParser(description="test mazes visually")
    parser.add_argument("width", type=int, nargs='?', default=20)
    parser.add_argument("height", type=int, nargs='?', default=15)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--perfect", action="store_true")
    parser.add_argument("--compact", action="store_true")
    args = parser.parse_args()

    if (not is_valid_size(args.width, args.height)):
        parser.error("width and height: 1 - %d" % Settings.max_size)

    try:
        VisualTest(
            (args.width, args.height), args.seed, args.perfect, args.compact
        ).run()
    except (KeyboardInterrupt, EOFError):
        print("\n  bye :)")


# ++++++++++++++++++++++++++++ run ++++++++++++++++++++++++++++

if __name__ == '__main__':

    main()
