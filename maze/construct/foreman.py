#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

from maze.move import MazeRunner

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class Foreman(MazeRunner):

    """
    Foreman is a MazeRunner who controls the work of ConstructionWorker.
    He never opens or closes walls, he just walks and looks for
    open 3x3 areas (3x3 caves), they are forbidden.

    everything he needs to walk (dom, position, move, is_open)
    is inherited from MazeRunner

    NOTE:   like every MazeRunner he sets his start position to visited,
            so initialize him after the perfect maze is carved.
            Otherwise ConstructionWorker would skip this cell.
    """

    __path = [
        "east", "east", "south",
        "west", "west", "south",
        "east", "east"
    ]

    def is_3x3(self, coord: tuple[int, int]) -> bool:

        """
        Checks if a 3x3 area is completely open
        coord is the upper left cell of this area

        a 3x3 area has 12 inner walls:
            8 of them are on the path (snake) he walks,
            the other ones are checked by looking to the south
            from each cell of the first two rows

        returns True if all of them are open
        returns False if at least one is closed or area is out of bounce
        """

        self._set_position(coord)
        for step, direction in enumerate(self.__path):
            # the first 6 cells of the path are row one and two
            if (step < 6 and not self.is_open_south()):
                return (False)
            if (not self.move(direction)):
                return (False)
        return (True)

    def touches_3x3(self, coord: tuple[int, int]) -> bool:

        """
        Checks if cell on coord is part of any open 3x3 area
        use this one to follow the ConstructionWorker

        the cell could be on each of the 9 places of a 3x3 area,
        so there are not more than 9 areas to check
        """

        x: int
        y: int

        x, y = coord
        for top in range(y - 2, y + 1):
            for left in range(x - 2, x + 1):
                if (not self.dom.validate_coord((left, top))):
                    continue
                if (self.is_3x3((left, top))):
                    return (True)
        return (False)

    def contains_3x3_caves(self) -> bool:

        """
        Checks the whole maze for open 3x3 areas
        returns True if there is at least one
        """

        for y in range(self.dom.height - 2):
            for x in range(self.dom.width - 2):
                if (self.is_3x3((x, y))):
                    return (True)
        return (False)
