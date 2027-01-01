# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

`dq-design` manages a project's design mechanism: a tree of design docs (decisions, questions, research, implementation
items, each with a status tag), a status overview built from it (HTML, Markdown, JSON), cross-file consistency checks, a
findings ratchet (`design-baseline.txt`), and checks that code and tests only cite decisions that exist. It was
extracted from the `healthly` repo (`C:\DQGitHub\healthly`) and generalised. Two runtime dependencies,
`markdown-it-py` (`TR-D13`, for the HTML copies of the docs) and `apprise` (`TR-D23`, for `notify`, imported only
there); everything else is standard library, and a new dependency needs a decision.
Python >= 3.11, Apache 2.0, owner DiamondQ Consulting Inc.

**dq-design tracks its own design with itself.** Use the `dq-design` skill (installed at
`.agents/skills/dq-design/SKILL.md`) for all design queries, workflow rules, and verification commands.

Repo-specific rules on top of the skill:

- Always run the tool from the source tree (`PYTHONPATH=src python -m dq_design`) so the repo checks itself, not an
  installed release.
- When the tool misbehaves on this repository, record it as an open change rather than working around it silently.
- Wording: "item" is the parent term for every kind of record (change, goal, question, decision, implementation item).
  Never use "item" alone to mean an implementation item; write "implementation item" (or its `-I<n>` id) for that.
- `design/history/TODO.md` is the old hand-off file, kept as a record and not maintained.

## Commands

The executable is `python` (not `python3`). A git-ignored `.venv` with an editable install exists; recreate with
`python -m venv .venv` and `.venv\Scripts\pip install -e ".[test]"` if needed (the `test` extra is pytest and
pytest-xdist, for running the tests in parallel; the package itself needs only `markdown-it-py`).

- Tests in parallel (about 4 minutes, 852 tests on 2026-12-23; wrap in a time limit): `.venv\Scripts\python -m pytest -n auto -q`.
  `tests/conftest.py` keeps this gentle on a shared machine: every pytest process runs at below-normal priority and
  `-n auto` uses half the logical cores. `DQ_DESIGN_TEST_WORKERS=<n>` sets the automatic worker count (an explicit
  `-n <n>` still wins) and `DQ_DESIGN_TEST_NICE=0` turns the priority drop off.
- Tests without pytest (about 10 minutes, 395 tests on 2026-12-16, so run it in the background; the Python used needs `markdown-it-py`):
  `python -m unittest discover -s tests -v`
- One test: `python -m unittest discover -s tests -v -k <test_name>` (or `.venv\Scripts\python -m pytest -k <test_name>`)
- Performance (`TC-D85`, not a gate, not part of a release): `.venv\Scripts\python tools/perf.py compare` prints the
  hotspots against `design/perf-baseline.json` (a few minutes; run it in the background); `... perf.py baseline`
  rewrites the baseline; `... perf.py generate --items N --out <new folder>` builds a repository of N items.
  `DQ_DESIGN_TIMINGS=1` prints a timing report for `build`, `check` and `ready`.
- Run the tool: `python -m dq_design build --root <repo> --strict` (`--root` defaults to the git top level of the
  current directory; omitting the subcommand runs `ready`). The tests run the package from `src/` via `PYTHONPATH`,
  whatever is installed.

## Architecture

The source tree mirrors the four design layers (`TR-D17`):

- `src/dq_design/cli.py`: CLI parser, subcommands (`build`, `check`, `baseline update`, `init`), and `main()` entry point.
- `src/dq_design/config.py`: `dq-design.toml` (defaults, validation, `--show-config` dump). A new finding kind must be
  added to `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry); a test fails otherwise.
- `src/dq_design/grammar.py`: `Grammar` built from a `Config` and repo root (compiled regexes, canonical status maps,
  path helpers). Passed explicitly instead of mutating module-level globals. The status words, the id letters and the
  goal word are fixed constants in `config.py` (`TC-D81`): a project cannot rename them, a project file that sets one stops
  the run, and the checks compare the words ("approved", "superseded by", "in progress") directly. Never add a setting
  or a translation for one.
- `src/dq_design/git.py`: small git helpers (`default_root`, `run_git`, `last_change`, `last_changes` (one `log` pass), `blame_times`, `blame_lines` (`-L`),
  `parallel`).
- `src/dq_design/model/`: parsing the docs tree (`docs.py`, `impl.py`) and assembling the in-memory model, rollups,
  blocker rankings and subsystem build order (`build.py`).
- `src/dq_design/checks/`: cross-file checks (`cross.py`), source traceability, manual checks and evidence path checks
  (`source.py`), approval guard against git HEAD (`approval.py`), and the findings ratchet (`baseline.py`: `subjects`,
  `fingerprint`, `partition`, baseline read/write).
- `src/dq_design/output/`: renderers (`html.py`, `markdown.py`, `json.py`) and the HTML copies of the docs (`copies.py`,
  `OV-D11`, rendered with markdown-it-py, with an anchor on each id's definition, rewritten only when stale, `OV-D12`).
- `src/dq_design/languages/`: one source-scanning adapter per language (`base.py`, `rust.py`, `python.py`, `java.py`,
  `wit.py`).
- `tests/test_checks.py`: builds a throwaway fixture git repo (`build_base`), applies edits (`apply`), runs the tool on it
  and asserts on the findings. Includes false-positive cases; keep them. `ConfigTests` runs a second fixture
  (`build_variant`) rewritten to non-default settings, which must check clean.

Still hard-coded on purpose: the README grammar and the section and field names of the implementation files (`MI-D5`).

## Rules specific to this repo

- The projects that use dq-design must keep working with every release. A change of a finding kind or subject goes in
  `CHANGELOG.md` (`TR-D5`). There is no golden run any more (`TR-D16`): the tests guard a change that should not alter
  the output on an existing project, and each project checks a release when it takes it.
- `CHANGELOG.md` gets one entry per completed change (or per standalone decision), never one per implementation item; the
  rule is at the top of that file.
- To create a release, follow [RELEASE-INSTRUCTIONS.md](RELEASE-INSTRUCTIONS.md) step by step (the version is the one
  constant `__version__` in `src/dq_design/__init__.py`, so no reinstall is needed).
- LF line endings in every text file.
- Every project's docs guard approved decisions; never set a project's approval-guard bypass variable
  (`[approval] bypass_env`, `DQ_DESIGN_ALLOW_APPROVED_EDIT` in this repository). It is for the user.
