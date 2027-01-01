#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import os
import subprocess
import sys
import tempfile
from base import MazeGenInputValidator as Validator
from maze.generate import MazeGenerator
from tests.test_imperfect import carve_perfect, tear_down

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

VALID = {
    "WIDTH": "20", "HEIGHT": "15", "ENTRY": "0,0", "EXIT": "19,14",
    "OUTPUT_FILE": "maze.txt", "PERFECT": "True", "SEED": "42"
}

# changed parameters, part of the expected error message
INVALID = [
    ({"WIDTH": "abc"}, "WIDTH has to be an integer"),
    ({"WIDTH": "-5"}, "WIDTH has to be an integer"),
    ({"WIDTH": "\u00b2"}, "WIDTH has to be an integer"),
    ({"WIDTH": "9" * 5000}, "WIDTH has to be an integer"),
    ({"HEIGHT": "0"}, "HEIGHT has to be 1 - 100"),
    ({"HEIGHT": "101"}, "HEIGHT has to be 1 - 100"),
    ({"SEED": "abc"}, "SEED has to be an integer"),
    ({"ENTRY": ",5"}, "ENTRY has to be x,y"),
    ({"ENTRY": "1,2,3"}, "ENTRY has to be x,y"),
    ({"ENTRY": "7,5"}, "part of the 42 pattern"),
    ({"EXIT": "20,14"}, "EXIT 20,14 is outside"),
    ({"EXIT": "0,0"}, "have to be different"),
    ({"PERFECT": "yes"}, "PERFECT has to be True or False"),
    ({"WIDTH": " 20"}, "no spaces allowed"),
    ({"OUTPUT_FILE": ""}, "expected KEY=VALUE"),
    ({"OUTPUT_FILE": "a=b"}, "expected KEY=VALUE"),
    ({"WIDTH": "1", "EXIT": "0,14", "PERFECT": "False"}, "too small"),
    (
        {"WIDTH": "2", "HEIGHT": "2", "EXIT": "1,1", "PERFECT": "False"},
        "too small"
    )
]

# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


def run_main(*args: str) -> subprocess.CompletedProcess[str]:

    """
    starts the main program like a user would do it
    but in a temporary folder, so the output file doesn't stay here
    and without any input, so the menu stops immediately
    """

    with tempfile.TemporaryDirectory() as folder:
        return (
            subprocess.run(
                [sys.executable, os.path.abspath("a_maze_ing.py"), *args],
                capture_output=True, text=True, cwd=folder,
                stdin=subprocess.DEVNULL
            )
        )


def run_config(content: str) -> subprocess.CompletedProcess[str]:

    """
    writes content to a temporary config file and starts the main program
    """

    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "config.txt")
        with open(path, 'w', encoding="utf-8") as f:
            f.write(content)
        return (run_main(path))


def to_config(params: dict[str, str]) -> str:

    """
    returns the content of a config file, one KEY=VALUE per line
    """

    return (''.join("%s=%s\n" % item for item in params.items()))


def assert_error(
    result: subprocess.CompletedProcess[str], message: str
) -> None:

    """
    one clear line, exit code 1 and no traceback
    """

    assert (result.returncode == 1), result
    assert (message in result.stderr), result.stderr
    assert (result.stderr.count('\n') == 1), result.stderr
    assert (result.stdout == ''), result.stdout


# ---------------------------- tests ----------------------------


def test_invalid() -> None:

    """
    each mistake in a config file leads to one line with the reason
    """

    print("test invalid config files :\t\t", end='')

    for changes, message in INVALID:
        assert_error(run_config(to_config({**VALID, **changes})), message)

    for key in Validator.required_keys:
        params = {k: v for k, v in VALID.items() if k != key}
        assert_error(run_config(to_config(params)), "%s is missing" % key)

    assert_error(run_config(''), "WIDTH is missing")
    assert_error(run_config("hello\n"), "expected KEY=VALUE")
    assert_error(run_config(to_config(VALID) * 2), "more than once")

    print("[O.K.]")


def test_files() -> None:

    """
    wrong arguments, missing files, directories and binary files
    """

    print("test arguments and files :\t\t", end='')

    assert_error(run_main(), "usage")
    assert_error(run_main("config.txt", "config.txt"), "usage")
    assert_error(run_main("no_such_file.txt"), "No such file")
    assert_error(run_main(os.path.abspath("maze")), "Is a directory")
    with tempfile.NamedTemporaryFile() as f:
        f.write(b"\xff\xfe\x00\x81")
        f.flush()
        assert_error(run_main(f.name), "is not a text file")

    print("[O.K.]")


def test_valid() -> None:

    """
    default config, comments, no SEED and a maze without the 42
    """

    params: dict[str, str]

    print("test valid config files :\t\t", end='')

    # default config: same seed, same output
    config = os.path.abspath("config.txt")
    first = run_main(config)
    assert (first.returncode == 0 and first.stderr == '')
    assert ("seed: 42 " in first.stdout)
    assert (run_main(config).stdout == first.stdout)

    # comments, blank lines and no SEED
    params = {k: v for k, v in VALID.items() if k != "SEED"}
    result = run_config("# comment = 1\n\n" + to_config(params))
    assert (result.returncode == 0 and result.stderr == '')

    # too small for the 42: just a message
    result = run_config(to_config({**VALID, "WIDTH": "8", "EXIT": "7,14"}))
    assert (result.returncode == 0)
    assert ("too small for the 42" in result.stderr)
    assert ("size: 8 x 15" in result.stdout)

    print("[O.K.]")


def test_generator() -> None:

    """
    same parameters lead to the same maze, small mazes have enough loops
    """

    generator: MazeGenerator
    size: tuple[int, int]
    goal: tuple[int, int]

    print("test MazeGenerator :\t\t\t", end='')

    # same mazes as before, no matter where the entry is
    for seed in range(20):
        for perfect in [True, False]:
            worker = carve_perfect((20, 15), seed)
            if (not perfect):
                tear_down(worker)
            for entry in [(0, 0), (3, 14)]:
                generator = MazeGenerator(
                    (20, 15), entry, (19, 14), perfect, seed
                )
                generator.generate()
                assert (str(generator.dom) == str(worker.dom))
                assert (generator.path)
                assert ((generator.count_loops() == 0) == perfect)

    # .steps() and .generate() lead to the same maze
    generator = MazeGenerator((20, 15), (0, 0), (19, 14), seed=7)
    steps = sum(1 for _ in generator.steps())
    before = str(generator.dom)
    assert (steps > 20 * 15)
    assert (str(generator.generate()) == before)

    # next seed --> another maze
    assert (str(generator.regenerate()) != before)
    assert (generator.seed == 8)

    print("[O.K.]")

    print("test enough loops in small mazes :\t", end='')

    restarts = 0
    for width in range(2, 10):
        for height in range(2, 10):
            size = (width, height)
            goal = (width - 1, height - 1)
            if (size == (2, 2)):
                continue
            for seed in range(30):
                generator = MazeGenerator(size, (0, 0), goal, False, seed)
                maze = str(generator.generate())
                assert (generator.count_loops() >= 2)
                assert (generator.path)
                assert (str(generator.generate()) == maze)
                # different from the first attempt: it was restarted
                worker = carve_perfect(size, seed)
                tear_down(worker)
                restarts += (str(worker.dom) != maze)
    # make sure this test really contains the rare case
    assert (restarts > 0)

    print("[O.K.]")


# ---------------------------- run ----------------------------


def main() -> None:

    """
    runs all tests of this file, stops at the first failed assert
    """

    print("\n------------------------------------\n")
    test_invalid()
    test_files()
    test_valid()
    test_generator()
    print("\n------------------------------------")


# ++++++++++++++++++++++++++++ run ++++++++++++++++++++++++++++

if __name__ == '__main__':

    main()
