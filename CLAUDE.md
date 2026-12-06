# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

`dq-design` manages a project's design mechanism: a tree of design docs (decisions, questions, research, implementation
items, each with a status tag), a status overview built from it (HTML, Markdown, JSON), cross-file consistency checks, a
findings ratchet (`checks-baseline.txt`), and checks that code and tests only cite decisions that exist. It is being
extracted from the `healthly` repo (`C:\DQGitHub\healthly`) and generalised. Standard library only: keep it that way.
Python >= 3.11, Apache 2.0, owner DiamondQ Consulting Inc.

**Read `TODO.md` first.** It is the hand-off for the extraction (Phase A) and generalisation (Phase B): current step,
ground rules, inventory of what is still Rust/healthly specific, and open decisions. `README.md` has the state summary.

## Commands

The executable is `python` (not `python3`). A git-ignored `.venv` with an editable install exists; recreate with
`python -m venv .venv` and `.venv\Scripts\pip install -e .` if needed.

- Tests (stdlib `unittest`, about 15 seconds; wrap in a time limit): `python -m unittest discover -s tests -v`
- One test: `python -m unittest discover -s tests -v -k <test_name>`
- Run the tool: `python -m dq_design --root <repo> --strict` (`--root` defaults to the git top level of the current
  directory). The tests run the package from `src/` via `PYTHONPATH`, whatever is installed.

## Architecture

- `src/dq_design/build_overview.py`: CLI (`main`), parsing of the docs tree into a model (`build`), renderers
  (`render_html`, `render_markdown`, `render_json`), and the ratchet (`fingerprint`, `partition`, baseline read/write).
  The module is named with an underscore because a hyphenated file name cannot be imported.
- `src/dq_design/impl_checks.py`: the cross-file checks. `run(ctx)` is the entry point; it parses implementation items,
  scans source and tests (`scan_source`), checks cited paths/decision ids, `manual_checks`, and `approval_guard` (compares
  approved decisions to git HEAD).
- `tests/test_checks.py`: builds a throwaway fixture git repo (`build_base`), applies edits (`apply`), runs the tool on it
  and asserts on the findings. Includes false-positive cases; keep them.

Much of the grammar is still hard-coded to healthly (id format `[A-Z]{2,3}-[DQR]n`, status vocabularies, README layer
headings and mermaid block, `docs/` layout, Rust/Python source scanning). `TODO.md` lists each coupling with line numbers.

## Rules specific to this repo

- Phase A is a pure extraction: no behaviour change. Phase B changes go one at a time, each verified by the golden run
  (`C:\DQGitHub\dq-design-work\snapshot.py` and `compare.py`, outside any repo; baseline in `dq-design-work\snap\old\`).
  Healthly must keep working at every step.
- LF line endings in every text file.
- healthly's own docs guard approved decisions; never set `HEALTHLY_ALLOW_APPROVED_EDIT` (that is for the user).
