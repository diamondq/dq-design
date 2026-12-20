# P-C109 Apprise becomes a required dependency instead of an optional extra

Summary: P-C109 Status: done Scope: TR Desc: `TR-D20` makes Apprise the optional extra `dq-design[notify]`; make it a required runtime dependency, so `notify` works after a plain install.

- *Created:* 2026-12-20
- *Spawned:* `TR-D23`, `TR-I13`
- *Outcome:* TR-I13 is done. `apprise>=1.9,<3` is a runtime dependency beside `markdown-it-py`, the `notify` extra stays
  as an empty alias, and Apprise is still imported lazily, only when a message is sent. The missing-Apprise message now
  says to reinstall dq-design. The README, both conventions files, `migrate.md`, `CLAUDE.md` and the `init --agent-hooks`
  output no longer call Apprise optional, the `tr_d20_*` tests became `tr_d23_*`, and `CHANGELOG.md` has one entry.

`TR-D20` (`P-C51`) made Apprise an optional extra, `dq-design[notify]`, imported only by `notify`, because it was about
26 MB installed with its dependencies and `TR-D13` allows one runtime dependency. A plain install therefore cannot send
a notification: `notify` exits 1 with "Apprise is not installed; install dq-design with its extra". Move `apprise` from
`[project.optional-dependencies]` into `dependencies` in `pyproject.toml`.

## What changes

- A new decision supersedes `TR-D20` and modifies `TR-D13` (the runtime dependencies are `markdown-it-py` and
  `apprise`, with what each pulls in).
- `pyproject.toml`: `apprise>=1.9,<3` joins `dependencies`; the `notify` extra goes (or stays empty, see the
  questions).
- `src/dq_design/notify.py`: the "not installed" path and the `NOT_INSTALLED` message lose their reason, and the
  import may move to the top of the module, or stay lazy to keep the start-up of every other command fast.
- Texts that name the extra: `README.md`, `docs/conventions.md` (about line 874), `src/dq_design/skill/references/
  conventions.md`, `design/tool/cli/design.md` (the `notify` decision on a missing Apprise), `design/model/config/
  design.md`, the `CLAUDE.md` line "One runtime dependency", and the tests in `tests/test_checks.py` that cover a
  missing Apprise.
- The attribution that `TR-D13`'s section on `LICENSE`/`NOTICE` describes covers Apprise (BSD-2-Clause) and the
  libraries it pulls in.
- `CHANGELOG.md` gets one entry; the installed size of a plain install grows by about 26 MB.

## Questions to settle when accepted

- Q1 *(done; by TR-D23)*: Does the `notify` extra stay as an empty alias, so `pip install dq-design[notify]` in existing
  instructions and scripts keeps working, or is it removed? Answer: it stays as an empty alias.
- Q2 *(done; by TR-D23)*: Is Apprise still imported only when a message is sent (a lazy import, as `TR-D20` says), or at
  the top of `notify.py`? Answer: it stays lazy.
- Q3 *(done; by TR-D23)*: Should a project with no `[notify]` URLs still pay for the install? That is the cost of the
  change; confirm it is accepted given the generated CI workflow (`TC-D92`) installs the tool on every run. Answer:
  accepted.
