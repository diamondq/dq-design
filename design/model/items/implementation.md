# Items and ids: implementation

*Subsystem `MI` (items and ids). Design: `design.md`. Implementation item IDs are `MI-I<n>`.*

*Status:* done  (as of 2026-12-06)

## Reading list

The decisions an implementer must read, in order, and nothing else: `MI-D1` to `MI-D14`, `MC-D3`.

## Seams

- *Needs:* the settings (`MC`).
- *Offers:* the model of a design tree that the checks and the overview read.

## Items

### MI-I1 Read the design tree

Summary: MI-I1 Status: done Blocked By: Desc: The README, the subsystem folders, the items, their ids and their status tags are read into one model.

- *Covers:* `MI-D1`, `MI-D2`, `MI-D3`, `MI-D4`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py`, `src/dq_design/model/impl.py`, `src/dq_design/model/build.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - healthly's docs tree reads to the same overview as with healthly's own script (the golden run)
- *Depends on items:* nothing
- *Evidence:* extracted from healthly in Phase A and checked by the golden run (`TR-I2`); `tests/test_checks.py` passes

### MI-I2 Document the conventions and the README grammar

Summary: MI-I2 Status: done Blocked By: Desc: A project can write a design tree from the documentation alone, without reading healthly or the code.

- *Covers:* `MI-D5`, `MI-D12`
- *Deliverables:*
  - Docs: `docs/conventions.md`, `docs/readme-format.md`, `examples/minimal/design/README.md`
  - Unit tests: `tests/test_checks.py` (`ExampleTests`)
  - Manual: `docs/readme-format.md`
- *Done when:*
  - the example tree checks clean under `--strict`, and its items and diagram are read
- *Depends on items:* `MI-I1`
- *Evidence:* `docs/conventions.md`, `docs/readme-format.md`, `examples/minimal/design/platform/example/implementation.md`; `ExampleTests` passes

### MI-I3 Change items

Summary: MI-I3 Status: done Blocked By: Desc: Change files in the changes folder are read, with their id, status, scope, Spawned and Outcome.

- *Covers:* `MI-D6`, `MI-D7`, `MI-D8`, `MI-D9`, `MI-D10`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py` (`parse_changes`), `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - the fixture's three changes and the example's three changes are read, and a duplicate id or unreadable Summary line is a problem
- *Depends on items:* `MI-I1`, `MC-I1`
- *Evidence:* `examples/minimal/design/changes/C1.md`; `tests/test_checks.py` passes (47 tests)

### MI-I4 Default docs folder design/

Summary: MI-I4 Status: done Blocked By: Desc: Without settings, the design lives in design/, and the Markdown overview and baseline follow the docs folder.

- *Covers:* `MI-D11`
- *Deliverables:*
  - Code: `src/dq_design/config.py`, `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - a project with no settings and no `design/` folder stops with exit 2 and a message naming `[project] docs`
- *Depends on items:* `MC-I1`
- *Evidence:* `CHANGELOG.md` (Unreleased); `tests/test_checks.py` passes

### MI-I5 Name research findings after their item

Summary: MI-I5 Status: done Blocked By: Desc: A done research topic's findings file is `<id>-<slug>.md`, its heading names the id, and the tool checks the file exists and agrees.

- *Covers:* `MI-D13`, `MI-D14`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/model/docs.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - every findings file is named and headed after its topic and `check --strict` is clean, and a missing or misnamed file is reported
- *Depends on items:* `MI-I1`, `MI-I3`
- *Evidence:* the 40 files renamed and reheaded (`design/model/items/research/MI-R1-beads.md`); `CHANGELOG.md` (Unreleased); `tests/test_checks.py` passes

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `MI-D1` | `MI-I1` | `tests/test_checks.py` |
| `MI-D2` | `MI-I1` | `tests/test_checks.py` |
| `MI-D3` | `MI-I1` | `tests/test_checks.py` |
| `MI-D4` | `MI-I1` | `tests/test_checks.py` |
| `MI-D5` | `MI-I2` | `ExampleTests` |
| `MI-D6` | `MI-I3` | `tests/test_checks.py` |
| `MI-D7` | `MI-I3` | `tests/test_checks.py` |
| `MI-D8` | `MI-I3` | `tests/test_checks.py` |
| `MI-D9` | `MI-I3` | `tests/test_checks.py` |
| `MI-D10` | `MI-I3` | `tests/test_checks.py` |
| `MI-D11` | `MI-I4` | `tests/test_checks.py` |
| `MI-D12` | `MI-I2` | `ConfigTests` |
| `MI-D13` | `MI-I5` | `tests/test_checks.py` |
| `MI-D14` | `MI-I5` | `tests/test_checks.py` |
