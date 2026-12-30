#!/usr/bin/python3

"""
Main program: reads a config file, generates a maze, writes it to the
output file and displays it.

    python3 a_maze_ing.py config.txt
"""

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import os
import random
import sys
import typing
import maze.ui as ui
from base import MazeGenInputValidator
from maze.generate import MazeGenerator

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++


class Settings:

    style = "greenred"
    # if there is no SEED in the config file: 0 - 999999
    random_seeds = 1000000


# ---------------------------- strings ----------------------------


class StringContainer:

    usage = "usage: python3 a_maze_ing.py <config file>"
    error = "Error: %s"
    ft_err = "maze is too small for the 42 pattern (needs at least 9 x 7)"
    stats = "size: %d x %d    seed: %d    %s    shortest path: %d steps"
    overwrite_err = "OUTPUT_FILE is the config file itself, got '%s'"
    goodbye = "\nbye :)"

    # maze, blank line, entry, exit, shortest path
    # each line has to end with a newline, even the last one
    output = "%s\n\n%d,%d\n%d,%d\n%s\n"


# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


def print_error(message: object) -> None:

    """
    prints one line to stderr, so it doesn't get mixed up with the maze
    """

    print(StringContainer.error % message, file=sys.stderr)


def guard_output_file(config_file: str, output_file: str) -> None:

    """
    raises ValueError if writing the output would destroy the config file

    Comparing the names is not enough: "config.txt" and "./config.txt" or
    a link are different names for the same file. os.path.samefile() knows
    that, but needs two existing files.
    """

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


def format_output(generator: MazeGenerator) -> str:

    """
    returns the content of the output file as the subject asks for it:

        9515...     one hexadecimal digit per cell, one line per row
        ac2a...
                    blank line
        0,0         entry
        19,14       exit
        EESSW...    shortest path

    str(dom) already is the first part, just without the last newline
    """

    return (
        StringContainer.output % (
            generator.dom,
            *generator.dom.start,
            *generator.dom.goal,
            generator.path
        )
    )


def write_output(generator: MazeGenerator, filename: str) -> None:

    """
    writes the current maze to the output file
    an existing file gets replaced, so it always contains just one maze

    raises OSError if it is not possible to write the file

    NOTE:
    call .generate() first, otherwise there is no entry, exit and path
    """

    with open(filename, 'w') as f:
        f.write(format_output(generator))


def display(generator: MazeGenerator) -> None:

    """
    prints the maze with its shortest path and a line with its stats
    """

    cli: ui.CLIOutput

    cli = ui.CLIOutput(generator.dom)
    cli.set_style(Settings.style)
    cli.set_frame()
    print(cli.get_maze_output())
    print(
        StringContainer.stats % (
            *generator.dom.size,
            generator.seed,
            "perfect" if generator.perfect else "imperfect",
            len(generator.path)
        )
    )


def run(filename: str) -> None:

    """
    the whole program in the right order: load, generate, write, display
    """

    params: dict[str, typing.Any]
    generator: MazeGenerator

    params = load_config(filename)
    generator = create_generator(params)
    generator.generate()

    # just a message, the maze is fine without the 42
    if (not generator.has_fourty_two):
        print_error(StringContainer.ft_err)

    write_output(generator, params["OUTPUT_FILE"])
    display(generator)
    # TODO: interactive menu (.regenerate() + write_output(),
    #       show / hide path, colours)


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
