"""style_block: the three requirements of addaix/opsward#113, and its errors."""

import re
import xml.etree.ElementTree as ET

import pytest

from svgtype import RULES, TOKENS, merge_themes, style_block

THEME = {"light": {"ink": "#111111"}, "dark": {"ink": "#eeeeee"}}
RULE = {".a": {"fill": "ink"}, ".b, .c": {"stroke": "ink", "fill": "none"}}


def _rules(css):
    """(selector, body) pairs of a style block, media query unwrapped."""
    body = css.removeprefix("<style>").removesuffix("</style>")
    body = body.replace("@media (prefers-color-scheme:dark){", "").replace("}}", "}")
    return re.findall(r"([^{}]+)\{([^{}]*)\}", body)


def test_every_rule_is_scoped_under_the_root_class():
    for sel, _ in _rules(style_block("fig")):
        for part in sel.split(","):
            assert part.startswith(".fig ") or part.startswith(".fig:") or part.startswith(
                ".fig["
            ), part


def test_selector_lists_are_scoped_part_by_part():
    css = style_block("s", tokens=THEME, rules=RULE)
    assert ".s .b,.s .c{stroke:var(--ink, #111111);fill:none}" in css


def test_two_scopes_do_not_share_a_selector():
    a = {sel for sel, _ in _rules(style_block("one"))}
    b = {sel for sel, _ in _rules(style_block("two"))}
    assert not a & b


def test_colours_are_vars_with_the_hex_as_fallback():
    css = style_block("s", tokens=THEME, rules=RULE)
    assert ".s .a{fill:var(--ink, #111111)}" in css
    assert '.s[data-theme="dark"] .a{fill:var(--ink, #eeeeee)}' in css
    bare = re.sub(r"var\(--[\w-]+, (#[0-9a-f]+)\)", "", css)
    assert "#111111" not in bare and "#eeeeee" not in bare  # never a bare colour


def test_var_prefix_names_the_properties_and_none_writes_bare_colours():
    assert "var(--fig-ink, #111111)" in style_block(
        "s", tokens=THEME, rules=RULE, var_prefix="fig-"
    )
    bare = style_block("s", tokens=THEME, rules=RULE, var_prefix=None)
    assert "var(" not in bare and ".s .a{fill:#111111}" in bare


def test_dark_by_media_query_unless_the_root_says_light():
    css = style_block("s", tokens=THEME, rules=RULE)
    media = css[css.index("@media (prefers-color-scheme:dark){") :]
    assert media.startswith(
        '@media (prefers-color-scheme:dark){.s:not([data-theme="light"]) .a{fill:var(--ink, #eeeeee)}'
    )


def test_data_theme_dark_beats_light_by_specificity():
    """The forced-dark rule has one more class-level selector than the light rule."""
    css = style_block("s", tokens=THEME, rules=RULE)
    assert '.s[data-theme="dark"] .a{' in css
    assert css.index('.s[data-theme="dark"] .a{') > css.index("@media")  # outside it


def test_rules_without_tokens_are_written_once():
    css = style_block("fig")
    assert css.count(".fig .mono{") == 1
    assert css.count(".fig .ico{") == 1
    assert css.count(".fig .fg{") == 1  # light; the dark ones have other selectors


def test_default_tables_are_the_neutral_theme():
    css = style_block("pc")
    for name, colour in TOKENS["light"].items():
        if any(name in p.values() for p in RULES.values()):
            assert f"var(--{name}, {colour})" in css
    assert f".pc .cardf{{fill:var(--bg, {TOKENS['light']['bg']})}}" in css


def test_token_tables_are_passed_in_and_merged():
    theme = merge_themes(TOKENS, {"light": {"k-x": "#123456"}, "dark": {"k-x": "#654321"}})
    css = style_block("pc", tokens=theme, rules={**RULES, ".k-x": {"fill": "k-x"}})
    assert ".pc .k-x{fill:var(--k-x, #123456)}" in css
    assert '.pc[data-theme="dark"] .k-x{fill:var(--k-x, #654321)}' in css
    assert TOKENS["light"].get("k-x") is None  # merge did not mutate the default


def test_the_block_parses_inside_an_svg():
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" class="fig">{style_block("fig")}</svg>'
    ET.fromstring(svg)


@pytest.mark.parametrize(
    "tokens",
    [{"light": {"a": "#000"}}, {"light": {"a": "#000"}, "dark": {"b": "#fff"}}],
)
def test_a_theme_needs_both_modes_with_the_same_tokens(tokens):
    with pytest.raises(ValueError):
        style_block("s", tokens=tokens, rules={".a": {"fill": "a"}})


@pytest.mark.parametrize("scope", ["", "a b", ".a", "a,b", "a{"])
def test_scope_is_one_bare_class(scope):
    with pytest.raises(ValueError):
        style_block(scope)
