#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

from collections.abc import Iterator
from maze.cells import FourtyTwoCell
from maze.construct import ConstructionWorker
from maze.obj import Maze
from maze.solve import PathFinder
from maze.values.constants import FourtyTwoSymbol

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# ---------------------------- strings ----------------------------


class StringContainer:

    """
    contains the texts of all error messages of this module
    '%s' and '%d' get filled when the error is raised
    """

    size_err = "size of the maze must be greater than 0, got %d x %d"
    bounce_err = "%s %d,%d is outside of the maze (%d x %d)"
    same_err = "entry and exit must be different, both are %d,%d"
    ft_err = "%s %d,%d is part of the 42 pattern, please choose another cell"
    loop_err = "a maze of %d x %d is too small for an imperfect maze"


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class MazeGenerator:

    """
    MazeGenerator orchestrates everything what is needed for a maze:
        Maze                holds the cells
        ConstructionWorker  carves the maze, phase one and phase two
        PathFinder          looks for the shortest path

    stats:
        __size:             (width, height)
        __entry:            coord of the entry (x, y)
        __exit:             coord of the exit (x, y)
        __perfect:          if True, phase two is skipped
        __seed:             seed of the current maze
        __dom:              the current Maze instance
        __path:             shortest path from entry to exit, "EESSW..."
        __has_fourty_two:   False if the maze is too small for the 42

    how to use it:

        generator = MazeGenerator((20, 15), (0, 0), (19, 14), seed=42)
        generator.generate()
        print(generator.dom)
        print(generator.path)

    or step by step, e.g. for displaying an animation:

        for dom in generator.steps():
            <draw dom>
            <sleep>

    same size, same seed and same mode always lead to the same maze,
    no matter where entry and exit are

    NOTE:   the path is marked in the maze: all of its cells are visited,
            this is how CLIOutput displays it. Call .dom.set_unvisit_all()
            to hide it and .solve() to show it again.
    """

    # the subject asks for at least two independent routes
    min_loops = 2

    # just needed for mazes smaller than 9 x 7, at most 9 in our tests
    max_attempts = 100

    __size: tuple[int, int]
    __entry: tuple[int, int]
    __exit: tuple[int, int]
    __perfect: bool
    __seed: int
    __dom: Maze
    __path: str
    __has_fourty_two: bool

    def __init__(
        self,
        size: tuple[int, int],
        entry: tuple[int, int],
        exit: tuple[int, int],
        perfect: bool = False,
        seed: int = 0
    ) -> None:

        """
        checks and stores the parameters, doesn't generate anything yet
        until .generate() was called, .dom is a maze without inner walls

        raises ValueError if it is impossible to generate this maze
        """

        self._guard_size(size, perfect)
        self._guard_coords(size, entry, exit)

        self.__size = size
        self.__entry = entry
        self.__exit = exit
        self.__perfect = perfect
        self.__seed = seed
        self.__path = ""
        self._init_maze()

    @property
    def dom(self) -> Maze:

        """
        returns the current Maze instance
        each new maze is a new instance, so don't store it for later
        """

        return (self.__dom)

    @property
    def path(self) -> str:

        """
        returns the shortest path from entry to exit, e.g. "EESSW"
        empty as long as the maze isn't completely generated
        """

        return (self.__path)

    @property
    def seed(self) -> int:

        """
        returns the selected seed, see .next_seed()
        """

        return (self.__seed)

    @property
    def perfect(self) -> bool:

        """
        returns True if there is exactly one way between two cells
        """

        return (self.__perfect)

    @property
    def has_fourty_two(self) -> bool:

        """
        returns False if the maze is too small for the 42 pattern
        """

        return (self.__has_fourty_two)

    # ---------------------------- guards ----------------------------

    @classmethod
    def _guard_size(cls, size: tuple[int, int], perfect: bool) -> None:

        """
        raises ValueError if there can't be a maze of this size

        An imperfect maze needs at least two loops. This is impossible if
        the maze is just one corridor or if it has just 2 x 2 cells.
        """

        if (min(size) <= 0):
            raise ValueError(StringContainer.size_err % size)
        if (not perfect and (min(size) == 1 or size == (2, 2))):
            raise ValueError(StringContainer.loop_err % size)

    @classmethod
    def _guard_coords(
        cls,
        size: tuple[int, int],
        entry: tuple[int, int],
        exit: tuple[int, int]
    ) -> None:

        """
        raises ValueError if entry or exit is outside of the maze or part
        of the 42 pattern, or if both are the same cell
        """

        fourty_two: list[tuple[int, int]]

        fourty_two = cls._get_fourty_two_coords(size)
        for name, coord in (("entry", entry), ("exit", exit)):
            if (
                not (0 <= coord[0] < size[0] and 0 <= coord[1] < size[1])
            ):
                raise ValueError(
                    StringContainer.bounce_err % ((name,) + coord + size)
                )
            if (coord in fourty_two):
                raise ValueError(StringContainer.ft_err % ((name,) + coord))

        if (entry == exit):
            raise ValueError(StringContainer.same_err % entry)

    @staticmethod
    def _get_fourty_two_coords(size: tuple[int, int]) -> list[tuple[int, int]]:

        """
        returns the coords of all cells which belong to the 42 pattern
        returns an empty list if the maze is too small for it
        """

        x: int
        y: int

        if (not FourtyTwoSymbol.fits_in(*size)):
            return ([])
        x, y = FourtyTwoSymbol.get_start_coord(*size)
        return (
            [
                (x + rel_x, y + rel_y)
                for rel_x, rel_y in FourtyTwoSymbol.relative_coords
            ]
        )

    # ---------------------------- generate ----------------------------

    def _init_maze(self) -> None:

        """
        creates a new maze and places the 42 (if it fits) and the frame
        """

        self.__dom = Maze(self.__size)
        self.__has_fourty_two = self.__dom.set_fourty_two()
        self.__dom.close_frame()

    def _carve(self, seed: int) -> Iterator[Maze]:

        """
        carves one maze with this seed, yields it after each single step

        The worker always starts at (0, 0) and never at the entry,
        otherwise the same seed would lead to different mazes.
        """

        worker: ConstructionWorker

        self._init_maze()

        # the worker carves passages, so all the walls have to be closed
        for column in self.__dom.cells:
            for cell in column:
                cell.close_mult_walls(15)

        # phase one: perfect maze
        worker = ConstructionWorker(self.__dom, (0, 0))
        worker.shuffle_on()
        worker.set_seed(seed)
        worker._add_current_position_to_work_stack()
        while (worker.process()):
            yield (self.__dom)

        if (self.__perfect):
            return

        # phase two: imperfect maze
        worker.init_tear_down()
        while (worker.tear_down_perfection()):
            yield (self.__dom)

    def count_loops(self) -> int:

        """
        returns the number of independent loops: passages - cells + 1

        a perfect maze has always one passage less than cells, so it is 0
        and each additional passage creates exactly one more loop
        cells of the 42 pattern are not part of the maze and don't count
        """

        cells: int
        exits: int

        cells = 0
        exits = 0
        for column in self.__dom.cells:
            for cell in column:
                if (isinstance(cell, FourtyTwoCell)):
                    continue
                cells += 1
                # each set bit is a closed wall
                exits += 4 - int(cell).bit_count()

        # each passage was counted twice, once from each side
        return (exits // 2 - cells + 1)

    def steps(self) -> Iterator[Maze]:

        """
        Generates the maze step by step
        yields the maze after each step of the worker, so somebody else
        can draw it. Drawing and sleeping is not the job of the generator.

        Checks the loops after an imperfect maze is done. If there are not
        enough, it starts again with the next seed (seed + 1, + 2, ...).
        These seeds are not random, so the result stays reproducible.

        The maze is solved after the last step. So .path is empty until
        the loop is completely done.

        raises ValueError if there are not enough loops after max_attempts
        """

        self.__path = ""
        for attempt in range(self.max_attempts):
            yield from self._carve(self.__seed + attempt)
            if (self.__perfect or self.count_loops() >= self.min_loops):
                self.solve()
                return
        raise ValueError(StringContainer.loop_err % self.__size)

    def generate(self) -> Maze:

        """
        Generates the maze at once, use it if there is nothing to animate
        does the same as .steps(), but ignores everything in between
        """

        for _ in self.steps():
            pass
        return (self.__dom)

    def regenerate(self) -> Maze:

        """
        Generates another maze with the same parameters, but the next seed
        """

        self.next_seed()
        return (self.generate())

    def next_seed(self) -> int:

        """
        Selects the next seed without generating anything
        call it before .steps() to animate a new maze
        """

        self.__seed += 1
        return (self.__seed)

    def solve(self) -> str:

        """
        Looks for the shortest path, marks its cells as visited
        and returns it, e.g. "EESSW"
        """

        self.__dom.set_start(self.__entry)
        self.__dom.set_goal(self.__exit)
        # after generating all cells are visited
        self.__dom.set_unvisit_all()
        self.__path = PathFinder(self.__dom).solve()
        return (self.__path)
