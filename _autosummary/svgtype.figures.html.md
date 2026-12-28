# svgtype.figures

Small figures on the shared style block: a status map, a timeline, a bar chart, a line chart.

Each function takes data and returns one self-contained SVG string: no script, colours as
`var(--token, #hex)` in light and dark ([`svgtype.style.style_block()`](svgtype.style.html.md#svgtype.style.style_block)), text wrapped
in advance to a phone’s width by default. So one string works inlined in a page, as an
`<img>`, and opened alone.

- [`status_map()`](#svgtype.figures.status_map): items and the state each is in.
- [`timeline()`](#svgtype.figures.timeline): dated events and spans, to scale on one time axis.
- [`bar_chart()`](#svgtype.figures.bar_chart): labels and values, from one zero line.
- [`line_chart()`](#svgtype.figures.line_chart): values over time or over a number, with shaded intervals.

Colour never carries a meaning alone: a state has a glyph and its word, a line its stroke
style. [`FIGURE_TOKENS`](#svgtype.figures.FIGURE_TOKENS), [`FIGURE_RULES`](#svgtype.figures.FIGURE_RULES) and [`STATES`](#svgtype.figures.STATES) are the tables they
draw from; pass your own to restyle or to name other states.

```pycon
>>> svg = status_map([("Tests", "done"), ("Deploy", "blocked")], title="Release")
>>> svg.startswith("<svg") and "1 done, 1 blocked" in svg
True
```

### Module Attributes

| [`When`](#svgtype.figures.When)          | a number, a date, or an ISO date or time as text.                        |
|----------------------------------------------------------------|--------------------------------------------------------------------------|
| [`FIGURE_TOKENS`](#svgtype.figures.FIGURE_TOKENS) | three series, four states.                                               |
| [`FIGURE_RULES`](#svgtype.figures.FIGURE_RULES)  | one filled with the ground's colour would not show.                      |
| [`STATES`](#svgtype.figures.STATES)        | State to its token and its glyph, drawn as strokes on a 16 by 16 square. |
| [`DASHES`](#svgtype.figures.DASHES)        | told apart without colour.                                               |

### Functions

| [`bar_chart`](#svgtype.figures.bar_chart)(rows, \*[, title, unit, reference, ...])   | Horizontal bars from one zero line: `rows` are `(label, value)`, in your order.    |
|-------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------|
| [`line_chart`](#svgtype.figures.line_chart)(series, \*[, title, unit, steps, ...])    | One to three series on one scale: `{name: [(x, value), ...]}`.                     |
| [`status_map`](#svgtype.figures.status_map)(items, \*[, title, states, width, ...])   | Items and the state each is in: `(label, state)` or `(label, state, link)`.        |
| [`timeline`](#svgtype.figures.timeline)(events, \*[, title, when, width, ...])      | Dated events and spans on one time axis: `(when, label)` or `(start, end, label)`. |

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
  [`TOKENS`](svgtype.style.html.md#svgtype.style.TOKENS) and the colours of the marks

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

`x` is a number or a time, as in [`timeline()`](#svgtype.figures.timeline). A value of `None` breaks the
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
is written on top. `states` maps a state to its token and glyph ([`STATES`](#svgtype.figures.STATES)); the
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
