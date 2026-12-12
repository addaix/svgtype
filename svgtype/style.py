"""Scoped, themable ``<style>`` blocks for self-contained SVG drawings.

A drawing carries its own ``<style>``. :func:`style_block` writes it from two tables:

- **tokens**, a theme: ``{"light": {name: colour}, "dark": {name: colour}}``, the same
  token names in both modes (:data:`TOKENS`, a neutral palette, is the default);
- **rules**: ``{selector: {css property: value}}``, where a value ``"$name"`` refers to a
  token and is written ``var(--{prefix}name, colour)``, and any other value is written
  as given (:data:`RULES`, a small class vocabulary, is the default).

Three properties hold for every block it writes:

- every rule is scoped under ``.{scope}``, the root element's class, so two drawings
  inlined in one page cannot restyle each other;
- a colour is ``var(--token, #hex)``: inlined in a page that defines ``--token``, the
  page wins (a document theme restyles figures drawn earlier); opened alone, or as an
  ``<img>``, the hex applies;
- dark mode follows ``prefers-color-scheme``, and an explicit ``data-theme="dark"`` or
  ``data-theme="light"`` on the root overrides it either way. The mode part of a selector
  sits in ``:where()``, so light and dark rules have the same specificity and the rules
  keep the order they were given in, in both modes.

Two limits: ``data-theme`` is read on the drawing's own root (a page's theme toggle on
``<html>`` reaches an inlined drawing through the page's ``--token`` values instead), and
a drawing nested in another with the same scope follows the outer one's mode.

>>> css = style_block("fig")
>>> ".fig .fg{fill:var(--fg, #17181b)}" in css
True
>>> '.fig:where([data-theme="dark"]) .fg{fill:var(--fg, #ececef)}' in css
True
"""

from __future__ import annotations

import re
from typing import Mapping, Optional

from svgtype.text import MONO, SANS

#: A theme: per mode (``light``, ``dark``), token name to colour.
Theme = Mapping[str, Mapping[str, str]]
#: Selector (inside the scope) to ``{css property: "$token" or a literal value}``.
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

#: A small class vocabulary written against :data:`TOKENS` (ground, text, lines, chips,
#: icons). Pass your own, or extend it: ``{**RULES, ".accent": {"fill": "$accent"}}``.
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
    ".card": {"fill": "$bg", "stroke": "$border"},
    ".fg": {"fill": "$fg"},
    ".mut": {"fill": "$mut"},
    ".rule": {"stroke": "$border"},
    ".rule2": {"stroke": "$strong"},
    ".chip": {"fill": "$chip", "stroke": "$border"},
    ".soft": {"fill": "$soft"},
    ".ink": {"fill": "$fg"},
    ".onink": {"fill": "$bg"},
    ".arrow": {"fill": "$strong"},
    ".ico.fgs": {"stroke": "$fg"},
    ".ico.muts": {"stroke": "$mut"},
    ".ico.oninks": {"stroke": "$bg"},
    ".dashb": {"fill": "none", "stroke": "$strong"},
    ".inks": {"stroke": "$fg"},
    ".muts": {"stroke": "$mut"},
    ".cardf": {"fill": "$bg"},
}


#: A CSS identifier (a scope class, a token name): ASCII, not starting with a digit.
_IDENT = re.compile(r"-?[_a-zA-Z][_a-zA-Z0-9-]*")
#: What may prefix the custom properties' names (``--{prefix}{token}``).
_PREFIX = re.compile(r"[_a-zA-Z0-9-]*")
TOKEN_MARK = "$"


def _check_theme(tokens: Theme, what: str = "a theme") -> None:
    if not isinstance(tokens, Mapping) or set(tokens) != set(MODES):
        got = sorted(tokens) if isinstance(tokens, Mapping) else type(tokens).__name__
        raise ValueError(
            f"{what} maps exactly the modes {MODES} to tokens, got {got}. "
            "Pass {'light': {...}, 'dark': {...}}."
        )
    if not all(isinstance(tokens[m], Mapping) for m in MODES):
        raise ValueError(f"{what}: each mode maps a token name to a colour")
    light, dark = set(tokens["light"]), set(tokens["dark"])
    if light != dark:
        raise ValueError(
            f"{what}: light and dark must name the same tokens; "
            f"only in light: {sorted(light - dark)}, only in dark: {sorted(dark - light)}"
        )
    bad = sorted(n for n in light if not _IDENT.fullmatch(n))
    if bad:
        raise ValueError(f"{what}: token names must be CSS identifiers, not {bad}")


def merge_themes(*themes: Theme) -> dict:
    """Merge themes mode by mode, later ones winning; each must be a whole theme.

    >>> merge_themes(TOKENS, {"light": {"fg": "#000"}, "dark": {"fg": "#fff"}})["dark"]["fg"]
    '#fff'
    """
    out: dict = {mode: {} for mode in MODES}
    for n, theme in enumerate(themes, 1):
        _check_theme(theme, f"theme {n}")
        for mode in MODES:
            out[mode].update(theme[mode])
    return out


def _split_selectors(selector: str) -> list[str]:
    """A selector list split at its top-level commas: not those inside ``(...)``, ``[...]``,
    a quoted string, or escaped with ``\\``. Unbalanced brackets or quotes are an error,
    since a selector cut in the wrong place could escape the scope."""
    parts, cur, stack, quote, i = [], "", [], "", 0
    pairs = {"(": ")", "[": "]"}
    while i < len(selector):
        ch = selector[i]
        if ch == "\\":
            cur += selector[i : i + 2]
            i += 2
            continue
        if quote:
            quote = "" if ch == quote else quote
        elif ch in "\"'":
            quote = ch
        elif ch in pairs:
            stack.append(pairs[ch])
        elif ch in ")]":
            if not stack or stack.pop() != ch:
                raise ValueError(f"unbalanced {ch!r} in selector {selector!r}")
        elif ch == "," and not stack:
            parts.append(cur)
            cur = ""
            i += 1
            continue
        cur += ch
        i += 1
    if stack or quote:
        raise ValueError(f"unclosed bracket or quote in selector {selector!r}")
    if "/*" in selector:
        raise ValueError(f"no comments in a selector: {selector!r}")
    return [p.strip() for p in parts + [cur] if p.strip()]


def _scoped(scope_prefix: str, selector: str) -> str:
    """``.fg, .mut`` under ``.s `` is ``.s .fg,.s .mut``: each part of a list scoped."""
    parts = _split_selectors(selector)
    if not parts:
        raise ValueError(f"an empty selector: {selector!r}")
    return ",".join(f"{scope_prefix}{part}" for part in parts)


def _token_of(value: object) -> Optional[str]:
    """The token a value names (``"$fg"`` names ``fg``; the whole value, nothing after it)."""
    return (
        value[1:] if isinstance(value, str) and value.startswith(TOKEN_MARK) else None
    )


def _declarations(
    props: Mapping[str, str],
    colours: Mapping[str, str],
    var_prefix: Optional[str],
) -> str:
    def value(v: str) -> str:
        name = _token_of(v)
        if name is None:
            return str(v)
        if var_prefix is None:
            return colours[name]
        return f"var(--{var_prefix}{name}, {colours[name]})"

    return ";".join(f"{k}:{value(v)}" for k, v in props.items())


def _check_rules(rules: Rules, names: set) -> None:
    for sel, props in rules.items():
        if any(
            c in text for text in (sel, *props, *map(str, props.values())) for c in "<&"
        ):
            raise ValueError(
                f"rule {sel!r}: '<' and '&' would break the SVG's XML; leave them out"
            )
        unknown = sorted(
            v
            for v in props.values()
            if _token_of(v) is not None and _token_of(v) not in names
        )
        if unknown:
            raise ValueError(
                f"rule {sel!r} refers to tokens the theme does not have: {unknown}; "
                f"tokens: {sorted(names)}"
            )


def _themed(props: Mapping[str, str]) -> bool:
    return any(_token_of(v) is not None for v in props.values())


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

    ``var_prefix`` names the custom properties ``--{var_prefix}{token}``. The default,
    ``""`` (no prefix), is for drawings meant to share their page's token names (a document whose
    figures follow its theme); a prefix (``"fig-"``) keeps a page's own ``--bg`` from
    restyling the drawing by accident. ``None`` writes bare colours, for renderers that do
    not support custom properties.

    The dark blocks repeat the rules from the first one that uses a token, in order, so a
    later rule still wins over an earlier one in dark as it does in light.

    >>> css = style_block("s", tokens={"light": {"a": "#111"}, "dark": {"a": "#eee"}},
    ...                   rules={".x": {"fill": "$a", "stroke": "none"}}, var_prefix=None)
    >>> css  # doctest: +NORMALIZE_WHITESPACE
    '<style>.s .x{fill:#111;stroke:none}@media (prefers-color-scheme:dark){.s:where(:not([data-theme="light"])) .x{fill:#eee;stroke:none}}.s:where([data-theme="dark"]) .x{fill:#eee;stroke:none}</style>'
    """
    if not isinstance(scope, str) or not _IDENT.fullmatch(scope):
        raise ValueError(
            f"scope must be one CSS class name ([_a-zA-Z][_a-zA-Z0-9-]*), got {scope!r}"
        )
    if var_prefix is not None and not _PREFIX.fullmatch(var_prefix):
        raise ValueError(
            f"var_prefix may hold only letters, digits, '_' and '-', got {var_prefix!r}"
        )
    _check_theme(tokens)
    _check_rules(rules, set(tokens["light"]))
    items = list(rules.items())
    first = next((i for i, (_, p) in enumerate(items) if _themed(p)), len(items))
    dark_rules = dict(items[first:])
    base = f".{scope} "
    dark_pref = f'.{scope}:where(:not([data-theme="light"])) '
    dark_set = f'.{scope}:where([data-theme="dark"]) '
    if not dark_rules:
        return f"<style>{_block(base, rules, tokens['light'], var_prefix)}</style>"
    return (
        "<style>"
        + _block(base, rules, tokens["light"], var_prefix)
        + "@media (prefers-color-scheme:dark){"
        + _block(dark_pref, dark_rules, tokens["dark"], var_prefix)
        + "}"
        + _block(dark_set, dark_rules, tokens["dark"], var_prefix)
        + "</style>"
    )
