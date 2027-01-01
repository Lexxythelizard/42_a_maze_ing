#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

from collections import deque
import maze.base as blueprint
from maze.map import RelativeMazeMap
from maze.move import MazeRunner
from maze.values.constants import Directions

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class PathFinder(MazeRunner):

    """
    PathFinder is a MazeRunner who looks for the shortest path
    from .dom.start to .dom.goal
    He never opens or closes walls, he just walks and takes notes.

    everything he needs to walk (dom, position, move, is_open)
    is inherited from MazeRunner

    stats:
        __dom:          the related Maze instance
        __position:     the current position as tuple
        __signs:        the RelativeMazeMap of the goal, his notebook
                        {(x, y): key}, each key is a signpost:
                            1, 2, 4, 8: next step on the way to the goal
                            0:          the goal itself
                            16:         not discovered yet
                            42:         42 cell, never reachable
        __queue:        discovered cells, waiting for being explored
                        first in, first out
        __path:         the steps he walked so far, e.g. "EESSW"
        __is_walking:   True as soon as .init_walk() was successful

    how it works (breadth-first search, BFS):

        phase one, .search():
            starts at the goal and spreads like water in all directions.
            Each cell he discovers gets a signpost, which points back to
            the cell he came from: one step closer to the goal.

        phase two, .walk():
            starts at the start and follows the signposts to the goal.

    why is it the shortest path?
        The queue is first in, first out. So all the cells with distance
        1 to the goal are explored first, then all with distance 2, ...
        The first time a cell gets discovered is always on a shortest
        way, and just the first time counts.
        It works with loops as well (PERFECT=False).

    why does it start at the goal and not at the start?
        The signposts already point into walking direction, so the path
        doesn't need to be reversed in the end.

    how to use it:

        dom.set_start((0, 0))
        dom.set_goal((19, 14))
        dom.set_unvisit_all()
        finder = PathFinder(dom)
        path = finder.solve()

    or step by step, e.g. for displaying an animation:
        call .search() until it returns False,
        call .init_walk() once
        and then .walk() until it returns False

    NOTE:   .walk() sets each cell of the path to visited, this is how
            CLIOutput displays the path. After generating a maze all of
            its cells are visited, so call .dom.set_unvisit_all() before.
            .search() doesn't change .visited of any cell.
    """

    __signs: RelativeMazeMap
    __queue: deque[tuple[int, int]]
    __path: str
    __is_walking: bool

    # the subject wants a path made of these letters
    __letters = {
        Directions.north: "N",
        Directions.east: "E",
        Directions.south: "S",
        Directions.west: "W"
    }

    def __init__(self, dom: blueprint.BlueprintMaze) -> None:

        """
        places the PathFinder at the goal and prepares the search
        call .set_start() and .set_goal() of the maze before

        raises IndexError if start or goal is not set
        """

        goal: tuple[int, int]
        was_visited: bool

        # both are (-1, -1) by default, which is out of bounce
        goal = dom.get_goal()
        dom._guard_coord_val(dom.get_start(), dom.width, dom.height)
        dom._guard_coord_val(goal, dom.width, dom.height)

        # each MazeRunner sets his first cell to visited,
        # this has to be undone: searching is not walking
        was_visited = dom._get_cell(goal).visited
        super().__init__(dom, goal)
        if (not was_visited):
            self.cell.unvisit()

        # a fresh map knows the goal (0) and the 42 cells (42),
        # everything else is unknown (16)
        self.__signs = RelativeMazeMap(dom, goal)
        self.__queue = deque([goal])
        self.__path = ""
        self.__is_walking = False

    @property
    def signs(self) -> RelativeMazeMap:

        """
        returns the notebook: one signpost for each cell
        """

        return (self.__signs)

    @property
    def queue(self) -> deque[tuple[int, int]]:

        """
        returns the discovered cells which are waiting for being explored
        """

        return (self.__queue)

    @property
    def path(self) -> str:

        """
        returns the steps he walked so far, e.g. "EESSW"
        """

        return (self.__path)

    def search(self) -> bool:

        """
        Phase one: explores one cell per call

        takes the first cell out of the queue and looks at its neighbours.
        Each neighbour which is reachable and not discovered yet
            - gets a signpost pointing back to the current cell
            - gets appended to the end of the queue

        compared to ConstructionWorker.process():
            process picks the last item (stack), so it goes deep
            search picks the first item (queue), so it goes wide

        returns True after it explored one cell
        returns False if the search is over: the start was found
        or there is nothing left to explore
        """

        neighbour: tuple[int, int]

        if (not self.__queue):
            return (False)

        self._set_position(self.__queue.popleft())

        # start has got its signpost already, no need to go on
        if (self.position == self.dom.get_start()):
            self.__queue.clear()
            return (False)

        for direction in self.get_ordererd_directions():

            # can't walk through walls or out of the maze
            if (not self.is_open(direction)):
                continue
            if (not self.is_neighbour(self.position, direction, self.dom)):
                continue

            # just the first signpost counts, it is the shortest way
            # this also prevents from running in circles
            neighbour = self.get_neighbour_coord(self.position, direction)
            if (self.__signs.map[neighbour] != Directions.unknown):
                continue

            # went east to get there --> goal is to the west from there
            self.__signs.set_map_cell(
                neighbour, self.get_opposite_direction(direction)
            )
            self.__queue.append(neighbour)

        return (True)

    def init_walk(self) -> bool:

        """
        Prepares .walk()
        call it once, after .search() is done

        goes to the start, sets it to visited and clears the path
        call it again to walk the same path once more

        returns False if .search() is not done yet or if there is
        no way from start to goal, else returns True
        """

        start: tuple[int, int]

        self.__is_walking = False
        if (self.__queue):
            return (False)

        # no signpost: water never reached the start
        # e.g. start or goal is a 42 cell
        start = self.dom.get_start()
        if (
            self.__signs.map[start] in (
                Directions.unknown, Directions.ft_cell
            )
        ):
            return (False)

        self._set_position(start)
        self.cell.visit()
        self.__path = ""
        self.__is_walking = True
        return (True)

    def walk(self) -> bool:

        """
        Phase two: walks one step per call

        reads the signpost of the current cell, moves into this direction
        and adds the matching letter (N, E, S, W) to .path
        .move() sets the new cell to visited

        returns True after it walked one step
        returns False if goal is reached or .init_walk() wasn't successful
        """

        sign: int

        if (not self.__is_walking):
            return (False)

        # the goal is the only cell with a 0 on its signpost
        sign = self.__signs.map[self.position]
        if (sign == Directions.none):
            return (False)

        # False if somebody closed a wall after the search
        if (not self.move(sign)):
            return (False)
        self.__path += self.__letters[sign]
        return (True)

    def solve(self) -> str:

        """
        Does both phases at once, use it if there is nothing to animate

        returns the shortest path, e.g. "EESSW"
        returns an empty string if there is no way from start to goal
        """

        while (self.search()):
            pass
        if (not self.init_walk()):
            return ("")
        while (self.walk()):
            pass
        return (self.__path)
