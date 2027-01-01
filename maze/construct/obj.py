#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import random
import maze.base as blueprint
from maze.construct.base import MazeDrill
from maze.construct.foreman import Foreman
from maze.move import MazeRunner

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# ---------------------------- strings ----------------------------


class StringContainer:

    """
    contains the texts of all error messages of this module
    '%s' and '%d' get filled when the error is raised
    """

    seed_type_err = "Error: Expected int as seed, got %s instead"


# ---------------------------- sniggle ----------------------------


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class ConstructionWorker(MazeRunner, MazeDrill):

    """
    ConstructionWorker is an evolved (MazeRunner) MazeCrawler
    with a Tool: MazeDrill.
        see help(MazeDrill)
    It can do everything MazeCrawler can do plus what MazeDrill provides
    additionally it can carve a maze alogorythmicly.

    stats:
        __dom:          the related Maze instance
        __position:     the current position as tuple
        __work_stack:   the stack full of tasks {coord: directions}
                        {(x, y): [<valid and unvisited directions>]}
        __shuffle:      if shuffle is true, is uses random and .seed
                        bool: False by default
        __seed:         fixed seed to use if shuffle
                        int: 0 by default
        __rng:          the one random generator of this worker
                        restarted by .set_seed()
        __foreman:      looks for open 3x3 areas while tearing down
                        None until .init_tear_down() was called

    assign it to a position by initializing, call
    ._add_current_position_to_work_stack() once and then
    call .process() over and over until it returns False

    traverses a fixed pattern, except You set .shuffle = True
    TIPP:   use a fix seed to pick a start posititon randomly, before
            You initializing the instance, then set .seed and .shuffle
            and loop from outside with time.sleep()
            and display every step with ascii rendering :)

    for an imperfect maze (PERFECT=False) after .process() is done:
        call .init_tear_down() once
        and then .tear_down_perfection() until it returns False
    """

    __work_stack: dict[tuple[int, int], list[str]]
    __shuffle: bool
    __seed: int
    __rng: random.Random
    __foreman: Foreman | None

    def __init__(
        self,
        dom: blueprint.BlueprintMaze,
        position: tuple[int, int] = (0, 0)
    ) -> None:

        """
        every worker gets its own work_stack and its own random generator
        """

        super().__init__(dom, position)
        self.__work_stack = {}
        self.__shuffle = False
        self.__seed = 0
        self.__rng = random.Random(self.__seed)
        self.__foreman = None

    @property
    def work_stack(self) -> dict[tuple[int, int], list[str]]:

        """
        returns the stack of cells which are not finished yet
        {(x, y): [<directions to try>]}, the last item is the current one
        """

        return (self.__work_stack)

    @property
    def shuffle(self) -> bool:

        """
        returns True if the directions are picked randomly
        """

        return (self.__shuffle)

    @property
    def seed(self) -> int:

        """
        returns the seed of the random generator
        """

        return (self.__seed)

    def shuffle_off(self) -> None:
        """
        turns randomness off --> boring maze ;)
        """
        self.__shuffle = False

    def shuffle_on(self) -> None:
        """
        turns shuffle on --> random maze, depends on .seed
        """
        self.__shuffle = True

    def set_seed(self, seed: int) -> None:
        """
        sets seed value to seed and restarts the random generator with it
        same seed --> same maze

        raises TypeError if seed is not an integer
        """

        if (not isinstance(seed, int)):
            raise TypeError(StringContainer.seed_type_err % type(seed))
        self.__seed = seed
        self.__rng = random.Random(seed)

    def _add_current_position_to_work_stack(self) -> int:

        """
        Adds current position to workload.
        gets directions, filteres non existing, filters visited
        updates workload
        if .shuffle is True, shuffles filtered list

        return number elements in filtered list
        """

        directions: list[str]

        directions = self.get_ordererd_directions()
        directions = [
            element for element in directions if self.is_neighbour(
                maze=self.dom, coord=self.position, direction=element
            )
        ]
        directions = [
            element for element in directions if not self.is_visited(element)
        ]
        if (self.__shuffle):
            self.__rng.shuffle(directions)
        self.work_stack.update({self.position: directions})
        return (len(directions))

    def _remove_current_position_from_workstack(self) -> int:

        """
        Removes current position from work_stack.
        returns length of removed value
        pops workload
        return numer of not processed directions (0 is good)

        raises error if item doesn't exist
        """

        if (not self.__work_stack):
            return (0)

        val = self.__work_stack.pop(self.position)
        return (len(val))

    def process(self) -> bool:

        """
        work_stack {<coord>: list[<existing and unvisited directions>]}
        processes datas in work_stack traverses and backtracks
        by orchestering:
            ._add_current_position_to_work_stack
            ._remove_current_position_from_workstack
        picks the last item in work_stack compares the current position
        with key of the last item in stack

        traverse to the fist direction in list if possible
        if no traverse was possible at this position it does back tracking

        returns True after it finished the process
        returns False if work_stack was empty
        """

        ctrl_pos: tuple[int, int]
        directions: list[str]
        direction: str

        if (not self.__work_stack):
            return (False)

        ctrl_pos, directions = \
            list(self.__work_stack.items())[-1]
        if (self.position != ctrl_pos):
            raise IndexError(
                'Error: position and last key of work_stack are not aligned'
            )

        # directions will be filtered again
        directions = [
            element for element in directions if not self.is_visited(element)
        ]
        # if that would be too much maybe just filtering in loop below

        while (directions):
            direction = directions.pop(0)

            if (self.traverse(direction)):
                self._add_current_position_to_work_stack()
                return (True)

        # if (not directions):
        self._remove_current_position_from_workstack()
        if (self.__work_stack):
            self._set_position(list(self.__work_stack.keys())[-1])
        return (True)

    def count_exits(self) -> int:

        """
        Counts the open walls of the current cell
        0: completely closed (42 cell);     1: dead end
        """

        count: int

        count = 0
        count += (1 if self.is_open_east() else 0)
        count += (1 if self.is_open_south() else 0)
        count += (1 if self.is_open_west() else 0)
        count += (1 if self.is_open_north() else 0)
        return (count)

    def init_tear_down(self) -> bool:

        """
        Prepares .tear_down_perfection()
        call it once, after the perfect maze is carved

        fills work_stack with all the dead ends
        {<coord>: list[<directions with neighbour and closed wall>]}
        if .shuffle is True, shuffles cells and directions
        initializes the Foreman

        returns False if .process() is not done yet, else returns True
        """

        coords: list[tuple[int, int]]
        directions: list[str]

        if (self.__work_stack):
            return (False)

        coords = [
            (x, y) for y in range(self.dom.height)
            for x in range(self.dom.width)
        ]
        if (self.__shuffle):
            self.__rng.shuffle(coords)

        for coord in coords:
            self._set_position(coord)
            if (self.count_exits() != 1):
                continue
            directions = [
                element for element in self.get_ordererd_directions()
                if self.is_neighbour(
                    maze=self.dom, coord=coord, direction=element
                ) and not self.is_open(element)
            ]
            if (self.__shuffle):
                self.__rng.shuffle(directions)
            self.__work_stack[coord] = directions

        self.__foreman = Foreman(self.dom, self.position)
        return (True)

    def tear_down_perfection(self) -> bool:

        """
        Opens one dead end per call, this makes a loop out of it
        picks the last item in work_stack, moves there and opens
        the first wall which is openable and doesn't create an
        open 3x3 area

        the item gets removed in any case: the two dead ends inside
        of the 42 pattern can't be opened

        returns True after it finished one dead end
        returns False if work_stack was empty or
        .init_tear_down() wasn't called
        """

        coord: tuple[int, int]
        directions: list[str]

        if (self.__foreman is None or not self.__work_stack):
            return (False)

        coord, directions = list(self.__work_stack.items())[-1]
        self._set_position(coord)

        # a neighbour could have opened this dead end already
        if (self.count_exits() == 1):
            for direction in directions:
                # False if neighbour is a 42 cell
                if (not self.carve_passage(direction)):
                    continue
                if (not self.__foreman.touches_3x3(coord)):
                    break
                self.dom.close_wall(coord, direction)

        self._remove_current_position_from_workstack()
        return (True)
