# About this build

This documentation was built on **2026-12-22 05:39 UTC** from commit 2e4cee2 on branch main, for **svgtype 0.0.2** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 2e4cee2e701d028e7e719f43ec7232d00635a98b |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/svgtype        |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/svgtype                                                                |
| Run          | 50982641996                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 2e4cee2e701d028e7e719f43ec7232d00635a98b (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.26  |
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

Latest release: 0.0.2, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/addaix/svgtype && cd svgtype
git checkout 2e4cee2e701d028e7e719f43ec7232d00635a98b
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
