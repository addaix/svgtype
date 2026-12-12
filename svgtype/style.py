"""Scoped, themable ``<style>`` blocks for self-contained SVG drawings.

A drawing carries its own ``<style>``. :func:`style_block` writes it from two tables:

- **tokens**, a theme: ``{"light": {name: colour}, "dark": {name: colour}}``, the same
  token names in both modes (:data:`TOKENS`, a neutral palette, is the default);
- **rules**: ``{selector: {css property: value}}``, where a value that names a token is
  written as ``var(--{prefix}{name}, colour)`` and any other value is written as given
  (:data:`RULES`, a neutral class vocabulary, is the default).

Three properties hold for every block it writes:

- every rule is scoped under ``.{scope}``, the root element's class, so two drawings
  inlined in one page cannot restyle each other;
- a colour is ``var(--token, #hex)``: inlined in a page that defines ``--token``, the
  page wins (a document theme restyles figures drawn earlier); opened alone, or as an
  ``<img>``, the hex applies;
- dark mode follows ``prefers-color-scheme``, and an explicit ``data-theme="dark"`` or
  ``data-theme="light"`` on the root overrides it either way.

>>> css = style_block("fig")
>>> ".fig .fg{fill:var(--fg, #17181b)}" in css
True
>>> '.fig[data-theme="dark"] .fg{fill:var(--fg, #ececef)}' in css
True
"""

from __future__ import annotations

from typing import Mapping, Optional

from svgtype.text import MONO, SANS

#: A theme: per mode (``light``, ``dark``), token name to colour.
Theme = Mapping[str, Mapping[str, str]]
#: Selector (inside the scope) to ``{css property: token name or literal value}``.
Rules = Mapping[str, Mapping[str, str]]

MODES = ("light", "dark")

#: Neutral tokens per mode: ground, text, muted text, hairline, strong line, chip fill,
#: soft fill. Muted text passes 5.4:1 on every fill; ``strong`` is for graphic lines (3:1).
TOKENS: Theme = {
    "light": dict(
        bg="#fcfcfb",
        fg="#17181b",
        mut="#5c5d66",
        border="#e3e3e7",
        strong="#8b8c96",
        chip="#ffffff",
        soft="#f1f1f3",
    ),
    "dark": dict(
        bg="#121315",
        fg="#ececef",
        mut="#a3a4ae",
        border="#2b2c31",
        strong="#6e6f7a",
        chip="#191a1d",
        soft="#1c1d21",
    ),
}

#: The neutral class vocabulary, written against :data:`TOKENS`. Rules with no token
#: (fonts, the icon stroke style) are written once; the others once per mode.
RULES: Rules = {
    "text": {"font-family": SANS},
    ".sans": {"font-family": SANS},
    ".mono": {"font-family": MONO},
    ".ico": {
        "fill": "none",
        "stroke-width": "2",
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
    },
    ".tnum": {"font-variant-numeric": "tabular-nums"},
    ".card": {"fill": "bg", "stroke": "border"},
    ".fg": {"fill": "fg"},
    ".mut": {"fill": "mut"},
    ".rule": {"stroke": "border"},
    ".rule2": {"stroke": "strong"},
    ".chip": {"fill": "chip", "stroke": "border"},
    ".soft": {"fill": "soft"},
    ".ink": {"fill": "fg"},
    ".onink": {"fill": "bg"},
    ".arrow": {"fill": "strong"},
    ".ico.fgs": {"stroke": "fg"},
    ".ico.muts": {"stroke": "mut"},
    ".ico.oninks": {"stroke": "bg"},
    ".dashb": {"fill": "none", "stroke": "strong"},
    ".inks": {"stroke": "fg"},
    ".muts": {"stroke": "mut"},
    ".cardf": {"fill": "bg"},
}


def merge_themes(*themes: Theme) -> dict:
    """Merge themes mode by mode, later ones winning.

    >>> merge_themes(TOKENS, {"light": {"fg": "#000"}, "dark": {"fg": "#fff"}})["dark"]["fg"]
    '#fff'
    """
    out: dict = {mode: {} for mode in MODES}
    for theme in themes:
        for mode in MODES:
            out[mode].update(theme.get(mode, {}))
    return out


def _check_theme(tokens: Theme) -> None:
    missing_modes = [m for m in MODES if m not in tokens]
    if missing_modes:
        raise ValueError(
            f"a theme needs both modes {MODES}; missing {missing_modes}. "
            "Pass {'light': {...}, 'dark': {...}}."
        )
    light, dark = set(tokens["light"]), set(tokens["dark"])
    if light != dark:
        raise ValueError(
            "light and dark must name the same tokens; "
            f"only in light: {sorted(light - dark)}, only in dark: {sorted(dark - light)}"
        )


def _scoped(scope_prefix: str, selector: str) -> str:
    """``.fg, .mut`` under ``.s `` is ``.s .fg,.s .mut``: each part of a list scoped."""
    return ",".join(f"{scope_prefix}{part.strip()}" for part in selector.split(","))


def _declarations(
    props: Mapping[str, str],
    colours: Optional[Mapping[str, str]],
    var_prefix: Optional[str],
) -> str:
    def value(v: str) -> str:
        if colours is None or v not in colours:
            return v
        if var_prefix is None:
            return colours[v]
        return f"var(--{var_prefix}{v}, {colours[v]})"

    return ";".join(f"{k}:{value(v)}" for k, v in props.items())


def _uses_tokens(props: Mapping[str, str], names: set) -> bool:
    return any(v in names for v in props.values())


def _block(
    scope_prefix: str,
    rules: Rules,
    colours: Mapping[str, str],
    var_prefix: Optional[str],
) -> str:
    return "".join(
        f"{_scoped(scope_prefix, sel)}{{{_declarations(props, colours, var_prefix)}}}"
        for sel, props in rules.items()
    )


def style_block(
    scope: str,
    *,
    tokens: Theme = TOKENS,
    rules: Rules = RULES,
    var_prefix: Optional[str] = "",
) -> str:
    """The ``<style>`` element for a drawing whose root has ``class="{scope}"``.

    ``var_prefix`` names the custom properties (``--{var_prefix}{token}``), so a host
    page can theme drawings from one source without its own ``--bg`` colliding by
    accident; ``None`` writes bare colours, for renderers that do not support custom
    properties.

    >>> css = style_block("s", tokens={"light": {"a": "#111"}, "dark": {"a": "#eee"}},
    ...                   rules={".x": {"fill": "a", "stroke": "none"}}, var_prefix=None)
    >>> css  # doctest: +NORMALIZE_WHITESPACE
    '<style>.s .x{fill:#111;stroke:none}@media (prefers-color-scheme:dark){.s:not([data-theme="light"]) .x{fill:#eee;stroke:none}}.s[data-theme="dark"] .x{fill:#eee;stroke:none}</style>'
    """
    if not scope or any(c in scope for c in " .,#[]{}:>"):
        raise ValueError(f"scope must be one bare class name, got {scope!r}")
    _check_theme(tokens)
    names = set(tokens["light"])
    fixed = {s: p for s, p in rules.items() if not _uses_tokens(p, names)}
    themed = {s: p for s, p in rules.items() if _uses_tokens(p, names)}
    base = f".{scope} "
    dark_pref = f'.{scope}:not([data-theme="light"]) '
    dark_set = f'.{scope}[data-theme="dark"] '
    return (
        "<style>"
        + _block(base, fixed, {}, var_prefix)
        + _block(base, themed, tokens["light"], var_prefix)
        + "@media (prefers-color-scheme:dark){"
        + _block(dark_pref, themed, tokens["dark"], var_prefix)
        + "}"
        + _block(dark_set, themed, tokens["dark"], var_prefix)
        + "</style>"
    )
