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
