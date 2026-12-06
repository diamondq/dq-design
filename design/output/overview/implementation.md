# Overview: implementation

*Subsystem `OV` (overview). Design: `design.md`. Implementation item IDs are `OV-I<n>`.*

*Status:* done  (as of 2026-12-06)

## Reading list

The decisions an implementer must read, in order, and nothing else: `OV-D1` to `OV-D8`, `OV-D10`, `MI-D7`.

## Seams

- *Needs:* the model (`MI`), the findings (`CX`) and their split (`CR`).
- *Offers:* the HTML page, `STATUS.md` and the JSON.

## Items

### OV-I1 Renderers and project name

Summary: OV-I1 Status: done Blocked By: Desc: HTML, Markdown and JSON are rendered from one model, titled with the project's name.

- *Covers:* `OV-D1`, `OV-D3`
- *Deliverables:*
  - Code: `src/dq_design/build_overview.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - healthly's overview is identical to the one of healthly's own script (the golden run)
- *Depends on items:* `MI-I1`
- *Evidence:* golden run identical (Phase A step 4, Phase B step 1)

### OV-I2 JSON format number

Summary: OV-I2 Status: done Blocked By: Desc: The JSON output starts with "format": 1.

- *Covers:* `OV-D2`
- *Deliverables:*
  - Code: `src/dq_design/build_overview.py` (`render_json`)
  - Unit tests: `tests/test_checks.py`
  - Manual: `none: CHANGELOG.md (0.2.0)`
- *Done when:*
  - the JSON's first key is the format
- *Depends on items:* `OV-I1`
- *Evidence:* released in 0.2.0; `tests/test_checks.py` passes

### OV-I3 Changes in the overview

Summary: OV-I3 Status: done Blocked By: Desc: The Changes columns come first, roll up with total (own), and the open, accepted and deferred changes are listed.

- *Covers:* `OV-D4`, `OV-D5`, `OV-D6`
- *Deliverables:*
  - Code: `src/dq_design/build_overview.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - the fixture's changes are counted in their scope's row and every row above it, in HTML, Markdown and JSON
- *Depends on items:* `OV-I1`, `MI-I3`
- *Evidence:* `tests/test_checks.py` passes (47 tests)

### OV-I4 A page that fits the window

Summary: OV-I4 Status: done Blocked By: Desc: The HTML page uses the full width, and its column headers shrink to letters when the table is still too wide.

- *Covers:* `OV-D7`
- *Deliverables:*
  - Code: `src/dq_design/build_overview.py` (`render_html`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - healthly's overview fits a laptop window without horizontal scrolling
- *Depends on items:* `OV-I3`
- *Evidence:* commits `64ba74a`, `ae6916a`

### OV-I5 Links open in a new tab

Summary: OV-I5 Status: done Blocked By: Desc: Links from the HTML overview to design, implementation and change files open in a new tab.

- *Covers:* `OV-D8`
- *Deliverables:*
  - Code: `src/dq_design/build_overview.py` (`link`, `render_html`)
  - Unit tests: `tests/test_checks.py` (`test_links_to_other_files_open_in_a_new_tab`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - every link to a file in the fixture's overview has `target="_blank"`, and no in-page toggle has
- *Depends on items:* `OV-I3`
- *Evidence:* `tests/test_checks.py` passes

### OV-I6 Ids link to their definition

Summary: OV-I6 Status: done Blocked By: Desc: Every defined id on the HTML page links to its definition, in an HTML copy of its file written next to the page.

- *Covers:* `OV-D10`
- *Deliverables:*
  - Code: `src/dq_design/build_overview.py` (`build`, `copy_html`, `write_copies`, `ids_html`, `link`, `render_html`,
    `rank_table_html`)
  - Unit tests: `tests/test_checks.py` (`test_ids_link_to_their_definition_in_an_html_copy`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - every link of the fixture's overview to a file opens a copy holding the file's text unchanged, and every id
    link's anchor is on the line that defines the id
- *Depends on items:* `OV-I5`
- *Evidence:* `tests/test_checks.py` passes. First built with text fragments (commit `ae1bc18`), which `OV-D10` replaced:
  Chromium ignores them in a plain-text file (checked in Orca's browser).

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `OV-D1` | `OV-I1` | `tests/test_checks.py` |
| `OV-D2` | `OV-I2` | `tests/test_checks.py` |
| `OV-D3` | `OV-I1` | `tests/test_checks.py` |
| `OV-D4` | `OV-I3` | `tests/test_checks.py` |
| `OV-D5` | `OV-I3` | `tests/test_checks.py` |
| `OV-D6` | `OV-I3` | `tests/test_checks.py` |
| `OV-D7` | `OV-I4` | none: checked by eye |
| `OV-D8` | `OV-I5` | `test_links_to_other_files_open_in_a_new_tab` |
| `OV-D10` | `OV-I6` | `test_ids_link_to_their_definition_in_an_html_copy` |
