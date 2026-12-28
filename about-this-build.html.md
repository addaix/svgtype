# About this build

This documentation was built on **2026-12-28 04:55 UTC** from commit ea6721a on branch main, for **svgtype 0.0.7** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.7) is behind the latest release on PyPI (0.0.8): `pip install svgtype` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | ea6721a365b45b5c30976ec8fc7f69a71d8c27f2 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/svgtype        |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/svgtype                                                                |
| Run          | 52227446066                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | ea6721a365b45b5c30976ec8fc7f69a71d8c27f2 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.36  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme pydata_sphinx_theme) |
| accent        | #006292                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.0.8, newer than the documented version (0.0.7).

## Reproduce

```bash
git clone https://github.com/addaix/svgtype && cd svgtype
git checkout ea6721a365b45b5c30976ec8fc7f69a71d8c27f2
pip install "epythet==0.2.36"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
