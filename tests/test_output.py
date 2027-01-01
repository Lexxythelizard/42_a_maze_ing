#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import os
import subprocess
import sys
import tempfile
from maze.generate import MazeGenerator
from maze.output import format_output
from tests.test_main import VALID, assert_error, to_config

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# letter: (x, y, bit of the wall)
STEPS = {"N": (0, -1, 1), "E": (1, 0, 2), "S": (0, 1, 4), "W": (-1, 0, 8)}

# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


def run_in(
    folder: str, changes: dict[str, str]
) -> subprocess.CompletedProcess[str]:

    """
    writes a config file to the folder and starts the main program in there
    """

    with open(os.path.join(folder, "config.txt"), 'w') as f:
        f.write(to_config({**VALID, **changes}))
    return (
        subprocess.run(
            [sys.executable, os.path.abspath("a_maze_ing.py"), "config.txt"],
            capture_output=True, text=True, cwd=folder,
            stdin=subprocess.DEVNULL
        )
    )


def read(folder: str, name: str) -> str:

    """
    returns the content of a file, newline='' keeps each '\\r' visible
    """

    with open(os.path.join(folder, name), 'r', newline='') as f:
        return (f.read())


def check_output(
    content: str,
    size: tuple[int, int],
    entry: tuple[int, int],
    goal: tuple[int, int]
) -> None:

    """
    checks the content without using the maze package
    follows the path through the hexadecimal digits from entry to exit
    """

    lines: list[str]
    x: int
    y: int

    # the last element is '' because the last line ends with a newline
    lines = content.split('\n')
    assert (len(lines) == size[1] + 5)
    assert (lines[-1] == '' and lines[size[1]] == '')

    for row in lines[:size[1]]:
        assert (len(row) == size[0])
        assert (set(row) <= set("0123456789abcdef"))

    assert (lines[size[1] + 1] == "%d,%d" % entry)
    assert (lines[size[1] + 2] == "%d,%d" % goal)

    x, y = entry
    assert (lines[size[1] + 3])
    for letter in lines[size[1] + 3]:
        step_x, step_y, wall = STEPS[letter]
        assert (not int(lines[y][x], 16) & wall)
        x += step_x
        y += step_y
    assert ((x, y) == goal)


# ---------------------------- tests ----------------------------


def test_format() -> None:

    """
    checks the format with different sizes, modes and seeds
    """

    generator: MazeGenerator

    print("test format of the output :\t\t", end='')

    for size in [(9, 7), (20, 15), (31, 12), (5, 4)]:
        for perfect in [True, False]:
            for seed in range(10):
                entry = (size[0] - 1, 0)
                goal = (0, size[1] - 1)
                generator = MazeGenerator(size, entry, goal, perfect, seed)
                generator.generate()
                check_output(format_output(generator), size, entry, goal)

    print("[O.K.]")


def test_file() -> None:

    """
    an old file gets replaced, the same seed leads to the same file
    """

    print("test output file :\t\t\t", end='')

    with tempfile.TemporaryDirectory() as folder:

        # a longer file from before has to be replaced completely
        with open(os.path.join(folder, "maze.txt"), 'w') as f:
            f.write("old\n" * 1000)

        result = run_in(folder, {})
        assert (result.returncode == 0 and result.stderr == ''), result
        first = read(folder, "maze.txt")
        check_output(first, (20, 15), (0, 0), (19, 14))

        # same seed, same file
        run_in(folder, {"OUTPUT_FILE": "again.txt"})
        assert (read(folder, "again.txt") == first)

    print("[O.K.]")


def test_errors() -> None:

    """
    config file and python files survive, other problems with the file
    lead to one clear line
    """

    print("test impossible output files :\t\t", end='')

    with tempfile.TemporaryDirectory() as folder:

        os.symlink("config.txt", os.path.join(folder, "link.txt"))

        # the config file has to survive
        for name in ["config.txt", "./config.txt", "link.txt"]:
            changes = {"OUTPUT_FILE": name}
            assert_error(run_in(folder, changes), "is the config file")
            assert (
                read(folder, "config.txt") == to_config({**VALID, **changes})
            )

        # python files have to survive, even behind a link
        with open(os.path.join(folder, "code.py"), 'w') as f:
            f.write("code")
        os.symlink("code.py", os.path.join(folder, "code.txt"))
        for name in ["code.py", "./code.py", "code.txt", "new.PY"]:
            assert_error(
                run_in(folder, {"OUTPUT_FILE": name}), "be a python file"
            )
        assert (read(folder, "code.py") == "code")
        assert (not os.path.exists(os.path.join(folder, "new.PY")))

        for name, reason in [
            ("nope/maze.txt", "No such file or directory"),
            (".", "Is a directory"),
            ("x" * 300, "File name too long")
        ]:
            assert_error(
                run_in(folder, {"OUTPUT_FILE": name}),
                "Error: can't write OUTPUT_FILE '%s': %s\n" % (name, reason)
            )

    print("[O.K.]")


# ---------------------------- run ----------------------------


def main() -> None:

    """
    runs all tests of this file, stops at the first failed assert
    """

    print("\n------------------------------------\n")
    test_format()
    test_file()
    test_errors()
    print("\n------------------------------------")


# ++++++++++++++++++++++++++++ run ++++++++++++++++++++++++++++

if __name__ == '__main__':

    main()
