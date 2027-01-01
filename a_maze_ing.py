#!/usr/bin/python3

"""
Main program: reads a config file, generates a maze, writes it to the
output file and starts the interactive menu.

    python3 a_maze_ing.py config.txt
"""

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import os
import random
import sys
import typing
from base import MazeGenInputValidator
from maze.generate import MazeGenerator
from maze.output import write_output
from maze.ui import Menu

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++


class Settings:

    """
    contains the values to play with
    """

    # if there is no SEED in the config file: 0 - 999999
    random_seeds = 1000000


# ---------------------------- strings ----------------------------


class StringContainer:

    """
    contains all the texts of the main program
    """

    usage = "usage: python3 a_maze_ing.py <config file>"
    error = "Error: %s"
    ft_err = "maze is too small for the 42 pattern (needs at least 9 x 7)"
    overwrite_err = "OUTPUT_FILE is the config file itself, got '%s'"
    python_err = "OUTPUT_FILE can't be a python file, got '%s'"
    write_err = "can't write OUTPUT_FILE '%s': %s"
    goodbye = "\nbye :)"


# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


def print_error(message: object) -> None:

    """
    prints one line to stderr, so it doesn't get mixed up with the maze
    """

    print(StringContainer.error % message, file=sys.stderr)


def guard_output_file(config_file: str, output_file: str) -> None:

    """
    raises ValueError if writing the output would destroy the config file
    or a python file, e.g. a part of this program

    os.path.realpath() follows links, so a link to a python file is
    recognized as well.

    Comparing the names is not enough: "config.txt" and "./config.txt" or
    a link are different names for the same file. os.path.samefile() knows
    that, but needs two existing files.
    """

    if (os.path.realpath(output_file).lower().endswith(".py")):
        raise ValueError(StringContainer.python_err % output_file)

    if (
        os.path.exists(output_file)
        and os.path.samefile(config_file, output_file)
    ):
        raise ValueError(StringContainer.overwrite_err % output_file)


def load_config(filename: str) -> dict[str, typing.Any]:

    """
    checks the config file and returns its parameters as dict
    if there is no SEED, it gets a random one

    raises ValueError with the reason if the config file is invalid
    """

    params: dict[str, typing.Any]

    # each check relies on the one before, 'and' stops at the first False
    if (
        not (
            MazeGenInputValidator.validate_file(filename)
            and MazeGenInputValidator.validate_format(filename)
            and MazeGenInputValidator.validate_values(filename)
        )
    ):
        raise ValueError(
            "%s: %s" % (filename, MazeGenInputValidator.error)
        )

    params = MazeGenInputValidator.extract_param_dict(filename)
    guard_output_file(filename, params["OUTPUT_FILE"])
    if ("SEED" not in params):
        params["SEED"] = random.randrange(Settings.random_seeds)
    return (params)


def create_generator(params: dict[str, typing.Any]) -> MazeGenerator:

    """
    translates the parameters of the config file for the MazeGenerator
    raises ValueError if the maze is impossible
    """

    return (
        MazeGenerator(
            size=(params["WIDTH"], params["HEIGHT"]),
            entry=params["ENTRY"],
            exit=params["EXIT"],
            perfect=params["PERFECT"],
            seed=params["SEED"]
        )
    )


def run(filename: str) -> None:

    """
    the whole program in the right order: load, generate, write, menu
    """

    params: dict[str, typing.Any]
    generator: MazeGenerator
    message: str

    params = load_config(filename)
    generator = create_generator(params)
    generator.generate()

    # just a message, the maze is fine without the 42
    # the menu shows it again, because it clears the screen
    message = ''
    if (not generator.has_fourty_two):
        message = StringContainer.error % StringContainer.ft_err
        print_error(StringContainer.ft_err)

    # .strerror is the reason without number and filename
    try:
        write_output(generator, params["OUTPUT_FILE"])
    except OSError as error:
        raise ValueError(
            StringContainer.write_err
            % (params["OUTPUT_FILE"], error.strerror)
        )

    Menu(generator, params["OUTPUT_FILE"], message).run()


def main() -> int:

    """
    checks the arguments and catches all the expected errors
    returns the exit code: 0 if everything is fine, else 1
    """

    if (len(sys.argv) != 2):
        print(StringContainer.usage, file=sys.stderr)
        return (1)

    try:
        run(sys.argv[1])
    except (KeyboardInterrupt, EOFError):
        # ctrl + c and ctrl + d
        print(StringContainer.goodbye)
    except (ValueError, OSError) as error:
        # invalid config, impossible maze or a problem with a file
        print_error(error)
        return (1)
    return (0)


# ++++++++++++++++++++++++++++ run ++++++++++++++++++++++++++++

if __name__ == '__main__':

    sys.exit(main())
