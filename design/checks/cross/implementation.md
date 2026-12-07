# Cross-file checks: implementation

*Subsystem `CX` (cross-file checks). Design: `design.md`. Implementation item IDs are `CX-I<n>`.*

*Status:* done  (as of 2026-12-06)

## Reading list

The decisions an implementer must read, in order, and nothing else: `CX-D1` to `CX-D9`, `MC-D3`, `MI-D6`, `MI-D7`,
`MI-D9`, `MI-D10`, `MI-D15`, `MI-D16`.

## Seams

- *Needs:* the model of the tree (`MI`) and the settings (`MC`).
- *Offers:* `run(ctx)`: the list of findings, each a kind and a message.

## Items

### CX-I1 Switchable finding kinds

Summary: CX-I1 Status: done Blocked By: Desc: Every finding kind is known to the configuration and can be turned off alone or with its group.

- *Covers:* `CX-D1`, `CX-D2`, `CX-D8`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (`CHECK_GROUPS`, `OTHER_KINDS`), `src/dq_design/checks/cross.py`
  - Unit tests: `tests/test_checks.py` (`ConfigTests`)
  - Manual: `none: the kinds and switches are in docs/conventions.md, documented by CX-I2`
- *Done when:*
  - a test fails when a kind is emitted that the configuration does not know
- *Depends on items:* `MC-I1`
- *Evidence:* `ConfigTests` passes

### CX-I2 Policy features as settings

Summary: CX-I2 Status: done Blocked By: Desc: The approval guard's bypass variable and the manual checks' folder, keyword and stub marker are settings.

- *Covers:* `CX-D3`, `CX-D4`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py` (`approval_guard`), `src/dq_design/checks/source.py` (`manual_checks`)
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - healthly's behaviour is reproduced with healthly's values in a config file
- *Depends on items:* `CX-I1`, `MC-I2`
- *Evidence:* golden run identical (Phase B step 8); `tests/test_checks.py` passes

### CX-I3 Change checks

Summary: CX-I3 Status: done Blocked By: Desc: The change-* kinds, change ids in dangling-ref and id-gap, and the changes switch.

- *Covers:* `CX-D5`, `CX-D6`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - each change kind has a case that fires and a quiet case, and the switch turns the group off
- *Depends on items:* `CX-I1`, `MI-I3`
- *Evidence:* `tests/test_checks.py` passes (47 tests)

### CX-I4 A finding names its fix

Summary: CX-I4 Status: done Blocked By: Desc: A finding about a name, a folder or a field says what to do (the `git mv`, the heading, the field), not only what is wrong.

- *Covers:* `CX-D9`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (`change_layout`, the research findings-file checks)
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - an old flat change file and an old slug-only findings file each produce a message that names the `git mv`, the
    heading or the tag to change
- *Depends on items:* `MI-I5`, `MI-I7`
- *Evidence:* `change-file-name`, `change-created`, `change-source`, `research-file-missing` and `research-file-name`
  name the repair in `src/dq_design/checks/cross.py`; `CHANGELOG.md` (Unreleased); `tests/test_checks.py` passes
  (61 tests).

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `CX-D1` | `CX-I1` | `ConfigTests` |
| `CX-D2` | `CX-I1` | `ConfigTests` |
| `CX-D3` | `CX-I2` | `tests/test_checks.py` |
| `CX-D4` | `CX-I2` | `tests/test_checks.py` |
| `CX-D5` | `CX-I3` | `tests/test_checks.py` |
| `CX-D6` | `CX-I3` | `ConfigTests` |
| `CX-D7` | none | no code: a constraint on every check; the checker imports nothing that opens a connection |
| `CX-D8` | `CX-I1` | `ConfigTests` |
| `CX-D9` | `CX-I4` | `tests/test_checks.py` |
