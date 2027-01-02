---
name: dq-design
description: >-
  Work with a repository's dq-design tree: decisions, questions, research topics,
  implementation items, changes, status overviews, and consistency checks. Use when
  asked "what's next", "what to work on next", or about ready work, blocked items,
  or project status; or when reading or editing design docs (the docs
  folder, `dq-design.toml`, `design.md`, `implementation.md`, the changes folder,
  `STATUS.md`), recording a new change or decision, settling a question,
  implementing a tracked implementation item, running `dq-design` checks, or migrating an existing
  repository to `dq-design`. Also use whenever a change, goal, decision, question,
  research or implementation id is mentioned (such as `P-C28` or `OV-D27`), and when
  asked to implement, accept or work on one. To implement with git worktrees, run
  `dq-design skill --implement --worktrees` and follow it.
---

<!-- dq-design-stub-version: 0.3.17 -->

# dq-design

This discovery stub points to the `dq-design` CLI for this repository.

## CLI command

Use `DQ_DESIGN` = `PYTHONPATH=src python -m dq_design` (Windows PowerShell: `$env:PYTHONPATH='src'; .venv\Scripts\python -m dq_design`) for every command below.

## Quick read-only queries

For "what's next?", run one command directly (no need to load the full editing guide first):

```text
DQ_DESIGN ready --next --ai
```

With a change, goal or implementation item assigned, add `--target <id>`. For an overview, blocked items, waiting items, or open changes, run `DQ_DESIGN ready --ai`. Add `--json` for machine-readable output, or `--ready` / `--blocked` / `--waiting` to focus on one view.

To read ids (decision, question, research topic, implementation item, change, goal), run `DQ_DESIGN show <id> [<id>...]` (at least one id; several in one call are fine) instead of grep, ls, cat and sed. An implementation item also prints the decisions it covers. `--brief` prints the heading and first paragraph, `--no-follow` only the ids asked for, `--rationale` also the rationale file of a decision that has one.

Before you write a decision, run `DQ_DESIGN list --subsystem XX` (one line per live record of the subsystem, sorted by id) to find the one to modify or supersede. `--kind decision|question|research|implementation|change|goal`, `--status <word>` and `--history` (adds the superseded and dropped ones) narrow it; `list` alone prints counts and `--all` every record. A line shows the title of the record, which you write at the start of every decision, question and research topic as a bold lead-in ending in a full stop (`**One instance.**`, a few words, 80 characters at most), alone on the first line with the text from the next line, indented two spaces.

To find out whether the design already settles a point, or who cites an id, run `DQ_DESIGN search <term>...` (case-insensitive substrings, any of several terms; a quoted phrase is one term; an id such as `TC-D10` is a whole token) instead of grep over the design. `search <id>` prints the record that defines it, then every record that cites it. `--kind`, `--subsystem XX` and `--status <word>` narrow it, `--history` adds the superseded and dropped records, `--findings` the research findings files, `--word` makes the terms whole words, `--limit N` sets the number of hits (20).

## Load the version-matched guide before editing design docs

Before you implement, accept or work on any change, decision, question, research topic or implementation item, or edit design docs, run `DQ_DESIGN skill` and read all of it first. Load the compact workflow guide (prepended with this repository's effective `dq-design.toml` settings):

```text
DQ_DESIGN skill
```

When asked to implement a change or a goal, also run this and follow it:

```text
DQ_DESIGN skill --implement
```

When asked to implement with worktrees (a change, a goal or implementation items), run this instead and follow it:

```text
DQ_DESIGN skill --implement --worktrees
```

Load a bundled reference on demand:

```text
DQ_DESIGN skill --references
DQ_DESIGN skill --reference conventions.md
DQ_DESIGN skill --reference model-files.md
DQ_DESIGN skill --reference readme-format.md
DQ_DESIGN skill --reference migrate.md
DQ_DESIGN skill --reference decisions.md
DQ_DESIGN skill --reference init.md
```

Only when the user asks you in that turn to consolidate decisions (a base decision and the decisions that modify it; it may take in replaced decisions and be a group), run this and follow it: it names the three calls in order, `consolidate --plan`, `--check-map` and `--finalize`. A new decision that merely takes the place of others uses `replaces`, and you archive and stop:

```text
DQ_DESIGN skill --consolidate
```

Use `DQ_DESIGN --show-config` for the full effective configuration and `DQ_DESIGN --help` for CLI flags.
