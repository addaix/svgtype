# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Thor Whalen
"""Text measuring and wrapping, and esc (moved from opsward.svgkit, addaix/opsward#113)."""

import pytest

from svgtype import (
    CAPS_TRACK,
    caps_width,
    char_widths,
    esc,
    fit_size,
    text_width,
    wrap,
    wrap_name,
    wrap_path,
)


def test_the_width_table_ships_with_the_package():
    assert {"sans", "sans-bold", "sans-semibold", "sans-italic"} <= set(char_widths())


def test_backticked_spans_count_as_mono():
    assert text_width("`abc`", 10) == pytest.approx(3 * 0.602 * 10 * 0.92)


def test_bold_is_wider_than_regular():
    assert text_width("Hamburg", 12, weight=700) > text_width("Hamburg", 12)


def test_italic_face():
    assert text_width("abc", 10, "sans-i") > 0


def test_unknown_face_says_which_exist():
    with pytest.raises(KeyError, match="faces"):
        text_width("abc", 10, "fantasy")


def test_caps_width_adds_tracking_after_every_letter():
    bold_capitals = text_width("AB", 10, weight=700)
    assert caps_width("ab", 10) == pytest.approx(bold_capitals + 2 * CAPS_TRACK * 10)


def test_wrap_fits_and_breaks_long_words():
    lines = wrap("w" * 60, 100, 15)
    assert len(lines) > 1 and all(text_width(x, 15) <= 100 for x in lines)


def test_wrap_avoids_a_one_word_last_line_when_it_can():
    from svgtype.text import _greedy

    text = "the quick brown fox jumps over the lazy dog again"
    rescued = 0
    for width in range(120, 400, 3):
        lines = wrap(text, width, 12)
        assert all(text_width(x, 12) <= width for x in lines)
        greedy = _greedy(text, width, 12, "sans", 400)
        assert len(lines) == len(greedy)  # never adds a line
        if " " not in greedy[-1] and " " in lines[-1]:
            rescued += 1
    assert rescued  # some width had a one-word last line that wrap avoided


def test_wrap_keeps_code_spans_balanced():
    for line in wrap("run `a very long command with spaces` now", 60, 12):
        assert line.count("`") % 2 == 0


def test_wrap_path_and_name_break_only_at_separators():
    assert wrap_name("prior_art_nudge.py", 103, 13.5) == ["prior_art_", "nudge.py"]
    lines = wrap_path("aa/bb/cc/dd", 30, 10)
    assert len(lines) > 1 and "".join(lines) == "aa/bb/cc/dd"
    assert all(line.endswith("/") for line in lines[:-1])


def test_fit_size_shrinks_to_fit_down_to_the_floor():
    assert fit_size("abcdef", 200, 10) == 10
    small = fit_size("abcdef", 20, 10)
    assert 6 <= small < 10
    assert fit_size("x" * 500, 1, 10) == 6.0


def test_esc_drops_what_xml_forbids():
    assert esc("a\x00b\x1fc￾") == "abc"
    assert esc("<&\"'>") == "&lt;&amp;&quot;&#x27;&gt;"


def test_measures_match_the_values_pinned_when_they_left_opsward():
    """Values opsward.svgkit gave before the move (addaix/opsward#113): a change to the
    table or the arithmetic shows here."""
    assert text_width("Hamburg Wy", 14) == pytest.approx(84.826)
    assert text_width("ab `cd` ef", 12, "serif", 700) == pytest.approx(46.90416)
    assert caps_width("Skill", 10) == pytest.approx(33.19)
    assert wrap("the quick brown fox jumps over the lazy dog again", 150, 12) == [
        "the quick brown fox jumps",
        "over the lazy dog again",
    ]
    assert fit_size("opsward-weekly-report", 120, 16) == 9.6
