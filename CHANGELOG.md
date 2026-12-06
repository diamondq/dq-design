# Changelog

Every release lists here any finding kind that was added, removed or renamed, and any message whose subjects (the ids,
test names and paths it names) changed, because those can change what a project's `checks-baseline.txt` must hold. A
reworded message that keeps its kind and subjects needs no baseline change, as of baseline format 2. A new check is a
minor version and is off by default.

## Unreleased

- `--name NAME` sets the project name shown in the HTML and Markdown titles and the root row. It defaults to the name of
  the `--root` folder; it used to be the hard-coded text "healthly".
- Baseline format 2. `docs/checks-baseline.txt` now starts with `# dq-design baseline format: 2`, and an entry is the finding's
  kind plus its subjects (for example `coverage-missing PX-D3 docs/platform/example/implementation.md`) instead of the
  whole message, so rewording a message no longer makes a baselined finding look new. A file with no format line is
  format 1 and is still matched the old way; if it has entries, a `notice[baseline-format]` says to run `--update-baseline`,
  which rewrites it as format 2 (adding nothing, so without `--allow-new`). A baseline of a newer format than the tool reads
  is refused (exit 2). An empty or missing baseline needs no change.
- No finding kind or message changed.

## 0.1.0

healthly's `build-overview.py`, `impl_checks.py` and `test_checks.py`, unchanged except for `--root`, package imports and
`python -m dq_design`.
