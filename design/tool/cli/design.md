# Command line

*Depends on:* `MI`, `MC`, `CX`, `CS`, `CR`, `OV`.
*Used by:* `TR`.

The `dq-design` command and `python -m dq_design` (`src/dq_design/build_overview.py`, `main`).

## Decisions

- **TC-D1** *(approved 2026-12-06)* The commands are `build`, `check`, `baseline update` and `init`. No command means
  `build`, and every option of earlier releases keeps working (`--strict`, `--stale-days`, `--baseline`, `-o`,
  `--markdown`, `--json`).
- **TC-D2** *(approved 2026-12-06)* `check` writes nothing: no page, no Markdown.
- **TC-D3** *(approved 2026-12-06)* `init` writes a starter `dq-design.toml` and a one-subsystem docs tree, and never
  overwrites a file.
- **TC-D4** *(approved 2026-12-06)* `--root` defaults to the git top level of the current directory; nothing is derived
  from where the package is installed.
- **TC-D5** *(approved 2026-12-06)* Exit 0 when clean, 1 when `--strict` meets a finding the baseline does not allow, 2
  for an unusable configuration, docs tree or baseline.
- **TC-D6** *(approved 2026-12-06)* The package runs as `python -m dq_design` and as the console script `dq-design`.
  Messages and generated files name `python -m dq_design`, never the old `docs/build-overview.py`.
- **TC-D7** *(approved 2026-12-06)* The starter tree that `init` writes also holds one example change, `P-C1` in the
  changes folder, scoped to the project and `open`, so that it can be edited or deleted without a finding.
