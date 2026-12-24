# About this build

This documentation was built on **2026-12-24 19:35 UTC** from commit bf5e719 on branch main, for **svgtype 0.0.6** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.6) is behind the latest release on PyPI (0.0.7): `pip install svgtype` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | bf5e719b228d04990e09b21f0f53c1c31e780d21 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/svgtype        |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/svgtype                                                                |
| Run          | 51653743276                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | bf5e719b228d04990e09b21f0f53c1c31e780d21 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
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

Latest release: 0.0.7, newer than the documented version (0.0.6).

## Reproduce

```bash
git clone https://github.com/addaix/svgtype && cd svgtype
git checkout bf5e719b228d04990e09b21f0f53c1c31e780d21
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
