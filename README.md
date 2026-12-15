# dq-design

Manages a project's design. Builds a status overview (HTML, Markdown, JSON) of a design-docs tree and runs
consistency checks over it: every decision, question and research item has a status tag, implementation items have
`Summary:` lines, ids cited in code and tests exist, and so on. Changes (ideas and requests, one file each) record why
the design work exists and what it led to. Python 3.11 or later; one dependency, `markdown-it-py`, which renders the
design docs as HTML pages for the overview to link to.

Copyright 2026 DiamondQ Consulting Inc. Licensed under the Apache License, Version 2.0 (see `LICENSE`).

## Use

```
python -m dq_design init                       # asks the questions still open and writes nothing until every answer is given or already held by the project in dq-design.toml's [init] table (--yes takes the defaults for the rest, --json prints them as data; it writes only when an AI agent runs it, a script or CI adds --force-human); then a starter dq-design.toml and a small design/ tree, and the dq-design section in AGENTS.md (CLAUDE.md and GEMINI.md link to it)
python -m dq_design worktree-setup               # in a new git worktree: copies dq-design.local.toml and the ignored files listed in [worktree] copy from the main checkout
python -m dq_design notify "summary" --id P-C1  # send a message to the [notify] urls (needs the extra notify, below); --delay 60 --key K waits first, and notify --cancel K stops it
python -m dq_design state KEY [VALUE]          # remember a one-line value for this agent session (needs a session id: Claude Code, OpenCode or Antigravity); no VALUE prints it (exit 1 when missing); --delete [VALUE] removes it; --scope NAME and --parent-session ID give a subagent its own layer
python -m dq_design init --hooks               # also write .githooks/pre-commit (runs check --strict when design files are staged); enable it with: git config core.hooksPath .githooks
python -m dq_design init --agent-hooks         # also write hooks for the agents of --install-for that notify you when one waits for you (see "Agent hooks" in docs/conventions.md)
python -m dq_design ready                      # query ready, blocked or waiting work without writing any file (the default when no command is given)
python -m dq_design build --strict             # write the HTML overview, design/STATUS.md and the changes index, then check; exit 1 on any finding the baseline does not allow
python -m dq_design check --strict             # the same checks, writing nothing (for a pre-commit hook or CI)
python -m dq_design baseline update            # rewrite the baseline (adding to it needs --allow-new)
python -m dq_design skill                      # print the version-matched AI usage guide (with local config)
python -m dq_design skill install-stub         # write the SKILL.md stub for the agent tools found (--claude, --agents force)
python -m dq_design --version                  # print the installed dq-design version and exit
```

(`dq-design ...` does the same once the package is installed.) Without a command, `ready` runs (read-only), so
`python -m dq_design` and `python -m dq_design --ready` work without naming `ready`; use `build --strict`,
`check --strict` or `baseline update` explicitly to refresh, check or update the baseline. `--root` defaults to the git
top level of the current directory. A project's settings go in `dq-design.toml` in the root (`--show-config` prints the
effective ones). For `build` and `check`, findings go to stderr and `--json` writes the model and findings as JSON
(`"format": 1`).

`notify` sends through [Apprise](https://github.com/caronc/apprise), an optional extra: install the package as
`dq-design[notify]` (from a checkout, `pip install -e ".[notify]"`), and see "Notification targets" in
`docs/conventions.md`.

## Documentation

- `docs/conventions.md`: what the tool checks: items and ids, status tags, the implementation file and its `Summary:`
  line, changes, manual pages, traceability from code, the baseline.
- `docs/model-files.md`: the files the model is read from, file by file: the lines and fields the parser reads, which
  are required, expected or optional, and what it ignores.
- `docs/readme-format.md`: the layer and subsystem README, and the optional diagram.
- `examples/minimal/`: a small tree that checks clean, with a worked `implementation.md` (one done and one blocked item)
  and three change files (done, accepted, open).
- `CHANGELOG.md`: every release lists the finding kinds and subjects that changed.

## Origin and state

Extracted from the `healthly` repository, where it lived as `docs/build-overview.py`, `docs/impl_checks.py` and
`docs/test_checks.py` (healthly commit `cb3601e18cc3cf6964fc87afe71034f74b8b4d5e`; the history of those files stays
there). The extraction (Phase A) and the generalisation (Phase B: config file, language adapters, documentation, a CLI
with subcommands) are finished, and healthly uses a tagged release. Phase C adds changes (not released yet).

dq-design tracks its own design with itself: `design/STATUS.md` is the overview, `design/README.md` the layers and
subsystems, `design/changes/` the ideas and requests, and `design/history/TODO.md` the old hand-off file.

## Layout

```
pyproject.toml, LICENSE, CHANGELOG.md, dq-design.toml (this repository's own settings)
src/dq_design/    cli.py, config.py, grammar.py, git.py,
                  model/ (docs, implementation and change parsing, model builder),
                  checks/ (cross-file checks, source traceability, approval guard, baseline ratchet),
                  output/ (HTML, Markdown, JSON renderers and HTML doc copies),
                  languages/ (one adapter per language),
                  skill/ (bundled AI usage guide, discovery stub and reference docs)
skills/           the dq-design SKILL.md stub for git-based skill loaders
tests/            test_checks.py (fixture repositories, one case per finding kind, per language, per setting)
docs/             the conventions
design/           dq-design's own design tree
examples/minimal/ an example design tree
```

Run the tests with `python -m unittest discover -s tests` (needs only `markdown-it-py`), or in parallel with
`pip install -e ".[test]"` and `python -m pytest -n auto`.
