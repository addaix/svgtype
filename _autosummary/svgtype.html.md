# svgtype

Theme and typeset self-contained SVG drawings, with the standard library only.

An SVG that must look right as an `<img>` in a README, inline in a page, and opened
alone, in light and in dark, needs two things a drawing library does not give:

- **a scoped, themable** `<style>`: [`style_block()`](#svgtype.style_block) writes every rule under the
  root’s class, each colour as `var(--token, #hex)` (the host page’s tokens win; the
  hex applies alone), dark mode by `prefers-color-scheme` and by `data-theme` on the
  root. The token table (`TOKENS`) and the class rules (`RULES`) are passed
  in; [`merge_themes()`](#svgtype.merge_themes) adds tokens to a theme.
- **text laid out in advance**, since SVG neither measures nor wraps: [`text_width()`](#svgtype.text_width)
  from a measured per-character table, [`wrap()`](#svgtype.wrap), [`wrap_path()`](#svgtype.wrap_path),
  [`wrap_name()`](#svgtype.wrap_name), [`fit_size()`](#svgtype.fit_size); and [`esc()`](#svgtype.esc) for XML-safe text.

```pycon
>>> svg = (f'<svg xmlns="http://www.w3.org/2000/svg" class="fig">{style_block("fig")}'
...        f'<text class="fg" x="0" y="12">{esc("a < b")}</text></svg>')
>>> '.fig .fg{fill:var(--fg, #17181b)}' in svg and 'a &lt; b' in svg
True
```

### Functions

| [`caps_width`](#svgtype.caps_width)(text, size)                       | Width of `text` set as a capitals label: bold capitals tracked by `CAPS_TRACK`.                      |
|-----------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| [`char_widths`](#svgtype.char_widths)()                                | The measured table: face key (`sans`, `sans-bold`, `serif-italic`...) to character to advance in em. |
| [`esc`](#svgtype.esc)(s)                                       | Escape for XML text or attributes, dropping characters XML 1.0 forbids.                              |
| [`fit_size`](#svgtype.fit_size)(text, width, size, \*[, face, ...]) | The largest size up to `size` (down to `floor` of it) at which `text` fits.                          |
| [`merge_themes`](#svgtype.merge_themes)(\*themes)                       | Merge themes mode by mode, later ones winning; each must be a whole theme.                           |
| [`style_block`](#svgtype.style_block)(scope, \*[, tokens, rules, ...]) | The `<style>` element for a drawing whose root has `class="{scope}"`.                                |
| [`text_width`](#svgtype.text_width)(text, size[, face, weight])       | Estimated rendered width; backticked spans count as mono at `CODE_EM`.                               |
| [`wrap`](#svgtype.wrap)(text, width, size[, face, weight])      | Greedy word wrap that avoids a one-word last line when a narrower measure can.                       |
| [`wrap_name`](#svgtype.wrap_name)(name, width, size)                 | Wrap a monospace identifier, breaking only after `_`, `-`, `.` or `/`.                               |
| [`wrap_path`](#svgtype.wrap_path)(path, width, size)                 | Wrap a monospace path list, breaking only after `/` or a space.                                      |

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

### svgtype.fit_size(text, width, size, , face='mono', weight=700, floor=0.6, caps=False)

The largest size up to `size` (down to `floor` of it) at which `text` fits.

`caps=True` measures it as a capitals label ([`caps_width()`](#svgtype.caps_width)), whose width is
not `text_width`’s.

```pycon
>>> fit_size("abcdef", 200, 10, caps=True)
10
>>> fit_size("abcdef", 20, 10, caps=True) < 10
True
```

* **Return type:**
  [`float`](https://docs.python.org/3/builtins/functions.html#float)

### svgtype.merge_themes(\*themes)

Merge themes mode by mode, later ones winning; each must be a whole theme.

```pycon
>>> merge_themes(TOKENS, {"light": {"fg": "#000"}, "dark": {"fg": "#fff"}})["dark"]["fg"]
'#fff'
```

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### svgtype.style_block(scope, , tokens={'dark': {'bg': '#121315', 'border': '#2b2c31', 'chip': '#191a1d', 'fg': '#ececef', 'mut': '#a3a4ae', 'soft': '#1c1d21', 'strong': '#6e6f7a'}, 'light': {'bg': '#fcfcfb', 'border': '#e3e3e7', 'chip': '#ffffff', 'fg': '#17181b', 'mut': '#5c5d66', 'soft': '#f1f1f3', 'strong': '#8b8c96'}}, rules={'.arrow': {'fill': '$strong'}, '.card': {'fill': '$bg', 'stroke': '$border'}, '.cardf': {'fill': '$bg'}, '.chip': {'fill': '$chip', 'stroke': '$border'}, '.dashb': {'fill': 'none', 'stroke': '$strong'}, '.fg': {'fill': '$fg'}, '.ico': {'fill': 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2'}, '.ico.fgs': {'stroke': '$fg'}, '.ico.muts': {'stroke': '$mut'}, '.ico.oninks': {'stroke': '$bg'}, '.ink': {'fill': '$fg'}, '.inks': {'stroke': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.muts': {'stroke': '$mut'}, '.onink': {'fill': '$bg'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.sans': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}, '.soft': {'fill': '$soft'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}, var_prefix='')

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

| [`escape`](svgtype.escape.html.md#module-svgtype.escape)   | Escape text for XML, dropping the characters XML 1.0 forbids.       |
|---------------------------------------------------------------------------------|---------------------------------------------------------------------|
| [`style`](svgtype.style.html.md#module-svgtype.style)     | Scoped, themable `<style>` blocks for self-contained SVG drawings.  |
| [`text`](svgtype.text.html.md#module-svgtype.text)       | Measure and wrap text for SVG, which neither measures nor wraps it. |
