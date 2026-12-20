# Packaging and release: implementation

*Subsystem `TR` (packaging and release). Design: `design.md`. Implementation item IDs are `TR-I<n>`.*

*Status:* done  (as of 2026-12-20)

## Seams

- *Needs:* the command line (`TC`).
- *Offers:* tagged releases that healthly (and later other projects) pin.

## Items

### TR-I1 Package and licence

Summary: TR-I1 Status: done Blocked By: Desc: An installable package with no dependencies, under Apache 2.0, copied verbatim from healthly.

- *Covers:* `TR-D3`, `TR-D11`
- *Deliverables:*
  - Packaging: `pyproject.toml`, `LICENSE`
  - Manual: `none: README.md`
- *Done when:*
  - `pip install -e .` works and every source file carries the Apache header
- *Implementation Item Dependencies:*
- *Evidence:* commit `c6bcf77`; `pyproject.toml`, `LICENSE`

### TR-I2 Golden runs

Summary: TR-I2 Status: done Blocked By: Desc: Each behaviour change of the extraction and the generalisation was compared with the old tool on healthly and on a broken copy.

- *Covers:* `TR-D10`
- *Deliverables:*
  - Tools: snapshot.py, compare.py and make_broken.py in `C:\DQGitHub\dq-design-work` (outside any repository)
  - Manual: `none: tools outside the repository`
- *Done when:*
  - every Phase A and Phase B step has an identical (or deliberately and documentedly different) comparison
- *Implementation Item Dependencies:*
- *Evidence:* the results of each comparison in `design/history/TODO.md`; the tools and the snapshots (old, new,
  v010, brokenold and brokennew to brokennew5) were deleted afterwards (`TR-D16`)

### TR-I3 Release 0.1.0 and the healthly switch

Summary: TR-I3 Status: done Blocked By: Desc: healthly runs the tagged package instead of its own copies of the scripts.

- *Covers:* `TR-D8`
- *Deliverables:*
  - Release: tag `v0.1.0` (signed); healthly commit `9bb3f80`
  - Manual: `none: CHANGELOG.md`
- *Done when:*
  - healthly's hook and `--strict` run pass with the pinned package and without the old scripts
- *Implementation Item Dependencies:* `TR-I1`, `TR-I2`, `TC-I1`
- *Evidence:* tag `v0.1.0`; healthly's docs/requirements.txt pins it

### TR-I4 CI, change log and release 0.2.0

Summary: TR-I4 Status: done Blocked By: Desc: Tests run on Linux and Windows in CI, the change log lists what affects a baseline, and 0.2.0 is released.

- *Covers:* `TR-D5`, `TR-D6`, `TR-D9`
- *Deliverables:*
  - CI: `.github/workflows/test.yml`
  - Release notes: `CHANGELOG.md`
  - Line endings: `.gitattributes`
  - Manual: `none: CHANGELOG.md`
- *Done when:*
  - CI is green on Linux and Windows, and healthly is on `v0.2.0`
- *Implementation Item Dependencies:* `TR-I3`, `TC-I2`
- *Evidence:* tag `v0.2.0`; `.github/workflows/test.yml` green on GitHub

### TR-I5 Release 0.3.0 and bump healthly

Summary: TR-I5 Status: done Blocked By: Desc: Changes and the design/ default are released, and healthly runs on them.

- *Covers:* `TR-D5`
- *Deliverables:*
  - Release: `CHANGELOG.md` (the Unreleased entry dated), `pyproject.toml` (version 0.3.0), tag `v0.3.0` (signed)
  - healthly: `docs = "docs"` in `[project]` of its dq-design.toml, its pin at `@v0.3.0`, its STATUS.md regenerated
  - Manual: `none: CHANGELOG.md`
- *Done when:*
  - healthly's `--strict` run is clean on `v0.3.0` (with `docs = "docs"` the code finds only `status-stale` there, which the regeneration clears)
- *Implementation Item Dependencies:* `MI-I3`, `MI-I4`, `CX-I3`, `OV-I3`, `OV-I4`, `TR-I4`
- *Evidence:* tag `v0.3.0`; `CHANGELOG.md` (0.3.0); healthly's dq-design.toml has `docs = "docs"` and its
  docs/requirements.txt pins `@v0.3.0`

### TR-I6 dq-design's own design tree

Summary: TR-I6 Status: done Blocked By: Desc: dq-design's design lives in design/ and checks clean with the tool run from the source tree.

- *Covers:* `TR-D12`
- *Deliverables:*
  - Settings: `dq-design.toml`
  - Design: `design/README.md`, `design/STATUS.md`
  - Manual pages: `docs/conventions.md` and `docs/readme-format.md` carry covers blocks
  - Manual: `none: the design tree is internal`
- *Done when:*
  - `python -m dq_design check --strict` passes on this repository with an empty baseline
- *Implementation Item Dependencies:*
- *Evidence:* `dq-design.toml`, `design/README.md`, `design/history/TODO.md`

### TR-I7 The markdown-it-py dependency

Summary: TR-I7 Status: done Blocked By: Desc: The package declares markdown-it-py, CI installs it, and the docs no longer say standard library only.

- *Covers:* `TR-D13`
- *Deliverables:*
  - Packaging: `pyproject.toml` (`dependencies`), `.github/workflows/test.yml`
  - Docs: `README.md`, `CLAUDE.md`
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - `pip install -e .` brings in markdown-it-py, and the tests pass with it
- *Implementation Item Dependencies:* `TR-I1`
- *Evidence:* `tests/test_checks.py` passes in `.venv` (markdown-it-py 4.3.0); the comparison of the four libraries is
  in `TR-D13`

### TR-I8 Layered source tree and Grammar object

Summary: TR-I8 Status: done Blocked By: Desc: Split build_overview.py and impl_checks.py into model/, checks/, output/, grammar.py, git.py and cli.py without module-level globals.

- *Covers:* `TR-D17`
- *Deliverables:*
  - Core: `src/dq_design/grammar.py`, `src/dq_design/git.py`, `src/dq_design/cli.py`, `src/dq_design/__main__.py`
  - Model: `src/dq_design/model/docs.py`, `src/dq_design/model/impl.py`, `src/dq_design/model/build.py`
  - Checks: `src/dq_design/checks/cross.py`, `src/dq_design/checks/source.py`, `src/dq_design/checks/approval.py`, `src/dq_design/checks/baseline.py`
  - Output: `src/dq_design/output/html.py`, `src/dq_design/output/markdown.py`, `src/dq_design/output/json.py`, `src/dq_design/output/copies.py`
  - Packaging & tests: `pyproject.toml`, `tests/test_checks.py`
  - Manual: `none: internal code organization`
- *Done when:*
  - `build_overview.py`, `impl_checks.py` and top-level `copies.py` are replaced by the layered layout, module-level mutable globals are gone, and the full test suite and `python -m dq_design check --strict` pass
- *Implementation Item Dependencies:* `TR-I1`, `TR-I7`
- *Evidence:* `src/dq_design/grammar.py`, `src/dq_design/git.py`, `src/dq_design/cli.py`, `src/dq_design/model/`,
  `src/dq_design/checks/`, `src/dq_design/output/`, `pyproject.toml`, `tests/test_checks.py`

### TR-I9 Release 0.3.1

Summary: TR-I9 Status: done Blocked By: Desc: The named change and research files, the changes index and the script-free overview are released as 0.3.1.

- *Covers:* `TR-D5`, `TR-D18`
- *Deliverables:*
  - Release: `CHANGELOG.md` (the Unreleased entry dated), `pyproject.toml` (version 0.3.1), tag `v0.3.1` (signed)
  - Manual: `none: CHANGELOG.md`
- *Done when:*
  - `python -m dq_design check --strict` passes on this repository with `pyproject.toml` at 0.3.1 and `CHANGELOG.md` dated
- *Implementation Item Dependencies:* `MI-I5`, `MI-I6`, `MI-I7`, `OV-I14`, `OV-I15`, `OV-I16`, `OV-I17`, `CX-I4`, `TR-I8`
- *Evidence:* tag `v0.3.1`; `CHANGELOG.md` (0.3.1); `pyproject.toml` version 0.3.1

### TR-I10 Remove the pre-commit framework hook definition

Summary: TR-I10 Status: done Blocked By: Desc: .pre-commit-hooks.yaml, the README line that points to it and the test that reads it are removed.

- *Covers:* `TR-D19`
- *Deliverables:*
  - Code: the pre-commit framework hook definition file deleted, `README.md` (the pre-commit framework line removed)
  - Unit tests: `tests/test_checks.py` (the test that read the hook definition removed)
  - Manual: `none: README.md`
- *Done when:*
  - no file or test names `.pre-commit-hooks.yaml` except `CHANGELOG.md` history and the design docs; `CHANGELOG.md` notes the removal; `python -m dq_design check --strict` passes
- *Implementation Item Dependencies:*
- *Evidence:* the hook definition file, its README line and its test removed; `CHANGELOG.md`; `check --strict` passes

### TR-I11 LF test checks only git-tracked files

Summary: TR-I11 Status: done Blocked By: Desc: PackagingTests.test_every_text_file_has_lf_endings reads the file list from git ls-files, so git-ignored local files are not checked.

- *Covers:* `TR-D21`
- *Deliverables:*
  - Unit tests: `tests/test_checks.py` (`test_every_text_file_has_lf_endings` takes its files from `git ls-files` instead of walking the tree)
  - Manual: `none: test change only`
- *Done when:*
  - the test passes with a CRLF `dq-design.local.toml` present in the repository folder, and still fails for a tracked text file with CRLF endings; `CHANGELOG.md` needs no entry (no finding kind changes); `python -m dq_design build --strict` passes
- *Implementation Item Dependencies:*
- *Evidence:* `tests/test_checks.py` (`PackagingTests.test_every_text_file_has_lf_endings` reads `git ls-files`); checked by hand: a CRLF
  git-ignored local settings file passes, a CRLF tracked file fails; `check --strict` passes

### TR-I12 The pin of a generated workflow

Summary: TR-I12 Status: done Blocked By: Desc: One function gives the pin line `dq-design @ git+https://github.com/diamondq/dq-design.git@vX.Y.Z` for the installed tool, or an error when the tool is not a tagged release, and reads the version back out of such a line.

- *Covers:* `TR-D22`
- *Deliverables:*
  - Code: a small module under `src/dq_design/` (the pin line, the refusal and the reader of a pin, shared by `init --ci` and the check of `CX-D32`)
  - Unit tests: `tests/test_checks.py` (`tr_d22_*`: a release version gives the line, a `.dev` or other non-release version is refused with a message, the reader returns the version of a line and nothing for text that has no pin)
  - Manual: none here: `TC-I82` writes the page
  - Docs: none here: `TC-I82` writes the one `CHANGELOG.md` entry of `P-C88`
- *Done when:*
  - the pin of `0.3.9` is `dq-design @ git+https://github.com/diamondq/dq-design.git@v0.3.9`
  - a version that is not `X.Y.Z` is refused, naming the version and saying why
  - the reader and the writer agree on every line the writer makes, and unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/workflow_pin.py` (`pin_line`, `PinError`, `read_pin`); `tests/test_checks.py`
  (`WorkflowPinTests`, `test_tr_d22_*`) passes

### TR-I13 Apprise is a required dependency

Summary: TR-I13 Status: done Blocked By: Desc: `apprise` moves into `dependencies`, the `notify` extra stays as an empty alias, and every text and test that calls Apprise optional says it is required.

- *Covers:* `TR-D23`
- *Deliverables:*
  - Code: `pyproject.toml` (`apprise>=1.9,<3` in `dependencies`, `notify = []`, the comment cites `TR-D23`); `src/dq_design/notify.py` (docstrings and comments cite `TR-D23`; the import stays lazy)
  - Unit tests: `tests/test_checks.py` (`tr_d23_*`: `apprise` is in `dependencies`, the `notify` extra exists and is empty, `notify.py` is the only module that imports `apprise`; the `tr_d20_*` tests that call it optional are replaced)
  - Manual: `docs/conventions.md` and `src/dq_design/skill/references/conventions.md` (the `notify` section no longer says to install the extra), `README.md`
  - Docs: `CLAUDE.md` ("One runtime dependency" names both); `CHANGELOG.md` one entry for `P-C109`
- *Done when:*
  - a plain `pip install` of the package gives a working `notify`, with no extra named
  - `pip install dq-design[notify]` still installs
  - no text says Apprise is optional or that the extra is needed; `python -m dq_design build --strict` and the tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `pyproject.toml` (`apprise` in `dependencies`, `notify = []`); `src/dq_design/notify.py`;
  `tests/test_checks.py` (`test_tr_d23_*`) passes

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `TR-D2` | none | no code: `pyproject.toml` already says 3.11 |
| `TR-D3` | `TR-I1` | none |
| `TR-D4` | none | no code: how releases are published |
| `TR-D5` | `TR-I4`, `TR-I5`, `TR-I9` | none |
| `TR-D6` | `TR-I4` | none |
| `TR-D8` | `TR-I3` | none |
| `TR-D9` | `TR-I4` | none |
| `TR-D10` | `TR-I2` | none |
| `TR-D11` | `TR-I1` | none |
| `TR-D12` | `TR-I6` | none |
| `TR-D13` | `TR-I7` | none: the tests import it |
| `TR-D14` | none | no code: no `NOTICE` file is added |
| `TR-D15` | none | no code: the licences already agree |
| `TR-D16` | none | no code: a folder outside the repository is deleted |
| `TR-D17` | `TR-I8` | none |
| `TR-D18` | `TR-I9` | none |
| `TR-D19` | `TR-I10` | none |
| `TR-D20` | `TC-I42` | none: `TR-D23` modifies it and its tests are `tr_d23_*` |
| `TR-D21` | `TR-I11` | `test_every_text_file_has_lf_endings` |
| `TR-D22` | `TR-I12` | `tr_d22_*` |
| `TR-D23` | `TR-I13` | `tr_d23_*` |
