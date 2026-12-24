# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Thor Whalen
"""style_block: the three requirements of addaix/opsward#113, the cascade, and its errors."""

import re
import xml.etree.ElementTree as ET

import pytest

from svgtype import RULES, TOKENS, merge_themes, style_block

THEME = {"light": {"ink": "#111111"}, "dark": {"ink": "#eeeeee"}}
RULE = {".a": {"fill": "$ink"}, ".b, .c": {"stroke": "$ink", "fill": "none"}}


def _rules(css):
    """(selector, body) pairs of a style block, in order, the media query unwrapped."""
    body = css.removeprefix("<style>").removesuffix("</style>")
    body = body.replace("@media (prefers-color-scheme:dark){", "").replace("}}", "}")
    return re.findall(r"([^{}]+)\{([^{}]*)\}", body)


def _specificity(selector):
    """(ids, classes/attributes/pseudo-classes, elements) of one compound selector chain;
    ``:where(...)`` counts nothing, as in CSS."""
    s = selector
    while ":where(" in s:  # drop balanced :where(...) groups
        i = s.index(":where(")
        depth, j = 0, i + len(":where")
        for j in range(i + len(":where"), len(s)):
            depth += {"(": 1, ")": -1}.get(s[j], 0)
            if depth == 0:
                break
        s = s[:i] + s[j + 1 :]
    s = re.sub(r"\[[^\]]*\]", ".x", s)  # an attribute counts as a class
    classes = len(re.findall(r"\.[\w-]+|:[\w-]+", s))
    ids = len(re.findall(r"#[\w-]+", s))
    elements = len(re.findall(r"(?:^|[\s>+~])([a-zA-Z][\w-]*)", s))
    return ids, classes, elements


def test_every_rule_is_scoped_under_the_root_class():
    for sel, _ in _rules(style_block("fig")):
        for part in sel.split(","):
            assert re.match(r"\.fig(:where\(.*\))? ", part), part


def test_selector_lists_are_scoped_part_by_part():
    css = style_block("s", tokens=THEME, rules=RULE)
    assert ".s .b,.s .c{stroke:var(--ink, #111111);fill:none}" in css


def test_commas_inside_parentheses_do_not_split_a_selector():
    css = style_block("s", tokens=THEME, rules={":is(.a, .b) .c": {"fill": "$ink"}})
    assert ".s :is(.a, .b) .c{fill:var(--ink, #111111)}" in css


def test_two_scopes_do_not_share_a_selector():
    a = {sel for sel, _ in _rules(style_block("one"))}
    b = {sel for sel, _ in _rules(style_block("two"))}
    assert not a & b


def test_colours_are_vars_with_the_hex_as_fallback():
    css = style_block("s", tokens=THEME, rules=RULE)
    assert ".s .a{fill:var(--ink, #111111)}" in css
    assert '.s:where([data-theme="dark"]) .a{fill:var(--ink, #eeeeee)}' in css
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
        "@media (prefers-color-scheme:dark)"
        '{.s:where(:not([data-theme="light"])) .a{fill:var(--ink, #eeeeee)}'
    )


def test_light_and_dark_rules_have_the_same_specificity():
    """So data-theme="dark" (written last) wins over light, and the given order holds in
    both modes."""
    css = style_block("pc")
    by_rule = {}
    for sel, body in _rules(css):
        for part in sel.split(","):
            inner = re.sub(r"^\.pc(:where\(.*?\)\)?)? ", "", part)
            by_rule.setdefault(inner, set()).add(_specificity(part))
    assert len(by_rule) == len(RULES)  # every rule's variants grouped under one key
    assert all(len(s) == 1 for s in by_rule.values()), by_rule


def test_a_later_rule_still_wins_in_dark():
    """A token-free rule after a themed one is repeated in the dark blocks, after it."""
    rules = {".x": {"fill": "$ink"}, ".off": {"fill": "none"}}
    pairs = _rules(style_block("s", tokens=THEME, rules=rules))
    order = [(sel.split(" ")[-1], body) for sel, body in pairs]
    assert order == [
        (".x", "fill:var(--ink, #111111)"),
        (".off", "fill:none"),
        (".x", "fill:var(--ink, #eeeeee)"),
        (".off", "fill:none"),
        (".x", "fill:var(--ink, #eeeeee)"),
        (".off", "fill:none"),
    ]


def test_token_free_rules_before_the_first_themed_one_are_written_once():
    css = style_block("fig")
    assert css.count(" .mono{") == 1 and css.count(" .ico{") == 1
    assert css.count(" .fg{") == 3  # light, dark by preference, dark by data-theme


def test_a_value_is_a_token_only_when_marked():
    theme = {"light": {"none": "#f00"}, "dark": {"none": "#0f0"}}
    css = style_block("s", tokens=theme, rules={".ico": {"fill": "none"}})
    assert css == "<style>.s .ico{fill:none}</style>"


def test_default_tables_are_the_neutral_theme():
    css = style_block("pc")
    used = {v[1:] for p in RULES.values() for v in p.values() if v.startswith("$")}
    for name in used:
        assert f"var(--{name}, {TOKENS['light'][name]})" in css
        assert f"var(--{name}, {TOKENS['dark'][name]})" in css
    assert f".pc .cardf{{fill:var(--bg, {TOKENS['light']['bg']})}}" in css


def test_token_tables_are_passed_in_and_merged():
    theme = merge_themes(TOKENS, {"light": {"k-x": "#123456"}, "dark": {"k-x": "#654321"}})
    css = style_block("pc", tokens=theme, rules={**RULES, ".k-x": {"fill": "$k-x"}})
    assert ".pc .k-x{fill:var(--k-x, #123456)}" in css
    assert '.pc:where([data-theme="dark"]) .k-x{fill:var(--k-x, #654321)}' in css
    assert TOKENS["light"].get("k-x") is None  # merge did not mutate the default


def test_the_block_parses_inside_an_svg():
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" class="fig">{style_block("fig")}</svg>'
    ET.fromstring(svg)


@pytest.mark.parametrize(
    "tokens",
    [
        {"light": {"a": "#000"}},
        {"light": {"a": "#000"}, "dark": {"b": "#fff"}},
        {"light": {"a": "#000"}, "dark": {"a": "#fff"}, "dim": {"a": "#888"}},
        {"light": {"a b": "#000"}, "dark": {"a b": "#fff"}},
    ],
)
def test_a_theme_has_both_modes_with_the_same_valid_tokens(tokens):
    with pytest.raises(ValueError):
        style_block("s", tokens=tokens, rules={".a": {"fill": "$a"}})
    with pytest.raises(ValueError):
        merge_themes(tokens)


def test_a_rule_naming_an_unknown_token_says_which():
    with pytest.raises(ValueError, match=r"\['\$nope'\]"):
        style_block("s", tokens=THEME, rules={".a": {"fill": "$nope"}})


@pytest.mark.parametrize("scope", ["", "a b", ".a", "a,b", "a{", "9x", "a<b", "a&b", "a;b"])
def test_scope_is_one_css_class_name(scope):
    with pytest.raises(ValueError):
        style_block(scope)


@pytest.mark.parametrize("prefix", ["a b", "a)", "a;"])
def test_var_prefix_is_checked(prefix):
    with pytest.raises(ValueError):
        style_block("s", var_prefix=prefix)


@pytest.mark.parametrize(
    "selector, scoped",
    [
        ('[data-k="("], .b', '.s [data-k="("],.s .b'),
        ('.x[title="a,b"]', '.s .x[title="a,b"]'),
        (".a\\,b, .c", ".s .a\\,b,.s .c"),
        (":is(.a, [x=')']) .c", ":is(.a, [x=')']) .c"),
    ],
)
def test_commas_in_strings_brackets_and_escapes_do_not_split(selector, scoped):
    css = style_block("s", tokens=THEME, rules={selector: {"fill": "$ink"}})
    expected = scoped if scoped.startswith(".s ") else f".s {scoped}"
    assert f"{expected}{{fill:var(--ink, #111111)}}" in css


@pytest.mark.parametrize("selector", ['.a[x="(]', ".a)", ".a(", "[x", ".a /* , */ .b"])
def test_a_selector_that_could_escape_its_scope_is_refused(selector):
    with pytest.raises(ValueError):
        style_block("s", tokens=THEME, rules={selector: {"fill": "$ink"}})


def test_non_text_values_are_written_as_text():
    css = style_block("s", tokens=THEME, rules={".a": {"stroke-width": 2, "fill": "$ink"}})
    assert ".s .a{stroke-width:2;fill:var(--ink, #111111)}" in css


@pytest.mark.parametrize("rule", [{".a": {"font-family": "'Tom & Jerry'"}}, {".a</style>": {"fill": "none"}}])
def test_what_would_break_the_xml_is_refused(rule):
    with pytest.raises(ValueError):
        style_block("s", tokens=THEME, rules=rule)


# Round 3 of the review: every way found to close a rule and open an unscoped one is refused.
@pytest.mark.parametrize(
    "rules",
    [
        {".a{} body": {"fill": "$ink"}},
        {"}body": {"fill": "$ink"}},
        {".x": {"fill}body{fill": "$ink"}},
        {".x": {"fill": "red}body{fill:red"}},
        {".x": {"fill": "red)}body{fill:red"}},
        {".x": {"fill": "red;stroke:blue"}},
        {"~ p": {"fill": "$ink"}},
        {"+ p": {"fill": "$ink"}},
        {'[a="]]>"]': {"fill": "$ink"}},
        {".x": {"fill": "]]>"}},
        {".x": {"fill": "\x01"}},
        {5: {"fill": "$ink"}},
        {".x": {5: "red"}},
        {".x": "red"},
        {".x": {"fill": "'"}},
        {".x": {"fill": "red\\"}},
        {".x\\": {"fill": "$ink"}},
        {".a,,.b": {"fill": "$ink"}},
    ],
)
def test_nothing_can_leave_its_rule(rules):
    with pytest.raises(ValueError):
        style_block("s", tokens=THEME, rules=rules)


@pytest.mark.parametrize("colour", ["red)}body{fill:red", "red}body{fill:red", "<b>", "]]>"])
@pytest.mark.parametrize("var_prefix", ["", None])
def test_a_theme_colour_cannot_leave_its_rule(colour, var_prefix):
    theme = {"light": {"ink": colour}, "dark": {"ink": "#eee"}}
    with pytest.raises(ValueError):
        style_block("s", tokens=theme, rules=RULE, var_prefix=var_prefix)


def test_every_rule_of_a_valid_block_is_inside_the_scope():
    """Parse the output's top level: one style element, rules only under .s or the dark media query."""
    css = style_block("s", tokens=THEME, rules={**RULE, ".y > .z": {"fill": "rgb(1, 2, 3)"}})
    body = css.removeprefix("<style>").removesuffix("</style>")
    depth, top = 0, []
    for ch in body:
        if ch == "{" and depth == 0:
            top.append("")
        depth += {"{": 1, "}": -1}.get(ch, 0)
        assert depth >= 0
    assert depth == 0
    heads = re.findall(r"(?:^|\})([^{}]+)\{", body)
    for head in heads:
        for part in head.split(","):
            assert part.startswith(".s") or part.startswith("@media") or part.startswith(" .s"), part


@pytest.mark.parametrize("selector", ["", "  ", ",", ".a,", ".a, ,.b"])
def test_an_empty_selector_is_refused(selector):
    with pytest.raises(ValueError, match="every part must select"):
        style_block("s", tokens=THEME, rules={selector: {"fill": "$ink"}})
