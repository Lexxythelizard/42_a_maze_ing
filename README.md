*This project has been created as part of the 42 curriculum by adamasch and lenivorb.*

# A-maze-ing

## Description

`A-maze-ing` is a maze generating and maze solving project written in Python.

The goal is a program that reads a config file, generates a random maze with a
visible "42" in its center, displays it in the terminal and writes it to an
output file. The same seed always leads to the same maze.

There are two kinds of mazes:

| | `PERFECT=True` | `PERFECT=False` |
|---|---|---|
| ways between two cells | exactly one | several (loops) |
| dead ends | many | just the two inside of the "42" |
| made for | classic maze | a board for a Pac-Man-like game |

### Status

- [x] cells, walls, frame and the "42" pattern
- [x] perfect maze
- [x] imperfect maze
- [x] terminal output with colours
- [x] config file validator
- [x] main program `a_maze_ing.py` and default config file
- [x] shortest path from entry to exit
- [x] output file
- [x] interactive menu (new maze, show / hide path, change colours, animation)
- [x] pip package `mazegen-*` and `LICENSE.md`
- [x] `Makefile`


## Instructions

### Requirements

- Python 3.10 or later
- no other packages are needed to run the project
- `flake8` and `mypy` for checking the code, `make install` gets them

### Run

```bash
python3 a_maze_ing.py config.txt
```

The only argument is the name of the config file. The maze gets written to
the [output file](#output-file) and displayed above the [menu](#menu). If
something is wrong, the program prints one line with the reason and stops with
exit code 1.

### Makefile

| command | what it does |
|---|---|
| `make install` | creates `.venv` and installs `flake8`, `mypy` and `build` into it |
| `make run` | starts the program with `config.txt` |
| `make run Config=my_config.txt` | starts it with another config file |
| `make debug` | starts it with the debugger `pdb` |
| `make test` | runs all the tests, takes about 20 seconds |
| `make lint` | checks the code with `flake8` and `mypy` |
| `make lint-strict` | the same with `mypy --strict` |
| `make build` | builds the package `mazegen-*.whl` |
| `make clean` | deletes caches and leftovers of the build |
| `make fclean` | `make clean` and deletes `.venv` |
| `make re` | `make fclean` and `make install` |

`lint`, `lint-strict` and `build` run `make install` on their own if it is
missing.

### Tests

```bash
make test                       # all of them
python3 -m tests.test_cells     # just one file
```

| file | tests |
|---|---|
| `tests/test_cells.py` | cells |
| `tests/test_maze.py` | maze, frame and "42" |
| `tests/test_map.py` | maze maps |
| `tests/test_move.py` | movement |
| `tests/test_cli.py` | terminal output |
| `tests/test_imperfect.py` | imperfect maze and `Foreman` |
| `tests/test_pathfinder.py` | shortest path |
| `tests/test_main.py` | main program, config files and `MazeGenerator` |
| `tests/test_output.py` | output file |
| `tests/test_menu.py` | menu, symbols, compact view and animation |

### Explore the code

```bash
python3 doc.py
```

`doc.py` is a guide through the code. Its menu lists all the important classes
in the order in which we suggest to read them.

| input | what it does |
|---|---|
| `4` or `maze` | displays the documentation |
| `c 4` or `c maze` | displays the code and its file |
| `t 4` or `t maze` | runs the tests |
| `x` | exit |

### Check the code

```bash
make lint
make lint-strict
```

---

## Config file

The default config file is `config.txt`.

One `KEY=VALUE` per line, without spaces around the `=`.
Blank lines and lines starting with `#` are ignored.

```
# size of the maze in cells
WIDTH=20
HEIGHT=15
# coords are x,y and start at 0,0 (upper left corner)
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
# optional
SEED=42
```

| key | value | rules |
|---|---|---|
| `WIDTH` | integer | 1 - 100 |
| `HEIGHT` | integer | 1 - 100 |
| `ENTRY` | `x,y` | inside of the maze |
| `EXIT` | `x,y` | inside of the maze, different from `ENTRY` |
| `OUTPUT_FILE` | file name | not empty, not the config file itself, no `.py` file |
| `PERFECT` | `True` or `False` | exactly this spelling |
| `SEED` | integer | optional, 0 or greater |

All keys except `SEED` are required and each key can be used just once.
Without `SEED` each start uses a random one, which is displayed below the maze.

`ENTRY` and `EXIT` can't be part of the "42". An imperfect maze needs at least
two loops, so a width or height of 1 and a size of 2 x 2 are not possible with
`PERFECT=False`.

The "42" needs a maze of at least 9 x 7 cells. Smaller mazes are generated
without it.

---

## Output file

The maze is written to `OUTPUT_FILE`. An existing file gets replaced.

```
9553
a952
8692
c546

0,0
3,3
SSSEEE
```

1. The maze: one hexadecimal digit per cell, one line per row. A set bit means
   the wall is closed: north = 1, east = 2, south = 4, west = 8.
2. A blank line.
3. The entry, the exit and the shortest path out of `N`, `E`, `S`, `W`.

Each line ends with a newline.

---

## Algorithm

### Phase one: perfect maze

We use **depth-first search with backtracking** (also known as *recursive
backtracker*), but iterative with a stack instead of recursive.

1. All walls are closed, the worker starts in one cell.
2. He carves a passage to a random neighbour he hasn't visited yet.
3. If there is no such neighbour, he goes back to the last cell.
4. The maze is done when the stack is empty.

Each cell gets connected exactly once. So every cell is reachable and there are
no loops.

### Phase two: imperfect maze

This is known as **braiding**. It runs after phase one, just if `PERFECT=False`.

1. All dead ends (cells with exactly one exit) are put on the stack.
2. For each of them the worker opens one more random wall. This makes a loop
   out of the dead end.
3. The `Foreman` checks if this created an open 3x3 area, which is forbidden.
   If so, the wall gets closed again and the worker tries the next one.

Phase two just adds passages, so the maze stays connected. Two dead ends are
left, because they are surrounded by the "42" on three sides.

At the end the `MazeGenerator` counts the loops. Some very small mazes get just
one, then it starts again with the next seed until there are at least two.

### Shortest path

We use **breadth-first search** (BFS). It runs in two phases as well:

1. `.search()` starts at the goal and spreads like water. Each cell it
   discovers gets a signpost, which points one step closer to the goal.
2. `.walk()` starts at the start, follows the signposts and collects the
   letters `N`, `E`, `S`, `W`.

All cells with distance 1 are explored before all cells with distance 2 and so
on. So the first signpost of a cell always belongs to a shortest way, even if
the maze has loops. If there are several shortest paths, one of them is
returned. The signposts are stored in the `RelativeMazeMap` of the goal.

### Why this algorithm

- **Step by step:** each call of `.process()` or `.tear_down_perfection()` does
  one single step. So the generation can be displayed as an animation, and
  there is no recursion limit for big mazes.
- **Fits to our objects:** it works like somebody walking through the maze and
  carving passages, this is what `ConstructionWorker` does.
- **The "42" is easy to keep:** its cells are locked and marked as visited,
  so the worker walks around them.
- **One base for both modes:** the imperfect maze is made out of the perfect
  one, no second generator is needed.
- **Look:** it creates long and winding corridors.

---

## Reusable code

The maze generator can be reused in other projects. It is available as the
package `mazegen` in a single file at the root of this repository:
`mazegen-1.0.0-py3-none-any.whl`. It needs nothing but the standard library.

`mazegen` is just the front door to `MazeGenerator`, the code itself is in
`./maze`. The package contains everything of it except `./maze/ui`: menu and
terminal output belong to the main program.

### Install the package

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

### Build the package

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install build
python -m build --outdir .
pip install --force-reinstall mazegen-1.0.0-py3-none-any.whl
```

This needs an internet connection and creates a `.whl` and a `.tar.gz`, one of
them is enough. Start Python in another folder to try the installed package,
otherwise it takes the local `./maze`. Build it again after each change in
`./maze` or `./mazegen`.

### Generate a maze

```python
from mazegen import MazeGenerator

generator = MazeGenerator(size=(20, 15), entry=(0, 0), exit=(19, 14))
generator.generate()
print(generator.dom)
```

### Custom parameters

```python
generator = MazeGenerator(
    size=(20, 15), entry=(0, 0), exit=(19, 14), perfect=True, seed=42
)
```

| parameter | value | default |
|---|---|---|
| `size` | `(width, height)` in cells | required |
| `entry`, `exit` | `(x, y)`, `(0, 0)` is the upper left corner | required |
| `perfect` | `True`: exactly one way between two cells, `False`: loops | `False` |
| `seed` | integer | `0` |

The same size, seed and mode always lead to the same maze, no matter where entry
and exit are. `.regenerate()` creates another maze with the next seed.
Impossible parameters raise a `ValueError`.

For an animation use `.steps()` instead of `.generate()`:

```python
for dom in generator.steps():
    ...     # draw the maze and sleep
```

### Access the structure

```python
dom = generator.dom

# one hexadecimal digit per cell, one line per row
print(dom)

# walls of a single cell: north = 1, east = 2, south = 4, west = 8
print(int(dom.cells[0][0]))
print(dom.cells[0][0].north_wall)
```

A set bit means the wall is closed. A cell of the "42" is `f`, all of its walls
are closed.

### Access the solution

```python
print(generator.path)       # for example "EESSW..."
```

The cells of the path are marked as visited. `generator.dom.set_unvisit_all()`
hides the path, `generator.solve()` shows it again.

### Write the output file

```python
from maze.output import write_output

write_output(generator, "maze.txt")
```

### Display a maze

`./maze/ui` is not part of the package, so this works just inside of this
repository:

```python
import maze.ui as ui

cli = ui.CLIOutput(generator.dom)
cli.set_style("greenred")
cli.set_frame()
print(cli.get_maze_output())
```

### Validate a config file

`MazeGenInputValidator` in `./base.py` can be used on its own. Call the methods
in this order, each one relies on the one before:

```python
from base import MazeGenInputValidator as Validator

name = "config.txt"
if (
    Validator.validate_file(name)
    and Validator.validate_format(name)
    and Validator.validate_values(name)
):
    print(Validator.extract_param_dict(name))
else:
    print(Validator.error)      # the reason, for example "WIDTH is missing"
```

### License

The code is published under the [MIT License](LICENSE.md). Everybody may use,
change and share it, also in later projects, as long as the copyright and the
license text stay with it.

---

## Menu

```
1. NEW maze
2. (re)new maze
3. show / hide shortest path
4. change wall colours
5. animation on / off
6. normal / compact view
7. quit
```

- **NEW maze** uses the next seed and replaces the output file.
- **(re)new maze** generates the current maze once more. Same seed, same maze.
- **animation** displays how the next maze is generated, it takes about
  five seconds for each size. The terminal has to be big enough for the maze.
- **compact view** is the default: neighbours share one wall, so 20 x 15 cells
  need 81 x 31 characters. In the normal view each cell has its own four walls
  and the same maze needs 119 x 45.

| symbol | meaning |
|---|---|
| `S` | entry (start) |
| `G` | exit (goal) |
| `*` | shortest path |
| `X` | cell of the "42" |

---

## Display options

The colours of the walls and of the "42" can be combined:
`.set_style("<walls><42>")`, for example `"greenred"` or `"blueyellow"`.

Available colours are `red`, `green`, `blue` and `yellow`. `"default"` uses no
colours. `S`, `G` and `*` have the colour of the "42".

`.set_compact(True)` selects the compact view. Call `.set_frame()` after changing
the style or the view. `.get_maze_output(show_path=False)` hides the path.

---

## Architecture

### Objects

| class | job |
|---|---|
| `MazeGenerator` | orchestrates the classes below to generate and solve a maze |
| `Maze` | holds the cells, opens and closes walls on both sides |
| `RegularCell`, `FourtyTwoCell` | one cell, stores its walls as four bits |
| `MazeRunner` | moves inside of the maze, can't walk through walls |
| `ConstructionWorker` | a `MazeRunner` who can carve passages |
| `Foreman` | a `MazeRunner` who looks for open 3x3 areas |
| `PathFinder` | a `MazeRunner` who finds the shortest path |
| `RelativeMazeMap` | directions seen from one cell, notebook of the `PathFinder` |
| `MazeMap` | keeps a `RelativeMazeMap` for each cell |
| `CLIOutput` | turns the maze into a string for the terminal |
| `Menu` | asks the user what to do, draws and animates the maze |
| `MazeGenInputValidator` | checks and reads the config file |

### Tree

```
a_maze_ing/
├── README.md
├── LICENSE.md             MIT License
├── Makefile               shortcuts, e.g. make run
├── pyproject.toml         how to build the package
├── mazegen-1.0.0-py3-none-any.whl
├── a_maze_ing.py           main program
├── config.txt              default config file
├── base.py                 config file validator
├── doc.py                  guide through the code
├── tests/                  one test file per module
├── mazegen/               front door of the package, short documentation
└── maze/
    ├── base.py, obj.py     Maze
    ├── cells/              RegularCell, FourtyTwoCell
    ├── construct/          ConstructionWorker, Foreman
    ├── generate/           MazeGenerator
    ├── map/                RelativeMazeMap, MazeMap
    ├── move/               MazeRunner
    ├── output/             output file
    ├── solve/              PathFinder
    ├── ui/
    │   ├── cli/            CLIOutput
    │   │   └── styles/     colours and symbols
    │   └── menu/           Menu
    └── values/             directions and the "42" pattern
```

---

## Team and project management

### Goals

- **Modular:** small classes with one job each, which can be combined.
- **Tangible objects:** we thought in things you could touch, like cells,
  walls, a worker and a map. A craftsperson should understand the code
  intuitively ;)
- **Well documented:** we wanted to stand out from the lean, hacky and barely
  documented style you often see in school projects.
- **Priorities:** architecture, cleanliness and practice came first,
  performance after that.

### Roles

| login | role |
|---|---|
| adamasch | planning and ideas for the algorithms, idea and requirements of the `MazeMap`, trying things out, transferring the problems to JavaScript, review of code and tests (especially the `MazeMap`), light supervision |
| lenivorb | architecture, object classes, implementation, documentation, testing, version control |

### Planning

The plan was to understand the problem first, then to build a solid base and to
put one module after the other on top of it. This is how it went:

| when | step | difficulty |
|---|---|---|
| September 2026 | deconstructing the problem, planning, brainstorming the algorithms | challenging and fun |
| September 2026 | cells and maze as base of the code | |
| September 2026 | maze maps, intended for the imperfect maze | hard |
| September 2026 | movement | |
| September - October 2026 | terminal output rendered in ASCII, style classes inspired by tkinter | hard |
| October 2026 | perfect maze | medium |
| October 2026 | config file validator | |
| | *from here on together with AI, see [AI usage](#ai-usage)* | |
| December 2026 | imperfect maze, shortest path, main program, output file | |
| January 2027 | menu, `Makefile` | |
| January 2027 | package `mazegen` | uncharted territory |

We tested after each new (sub)module.

The plan changed in one place: the maps were made for the imperfect maze, but
in the end the `Foreman` did this job without them. So they were dead code
until the `PathFinder` needed a notebook for its signposts.

### What worked well and what could be improved

**Worked well**

- Testing after each (sub)module: new code always had a tested base.
- Cells and maze first: everything else could be built on top of them.
- Thinking in objects: `PathFinder` and `Foreman` are just new kinds of a
  `MazeRunner`, and the maps found a new job without being rewritten.

**Could be improved**

- We built the maps before it was clear how the imperfect maze would use them.
  Next time we would sketch the algorithm first.
- Staying consistent in modularity and OOP without overengineering was a
  balancing act during the whole project (medium).

### Tools

- git for version control
- python3 for interpreting and for try out in terminal
- help() for reading the docstrings of our own classes and of Python
- flake8 for norming
- mypy --strict for norming / bug prevention
- assert for testing
- Claude (AI), see [AI usage](#ai-usage)

---

## Resources

*The following resources were useful while working on this project:*

### Documentation

**python3**
- help()
- try out in terminal
- https://docs.python.org/3/

**mazes**
- Wikipedia, maze generation algorithms : https://en.wikipedia.org/wiki/Maze_generation_algorithm
- Think Labyrinth, maze algorithms : https://astrolog.org/labyrnth/algrithm.htm

**common webpages**
- Geeks for Geeks : https://www.geeksforgeeks.org/
- stackoverflow : https://stackoverflow.com/
- pythontutorial : https://www.pythontutorial.net/
- realpython : https://realpython.com/

### AI usage

The code base was designed, written and tested by hand: cells, maze, movement,
maps, the perfect maze, terminal output and the config file validator.
After that we used Claude (Anthropic) for the following tasks:

| task | part of the project | what AI did |
|---|---|---|
| requirements | subject | turned the subject into a checklist |
| code review | whole code | listed bugs and missing parts |
| bug fixes | `base.py`, `maze/construct/obj.py`, `maze/move/base.py`, `maze/ui/cli/`, `maze/values/constants.py` | fixed the bugs of this list, for example seeds which nearly always led to the same mazes |
| brainstorming | imperfect maze | explained and compared strategies in pseudocode |
| implementation | `Foreman`, `.init_tear_down()`, `.tear_down_perfection()`, `tests/test_imperfect.py` | wrote the code and the tests |
| shortest path | `PathFinder`, `tests/test_pathfinder.py` | suggested the algorithm in pseudocode, wrote the code and the tests |
| main program | `a_maze_ing.py`, `config.txt`, `MazeGenerator`, error messages in `base.py`, `tests/test_main.py` | suggested the structure in pseudocode, wrote the code and the tests |
| output file | `guard_output_file()`, `format_output()`, `write_output()`, `tests/test_output.py` | wrote the code and the tests, the idea to insert `str(maze)` into a template was ours |
| menu | `Menu`, `CompactFrame`, symbols and hidden path in `CLIOutput`, `tests/test_menu.py` | suggested the structure in pseudocode, wrote the code and the tests |
| package | `mazegen/`, `pyproject.toml`, `LICENSE.md` | compared licenses and suggested the structure, wrote the files |
| input guards | `maze/move/`, `maze/construct/obj.py`, `maze/ui/cli/`, `tests/test_move.py`, `tests/test_cli.py` | added missing checks with error messages, wrote the tests |
| tidying up | `tests/` | moved the tests into a package |
| build automation | `Makefile`, `.gitignore`, `.flake8` | wrote the files |
| documentation | `README.md`, commit messages, missing docstrings and error messages | wrote drafts |
| code guide | `doc.py` | extended our first version: more classes, code and tests |

The design of the imperfect maze was developed together. These ideas were ours:
a second phase which works step by step like `.process()`, the stack of dead
ends, `.count_exits()` and the `Foreman` as a class of its own. AI pointed out
a gap in our first draft of the 3x3 check: the path of the `Foreman` crossed
just 8 of the 12 inner walls.

We read the generated code, ran the tests and checked it with `flake8` and
`mypy --strict` before using it.
