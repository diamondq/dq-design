# Ratchet: implementation

*Subsystem `CR` (ratchet). Design: `design.md`. Implementation item IDs are `CR-I<n>`.*

*Status:* done  (as of 2026-12-10)

## Reading list

The decisions an implementer must read, in order, and nothing else: `CR-D1` to `CR-D5`.

## Seams

- *Needs:* the findings (`CX`, `CS`).
- *Offers:* the split of findings into new, known and fixed, and the baseline file.

## Items

### CR-I1 The baseline and --strict

Summary: CR-I1 Status: done Blocked By: Desc: Findings already in the baseline are allowed, new ones and stale entries fail --strict, and the file only shrinks.

- *Covers:* `CR-D1`
- *Deliverables:*
  - Code: `src/dq_design/checks/baseline.py` (`partition`)
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - healthly's baseline behaves as with healthly's own script (the golden run)
- *Depends on items:* `MI-I1`
- *Evidence:* extracted in Phase A; `tests/test_checks.py` passes

### CR-I2 Baseline format 2

Summary: CR-I2 Status: done Blocked By: Desc: A baseline entry is the kind plus the subjects of the message, with a format line, and format 1 is still read.

- *Covers:* `CR-D2`, `CR-D3`, `CR-D4`
- *Deliverables:*
  - Code: `src/dq_design/checks/baseline.py` (`subjects`, `fingerprint`)
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
  - Release note: `CHANGELOG.md`
- *Done when:*
  - every finding of every test case names a subject, and a format-1 file is upgraded by `baseline update`
- *Depends on items:* `CR-I1`
- *Evidence:* `tests/test_checks.py` passes; golden run unchanged (Phase B step 2)

### CR-I3 Baseline-growth notice

Summary: CR-I3 Status: done Blocked By: Desc: check and build list the baseline lines a commit adds, compared with git HEAD, without changing findings or the exit status.

- *Covers:* `CR-D5`
- *Deliverables:*
  - Code: `src/dq_design/checks/baseline.py` (the comparison with `HEAD`, using `git.py`), `src/dq_design/cli.py` (printing before the `Next:` line)
  - Unit tests: `tests/test_checks.py` (`cr_d5_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - every case of `CR-D5` (2) to (4) has a test: a grown baseline lists the added lines, an unchanged or shrunk one prints nothing, and so do a directory outside git, a repository with no `HEAD` and a baseline new in the repository; the findings, the JSON and the exit status are the same with and without the notice; `CHANGELOG.md` notes it
- *Depends on items:* `CR-I2`
- *Evidence:* `tests/test_checks.py` (`test_cr_d5_*`) passes

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `CR-D1` | `CR-I1` | `tests/test_checks.py` |
| `CR-D2` | `CR-I2` | `tests/test_checks.py` |
| `CR-D3` | `CR-I2` | `tests/test_checks.py` |
| `CR-D4` | `CR-I2` | `tests/test_checks.py` |
| `CR-D5` | `CR-I3` | `test_cr_d5_*` |
