# svgtype.style

Scoped, themable `<style>` blocks for self-contained SVG drawings.

A drawing carries its own `<style>`. [`style_block()`](#svgtype.style.style_block) writes it from two tables:

- **tokens**, a theme: `{"light": {name: colour}, "dark": {name: colour}}`, the same
  token names in both modes ([`TOKENS`](#svgtype.style.TOKENS), a neutral palette, is the default);
- **rules**: `{selector: {css property: value}}`, where a value `"$name"` refers to a
  token and is written `var(--{prefix}name, colour)`, and any other value is written
  as given ([`RULES`](#svgtype.style.RULES), a small class vocabulary, is the default).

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

| [`Theme`](#svgtype.style.Theme)   | per mode (`light`, `dark`), token name to colour.                                                                                     |
|----------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------|
| [`Rules`](#svgtype.style.Rules)   | Selector (inside the scope) to `{css property: "$token" or a literal value}`.                                                         |
| [`TOKENS`](#svgtype.style.TOKENS)  | ground, text, muted text, hairline, strong line, chip fill, soft fill.                                                                |
| [`RULES`](#svgtype.style.RULES)   | A small class vocabulary written against [`TOKENS`](#svgtype.style.TOKENS) (ground, text, lines, chips, icons). |

### Functions

| [`merge_themes`](#svgtype.style.merge_themes)(\*themes)                       | Merge themes mode by mode, later ones winning; each must be a whole theme.   |
|-----------------------------------------------------------------------------------------------|------------------------------------------------------------------------------|
| [`style_block`](#svgtype.style.style_block)(scope, \*[, tokens, rules, ...]) | The `<style>` element for a drawing whose root has `class="{scope}"`.        |

### svgtype.style.RULES *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]]* *= {'.arrow': {'fill': '$strong'}, '.card': {'fill': '$bg', 'stroke': '$border'}, '.cardf': {'fill': '$bg'}, '.chip': {'fill': '$chip', 'stroke': '$border'}, '.dashb': {'fill': 'none', 'stroke': '$strong'}, '.fg': {'fill': '$fg'}, '.ico': {'fill': 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '2'}, '.ico.fgs': {'stroke': '$fg'}, '.ico.muts': {'stroke': '$mut'}, '.ico.oninks': {'stroke': '$bg'}, '.ink': {'fill': '$fg'}, '.inks': {'stroke': '$fg'}, '.mono': {'font-family': "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"}, '.mut': {'fill': '$mut'}, '.muts': {'stroke': '$mut'}, '.onink': {'fill': '$bg'}, '.rule': {'stroke': '$border'}, '.rule2': {'stroke': '$strong'}, '.sans': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}, '.soft': {'fill': '$soft'}, '.tnum': {'font-variant-numeric': 'tabular-nums'}, 'text': {'font-family': "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"}}*

A small class vocabulary written against [`TOKENS`](#svgtype.style.TOKENS) (ground, text, lines, chips,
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
