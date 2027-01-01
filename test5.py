#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import maze
from maze.base import BlueprintMaze
from maze.cells import FourtyTwoCell
from maze.construct import ConstructionWorker, Foreman

# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


# ---------------------------- utils ----------------------------


def carve_perfect(size: tuple[int, int], seed: int) -> ConstructionWorker:

    """
    returns the worker after he carved a perfect maze (worker.dom)
    """

    dom: maze.Maze
    worker: ConstructionWorker

    dom = maze.Maze(size)
    dom.set_fourty_two()
    dom.close_frame()
    for x in range(dom.width):
        for y in range(dom.height):
            dom.cells[x][y].close_mult_walls(15)

    worker = ConstructionWorker(dom=dom, position=(0, 0))
    worker.shuffle_on()
    worker.set_seed(seed)
    worker._add_current_position_to_work_stack()
    while (worker.process()):
        pass
    return (worker)


def tear_down(worker: ConstructionWorker) -> None:

    """
    runs the whole phase two: makes an imperfect maze out of a perfect one
    """

    assert (worker.init_tear_down() is True)
    while (worker.tear_down_perfection()):
        pass


def get_exits(worker: ConstructionWorker) -> list[int]:

    """
    returns number of exits for each cell except 42 cells
    """

    exits: list[int]

    exits = []
    for x in range(worker.dom.width):
        for y in range(worker.dom.height):
            if (isinstance(worker.dom.cells[x][y], FourtyTwoCell)):
                continue
            worker._set_position((x, y))
            exits.append(worker.count_exits())
    return (exits)


def count_loops(exits: list[int]) -> int:

    """
    open walls - cells + 1 (each open wall belongs to two cells)
    """

    return (sum(exits) // 2 - len(exits) + 1)


def count_reachable(dom: BlueprintMaze) -> int:

    """
    returns number of cells which are reachable from (0, 0)
    """

    todo: list[tuple[int, int]]
    seen: set[tuple[int, int]]
    runner: maze.MazeRunner
    neighbour: tuple[int, int]

    todo = [(0, 0)]
    seen = {(0, 0)}
    runner = maze.MazeRunner(dom=dom, position=(0, 0))
    while (todo):
        coord = todo.pop()
        for direction in runner.get_ordererd_directions():
            runner._set_position(coord)
            if (runner.move(direction)):
                neighbour = runner.position
                if (neighbour not in seen):
                    seen.add(neighbour)
                    todo.append(neighbour)
    return (len(seen))


# ---------------------------- tests ----------------------------


def test_count_exits() -> None:

    """
    counts the open walls of a cell while they get closed one by one
    """

    dom: maze.Maze
    test: ConstructionWorker

    print("test count_exits :\t\t\t", end='')

    dom = maze.Maze((3, 3))
    dom.close_frame()
    test = ConstructionWorker(dom=dom, position=(1, 1))
    assert (test.count_exits() == 4)
    dom.close_wall((1, 1), 'north')
    assert (test.count_exits() == 3)
    dom.close_wall((1, 1), 'east')
    dom.close_wall((1, 1), 'south')
    assert (test.count_exits() == 1)
    dom.close_wall((1, 1), 'west')
    assert (test.count_exits() == 0)

    print("[O.K.]")


def test_foreman_is_3x3() -> None:

    """
    checks all 4096 combinations of the 12 inner walls
    """

    dom: maze.Maze
    test: Foreman
    walls: list[tuple[tuple[int, int], str]]

    print("test Foreman is_3x3 :\t\t\t", end='')

    walls = [((x, y), 'east') for x in range(2) for y in range(3)]
    walls += [((x, y), 'south') for x in range(3) for y in range(2)]
    for combination in range(2 ** 12):
        dom = maze.Maze((3, 3))
        dom.close_frame()
        for idx, (coord, direction) in enumerate(walls):
            if (combination & (2 ** idx)):
                dom.close_wall(coord, direction)
        test = Foreman(dom=dom, position=(0, 0))
        assert (test.is_3x3((0, 0)) == (combination == 0))
    assert (test.is_3x3((1, 1)) is False)

    print("[O.K.]")


def test_foreman_touches_3x3() -> None:

    """
    each cell of an open 3x3 area touches it, all the other ones don't
    """

    dom: maze.Maze
    test: Foreman

    print("test Foreman touches_3x3 :\t\t", end='')

    # 5 x 5 just the 3x3 area in the middle is open
    dom = maze.Maze((5, 5))
    dom.close_frame()
    for i in range(1, 4):
        dom.close_wall((i, 1), 'north')
        dom.close_wall((i, 3), 'south')
        dom.close_wall((1, i), 'west')
        dom.close_wall((3, i), 'east')
    test = Foreman(dom=dom, position=(0, 0))
    for x in range(5):
        for y in range(5):
            assert (
                test.touches_3x3((x, y)) == (1 <= x <= 3 and 1 <= y <= 3)
            )
    assert (test.contains_3x3_caves() is True)
    dom.close_wall((2, 2), 'east')
    assert (test.contains_3x3_caves() is False)

    print("[O.K.]")


def test_tear_down_avoids_3x3() -> None:

    """
    the worker never creates a 3x3 cave, he rather keeps a dead end
    """

    dom: maze.Maze
    test: ConstructionWorker

    print("test tear_down avoids 3x3 :\t\t", end='')

    # (1, 0) is a dead end, opening east would create a 3x3 cave
    # so the worker has to close it again and pick west
    dom = maze.Maze((4, 3))
    dom.close_frame()
    dom.close_wall((1, 0), 'east')
    dom.close_wall((1, 0), 'west')
    test = ConstructionWorker(dom=dom, position=(1, 0))
    tear_down(test)
    test._set_position((1, 0))
    assert (test.is_open_east() is False)
    assert (test.is_open_west() is True)

    # (0, 0) is a dead end, the only other wall would create a 3x3 cave
    # so it has to stay a dead end
    dom = maze.Maze((3, 3))
    dom.close_frame()
    dom.close_wall((0, 0), 'east')
    test = ConstructionWorker(dom=dom, position=(0, 0))
    tear_down(test)
    test._set_position((0, 0))
    assert (test.count_exits() == 1)
    assert (Foreman(dom=dom).contains_3x3_caves() is False)

    print("[O.K.]")


def test_tear_down_order() -> None:

    """
    phase two refuses to start before phase one is done
    """

    dom: maze.Maze
    test: ConstructionWorker

    print("test tear_down order of calls :\t\t", end='')

    dom = maze.Maze((4, 4))
    test = ConstructionWorker(dom=dom, position=(0, 0))
    test._add_current_position_to_work_stack()
    # process is not done yet
    assert (test.tear_down_perfection() is False)
    assert (test.init_tear_down() is False)

    print("[O.K.]")


def test_tear_down_perfection() -> None:

    """
    checks the rules for imperfect mazes with different sizes and seeds:
    no dead ends except the two inside of the 42, at least two loops,
    no 3x3 caves, everything is reachable, corners and center are free
    """

    worker: ConstructionWorker
    exits: list[int]
    fourty_two: bool

    print("test tear_down_perfection :\t\t", end='')

    for size in [(5, 5), (9, 7), (20, 15), (21, 15), (25, 20)]:
        fourty_two = (size != (5, 5))
        for seed in range(40):
            worker = carve_perfect(size, seed)
            assert (count_loops(get_exits(worker)) == 0)
            tear_down(worker)
            exits = get_exits(worker)
            # just the two dead ends inside of the 42 are left
            assert (exits.count(1) == (2 if fourty_two else 0))
            assert (count_loops(exits) >= 2)
            assert (count_reachable(worker.dom) == len(exits))
            assert (Foreman(worker.dom).contains_3x3_caves() is False)
            for x, y in [
                (0, 0), (size[0] - 1, 0), (0, size[1] - 1),
                (size[0] - 1, size[1] - 1), (size[0] // 2, size[1] // 2)
            ]:
                assert (
                    not isinstance(worker.dom.cells[x][y], FourtyTwoCell)
                )

    print("[O.K.]")


def test_tear_down_seed() -> None:

    """
    same seed, same maze, another seed leads to another maze
    """

    mazes: list[str]
    worker: ConstructionWorker

    print("test tear_down seed :\t\t\t", end='')

    mazes = []
    for seed in [1, 1, 2]:
        worker = carve_perfect((20, 15), seed)
        tear_down(worker)
        mazes.append(str(worker.dom))
    assert (mazes[0] == mazes[1])
    assert (mazes[0] != mazes[2])

    print("[O.K.]")


# ---------------------------- run ----------------------------


def main() -> None:

    """
    runs all tests of this file, stops at the first failed assert
    """

    print("\n------------------------------------\n")
    test_count_exits()
    test_foreman_is_3x3()
    test_foreman_touches_3x3()
    test_tear_down_avoids_3x3()
    test_tear_down_order()
    test_tear_down_perfection()
    test_tear_down_seed()
    print("\n------------------------------------")


# ++++++++++++++++++++++++++++ run ++++++++++++++++++++++++++++

if __name__ == '__main__':

    main()
