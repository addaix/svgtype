# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Thor Whalen
"""Theme and typeset self-contained SVG drawings, with the standard library only.

An SVG that must look right as an ``<img>`` in a README, inline in a page, and opened
alone, in light and in dark, needs two things a drawing library does not give:

- **a scoped, themable** ``<style>``: :func:`style_block` writes every rule under the
  root's class, each colour as ``var(--token, #hex)`` (the host page's tokens win; the
  hex applies alone), dark mode by ``prefers-color-scheme`` and by ``data-theme`` on the
  root. The token table (:data:`TOKENS`) and the class rules (:data:`RULES`) are passed
  in; :func:`merge_themes` adds tokens to a theme.
- **text laid out in advance**, since SVG neither measures nor wraps: :func:`text_width`
  from a measured per-character table, :func:`wrap`, :func:`wrap_path`,
  :func:`wrap_name`, :func:`fit_size`; and :func:`esc` for XML-safe text.

And four figures drawn on both: :func:`status_map`, :func:`timeline`, :func:`bar_chart`,
:func:`line_chart`.

>>> svg = (f'<svg xmlns="http://www.w3.org/2000/svg" class="fig">{style_block("fig")}'
...        f'<text class="fg" x="0" y="12">{esc("a < b")}</text></svg>')
>>> '.fig .fg{fill:var(--fg, #17181b)}' in svg and 'a &lt; b' in svg
True
"""

from svgtype.escape import esc
from svgtype.figures import (
    FIGURE_RULES,
    FIGURE_TOKENS,
    STATES,
    bar_chart,
    line_chart,
    status_map,
    timeline,
)
from svgtype.style import MODES, RULES, TOKENS, Rules, Theme, merge_themes, style_block
from svgtype.text import (
    CAPS_TRACK,
    CODE_EM,
    FONTS,
    MONO,
    MONO_ADVANCE,
    NARROWER,
    SANS,
    caps_width,
    char_widths,
    fit_size,
    text_width,
    wrap,
    wrap_name,
    wrap_path,
)

__all__ = [
    "CAPS_TRACK",
    "CODE_EM",
    "FIGURE_RULES",
    "FIGURE_TOKENS",
    "FONTS",
    "MODES",
    "MONO",
    "MONO_ADVANCE",
    "NARROWER",
    "RULES",
    "Rules",
    "SANS",
    "STATES",
    "TOKENS",
    "Theme",
    "bar_chart",
    "caps_width",
    "char_widths",
    "esc",
    "fit_size",
    "line_chart",
    "merge_themes",
    "status_map",
    "style_block",
    "text_width",
    "timeline",
    "wrap",
    "wrap_name",
    "wrap_path",
]
