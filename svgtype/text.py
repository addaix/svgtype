# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Thor Whalen
"""Measure and wrap text for SVG, which neither measures nor wraps it.

The drawing must lay text out before a browser sees it, with no font file and no
renderer: :func:`text_width` estimates a string's width from a measured per-character
table (``data/char_widths.json``: per face and weight, the widest of the common system
faces, measured in a browser, in em). The faces are system stacks (:data:`SANS`,
:data:`MONO`), since an SVG shown as an ``<img>`` cannot load a web font.

- :func:`text_width`, :func:`caps_width`: estimated widths; backticked spans count as
  mono at :data:`CODE_EM` of the size, an accented letter as its base letter, a Chinese,
  Japanese or Korean character as one em, an emoji as :data:`EMOJI_EM`.
- :func:`wrap`: greedy word wrap that avoids a one-word last line and breaks over-long
  words; :func:`wrap_path` and :func:`wrap_name` break monospace paths and identifiers
  only at their separators.
- :func:`fit_size`: the largest size at which a string fits a width.
"""

from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from importlib.resources import files
from typing import Iterable

SANS = (
    "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
)
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
FONTS = {"sans": SANS, "mono": MONO}
CAPS_TRACK = 0.08  # em of letter-spacing on capitals labels
CODE_EM = 0.92  # `code` spans inside prose are set at this fraction of the prose size
MONO_ADVANCE = 0.602  # em advance of every character of the common monospace faces
EMOJI_EM = 1.27  # em advance of an emoji at text sizes
HORN = "\u031b"  # drawn beside its letter (Vietnamese), as the caron of a small d, l or t is
_EMOJI_STYLE = re.compile(".\ufe0f")


@lru_cache(maxsize=1)
def char_widths() -> dict:
    """The measured table: face key (``sans``, ``sans-bold``, ``serif-italic``...) to
    character to advance in em."""
    raw = files("svgtype").joinpath("data", "char_widths.json").read_text("utf-8")
    return json.loads(raw)


def _table(face: str, weight: int) -> dict:
    if face.endswith("-i"):
        return char_widths()[face[:-2] + "-italic"]
    key = face + ("" if weight < 600 else "-semibold" if weight < 700 else "-bold")
    try:
        return char_widths()[key]
    except KeyError:
        faces = sorted(k for k in char_widths() if not k.startswith("_"))
        raise KeyError(
            f"no width table for face {face!r} at weight {weight}; faces: {faces} "
            "('mono', or a face with '-i' for italic)"
        ) from None


def _is_mark(ch: str) -> bool:
    """Whether ``ch`` is drawn on the letter before it, or not at all (an accent, a joiner)."""
    return unicodedata.category(ch) in ("Mn", "Me", "Cf")


@lru_cache(maxsize=8192)
def _em(ch: str, face: str, weight: int) -> float:
    """The advance of one character in em: measured, or by its kind for one the table lacks.

    >>> [_em(ch, "sans", 400) for ch in ("\u0301", "図", "🚀")] == [0, 1, EMOJI_EM]
    True
    """
    table = {} if face == "mono" else _table(face, weight)
    other = MONO_ADVANCE if face == "mono" else table["M"] * 0.8
    if ch in table:
        return table[ch]
    if _is_mark(ch):
        return 0.0
    if unicodedata.east_asian_width(ch) in ("W", "F"):
        return EMOJI_EM if unicodedata.category(ch) == "So" else 1.0
    base, *marks = unicodedata.normalize("NFD", ch)
    if face == "mono" or base not in table:
        return other
    beside = HORN in marks or (marks and base in "dilt")
    return table[base] + (0.13 if beside else 0.0)


def _advance(s: str, size: float, face: str, weight: int) -> float:
    if face == "mono" and s.isascii():
        return len(s) * MONO_ADVANCE * size
    if face != "mono":  # an unknown face is an error, also for no text
        table = _table(face, weight)
        if s.isascii():
            return sum(table.get(ch, table["M"] * 0.8) for ch in s) * size
    # what is drawn as one character is measured as one: a letter and its accent, and a sign
    # with the selector that makes it an emoji
    s = _EMOJI_STYLE.sub("\U0001f600", unicodedata.normalize("NFC", s))
    return sum(_em(ch, face, weight) for ch in s) * size


def text_width(text: str, size: float, face: str = "sans", weight: int = 400) -> float:
    """Estimated rendered width; backticked spans count as mono at :data:`CODE_EM`.

    >>> text_width("abc", 10, "mono") == 3 * MONO_ADVANCE * 10
    True
    >>> text_width("WWW", 10) > text_width("iii", 10)
    True
    """
    return sum(
        _advance(seg, size * CODE_EM, "mono", 400)
        if i % 2
        else _advance(seg, size, face, weight)
        for i, seg in enumerate(text.split("`"))
    )


def caps_width(text: str, size: float) -> float:
    """Width of ``text`` set as a capitals label: bold capitals tracked by :data:`CAPS_TRACK`.

    The tracking follows every letter, the last one too (as SVG's ``letter-spacing`` does).
    """
    return _advance(text.upper(), size, "sans", 700) + len(text) * CAPS_TRACK * size


def _reopened(line: str) -> str:
    """The backtick the line after ``line`` starts with: one if a code span goes on, or none."""
    return "`" * (line.count("`") % 2)


def _break_word(
    word: str, width: float, size: float, face: str, weight: int, tick: str = ""
) -> list[str]:
    """Cut a word wider than the column into pieces that fit. ``tick`` is a backtick if the
    word starts inside a code span; it is measured, not returned."""
    letters: list[str] = []  # each with its marks, which stay with it
    for ch in word:
        if letters and _is_mark(ch):
            letters[-1] += ch
        else:
            letters.append(ch)
    pieces, cur = [], ""
    for ch in letters:
        if cur and text_width(tick + cur + ch, size, face, weight) > width:
            pieces.append(cur)
            tick, cur = _reopened(tick + cur), ch
        else:
            cur += ch
    return pieces + [cur]


def _greedy(text: str, width: float, size: float, face: str, weight: int) -> list[str]:
    # `code` spans are kept balanced on each line: ``tick`` opens a line that starts inside one,
    # and is there when the line is measured, so it is measured in the face it is drawn in
    lines, cur, tick = [], "", ""
    for word in text.split():
        inside = _reopened(tick + cur)
        for piece in (
            _break_word(word, width, size, face, weight, inside)
            if text_width(inside + word, size, face, weight) > width
            else [word]
        ):
            cand = f"{cur} {piece}" if cur else piece
            if cur and text_width(tick + cand, size, face, weight) > width:
                lines.append(tick + cur)
                tick, cur = _reopened(tick + cur), piece
            else:
                cur = cand
    if cur:
        lines.append(tick + cur)
    return [line + _reopened(line) for line in lines]


#: Narrower measures :func:`wrap` tries, as fractions of the width, to avoid a one-word
#: last line without adding a line.
NARROWER = (0.95, 0.9, 0.85, 0.8, 0.75)


def wrap(
    text: str, width: float, size: float, face: str = "sans", weight: int = 400
) -> list[str]:
    """Greedy word wrap that avoids a one-word last line when a narrower measure can.

    >>> wrap("one two three", 1000, 10)
    ['one two three']
    >>> all(text_width(x, 15) <= 100 for x in wrap("w" * 60, 100, 15))
    True
    """
    lines = _greedy(text, width, size, face, weight)
    if len(lines) > 1 and " " not in lines[-1].strip():
        for k in NARROWER:
            alt = _greedy(text, width * k, size, face, weight)
            if len(alt) == len(lines) and " " in alt[-1].strip():
                return alt
    return lines


def _wrap_tokens(tokens: Iterable[str], width: float, size: float) -> list[str]:
    lines, cur = [], ""
    for tok in tokens:
        if cur and _advance((cur + tok).rstrip(), size, "mono", 400) > width:
            lines.append(cur.rstrip())
            cur = tok
        else:
            cur += tok
    return lines + ([cur.rstrip()] if cur.strip() else [])


def wrap_path(path: str, width: float, size: float) -> list[str]:
    """Wrap a monospace path list, breaking only after ``/`` or a space.

    >>> wrap_path("a/b/c d/e", 1000, 10)
    ['a/b/c d/e']
    """
    return _wrap_tokens(re.findall(r"[^/ ]*[/ ]?", path), width, size)


def wrap_name(name: str, width: float, size: float) -> list[str]:
    """Wrap a monospace identifier, breaking only after ``_``, ``-``, ``.`` or ``/``.

    >>> wrap_name("prior_art_nudge.py", 103, 13.5)
    ['prior_art_', 'nudge.py']
    """
    return _wrap_tokens(re.findall(r"[^_./-]*[_./-]?", name), width, size)


def fit_size(
    text: str,
    width: float,
    size: float,
    *,
    face: str = "mono",
    weight: int = 700,
    floor: float = 0.6,
    caps: bool = False,
) -> float:
    """The largest size up to ``size`` (down to ``floor`` of it) at which ``text`` fits.

    ``caps=True`` measures it as a capitals label (:func:`caps_width`), whose width is
    not ``text_width``'s.

    >>> fit_size("abcdef", 200, 10, caps=True)
    10
    >>> fit_size("abcdef", 20, 10, caps=True) < 10
    True
    """
    w = caps_width(text, size) if caps else text_width(text, size, face, weight)
    return round(size if w <= width else max(size * floor, size * width / w), 1)
