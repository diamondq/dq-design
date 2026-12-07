# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

`dq-design` manages a project's design mechanism: a tree of design docs (decisions, questions, research, implementation
items, each with a status tag), a status overview built from it (HTML, Markdown, JSON), cross-file consistency checks, a
findings ratchet (`design-baseline.txt`), and checks that code and tests only cite decisions that exist. It was
extracted from the `healthly` repo (`C:\DQGitHub\healthly`) and generalised. One runtime dependency, `markdown-it-py`
(`TR-D13`, for the HTML copies of the docs); everything else is standard library, and a new dependency needs a decision.
Python >= 3.11, Apache 2.0, owner DiamondQ Consulting Inc.

**dq-design tracks its own design with itself.** Start at `design/STATUS.md` (the overview) and `design/README.md`
(layers and subsystems). Decisions and questions are in `design/<layer>/<subsystem>/design.md`, work items in the
`implementation.md` next to it, ideas and requests in `design/changes/<year>/<id>-<slug>.md` (indexed by the generated
`design/changes.md`). The rules for writing them are `docs/conventions.md`. `design/history/TODO.md` is the old hand-off
file, kept as a record and not maintained.

### Working with the design

- **A change records an idea, not every piece of work.** An idea or request the user wants recorded for later, or one
  that still needs working out, becomes `design/changes/<year>/<id>-<slug>.md` (next number, status `open`, a
  `Created:` date, a `Scope:` of `project`, a layer letter or a subsystem prefix). `Spawned:` names every question,
  decision, research topic or item that answers the change—including pre-existing items that already cover part of it,
  which may be listed while the change is still `open`. When it is taken on it becomes `accepted` (with `Spawned:`
  non-empty); it is `done` only when everything in `Spawned:` is finished, with an `Outcome:`. When the user asks
  directly for a specific decision or implementation ("this can go straight to a decision"), write the decision and the
  item without a change.
- **Ids:** every decision (`-D<n>`), question (`-Q<n>`), research topic (`-R<n>`) and implementation item (`-I<n>`)
  carries the prefix of its subsystem (`design/README.md`). Give a new item the next number in its subsystem; never
  renumber, reuse or delete one (retire it with a status). Every decision, question and research topic starts with a
  status tag (`*(proposed)*`, `*(approved DATE)*`, `*(open)*`, `*(settled by XX-Dn)*`, ...; the list is in
  `docs/conventions.md`, "Status tags").
- **Only the user approves.** Write `*(approved DATE)*` (today's date) only for a decision the user just made in this
  conversation; never promote a `*(proposed)*` decision on your own; never edit, delete or reopen an approved one (add
  a decision that supersedes it). `check --strict` reports these, and you never set `DQ_DESIGN_ALLOW_APPROVED_EDIT`.
- **When the user settles a question**, add a decision to the owning subsystem's `design.md`, tagged
  `*(approved DATE; settles XX-Qn)*`, and change the question's tag to `*(settled by XX-Dn)*`.
- When the tool misbehaves on this repository, record it as an open change rather than working around it silently.

### Implementing the design

Start from the subsystem's `implementation.md` (its Reading list and Seams), not from the whole design. If the design
is unclear or looks wrong, add an open question to `design.md`, put it in the item's `Blocked By`, and stop that item
instead of deciding it in code. Never record a departure from the design in `implementation.md` (it has no
"Deviations" section): a small gap that changes no behaviour goes into `design.md` as a `*(proposed)*` decision, anything
else is an open question. The format of the file and the working rules are in `docs/conventions.md`.

Every item has one single-line `Summary:` directly under its `###` heading:
`Summary: <id> Status: <todo|blocked|in progress|done|dropped> Blocked By: <ids, comma-separated> Desc: <short outcome>`.
`Blocked By` is empty for `todo`, `done` and `dropped`, and not empty for `blocked`. `Depends on items` is the permanent
record of what an item is built on and is not edited when those items finish.

- Ready to implement: `grep -rnE "^Summary: .* Status: (todo|in progress) Blocked By: Desc: " design/`
- What is blocked: `grep -rn "^Summary: .* Status: blocked" design/`
- Who waits on something: `grep -rn "Blocked By:.*\bCS-Q1\b" design/` (keep the `\b`)

When you finish an item or settle a question, update its `Summary` (and its Evidence and the Coverage table) in the
same change, then find every item whose `Blocked By` names it, remove the entry, and change `blocked` to `todo` when the
list is empty. Do the same, without being asked, in the change that records the user's approval of a decision. Do not
rely on memory of what is open: grep.

Afterwards run, from the repository root with `PYTHONPATH=src` (so the source tree checks itself, not an installed
release), `python -m dq_design build --markdown` and `python -m dq_design check --strict`. Both must be clean before
proposing a commit.

## Commands

The executable is `python` (not `python3`). A git-ignored `.venv` with an editable install exists; recreate with
`python -m venv .venv` and `.venv\Scripts\pip install -e ".[test]"` if needed (the `test` extra is pytest and
pytest-xdist, for running the tests in parallel; the package itself needs only `markdown-it-py`).

- Tests in parallel (about 30 seconds; wrap in a time limit): `.venv\Scripts\python -m pytest -n auto -q`
- Tests without pytest (about 70 seconds; the Python used needs `markdown-it-py`):
  `python -m unittest discover -s tests -v`
- One test: `python -m unittest discover -s tests -v -k <test_name>` (or `.venv\Scripts\python -m pytest -k <test_name>`)
- Run the tool: `python -m dq_design --root <repo> --strict` (`--root` defaults to the git top level of the current
  directory). The tests run the package from `src/` via `PYTHONPATH`, whatever is installed.

## Architecture

The source tree mirrors the four design layers (`TR-D17`):

- `src/dq_design/cli.py`: CLI parser, subcommands (`build`, `check`, `baseline update`, `init`), and `main()` entry point.
- `src/dq_design/config.py`: `dq-design.toml` (defaults, validation, `--show-config` dump). A new finding kind must be
  added to `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry); a test fails otherwise.
- `src/dq_design/grammar.py`: `Grammar` built from a `Config` and repo root (compiled regexes, canonical status maps,
  path helpers). Passed explicitly instead of mutating module-level globals. The checks work with the *default word of
  each status role* ("approved", "superseded by", "in progress"): a project's own word is translated where it is read
  (`tag_canon`, `item_canon`, `decision_canon`, `change_canon`), so never compare against a project's word inside a check.
- `src/dq_design/git.py`: small git helpers (`default_root`, `run_git`, `last_change`, `blame_times`).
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

- Healthly must keep working with every release. A change of a finding kind or subject goes in `CHANGELOG.md` (`TR-D5`).
  There is no golden run any more (`TR-D16`): the tests guard a change that should not alter healthly's output, and
  healthly checks each release when it bumps its pin.
- LF line endings in every text file.
- healthly's own docs guard approved decisions; never set `HEALTHLY_ALLOW_APPROVED_EDIT` (that is for the user).
