# mazegen

Reproducible maze generator with shortest path, written in pure Python.
Needs Python 3.10 or later and no other packages.

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

## Generate a maze

```python
from mazegen import MazeGenerator

generator = MazeGenerator(size=(20, 15), entry=(0, 0), exit=(19, 14))
generator.generate()
print(generator.dom)
```

## Custom parameters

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

## Access the structure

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

## Access the solution

```python
print(generator.path)       # for example "EESSW..."
```

The cells of the path are marked as visited. `generator.dom.set_unvisit_all()`
hides the path, `generator.solve()` shows it again.

## Write the output file

```python
from maze.output import write_output

write_output(generator, "maze.txt")
```

## License

MIT, see `LICENSE.md`. You may use, change and share the code, as long as the
copyright and the license text stay with it.
