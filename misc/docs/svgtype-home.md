# Where svgtype lives, and why a new package (2026-12-12)

The record of the new-package gate run before this package was created.

**Verdict: build new.** opsward's `svgkit` module held the only scoped, themable SVG `<style>` writer and the only measured per-character width table in the maintainers' packages; a second consumer (bindmark's figure theme) had copied the style-block idea, and two copies drift. So the colour and style part and the text measuring moved here, and opsward imports them (addaix/opsward#113).

**Third-party candidates, and why none fits:**

| package | licence | dependencies | fit |
|---|---|---|---|
| svgwrite 1.4.3 | MIT | none | builds elements; no themes, no text measuring |
| drawsvg 2.5.1 | MIT | none | drawing API; no measuring, no scoped themes |
| svg.py 1.10.0 | MIT | none | typed elements; only the `textLength` attribute |
| pillow 13 | MIT-CMU | native | real font metrics, but needs font files: overkill |
| fonttools 4.69 | MIT | none | could regenerate `char_widths.json` offline; worth studying, not depending on |
| wcwidth 0.9 | MIT | none | terminal column widths, not proportional faces |

**Name.** `svgkit` was free on PyPI but taken on npm (and is a well-known iOS library), and it would have left opsward with a module `opsward.svgkit` importing `svgkit`. `svgtype` (typesetting and theming of SVG) was free on PyPI, npm and GitHub, so a JavaScript twin can share the name.

**What stays in opsward:** primitive cards, the kind colours and icons, the marks (`text`, `caps`, `icon`, `chips`) and the thumbnails.
