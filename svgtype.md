> built 2026-12-28 04:55 UTC from ea6721a (main) · svgtype 0.0.7. Details: build_info.json

# index.html.md

# svgtype

Theme and typeset self-contained SVG drawings, with the standard library only.

```default
pip install svgtype
```

An SVG that has to look right as an `<img>` in a README, inline in a web page, and opened on its own, in light and in dark, needs a `<style>` it carries with it and text laid out before any browser sees it. `svgtype` gives both:

```python
from svgtype import style_block, esc, wrap

lines = wrap("A sentence too long for one line of a narrow figure", 160, 14)
texts = "".join(
    f'<text class="fg" x="10" y="{24 + 18 * i}" font-size="14">{esc(line)}</text>'
    for i, line in enumerate(lines)
)
svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" class="fig" viewBox="0 0 180 90">'
    f'{style_block("fig")}<rect class="card" width="180" height="90"/>{texts}</svg>'
)
```

## The style block

`style_block(scope, *, tokens=TOKENS, rules=RULES, var_prefix="")` writes the `<style>` element for a drawing whose root has `class="{scope}"`:

- **Scoped.** Every rule sits under `.{scope}`, so two drawings inlined in one page cannot restyle each other.
- **Host-themable.** Each colour is written `var(--token, #hex)`. Inlined in a page that defines `--token`, the page wins, so a document’s theme restyles figures drawn earlier; opened alone or shown as an `<img>`, the hex applies. `var_prefix="fig-"` names the properties `--fig-token`; `var_prefix=None` writes bare colours for renderers without custom-property support.
- **Light and dark.** Dark mode follows `prefers-color-scheme`, and `data-theme="dark"` or `data-theme="light"` on the root overrides it either way.

`tokens` is a theme, `{"light": {name: colour}, "dark": {name: colour}}` with the same names in both modes. `rules` maps a selector to its declarations; a value `"$name"` refers to a token and becomes its colour, any other value is written as given. Light and dark rules have the same specificity (the mode part of each selector sits in `:where()`), so rules keep the order they were given in, in both modes:

```python
from svgtype import TOKENS, RULES, merge_themes, style_block

theme = merge_themes(
    TOKENS, {"light": {"accent": "#0b6e5f"}, "dark": {"accent": "#5fd4bf"}}
)
css = style_block("fig", tokens=theme, rules={**RULES, ".accent": {"fill": "$accent"}})
```

The defaults are a neutral palette (`bg`, `fg`, `mut`, `border`, `strong`, `chip`, `soft`) and a small class vocabulary written against it (`.fg`, `.mut`, `.card`, `.chip`, `.rule`, `.ico` and so on). With no `var_prefix` the properties are `--bg`, `--fg` and so on: right for figures meant to follow their document’s own tokens, and a reason to pass a prefix for drawings that will be inlined in pages you do not control.

Three limits: renderers without `:where()` or media queries (some older SVG libraries) show the light colours only; `data-theme` is read on the drawing’s own root (a page’s theme toggle on `<html>` reaches an inlined drawing through the page’s `--token` values instead), and a drawing nested in another with the same scope follows the outer one’s mode.

## Text

SVG neither measures nor wraps text, and an `<img>` cannot load a web font, so the faces are system stacks (`SANS`, `MONO`) and widths come from a per-character table measured in a browser (the widest of the common system faces):

- `text_width(text, size, face="sans", weight=400)`; backticked spans count as monospace at `CODE_EM` of the size, an accented letter as its base letter, a Chinese, Japanese or Korean character as one em, an emoji as 1.27 em. Faces: `sans`, `serif`, `mono`, and `sans-i` / `serif-i` for italic.
- `wrap(text, width, size)`: greedy word wrap that avoids a one-word last line when a slightly narrower measure can, and breaks words wider than the column.
- `wrap_path` and `wrap_name`: monospace paths and identifiers, broken only at `/`, `_`, `-`, `.`.
- `fit_size(text, width, size)`: the largest size, down to a floor, at which the text fits; `caps=True` measures a tracked capitals label (`caps_width`).
- `esc(text)`: XML escaping that also drops the characters XML 1.0 forbids.

Used by [opsward](https://github.com/addaix/opsward)’s primitive cards.

## Figures

Four small figures drawn on the two parts above. Each takes data and returns one SVG string, 360 px wide unless you say otherwise, so labels stay readable on a phone:

|                                                                                                     |                                                                                                     |
|-----------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| ![A status map](https://raw.githubusercontent.com/addaix/svgtype/main/misc/docs/figures/status.svg) | ![A timeline](https://raw.githubusercontent.com/addaix/svgtype/main/misc/docs/figures/timeline.svg) |
| ![A bar chart](https://raw.githubusercontent.com/addaix/svgtype/main/misc/docs/figures/bars.svg)    | ![A line chart](https://raw.githubusercontent.com/addaix/svgtype/main/misc/docs/figures/lines.svg)  |
```python
from svgtype import bar_chart, line_chart, status_map, timeline

status_map(
    [("Parser", "done", "https://example.org/1"), ("Deploy", "blocked")],
    title="Release",
)
timeline([("2026-03-01", "2026-03-09", "Build"), ("2026-03-10", "Ship")])
bar_chart([("north", 25), ("west", -6)], unit="items", reference=(20, "target"))
line_chart(
    {
        "measured": [("2026-01-01", 52), ("2026-01-12", 31)],
        "target": [("2026-01-01", 40), ("2026-01-06", 30), ("2026-01-12", 30)],
    },
    steps=["target"],
    bands=[("2026-01-04", "2026-01-06", "holiday")],
)
```

- **Never colour alone.** A state has a glyph and its word; a series has a stroke style (at most three in one chart, which is what can be told apart).
- **To scale.** A timeline and a line chart share one time axis; bars start at zero; there is one value axis.
- **For readers who do not see it.** The data is also written in the drawing’s `<desc>`.
- **No script.** A link in a status map works where the SVG is inlined or opened alone; a browser does not follow links inside an `<img>`.

Every figure takes `title`, `width` and `style_block`’s `scope`, `tokens`, `rules` and `var_prefix`. `STATES` maps a state to its token and glyph: pass `states=` to name your own. Data a figure cannot draw honestly (a value that is not a finite number, a span that ends before it starts, numbers and dates on one axis) is a `ValueError` that names it.

## License

MIT. Icons are not part of this package.


# api.html.md

# API reference

| [`svgtype`](_autosummary/svgtype.html.md#module-svgtype)   | Theme and typeset self-contained SVG drawings, with the standard library only.   |
|---------------------------------------------------------------------------|----------------------------------------------------------------------------------|


# _autosummary/svgtype.html.md

# svgtype

Theme and typeset self-contained SVG drawings, with the standard library only.

An SVG that must look right as an `<img>` in a README, inline in a page, and opened
alone, in light and in dark, needs two things a drawing library does not give:

- **a scoped, themable** `<style>`: [`style_block()`](_autosummary/svgtype.html.md#svgtype.style_block) writes every rule under the
  root’s class, each colour as `var(--token, #hex)` (the host page’s tokens win; the
  hex applies alone), dark mode by `prefers-color-scheme` and by `data-theme` on the
  root. The token table (`TOKENS`) and the class rules (`RULES`) are passed
  in; [`merge_themes()`](_autosummary/svgtype.html.md#svgtype.merge_themes) adds tokens to a theme.
- **text laid out in advance**, since SVG neither measures nor wraps: [`text_width()`](_autosummary/svgtype.html.md#svgtype.text_width)
  from a measured per-character table, [`wrap()`](_autosummary/svgtype.html.md#svgtype.wrap), [`wrap_path()`](_autosummary/svgtype.html.md#svgtype.wrap_path),
  [`wrap_name()`](_autosummary/svgtype.html.md#svgtype.wrap_name), [`fit_size()`](_autosummary/svgtype.html.md#svgtype.fit_size); and [`esc()`](_autosummary/svgtype.html.md#svgtype.esc) for XML-safe text.

And four figures drawn on both: [`status_map()`](_autosummary/svgtype.html.md#svgtype.status_map), [`timeline()`](_autosummary/svgtype.html.md#svgtype.timeline), [`bar_chart()`](_autosummary/svgtype.html.md#svgtype.bar_chart),
[`line_chart()`](_autosummary/svgtype.html.md#svgtype.line_chart).

```pycon
>>> svg = (f'<svg xmlns="http://www.w3.org/2000/svg" class="fig">{style_block("fig")}'
...        f'<text class="fg" x="0" y="12">{esc("a < b")}</text></svg>')
>>> '.fig .fg{fill:var(--fg, #17181b)}' in svg and 'a &lt; b' in svg
True
```

### Functions

| [`bar_chart`](_autosummary/svgtype.html.md#svgtype.bar_chart)(rows, \*[, title, unit, reference, ...])   | Horizontal bars from one zero line: `rows` are `(label, value)`, in your order.                      |
|-------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| [`caps_width`](_autosummary/svgtype.html.md#svgtype.caps_width)(text, size)                               | Width of `text` set as a capitals label: bold capitals tracked by `CAPS_TRACK`.                      |
| [`char_widths`](_autosummary/svgtype.html.md#svgtype.char_widths)()                                        | The measured table: face key (`sans`, `sans-bold`, `serif-italic`...) to character to advance in em. |
| [`esc`](_autosummary/svgtype.html.md#svgtype.esc)(s)                                               | Escape for XML text or attributes, dropping characters XML 1.0 forbids.                              |
| [`fit_size`](_autosummary/svgtype.html.md#svgtype.fit_size)(text, width, size, \*[, face, ...])         | The largest size up to `size` (down to `floor` of it) at which `text` fits.                          |
| [`line_chart`](_autosummary/svgtype.html.md#svgtype.line_chart)(series, \*[, title, unit, steps, ...])    | One to three series on one scale: `{name: [(x, value), ...]}`.                                       |
| [`merge_themes`](_autosummary/svgtype.html.md#svgtype.merge_themes)(\*themes)                               | Merge themes mode by mode, later ones winning; each must be a whole theme.                           |
| [`status_map`](_autosummary/svgtype.html.md#svgtype.status_map)(items, \*[, title, states, width, ...])   | Items and the state each is in: `(label, state)` or `(label, state, link)`.                          |
| [`style_block`](_autosummary/svgtype.html.md#svgtype.style_block)(scope, \*[, tokens, rules, ...])         | The `<style>` element for a drawing whose root has `class="{scope}"`.                                |
| [`text_width`](_autosummary/svgtype.html.md#svgtype.text_width)(text, size[, face, weight])               | Estimated rendered width; backticked spans count as mono at `CODE_EM`.                               |
| [`timeline`](_autosummary/svgtype.html.md#svgtype.timeline)(events, \*[, title, when, width, ...])      | Dated events and spans on one time axis: `(when, label)` or `(start, end, label)`.                   |
| [`wrap`](_autosummary/svgtype.html.md#svgtype.wrap)(text, width, size[, face, weight])              | Greedy word wrap that avoids a one-word last line when a narrower measure can.                       |
| [`wrap_name`](_autosummary/svgtype.html.md#svgtype.wrap_name)(name, width, size)                         | Wrap a monospace identifier, breaking only after `_`, `-`, `.` or `/`.                               |
| [`wrap_path`](_autosummary/svgtype.html.md#svgtype.wrap_path)(path, width, size)                         | Wrap a monospace path list, breaking only after `/` or a space.                                      |

### svgtype.bar_chart(rows, `*`, title='', unit='', reference=None, number=None, width=360, scope='fig', tokens={'dark': {'bad': '#eb6263', 'bg': '#121315', 'border': '#2b2c31', 'busy': '#338ced', 'chip': '#191a1d', 'fg': '#ececef', 'good': '#0aac23', 'mut': '#a3a4ae', 'series1': '#338ced', 'series2': '#e76624', 'series3': '#00a888', 'soft': '#1c1d21', 'strong': '#6e6f7a', 'warn': '#fbb315'}, 'light': {'bad': '#c93030', 'bg': '#fcfcfb', 'border': '#e3e3e7', 'busy': '#257de0', 'chip': '#ffffff', 'fg': '#17181b', 'good': '#0a8a1c', 'mut': '#5c5d66', 'series1': '#257de0', 'series2': '#f47230', 'series3': '#00b894', 'soft': '#f1f1f3', 'strong': '#8b8c96', 'warn': '#a86200'}}, rules={'.band': {'fill': '$strong', 'fill-opacity': '0.18'}, '.cardf': {'fill': '$bg'}, '.f-series1': {'fill': '$series1'}, '.f-series2': {'fill': '$series2'}, '.f-series3': {'fill': '$series3'}, '.fg': {'fill': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.rim': {'paint-order': 'stroke', 'stroke': '$bg', 'stroke-width': '3'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.s-bad': {'fill': 'none', 'stroke': '$bad', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-busy': {'fill': 'none', 'stroke': '$busy', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-good': {'fill': 'none', 'stroke': '$good', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series1': {'fill': 'none', 'stroke': '$series1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series2': {'fill': 'none', 'stroke': '$series2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series3': {'fill': 'none', 'stroke': '$series3', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-strong': {'fill': 'none', 'stroke': '$strong', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-warn': {'fill': 'none', 'stroke': '$warn', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}, var_prefix='')

Horizontal bars from one zero line: `rows` are `(label, value)`, in your order.

Each bar has its value at its end; a negative one runs to the left. `unit` is written
once, under the title. `reference` is `(value, name)`: a limit or a target, drawn as
a dashed line across the bars. `number` writes a value; without it, values that
differ read differently.

```pycon
>>> svg = bar_chart([("north", 25), ("south", 4)], unit="items", reference=(20, "target"))
>>> "target: 20" in svg and svg.count('class="f-series1"')
2
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### svgtype.caps_width(text, size)

Width of `text` set as a capitals label: bold capitals tracked by `CAPS_TRACK`.

The tracking follows every letter, the last one too (as SVG’s `letter-spacing` does).

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

### svgtype.char_widths()

The measured table: face key (`sans`, `sans-bold`, `serif-italic`…) to
character to advance in em.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### svgtype.esc(s)

Escape for XML text or attributes, dropping characters XML 1.0 forbids.

```pycon
>>> esc('<a href="x">&\x07</a>')
'&lt;a href=&quot;x&quot;&gt;&amp;&lt;/a&gt;'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### svgtype.fit_size(text, width, size, `*`, face='mono', weight=700, floor=0.6, caps=False)

The largest size up to `size` (down to `floor` of it) at which `text` fits.

`caps=True` measures it as a capitals label ([`caps_width()`](_autosummary/svgtype.html.md#svgtype.caps_width)), whose width is
not `text_width`’s.

```pycon
>>> fit_size("abcdef", 200, 10, caps=True)
10
>>> fit_size("abcdef", 20, 10, caps=True) < 10
True
```

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

### svgtype.line_chart(series, `*`, title='', unit='', steps=(), bands=(), include=(), when=None, number=None, width=360, plot_height=160, scope='fig', tokens={'dark': {'bad': '#eb6263', 'bg': '#121315', 'border': '#2b2c31', 'busy': '#338ced', 'chip': '#191a1d', 'fg': '#ececef', 'good': '#0aac23', 'mut': '#a3a4ae', 'series1': '#338ced', 'series2': '#e76624', 'series3': '#00a888', 'soft': '#1c1d21', 'strong': '#6e6f7a', 'warn': '#fbb315'}, 'light': {'bad': '#c93030', 'bg': '#fcfcfb', 'border': '#e3e3e7', 'busy': '#257de0', 'chip': '#ffffff', 'fg': '#17181b', 'good': '#0a8a1c', 'mut': '#5c5d66', 'series1': '#257de0', 'series2': '#f47230', 'series3': '#00b894', 'soft': '#f1f1f3', 'strong': '#8b8c96', 'warn': '#a86200'}}, rules={'.band': {'fill': '$strong', 'fill-opacity': '0.18'}, '.cardf': {'fill': '$bg'}, '.f-series1': {'fill': '$series1'}, '.f-series2': {'fill': '$series2'}, '.f-series3': {'fill': '$series3'}, '.fg': {'fill': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.rim': {'paint-order': 'stroke', 'stroke': '$bg', 'stroke-width': '3'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.s-bad': {'fill': 'none', 'stroke': '$bad', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-busy': {'fill': 'none', 'stroke': '$busy', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-good': {'fill': 'none', 'stroke': '$good', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series1': {'fill': 'none', 'stroke': '$series1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series2': {'fill': 'none', 'stroke': '$series2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series3': {'fill': 'none', 'stroke': '$series3', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-strong': {'fill': 'none', 'stroke': '$strong', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-warn': {'fill': 'none', 'stroke': '$warn', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}, var_prefix='')

One to three series on one scale: `{name: [(x, value), ...]}`.

`x` is a number or a time, as in [`timeline()`](_autosummary/svgtype.html.md#svgtype.timeline). A value of `None` breaks the
line. The series named in `steps` hold each value until the next one (a target that
is reset: the change is a vertical step). `bands` are `(start, end, label)`: shaded
intervals. `include` names values the scale must reach whatever the data, such as `0`
for a share, so a small change does not fill the chart. `number` writes a value, on the
scale and at a line’s ends; without it, as many decimals as the scale needs. Each series
has a stroke style of its own, shown beside its name.

```pycon
>>> svg = line_chart(
...     {"measured": [("2026-01-01", 5), ("2026-01-09", 3)],
...      "target": [("2026-01-01", 4), ("2026-01-05", 2), ("2026-01-09", 2)]},
...     steps=["target"], bands=[("2026-01-03", "2026-01-05", "holiday")])
>>> 'stroke-dasharray="6 4"' in svg and "holiday" in svg
True
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### svgtype.merge_themes(\*themes)

Merge themes mode by mode, later ones winning; each must be a whole theme.

```pycon
>>> merge_themes(TOKENS, {"light": {"fg": "#000"}, "dark": {"fg": "#fff"}})["dark"]["fg"]
'#fff'
```

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### svgtype.status_map(items, `*`, title='', states={'blocked': ('bad', 'M4 4l8 8M12 4l-8 8'), 'done': ('good', 'M3 8.5 6.5 12 13 4.5'), 'running': ('busy', 'M5 3 12.5 8 5 13Z'), 'todo': ('strong', 'M8 3a5 5 0 1 0 .01 0'), 'waiting': ('warn', 'M8 2a6 6 0 1 0 .01 0M8 5v3.4l2.4 1.4')}, width=360, scope='fig', tokens={'dark': {'bad': '#eb6263', 'bg': '#121315', 'border': '#2b2c31', 'busy': '#338ced', 'chip': '#191a1d', 'fg': '#ececef', 'good': '#0aac23', 'mut': '#a3a4ae', 'series1': '#338ced', 'series2': '#e76624', 'series3': '#00a888', 'soft': '#1c1d21', 'strong': '#6e6f7a', 'warn': '#fbb315'}, 'light': {'bad': '#c93030', 'bg': '#fcfcfb', 'border': '#e3e3e7', 'busy': '#257de0', 'chip': '#ffffff', 'fg': '#17181b', 'good': '#0a8a1c', 'mut': '#5c5d66', 'series1': '#257de0', 'series2': '#f47230', 'series3': '#00b894', 'soft': '#f1f1f3', 'strong': '#8b8c96', 'warn': '#a86200'}}, rules={'.band': {'fill': '$strong', 'fill-opacity': '0.18'}, '.cardf': {'fill': '$bg'}, '.f-series1': {'fill': '$series1'}, '.f-series2': {'fill': '$series2'}, '.f-series3': {'fill': '$series3'}, '.fg': {'fill': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.rim': {'paint-order': 'stroke', 'stroke': '$bg', 'stroke-width': '3'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.s-bad': {'fill': 'none', 'stroke': '$bad', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-busy': {'fill': 'none', 'stroke': '$busy', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-good': {'fill': 'none', 'stroke': '$good', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series1': {'fill': 'none', 'stroke': '$series1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series2': {'fill': 'none', 'stroke': '$series2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series3': {'fill': 'none', 'stroke': '$series3', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-strong': {'fill': 'none', 'stroke': '$strong', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-warn': {'fill': 'none', 'stroke': '$warn', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}, var_prefix='')

Items and the state each is in: `(label, state)` or `(label, state, link)`.

Each row has the state’s glyph, the label, and the state’s word; a count of each state
is written on top. `states` maps a state to its token and glyph (`STATES`); the
token is any of the theme’s, and the glyph is stroked in its colour.

```pycon
>>> svg = status_map([("Docs", "done", "https://example.org/docs")])
>>> '<a href="https://example.org/docs">' in svg
True
>>> status_map([("Docs", "finished")])
Traceback (most recent call last):
  ...
ValueError: 'Docs' has the state 'finished'; states: done, running, waiting, blocked, todo
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### svgtype.style_block(scope, `*`, tokens={'dark': {'bg': '#121315', 'border': '#2b2c31', 'chip': '#191a1d', 'fg': '#ececef', 'mut': '#a3a4ae', 'soft': '#1c1d21', 'strong': '#6e6f7a'}, 'light': {'bg': '#fcfcfb', 'border': '#e3e3e7', 'chip': '#ffffff', 'fg': '#17181b', 'mut': '#5c5d66', 'soft': '#f1f1f3', 'strong': '#8b8c96'}}, rules={'.arrow': {'fill': '$strong'}, '.card': {'fill': '$bg', 'stroke': '$border'}, '.cardf': {'fill': '$bg'}, '.chip': {'fill': '$chip', 'stroke': '$border'}, '.dashb': {'fill': 'none', 'stroke': '$strong'}, '.fg': {'fill': '$fg'}, '.ico': {'fill': 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2'}, '.ico.fgs': {'stroke': '$fg'}, '.ico.muts': {'stroke': '$mut'}, '.ico.oninks': {'stroke': '$bg'}, '.ink': {'fill': '$fg'}, '.inks': {'stroke': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.muts': {'stroke': '$mut'}, '.onink': {'fill': '$bg'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.sans': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}, '.soft': {'fill': '$soft'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}, var_prefix='')

The `<style>` element for a drawing whose root has `class="{scope}"`.

`var_prefix` names the custom properties `--{var_prefix}{token}`. The default,
`""` (no prefix), is for drawings meant to share their page’s token names (a document whose
figures follow its theme); a prefix (`"fig-"`) keeps a page’s own `--bg` from
restyling the drawing by accident. `None` writes bare colours, for renderers that do
not support custom properties.

The dark blocks repeat the rules from the first one that uses a token, in order, so a
later rule still wins over an earlier one in dark as it does in light.

```pycon
>>> css = style_block("s", tokens={"light": {"a": "#111"}, "dark": {"a": "#eee"}},
...                   rules={".x": {"fill": "$a", "stroke": "none"}}, var_prefix=None)
>>> css
'<style>.s .x{fill:#111;stroke:none}@media (prefers-color-scheme:dark){.s:where(:not([data-theme="light"])) .x{fill:#eee;stroke:none}}.s:where([data-theme="dark"]) .x{fill:#eee;stroke:none}</style>'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### svgtype.text_width(text, size, face='sans', weight=400)

Estimated rendered width; backticked spans count as mono at `CODE_EM`.

```pycon
>>> text_width("abc", 10, "mono") == 3 * MONO_ADVANCE * 10
True
>>> text_width("WWW", 10) > text_width("iii", 10)
True
```

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

### svgtype.timeline(events, `*`, title='', when=None, width=360, scope='fig', tokens={'dark': {'bad': '#eb6263', 'bg': '#121315', 'border': '#2b2c31', 'busy': '#338ced', 'chip': '#191a1d', 'fg': '#ececef', 'good': '#0aac23', 'mut': '#a3a4ae', 'series1': '#338ced', 'series2': '#e76624', 'series3': '#00a888', 'soft': '#1c1d21', 'strong': '#6e6f7a', 'warn': '#fbb315'}, 'light': {'bad': '#c93030', 'bg': '#fcfcfb', 'border': '#e3e3e7', 'busy': '#257de0', 'chip': '#ffffff', 'fg': '#17181b', 'good': '#0a8a1c', 'mut': '#5c5d66', 'series1': '#257de0', 'series2': '#f47230', 'series3': '#00b894', 'soft': '#f1f1f3', 'strong': '#8b8c96', 'warn': '#a86200'}}, rules={'.band': {'fill': '$strong', 'fill-opacity': '0.18'}, '.cardf': {'fill': '$bg'}, '.f-series1': {'fill': '$series1'}, '.f-series2': {'fill': '$series2'}, '.f-series3': {'fill': '$series3'}, '.fg': {'fill': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.rim': {'paint-order': 'stroke', 'stroke': '$bg', 'stroke-width': '3'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.s-bad': {'fill': 'none', 'stroke': '$bad', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-busy': {'fill': 'none', 'stroke': '$busy', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-good': {'fill': 'none', 'stroke': '$good', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series1': {'fill': 'none', 'stroke': '$series1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series2': {'fill': 'none', 'stroke': '$series2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series3': {'fill': 'none', 'stroke': '$series3', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-strong': {'fill': 'none', 'stroke': '$strong', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-warn': {'fill': 'none', 'stroke': '$warn', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}, var_prefix='')

Dated events and spans on one time axis: `(when, label)` or `(start, end, label)`.

Drawn to scale, first start first: an event is a dot, a span a bar. A time is a
`date`, a `datetime`, ISO text, or a number; one that names no zone is read as UTC.
A bare date is the start of its day, so a span drawn through the end of a day ends on
the next one. `when` writes an instant (seconds since 1970, or the number given).

```pycon
>>> svg = timeline([("2026-03-01", "2026-03-09", "Build"), ("2026-03-10", "Ship")])
>>> "2026-03-01 to 2026-03-09" in svg
True
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### svgtype.wrap(text, width, size, face='sans', weight=400)

Greedy word wrap that avoids a one-word last line when a narrower measure can.

```pycon
>>> wrap("one two three", 1000, 10)
['one two three']
>>> all(text_width(x, 15) <= 100 for x in wrap("w" * 60, 100, 15))
True
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### svgtype.wrap_name(name, width, size)

Wrap a monospace identifier, breaking only after `_`, `-`, `.` or `/`.

```pycon
>>> wrap_name("prior_art_nudge.py", 103, 13.5)
['prior_art_', 'nudge.py']
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### svgtype.wrap_path(path, width, size)

Wrap a monospace path list, breaking only after `/` or a space.

```pycon
>>> wrap_path("a/b/c d/e", 1000, 10)
['a/b/c d/e']
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### Modules

| [`escape`](_autosummary/svgtype.escape.html.md#module-svgtype.escape)   | Escape text for XML, dropping the characters XML 1.0 forbids.                                 |
|---------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------|
| [`figures`](_autosummary/svgtype.figures.html.md#module-svgtype.figures) | Small figures on the shared style block: a status map, a timeline, a bar chart, a line chart. |
| [`style`](_autosummary/svgtype.style.html.md#module-svgtype.style)     | Scoped, themable `<style>` blocks for self-contained SVG drawings.                            |
| [`text`](_autosummary/svgtype.text.html.md#module-svgtype.text)       | Measure and wrap text for SVG, which neither measures nor wraps it.                           |


# _autosummary/svgtype.escape.html.md

# svgtype.escape

Escape text for XML, dropping the characters XML 1.0 forbids.

`html.escape` alone leaves control characters and lone surrogates in place, and one of
them makes a whole SVG fail to parse; [`esc()`](_autosummary/svgtype.escape.html.md#svgtype.escape.esc) drops them first.

### Functions

| [`esc`](_autosummary/svgtype.escape.html.md#svgtype.escape.esc)(s)   | Escape for XML text or attributes, dropping characters XML 1.0 forbids.   |
|-----------------------------------------------------------|---------------------------------------------------------------------------|

### svgtype.escape.esc(s)

Escape for XML text or attributes, dropping characters XML 1.0 forbids.

```pycon
>>> esc('<a href="x">&\x07</a>')
'&lt;a href=&quot;x&quot;&gt;&amp;&lt;/a&gt;'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)


# _autosummary/svgtype.figures.html.md

# svgtype.figures

Small figures on the shared style block: a status map, a timeline, a bar chart, a line chart.

Each function takes data and returns one self-contained SVG string: no script, colours as
`var(--token, #hex)` in light and dark ([`svgtype.style.style_block()`](_autosummary/svgtype.style.html.md#svgtype.style.style_block)), text wrapped
in advance to a phone’s width by default. So one string works inlined in a page, as an
`<img>`, and opened alone.

- [`status_map()`](_autosummary/svgtype.figures.html.md#svgtype.figures.status_map): items and the state each is in.
- [`timeline()`](_autosummary/svgtype.figures.html.md#svgtype.figures.timeline): dated events and spans, to scale on one time axis.
- [`bar_chart()`](_autosummary/svgtype.figures.html.md#svgtype.figures.bar_chart): labels and values, from one zero line.
- [`line_chart()`](_autosummary/svgtype.figures.html.md#svgtype.figures.line_chart): values over time or over a number, with shaded intervals.

Colour never carries a meaning alone: a state has a glyph and its word, a line its stroke
style. [`FIGURE_TOKENS`](_autosummary/svgtype.figures.html.md#svgtype.figures.FIGURE_TOKENS), [`FIGURE_RULES`](_autosummary/svgtype.figures.html.md#svgtype.figures.FIGURE_RULES) and [`STATES`](_autosummary/svgtype.figures.html.md#svgtype.figures.STATES) are the tables they
draw from; pass your own to restyle or to name other states.

```pycon
>>> svg = status_map([("Tests", "done"), ("Deploy", "blocked")], title="Release")
>>> svg.startswith("<svg") and "1 done, 1 blocked" in svg
True
```

### Module Attributes

| [`When`](_autosummary/svgtype.figures.html.md#svgtype.figures.When)          | a number, a date, or an ISO date or time as text.                        |
|----------------------------------------------------------------|--------------------------------------------------------------------------|
| [`FIGURE_TOKENS`](_autosummary/svgtype.figures.html.md#svgtype.figures.FIGURE_TOKENS) | three series, four states.                                               |
| [`FIGURE_RULES`](_autosummary/svgtype.figures.html.md#svgtype.figures.FIGURE_RULES)  | one filled with the ground's colour would not show.                      |
| [`STATES`](_autosummary/svgtype.figures.html.md#svgtype.figures.STATES)        | State to its token and its glyph, drawn as strokes on a 16 by 16 square. |
| [`DASHES`](_autosummary/svgtype.figures.html.md#svgtype.figures.DASHES)        | told apart without colour.                                               |

### Functions

| [`bar_chart`](_autosummary/svgtype.figures.html.md#svgtype.figures.bar_chart)(rows, \*[, title, unit, reference, ...])   | Horizontal bars from one zero line: `rows` are `(label, value)`, in your order.    |
|-------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------|
| [`line_chart`](_autosummary/svgtype.figures.html.md#svgtype.figures.line_chart)(series, \*[, title, unit, steps, ...])    | One to three series on one scale: `{name: [(x, value), ...]}`.                     |
| [`status_map`](_autosummary/svgtype.figures.html.md#svgtype.figures.status_map)(items, \*[, title, states, width, ...])   | Items and the state each is in: `(label, state)` or `(label, state, link)`.        |
| [`timeline`](_autosummary/svgtype.figures.html.md#svgtype.figures.timeline)(events, \*[, title, when, width, ...])      | Dated events and spans on one time axis: `(when, label)` or `(start, end, label)`. |

### svgtype.figures.DASHES *= ('', '6 4', '1.5 4')*

told apart without colour.

* **Type:**
  The stroke of each series of a line chart, in order

### svgtype.figures.FIGURE_RULES *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]]* *= {'.band': {'fill': '$strong', 'fill-opacity': '0.18'}, '.cardf': {'fill': '$bg'}, '.f-series1': {'fill': '$series1'}, '.f-series2': {'fill': '$series2'}, '.f-series3': {'fill': '$series3'}, '.fg': {'fill': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.rim': {'paint-order': 'stroke', 'stroke': '$bg', 'stroke-width': '3'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.s-bad': {'fill': 'none', 'stroke': '$bad', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-busy': {'fill': 'none', 'stroke': '$busy', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-good': {'fill': 'none', 'stroke': '$good', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series1': {'fill': 'none', 'stroke': '$series1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series2': {'fill': 'none', 'stroke': '$series2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series3': {'fill': 'none', 'stroke': '$series3', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-strong': {'fill': 'none', 'stroke': '$strong', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-warn': {'fill': 'none', 'stroke': '$warn', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}*

one filled with the ground’s
colour would not show.

* **Type:**
  The classes the figures use. A band has a fill of its own

### svgtype.figures.FIGURE_TOKENS *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]]* *= {'dark': {'bad': '#eb6263', 'bg': '#121315', 'border': '#2b2c31', 'busy': '#338ced', 'chip': '#191a1d', 'fg': '#ececef', 'good': '#0aac23', 'mut': '#a3a4ae', 'series1': '#338ced', 'series2': '#e76624', 'series3': '#00a888', 'soft': '#1c1d21', 'strong': '#6e6f7a', 'warn': '#fbb315'}, 'light': {'bad': '#c93030', 'bg': '#fcfcfb', 'border': '#e3e3e7', 'busy': '#257de0', 'chip': '#ffffff', 'fg': '#17181b', 'good': '#0a8a1c', 'mut': '#5c5d66', 'series1': '#257de0', 'series2': '#f47230', 'series3': '#00b894', 'soft': '#f1f1f3', 'strong': '#8b8c96', 'warn': '#a86200'}}*

three series, four states.

* **Type:**
  [`TOKENS`](_autosummary/svgtype.style.html.md#svgtype.style.TOKENS) and the colours of the marks

### svgtype.figures.STATES *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]]* *= {'blocked': ('bad', 'M4 4l8 8M12 4l-8 8'), 'done': ('good', 'M3 8.5 6.5 12 13 4.5'), 'running': ('busy', 'M5 3 12.5 8 5 13Z'), 'todo': ('strong', 'M8 3a5 5 0 1 0 .01 0'), 'waiting': ('warn', 'M8 2a6 6 0 1 0 .01 0M8 5v3.4l2.4 1.4')}*

State to its token and its glyph, drawn as strokes on a 16 by 16 square. The shapes
differ as much as the colours do.

### svgtype.figures.When

a number, a date, or an ISO date or time as text.

* **Type:**
  A point on an axis

alias of [`float`](https://docs.python.org/3/builtins/functions.html#float) | [`date`](https://docs.python.org/3/library/datetime.html#datetime.date) | [`datetime`](https://docs.python.org/3/library/datetime.html#datetime.datetime) | [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### svgtype.figures.bar_chart(rows, `*`, title='', unit='', reference=None, number=None, width=360, scope='fig', tokens={'dark': {'bad': '#eb6263', 'bg': '#121315', 'border': '#2b2c31', 'busy': '#338ced', 'chip': '#191a1d', 'fg': '#ececef', 'good': '#0aac23', 'mut': '#a3a4ae', 'series1': '#338ced', 'series2': '#e76624', 'series3': '#00a888', 'soft': '#1c1d21', 'strong': '#6e6f7a', 'warn': '#fbb315'}, 'light': {'bad': '#c93030', 'bg': '#fcfcfb', 'border': '#e3e3e7', 'busy': '#257de0', 'chip': '#ffffff', 'fg': '#17181b', 'good': '#0a8a1c', 'mut': '#5c5d66', 'series1': '#257de0', 'series2': '#f47230', 'series3': '#00b894', 'soft': '#f1f1f3', 'strong': '#8b8c96', 'warn': '#a86200'}}, rules={'.band': {'fill': '$strong', 'fill-opacity': '0.18'}, '.cardf': {'fill': '$bg'}, '.f-series1': {'fill': '$series1'}, '.f-series2': {'fill': '$series2'}, '.f-series3': {'fill': '$series3'}, '.fg': {'fill': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.rim': {'paint-order': 'stroke', 'stroke': '$bg', 'stroke-width': '3'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.s-bad': {'fill': 'none', 'stroke': '$bad', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-busy': {'fill': 'none', 'stroke': '$busy', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-good': {'fill': 'none', 'stroke': '$good', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series1': {'fill': 'none', 'stroke': '$series1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series2': {'fill': 'none', 'stroke': '$series2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series3': {'fill': 'none', 'stroke': '$series3', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-strong': {'fill': 'none', 'stroke': '$strong', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-warn': {'fill': 'none', 'stroke': '$warn', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}, var_prefix='')

Horizontal bars from one zero line: `rows` are `(label, value)`, in your order.

Each bar has its value at its end; a negative one runs to the left. `unit` is written
once, under the title. `reference` is `(value, name)`: a limit or a target, drawn as
a dashed line across the bars. `number` writes a value; without it, values that
differ read differently.

```pycon
>>> svg = bar_chart([("north", 25), ("south", 4)], unit="items", reference=(20, "target"))
>>> "target: 20" in svg and svg.count('class="f-series1"')
2
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### svgtype.figures.line_chart(series, `*`, title='', unit='', steps=(), bands=(), include=(), when=None, number=None, width=360, plot_height=160, scope='fig', tokens={'dark': {'bad': '#eb6263', 'bg': '#121315', 'border': '#2b2c31', 'busy': '#338ced', 'chip': '#191a1d', 'fg': '#ececef', 'good': '#0aac23', 'mut': '#a3a4ae', 'series1': '#338ced', 'series2': '#e76624', 'series3': '#00a888', 'soft': '#1c1d21', 'strong': '#6e6f7a', 'warn': '#fbb315'}, 'light': {'bad': '#c93030', 'bg': '#fcfcfb', 'border': '#e3e3e7', 'busy': '#257de0', 'chip': '#ffffff', 'fg': '#17181b', 'good': '#0a8a1c', 'mut': '#5c5d66', 'series1': '#257de0', 'series2': '#f47230', 'series3': '#00b894', 'soft': '#f1f1f3', 'strong': '#8b8c96', 'warn': '#a86200'}}, rules={'.band': {'fill': '$strong', 'fill-opacity': '0.18'}, '.cardf': {'fill': '$bg'}, '.f-series1': {'fill': '$series1'}, '.f-series2': {'fill': '$series2'}, '.f-series3': {'fill': '$series3'}, '.fg': {'fill': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.rim': {'paint-order': 'stroke', 'stroke': '$bg', 'stroke-width': '3'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.s-bad': {'fill': 'none', 'stroke': '$bad', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-busy': {'fill': 'none', 'stroke': '$busy', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-good': {'fill': 'none', 'stroke': '$good', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series1': {'fill': 'none', 'stroke': '$series1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series2': {'fill': 'none', 'stroke': '$series2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series3': {'fill': 'none', 'stroke': '$series3', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-strong': {'fill': 'none', 'stroke': '$strong', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-warn': {'fill': 'none', 'stroke': '$warn', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}, var_prefix='')

One to three series on one scale: `{name: [(x, value), ...]}`.

`x` is a number or a time, as in [`timeline()`](_autosummary/svgtype.figures.html.md#svgtype.figures.timeline). A value of `None` breaks the
line. The series named in `steps` hold each value until the next one (a target that
is reset: the change is a vertical step). `bands` are `(start, end, label)`: shaded
intervals. `include` names values the scale must reach whatever the data, such as `0`
for a share, so a small change does not fill the chart. `number` writes a value, on the
scale and at a line’s ends; without it, as many decimals as the scale needs. Each series
has a stroke style of its own, shown beside its name.

```pycon
>>> svg = line_chart(
...     {"measured": [("2026-01-01", 5), ("2026-01-09", 3)],
...      "target": [("2026-01-01", 4), ("2026-01-05", 2), ("2026-01-09", 2)]},
...     steps=["target"], bands=[("2026-01-03", "2026-01-05", "holiday")])
>>> 'stroke-dasharray="6 4"' in svg and "holiday" in svg
True
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### svgtype.figures.status_map(items, `*`, title='', states={'blocked': ('bad', 'M4 4l8 8M12 4l-8 8'), 'done': ('good', 'M3 8.5 6.5 12 13 4.5'), 'running': ('busy', 'M5 3 12.5 8 5 13Z'), 'todo': ('strong', 'M8 3a5 5 0 1 0 .01 0'), 'waiting': ('warn', 'M8 2a6 6 0 1 0 .01 0M8 5v3.4l2.4 1.4')}, width=360, scope='fig', tokens={'dark': {'bad': '#eb6263', 'bg': '#121315', 'border': '#2b2c31', 'busy': '#338ced', 'chip': '#191a1d', 'fg': '#ececef', 'good': '#0aac23', 'mut': '#a3a4ae', 'series1': '#338ced', 'series2': '#e76624', 'series3': '#00a888', 'soft': '#1c1d21', 'strong': '#6e6f7a', 'warn': '#fbb315'}, 'light': {'bad': '#c93030', 'bg': '#fcfcfb', 'border': '#e3e3e7', 'busy': '#257de0', 'chip': '#ffffff', 'fg': '#17181b', 'good': '#0a8a1c', 'mut': '#5c5d66', 'series1': '#257de0', 'series2': '#f47230', 'series3': '#00b894', 'soft': '#f1f1f3', 'strong': '#8b8c96', 'warn': '#a86200'}}, rules={'.band': {'fill': '$strong', 'fill-opacity': '0.18'}, '.cardf': {'fill': '$bg'}, '.f-series1': {'fill': '$series1'}, '.f-series2': {'fill': '$series2'}, '.f-series3': {'fill': '$series3'}, '.fg': {'fill': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.rim': {'paint-order': 'stroke', 'stroke': '$bg', 'stroke-width': '3'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.s-bad': {'fill': 'none', 'stroke': '$bad', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-busy': {'fill': 'none', 'stroke': '$busy', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-good': {'fill': 'none', 'stroke': '$good', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series1': {'fill': 'none', 'stroke': '$series1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series2': {'fill': 'none', 'stroke': '$series2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series3': {'fill': 'none', 'stroke': '$series3', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-strong': {'fill': 'none', 'stroke': '$strong', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-warn': {'fill': 'none', 'stroke': '$warn', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}, var_prefix='')

Items and the state each is in: `(label, state)` or `(label, state, link)`.

Each row has the state’s glyph, the label, and the state’s word; a count of each state
is written on top. `states` maps a state to its token and glyph ([`STATES`](_autosummary/svgtype.figures.html.md#svgtype.figures.STATES)); the
token is any of the theme’s, and the glyph is stroked in its colour.

```pycon
>>> svg = status_map([("Docs", "done", "https://example.org/docs")])
>>> '<a href="https://example.org/docs">' in svg
True
>>> status_map([("Docs", "finished")])
Traceback (most recent call last):
  ...
ValueError: 'Docs' has the state 'finished'; states: done, running, waiting, blocked, todo
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### svgtype.figures.timeline(events, `*`, title='', when=None, width=360, scope='fig', tokens={'dark': {'bad': '#eb6263', 'bg': '#121315', 'border': '#2b2c31', 'busy': '#338ced', 'chip': '#191a1d', 'fg': '#ececef', 'good': '#0aac23', 'mut': '#a3a4ae', 'series1': '#338ced', 'series2': '#e76624', 'series3': '#00a888', 'soft': '#1c1d21', 'strong': '#6e6f7a', 'warn': '#fbb315'}, 'light': {'bad': '#c93030', 'bg': '#fcfcfb', 'border': '#e3e3e7', 'busy': '#257de0', 'chip': '#ffffff', 'fg': '#17181b', 'good': '#0a8a1c', 'mut': '#5c5d66', 'series1': '#257de0', 'series2': '#f47230', 'series3': '#00b894', 'soft': '#f1f1f3', 'strong': '#8b8c96', 'warn': '#a86200'}}, rules={'.band': {'fill': '$strong', 'fill-opacity': '0.18'}, '.cardf': {'fill': '$bg'}, '.f-series1': {'fill': '$series1'}, '.f-series2': {'fill': '$series2'}, '.f-series3': {'fill': '$series3'}, '.fg': {'fill': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.rim': {'paint-order': 'stroke', 'stroke': '$bg', 'stroke-width': '3'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.s-bad': {'fill': 'none', 'stroke': '$bad', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-busy': {'fill': 'none', 'stroke': '$busy', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-good': {'fill': 'none', 'stroke': '$good', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series1': {'fill': 'none', 'stroke': '$series1', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series2': {'fill': 'none', 'stroke': '$series2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-series3': {'fill': 'none', 'stroke': '$series3', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-strong': {'fill': 'none', 'stroke': '$strong', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.s-warn': {'fill': 'none', 'stroke': '$warn', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}, var_prefix='')

Dated events and spans on one time axis: `(when, label)` or `(start, end, label)`.

Drawn to scale, first start first: an event is a dot, a span a bar. A time is a
`date`, a `datetime`, ISO text, or a number; one that names no zone is read as UTC.
A bare date is the start of its day, so a span drawn through the end of a day ends on
the next one. `when` writes an instant (seconds since 1970, or the number given).

```pycon
>>> svg = timeline([("2026-03-01", "2026-03-09", "Build"), ("2026-03-10", "Ship")])
>>> "2026-03-01 to 2026-03-09" in svg
True
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)


# _autosummary/svgtype.style.html.md

# svgtype.style

Scoped, themable `<style>` blocks for self-contained SVG drawings.

A drawing carries its own `<style>`. [`style_block()`](_autosummary/svgtype.style.html.md#svgtype.style.style_block) writes it from two tables:

- **tokens**, a theme: `{"light": {name: colour}, "dark": {name: colour}}`, the same
  token names in both modes ([`TOKENS`](_autosummary/svgtype.style.html.md#svgtype.style.TOKENS), a neutral palette, is the default);
- **rules**: `{selector: {css property: value}}`, where a value `"$name"` refers to a
  token and is written `var(--{prefix}name, colour)`, and any other value is written
  as given ([`RULES`](_autosummary/svgtype.style.html.md#svgtype.style.RULES), a small class vocabulary, is the default).

Three properties hold for every block it writes:

- every rule is scoped under `.{scope}`, the root element’s class, so two drawings
  inlined in one page cannot restyle each other;
- a colour is `var(--token, #hex)`: inlined in a page that defines `--token`, the
  page wins (a document theme restyles figures drawn earlier); opened alone, or as an
  `<img>`, the hex applies;
- dark mode follows `prefers-color-scheme`, and an explicit `data-theme="dark"` or
  `data-theme="light"` on the root overrides it either way. The mode part of a selector
  sits in `:where()`, so light and dark rules have the same specificity and the rules
  keep the order they were given in, in both modes.

Two limits: `data-theme` is read on the drawing’s own root (a page’s theme toggle on
`<html>` reaches an inlined drawing through the page’s `--token` values instead), and
a drawing nested in another with the same scope follows the outer one’s mode.

```pycon
>>> css = style_block("fig")
>>> ".fig .fg{fill:var(--fg, #17181b)}" in css
True
>>> '.fig:where([data-theme="dark"]) .fg{fill:var(--fg, #ececef)}' in css
True
```

### Module Attributes

| [`Theme`](_autosummary/svgtype.style.html.md#svgtype.style.Theme)   | per mode (`light`, `dark`), token name to colour.                                                                                     |
|----------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------|
| [`Rules`](_autosummary/svgtype.style.html.md#svgtype.style.Rules)   | Selector (inside the scope) to `{css property: "$token" or a literal value}`.                                                         |
| [`TOKENS`](_autosummary/svgtype.style.html.md#svgtype.style.TOKENS)  | ground, text, muted text, hairline, strong line, chip fill, soft fill.                                                                |
| [`RULES`](_autosummary/svgtype.style.html.md#svgtype.style.RULES)   | A small class vocabulary written against [`TOKENS`](_autosummary/svgtype.style.html.md#svgtype.style.TOKENS) (ground, text, lines, chips, icons). |

### Functions

| [`merge_themes`](_autosummary/svgtype.style.html.md#svgtype.style.merge_themes)(\*themes)                       | Merge themes mode by mode, later ones winning; each must be a whole theme.   |
|-----------------------------------------------------------------------------------------------|------------------------------------------------------------------------------|
| [`style_block`](_autosummary/svgtype.style.html.md#svgtype.style.style_block)(scope, \*[, tokens, rules, ...]) | The `<style>` element for a drawing whose root has `class="{scope}"`.        |

### svgtype.style.RULES *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]]* *= {'.arrow': {'fill': '$strong'}, '.card': {'fill': '$bg', 'stroke': '$border'}, '.cardf': {'fill': '$bg'}, '.chip': {'fill': '$chip', 'stroke': '$border'}, '.dashb': {'fill': 'none', 'stroke': '$strong'}, '.fg': {'fill': '$fg'}, '.ico': {'fill': 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2'}, '.ico.fgs': {'stroke': '$fg'}, '.ico.muts': {'stroke': '$mut'}, '.ico.oninks': {'stroke': '$bg'}, '.ink': {'fill': '$fg'}, '.inks': {'stroke': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.muts': {'stroke': '$mut'}, '.onink': {'fill': '$bg'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.sans': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}, '.soft': {'fill': '$soft'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}*

A small class vocabulary written against [`TOKENS`](_autosummary/svgtype.style.html.md#svgtype.style.TOKENS) (ground, text, lines, chips,
icons). Pass your own, or extend it: `{**RULES, ".accent": {"fill": "$accent"}}`.

### svgtype.style.Rules

Selector (inside the scope) to `{css property: "$token" or a literal value}`.

alias of [`Mapping`](https://docs.python.org/3/library/typing.html#typing.Mapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Mapping`](https://docs.python.org/3/library/typing.html#typing.Mapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]]

### svgtype.style.TOKENS *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]]* *= {'dark': {'bg': '#121315', 'border': '#2b2c31', 'chip': '#191a1d', 'fg': '#ececef', 'mut': '#a3a4ae', 'soft': '#1c1d21', 'strong': '#6e6f7a'}, 'light': {'bg': '#fcfcfb', 'border': '#e3e3e7', 'chip': '#ffffff', 'fg': '#17181b', 'mut': '#5c5d66', 'soft': '#f1f1f3', 'strong': '#8b8c96'}}*

ground, text, muted text, hairline, strong line, chip fill,
soft fill. Muted text passes 5.4:1 on every fill; `strong` is for graphic lines (3:1).

* **Type:**
  Neutral tokens per mode

### svgtype.style.Theme

per mode (`light`, `dark`), token name to colour.

* **Type:**
  A theme

alias of [`Mapping`](https://docs.python.org/3/library/typing.html#typing.Mapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Mapping`](https://docs.python.org/3/library/typing.html#typing.Mapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]]

### svgtype.style.merge_themes(\*themes)

Merge themes mode by mode, later ones winning; each must be a whole theme.

```pycon
>>> merge_themes(TOKENS, {"light": {"fg": "#000"}, "dark": {"fg": "#fff"}})["dark"]["fg"]
'#fff'
```

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### svgtype.style.style_block(scope, `*`, tokens={'dark': {'bg': '#121315', 'border': '#2b2c31', 'chip': '#191a1d', 'fg': '#ececef', 'mut': '#a3a4ae', 'soft': '#1c1d21', 'strong': '#6e6f7a'}, 'light': {'bg': '#fcfcfb', 'border': '#e3e3e7', 'chip': '#ffffff', 'fg': '#17181b', 'mut': '#5c5d66', 'soft': '#f1f1f3', 'strong': '#8b8c96'}}, rules={'.arrow': {'fill': '$strong'}, '.card': {'fill': '$bg', 'stroke': '$border'}, '.cardf': {'fill': '$bg'}, '.chip': {'fill': '$chip', 'stroke': '$border'}, '.dashb': {'fill': 'none', 'stroke': '$strong'}, '.fg': {'fill': '$fg'}, '.ico': {'fill': 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2'}, '.ico.fgs': {'stroke': '$fg'}, '.ico.muts': {'stroke': '$mut'}, '.ico.oninks': {'stroke': '$bg'}, '.ink': {'fill': '$fg'}, '.inks': {'stroke': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.muts': {'stroke': '$mut'}, '.onink': {'fill': '$bg'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.sans': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}, '.soft': {'fill': '$soft'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}, var_prefix='')

The `<style>` element for a drawing whose root has `class="{scope}"`.

`var_prefix` names the custom properties `--{var_prefix}{token}`. The default,
`""` (no prefix), is for drawings meant to share their page’s token names (a document whose
figures follow its theme); a prefix (`"fig-"`) keeps a page’s own `--bg` from
restyling the drawing by accident. `None` writes bare colours, for renderers that do
not support custom properties.

The dark blocks repeat the rules from the first one that uses a token, in order, so a
later rule still wins over an earlier one in dark as it does in light.

```pycon
>>> css = style_block("s", tokens={"light": {"a": "#111"}, "dark": {"a": "#eee"}},
...                   rules={".x": {"fill": "$a", "stroke": "none"}}, var_prefix=None)
>>> css
'<style>.s .x{fill:#111;stroke:none}@media (prefers-color-scheme:dark){.s:where(:not([data-theme="light"])) .x{fill:#eee;stroke:none}}.s:where([data-theme="dark"]) .x{fill:#eee;stroke:none}</style>'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)


# _autosummary/svgtype.text.html.md

# svgtype.text

Measure and wrap text for SVG, which neither measures nor wraps it.

The drawing must lay text out before a browser sees it, with no font file and no
renderer: [`text_width()`](_autosummary/svgtype.text.html.md#svgtype.text.text_width) estimates a string’s width from a measured per-character
table (`data/char_widths.json`: per face and weight, the widest of the common system
faces, measured in a browser, in em). The faces are system stacks (`SANS`,
`MONO`), since an SVG shown as an `<img>` cannot load a web font.

- [`text_width()`](_autosummary/svgtype.text.html.md#svgtype.text.text_width), [`caps_width()`](_autosummary/svgtype.text.html.md#svgtype.text.caps_width): estimated widths; backticked spans count as
  mono at `CODE_EM` of the size, an accented letter as its base letter, a Chinese,
  Japanese or Korean character as one em, an emoji as `EMOJI_EM`.
- [`wrap()`](_autosummary/svgtype.text.html.md#svgtype.text.wrap): greedy word wrap that avoids a one-word last line and breaks over-long
  words; [`wrap_path()`](_autosummary/svgtype.text.html.md#svgtype.text.wrap_path) and [`wrap_name()`](_autosummary/svgtype.text.html.md#svgtype.text.wrap_name) break monospace paths and identifiers
  only at their separators.
- [`fit_size()`](_autosummary/svgtype.text.html.md#svgtype.text.fit_size): the largest size at which a string fits a width.

### Module Attributes

| [`NARROWER`](_autosummary/svgtype.text.html.md#svgtype.text.NARROWER)   | Narrower measures [`wrap()`](_autosummary/svgtype.text.html.md#svgtype.text.wrap) tries, as fractions of the width, to avoid a one-word last line without adding a line.   |
|-------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|

### Functions

| [`caps_width`](_autosummary/svgtype.text.html.md#svgtype.text.caps_width)(text, size)                       | Width of `text` set as a capitals label: bold capitals tracked by `CAPS_TRACK`.                      |
|-----------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| [`char_widths`](_autosummary/svgtype.text.html.md#svgtype.text.char_widths)()                                | The measured table: face key (`sans`, `sans-bold`, `serif-italic`...) to character to advance in em. |
| [`fit_size`](_autosummary/svgtype.text.html.md#svgtype.text.fit_size)(text, width, size, \*[, face, ...]) | The largest size up to `size` (down to `floor` of it) at which `text` fits.                          |
| [`text_width`](_autosummary/svgtype.text.html.md#svgtype.text.text_width)(text, size[, face, weight])       | Estimated rendered width; backticked spans count as mono at `CODE_EM`.                               |
| [`wrap`](_autosummary/svgtype.text.html.md#svgtype.text.wrap)(text, width, size[, face, weight])      | Greedy word wrap that avoids a one-word last line when a narrower measure can.                       |
| [`wrap_name`](_autosummary/svgtype.text.html.md#svgtype.text.wrap_name)(name, width, size)                 | Wrap a monospace identifier, breaking only after `_`, `-`, `.` or `/`.                               |
| [`wrap_path`](_autosummary/svgtype.text.html.md#svgtype.text.wrap_path)(path, width, size)                 | Wrap a monospace path list, breaking only after `/` or a space.                                      |

### svgtype.text.NARROWER *= (0.95, 0.9, 0.85, 0.8, 0.75)*

Narrower measures [`wrap()`](_autosummary/svgtype.text.html.md#svgtype.text.wrap) tries, as fractions of the width, to avoid a one-word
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

`caps=True` measures it as a capitals label ([`caps_width()`](_autosummary/svgtype.text.html.md#svgtype.text.caps_width)), whose width is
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


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-28 04:55 UTC** from commit ea6721a on branch main, for **svgtype 0.0.7** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.7) is behind the latest release on PyPI (0.0.8): `pip install svgtype` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | ea6721a365b45b5c30976ec8fc7f69a71d8c27f2 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/svgtype        |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/svgtype                                                                |
| Run          | 52227446066                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | ea6721a365b45b5c30976ec8fc7f69a71d8c27f2 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.36  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme pydata_sphinx_theme) |
| accent        | #006292                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.0.8, newer than the documented version (0.0.7).

## Reproduce

```bash
git clone https://github.com/addaix/svgtype && cd svgtype
git checkout ea6721a365b45b5c30976ec8fc7f69a71d8c27f2
pip install "epythet==0.2.36"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


