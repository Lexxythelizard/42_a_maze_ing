#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import maze
from maze.base import BlueprintMaze
from maze.cells import FourtyTwoCell
from maze.solve import PathFinder
from maze.values.constants import Directions
from tests.test_imperfect import carve_perfect, tear_down

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# example from the subject: 25 x 20, (1, 1) --> (19, 14)
SUBJECT_MAZE = """
9139551111555515515395153
ac2a9102829113855692c3a92
814402aac42ac2a9138452a86
a8116aa8552812c0028138683
868696845142a8386846c6942
81294143943a8284529553812
8446943a852c2c4512a95286a
a951292c2f816fffaac296852
8416c2852fc4157f829285452
81453ac56fffafff86aa8153a
84112813913fafd503c2ac102
812a82ac6c2fafffac54692aa
aaaaa8453943c111413956aaa
8682c453c43c3c6c3a82916c2
83ac111451692915286a86956
82c386815416c4292a9685693
829429681141138444294552a
ac69443aa83aa841392c39382
839453a82c46845682812aa82
c44556c6c555455546c446c46
"""
SUBJECT_PATH = "ESEENEEESSSEESESSESESSSSEEEEEESES"

# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


# ---------------------------- utils ----------------------------


def read_maze(text: str) -> maze.Maze:

    """
    builds a maze out of hexadecimal lines
    """

    dom: maze.Maze
    lines: list[str]

    lines = text.split()
    dom = maze.Maze((len(lines[0]), len(lines)))
    for y, line in enumerate(lines):
        for x, digit in enumerate(line):
            dom.cells[x][y]._set_walls(int(digit, 16))
    return (dom)


def follow(
    dom: BlueprintMaze, coord: tuple[int, int], path: str
) -> tuple[int, int]:

    """
    follows the path, fails if there is a wall in the way
    returns the coord of the last cell
    """

    x: int
    y: int

    for letter in path:
        x, y = coord
        assert (
            not int(dom.cells[x][y]) & Directions.directions[letter.lower()]
        )
        coord = maze.Maze.add_coords(
            coord, Directions.relative_directions[letter.lower()]
        )
    return (coord)


def get_distance(
    dom: BlueprintMaze, start: tuple[int, int], goal: tuple[int, int]
) -> int:

    """
    calculates the shortest distance in a completely different way:
    every cell gets the smallest distance of its neighbours + 1,
    again and again until nothing changes anymore (Bellman-Ford)
    """

    distance: dict[tuple[int, int], int]
    changed: bool

    distance = {start: 0}
    changed = True
    while (changed):
        changed = False
        for x in range(dom.width):
            for y in range(dom.height):
                if ((x, y) not in distance):
                    continue
                for key in [1, 2, 4, 8]:
                    if (int(dom.cells[x][y]) & key):
                        continue
                    other = maze.Maze.add_coords(
                        (x, y), Directions.relative_directions[key]
                    )
                    new = distance[(x, y)] + 1
                    if (new < distance.get(other, new + 1)):
                        distance[other] = new
                        changed = True
    return (distance[goal])


# ---------------------------- tests ----------------------------


def test_steps() -> None:

    """
    checks the signposts and the path after each single step
    """

    dom: maze.Maze
    test: PathFinder

    print("test search and walk step by step :\t", end='')

    # one row, start is on the left, goal on the right
    dom = maze.Maze((3, 1))
    dom.close_frame()
    dom.set_start((0, 0))
    dom.set_goal((2, 0))
    test = PathFinder(dom)
    assert (test.signs.map == {(0, 0): 16, (1, 0): 16, (2, 0): 0})
    assert (test.walk() is False)
    assert (test.search() is True)
    assert (test.signs.map == {(0, 0): 16, (1, 0): 2, (2, 0): 0})
    # search is not done yet
    assert (test.init_walk() is False)
    assert (test.search() is True)
    assert (test.signs.map == {(0, 0): 2, (1, 0): 2, (2, 0): 0})
    assert (test.search() is False)
    # searching doesn't visit any cell
    assert (not any(dom.cells[x][0].visited for x in range(3)))

    # twice: the walk is repeatable
    for _ in range(2):
        dom.set_unvisit_all()
        assert (test.init_walk() is True)
        assert (test.path == "")
        assert (test.walk() is True)
        assert (test.path == "E")
        assert (dom.cells[1][0].visited and not dom.cells[2][0].visited)
        assert (test.walk() is True)
        assert (test.walk() is False)
        assert (test.path == "EE")
        assert (test.position == (2, 0))

    print("[O.K.]")


def test_no_way() -> None:

    """
    start or goal is missing, behind a wall or a 42 cell
    """

    dom: maze.Maze

    print("test no way from start to goal :\t", end='')

    # start and goal are not set
    dom = maze.Maze((3, 3))
    for coord in [None, (0, 0)]:
        if (coord):
            dom.set_start(coord)
        try:
            PathFinder(dom)
        except IndexError:
            pass
        else:
            assert (False)

    # wall in between
    dom = maze.Maze((2, 1))
    dom.close_frame()
    dom.close_wall((0, 0), 'east')
    dom.set_start((0, 0))
    dom.set_goal((1, 0))
    assert (PathFinder(dom).solve() == "")

    # start or goal is a 42 cell
    dom = maze.Maze((9, 7))
    dom.set_fourty_two()
    dom.close_frame()
    assert (isinstance(dom.cells[1][1], FourtyTwoCell))
    dom.set_start((0, 0))
    dom.set_goal((1, 1))
    assert (PathFinder(dom).solve() == "")
    dom.set_start((1, 1))
    dom.set_goal((0, 0))
    assert (PathFinder(dom).solve() == "")

    print("[O.K.]")


def test_subject() -> None:

    """
    solves the example maze of the subject, its shortest path has 33 steps
    """

    dom: maze.Maze
    path: str

    print("test example from the subject :\t\t", end='')

    dom = read_maze(SUBJECT_MAZE)
    dom.set_start((1, 1))
    dom.set_goal((19, 14))
    path = PathFinder(dom).solve()
    # there are several shortest paths, so just the length is the same
    assert (follow(dom, (1, 1), SUBJECT_PATH) == (19, 14))
    assert (follow(dom, (1, 1), path) == (19, 14))
    assert (len(path) == len(SUBJECT_PATH) == 33)

    print("[O.K.]")


def test_shortest() -> None:

    """
    compares the length of the path with another algorithm
    the walls don't change and just the cells of the path are visited
    """

    dom: BlueprintMaze
    start: tuple[int, int]
    goal: tuple[int, int]
    path: str
    before: str
    visited: int

    print("test shortest path :\t\t\t", end='')

    for size in [(5, 5), (9, 7), (20, 15), (25, 20)]:
        for seed in range(40):
            for perfect in [True, False]:
                worker = carve_perfect(size, seed)
                if (not perfect):
                    tear_down(worker)
                dom = worker.dom
                assert (isinstance(dom, maze.Maze))
                before = str(dom)
                start = (0, seed % size[1])
                goal = (size[0] - 1, (seed * 3) % size[1])

                dom.set_start(start)
                dom.set_goal(goal)
                dom.set_unvisit_all()
                path = PathFinder(dom).solve()

                assert (follow(dom, start, path) == goal)
                assert (len(path) == get_distance(dom, start, goal))
                # just the cells of the path are visited
                visited = sum(
                    cell.visited for column in dom.cells for cell in column
                )
                assert (visited == len(path) + 1)
                # walls are still the same
                assert (str(dom) == before)

    print("[O.K.]")


# ---------------------------- run ----------------------------


def main() -> None:

    """
    runs all tests of this file, stops at the first failed assert
    """

    print("\n------------------------------------\n")
    test_steps()
    test_no_way()
    test_subject()
    test_shortest()
    print("\n------------------------------------")


# ++++++++++++++++++++++++++++ run ++++++++++++++++++++++++++++

if __name__ == '__main__':

    main()
