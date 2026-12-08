---
name: dq-design
description: >-
  Work with a repository's dq-design tree: decisions, questions, research topics,
  implementation items, changes, status overviews, and consistency checks. Use when
  reading or editing design docs (`design/`, `dq-design.toml`, `design.md`,
  `implementation.md`, `design/changes/`, `STATUS.md`), recording a new change or
  decision, settling a question, implementing a tracked item, running `dq-design`
  checks, or migrating an existing repository to `dq-design`.
---

# dq-design

This discovery stub loads the version-matched usage guide from the `dq-design` package installed for the current repository.

## Resolve the CLI for this repository

Choose the executable once and reuse it for every later command:

- If working inside the `dq-design` repository itself (where `src/dq_design/` exists), run from the source tree with `PYTHONPATH=src` (for example `PYTHONPATH=src python -m dq_design` or `.venv/Scripts/python -m dq_design` on Windows).
- Otherwise, prefer the repository's virtual environment if present (`.venv/Scripts/dq-design`, `.venv/bin/dq-design`, or `.venv/.../python -m dq_design`).
- Otherwise, use `dq-design` on `PATH`, or `python -m dq_design`.

Below, `DQ_DESIGN` is a placeholder for the command you resolved. Substitute it before running anything.

## Load the version-matched guide before editing design docs

```text
DQ_DESIGN skill
```

That prints the compact workflow guide for the exact installed version of `dq-design`, prepended with the current repository's effective `dq-design.toml` settings (docs folder, custom status words, and approval-guard bypass env var).

For exact grammar, file formats, or check definitions, load only the reference you need:

```text
DQ_DESIGN skill --references
DQ_DESIGN skill --reference conventions.md
DQ_DESIGN skill --reference model-files.md
DQ_DESIGN skill --reference readme-format.md
DQ_DESIGN skill --reference migrate.md
```

Use `DQ_DESIGN --show-config` for the full effective configuration and `DQ_DESIGN --help` for CLI flags. If `skill` is not recognised by an older pinned version of `dq-design`, fall back to `DQ_DESIGN --show-config` and the repository's local docs.
