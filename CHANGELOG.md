# Changelog

Every release lists here any finding kind that was added, removed or renamed, and any message whose subjects (the ids,
test names and paths it names) changed, because those can change what a project's `checks-baseline.txt` must hold. A
reworded message that keeps its kind and subjects needs no baseline change, as of baseline format 2. A new check is a
minor version and is off by default.

## Unreleased

- `docs/conventions.md` documents the conventions the checks enforce (healthly's `IMPLEMENTATION.md`, made
  project-neutral). Wording only: the `item-deviations` message no longer says "rule 2", and the docstrings point at the
  new page. No finding kind or subject changes.

- The policy features are configured, not hard-coded. **A project that relied on the old hard-coded behaviour must now say
  so in `dq-design.toml`** (healthly: `[approval] bypass_env = "HEALTHLY_ALLOW_APPROVED_EDIT"`, `[layout] unlisted_dirs =
  ["tools"]`, `[layout] diagram_aliases = ["KS=KE", "KH=KE"]`):
  - `[approval] bypass_env`: the environment variable that, set to `1`, turns the approval-guard findings into notices.
    The default is now `DQ_DESIGN_ALLOW_APPROVED_EDIT` (it was `HEALTHLY_ALLOW_APPROVED_EDIT`).
  - `[manual]` table: `folder` (default `manual`), `covers_keyword` (default `covers`, the `<!-- covers: ... -->` block),
    `stub_marker` (default `<!-- stub -->`) and `ignore_files` (default `README.md`, `SUMMARY.md`). Defaults keep the
    old behaviour. The wording of the `manual-*` messages no longer cites a healthly decision.
  - `[layout] unlisted_dirs` (default none; was a hard-coded `tools`): folders under the docs whose `design.md` need not
    be in a README table. An entry matches the folder and what is under it.
  - `[layout] diagram_aliases` (default none; was a hard-coded `KS` and `KH` may use the box `KE`): entries `"KS=KE"`
    for the `layer-direction` check.
  No finding kind or subject changes; a project without these settings may see new `folder-unlisted` or
  `layer-direction` findings.

- `[evidence]` table: `extensions` (default `.rs .py .wit .md .sh .ps1`; a backticked token with one of them counts as a
  file path in Evidence and Deliverables, and a `:line` after one is stripped from a message's subjects) and `ignore_dirs`
  (default `target`; paths under these folders are not checked). Defaults keep today's checks. Small change: the `:line`
  stripping used to cover only `.md`, `.rs` and `.py`; it now covers every listed extension, so a baseline entry for a
  `.wit`, `.sh` or `.ps1` position may need `--update-baseline`. No finding kind changes.

- `[source] test_name`: a regex with the named groups `prefix` and `number` that says which decision a test function is
  named after (default: the snake-case rule `pc_d5_...`, built from `[ids]`, so nothing changes without it). One rule for
  the project, for every language. Small widening: a Coverage cell's `name*` is now checked when the name matches the rule
  (before, only the exact shape `pc_d5_*` was), so `pc_d5_start_*` is checked too. No finding kind or subject changes.

- New finding kind `coverage-none-reason`, in a new `[checks]` group `no_code_reason` that is **off by default**. When on,
  a Coverage row that lists no item (`| PX-D3 | none | ... |`) must say `no code: <reason>` in its last column (a
  qualifier may sit before the colon: `no code in KD: ...`), so a decision with no coding effect states why. A project
  that turns it on may need to reword rows or baseline the findings.

- The HTML overview header now shows the date and time it was generated (local time, with the time zone).

- `--name NAME` sets the project name shown in the HTML and Markdown titles and the root row. It defaults to the name of
  the `--root` folder; it used to be the hard-coded text "healthly".
- Baseline format 2. `docs/checks-baseline.txt` now starts with `# dq-design baseline format: 2`, and an entry is the finding's
  kind plus its subjects (for example `coverage-missing PX-D3 docs/platform/example/implementation.md`) instead of the
  whole message, so rewording a message no longer makes a baselined finding look new. A file with no format line is
  format 1 and is still matched the old way; if it has entries, a `notice[baseline-format]` says to run `--update-baseline`,
  which rewrites it as format 2 (adding nothing, so without `--allow-new`). A baseline of a newer format than the tool reads
  is refused (exit 2). An empty or missing baseline needs no change.
- Config file `dq-design.toml` (in the root, or `--config PATH`; `--show-config` prints the effective settings). It
  must start with `schema = 1`; an unknown table or key, a wrong type or an invalid value stops the run with exit 2. The
  tables: `[project]` (name, docs folder, readme file, stale_days), `[layout]` (design and implementation file names,
  history folder, files to skip), `[ids]` (the prefix regex and the letter of each kind: decision, question, research,
  implementation), `[status.decision|question|research|implementation]` (the status words a project writes, each mapped to
  a fixed role; a table replaces the default one), `[output]` (html, markdown, json, baseline) and `[checks]` (the groups
  approval_guard, manual, source, known_gaps, layout, and `disable_kinds`). The command-line options still win.
- Changed defaults (a project that wants the old ones sets them in `[output]`, or passes the options):
  the HTML page is `target/design-overview.html` (was `target/docs-overview.html`), the JSON is
  `target/design-overview.json` (was `target/docs-overview.json`), the baseline is `docs/design-baseline.txt` (was
  `docs/checks-baseline.txt`), and `pre-coding-checklist.md` is no longer in the default list of files to skip.
- Language adapters (the `languages` package, one module per language) for the source scan, and a `[source]` table: `roots` (default `core`, `tools`),
  `skip_dirs` (default `target`, `node_modules`, `.git`) and `languages` (default `rust`, `python`, `wit`; `java` is new
  and off by default: `@Test` methods, `@Disabled` / `@Ignore` with no reason). No finding kind changed. Two small
  fixes: a `#` comment line in Python no longer counts as holding a test (it used to skip only `//` lines), and Rust
  `fn` / Python `def` are no longer both looked for in every file. The `test-ignored` message names the language's own
  spelling (`@Disabled("why")` for Java); the Rust message is unchanged.
- A status word that a project writes differently is translated when read; messages still print the default word of a
  role (for example "superseded"), and a word as written when it is the one at fault.
- No finding kind or message changed.

## 0.1.0

healthly's `build-overview.py`, `impl_checks.py` and `test_checks.py`, unchanged except for `--root`, package imports and
`python -m dq_design`.
