#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import inspect
import os
import pydoc
import subprocess
import sys
import typing

import a_maze_ing
import mazegen
from base import MazeGenInputValidator
from maze import Maze
from maze.cells import RegularCell, FourtyTwoCell
from maze.construct import ConstructionWorker, Foreman
from maze.generate import MazeGenerator
from maze.map import RelativeMazeMap, MazeMap
from maze.move import MazeRunner
from maze.output import write_output
from maze.solve import PathFinder
from maze.ui import CLIOutput, Menu
from maze.ui.cli.styles import MetaStyle
from maze.values.constants import Directions

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++


class Settings:

    """
    contains the name which is displayed above the menu
    and the folder where this project is stored
    """

    programmers_name = "[programmers name]"
    folder = os.path.dirname(os.path.abspath(__file__))


class StringContainer:

    """
    contains all the texts of this script
    '%s' gets filled when the text is displayed
    """

    motivation = "  Hi %s,\n\tGirl, You can do I.T. :)"

    title = "  Menu: the order is a suggestion for reading the code\n"
    group = "\n  %s\n"
    item = "\t[%s]\t%-14s: %s\n"

    usage = "\n  how to use it, number or name:\n\n"
    usage += "\t4 / maze\t: display the documentation\n"
    usage += "\tc 4 / c maze\t: display the code\n"
    usage += "\tt 4 / t maze\t: run the tests\n"
    usage += "\tx\t\t: exit\n\n"
    usage += "  ('q' leaves documentation and code)\n\n"

    select = "  select: "

    invalid_inp = "  invalid input: '%s'\n"
    no_test = "  there is no test just for '%s'\n"
    test_start = "  running %s, this may take some seconds ...\n"
    test_passed = "\n  %s passed\n"
    test_failed = "\n  %s failed\n"

    line = "\n------------------------------------\n"


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class Topic(typing.NamedTuple):

    """
    one item of the menu

    stats:
        name:   the input which selects it, works as well as its number
        info:   its job in a few words
        obj:    the class, function or module to display
        test:   the module which tests it, empty if there is none
    """

    name: str
    info: str
    obj: typing.Any
    test: str


class DocContainer:

    """
    contains all the topics, sorted by groups

    the order is a suggestion for reading the code: it starts with the
    base and ends with the program, which puts everything together

    how to add another topic:
        add one line to groups, its number is created automaticly
    """

    groups: dict[str, list[Topic]] = {
        "the base": [
            Topic("directions", "values of the walls and directions",
                  Directions, "tests.test_maze"),
            Topic("cell", "one cell with four walls",
                  RegularCell, "tests.test_cells"),
            Topic("42cell", "locked cell of the 42 pattern",
                  FourtyTwoCell, "tests.test_cells"),
            Topic("maze", "holds the cells, opens and closes walls",
                  Maze, "tests.test_maze"),
        ],
        "maps": [
            Topic("relative map", "directions seen from one cell",
                  RelativeMazeMap, "tests.test_map"),
            Topic("map", "one relative map for each cell",
                  MazeMap, "tests.test_map"),
        ],
        "moving and building": [
            Topic("mazerunner", "walks through the maze",
                  MazeRunner, "tests.test_move"),
            Topic("construct", "carves the passages (both algorithms)",
                  ConstructionWorker, "tests.test_imperfect"),
            Topic("foreman", "looks for open 3x3 areas",
                  Foreman, "tests.test_imperfect"),
            Topic("pathfinder", "finds the shortest path",
                  PathFinder, "tests.test_pathfinder"),
            Topic("generator", "orchestrates all the classes above",
                  MazeGenerator, "tests.test_main"),
        ],
        "display": [
            Topic("style", "colours and symbols",
                  MetaStyle, "tests.test_menu"),
            Topic("output", "turns the maze into a string",
                  CLIOutput, "tests.test_cli"),
            Topic("menu", "asks the user, draws and animates",
                  Menu, "tests.test_menu"),
        ],
        "program": [
            Topic("validator", "checks and reads the config file",
                  MazeGenInputValidator, "tests.test_main"),
            Topic("output file", "writes the maze to OUTPUT_FILE",
                  write_output, "tests.test_output"),
            Topic("main", "the main program a_maze_ing.py",
                  a_maze_ing, "tests.test_main"),
            Topic("package", "front door of the pip package",
                  mazegen, ""),
        ],
    }

    @classmethod
    def get_topics(cls) -> list[Topic]:

        """
        returns the topics of all groups as one list
        the number of a topic in the menu is its index + 1
        """

        return ([topic for group in cls.groups.values() for topic in group])

    @classmethod
    def find(cls, key: str) -> typing.Optional[Topic]:

        """
        returns the topic with this number or name
        returns None if there is no such topic
        """

        for number, topic in enumerate(cls.get_topics(), 1):
            if (key in (str(number), topic.name)):
                return (topic)

        return (None)


# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


# ---------------------------- sniggle ----------------------------


def motivation() -> None:

    """
    prints a friendly greeting
    """

    print(StringContainer.motivation % Settings.programmers_name)


# ---------------------------- utils ----------------------------


def get_menu() -> str:

    """
    returns the menu as string: all the topics with their numbers
    and how to use it
    """

    menu: str
    number: int

    menu = StringContainer.title
    number = 0
    for name, topics in DocContainer.groups.items():
        menu += StringContainer.group % name
        for topic in topics:
            number += 1
            menu += StringContainer.item % (number, topic.name, topic.info)

    return (menu + StringContainer.usage)


def show_code(topic: Topic) -> None:

    """
    displays the code of the topic
    the first line contains the file, so it's easy to find
    """

    path: str

    path = os.path.relpath(inspect.getfile(topic.obj), Settings.folder)
    pydoc.pager("# ./%s\n\n%s" % (path, inspect.getsource(topic.obj)))


def run_test(topic: Topic) -> None:

    """
    runs the tests of the topic and prints the result
    """

    result: subprocess.CompletedProcess[bytes]

    if (not topic.test):
        print(StringContainer.no_test % topic.name)
        return

    print(StringContainer.test_start % topic.test, flush=True)
    result = subprocess.run(
        [sys.executable, "-m", topic.test], cwd=Settings.folder
    )

    if (result.returncode == 0):
        print(StringContainer.test_passed % topic.test)
    else:
        print(StringContainer.test_failed % topic.test)


def execute(inp: str) -> None:

    """
    executes one input of the user

        <topic>     displays the documentation
        c <topic>   displays the code
        t <topic>   runs the tests

    <topic> is a number or a name, everything else leads to a message
    """

    topic: typing.Optional[Topic]
    command: str

    command = ''
    topic = DocContainer.find(inp)
    if (topic is None and inp[:2] in ('c ', 't ')):
        command = inp[0]
        topic = DocContainer.find(inp[2:].strip())

    if (topic is None):
        print(StringContainer.invalid_inp % inp)
    elif (command == 'c'):
        show_code(topic)
    elif (command == 't'):
        run_test(topic)
    else:
        help(topic.obj)


# ---------------------------- run ----------------------------


def main() -> None:

    """
    displays the menu and executes the input
    again and again until the user enters 'x' (or ctrl + c / ctrl + d)
    """

    inp: str

    print(StringContainer.line)
    motivation()
    print('\n')
    print(get_menu(), end='')

    try:
        while ((inp := input(StringContainer.select).strip().lower()) != 'x'):
            os.system('clear')
            motivation()
            print('\n')
            print(get_menu(), end='')
            execute(inp)
    except (EOFError, KeyboardInterrupt):
        print()

    print(StringContainer.line)


# ++++++++++++++++++++++++++++ run ++++++++++++++++++++++++++++

if __name__ == '__main__':

    main()
