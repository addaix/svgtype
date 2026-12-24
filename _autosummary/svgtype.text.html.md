# svgtype.text

Measure and wrap text for SVG, which neither measures nor wraps it.

The drawing must lay text out before a browser sees it, with no font file and no
renderer: [`text_width()`](#svgtype.text.text_width) estimates a string’s width from a measured per-character
table (`data/char_widths.json`: per face and weight, the widest of the common system
faces, measured in a browser, in em). The faces are system stacks (`SANS`,
`MONO`), since an SVG shown as an `<img>` cannot load a web font.

- [`text_width()`](#svgtype.text.text_width), [`caps_width()`](#svgtype.text.caps_width): estimated widths; backticked spans count as
  mono at `CODE_EM` of the size, an accented letter as its base letter, a Chinese,
  Japanese or Korean character as one em, an emoji as `EMOJI_EM`.
- [`wrap()`](#svgtype.text.wrap): greedy word wrap that avoids a one-word last line and breaks over-long
  words; [`wrap_path()`](#svgtype.text.wrap_path) and [`wrap_name()`](#svgtype.text.wrap_name) break monospace paths and identifiers
  only at their separators.
- [`fit_size()`](#svgtype.text.fit_size): the largest size at which a string fits a width.

### Module Attributes

| [`NARROWER`](#svgtype.text.NARROWER)   | Narrower measures [`wrap()`](#svgtype.text.wrap) tries, as fractions of the width, to avoid a one-word last line without adding a line.   |
|-------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|

### Functions

| [`caps_width`](#svgtype.text.caps_width)(text, size)                       | Width of `text` set as a capitals label: bold capitals tracked by `CAPS_TRACK`.                      |
|-----------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| [`char_widths`](#svgtype.text.char_widths)()                                | The measured table: face key (`sans`, `sans-bold`, `serif-italic`...) to character to advance in em. |
| [`fit_size`](#svgtype.text.fit_size)(text, width, size, \*[, face, ...]) | The largest size up to `size` (down to `floor` of it) at which `text` fits.                          |
| [`text_width`](#svgtype.text.text_width)(text, size[, face, weight])       | Estimated rendered width; backticked spans count as mono at `CODE_EM`.                               |
| [`wrap`](#svgtype.text.wrap)(text, width, size[, face, weight])      | Greedy word wrap that avoids a one-word last line when a narrower measure can.                       |
| [`wrap_name`](#svgtype.text.wrap_name)(name, width, size)                 | Wrap a monospace identifier, breaking only after `_`, `-`, `.` or `/`.                               |
| [`wrap_path`](#svgtype.text.wrap_path)(path, width, size)                 | Wrap a monospace path list, breaking only after `/` or a space.                                      |

### svgtype.text.NARROWER *= (0.95, 0.9, 0.85, 0.8, 0.75)*

Narrower measures [`wrap()`](#svgtype.text.wrap) tries, as fractions of the width, to avoid a one-word
last line without adding a line.

### svgtype.text.caps_width(text, size)

Width of `text` set as a capitals label: bold capitals tracked by `CAPS_TRACK`.

The tracking follows every letter, the last one too (as SVG’s `letter-spacing` does).

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

### svgtype.text.char_widths()

The measured table: face key (`sans`, `sans-bold`, `serif-italic`…) to
character to advance in em.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### svgtype.text.fit_size(text, width, size, `*`, face='mono', weight=700, floor=0.6, caps=False)

The largest size up to `size` (down to `floor` of it) at which `text` fits.

`caps=True` measures it as a capitals label ([`caps_width()`](#svgtype.text.caps_width)), whose width is
not `text_width`’s.

```pycon
>>> fit_size("abcdef", 200, 10, caps=True)
10
>>> fit_size("abcdef", 20, 10, caps=True) < 10
True
```

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

### svgtype.text.text_width(text, size, face='sans', weight=400)

Estimated rendered width; backticked spans count as mono at `CODE_EM`.

```pycon
>>> text_width("abc", 10, "mono") == 3 * MONO_ADVANCE * 10
True
>>> text_width("WWW", 10) > text_width("iii", 10)
True
```

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

### svgtype.text.wrap(text, width, size, face='sans', weight=400)

Greedy word wrap that avoids a one-word last line when a narrower measure can.

```pycon
>>> wrap("one two three", 1000, 10)
['one two three']
>>> all(text_width(x, 15) <= 100 for x in wrap("w" * 60, 100, 15))
True
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### svgtype.text.wrap_name(name, width, size)

Wrap a monospace identifier, breaking only after `_`, `-`, `.` or `/`.

```pycon
>>> wrap_name("prior_art_nudge.py", 103, 13.5)
['prior_art_', 'nudge.py']
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### svgtype.text.wrap_path(path, width, size)

Wrap a monospace path list, breaking only after `/` or a space.

```pycon
>>> wrap_path("a/b/c d/e", 1000, 10)
['a/b/c d/e']
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]
