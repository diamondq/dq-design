# P-C58 Default command is `ready` instead of `build`

Summary: P-C58 Status: done Scope: TC Desc: Omitting the subcommand defaults to `ready` (read-only) rather than `build`, and plain `dq-design --ready` (and other `ready` flags) work without naming `ready`.

- *Created:* 2026-12-14
- *Spawned:* `TC-D59`, `TC-D60`, `TC-I48`
- *Outcome:* Omitting the subcommand now runs `ready` (read-only) instead of `build`, top-level options accept shared and `ready` flags (including `--ready` and boolean `--json`), and `build`-only top-level options are removed (`TC-D59`, `TC-D60`, `TC-I48`, superseding `TC-D1` and `TC-D24`). Updated CLI, pre-commit hook, docs, release instructions, tests and `CHANGELOG.md`.

Running `dq-design` (or `python -m dq_design`) without a subcommand currently defaults to `build` (`TC-D1`), which
rewrites `STATUS.md`, `changes.md` and the HTML overview. It should default to `ready` instead so an unqualified
invocation is a read-only query.

In particular, a plain `dq-design --ready` (as well as other `ready` options such as `--json`, `--ai`, `--blocked`,
`--waiting`, `--next`, `--order`, `--tracks` and filters) must work when no subcommand is given.

Moving the default also resolves a conflict with top-level `--json`: today top-level `--json` takes an optional `PATH`
for `build`, so `dq-design --json ready` consumes `ready` as an output filename and runs `build`, and
`dq-design --json --root . ready` overwrites `args.json` from `DEFAULT` to a path before `run_ready` checks
`args.json is DEFAULT`, printing plain text instead of JSON.

## Questions to settle when accepted

- *(settled by TC-D59)* Which options stay at the top level when no subcommand is given: every `ready` option (including `--ready` and boolean
  `--json`), and should `build`-only top-level options (`--strict`, `-o`/`--output`, `--markdown`, `--baseline`,
  `--update-baseline`, `--allow-new`) be removed (with or without a hint pointing to `build` / `check` / `baseline update`)?
  (Answered: top-level accepts the shared options plus all `ready` options, and removes the `build`-only options.)
- *(settled by TC-D59)* What callers, hooks, docs and tests (including `healthly`) invoke `dq-design` without `build` and need updating when
  `TC-D1` is superseded? (Answered: update this repo's CLI, docs, release instructions and tests; no extra `healthly`
  callers to note beyond `CHANGELOG.md`.)
