#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

from collections.abc import Callable
import shutil
import sys
import time
from maze.generate import MazeGenerator
from maze.obj import Maze
from maze.output import write_output
from maze.ui.cli import CLIOutput

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++


class Settings:

    """
    contains the values to play with: colors and speed of the animation
    """

    # <walls><42>, the first one is used at the start
    styles = ["greenred", "blueyellow", "yellowblue", "redgreen", "default"]

    # an animation has about 300 frames, no matter how big the maze is:
    # the worker needs about two steps per cell, so drawing each
    # (cells / 150)th step leads to 2 * 150 frames
    cells_per_step = 150
    delay = 0.015


# ---------------------------- strings ----------------------------


class StringContainer:

    """
    contains all the texts of the menu and the codes for the terminal
    """

    stats = "size: %d x %d    seed: %d    %s    shortest path: %d steps"
    item = "%s. %s"
    prompt = "Choice? (1-%d): "
    choice_err = "please choose 1 - %d"
    write_err = "Error: can't write OUTPUT_FILE '%s': %s"
    size_err = "terminal is too small for the animation, needs %d x %d"
    renew = "same seed (%d), same maze"
    goodbye = "bye :)"

    # ANSI codes: cursor to the upper left corner / clear the screen
    home = "\033[H"
    clear = "\033[H\033[2J"


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class Menu:

    """
    Menu is the interactive part of the program: it draws the maze, asks
    the user what to do and does it, again and again until the user quits

    The Menu doesn't know how to generate, draw or write a maze. It just
    tells the others when to do it:
        MazeGenerator   generates and solves the maze
        CLIOutput       turns the maze into a string
        write_output    writes the output file

    stats:
        __generator:    the related MazeGenerator
        __output_file:  name of the output file, rewritten for each maze
        __show_path:    if True, the shortest path is displayed
        __animated:     if True, new mazes are displayed step by step
        __compact:      if True, neighbours share one wall
        __style:        index of the selected style in Settings.styles
        __message:      shown once below the menu, e.g. an error
        __running:      False as soon as the user wants to quit
        __items:        all items of the menu: (text, method)

    how to use it:

        generator = MazeGenerator((20, 15), (0, 0), (19, 14), seed=42)
        generator.generate()
        Menu(generator, "maze.txt").run()

    how to add another item:
        1. write a method without parameters, which returns None
        2. add its text and its name to __items
        The numbers and the prompt adjust themselves.

    NOTE:   ctrl + c and ctrl + d raise KeyboardInterrupt and EOFError,
            the main program catches them
    """

    __generator: MazeGenerator
    __output_file: str
    __show_path: bool
    __animated: bool
    __compact: bool
    __style: int
    __message: str
    __running: bool
    __items: list[tuple[str, Callable[[], None]]]

    def __init__(
        self, generator: MazeGenerator, output_file: str, message: str = ''
    ) -> None:

        """
        call .generate() of the generator before

        param message:
            shown below the menu when it is displayed the first time
        """

        self.__generator = generator
        self.__output_file = output_file
        self.__show_path = False
        self.__animated = False
        self.__compact = True
        self.__style = 0
        self.__message = message
        self.__running = False
        self.__items = [
            ("NEW maze", self.new_maze),
            ("(re)new maze", self.renew_maze),
            ("show / hide shortest path", self.toggle_path),
            ("change wall colours", self.next_style),
            ("animation on / off", self.toggle_animation),
            ("normal / compact view", self.toggle_view),
            ("quit", self.quit)
        ]

    # ---------------------------- output ----------------------------

    def get_output(self, dom: Maze, show_path: bool) -> str:

        """
        returns the maze as string, drawn with the current settings

        show_path is a parameter, because there is no path yet while the
        maze is generated: visited just means "already carved" then
        """

        cli: CLIOutput

        cli = CLIOutput(dom)
        cli.set_style(Settings.styles[self.__style])
        cli.set_compact(self.__compact)
        cli.set_frame()
        return (cli.get_maze_output(show_path))

    def get_output_size(self) -> tuple[int, int]:

        """
        returns how many columns and lines the maze needs
        """

        width: int
        height: int

        width, height = self.__generator.dom.size
        if (self.__compact):
            return (width * 4 + 1, height * 2 + 1)
        return (width * 6 - 1, height * 3)

    def clear(self) -> None:

        """
        clears the screen, but just if there is one: these codes would
        be garbage in a file (python3 a_maze_ing.py config.txt > file)
        """

        if (sys.stdout.isatty()):
            print(StringContainer.clear, end='')

    def draw(self) -> None:

        """
        draws everything: maze, stats, menu and the message
        """

        self.clear()
        print(self.get_output(self.__generator.dom, self.__show_path))
        print(
            StringContainer.stats % (
                *self.__generator.dom.size,
                self.__generator.seed,
                "perfect" if self.__generator.perfect else "imperfect",
                len(self.__generator.path)
            )
        )

        print()
        for number, (text, _) in enumerate(self.__items, 1):
            print(StringContainer.item % (number, text))

        # each message is shown just once
        if (self.__message):
            print("\n" + self.__message)
            self.__message = ''

    # ---------------------------- actions ----------------------------

    def new_maze(self) -> None:

        """
        generates another maze: takes the next seed
        """

        self.__generator.next_seed()
        self.generate()

    def renew_maze(self) -> None:

        """
        generates the current maze once more: keeps the seed
        shows that the same seed always leads to the same maze, and lets
        the user watch the animation of the maze on the screen
        """

        self.__message = StringContainer.renew % self.__generator.seed
        self.generate()

    def generate(self) -> None:

        """
        generates the maze of the current seed and writes the output file,
        so the file always contains the maze on the screen

        A problem with the file is not a reason to stop the program,
        the message tells the user about it.
        """

        if (self.__animated):
            self.animate()
        else:
            self.__generator.generate()

        try:
            write_output(self.__generator, self.__output_file)
        except OSError as error:
            self.__message = (
                StringContainer.write_err
                % (self.__output_file, error.strerror)
            )

    def animate(self) -> None:

        """
        generates the maze step by step and draws some of the steps

        If the maze is bigger than the terminal, each frame would scroll
        the screen. So it gets generated without an animation.
        """

        every: int
        size: tuple[int, int]
        terminal: tuple[int, int]

        # + 1: the cursor waits in the line below the maze
        size = self.get_output_size()
        size = (size[0], size[1] + 1)
        terminal = shutil.get_terminal_size()
        if (size[0] > terminal[0] or size[1] > terminal[1]):
            self.__message = StringContainer.size_err % size
            self.__generator.generate()
            return

        every = (
            self.__generator.dom.width * self.__generator.dom.height
            // Settings.cells_per_step
        )
        every = max(1, every)

        self.clear()
        for number, dom in enumerate(self.__generator.steps()):
            if (number % every):
                continue
            # drawing over the last frame flickers less than clearing it
            print(
                StringContainer.home + self.get_output(dom, False), flush=True
            )
            time.sleep(Settings.delay)

    def toggle_path(self) -> None:

        """
        shows or hides the shortest path
        """

        self.__show_path = not self.__show_path

    def next_style(self) -> None:

        """
        selects the next colours, starts again after the last one
        """

        self.__style = (self.__style + 1) % len(Settings.styles)

    def toggle_animation(self) -> None:

        """
        turns the animation on or off, it starts with the next new maze
        """

        self.__animated = not self.__animated
        self.__message = "animation: %s" % ("on" if self.__animated else "off")

    def toggle_view(self) -> None:

        """
        switches between the normal and the compact view
        """

        self.__compact = not self.__compact

    def quit(self) -> None:

        """
        lets .run() stop after the current round
        """

        self.__running = False
        print(StringContainer.goodbye)

    # ---------------------------- run ----------------------------

    def read_choice(self) -> str:

        """
        asks the user for a number, returns the input without spaces
        """

        try:
            return (
                input(StringContainer.prompt % len(self.__items)).strip()
            )
        except UnicodeDecodeError:
            # some weird bytes, treated like any other wrong input
            return ('')

    def execute(self, choice: str) -> None:

        """
        calls the method which belongs to the number
        """

        actions: dict[str, Callable[[], None]]

        # {"1": self.new_maze, "2": self.toggle_path, ...}
        actions = {
            str(number): method
            for number, (_, method) in enumerate(self.__items, 1)
        }
        if (choice in actions):
            actions[choice]()
        else:
            self.__message = StringContainer.choice_err % len(self.__items)

    def run(self) -> None:

        """
        draw, ask, execute, until the user quits
        """

        self.__running = True
        while (self.__running):
            self.draw()
            self.execute(self.read_choice())
