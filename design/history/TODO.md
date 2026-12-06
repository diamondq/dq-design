# TODO: extracting and generalising healthly's design tooling

**History.** This was the hand-off file `TODO.md` until 2026-12-06, when its content moved into this design tree
(`design/README.md`; the phases are the changes `P-C1` to `P-C3`). It is kept as the record of how each step was done
and checked; it is not maintained. What is still in force is a decision, what is still to do is an item or a change.

This file is the hand-off from the session that started the work. It is self-contained. Phases A and B are done; the
next work is Phase C (change items): implemented, see its state at the end of that section. Line numbers refer to the initial commit `c6bcf77` of this repo (they will drift).

## Goal

`dq-design` manages a project's *design mechanism*: a tree of design docs (decisions, questions, research, implementation
items, each with a status tag), a status overview built from it (HTML, Markdown, JSON), cross-file consistency checks, a
findings ratchet, and checks that code and tests only cite decisions that exist. It started as three files in the
`healthly` repo (`C:\DQGitHub\healthly\docs\build-overview.py`, `impl_checks.py`, `test_checks.py`). The aim is a generic
tool other projects can use, in any language (not only Rust), while healthly keeps working at every step.

Owner: DiamondQ Consulting Inc. (abbreviated dq). License: Apache 2.0. Standard library only (keep it that way).

## Ground rules

- **Healthly must keep working at every step.** Never leave healthly's `python docs/build-overview.py --strict` broken until
  the switch in Phase A, step 5, and after the switch never leave healthly on a broken release.
- **Do not change behaviour during the extraction** (Phase A). Behaviour changes belong to Phase B, one at a time, each
  verified by the golden run.
- **Never commit on your own initiative.** Stage, show the result, propose a commit message, stop. Commits are
  GPG-signed and need the user's passphrase. No `Co-Authored-By` trailer or other AI attribution in commit messages. Write
  the message to a file and use `git commit -F <file>` (no heredocs or multi-line quoted text in shell commands).
- LF line endings in every text file. The executable is `python`, not `python3`.
- Search only under `C:\DQGitHub` or `C:\DQConsulting`, never the whole drive.
- healthly's own `CLAUDE.md` forbids touching approved decisions in its docs (a guard enforces it). Do not set
  `HEALTHLY_ALLOW_APPROVED_EDIT`; that is for the user.

## Where things are

| What | Where |
|---|---|
| This repo | `C:\DQGitHub\dq-design` (commit `c6bcf77`: verbatim copy, packaging, Apache 2.0) |
| Layout | `src/dq_design/build_overview.py` (was `build-overview.py`), `src/dq_design/impl_checks.py`, `tests/test_checks.py` |
| Packaging | `pyproject.toml`: setuptools >= 77, `requires-python >= 3.11`, console script `dq-design = dq_design.build_overview:main` (does not run yet, see step 3) |
| Dev environment | `.venv` in this repo (git-ignored), `pip install -e .` already done; recreate if needed |
| Source project | `C:\DQGitHub\healthly`, copied at healthly commit `cb3601e18cc3cf6964fc87afe71034f74b8b4d5e` |
| Snapshot tools | `C:\DQGitHub\dq-design-work\snapshot.py` and `compare.py` (outside any repo; see below) |
| Baseline snapshot | `C:\DQGitHub\dq-design-work\snap\old\` (old tool on healthly `cb3601e`: exit 0, 0 problems, 0 findings) |

### The snapshot tools

- `python snapshot.py LABEL -- <tool command>` runs a tool with healthly as the working directory and saves its outputs
  (`overview.html`, `status.md`, `overview.json`, stdout, stderr, exit code, commit) under `snap/LABEL/`. It appends
  `-o`, `--markdown`, `--json` (all pointing into the snapshot folder, so nothing is written into healthly) and
  `--strict` itself. It refuses a dirty repo (`--allow-dirty` overrides) and removes `HEALTHLY_ALLOW_APPROVED_EDIT`
  from the environment.
- `python compare.py A B` compares two snapshots, normalising only the run date and the "N days" ages. It refuses to
  compare snapshots of different commits. Exit 0 = identical.
- Use label `new` for the new tool so that relative links in the outputs match those of `old`.
- If healthly's HEAD has moved since `cb3601e`, re-take `old` with the old script first (it still exists in healthly until
  step 5): `python snapshot.py old -- python docs/build-overview.py`.
- Known weakness: the baseline has zero findings, so it does not exercise the finding messages. See step 4.

## What the code is coupled to (inventory, from the analysis)

**Rust or language specific** (`impl_checks.py` unless noted):
- `SRC_EXT = (".rs", ".py", ".wit")` (line ~200) and `SOURCE_EXT` (~370): hard-coded source extensions.
- `scan_source()` (~206): scans only the top-level folders `core` and `tools`; skips `target`, `node_modules`, `.git`.
- `FN_RE` (`fn` or `def`): Rust and Python only. A Rust test is a fn under an attribute containing `test` (so `#[test]`,
  `#[tokio::test]`); in Python every `def` counts as a test. `BARE_IGNORE_RE` finds `#[ignore]` without a reason.
- `DECISION_FN_RE = ^([a-z]{2,3})_d(\d+)_`: test names like `pc_d5_...` carry the decision id.
- `NOT_A_PATH` (~373) excludes `target/`; `build_overview.py` `LOCATION_RE` (~868) strips `:line` for `.md`, `.rs`, `.py`.

**healthly specific**:
- Labels: "healthly" in `build_overview.py` lines ~614, 616, 629, 744, 750.
- `TOP_LEVEL` (line 64): `README.md`, `IMPLEMENTATION.md`, `MIGRATION.md`, `pre-coding-checklist.md`, `STATUS.md`.
- Fixed layout: `docs/`, `<folder>/design.md`, `<folder>/implementation.md`, `history/` ignored, `docs/checks-baseline.txt`,
  `docs/STATUS.md`, `target/docs-overview.*`. `DOCS` and `REPO` come from `__file__` (lines 61-62).
- Fixed grammar (lines 66-88): ids `[A-Z]{2,3}-[DQR]n` and `-In`; `TAGS` status vocabularies; `SUMMARY_RE`; README layer
  headings `## X: name`, subsystem rows `` | `XX-` | name | `folder` | ``, and a mermaid block with a narrow syntax.
- `manual_checks` (~330): assumes a `manual/` folder, `<!-- covers: ... -->` blocks (healthly PS-D21) and the stub marker
  `<!-- stub -->` (healthly PS-D27, approved 2026-12-06; the `manual-stub` finding: a `done` item whose `Manual:` page
  carries the marker). The docstring and the `manual-*` kinds also name "PS-D21".
- Approval guard (`approval_guard`): compares approved decisions with git HEAD; the bypass is `HEALTHLY_ALLOW_APPROVED_EDIT=1`.
- Uses `git` (blame with `.git-blame-ignore-revs`, log, ls-files).
- `tests/test_checks.py` builds a Rust-shaped fixture repo (`core/src/*.rs`, `px_d1_*` tests), copies the scripts into it
  by their old names (line ~305) and runs `docs/build-overview.py` there (lines ~311, 320).

**Already generic**: counting and percentages, heat colours, blocker ranking, Tarjan build order, the HTML/Markdown/JSON
renderers, the ratchet (fingerprint, partition, `--update-baseline`).

## Phase A: extraction (healthly keeps working; no behaviour change)

1. DONE: snapshot of the old tool's output for healthly (outside this repo).
2. DONE: this repo created, files copied verbatim, packaging and Apache 2.0 added (commit `c6bcf77`).
3. DONE (uncommitted when written; tests pass, 9 of 9): **Root and import seam.** Only this, nothing else. The Apache
   header is on every source file. Next is step 4, the golden run.
   - `--root` (default: git top level of the current directory) replaces the `__file__`-derived `DOCS`/`REPO`
     (docs dir = `<root>/docs` for now). Default output paths keep their meaning (`<root>/target/...`, `docs/STATUS.md`,
     `docs/checks-baseline.txt`).
   - Package-relative imports (`from . import impl_checks`); the `impl_checks` calls that take `repo`/`docs` stay as they are.
   - Add `src/dq_design/__main__.py` so `python -m dq_design` works.
   - Make `tests/test_checks.py` work from this layout: build the fixture repo, then run the package (`python -m dq_design
     --root <fixture>`) instead of copying the scripts under their old names. Same cases, same expectations.
   - Add the Apache 2.0 header to the source files (optional; confirm with the user).
   - Run the tests (wrap in a time limit); they must all pass.
4. DONE: **Golden run.** Both identical after normalising: healthly `cb3601e` (`snap/old` vs `snap/new`, 0 findings) and a
   broken copy (`snap/brokenold` vs `snap/brokennew`: 3 problems and 9 findings of 8 kinds, including an approved-text
   edit and a source test citing a missing decision; built by `dq-design-work\make_broken.py` into the scratch clone
   `dq-design-work\broken-repo`, which has the old scripts in its `docs/`). Note for `snapshot.py`: put `--repo` and
   `--allow-dirty` before the label, or argparse drops the first word of the command. The ratchet
   (`--update-baseline`) is covered by the unit tests, not the golden run. Original text of the step: Install editable into healthly's checks path or run via `python -m dq_design` with `--root C:\DQGitHub\healthly`
   and `python snapshot.py new -- python -m dq_design`, then `python compare.py old new`. Must be identical. Because the
   baseline has zero findings, also add a golden case with deliberately broken docs (a copy of healthly's `docs/` with a few
   injected mistakes, or the `test_checks.py` fixtures) so finding messages and the ratchet are covered; compare old script
   and new package on it.
5. DONE: tag `v0.1.0` (signed, on `b989da5`, pushed) and the healthly switch (healthly commit `9bb3f80`, not pushed when
   written). Bootstrap chosen: a pinned requirement, `docs/requirements.txt` in healthly
   (`dq-design @ git+https://github.com/diamondq/dq-design.git@v0.1.0`), set up with
   `python -m pip install -r docs/requirements.txt`; the pre-commit hook stops with that command when the package is
   missing. healthly's `docs/platform/service/design.md` mention of `impl_checks.py` was inside PS-D27 (proposed), so it
   was edited normally; PS-D21 needed nothing. Left for Phase B step 1: the package still prints `python
   docs/build-overview.py ...` in the `status-stale` finding, the `baseline-fixed` message, the baseline header and the
   "Generated by" lines (healthly's `checks-baseline.txt` and `STATUS.md` carry them too). Original text of the step:
   **Tag `v0.1.0`** ("healthly's tooling, unchanged"; ask the user to commit and tag), then **switch healthly** (a healthly
   change the user commits) (a zipapp was considered and rejected by the user, 2026-12-06; the pinned requirement stays):
   - delete `docs/build-overview.py`, `docs/impl_checks.py`, `docs/test_checks.py` there;
   - find and update healthly's pre-commit hook (it runs `test_checks.py`; `.git/hooks` has only samples, so look for
     `core.hooksPath` or a hooks folder in the repo) and anything that says `python docs/build-overview.py`:
     healthly `CLAUDE.md`, `docs/IMPLEMENTATION.md`, `docs/README.md`, `docs/pre-coding-checklist.md`;
   - decide the bootstrap for a fresh clone: a pinned requirement plus one documented setup command, or a zipapp
     (`python -m zipapp`) so the hook needs nothing installed;
   - during Phase B develop against an editable install (`pip install -e ..\dq-design`) and pin healthly to a tag only at
     checkpoints.

## Phase B: generalise (one step at a time; each must keep the golden run identical for healthly)

Rough order. Each step ends with the package's tests green and `compare.py old new` identical (or a deliberate, documented
change plus the matching `checks-baseline.txt` update in healthly).

1. DONE: **Labels and project name.** `--name` (default: the name of the `--root` folder) replaces the hard-coded
   "healthly" in the HTML title and heading, the Markdown title and the root row; HTML-escaped in the page. A config-file
   setting comes with step 3. Golden: healthly's folder is named `healthly`, so its output is unchanged (`snap/v010`, the
   installed v0.1.0 package, vs `snap/new`, both at healthly `9bb3f80`; `snap/old` is of `cb3601e` and no longer
   comparable since healthly dropped the old scripts). The broken copy needs `--name healthly` because its folder is
   `broken-repo` (`snap/brokenold` vs `snap/brokennew`). Not done, still open: the messages that name
   `python docs/build-overview.py` (see step 5 of Phase A), which are a visible change and want their own step.
   Original text of the step: Replace the hard-coded "healthly" strings with a project-name setting (from `--root`'s
   folder name or config).
2. DONE: **Fix the finding fingerprint and the baseline format early.** Baseline format 2: first line
   `# dq-design baseline format: 2`; an entry is the kind plus the *subjects* of the message (item ids, decision-named test
   functions, file paths without `:line`; `subjects()` in `build_overview.py`), computed from the message, so the 71
   emit sites in `impl_checks.py` are untouched and no message changed. One kind needs an extra pattern
   (`SUBJECT_EXTRA`: `layer-direction` names two bare prefixes); a test fails if any finding of any `CASES` entry names no
   subject, so a new check must name an id, test or path (or get a `SUBJECT_EXTRA` entry). Known looseness: the free
   text of a message is not part of the identity (two `gap-untracked` bullets of one item are told apart only by
   count, and `id-gap` is just `id-gap KC-D`). A format-1 file (no format line) is still matched the old way, with
   `notice[baseline-format]` when it has entries; `--update-baseline` upgrades it; a newer format is refused (exit 2).
   `CHANGELOG.md` is started, with the rule that every release lists changed kinds and subjects. Golden: unchanged
   (healthly's baseline is empty). Not done: structured findings (a `key` carried by each emit site) would be exact,
   but touches all 71 sites; do it if the looseness bites. Original text of the step: The ratchet fingerprints findings
   as kind plus message text, so rewording a message makes every baselined finding look new. Make the fingerprint stable
   (kind plus stable fields), add a version header to `checks-baseline.txt`, and say in release notes whenever a kind or
   message changes.
3. DONE: **Config file `dq-design.toml`** (`config.py`; tables `[project]`, `[layout]`, `[ids]`, `[status.<kind>]`,
   `[output]`, `[checks]`; the full list is `--show-config` and the module docstring). Decisions taken with the user: a
   `[status.K]` table maps each word the project writes to a fixed *role* (not a counter: `open-proposed`, `folded`, ... are
   roles of a question), and replaces the default table; the kind of implementation items is `implementation` (in `[ids]`
   and `[status]`; "item" is the generic parent of all id kinds); config is looked up in the root only; one docs folder.
   Defaults changed on purpose: html `target/design-overview.html`, json `target/design-overview.json`, baseline
   `docs/design-baseline.txt` (were `docs-overview.*` and `docs/checks-baseline.txt`), and `pre-coding-checklist.md`
   dropped from `top_level_ignore` (healthly deleted it in `e28bf8a`). Everything else reproduces today's behaviour: golden
   identical for healthly (`snap/v010` vs `snap/new`) and the broken copy, with `--baseline docs/checks-baseline.txt` pinned
   (the summary line prints the baseline path). Tests: `ConfigTests` (defaults, bad-config messages, kinds known to the
   config, a variant project with non-default settings in every table that must check clean with the same counts,
   switches). When healthly bumps past v0.1.0 it must either `git mv docs/checks-baseline.txt docs/design-baseline.txt` or
   set `[output] baseline = "docs/checks-baseline.txt"`; its hook passes `-o` explicitly. Left hard-coded, found while
   doing this (each belongs to a later step): the README parsing and the layer/subsystem wording in the HTML and
   Markdown output (step 7); `{"KE"} if x in ("KS", "KH")` in the `layer-direction` check and
   `r.startswith("tools")` in `folder-unlisted` (healthly specifics, step 8); the section names `Reading list`,
   `Coverage`, `Known gaps`, `Deviations` and the field names `Covers`, `Depends on items`, `Evidence` and `Manual:`
   (`Manual:` is read by the manual check, PS-D21, see step 8; `Api:` is a healthly deliverable field the code does not
   read) (step 10);
   `manual/` (step 8); the command in the hints (still `python docs/build-overview.py`). Messages print the default word of
   a status role, not the project's.
   Original text of the step: docs dir, top-level files to ignore, names of
   `design.md` / `implementation.md` / `history/`, project name, ID grammar (prefix regex, kind letters), status vocabularies,
   implementation statuses, output paths, which optional checks are on. Defaults reproduce today's behaviour exactly.
4. DONE (uncommitted when written; tests pass, 28 of 28): the `languages` package has the adapters, one module each (Rust, Python, WIT, Java;
   `functions()`, `comments`, `marker_tests`, the skip wording) and `[source]` in the config (`roots`, `skip_dirs`,
   `languages`) feeds `scan_source`. Java proves the abstraction (`@Test`, `@Disabled` / `@Ignore`). Golden: broken copy
   identical (`snap/brokenold` vs `snap/brokennew2`); healthly itself could not be re-taken (its HEAD is `e28bf8a` and it
   has uncommitted edits). Two tiny deliberate fixes, in `CHANGELOG.md`. Not done: Python still treats every `def` as a
   test (no naming rule or marker yet; a `[source]` option for it), and a JS/TS adapter (tests are strings, so it waits
   for step 5). Original text: **Language adapters** for the source scan. An interface (extensions, find test functions, find ignored/skipped tests,
   decision-id naming rule), with a Rust adapter and a Python adapter that reproduce today's behaviour, then a third
   language (Java `@Test`/`@Disabled` or JS/TS `it(`/`test(`/`.skip`) to prove the abstraction. Source roots (now `core`,
   `tools`) and skipped folders (now `target`, `node_modules`, `.git`) become config. In Python, "every def is a test" is
   wrong for ordinary code: use a naming rule or the framework's marker.
5. DONE (uncommitted when written; tests pass, 29 of 29): **Test-name convention.** `[source] test_name` is a regex
   with the named groups `prefix` and `number`; empty means today's `pc_d5_` rule built from `[ids]`. One rule for the
   project, not one per adapter (do per-adapter only if a project mixes conventions). The Coverage-cell check now takes
   any `name*` that matches the rule (small widening, in `CHANGELOG.md`). Golden: broken copy identical in findings, JSON,
   Markdown, stdout and exit (`snap/brokenold` vs `snap/brokennew3`; the HTML differs only by the earlier refresh tag and
   timestamp). Not done: a JS/TS adapter, where the id sits in a test string and not a function name.
   Original text: **Generalise the test-name convention** (`pc_d5_*` is lowercase with underscores; Java is camelCase, JS uses strings):
   a configurable pattern per adapter that yields the id.
6. DONE (tests pass, 30 of 30): **Evidence/deliverable path checks.** `[evidence]` has `extensions` (default
   `.rs .py .wit .md .sh .ps1`; makes a bare token a path and is what `LOCATION_RE` strips `:line` after) and
   `ignore_dirs` (default `target`). `SOURCE_EXT`, `NOT_A_PATH` and `LOCATION_RE` are built in `configure()`. The
   OS-path heuristics (`/proc`, ...) stay fixed. Deliberate change: `:line` stripping now covers every listed extension,
   not just `.md/.rs/.py` (in `CHANGELOG.md`). Golden: broken copy identical (`snap/brokennew3` vs `snap/brokennew4`;
   the HTML differs only in the "Generated by" line and the timestamp).
   Original text: **Parameterise the evidence/deliverable path checks**: `SOURCE_EXT`, the `target/` exclusion in
   `NOT_A_PATH`, the `LOCATION_RE` suffixes, the OS-path heuristics (`/proc`, ...).
7. DONE (uncommitted when written): **README layout.** Documented, not made configurable: `docs/readme-format.md` has the
   grammar (layer headings, subsystem rows, the mermaid subset) and its limits; `examples/minimal/` is a small docs tree,
   and `ExampleTests` copies it, commits it and requires a clean `--strict` run plus the layers and diagram boxes in the
   JSON. No behaviour change, no golden run needed. Left for step 8: the `KS`/`KH`/`KE` exception in `layer-direction`;
   for later, if a project needs it: layer ids longer than one letter. Original text: either document the required
   format (layer headings, subsystem table, mermaid block) with its limits, or make it configurable. Add an example tree.
8. DONE (uncommitted when written; tests pass, 33 of 33): the policy features are configured. `[approval] bypass_env`,
   `[manual]` (`folder`, `covers_keyword`, `stub_marker`, `ignore_files`), `[layout] unlisted_dirs` and
   `diagram_aliases`; `top_level_ignore` already existed (step 3). The `manual` and `approval_guard` groups were already
   switchable in `[checks]`. Deliberate change, in `CHANGELOG.md`: the defaults no longer carry healthly's values, so
   **healthly needs a `dq-design.toml`** (or keep `[output] baseline` etc. in its hook) with `[approval] bypass_env =
   "HEALTHLY_ALLOW_APPROVED_EDIT"`, `[layout] unlisted_dirs = ["tools"]`, `[layout] diagram_aliases = ["KS=KE",
   "KH=KE"]` before it moves past v0.1.0 (and its `HEALTHLY_ALLOW_APPROVED_EDIT` guard in `CLAUDE.md` stays valid
   only with it). Golden: broken copy identical in Markdown, JSON, stdout, stderr and exit (`snap/brokennew4` vs
   `snap/brokennew5`, run with `dq-design-work\golden-healthly.toml`; the HTML differs in the timestamp and one age).
   Not done: the field name `Manual:` and the other field and section names are step 10. Healthly's follow-up
   decision superseding PS-D21 and PS-D27 is the user's, once step 10 documents the manual checks. Original text:
   **Make the policy features optional modules**: the approval guard (its bypass variable name becomes configurable instead
   of `HEALTHLY_ALLOW_APPROVED_EDIT`), `manual_checks` (the `manual/` folder, the covers blocks and the stub marker), and
   the fixed `TOP_LEVEL` list. The manual part must cover everything healthly's PS-D21 and PS-D27 specify: the folder
   name, the `covers:` block syntax, the `<!-- stub -->` marker and the `manual-stub` finding (a `done` item whose
   `Manual:` page carries the marker), each configurable or documented, with the project-neutral wording replacing the
   "PS-D21" in the docstring. Once this is done and documented here (step 10), healthly should add a decision that
   supersedes PS-D21 and PS-D27 by pointing at dq-design's documentation (healthly's decisions are approved and are never
   edited).
9. DONE (uncommitted when written): **Tests per language.** `LanguageMatrixTests` renders one set of scenarios
   (`LANGUAGE_CASES`: clean citation, clean test, unknown id, superseded id, unknown decision in a function name, a helper
   named after a decision, a bare skip, a skip with a reason, which is the false-positive case) as a source file of each
   adapter (`render_source`) and runs the tool end to end; a case lists the languages it has no meaning for (Python has
   no skip marker and treats every def as a test; WIT holds no functions). A test fails when an adapter is added without
   being added to the matrix. Added unit tests for the Rust and WIT adapters (Java and Python had them). Existing
   healthly-shaped `CASES` stay as they are. No code change. Original text: parameterise the fixture repo so each
   adapter gets its own cases; keep the false-positive cases.
10. DONE (uncommitted when written): `docs/conventions.md` is the project-neutral version of healthly's
    `IMPLEMENTATION.md` (items and ids, status tags, the approval guard, the implementation file and what each part
    feeds, the Summary line, Known gaps, manual pages, traceability, cross-references, the baseline and ratchet, working
    rules), written against what the code checks; the README is updated and points at it. Wording-only changes in the
    code (see `CHANGELOG.md`). The default `top_level_ignore` keeps `IMPLEMENTATION.md` and `MIGRATION.md`: decided with
    the user 2026-12-06 that they belong to the design mechanism, not to healthly; `docs/conventions.md` now says what each
    default file is. The messages that name
    `python docs/build-overview.py` were done in step 11 (the CLI). The worked `implementation.md` is done:
    `examples/minimal/docs/platform/example/implementation.md` (a done item, a blocked item with a known gap, Coverage),
    with a small `core/src` and `core/tests` so its paths and test names resolve; `ExampleTests` checks it clean and that
    the items are read. Original text: **Documentation of the conventions.** healthly's `docs/IMPLEMENTATION.md` describes the status tags, the `Summary:`
    line and the working rules; a generic tool needs its own version of that (what an item is, the tag vocabulary, the
    Summary format, traceability rules), shipped with the package or in a docs folder here.
11. DONE (released as 0.2.0, tag v0.2.0; healthly is on it): **CLI and packaging** (the original "step 8").
    Done: the commands `build`, `check`, `baseline update` and `init` (no command still means `build`, all old flags
    kept; `check` writes no page); `"format": 1` in the JSON; `.pre-commit-hooks.yaml`; `.github/workflows/test.yml`
    (Linux and Windows, Python 3.11 and 3.13; green on GitHub; `checkout` and `setup-python` are at v7, which run on Node 24); the hint messages no longer name the old
    script. Release 0.2.0 is prepared (version in `pyproject.toml`, dated `CHANGELOG.md` with "Upgrading from 0.1.0",
    hook example at `v0.2.0`); the user commits, tags `v0.2.0` (signed) and pushes it, then healthly gets a
    `dq-design.toml` and the pin `@v0.2.0` in `docs/requirements.txt`. Dropped (user, 2026-12-06): the golden CI job against a
    pinned healthly commit; dq-design has no requirement against healthly. Healthly checks a new release itself, when it bumps
    its pin (its `--strict` run and hook). Deferred (user, 2026-12-06): the pre-commit framework. Healthly keeps its own git hook
    (`.githooks/pre-commit`) and its editable install, which work; the framework builds its own environment and would
    not use the editable install. `.pre-commit-hooks.yaml` stays in the repo, untested. If taken up later: first add the
    baseline-growth notice to `check` (healthly's hook prints lines added to the baseline), then try it with
    `pre-commit try-repo` on a throwaway healthly branch. The Maven step is healthly's own work, not
    dq-design's (done there 2026-12-06: a `design-check` exec step in the root `pom.xml`, plus Python in its CI). The default
    `top_level_ignore` stays as it is (step 10). Original list:
    - subcommands over one model: `build`, `check [--strict]`, `baseline update [--allow-new]`, `init`; keep the old flags
      (`--strict`, `--stale-days`, `--baseline`, `-o`, `--markdown`, `--json`);
    - `init` writes a starter config and a skeleton docs tree;
    - version the JSON output (`"format": 1`) and keep additions backward compatible;
    - `.pre-commit-hooks.yaml` so consumers get it with one line;
    - CI on Linux and Windows (line endings, path separators, git availability); no golden job against healthly (dropped);
    - semver and a changelog that says which finding kinds changed (a new check is a minor bump and off by default);
    - (moved to healthly, done there) a Maven `exec` step in healthly's build;
    - PyPI only if someone outside asks; otherwise a tagged git dependency.

## Phase C: change items (requests that drive the design)

Discussed with the user 2026-12-06. A new kind of item, above the four existing ones: a request from outside the design
that the design must answer. It covers two cases with one kind: an idea someone records, and (later) a ticket from an
issue tracker. Changes spawn questions, decisions, research and implementation items; those stay what they are.
Agreed so far:

- **Name and letter:** *change*, `C` (a "change request"). Not "proposal" (clashes with the decision status
  `proposed`), not "issue" or "request" (`I` and `R` are taken). The word and letter are configurable like the others.
- **One numbering for the whole project.** The id carries a fixed project prefix, not the scope: `P-C12`. A change's
  scope moves (an idea starts project-wide and narrows to a subsystem), and an id never changes, so the scope cannot be
  part of the id. The project prefix is a setting (`[ids] project_prefix`, default `P`). A single capital never clashes
  with a subsystem prefix (two or three capitals); the id parser and `dangling-ref` must accept it for changes only.
- **Scope is a field:** `project`, a layer letter, or a subsystem prefix (`Scope: PC`). Unknown scope is a finding.
  The overview groups changes by scope: a project row, one per layer, one per subsystem (and maybe the heat map).
- **One file per change**, `docs/changes/C12.md` (folder name a setting). Change files live only in that one folder
  (decided by the user 2026-12-06): there is a single, project-level numbering, so a single folder. Each file is shaped like an implementation item: a heading
  `# P-C12 Title`, one Summary line (`Summary: P-C12 Status: accepted Scope: PC Desc: ...`), fields `Spawned:` (the ids
  it led to) and `Outcome:` (what was done, or why not), then free text. One file each keeps a future sync simple.
- **Statuses** (roles): `open` (raised, not looked at), `accepted` (design work spawned), `deferred` /
  `deferred until XX-Qn`, `done`, `rejected`, `folded into P-Cn` (duplicate).
- **Links live on the change** (`Spawned:`), so no existing item needs a new field.
- **Checks** (a new `[checks] changes` group, **on** by default: decided by the user 2026-12-06, because they can only
  fire on files in the changes folder, which no project had): `done` change with an unfinished spawned item; `accepted`
  change that spawned nothing; `deferred until` a finished item; `rejected` or `done` with an empty `Outcome:`; unknown
  scope; the usual id-gap and duplicate checks for `P-C`. An unknown spawned id is a plain `dangling-ref`.
- **Tickets are not part of Phase C**, but the design must allow them. Later, an optional `Ticket: github#123` field
  links a change to a tracker issue, and a separate `dq-design sync github|gitlab` command (stdlib `urllib`; the checker
  itself never touches the network) imports tickets one way: the tracker owns title, body and open/closed; the docs own
  scope, status and links. Still to decide then: whether every ticket is imported or only labelled ones (most are bugs
  that only need an implementation item), and whether local ideas keep their own `C` numbers or are filed in the tracker.

- **Overview** (decided by the user 2026-12-06): a new super column *Changes*. The super columns are ordered Changes,
  Questions, Research, Decisions, Implementations. The Changes super column has at least the columns open, accepted,
  done, deferred and rejected (folded changes can be counted without a column of their own). The counts roll up like
  every other column (decided by the user 2026-12-06): a row counts the changes of its scope and of every row under it,
  and a layer row and the top row show `total (own)`, where own is the changes scoped to that row itself.

**State (2026-12-06): implemented, not committed, not released.** Tests pass (47, with 123 subtests). What was built:

- `config.py`: `[ids] project_prefix` (capitals the subsystem prefix regex does not match) and `change` (one capital;
  it may equal another kind's letter, since the prefix tells them apart), `[changes] folder`, `[status.change]` (roles
  open, accepted, deferred, done, rejected, folded), `[checks] changes`. `STATUS_KINDS` is the four kinds plus change.
- `impl_checks.py`: `parse_changes()` (every `.md` directly in the folder except `README.md`), the seven `change-*`
  kinds, change ids in `dangling-ref` and `id-gap`. A change file is exempt from `cites-superseded` / `cites-closed`
  (its Spawned line is a record).
- `build_overview.py`: counters `c_open`, `c_accepted`, `c_done`, `c_deferred`, `c_rejected`, `c_folded` (no column for
  folded); the columns reordered; open changes are yellow and expand to a list in a subsystem row; a table of the open,
  accepted and deferred changes in HTML and Markdown; JSON `own_changes` and `changes`. A duplicate change id and an
  unreadable Summary line are problems.
- Tests: the fixture has three changes (accepted for `PX`, done for the project, open for layer `P`); a case per new
  kind, quiet cases, problem cases, config errors, the switch, and the variant project with its own change words.
  `examples/minimal/docs/changes/` has three worked changes. `docs/conventions.md` has a "Changes" section;
  `CHANGELOG.md` has an Unreleased entry.

Also unreleased (user, 2026-12-06): the default docs folder is `design/`, not `docs/`; `[output] markdown` and
`baseline` follow `[project] docs` unless set (see `CHANGELOG.md`).

Next: release (a minor version, 0.3.0) and bump healthly; healthly must add `docs = "docs"` to `[project]` in its
`dq-design.toml` (checked: with it, the new code finds only `status-stale` there) and regenerate its `STATUS.md` (the
columns moved).
Not done, for later if wanted: open changes in "Oldest waiting", the heat map's use of changes, `init` writing a change.

## Open decisions for the user

- Confirm the Python floor 3.11 (set in `pyproject.toml`; it keeps `tomllib` available). If an older Python must be
  supported, `tomli` becomes the single dependency or the config moves to JSON.
- Apache license headers in each source file, and a `NOTICE` file: neither is required; not added yet.
- Confirm that healthly's own licence (if any) does not conflict with relicensing these files as Apache 2.0.
- Where the repo is hosted (no remote yet) and whether to preserve healthly's history for the three files
  (`git filter-repo` is not installed; the history stays in healthly).
- The snapshot tools in `dq-design-work` stay outside any repo: the golden run is not becoming a CI job, and they are tied
  to healthly. Drop them once Phase B is over.
- (Decided: the bootstrap stays the pinned requirement in `docs/requirements.txt`; no zipapp.)
- Distribution: tagged git dependency (the default) versus an internal or public package index.
