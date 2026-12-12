# svgtype.escape

Escape text for XML, dropping the characters XML 1.0 forbids.

`html.escape` alone leaves control characters and lone surrogates in place, and one of
them makes a whole SVG fail to parse; [`esc()`](#svgtype.escape.esc) drops them first.

### Functions

| [`esc`](#svgtype.escape.esc)(s)   | Escape for XML text or attributes, dropping characters XML 1.0 forbids.   |
|-----------------------------------------------------------|---------------------------------------------------------------------------|

### svgtype.escape.esc(s)

Escape for XML text or attributes, dropping characters XML 1.0 forbids.

```pycon
>>> esc('<a href="x">&\x07</a>')
'&lt;a href=&quot;x&quot;&gt;&amp;&lt;/a&gt;'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)
