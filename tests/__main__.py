#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

from tests import (
    test_cells,
    test_maze,
    test_map,
    test_move,
    test_cli,
    test_imperfect,
    test_pathfinder,
    test_main,
    test_output,
    test_menu
)

# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


def main() -> None:

    """
    runs all the test files, from the cells to the menu
    stops at the first failed assert
    """

    for module in (
        test_cells, test_maze, test_map, test_move, test_cli,
        test_imperfect, test_pathfinder, test_main, test_output, test_menu
    ):
        module.main()


# ++++++++++++++++++++++++++++ run ++++++++++++++++++++++++++++

if __name__ == '__main__':

    main()
