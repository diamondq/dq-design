# Source traceability: implementation

*Subsystem `CS` (source traceability). Design: `design.md`. Implementation item IDs are `CS-I<n>`.*

*Status:* done  (as of 2026-12-06)

## Reading list

The decisions an implementer must read, in order, and nothing else: `CS-D1` to `CS-D6`.

## Seams

- *Needs:* the settings (`MC`) and the ids of the tree (`MI`).
- *Offers:* `scan_source`: the ids cited in code and the functions named after decisions.

## Items

### CS-I1 Language adapters

Summary: CS-I1 Status: done Blocked By: Desc: The source scan reads the configured roots through one adapter per language: Rust, Python, WIT and Java.

- *Covers:* `CS-D1`, `CS-D2`, `CS-D3`
- *Deliverables:*
  - Code: `src/dq_design/languages/base.py`, `src/dq_design/languages/rust.py`, `src/dq_design/languages/python.py`, `src/dq_design/languages/wit.py`, `src/dq_design/languages/java.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `none: docs/conventions.md describes the scan, documented by CX-I2`
- *Done when:*
  - the broken healthly copy gives the same findings as before, and Java `@Test` / `@Disabled` work
- *Depends on items:* `MC-I1`
- *Evidence:* golden run identical (Phase B step 4); `tests/test_checks.py` passes

### CS-I2 Test-name rule

Summary: CS-I2 Status: done Blocked By: Desc: One regex with the groups prefix and number says which decision a test is named after.

- *Covers:* `CS-D4`
- *Deliverables:*
  - Code: `src/dq_design/impl_checks.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `none: in the docstring of config.py`
- *Done when:*
  - a camel-case rule finds `pcD5Starts`, and the default rule behaves as before
- *Depends on items:* `CS-I1`
- *Evidence:* golden run identical (Phase B step 5); `tests/test_checks.py` passes

### CS-I3 Evidence and deliverable paths

Summary: CS-I3 Status: done Blocked By: Desc: Which backticked tokens are paths, and which folders are not checked, are settings.

- *Covers:* `CS-D5`
- *Deliverables:*
  - Code: `src/dq_design/impl_checks.py` (`configure`)
  - Unit tests: `tests/test_checks.py`
  - Manual: `none: in the docstring of config.py`
- *Done when:*
  - `:line` is stripped after every listed extension, and the default list checks what it checked before
- *Depends on items:* `MC-I1`
- *Evidence:* golden run identical (Phase B step 6); `tests/test_checks.py` passes

### CS-I4 Language matrix tests

Summary: CS-I4 Status: done Blocked By: Desc: The same scenarios run end to end for every adapter, false positives included.

- *Covers:* `CS-D6`
- *Deliverables:*
  - Unit tests: `tests/test_checks.py` (`LanguageMatrixTests`)
  - Manual: `none: tests only`
- *Done when:*
  - an adapter that is not in the matrix fails a test
- *Depends on items:* `CS-I1`
- *Evidence:* `LanguageMatrixTests` passes

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `CS-D1` | `CS-I1` | `tests/test_checks.py` |
| `CS-D2` | `CS-I1` | `LanguageMatrixTests` |
| `CS-D3` | `CS-I1` | `LanguageMatrixTests` |
| `CS-D4` | `CS-I2` | `tests/test_checks.py` |
| `CS-D5` | `CS-I3` | `tests/test_checks.py` |
| `CS-D6` | `CS-I4` | `LanguageMatrixTests` |
