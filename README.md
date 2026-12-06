# dq-design

Manages a project's design. Builds a status overview (HTML, Markdown, JSON) of a design-docs tree and runs
consistency checks over it: every decision, question and research item has a status tag, implementation items have
`Summary:` lines, ids cited in code and tests exist, and so on. Standard library only.

Copyright 2026 DiamondQ Consulting Inc. Licensed under the Apache License, Version 2.0 (see `LICENSE`).

## Origin

Extracted from the `healthly` repository, where it lived as `docs/build-overview.py`, `docs/impl_checks.py` and
`docs/test_checks.py`, at healthly commit `cb3601e18cc3cf6964fc87afe71034f74b8b4d5e`. The history of those files stays
in healthly.

## State

The extraction is being done in steps, each of which must leave healthly working:

1. Snapshot the old tool's output for healthly (done, outside this repo).
2. **This repo: the three files copied verbatim** into `src/dq_design/` (`build_overview.py`, `impl_checks.py`) and
   `tests/` (`test_checks.py`). Only the packaging files are new.
3. Done: the root and import seam. `--root` (default: the git top level of the current directory) instead of locating the
   repo through `__file__`, package-relative imports, `python -m dq_design`, and `tests/` working from this layout.
   Nothing else changed.
4. Golden run: the package against healthly must produce the same output as the snapshot.
5. Tag `v0.1.0` (healthly's tooling, unchanged), then switch healthly to it.
6. Generalise (config file, language adapters, ...).

## Layout

```
pyproject.toml
LICENSE
src/dq_design/    build_overview.py (was build-overview.py), impl_checks.py
tests/            test_checks.py
```

The module is `build_overview` because a file name with a hyphen cannot be imported.
