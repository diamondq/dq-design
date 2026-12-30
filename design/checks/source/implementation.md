# Source traceability: implementation

*Subsystem `CS` (source traceability). Design: `design.md`. Implementation item IDs are `CS-I<n>`.*

*Status:* done  (as of 2026-12-30)

## Seams

- *Needs:* the settings (`MC`) and the ids of the tree (`MI`).
- *Offers:* `scan_source`: the ids cited in code and the functions named after decisions.

## Items

### CS-I1 Language adapters

Summary: CS-I1 Status: done Blocked By: Desc: The source scan reads the configured roots through one adapter per language: Rust, Python, WIT and Java.

- *Covers:* `CS-D1`, `CS-D2`, `CS-D7`
- *Deliverables:*
  - Code: `src/dq_design/languages/base.py`, `src/dq_design/languages/rust.py`, `src/dq_design/languages/python.py`, `src/dq_design/languages/wit.py`, `src/dq_design/languages/java.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `none: docs/conventions.md describes the scan, documented by CX-I2`
- *Done when:*
  - the broken healthly copy gives the same findings as before, and Java `@Test` / `@Disabled` work
- *Implementation Item Dependencies:* `MC-I1`
- *Evidence:* golden run identical (Phase B step 4); `tests/test_checks.py` passes

### CS-I2 Test-name rule

Summary: CS-I2 Status: done Blocked By: Desc: One regex with the groups prefix and number says which decision a test is named after.

- *Covers:* `CS-D8`
- *Deliverables:*
  - Code: `src/dq_design/checks/source.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `none: in the docstring of config.py`
- *Done when:*
  - a camel-case rule finds `pcD5Starts`, and the default rule behaves as before
- *Implementation Item Dependencies:* `CS-I1`
- *Evidence:* golden run identical (Phase B step 5); `tests/test_checks.py` passes

### CS-I3 Evidence and deliverable paths

Summary: CS-I3 Status: done Blocked By: Desc: Which backticked tokens are paths, and which folders are not checked, are settings.

- *Covers:* `CS-D5`
- *Deliverables:*
  - Code: `src/dq_design/grammar.py` (`Grammar`)
  - Unit tests: `tests/test_checks.py`
  - Manual: `none: in the docstring of config.py`
- *Done when:*
  - `:line` is stripped after every listed extension, and the default list checks what it checked before
- *Implementation Item Dependencies:* `MC-I1`
- *Evidence:* golden run identical (Phase B step 6); `tests/test_checks.py` passes

### CS-I4 Language matrix tests

Summary: CS-I4 Status: done Blocked By: Desc: The same scenarios run end to end for every adapter, false positives included.

- *Covers:* `CS-D6`
- *Deliverables:*
  - Unit tests: `tests/test_checks.py` (`LanguageMatrixTests`)
  - Manual: `none: tests only`
- *Done when:*
  - an adapter that is not in the matrix fails a test
- *Implementation Item Dependencies:* `CS-I1`
- *Evidence:* `LanguageMatrixTests` passes

### CS-I5 Python tests told by name

Summary: CS-I5 Status: done Blocked By: Desc: A Python def is a test only when its name matches [source] python_tests (default test_*), and the default test-name rule allows a leading test_.

- *Covers:* `CS-D7`, `CS-D8`
- *Deliverables:*
  - Code: `src/dq_design/languages/python.py`, `src/dq_design/config.py`, `src/dq_design/grammar.py` (`Grammar`),
    `src/dq_design/checks/source.py` (`scan_source`), `src/dq_design/checks/cross.py`
    `run`)
  - Unit tests: `tests/test_checks.py` (`test_python_comments_hold_no_function_and_a_test_is_told_by_its_name`,
    `test_a_coverage_prefix_finds_a_python_test_named_test_prefix`, `LanguageMatrixTests`)
  - Manual: `none: in the docstring of config.py and CHANGELOG.md (Unreleased)`
- *Done when:*
  - a Python `def helper` is no test, `test_px_d1_a` is a test named after `example-PX-D1`, a Coverage `px_d1_*` finds it, and
    `python_tests` changes which names count
- *Implementation Item Dependencies:* `CS-I1`, `CS-I2`
- *Evidence:* `tests/test_checks.py` passes; healthly has no Python function named after a decision

### CS-I6 Resilient repo_files fallback on git failure

Summary: CS-I6 Status: done Blocked By: Desc: Distinguish failed git ls-files from an empty repo in repo_files() and fall back to filesystem walk instead of emitting bogus missing-path findings.

- *Covers:* `CS-D9`
- *Deliverables:*
  - Code: `src/dq_design/checks/source.py`, `src/dq_design/checks/cross.py`
  - Unit tests: `tests/test_checks.py` (`cs_d9_*`)
  - Manual: `none: internal path-listing fallback for CS-D5`
- *Done when:*
  - `repo_files()` falls back to walking the repository filesystem (skipping `.git` and `[source] skip_dirs`) when `git ls-files` fails rather than returning an empty set, and unit tests pass
- *Implementation Item Dependencies:* `CS-I3`, `TC-I10`
- *Evidence:* `repo_files` in `src/dq_design/checks/source.py` and `src/dq_design/checks/cross.py`; `CHANGELOG.md` updated; `tests/test_checks.py` (`test_cs_d9_repo_files_falls_back_to_os_walk_on_git_failure`) passes

### CS-I7 The source scan reads another project's ids

Summary: CS-I7 Status: done Blocked By: Desc: The scan reads <project>-<id> in comments and test names, checks it against the project's checkout, and reports a bare unknown prefix.

- *Covers:* `CS-D10`
- *Deliverables:*
  - Code: `src/dq_design/checks/source.py`
  - Unit tests: `tests/test_checks.py` (`cs_d10_*`)
  - Manual: `none: docs/conventions.md is updated by CX-I13`
- *Done when:*
  - in a comment of every language adapter, `healthly-PS-D21` is read and checked, a bare `healthly-PS-D21` is reported as `id-unknown-prefix`, and an id of the project's own is unchanged
  - this repository's source and tests check clean
- *Implementation Item Dependencies:* `CX-I13`
- *Evidence:* `src/dq_design/checks/source.py` (`scan_source` keeps the files), `src/dq_design/checks/cross.py` (the source files go through `check_lines`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cs_d10_*`) passes

### CS-I9 Annotations that span lines

Summary: CS-I9 Status: done Blocked By: Desc: The Java and Rust adapters read the annotations of a method as one block, so a test under a multi-line annotation is found.

- *Covers:* `CS-D11`
- *Deliverables:*
  - Code: `src/dq_design/languages/java.py`, `src/dq_design/languages/rust.py`
  - Unit tests: `tests/test_checks.py` (`cs_d11_*`)
  - Manual: `none: no manual page describes how the adapters read annotations`
- *Done when:*
  - a `@ParameterizedTest` above a two-line `@CsvSource` is a test, and a `@Test` above a `@Timeout` that spans lines is a test
  - a bare `@Disabled` above a multi-line annotation is `test-ignored`, and one with a reason is not
  - a string value that holds `@Test` is not a test
  - a Rust `#[test_case(...)]` that spans lines above a `fn` is a test, and a bare `#[ignore]` in such a block is `test-ignored`
  - `CHANGELOG.md` has an entry, and this repository's source and tests check clean
- *Implementation Item Dependencies:* `CS-I1`
- *Evidence:* `src/dq_design/languages/base.py` (`annotation_block`), `java.py`, `rust.py`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cs_d11_*`) passes

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `CS-D1` | `CS-I1` | `tests/test_checks.py` |
| `CS-D2` | `CS-I1` | `LanguageMatrixTests` |
| `CS-D5` | `CS-I3` | `tests/test_checks.py` |
| `CS-D6` | `CS-I4` | `LanguageMatrixTests` |
| `CS-D7` | `CS-I1`, `CS-I5` | `LanguageMatrixTests`, `test_python_comments_hold_no_function_and_a_test_is_told_by_its_name` |
| `CS-D8` | `CS-I2`, `CS-I5` | `test_a_coverage_prefix_finds_a_python_test_named_test_prefix` |
| `CS-D9` | `CS-I6` | `cs_d9_*` |
| `CS-D10` | `CS-I7` | `cs_d10_*` |
| `CS-D11` | `CS-I9` | `cs_d11_*` |
