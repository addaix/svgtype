# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Thor Whalen
"""Escape text for XML, dropping the characters XML 1.0 forbids.

``html.escape`` alone leaves control characters and lone surrogates in place, and one of
them makes a whole SVG fail to parse; :func:`esc` drops them first.
"""

from __future__ import annotations

import html
import re

_NOT_XML = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")


def esc(s: str) -> str:
    r"""Escape for XML text or attributes, dropping characters XML 1.0 forbids.

    >>> esc('<a href="x">&\x07</a>')
    '&lt;a href=&quot;x&quot;&gt;&amp;&lt;/a&gt;'
    """
    return html.escape(_NOT_XML.sub("", s), quote=True)
