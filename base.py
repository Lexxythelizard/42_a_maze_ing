#!/usr/bin/python3

# ++++++++++++++++++++++++++++ imports ++++++++++++++++++++++++++++

import typing
import abc
# import maze.cells as cell
# from maze.values.constants import Directions

# ++++++++++++++++++++++++++++ globals ++++++++++++++++++++++++++++

# ---------------------------- strings ----------------------------


class StringContainer:

    """
    contains the texts of all error messages of this module
    '%s' and '%d' get filled when the error is raised
    """

    coord_err = "Error: Coords must be 0 < x %d; 0 < y < %d; got x: %d, y: %d"
    size_err = "Error: Size (width, height) must be greater than 0"
    size_err += ", got (%d, %d)"
    cell_err = "Error: Expected instance of Cell got %s instead"

    coord_type_err_0 = "Error: Expected tuple[int, int], got %s"
    coord_type_err_1 = "Error: Expected tuple[int, int], got tuple[%s, %s]"


# ---------------------------- sniggle ----------------------------


# ++++++++++++++++++++++++++++ classes ++++++++++++++++++++++++++++


class BlueprintMazeGen(abc.ABC):

    """
    First draft of a maze generator, not used by the program.
    Its job is done by MazeGenerator in ./maze/generate
    """

    __width: int
    __height: int
    __entry_coord: tuple[int, int]
    __exit_coord: tuple[int, int]
    __outputfile_name: str
    __is_perfect: bool

    @property
    def is_perfect(self) -> bool:

        """
        returns True if there should be exactly one way between two cells
        """

        return (self.__is_perfect)

    def __init__(
        self,
        width: int,
        height: int,
        entry_coord: tuple[int, int],
        exit_coord: tuple[int, int],
        outputfile_name: str,
        is_perfect: bool
    ) -> None:

        """
        just stores the parameters of the config file, doesn't check them
        """

        # TODO: implement guard

        self.__width = width
        self.__height = height
        self.__entry_coord = entry_coord
        self.__exit_coord = exit_coord
        self.__outputfile_name = outputfile_name
        self.__is_perfect = is_perfect
        self.__seed = 42

    def validate(self) -> bool:

        """
        not implemented, always raises NotImplementedError
        """

        raise NotImplementedError(".validate not implemented yet")
        return True

    def ingest(self, inputfile_name: str) -> None:

        """
        not implemented, just checks the type of the filename
        raises TypeError if it is not a string
        """

        # lines: list[str]

        # lines = []
        if (not isinstance(inputfile_name, str)):
            raise TypeError

        # TODO: implement guard: file not found and file forbidden,
        # TODO: call class for reading and parsing inputfile_name


class MazeGenInputValidator(abc.ABC):

    """
    Checks and reads the config file

    stats:
        required_keys:  each of them has to be in the config file
        number_keys:    keys with an integer as value
        coord_keys:     keys with a coord x,y as value
        max_size:       maximum for WIDTH and HEIGHT
        max_digits:     maximum number of digits of an integer
        error:          the reason why the last check returned False
                        empty if everything was fine

    call the methods in this order, each one relies on the one before:
        .validate_file()
        .validate_format()
        .validate_values()
        .extract_param_dict()
    """

    required_keys = [
        'WIDTH',
        'HEIGHT',
        'ENTRY',
        'EXIT',
        'OUTPUT_FILE',
        'PERFECT'
    ]
    number_keys = ['WIDTH', 'HEIGHT', 'SEED']
    coord_keys = ['ENTRY', 'EXIT']

    max_size = 100
    # python refuses to convert strings with more than 4300 digits
    max_digits = 18

    error: str = ""

    @classmethod
    def _fail(cls, reason: str) -> bool:

        """
        stores the reason in .error and always returns False
        so each check can do both in one line: return (cls._fail("..."))
        """

        cls.error = reason
        return (False)

    @classmethod
    def _is_number(cls, value: str) -> bool:

        """
        checks if value is an integer without sign and not too long
        .isdigit() is not enough, it also accepts characters like '²'
        """

        if (not (0 < len(value) <= cls.max_digits)):
            return (False)
        for c in value:
            if (c not in '0123456789'):
                return (False)
        return (True)

    @classmethod
    def validate_file(cls, filename: str) -> bool:

        """
        Checks if the file exists, if programm has permission to open it
        and if it is a readable text file (no directory, no binary file)
        returns True or False, the reason is in .error
        """

        cls.error = ""
        try:
            with open(filename, 'r') as f:
                f.read()

        except OSError as error:
            # e.g. "No such file or directory" or "Permission denied"
            return (cls._fail(error.strerror or "can't open the file"))
        except UnicodeDecodeError:
            return (cls._fail("is not a text file"))

        return (True)

    @classmethod
    def validate_format(cls, filename: str) -> bool:

        """
        Checks for the format/norm in the config file
        returns True or False, the reason is in .error

        NOTE:
        call .validate_file() before passing filename to method
        """

        checked: list[str]
        key: str
        value: str

        cls.error = ""
        checked = []

        for el in cls.read_param_lines(filename):

            # exactly one '=' and a value on both sides of it
            if (el.count('=') != 1):
                return (
                    cls._fail(
                        "expected KEY=VALUE, got '%s'" % cls._shorten(el)
                    )
                )
            key, value = el.split('=')
            if (not (key and value)):
                return (
                    cls._fail(
                        "expected KEY=VALUE, got '%s'" % cls._shorten(el)
                    )
                )
            if (key != key.strip() or value != value.strip()):
                return (
                    cls._fail(
                        "no spaces allowed around key and value, got '%s'"
                        % cls._shorten(el)
                    )
                )

            # checks if key is double
            if (key in checked):
                return (cls._fail("%s is used more than once" % key))

            # checks if value of WIDTH, HEIGHT and SEED was integer
            if (key in cls.number_keys and not cls._is_number(value)):
                return (
                    cls._fail(
                        "%s has to be an integer (0 or greater), got '%s'"
                        % (key, cls._shorten(value))
                    )
                )

            # checks if value of ENTRY and EXIT was tuple[int, int]
            if (key in cls.coord_keys):
                temp = value.split(',')
                if (
                    len(temp) != 2
                    or not cls._is_number(temp[0])
                    or not cls._is_number(temp[1])
                ):
                    return (
                        cls._fail(
                            "%s has to be x,y (e.g. 0,0), got '%s'"
                            % (key, cls._shorten(value))
                        )
                    )

            # checks if value of PERFECT was bool
            if (key == 'PERFECT' and value not in ["True", "False"]):
                return (
                    cls._fail(
                        "PERFECT has to be True or False, got '%s'"
                        % cls._shorten(value)
                    )
                )

            checked.append(key)

        # checks if every required key was used
        for key in cls.required_keys:
            if (key not in checked):
                return (cls._fail("%s is missing" % key))

        return (True)

    @classmethod
    def validate_values(cls, filename: str) -> bool:

        """
        Parses the configfile to checks its values
        returns True or False, the reason is in .error

        NOTE:
        call .validate_format() before passing filename to method
        """

        param_dict: dict[str, typing.Any]
        x: int
        y: int

        cls.error = ""
        param_dict = cls.extract_param_dict(filename)

        # checks if WIDTH and HEIGHT are in range
        for key in ("WIDTH", "HEIGHT"):
            if (not (0 < param_dict[key] <= cls.max_size)):
                return (
                    cls._fail(
                        "%s has to be 1 - %d, got %d"
                        % (key, cls.max_size, param_dict[key])
                    )
                )

        # checks if coords of ENTRY and EXIT are in frame
        for key in cls.coord_keys:
            x, y = param_dict[key]
            if (
                not (x < param_dict["WIDTH"] and y < param_dict["HEIGHT"])
            ):
                return (
                    cls._fail(
                        "%s %d,%d is outside of the maze, maximum is %d,%d"
                        % (
                            key, x, y,
                            param_dict["WIDTH"] - 1, param_dict["HEIGHT"] - 1
                        )
                    )
                )

        # checks if ENTRY and EXIT are different
        if (param_dict["ENTRY"] == param_dict["EXIT"]):
            return (cls._fail("ENTRY and EXIT have to be different"))

        return (True)

    @staticmethod
    def _shorten(value: str) -> str:

        """
        cuts very long values, so an error message stays readable
        """

        return (value if len(value) <= 30 else value[:30] + "...")

    @staticmethod
    def read_lines(filename: str) -> list[str]:

        """
        Reads the file 'filename' line by line and return its content as list

        NOTE:
        please make sure file exists and you have the permission to open it
        """

        lines: list[str]

        with open(filename, 'r') as f:
            lines = f.readlines()

        lines = [
            line[:-1] if line[-1] == '\n' else line for line in lines
        ]

        return (lines)

    @classmethod
    def read_param_lines(cls, filename: str) -> list[str]:

        """
        Reads the file 'filename' and returns just the lines with parameters
        blank lines and comments (starting with '#') got filtered out
        """

        return (
            [
                line for line in cls.read_lines(filename)
                if line.strip() and line[0] != '#'
            ]
        )

    @classmethod
    def extract_param_dict(cls, filename: str) -> dict[str, typing.Any]:

        """
        returns a dict: {"WIDTH": <int>, ..., "ENTRY": (<int>, <int>), ...}

        NOTE:
        please call: .validate_format() first
        """

        lines: list[str]
        param_dict: dict[str, typing.Any]
        n: int
        tp: tuple[int, int]

        lines = []
        param_dict = dict()

        lines = cls.read_param_lines(filename)

        for el in lines:
            temp = el.split('=')

            # stores values of WIDTH, HEIGHT and SEED as int
            if (temp[0] in cls.number_keys):
                n = int(temp[1])
                param_dict.update({temp[0]: n})

            # stores values of ENTRY and EXIT as tuple[int, int]
            elif (temp[0] in cls.coord_keys):
                tp = (int(temp[1].split(',')[0]), int(temp[1].split(',')[1]))
                param_dict.update({temp[0]: tp})

            # stores values of PERFECT as bool
            elif (temp[0] == 'PERFECT'):
                if (temp[1] == "True"):
                    param_dict.update({temp[0]: True})
                else:
                    param_dict.update({temp[0]: False})

            # else just stores values of ANY as str
            else:
                param_dict.update({temp[0]: temp[1]})

        return (param_dict)
