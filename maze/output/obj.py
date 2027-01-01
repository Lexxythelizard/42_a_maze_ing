#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

from maze.generate import MazeGenerator

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# ---------------------------- strings ----------------------------


class StringContainer:

    """
    contains the template of the output file
    """

    # maze, blank line, entry, exit, shortest path
    # each line has to end with a newline, even the last one
    output = "%s\n\n%d,%d\n%d,%d\n%s\n"


# ++++++++++++++++++++++++++++ funcs ++++++++++++++++++++++++++++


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
