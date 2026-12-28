# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Thor Whalen
"""The figures: well-formed and scriptless, inside their frame, no meaning by colour alone."""

import re
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone

import pytest

from svgtype import (
    FIGURE_RULES,
    FIGURE_TOKENS,
    STATES,
    bar_chart,
    line_chart,
    status_map,
    text_width,
    timeline,
)

NS = "{http://www.w3.org/2000/svg}"
HOSTILE = '</text><script>alert(1)</script>" onload="x\x07'

FIGURES = {
    "status": lambda text, **kw: status_map([(text, "done"), ("b", "blocked", "/x")], title=text, **kw),
    "timeline": lambda text, **kw: timeline([("2026-01-01", text), ("2026-01-02", "2026-01-09", "b")], title=text, **kw),
    "bars": lambda text, **kw: bar_chart([(text, 3), ("b", -1)], title=text, unit=text, reference=(2, text), **kw),
    "lines": lambda text, **kw: line_chart({text: [(0, 1), (9, 2)], "b": [(0, 2), (9, 1)]}, title=text, unit=text, bands=[(8, 9, text)], **kw),
}  # fmt: skip


def texts(svg):
    """(x, y, size, anchor, words) of every line of text."""
    for t in ET.fromstring(svg).iter(f"{NS}text"):
        words = "".join(t.itertext())
        yield (
            float(t.get("x")),
            float(t.get("y")),
            float(t.get("font-size")),
            t.get("text-anchor"),
            words,
        )


@pytest.mark.parametrize("name", FIGURES)
@pytest.mark.parametrize("width", [200, 360, 900])
def test_every_line_of_text_is_inside_the_frame(name, width):
    svg = FIGURES[name](
        "A label of many words, some of them unreasonablylongandunbroken" * 2,
        width=width,
    )
    height = float(ET.fromstring(svg).get("height"))
    for x, y, size, anchor, words in texts(svg):
        wide = text_width(words, size)
        left = x - {"end": wide, "middle": wide / 2}.get(anchor, 0)
        assert left >= -1 and left + wide <= width + 1, words
        assert size * 0.7 <= y <= height


@pytest.mark.parametrize("name", FIGURES)
def test_hostile_text_stays_text(name):
    root = ET.fromstring(FIGURES[name](HOSTILE))
    tags = {e.tag.removeprefix(NS) for e in root.iter()}
    assert "script" not in tags
    assert not any(a.startswith("on") for e in root.iter() for a in e.attrib)


@pytest.mark.parametrize("name", FIGURES)
def test_every_colour_is_a_token_and_every_class_has_a_rule(name):
    svg = FIGURES[name]("a")
    style, body = re.search(r"<style>(.*?)</style>(.*)", svg, re.S).groups()
    assert "#" not in body
    for cls in set(" ".join(re.findall(r'class="([^"]+)"', body)).split()):
        assert f".fig .{cls}{{" in style, cls
    assert '.fig:where([data-theme="dark"])' in style


@pytest.mark.parametrize("name", FIGURES)
def test_the_frame_options_reach_the_style(name):
    svg = FIGURES[name]("a", scope="other", var_prefix="x-")
    assert 'class="other"' in svg and ".other .fg{fill:var(--x-fg," in svg


def test_a_state_is_told_by_its_glyph_and_its_word():
    assert len({glyph for _, glyph in STATES.values()}) == len(STATES)
    svg = status_map([(s.upper(), s) for s in STATES])
    said = [words for *_, words in texts(svg)]
    assert all(state in said for state in STATES)
    assert all(token in FIGURE_TOKENS["light"] for token, _ in STATES.values())


def test_states_of_your_own():
    svg = status_map([("a", "shipped")], states={"shipped": ("good", "M2 2h9")})
    assert "M2 2h9" in svg and "1 shipped" in svg


@pytest.mark.parametrize(
    "url", ["javascript:alert(1)", " java\nscript:x", "data:text/html,x"]
)
def test_a_link_that_could_run_is_refused(url):
    with pytest.raises(ValueError, match="a link must be"):
        status_map([("a", "done", url)])


@pytest.mark.parametrize(
    "url", ["https://example.org/a:b", "/x", "#part", "a/b:c", "?q=a:b"]
)
def test_other_links_are_kept_and_reachable(url):
    root = ET.fromstring(status_map([("a", "done", url)]))
    assert [a.get("href") for a in root.iter(f"{NS}a")] == [url]
    assert root.get("role") == "group"  # an image would hide its links


def test_a_timeline_is_to_scale():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    svg = timeline([(start + timedelta(days=d), str(d)) for d in (0, 1, 4)])
    a, b, c = (float(x) for x in re.findall(r'cx="([\d.]+)"', svg))
    assert (c - a) == pytest.approx(4 * (b - a), abs=0.3)


def test_one_instant_said_in_several_ways():
    noon = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
    same = [
        noon,
        "2026-01-01T12:00Z",
        "2026-01-01T13:00+01:00",
        datetime(2026, 1, 1, 12),
    ]
    svg = timeline([(when, "x") for when in same])
    assert len(set(re.findall(r'cx="([\d.]+)"', svg))) == 1
    assert "2026-01-01 12:00" in svg
    assert "00:00" not in timeline([(date(2026, 1, 1), "x")])
    assert "1815-06-18" in timeline([(date(1815, 6, 18), "x")])


@pytest.mark.parametrize(
    ("make", "says"),
    [
        (
            lambda: timeline([("2026-01-02", "2026-01-01", "x")]),
            "ends before it starts",
        ),
        (lambda: timeline([("soon", "x")]), "not an ISO date"),
        (lambda: timeline([("2026-01-02", "x"), (3, "y")]), "cannot share an axis"),
        (lambda: timeline([("x",)]), r"an event is \(when, label\)"),
        (lambda: bar_chart([("a", float("nan"))]), "finite number"),
        (lambda: bar_chart([("a", "3")]), "finite number"),
        (lambda: bar_chart([("a", 3)], width=20), "at least 200"),
        (lambda: line_chart({}), "at least one value"),
        (lambda: line_chart({"a": [(0, None)]}), "at least one value"),
        (lambda: line_chart({n: [(0, 1)] for n in "abcd"}), "at most 3 series"),
        (lambda: line_chart({"a": [(0, 1)]}, steps="b"), "names no series"),
    ],
)
def test_data_it_cannot_draw_is_refused_by_name(make, says):
    with pytest.raises(ValueError, match=says):
        make()


def test_nothing_to_show_is_still_a_figure():
    for svg in (status_map([]), timeline([]), bar_chart([])):
        assert ET.fromstring(svg).find(f"{NS}desc").text


def test_bars_start_at_zero_and_keep_their_sizes():
    svg = bar_chart([("a", 10), ("b", 5), ("c", -5)])
    spans = [
        (float(x0), float(x1) + float(q))
        for x0, x1, q in re.findall(r'd="M([\d.]+) [\d.]+H([\d.]+)q(-?[\d.]+) ', svg)
    ]
    assert len({x0 for x0, _ in spans}) == 1
    a, b, c = (x1 - x0 for x0, x1 in spans)
    assert (a, -c) == (pytest.approx(2 * b, abs=0.3), pytest.approx(b, abs=0.3))


def drawn(svg, i=1):
    return re.search(
        rf'class="s-series{i}" stroke-width="2" stroke-dasharray="[^"]*" d="(M[\d.]+ [^h"]*)"',
        svg,
    )[1]


def test_a_reset_target_is_a_vertical_step_and_a_gap_breaks_the_line():
    points = {"a": [(0, 4), (5, 2), (9, 2)]}
    assert "L" in drawn(line_chart(points)) and "V" not in drawn(line_chart(points))
    assert "L" not in drawn(line_chart(points, steps=["a"]))
    assert (
        drawn(line_chart({"a": [(0, 4), (3, 3), (5, None), (7, 2), (9, 2)]})).count("M")
        == 2
    )


def test_series_differ_by_stroke_and_only_several_have_a_legend():
    svg = line_chart({n: [(0, i), (9, i + 1)] for i, n in enumerate("abc")})
    dashes = re.findall(r'stroke-dasharray="([^"]*)"', svg)
    assert dashes[:3] == dashes[3:] and len(set(dashes)) == 3
    assert "h26" not in line_chart({"a": [(0, 1), (9, 2)]})


def test_the_end_values_of_two_lines_that_meet_do_not_overlap():
    svg = line_chart({"a": [(0, 52), (9, 31)], "b": [(0, 40), (9, 30)]})
    ys = [
        y
        for _, y, _, anchor, words in texts(svg)
        if words in ("31", "30") and anchor == "end"
    ]
    assert max(ys) - min(ys) >= 11


def test_a_band_shows_and_one_outside_the_data_does_not():
    svg = line_chart({"a": [(0, 1), (9, 2)]}, bands=[(2, 3, "in"), (20, 30, "out")])
    assert svg.count('class="band"') == 1
    assert "in" in [words for *_, words in texts(svg)]
    assert "out" not in [words for *_, words in texts(svg)]


def test_include_widens_the_scale_and_changes_nothing_else():
    data = {"a": [(3, 0.51), (9, 0.52)]}
    plain, wide = line_chart(data), line_chart(data, include=[0, 1])
    assert ">0<" not in plain and ">0<" in wide and ">1<" in wide
    assert line_chart(data, include=()) == plain


def test_include_refuses_what_is_not_a_number():
    with pytest.raises(ValueError, match="include"):
        line_chart({"a": [(0, 1)]}, include=[float("nan")])


# -- the scale, the kinds of an axis, a lone point, a state's colour ----------------------


def _scale(svg):
    """The words of the value scale, top to bottom as drawn."""
    return [
        "".join(t.itertext())
        for t in ET.fromstring(svg).iter(f"{NS}text")
        if t.get("class") == "mut tnum"
    ]


def _tips(svg):
    """(left, right, words) of every value written on a line's end."""
    for t in ET.fromstring(svg).iter(f"{NS}text"):
        if t.get("class") == "fg tnum rim":
            words = "".join(t.itertext())
            x, wide = float(t.get("x")), text_width(words, 11, weight=600)
            left = x - wide if t.get("text-anchor") == "end" else x
            yield left, left + wide, words


@pytest.mark.parametrize(
    "values, scale",
    [
        ((1000, 1002), ["1,000", "1,000.5", "1,001", "1,001.5", "1,002"]),
        ((999.01, 999.04), ["999.01", "999.02", "999.03", "999.04"]),
        ((-1002, -1000), ["-1,002", "-1,001.5", "-1,001", "-1,000.5", "-1,000"]),
        ((0, 2), ["0", "0.5", "1", "1.5", "2"]),
        ((0, 2_000_000), ["0", "500,000", "1,000,000", "1,500,000", "2,000,000"]),
        ((1e-14, 3e-14), ["1e-14", "1.5e-14", "2e-14", "2.5e-14", "3e-14"]),
    ],
)
def test_the_scale_says_each_of_its_values(values, scale):
    assert _scale(line_chart({"a": list(enumerate(values))})) == scale


def test_a_value_is_written_as_finely_as_its_scale_is_read():
    svg = line_chart({"a": [(0, 1000.4), (1, 1001.46)]})
    assert [words for *_, words in _tips(svg)] == ["1,000.4", "1,001.46"]
    assert "a: 1,000.4 at 0, 1,001.46 at 1" in svg
    # a coarse scale asks for no decimals, and a value under 1000 keeps its four digits
    assert [w for *_, w in _tips(line_chart({"a": [(0, 99999.6), (1, 12.3456)]}))] == [
        "100,000",
        "12.35",
    ]


def test_a_formatter_of_your_own_writes_the_scale_and_the_values():
    svg = line_chart({"a": [(0, 1000), (1, 1002)]}, number=lambda v: f"<{v:.1f}>")
    assert _scale(svg)[1] == "<1000.5>"
    assert [w for *_, w in _tips(svg)] == ["<1000.0>", "<1002.0>"]


@pytest.mark.parametrize(
    "make",
    [
        lambda **kw: timeline([(3, "a"), ("2026-01-01", "b")], **kw),
        lambda **kw: timeline([(3, "2026-01-01", "a")], **kw),
        lambda **kw: line_chart({"a": [(3, 1)], "b": [(date(2026, 1, 1), 2)]}, **kw),
        lambda **kw: line_chart(
            {"a": [("2026-01-01", 1), ("2026-01-02", 2)]}, bands=[(3, 4, "b")], **kw
        ),
    ],
)
@pytest.mark.parametrize("when", [None, str])
def test_numbers_and_dates_share_no_axis_whoever_writes_it(make, when):
    with pytest.raises(ValueError, match="numbers and dates cannot share an axis"):
        make(when=when)


@pytest.mark.parametrize("at", [0, 5, 9, 10])
@pytest.mark.parametrize("value", [7, 1234567])
def test_the_value_of_a_lone_point_stays_in_the_drawing(at, value):
    svg = line_chart({"seen": [(0, 1000000), (10, 1200000)], "next": [(at, value)]})
    plot_right = 360 - 12
    for left, right, words in _tips(svg):
        assert 0 <= left and right <= plot_right + 0.1, words


def test_a_lone_point_beside_a_lines_end_does_not_cover_its_value():
    svg = line_chart({"seen": [(0, 100), (10, 1204)], "next": [(10, 1210)]})
    at_right = [
        float(t.get("y"))
        for t in ET.fromstring(svg).iter(f"{NS}text")
        if t.get("class") == "fg tnum rim" and "".join(t.itertext()) in ("1,204", "1,210")
    ]
    assert len(at_right) == 2 and abs(at_right[0] - at_right[1]) >= 11


@pytest.mark.parametrize("token", ["mut", "fg", "border"])
def test_a_state_is_drawn_in_whichever_token_it_names(token):
    svg = status_map(
        [("a", "paused"), ("b", "done")],
        states={"paused": (token, "M5 3v10M11 3v10"), "done": STATES["done"]},
    )
    light, dark = (FIGURE_TOKENS[mode][token] for mode in ("light", "dark"))
    for colour in (light, dark):
        assert re.search(
            rf"\.s-{token}\{{stroke:var\(--{token}, {colour}\);fill:none", svg
        )


def test_a_state_with_a_token_nobody_has_is_refused_by_name():
    states = {"paused": ("purple", "M5 3v10"), "done": STATES["done"]}
    with pytest.raises(ValueError, match="'paused'.*'purple'.*tokens: .*good"):
        status_map([("a", "paused")], states=states)
    status_map([("a", "done")], states=states)  # not drawn, so not asked for
    # a rule of your own is enough, alone or in a list
    for selector in (".s-purple", ".s-purple, .other"):
        rules = {**FIGURE_RULES, selector: {"stroke": "#808"}}
        assert "stroke:#808" in status_map([("a", "paused")], states=states, rules=rules)


@pytest.mark.parametrize(
    "series, gone_before",
    [
        ({"hi": [(0, 50), (10, 100)], "lo": [(0, 40), (10, 20)], "next": [(10, 60)]}, "60"),
        ({"hi": [(0, 50), (10, 1000)], "lo": [(0, 40), (10, 20)], "next": [(9, 500)]}, "500"),
        ({"hi": [(0, 50), (10, 100)], "lo": [(0, 40), (10, 20)], "next": [(10, 1)]}, "20"),
        ({"a": [(5, 1)], "b": [(5, 2)], "c": [(5, 3)]}, "2"),
    ],
)
def test_a_lone_point_always_has_its_value_and_takes_nobody_elses(series, gone_before):
    said = [words for *_, words in _tips(line_chart(series))]
    assert gone_before in said
    for points in series.values():
        if len(points) == 1:
            assert f"{points[0][1]}" in said


@pytest.mark.parametrize(
    "short", [[(9.7, 1000), (10, 1010)], [(0, 1000), (0.3, 1010)], [(9.99, 1), (10, 2)]]
)
@pytest.mark.parametrize("width", [200, 360])
def test_the_values_of_a_short_line_stay_in_the_plot(short, width):
    svg = line_chart({"a": [(0, 1100), (10, 1200)], "b": short}, width=width)
    scale_right = max(text_width(w, 11) for w in _scale(svg)) + 12
    for left, right, words in _tips(svg):
        assert scale_right <= left and right <= width - 12 + 0.1, words


def test_a_value_wider_than_the_plot_ends_at_its_right():
    svg = line_chart(
        {"a": [(0, 1234567), (1, 1299999)]}, width=200, number=lambda v: f"EUR {v:,.2f}"
    )
    assert all(right <= 200 - 12 + 0.1 for _, right, _ in _tips(svg))


@pytest.mark.parametrize("values", [(0.1 + 0.2, 0.3), (1e16, 1e16 + 4), (5, 5)])
def test_values_equal_but_for_rounding_have_a_scale(values):
    scale = _scale(line_chart({"a": list(enumerate(values))}))
    assert len(set(scale)) == len(scale) >= 2


@pytest.mark.parametrize(
    "selector", ["path.s-purple", "svg .s-purple", ".s-purple:not(.x)", '[class="s-purple"]']
)
def test_any_rule_that_names_the_class_of_a_state_is_enough(selector):
    svg = status_map(
        [("a", "paused")],
        states={"paused": ("purple", "M5 3v10")},
        rules={**FIGURE_RULES, selector: {"stroke": "#808", "fill": "none"}},
    )
    assert "stroke:#808" in svg and "--purple" not in svg  # yours, and none added


def test_a_rule_for_a_longer_name_is_not_enough():
    rules = {**FIGURE_RULES, ".s-purple-2": {"stroke": "#808"}}
    with pytest.raises(ValueError, match="no colour"):
        status_map([("a", "p")], states={"p": ("purple", "M5 3v10")}, rules=rules)


def _covered(svg):
    """The pairs of values written over each other."""
    tips = [
        (left, right, float(t.get("y")), words)
        for (left, right, words), t in zip(
            _tips(svg),
            (
                t
                for t in ET.fromstring(svg).iter(f"{NS}text")
                if t.get("class") == "fg tnum rim"
            ),
        )
    ]
    return [
        (a[3], b[3])
        for i, a in enumerate(tips)
        for b in tips[i + 1 :]
        if a[0] < b[1] and b[0] < a[1] and abs(a[2] - b[2]) < 10
    ]


@pytest.mark.parametrize(
    "series",
    [
        {"a": [(0, 0), (10, 61)], "b": [(0, 100), (10, 59)], "next": [(10, 60)]},
        {"a": [(0, 0), (10, 62)], "b": [(0, 100), (10, 55)], "next": [(10, 58)]},
        {"a": [(5, 1)], "b": [(5, 1.1)], "c": [(5, 1.05)]},
        {"a": [(0, 5), (10, 5)], "b": [(0, 5.1)], "c": [(10, 5.1)]},
        # lone points one by one: each keeps clear of the lone ones before it
        {"a": [(10, 50)], "b": [(10, 50.2)], "c": [(0, 0), (10, 100)]},
        {"a": [(5, 7)], "b": [(5, 7)], "c": [(5, 7)]},
    ],
)
def test_no_value_is_written_over_another(series):
    svg = line_chart(series)
    assert not _covered(svg)
    assert len(list(_tips(svg))) == sum(min(len(points), 2) for points in series.values())


def test_a_lone_value_with_room_is_above_its_point_and_to_its_right():
    svg = line_chart({"a": [(0, 0), (10, 100)], "next": [(5, 20)]})
    root = ET.fromstring(svg)
    point = root.find(f".//{NS}circle[@class='f-series2']")
    word = next(t for t in root.iter(f"{NS}text") if t.text == "20" and "rim" in t.get("class"))
    assert float(word.get("y")) < float(point.get("cy"))
    assert word.get("x") == point.get("cx") and word.get("text-anchor") == "start"


def test_whole_numbers_that_differ_keep_their_scale():
    scale = _scale(line_chart({"a": [(0, 10**13), (1, 10**13 + 5)]}))
    assert scale[0] == "10,000,000,000,000" and scale[-1] == "10,000,000,000,006"


@pytest.mark.parametrize("selector", [".s-mut:hover", "path:not(.s-mut)", ".legend .s-mut"])
def test_a_rule_about_a_token_does_not_take_its_stroke_away(selector):
    states = {"paused": ("mut", "M5 3v10")}
    rules = {**FIGURE_RULES, selector: {"stroke-width": "3"}}
    svg = status_map([("a", "paused")], states=states, rules=rules)
    assert re.search(r"\.s-mut\{stroke:var\(--mut, [^)]*\);fill:none", svg)
    assert svg.index(".s-mut{stroke:var(--mut") < svg.index("stroke-width:3")


def test_a_longer_name_before_the_class_is_not_enough_either():
    rules = {**FIGURE_RULES, ".is-purple": {"stroke": "#808"}}
    with pytest.raises(ValueError, match="no colour"):
        status_map([("a", "p")], states={"p": ("purple", "M5 3v10")}, rules=rules)


def test_a_theme_without_both_modes_is_refused_as_such():
    with pytest.raises(ValueError, match="light"):
        status_map([("a", "p")], states={"p": ("mut", "M5 3v10")}, tokens={"dark": {}})


def _words_of(svg):
    return [t.text for t in ET.fromstring(svg).iter(f"{NS}text")]


def test_bars_that_differ_read_differently():
    words = _words_of(bar_chart([("a", 1234.6), ("b", 1234.9)]))
    assert "1,234.6" in words and "1,234.9" in words


def test_a_reference_near_a_bar_reads_differently():
    words = _words_of(bar_chart([("a", 1234.9)], reference=(1234.6, "limit")))
    assert "1,234.9" in words and "limit: 1,234.6" in words


def test_the_ends_of_a_numeric_axis_read_differently():
    words = _words_of(line_chart({"a": [(1000.2, 1), (1000.8, 2)]}))
    assert "1,000.2" in words and "1,000.8" in words


def test_a_band_on_a_numeric_axis_reads_with_its_own_ends():
    svg = line_chart({"a": [(1000, 1), (2000, 2)]}, bands=[(1200.2, 1200.8, "b")])
    assert "b: 1,200.2 to 1,200.8" in svg


def test_numbered_events_that_differ_read_differently():
    svg = timeline([(1000.2, "a"), (1000.8, "b")])
    words = _words_of(svg)
    assert "1,000.2" in words and "1,000.8" in words


def test_a_difference_that_is_only_rounding_adds_no_decimals():
    words = _words_of(bar_chart([("a", 0.1 + 0.2), ("b", 0.3), ("c", 1500.0)]))
    assert words.count("0.3") == 2 and "1,500" in words


def test_a_residue_beside_zero_adds_no_decimals():
    words = _words_of(bar_chart([("a", 0.1 + 0.2 - 0.3), ("b", 0), ("c", 1234.1), ("d", 0.7)]))
    assert "1,234.1" in words and "0.7" in words

def test_the_rounding_left_by_a_subtraction_adds_no_decimals():
    rows = [("a", 1000.1 - 1000), ("b", 200.1 - 200), ("c", 200.3 - 201)]
    words = _words_of(bar_chart(rows))
    assert words.count("0.1") == 2 and "-0.7" in words


def test_the_rounding_of_a_running_sum_adds_no_decimals():
    total = 0.0
    for _ in range(100_000):  # sum() is exact from Python 3.12 on
        total += 0.01
    words = _words_of(timeline([(total, "a"), (1000, "b")]))
    assert not [w for w in words if w and "999.99" in w and len(w) > 8]


def test_a_cent_between_bars_is_told_beside_a_large_one():
    words = _words_of(bar_chart([("fee", 1500.10), ("tax", 1500.11), ("all", 12_000_000)]))
    assert "1,500.1" in words and "1,500.11" in words
