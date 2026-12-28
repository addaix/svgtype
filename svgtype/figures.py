# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Thor Whalen
"""Small figures on the shared style block: a status map, a timeline, a bar chart, a line chart.

Each function takes data and returns one self-contained SVG string: no script, colours as
``var(--token, #hex)`` in light and dark (:func:`svgtype.style.style_block`), text wrapped
in advance to a phone's width by default. So one string works inlined in a page, as an
``<img>``, and opened alone.

- :func:`status_map`: items and the state each is in.
- :func:`timeline`: dated events and spans, to scale on one time axis.
- :func:`bar_chart`: labels and values, from one zero line.
- :func:`line_chart`: values over time or over a number, with shaded intervals.

Colour never carries a meaning alone: a state has a glyph and its word, a line its stroke
style. :data:`FIGURE_TOKENS`, :data:`FIGURE_RULES` and :data:`STATES` are the tables they
draw from; pass your own to restyle or to name other states.

>>> svg = status_map([("Tests", "done"), ("Deploy", "blocked")], title="Release")
>>> svg.startswith("<svg") and "1 done, 1 blocked" in svg
True
"""

from __future__ import annotations

import math
import re
from datetime import date, datetime, timedelta, timezone
from functools import partial
from typing import Callable, Iterable, Mapping, Optional, Sequence, Union

from svgtype.escape import esc
from svgtype.style import (
    RULES,
    TOKENS,
    Rules,
    Theme,
    merge_themes,
    style_block,
)
from svgtype.text import CODE_EM, text_width, wrap

#: A point on an axis: a number, a date, or an ISO date or time as text.
When = Union[float, date, datetime, str]

#: :data:`~svgtype.style.TOKENS` and the colours of the marks: three series, four states.
FIGURE_TOKENS: Theme = merge_themes(
    TOKENS,
    {
        "light": dict(
            series1="#257de0", series2="#f47230", series3="#00b894",
            good="#0a8a1c", busy="#257de0", warn="#a86200", bad="#c93030",
        ),
        "dark": dict(
            series1="#338ced", series2="#e76624", series3="#00a888",
            good="#0aac23", busy="#338ced", warn="#fbb315", bad="#eb6263",
        ),
    },
)  # fmt: skip

_STROKED = {"fill": "none", "stroke-linecap": "round", "stroke-linejoin": "round"}
#: The classes the figures use. A band has a fill of its own: one filled with the ground's
#: colour would not show.
FIGURE_RULES: Rules = {
    **{k: RULES[k] for k in ("text", ".mono", ".tnum", ".fg", ".mut", ".rule", ".cardf")},
    ".rule2": {"stroke": "$strong"},
    # a value written over a line keeps a rim of the ground around it
    ".rim": {"paint-order": "stroke", "stroke": "$bg", "stroke-width": "3"},
    ".band": {"fill": "$strong", "fill-opacity": "0.18"},
    **{f".f-{n}": {"fill": f"${n}"} for n in ("series1", "series2", "series3")},
    **{
        f".s-{n}": {"stroke": f"${n}", **_STROKED}
        for n in ("series1", "series2", "series3", "good", "busy", "warn", "bad", "strong")
    },
}  # fmt: skip

#: State to its token and its glyph, drawn as strokes on a 16 by 16 square. The shapes
#: differ as much as the colours do.
STATES: Mapping[str, tuple[str, str]] = {
    "done": ("good", "M3 8.5 6.5 12 13 4.5"),
    "running": ("busy", "M5 3 12.5 8 5 13Z"),
    "waiting": ("warn", "M8 2a6 6 0 1 0 .01 0M8 5v3.4l2.4 1.4"),
    "blocked": ("bad", "M4 4l8 8M12 4l-8 8"),
    "todo": ("strong", "M8 3a5 5 0 1 0 .01 0"),
}

#: The stroke of each series of a line chart, in order: told apart without colour.
DASHES = ("", "6 4", "1.5 4")

WIDTH = 360  # a phone's
TITLE, LABEL, SMALL = 14, 13, 11  # font sizes
LINE = 1.35  # line height, in font sizes
PAD = 12
BAR = 14  # a bar's thickness


# -- text and numbers ---------------------------------------------------------------------


def _spans(line: str, size: float) -> str:
    """A line's content, its backticked spans in the monospace face they were measured in."""
    return "".join(
        f'<tspan class="mono" font-size="{size * CODE_EM:g}">{esc(part)}</tspan>'
        if i % 2
        else esc(part)
        for i, part in enumerate(line.split("`"))
        if part
    )


def _text(x, y, line, size, cls="fg", anchor="", weight=400) -> str:
    more = f' text-anchor="{anchor}"' if anchor else ""
    more += f' font-weight="{weight}"' if weight != 400 else ""
    return (
        f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" font-size="{size}"{more}>'
        f"{_spans(line, size)}</text>"
    )


def _lines(x, top, lines, size, cls="fg", anchor="", weight=400) -> list[str]:
    """Lines of text whose first one's top is at ``top``."""
    return [
        _text(x, top + size * (1 + LINE * i), line, size, cls, anchor, weight)
        for i, line in enumerate(lines)
    ]


def _magnitude(value: float) -> int:
    """The power of ten a number starts at: 2 for 500, -1 for 0.5."""
    return math.floor(math.log10(abs(value)) + 1e-9)


def _number(value: float, step: Optional[float] = None) -> str:
    """A value as a person writes it. On a scale of a given ``step`` it keeps one decimal
    more than the step has, so that two ticks never read the same.

    >>> _number(1284000.0), _number(0.12345), _number(12.5), _number(-3)
    ('1,284,000', '0.1235', '12.5', '-3')
    >>> _number(1000.5), _number(1000.5, step=0.5), _number(1000.46, step=0.5)
    ('1,000', '1,000.5', '1,000.46')
    """
    decimals = max(0, 1 - _magnitude(step)) if step else 0
    if value == int(value):
        return f"{value:,.0f}"
    if abs(value) >= 1000:
        text = f"{value:,.{decimals}f}"
        return text.rstrip("0").rstrip(".") if decimals else text
    return f"{value:.{max(4, _magnitude(value) + 1 + decimals)}g}"


def _step(values: Iterable[float], *, tolerance: float = 1e-12) -> Optional[float]:
    """The smallest difference between values that differ by more than rounding, for
    :func:`_number` to keep them apart. ``tolerance`` is what counts as rounding, as a
    share of the largest value.

    >>> round(_step([1234.9, 1234.6, 2000]), 3), _step([0.1 + 0.2, 0.3])
    (0.3, None)
    """
    ordered = sorted(set(values))
    # rounding is judged against the largest value: a residue beside zero is no step
    least = tolerance * max(map(abs, ordered), default=0)
    gaps = (b - a for a, b in zip(ordered, ordered[1:]))
    return min((gap for gap in gaps if least < gap < math.inf), default=None)


#: Instants are counted from here; Windows cannot turn an earlier one back by itself.
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _finite(value, what: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        try:
            value = float(value) if not isinstance(value, (bool, str)) else None
        except (TypeError, ValueError):
            value = None
    if value is None or not math.isfinite(value):
        raise ValueError(f"{what} must be a finite number")
    return float(value)


def _instant(value: When, what: str) -> tuple[float, str]:
    """A point on an axis as a number, and its kind: ``number``, ``day`` or ``time``.

    >>> _instant("2026-01-02", "x")[1], _instant("2026-01-02T03:04Z", "x")[1], _instant(3, "x")
    ('day', 'time', (3.0, 'number'))
    """
    kind = "time"
    if isinstance(value, str):
        text = re.sub(r"[zZ]$", "+00:00", value.strip())
        kind = "day" if re.fullmatch(r"\d{4}-\d\d-\d\d", text) else "time"
        try:
            value = datetime.fromisoformat(text)
        except ValueError:
            raise ValueError(f"{what}: {value!r} is not an ISO date or time") from None
    elif isinstance(value, date) and not isinstance(value, datetime):
        kind, value = "day", datetime(value.year, value.month, value.day)
    if isinstance(value, datetime):
        zone = value.tzinfo or timezone.utc  # a time that names no zone is read as UTC
        return value.replace(tzinfo=zone).timestamp(), kind
    return _finite(value, what), "number"


def _axis_format(
    kinds: Iterable[str], what: str, written: Iterable[float]
) -> Callable[[float], str]:
    """How the points of one axis are written; they must all be numbers or all be dates.
    ``written`` are the points that get a label: numbers that differ read differently."""
    kinds = set(kinds)
    if "number" in kinds:
        if len(kinds) > 1:
            raise ValueError(f"{what}: numbers and dates cannot share an axis")
        return partial(_number, step=_step(written))
    form = "%Y-%m-%d" if kinds <= {"day"} else "%Y-%m-%d %H:%M"
    return lambda at: (_EPOCH + timedelta(seconds=at)).strftime(form)


def _ticks(low: float, high: float, count: int = 4) -> list[float]:
    """Round numbers that hold ``low`` to ``high``, about ``count`` steps of 1, 2 or 5.

    >>> _ticks(0, 97), _ticks(3, 3)
    ([0.0, 50.0, 100.0], [2.0, 3.0, 4.0])
    """
    if high - low <= 1e-14 * max(abs(low), abs(high)):  # equal, but for rounding
        low, high = low - (abs(low) / 4 or 1), high + (abs(high) / 4 or 1)
        count = 2
    rough = (high - low) / count
    power = math.floor(math.log10(rough))
    unit = 10.0**power
    step = next(k * unit for k in (1, 2, 5, 10) if k * unit >= rough * (1 - 1e-9))
    first, last = math.floor(low / step + 1e-9), math.ceil(high / step - 1e-9)
    return [round(i * step, max(12, 1 - power)) for i in range(first, last + 1)]


# -- the frame ----------------------------------------------------------------------------


def _title(title: str, width: float) -> tuple[list[str], float]:
    """The title's elements, and where the drawing under it starts."""
    if not title:
        return [], PAD
    lines = wrap(title, width - 2 * PAD, TITLE, weight=600)
    return (
        _lines(PAD, PAD - 2, lines, TITLE, weight=600),
        PAD + len(lines) * TITLE * LINE + 6,
    )


def _figure(
    parts: Iterable[str], *, width, height, title, says, scope, tokens, rules, var_prefix,
    linked=False,
) -> str:  # fmt: skip
    """The whole SVG: its root, style and ground, then ``parts``. ``says`` is the data in
    words, for a reader who does not see the drawing."""
    # an image hides what is in it from a screen reader, so one with links is a group
    role = "group" if linked else "img"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" class="{scope}" role="{role}" '
        f'aria-label="{esc(title or says)}" width="{width:g}" height="{height:.0f}" '
        f'viewBox="0 0 {width:g} {height:.0f}" style="max-width:100%;height:auto">'
        f"<desc>{esc(says)}</desc>"
        f"{style_block(scope, tokens=tokens, rules=rules, var_prefix=var_prefix)}"
        f'<rect class="cardf" width="100%" height="100%"/>{"".join(parts)}</svg>'
    )


def _check_width(width: float) -> None:
    if not _finite(width, "width") >= 200:
        raise ValueError(f"width must be at least 200, got {width!r}")


def _link(url: str, inside: str) -> str:
    """``inside`` as a link. Only a web, mail or relative address: another scheme could
    run a script where the drawing is inlined."""
    scheme = re.match(r"([^/?#]*?):", re.sub(r"[\x00-\x20]", "", url))
    if scheme and scheme[1].lower() not in ("http", "https", "mailto"):
        raise ValueError(f"a link must be http, https, mailto or relative, not {url!r}")
    return f'<a href="{esc(url)}">{inside}</a>'


# -- the figures --------------------------------------------------------------------------


def _with_strokes(rules: Rules, tokens: Theme, drawn: Mapping[str, str]) -> Rules:
    """``rules``, after a stroke rule for each token of ``drawn`` (state to token) that has
    none: what your rules say of its class still wins."""
    colours = merge_themes(tokens)["light"]
    added = {}
    for state, token in drawn.items():
        if f".s-{token}" in rules:
            continue
        if token in colours:
            added[f".s-{token}"] = {"stroke": f"${token}", **_STROKED}
            continue
        named = re.compile(rf"(?<![\w-])s-{re.escape(token)}(?![\w-])")
        if not any(named.search(selector) for selector in rules):
            raise ValueError(
                f"the state {state!r} has the token {token!r}, which has no colour; "
                f"tokens: {', '.join(sorted(colours))}"
            )
    return {**added, **rules}


def status_map(
    items: Iterable[Sequence],
    *,
    title: str = "",
    states: Mapping[str, tuple[str, str]] = STATES,
    width: float = WIDTH,
    scope: str = "fig",
    tokens: Theme = FIGURE_TOKENS,
    rules: Rules = FIGURE_RULES,
    var_prefix: Optional[str] = "",
) -> str:
    """Items and the state each is in: ``(label, state)`` or ``(label, state, link)``.

    Each row has the state's glyph, the label, and the state's word; a count of each state
    is written on top. ``states`` maps a state to its token and glyph (:data:`STATES`); the
    token is any of the theme's, and the glyph is stroked in its colour.

    >>> svg = status_map([("Docs", "done", "https://example.org/docs")])
    >>> '<a href="https://example.org/docs">' in svg
    True
    >>> status_map([("Docs", "finished")])
    Traceback (most recent call last):
      ...
    ValueError: 'Docs' has the state 'finished'; states: done, running, waiting, blocked, todo
    """
    _check_width(width)
    rows = [(str(r[0]), r[1], r[2] if len(r) > 2 else None) for r in items]
    for label, state, _ in rows:
        if state not in states:
            raise ValueError(
                f"{label!r} has the state {state!r}; states: {', '.join(states)}"
            )
    parts, y = _title(title, width)
    counts = {s: sum(r[1] == s for r in rows) for s in states}
    summary = ", ".join(f"{n} {s}" for s, n in counts.items() if n) or "nothing to show"
    lines = wrap(summary, width - 2 * PAD, SMALL)
    parts += _lines(PAD, y, lines, SMALL, "mut")
    y += len(lines) * SMALL * LINE + 8
    rules = _with_strokes(
        rules, tokens, {s: states[s][0] for s, n in counts.items() if n}
    )
    words = max((text_width(s, SMALL) for s, n in counts.items() if n), default=0)
    words = min(words, width / 3)
    room = width - 2 * PAD - 24 - words - 10
    for label, state, url in rows:
        token, glyph = states[state]
        lines = wrap(label, room, LABEL) or [""]
        said = wrap(state, words + 0.1, SMALL)
        tall = max(len(lines) * LABEL, len(said) * SMALL) * LINE
        parts.append(f'<path class="rule" d="M{PAD} {y:.1f}H{width - PAD:g}"/>')
        text = "".join(_lines(PAD + 24, y + 6, lines, LABEL))
        parts += [
            f'<path class="s-{token}" stroke-width="2" d="{glyph}" '
            f'transform="translate({PAD} {y + 6:.1f})"/>',
            _link(url, text) if url else text,
            *_lines(width - PAD, y + 7, said, SMALL, "mut", "end"),
        ]
        y += tall + 12
    says = "; ".join(f"{label}: {state}" for label, state, _ in rows) or summary
    return _figure(
        parts, width=width, height=y + 4, title=title, says=says, scope=scope,
        tokens=tokens, rules=rules, var_prefix=var_prefix,
        linked=any(url for *_, url in rows),
    )  # fmt: skip


def timeline(
    events: Iterable[Sequence],
    *,
    title: str = "",
    when: Optional[Callable[[float], str]] = None,
    width: float = WIDTH,
    scope: str = "fig",
    tokens: Theme = FIGURE_TOKENS,
    rules: Rules = FIGURE_RULES,
    var_prefix: Optional[str] = "",
) -> str:
    """Dated events and spans on one time axis: ``(when, label)`` or ``(start, end, label)``.

    Drawn to scale, first start first: an event is a dot, a span a bar. A time is a
    ``date``, a ``datetime``, ISO text, or a number; one that names no zone is read as UTC.
    A bare date is the start of its day, so a span drawn through the end of a day ends on
    the next one. ``when`` writes an instant (seconds since 1970, or the number given).

    >>> svg = timeline([("2026-03-01", "2026-03-09", "Build"), ("2026-03-10", "Ship")])
    >>> "2026-03-01 to 2026-03-09" in svg
    True
    """
    _check_width(width)
    rows, kinds = [], []
    for event in events:
        *times, label = event
        if len(times) not in (1, 2):
            raise ValueError(
                f"an event is (when, label) or (start, end, label): {event!r}"
            )
        ends, found = zip(*(_instant(t, repr(label)) for t in times))
        if ends[-1] < ends[0]:
            raise ValueError(f"{label!r} ends before it starts")
        kinds += found
        rows.append((ends, str(label)))
    times = [t for ends, _ in rows for t in ends]
    # refuses a mixed axis, whoever writes it
    dated = _axis_format(kinds, "timeline", times)
    write = when or dated
    rows.sort(key=lambda row: row[0][0])
    parts, y = _title(title, width)
    low = min((ends[0] for ends, _ in rows), default=0)
    high = max((ends[-1] for ends, _ in rows), default=0)
    left, right = PAD + 5, width - PAD - 5
    at = lambda t: (
        left + (right - left) * ((t - low) / (high - low) if high > low else 0.5)
    )
    said = []
    for ends, label in rows:
        dates = " to ".join(write(t) for t in ends)
        said.append(f"{dates}: {label}")
        for lines, size, cls in (
            (wrap(label, width - 2 * PAD, LABEL), LABEL, "fg"),
            (wrap(dates, width - 2 * PAD, SMALL), SMALL, "mut"),
        ):
            parts += _lines(PAD, y, lines, size, cls)
            y += len(lines) * size * LINE
        y += 9
        parts.append(f'<path class="rule" d="M{PAD} {y:.1f}H{width - PAD:g}"/>')
        if len(ends) == 1:
            mark = (
                f'<circle class="f-series1" cx="{at(ends[0]):.1f}" cy="{y:.1f}" r="5"/>'
            )
        else:
            wide = max(at(ends[1]) - at(ends[0]), 3)
            mark = (
                f'<rect class="f-series1" x="{at(ends[0]):.1f}" y="{y - 4:.1f}" '
                f'width="{wide:.1f}" height="8" rx="3"/>'
            )
        parts.append(mark)
        y += 16
    return _figure(
        parts, width=width, height=y, title=title, says="; ".join(said) or "no events",
        scope=scope, tokens=tokens, rules=rules, var_prefix=var_prefix,
    )  # fmt: skip


def bar_chart(
    rows: Iterable[Sequence],
    *,
    title: str = "",
    unit: str = "",
    reference: Optional[tuple[float, str]] = None,
    number: Optional[Callable[[float], str]] = None,
    width: float = WIDTH,
    scope: str = "fig",
    tokens: Theme = FIGURE_TOKENS,
    rules: Rules = FIGURE_RULES,
    var_prefix: Optional[str] = "",
) -> str:
    """Horizontal bars from one zero line: ``rows`` are ``(label, value)``, in your order.

    Each bar has its value at its end; a negative one runs to the left. ``unit`` is written
    once, under the title. ``reference`` is ``(value, name)``: a limit or a target, drawn as
    a dashed line across the bars. ``number`` writes a value; without it, values that
    differ read differently.

    >>> svg = bar_chart([("north", 25), ("south", 4)], unit="items", reference=(20, "target"))
    >>> "target: 20" in svg and svg.count('class="f-series1"')
    2
    """
    _check_width(width)
    rows = [(str(label), _finite(v, f"the value of {label!r}")) for label, v in rows]
    limit = _finite(reference[0], "the reference") if reference else 0.0
    written = [v for _, v in rows] + ([limit] if reference else [])
    # bars are often differences (after less before), which carry more rounding
    number = number or partial(_number, step=_step(written, tolerance=1e-9))
    parts, y = _title(title, width)
    if unit:
        lines = wrap(unit, width - 2 * PAD, SMALL)
        parts += _lines(PAD, y, lines, SMALL, "mut")
        y += len(lines) * SMALL * LINE + 6
    longest = max((text_width(label, LABEL) for label, _ in rows), default=0)
    names = min(longest, (width - 2 * PAD) * 0.4)
    ends = [text_width(number(v), SMALL) + 6 for _, v in rows]
    low = min([0.0, limit, *(v for _, v in rows)])
    high = max([0.0, limit, *(v for _, v in rows)])
    # room beside the plot for the values written at the bars' ends
    left = (
        PAD + names + 10 + max((e for e, (_, v) in zip(ends, rows) if v < 0), default=0)
    )
    right = width - PAD - max((e for e, (_, v) in zip(ends, rows) if v >= 0), default=0)
    at = lambda v: (
        left + (right - left) * ((v - low) / (high - low) if high > low else 0)
    )
    said = [f"{label}: {number(v)}" for label, v in rows]
    if reference:
        name = f"{reference[1]}: {number(limit)}"
        said.append(name)
        lines = wrap(name, width - 2 * PAD, SMALL)
        half = max(text_width(line, SMALL) for line in lines) / 2
        x = min(max(at(limit), PAD + half), width - PAD - half)
        parts += _lines(x, y, lines, SMALL, "mut", "middle")
        y += len(lines) * SMALL * LINE + 5
    top = y
    for label, v in rows:
        lines = wrap(label, names + 0.1, LABEL) or [""]
        tall = max(len(lines) * LABEL * LINE, BAR)
        x0, x1, mid = at(0), at(v), y + tall / 2
        parts += _lines(PAD, mid - len(lines) * LABEL * LINE / 2, lines, LABEL)
        if v:
            r = min(4, abs(x1 - x0))  # square at the zero line, rounded at the value
            s = 1 if v > 0 else -1
            parts.append(
                f'<path class="f-series1" d="M{x0:.1f} {mid - BAR / 2:.1f}H{x1 - s * r:.1f}'
                f"q{s * r:.1f} 0 {s * r:.1f} {r:.1f}v{BAR - 2 * r:.1f}"
                f'q0 {r:.1f} {-s * r:.1f} {r:.1f}H{x0:.1f}Z"/>'
            )
        side = ("", 6) if v >= 0 else ("end", -6)
        parts.append(
            _text(x1 + side[1], mid + 4, number(v), SMALL, "mut tnum", side[0])
        )
        y += tall + 8
    parts.append(f'<path class="rule2" d="M{at(0):.1f} {top - 2:.1f}V{y - 6:.1f}"/>')
    if reference:
        parts.append(
            f'<path class="s-strong" stroke-width="1.5" stroke-dasharray="6 4" '
            f'd="M{at(limit):.1f} {top - 2:.1f}V{y - 6:.1f}"/>'
        )
    says = "; ".join(said) + (f" ({unit})" if unit and said else "")
    return _figure(
        parts, width=width, height=y + 4, title=title, says=says or "no values",
        scope=scope, tokens=tokens, rules=rules, var_prefix=var_prefix,
    )  # fmt: skip


def _room(place: tuple, wide: float, placed: Iterable[tuple]) -> float:
    """How far a value ``wide`` across, at ``(x, anchor, level)``, is from the ones above and
    under it: a line's height is enough, more is no better."""
    x, anchor, level = place
    start = x - wide if anchor == "end" else x
    near = [abs(level - at) for a, b, at in placed if a < start + wide and b > start]
    return min([SMALL, *near])


def _legend(names: Sequence[str], y: float, width: float) -> tuple[list[str], float]:
    """Each series' stroke beside its name, and where the drawing under them starts."""
    parts = []
    for i, name in enumerate(names):
        lines = wrap(name, width - 2 * PAD - 34, SMALL) or [""]
        parts.append(
            f'<path class="s-series{i + 1}" stroke-width="2" stroke-dasharray='
            f'"{DASHES[i] or "none"}" d="M{PAD} {y + SMALL * 0.7:.1f}h26"/>'
        )
        parts += _lines(PAD + 34, y, lines, SMALL, "mut")
        y += len(lines) * SMALL * LINE + 2
    return parts, y + 4


def line_chart(
    series: Mapping[str, Iterable[tuple[When, Optional[float]]]],
    *,
    title: str = "",
    unit: str = "",
    steps: Iterable[str] = (),
    bands: Iterable[tuple[When, When, str]] = (),
    include: Iterable[float] = (),
    when: Optional[Callable[[float], str]] = None,
    number: Optional[Callable[[float], str]] = None,
    width: float = WIDTH,
    plot_height: float = 160,
    scope: str = "fig",
    tokens: Theme = FIGURE_TOKENS,
    rules: Rules = FIGURE_RULES,
    var_prefix: Optional[str] = "",
) -> str:
    """One to three series on one scale: ``{name: [(x, value), ...]}``.

    ``x`` is a number or a time, as in :func:`timeline`. A value of ``None`` breaks the
    line. The series named in ``steps`` hold each value until the next one (a target that
    is reset: the change is a vertical step). ``bands`` are ``(start, end, label)``: shaded
    intervals. ``include`` names values the scale must reach whatever the data, such as ``0``
    for a share, so a small change does not fill the chart. ``number`` writes a value, on the
    scale and at a line's ends; without it, as many decimals as the scale needs. Each series
    has a stroke style of its own, shown beside its name.

    >>> svg = line_chart(
    ...     {"measured": [("2026-01-01", 5), ("2026-01-09", 3)],
    ...      "target": [("2026-01-01", 4), ("2026-01-05", 2), ("2026-01-09", 2)]},
    ...     steps=["target"], bands=[("2026-01-03", "2026-01-05", "holiday")])
    >>> 'stroke-dasharray="6 4"' in svg and "holiday" in svg
    True
    """
    _check_width(width)
    _finite(plot_height, "plot_height")
    steps = {steps} if isinstance(steps, str) else set(steps)
    if len(series) > len(DASHES):
        raise ValueError(
            f"at most {len(DASHES)} series can be told apart in one chart, got "
            f"{len(series)}; draw several charts on the same scale instead"
        )
    if unknown := steps - set(series):
        raise ValueError(f"steps names no series: {sorted(unknown)}")
    kinds, runs = [], {}
    for name, points in series.items():
        read = []
        for x, v in points:
            at_x, kind = _instant(x, f"a point of {name!r}")
            kinds.append(kind)
            read.append(
                (at_x, None if v is None else _finite(v, f"a value of {name!r}"))
            )
        runs[name] = sorted(
            read, key=lambda p: p[0]
        )  # stable: two values at one x stay
    shaded = []
    for start, end, label in bands:
        (a, k1), (b, k2) = _instant(start, repr(label)), _instant(end, repr(label))
        if b < a:
            raise ValueError(f"the band {label!r} ends before it starts")
        kinds += [k1, k2]
        shaded.append((a, b, str(label)))
    # labelled: the ends of the axis, of each line and of each band
    labelled = [t for a, b, _ in shaded for t in (a, b)]
    for run in runs.values():
        known = [x for x, v in run if v is not None]
        labelled += [x for x, _ in (*run[:1], *run[-1:])] + known[:1] + known[-1:]
    # refuses a mixed axis, whoever writes it
    dated = _axis_format(kinds, "line_chart", labelled)
    write = when or dated
    values = [v for run in runs.values() for _, v in run if v is not None]
    if not values:
        raise ValueError("line_chart needs at least one value")

    parts, y = _title(title, width)
    if unit:
        lines = wrap(unit, width - 2 * PAD, SMALL)
        parts += _lines(PAD, y, lines, SMALL, "mut")
        y += len(lines) * SMALL * LINE + 4
    names = [str(name) for name in runs]
    if len(names) > 1:
        more, y = _legend(names, y, width)
        parts += more
    reach = values + [_finite(v, "a value of include") for v in include]
    ticks = _ticks(min(reach), max(reach))
    number = number or partial(_number, step=ticks[1] - ticks[0])
    left = PAD + max(text_width(number(t), SMALL) for t in ticks) + 8
    right = width - PAD
    xs = [x for run in runs.values() for x, _ in run]
    x_low, x_high = min(xs), max(xs)
    x_at = lambda x: (
        left
        + (right - left)
        * (
            (min(max(x, x_low), x_high) - x_low) / (x_high - x_low)
            if x_high > x_low
            else 0.5
        )
    )

    # the bands' labels, each on the first row where it meets no other
    rows_end: list[float] = []
    band_text = []
    for a, b, label in sorted(shaded):
        if b < x_low or a > x_high:
            continue
        line = wrap(label, right - left, SMALL) or [""]
        label = line[0] + ("…" if len(line) > 1 else "")
        half = text_width(label, SMALL) / 2
        x = min(
            max((x_at(a) + x_at(b)) / 2, left + half), max(right - half, left + half)
        )
        row = next((i for i, end in enumerate(rows_end) if x - half > end + 6), None)
        if row is None:
            row = len(rows_end)
            rows_end.append(0)
        rows_end[row] = x + half
        band_text.append((x_at(a), x_at(b), x, row, label))
    top = y + 8 + len(rows_end) * SMALL * LINE
    bottom = top + 14 + plot_height
    y_at = lambda v: (
        bottom - (bottom - top - 14) * (v - ticks[0]) / (ticks[-1] - ticks[0])
    )
    for x0, x1, x, row, label in band_text:
        parts.append(
            f'<rect class="band" x="{x0:.1f}" y="{y + 4:.1f}" '
            f'width="{max(x1 - x0, 1):.1f}" height="{bottom - y - 4:.1f}"/>'
        )
        parts += _lines(x, y + 5 + row * SMALL * LINE, [label], SMALL, "mut", "middle")
    for t in ticks:
        parts.append(f'<path class="rule" d="M{left:.1f} {y_at(t):.1f}H{right:g}"/>')
        parts.append(
            _text(left - 6, y_at(t) + 4, number(t), SMALL, "mut tnum", "end")
        )  # fmt: skip

    said = []
    tips: dict[str, list[tuple[float, float, int]]] = {
        "start": [], "end": [], "lone": [],
    }  # fmt: skip
    for i, (name, run) in enumerate(runs.items()):
        path, last = [], None
        for x, v in run:
            if v is None:
                last = None
                continue
            if last is None:
                path.append(f"M{x_at(x):.1f} {y_at(v):.1f}")
            elif name in steps:
                path.append(f"H{x_at(x):.1f}V{y_at(v):.1f}")
            else:
                path.append(f"L{x_at(x):.1f} {y_at(v):.1f}")
            last = v
        known = [(x, v) for x, v in run if v is not None]
        if not known:
            continue
        parts.append(
            f'<path class="s-series{i + 1}" stroke-width="2" stroke-dasharray='
            f'"{DASHES[i] or "none"}" d="{"".join(path)}"/>'
        )
        parts += [
            f'<circle class="f-series{i + 1}" cx="{x_at(x):.1f}" cy="{y_at(v):.1f}" r="4"/>'
            for x, v in {known[0], known[-1]}
        ]
        first, end = known[0], known[-1]
        said.append(
            f"{name}: {number(first[1])} at {write(first[0])}"
            + (f", {number(end[1])} at {write(end[0])}" if len(known) > 1 else "")
        )
        if len(known) > 1:
            tips["start"].append((x_at(first[0]), first[1], i))
            tips["end"].append((x_at(end[0]), end[1], i))
        else:
            tips["lone"].append((x_at(first[0]), first[1], i))
    # the highest line's value above its end, the lowest's under it; one between them is
    # left to the scale, where it would sit on another. A lone point has no line to read it
    # by: its value is always written, above or under it, where the others leave most room
    foot = 0.0  # how far a value reaches under the plot
    placed: list[tuple[float, float, float]] = []
    for side, found in tips.items():
        found.sort(key=lambda tip: -tip[1])
        shown = found if side == "lone" else [*found[:1], *found[1:][-1:]]
        for tip in shown:
            x, v, _ = tip
            word = number(v)
            wide = text_width(word, SMALL, weight=600)
            above, under = y_at(v) - 8, y_at(v) + 16
            # each place: its two sides, its level, and how it is written
            to_right = (min(x, right - wide), "start")
            to_left = (min(max(x, left + wide), right), "end")
            if side == "lone":
                # or beside the values there, the nearest first
                beside = [
                    (b + 4, "start") for _, b, _ in placed if b + 4 + wide <= right
                ]
                beside += [(a - 4, "end") for a, _, _ in placed if a - 4 - wide >= left]
                beside.sort(key=lambda at: abs(at[0] - x))
                sides = [to_right if x + wide <= right else to_left, to_left, *beside]
                places = [(*at, level) for at in sides for level in (above, under)]
            else:
                at = to_right if side == "start" else to_left
                places = [(*at, above if tip == found[0] else under)]
            x, anchor, level = max(places, key=lambda p: _room(p, wide, placed))
            start = x - wide if anchor == "end" else x
            placed.append((start, start + wide, level))
            foot = max(foot, level + 4 - bottom)
            parts.append(_text(x, level, word, SMALL, "fg tnum rim", anchor, 600))
    ends = [write(x_low)] + ([write(x_high)] if x_high > x_low else [])
    if len(ends) == 1:
        ends_at = [((left + right) / 2, "middle", 0)]
    elif sum(text_width(e, SMALL) for e in ends) + 12 > right - left:
        ends_at = [(PAD, "start", 0), (right, "end", 1)]
    else:
        ends_at = [(left, "start", 0), (right, "end", 0)]
    bottom += foot
    for text, (x, anchor, row) in zip(ends, ends_at):
        parts += _lines(
            x, bottom + 5 + row * SMALL * LINE, [text], SMALL, "mut", anchor
        )
    height = bottom + 5 + (ends_at[-1][2] + 1) * SMALL * LINE + 8
    says = "; ".join(
        [*said, *(f"{label}: {write(a)} to {write(b)}" for a, b, label in shaded)]
    )
    return _figure(
        parts, width=width, height=height, title=title,
        says=says + (f" ({unit})" if unit else ""), scope=scope, tokens=tokens,
        rules=rules, var_prefix=var_prefix,
    )  # fmt: skip
