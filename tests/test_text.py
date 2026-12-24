# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Thor Whalen
"""Text measuring and wrapping, and esc (moved from opsward.svgkit, addaix/opsward#113)."""

import unicodedata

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


# -- code spans that go over several lines ------------------------------------------------


@pytest.mark.parametrize(
    "text",
    [
        "`pip install --upgrade little-library --index-url file:///tmp/files`",
        "run `ls -l /tilde/file/little/illicit.txt /tilde/file/little/list.txt` first",
        "`" + "il/" * 60 + "`",
        "a `" + "illi" * 40 + "` b `il il il il il il il il il il` c",
    ],
)
@pytest.mark.parametrize("width", [60, 100, 150, 230])
def test_every_line_of_a_wrapped_code_span_fits_as_it_is_drawn(text, width):
    lines = wrap(text, width, 13)
    assert all(text_width(line, 13) <= width for line in lines), lines
    assert "".join(lines).replace("`", "").replace(" ", "") == text.replace(
        "`", ""
    ).replace(" ", "")


def test_text_without_a_split_code_span_wraps_as_before():
    assert wrap("run `ls` and `pwd` until the file is found again", 110, 12) == [
        "run `ls` and `pwd`",
        "until the file is",
        "found again",
    ]


# -- letters outside the measured table ---------------------------------------------------


@pytest.mark.parametrize("text", ["図書館", "ひらがな", "한국어", "ＡＢＣ", "、。「"])
@pytest.mark.parametrize("face", ["sans", "serif", "mono"])
def test_wide_characters_are_as_wide_as_they_are_high(text, face):
    assert text_width(text, 10, face) == pytest.approx(10 * len(text))


@pytest.mark.parametrize(
    "accented, plain", [("élève", "eleve"), ("ÀÉÎÕÜ", "AEIOU"), ("Žučňovský", "Zucnovsky")]
)
@pytest.mark.parametrize("face", ["sans", "serif", "sans-i", "mono"])
def test_an_accented_letter_is_as_wide_as_its_base(accented, plain, face):
    for form in ("NFC", "NFD"):  # one character, or a letter and a mark after it
        text = unicodedata.normalize(form, accented)
        assert text_width(text, 10, face) == pytest.approx(text_width(plain, 10, face))


def test_the_two_forms_of_a_hangul_syllable_are_as_wide():
    assert text_width(unicodedata.normalize("NFD", "한국어"), 10) == text_width(
        "한국어", 10
    )


def test_what_is_not_drawn_has_no_width():
    assert text_width("a\u200db\u00ad", 10) == text_width("ab", 10)


def test_a_letter_the_table_does_not_know_is_still_counted():
    assert text_width("Ω", 10) == text_width("ж", 10) > text_width("n", 10)


def test_wrap_never_parts_a_letter_from_its_mark():
    for line in wrap(unicodedata.normalize("NFD", "é" * 60), 100, 13):
        assert not unicodedata.combining(line[0])


@pytest.mark.parametrize(
    "text, drawn",
    [
        ("⚠️", 1.27), ("❤️", 1.27), ("1️⃣", 1.27), ("🚀", 1.27), ("✅", 1.27),  # at 15 px
        ("ư", 0.70), ("ơ", 0.68), ("ľ", 0.34), ("ď", 0.70), ("í", 0.28), ("ï", 0.28),
    ],
)  # fmt: skip
def test_what_a_browser_draws_wider_than_its_base_is_not_under_measured(text, drawn):
    """``drawn``: the widest of the system faces, measured in Chrome, in em."""
    assert drawn - 0.005 <= text_width(text, 1) <= drawn + 0.12


def test_a_line_of_emoji_is_not_taken_for_a_narrow_one():
    text = "⚠️ stale ⚠️ red ⚠️ late ❤️ ok ⚠️ slow ❤️ good"  # Chrome draws it 321 px wide
    assert text_width(text, 15) >= 320 and len(wrap(text, 276, 15)) > 1


@pytest.mark.parametrize("letter", ["e\u0301", "⚠\ufe0f", "x\u200d"])
def test_no_column_is_narrow_enough_to_part_a_letter_from_its_mark(letter):
    assert wrap(letter * 3, 5, 13) == [letter] * 3


def test_an_unknown_face_is_an_error_also_for_no_text():
    with pytest.raises(KeyError, match="faces"):
        text_width("", 10, "fantasy")
