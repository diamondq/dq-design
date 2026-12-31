# Overview: implementation

*Subsystem `OV` (overview). Design: `design.md`. Implementation item IDs are `OV-I<n>`.*

*Status:* done  (as of 2026-12-30)

## Seams

- *Needs:* the model (`MI`), the findings (`CX`) and their split (`CR`).
- *Offers:* the HTML page, `STATUS.md` and the JSON.

## Items

### OV-I1 Renderers and project name

Summary: OV-I1 Status: done Blocked By: Desc: HTML, Markdown and JSON are rendered from one model, titled with the project's name.

- *Covers:* `OV-D1`, `OV-D3`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py`, `src/dq_design/output/markdown.py`, `src/dq_design/output/json.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - healthly's overview is identical to the one of healthly's own script (the golden run)
- *Implementation Item Dependencies:* `MI-I1`
- *Evidence:* golden run identical (Phase A step 4, Phase B step 1)

### OV-I2 JSON format number

Summary: OV-I2 Status: done Blocked By: Desc: The JSON output starts with "format": 1.

- *Covers:* `OV-D2`
- *Deliverables:*
  - Code: `src/dq_design/output/json.py` (`render_json`)
  - Unit tests: `tests/test_checks.py`
  - Manual: `none: CHANGELOG.md (0.2.0)`
- *Done when:*
  - the JSON's first key is the format
- *Implementation Item Dependencies:* `OV-I1`
- *Evidence:* released in 0.2.0; `tests/test_checks.py` passes

### OV-I3 Changes in the overview

Summary: OV-I3 Status: done Blocked By: Desc: The Changes columns come first, roll up with total (own), and the open, accepted and deferred changes are listed.

- *Covers:* `OV-D4`
- *Deliverables:*
  - Code: `src/dq_design/model/build.py`, `src/dq_design/output/html.py`, `src/dq_design/output/markdown.py`, `src/dq_design/output/json.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - the fixture's changes are counted in their scope's row and every row above it, in HTML, Markdown and JSON
- *Implementation Item Dependencies:* `OV-I1`, `MI-I3`
- *Evidence:* `tests/test_checks.py` passes (47 tests). It also listed the deferred changes, which `OV-D14` replaced
  (`OV-I10`).

### OV-I4 A page that fits the window

Summary: OV-I4 Status: done Blocked By: Desc: The HTML page uses the full width, and its column headers shrink to letters when the table is still too wide.

- *Covers:* `OV-D7`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (`render_html`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - healthly's overview fits a laptop window without horizontal scrolling
- *Implementation Item Dependencies:* `OV-I3`
- *Evidence:* commits `64ba74a`, `ae6916a`

### OV-I5 Links open in a new tab

Summary: OV-I5 Status: done Blocked By: Desc: Links from the HTML overview to design, implementation and change files open in a new tab.

- *Covers:* `OV-D8`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (`link`, `render_html`)
  - Unit tests: `tests/test_checks.py` (`test_links_to_other_files_open_in_a_new_tab`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - every link to a file in the fixture's overview has `target="_blank"`, and no in-page toggle has
- *Implementation Item Dependencies:* `OV-I3`
- *Evidence:* `tests/test_checks.py` passes

### OV-I6 Ids link to their definition

Summary: OV-I6 Status: done Blocked By: Desc: Every defined id on the HTML page links to its definition in the copy of its file.

- *Covers:* `OV-D11`
- *Deliverables:*
  - Code: `src/dq_design/model/build.py` (`build`), `src/dq_design/output/html.py` (`copy_href`, `ids_html`, `link`, `render_html`, `rank_table_html`)
  - Unit tests: `tests/test_checks.py` (`test_ids_link_to_their_definition_in_a_rendered_copy`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - every link of the fixture's overview to a file opens its copy, and every id link's anchor is on the element that
    defines the id
- *Implementation Item Dependencies:* `OV-I5`
- *Evidence:* `tests/test_checks.py` passes. First built with text fragments (commit `ae1bc18`), which a plain-text
  copy replaced (commit `bc9b938`, Chromium ignores text fragments in a plain-text file), which the rendered copies of
  `OV-I7` replaced.

### OV-I7 Rendered copies of the docs

Summary: OV-I7 Status: done Blocked By: Desc: build renders every Markdown file of the docs folder to HTML next to the page, with an anchor on each id's definition.

- *Covers:* `OV-D11`
- *Deliverables:*
  - Code: `src/dq_design/output/copies.py` (`render`, `write_copies`), `src/dq_design/output/html.py` (`write_copies`),
    `src/dq_design/grammar.py` (`Grammar`)
  - Unit tests: `tests/test_checks.py` (`test_copy_renders_the_docs_markdown`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - a copy renders tables, lists nested by two spaces and `<placeholder>` text, has the anchors on the definitions,
    and rewrites its links
- *Implementation Item Dependencies:* `OV-I6`, `TR-I7`
- *Evidence:* `tests/test_checks.py` passes; dq-design's own copies checked in Orca's browser (`#OV-I5` and `#TR-Q4`
  scroll to and highlight their heading and list item)

### OV-I8 Copies rewritten only when stale

Summary: OV-I8 Status: done Blocked By: Desc: A build rewrites only the copies whose source or renderer changed, and removes those whose source is gone.

- *Covers:* `OV-D12`
- *Deliverables:*
  - Code: `src/dq_design/output/copies.py` (`stamp_base`, `write_copies`)
  - Unit tests: `tests/test_checks.py` (`test_copies_are_rewritten_only_when_stale`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - a second build of an unchanged tree writes no copy, a changed source rewrites only its copy, a removed one loses it
- *Implementation Item Dependencies:* `OV-I7`
- *Evidence:* `tests/test_checks.py` passes; healthly's 110 copies: 110 written on the first build, 0 on the second

### OV-I9 No "Defined at" column in the HTML blocker rankings

Summary: OV-I9 Status: done Blocked By: Desc: The HTML page's blocker rankings drop the Defined at column; STATUS.md and the JSON keep it.

- *Covers:* `OV-D13`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (`rank_table_html`)
  - Unit tests: `tests/test_checks.py` (`test_blocker_table_has_no_defined_at_column_in_html`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - the fixture's HTML page has a blocker ranking without "Defined at", and its `STATUS.md` still has the column
- *Implementation Item Dependencies:* `OV-I6`
- *Evidence:* `tests/test_checks.py` passes

### OV-I10 Deferred items on pages of their own

Summary: OV-I10 Status: done Blocked By: Desc: Deferred changes, questions, research and decisions are listed on four pages of their own, linked from the later columns, and no longer below the table.

- *Covers:* `OV-D14`, `OV-D15`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py` (`classify_items`), `src/dq_design/model/build.py` (`build`),
    `src/dq_design/output/html.py` (`cell`, `render_html`, `render_deferred`), `src/dq_design/output/markdown.py` (`render_markdown`)
  - Unit tests: `tests/test_checks.py` (`test_deferred_items_are_on_pages_of_their_own`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - the fixture with a deferred change, question, research topic and decision writes the four pages with their
    entries and anchors, the overview's later headers and counts link to them, and neither page's Changes list nor
    `STATUS.md` lists the deferred change
- *Implementation Item Dependencies:* `OV-I3`, `OV-I6`
- *Evidence:* `tests/test_checks.py` passes (55 tests); dq-design's own build lists `P-C6` under Project and `P-C10`
  under `CS` on the changes page, and the `CS` row's later count opens `P-C10`'s entry

### OV-I11 Open detail rows survive the refresh

Summary: OV-I11 Status: done Blocked By: Desc: The HTML page remembers its open detail rows in the tab's sessionStorage and reopens them after each refresh.

- *Covers:*
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (`render_html`)
  - Unit tests: `tests/test_checks.py` (`test_open_detail_rows_survive_the_refresh`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - the fixture's page has hidden detail rows and a script that saves the open ones to `sessionStorage` on each
    toggle and reopens them on load
- *Implementation Item Dependencies:* `OV-I4`
- *Evidence:* `tests/test_checks.py` passes. It covered `OV-D16`, which `OV-D19` replaced; `OV-I14` implements the
  replacement.

### OV-I12 Wrapped items show their first sentence

Summary: OV-I12 Status: done Blocked By: Desc: Waiting and deferred items show the whole first sentence of their bullet, not just its first line.

- *Covers:* `OV-D17`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py` (`classify_items`, `item_text`, `first_sentence`)
  - Unit tests: `tests/test_checks.py` (`test_first_sentence`, `test_wrapped_items_show_their_first_sentence`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - a wrapped open question and a wrapped deferred question of the fixture show their whole first sentence and
    nothing after it, in `STATUS.md`, the overview and the deferred page, and a nested list item is left out
- *Implementation Item Dependencies:* `OV-I10`
- *Evidence:* `tests/test_checks.py` passes

### OV-I13 Nothing from git in STATUS.md

Summary: OV-I13 Status: done Blocked By: Desc: STATUS.md drops the Last change and Oldest waiting columns, so one generated before a commit checks clean after it.

- *Covers:* `OV-D18`
- *Deliverables:*
  - Code: `src/dq_design/output/markdown.py` (`md_row`, `render_markdown`), `src/dq_design/cli.py` (`main`)
  - Unit tests: `tests/test_checks.py` (`test_status_md_generated_before_a_commit_is_current_after_it`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - in a fixture with nothing committed, `STATUS.md` is generated, committed with the docs, and `check --strict` finds
    no `status-stale`
- *Implementation Item Dependencies:* `OV-I1`
- *Evidence:* `tests/test_checks.py` passes

### OV-I14 The overview works without scripts

Summary: OV-I14 Status: done Blocked By: Desc: Detail rows open with CSS alone, the pages refresh by script, and without scripts the headers shorten on a narrow window and links to the deferred pages show as plain text.

- *Covers:* `OV-D19`, `OV-D20`, `OV-D21`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (`CSS`, `cell`, `render_html`, `render_deferred`)
  - Unit tests: `tests/test_checks.py` (`test_open_detail_rows_survive_the_refresh`, `test_page_works_without_scripts`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - the fixture's counts are labels for hidden checkboxes in their detail rows, shown by a `:has()` rule, with no
    `href="#"` and no `<meta http-equiv=refresh>` on any page
  - the script saves the checked boxes to `sessionStorage` on each toggle and before its 15-second reload, and checks
    them again on load
  - a `scripting: none` rule shortens the headers below 1000 pixels and makes every link to a deferred page plain text
- *Implementation Item Dependencies:* `OV-I10`, `OV-I11`
- *Evidence:* `tests/test_checks.py` passes (60 tests). In Chrome on 2026-12-06, dq-design's own page opened a row
  and kept it open across the reload. In a frame sandboxed without scripts, a row opened by its label, the headers
  showed their first letters at 420 pixels wide, and the deferred-page links could not be clicked.

### OV-I15 Link defined ids in rendered copies

Summary: OV-I15 Status: done Blocked By: Desc: Every defined id in a rendered HTML copy of a docs Markdown file links to its definition, and the staleness stamp tracks defined-id targets.

- *Covers:* `OV-D22`
- *Deliverables:*
  - Code: `src/dq_design/output/copies.py` (`render`, `stamp_base`, `write_copies`), `src/dq_design/output/html.py` (`write_copies`)
  - Unit tests: `tests/test_checks.py` (`test_copy_links_defined_ids`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - a rendered copy turns defined decision, question, research, implementation item and change ids in prose and inline
    code into relative links to their definitions (and `#<id>` for same-file targets), leaves undefined ids, code
    blocks, existing links and an id's own definition unlinked, and refreshes copies when the defined-id map changes
- *Implementation Item Dependencies:* `OV-I7`, `OV-I8`
- *Evidence:* `tests/test_checks.py` passes (61 tests).

### OV-I16 Link a docs path, not an id inside it

Summary: OV-I16 Status: done Blocked By: Desc: A relative path of a docs Markdown file, such as `research/MI-R1-beads.md`, links to its copy, and an id that is only part of that file name stays text.

- *Covers:* `OV-D22`, `OV-D23`
- *Deliverables:*
  - Code: `src/dq_design/grammar.py` (`id_link_re`), `src/dq_design/output/copies.py` (`_split_paths`, `_link_paths`)
  - Unit tests: `tests/test_checks.py` (`test_copy_links_defined_ids`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - the findings path after a `done:` tag renders as a link to its copy, while the id at the start of that file name
    stays text and a path naming no docs file stays text
- *Implementation Item Dependencies:* `OV-I15`
- *Evidence:* `tests/test_checks.py` passes (61 tests).

### OV-I17 A generated index of the change files

Summary: OV-I17 Status: done Blocked By: Desc: `build --markdown` writes `design/changes.md`, and a missing or stale index is reported.

- *Covers:* `OV-D24`
- *Deliverables:*
  - Code: `src/dq_design/output/markdown.py` (`render_changes_index`), `src/dq_design/cli.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - `build --markdown` writes the one page, the changes grouped by year then status with the id linking to its file, and a missing or stale one is `changes-stale`
- *Implementation Item Dependencies:* `MI-I6`
- *Evidence:* `design/changes.md` is generated by `build --markdown` (`src/dq_design/output/markdown.py`); a stale or
  missing one is `changes-stale`, with a case in `tests/test_checks.py`; `CHANGELOG.md` (Unreleased);
  `tests/test_checks.py` passes (61 tests).

### OV-I18 Prefix the top row with the project key

Summary: OV-I18 Status: done Blocked By: Desc: The root row in the HTML overview and `STATUS.md` is labelled `<project_prefix>: All of <name>`.

- *Covers:* `OV-D25`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (`render_html`), `src/dq_design/output/markdown.py` (`render_markdown`)
  - Unit tests: `tests/test_checks.py` (`test_ov_d25_root_row_has_project_prefix`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - both `design-overview.html` and `STATUS.md` label the top row `<project_prefix>: All of <name>` (e.g. `P: All of dq-design`)
- *Implementation Item Dependencies:* `OV-I1`
- *Evidence:* `tests/test_checks.py` (`test_ov_d25_root_row_has_project_prefix`); `CHANGELOG.md` (Unreleased)

### OV-I19 Dedicated direct-change sub-rows and out-dented rollup totals

Summary: OV-I19 Status: done Blocked By: Desc: Rollup rows show only totals (out-dented in HTML), and direct project-/layer-scoped changes appear on their own indented sub-rows.

- *Covers:* `OV-D26`, `OV-D28`
- *Deliverables:*
  - Code: `src/dq_design/output/__init__.py`, `src/dq_design/output/html.py` (`CSS`, `cell`, `row`, `render_html`), `src/dq_design/output/markdown.py` (`md_nums`, `md_row`, `render_markdown`)
  - Unit tests: `tests/test_checks.py` (`test_ov_d26_direct_change_subrows_and_outdented_totals`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - rollup rows in HTML and `STATUS.md` show plain totals without `(own)`
  - whenever the project or a layer has changes scoped directly to itself, an indented sub-row beneath it shows those local change counts
  - in HTML, rollup count cells are left-aligned (out-dented) while local row count cells remain centered
- *Implementation Item Dependencies:* `OV-I3`, `OV-I13`
- *Evidence:* `tests/test_checks.py` (`test_ov_d26_direct_change_subrows_and_outdented_totals`); `docs/conventions.md`; `CHANGELOG.md` (Unreleased)

### OV-I20 Interactive change cells across all change columns

Summary: OV-I20 Status: done Blocked By: Desc: Every non-zero change cell in the HTML overview is clickable: local rows expand an inline list, rollup totals link to `changes.md.html`.

- *Covers:* `OV-D27`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (`render_html`)
  - Unit tests: `tests/test_checks.py` (`test_ov_d27_all_change_cells_are_interactive`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - on subsystem rows and direct project-/layer-scoped sub-rows, every non-zero change column (`open`, `accepted`, `done`, `later`, `rejected`) toggles an inline list of its changes
  - on project and layer rollup rows, every non-zero change total (including `later`) links to `changes.md.html` in a new tab, while the `later` column header still links to `design-overview-deferred-changes.html`
- *Implementation Item Dependencies:* `OV-I10`, `OV-I14`, `OV-I17`, `OV-I19`
- *Evidence:* `tests/test_checks.py` (`test_ov_d27_all_change_cells_are_interactive`); `docs/conventions.md`; `CHANGELOG.md` (Unreleased)

### OV-I21 Ready-work query output renderers

Summary: OV-I21 Status: done Blocked By: Desc: Render ready, blocked and waiting queries in one-line text, explain, wave order, subsystem tracks, ids, single-field and JSON formats.

- *Covers:* `OV-D29`
- *Deliverables:*
  - Code: `src/dq_design/output/ready.py`
  - Unit tests: `tests/test_checks.py` (`ov_d29_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - default text output includes the versioned count header and one line per item, `--explain`, `--order`, `--tracks`,
    `--next`, `--ids`, `--field` and `--limit` format each view, and `--json` emits the versioned query JSON shape
- *Implementation Item Dependencies:* `MI-I8`, `OV-I2`
- *Evidence:* `src/dq_design/output/ready.py`, `tests/test_checks.py` (`test_ov_d29_*`), `docs/conventions.md`, `CHANGELOG.md` (Unreleased)

### OV-I22 Combined default ready view and --ai guidance output

Summary: OV-I22 Status: done Blocked By: Desc: Render the combined default ready view (ready, blocked, waiting, and open changes) and the --ai guidance header/summary in text and JSON.

- *Covers:* `OV-D30`
- *Deliverables:*
  - Code: `src/dq_design/model/ready.py`, `src/dq_design/output/ready.py`
  - Unit tests: `tests/test_checks.py` (`ov_d30_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - combined mode renders ready, blocked, waiting, and open changes (id, scope, title) in one compact output and JSON
    object; `--ready` renders ready-only output; `--ai` adds the guidance header and next-step summary in text and under
    the top-level JSON key settled by `OV-Q2`; and unit tests pass
- *Implementation Item Dependencies:* `OV-I21`
- *Evidence:* `src/dq_design/model/ready.py`, `src/dq_design/output/ready.py`, `tests/test_checks.py` (`test_ov_d30_combined_view_open_changes_and_ai_guidance`), `docs/conventions.md`

### OV-I23 Clearer `--ai` guidance with waiting-action breakdown

Summary: OV-I23 Status: done Blocked By: Desc: Update `build_ai_guidance()` so it stops suggesting `--next` when the top item is already named, breaks down waiting counts by action, and gives direct next-step instructions.

- *Covers:* `OV-D31`
- *Deliverables:*
  - Code: `src/dq_design/output/ready.py` (`build_ai_guidance`)
  - Unit tests: `tests/test_checks.py` (`ov_d31_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `build_ai_guidance()` never suggests `dq-design ready --next` when `top_start` is already named, includes non-zero waiting action counts (`approve`, `answer`, `decide`, `review`, `close`), and directs the AI to answer from the current output unless drilling into a specific item or bucket; unit tests pass
- *Implementation Item Dependencies:* `OV-I22`
- *Evidence:* `src/dq_design/output/ready.py` (`build_ai_guidance`), `src/dq_design/model/ready.py` (`waiting_by_action`), `tests/test_checks.py` (`test_ov_d31_ai_guidance_names_top_item_and_waiting_breakdown`), `docs/conventions.md`, `CHANGELOG.md` (Unreleased)

### OV-I24 Bounded combined ready output

Summary: OV-I24 Status: done Blocked By: Desc: Cap the combined `ready` text output with section-aware budgets, `N of M` and `... N more` indicators, a waiting-action breakdown, `--all`, and `total`/`shown`/`truncated` fields in JSON.

- *Covers:* `OV-D32`, `OV-D33`, `OV-D34`
- *Deliverables:*
  - Code: `src/dq_design/model/ready.py`, `src/dq_design/output/ready.py`, `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`ov_d32_*`, `ov_d33_*`, `ov_d34_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - combined text output uses the budgets of `OV-D32` (10 ready, 10 open changes, 3 blocked, 3 waiting), shows
    `N of M` headers, `... N more (dq-design ready --<section>)` lines and the waiting-action breakdown; `--all` renders
    everything and conflicts with `--limit`; `--limit <n>` applies a uniform cap with the same indicators; `--json` is
    uncapped by default and each section carries `total`, `shown` and `truncated`; `CHANGELOG.md` notes the change to
    plain `ready` output; and unit tests pass
- *Implementation Item Dependencies:* `OV-I22`
- *Evidence:* `src/dq_design/model/ready.py`, `src/dq_design/output/ready.py`, `src/dq_design/cli.py`, `tests/test_checks.py` (`test_ov_d32_ov_d33_ov_d34_bounded_combined_output`), `docs/conventions.md`, `CHANGELOG.md` (Unreleased)

### OV-I25 Inline Markdown and no path in the overview's detail rows

Summary: OV-I25 Status: done Blocked By: Desc: The HTML overview renders inline Markdown in the docs' text, and the detail rows of open questions, proposed decisions and research topics drop the path and line number.

- *Covers:* `OV-D35`, `OV-D36`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (`ids_html`, the detail rows of `render_html`)
  - Unit tests: `tests/test_checks.py` (`ov_d35_*`, `ov_d36_*`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - `ids_html` renders emphasis and code spans, keeps raw HTML as escaped text, keeps only the text of a Markdown link, and still links defined ids in text and code spans; a detail row of an open question, proposed decision or research topic shows the id and text and no path and line; `CHANGELOG.md` notes the change to the HTML page; and unit tests pass
- *Implementation Item Dependencies:* `OV-I20`
- *Evidence:* `src/dq_design/output/html.py`, `tests/test_checks.py` (`test_ov_d35_ov_d36_detail_rows_render_inline_markdown_without_path_and_line`), `CHANGELOG.md` (Unreleased)

### OV-I26 Per-subsystem state in ready

Summary: OV-I26 Status: done Blocked By: Desc: The combined ready view, ready --ai and ready --json show percent implemented and open counts per subsystem.

- *Covers:* `OV-D37`
- *Deliverables:*
  - Code: `src/dq_design/model/ready.py`, `src/dq_design/output/ready.py`
  - Unit tests: `tests/test_checks.py` (`ov_d37_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - the text and JSON output carry the figures of `OV-D37` within the budget of `OV-D32`, no JSON key is removed or renamed, the figures equal the `STATUS.md` rollups, `CHANGELOG.md` notes it, and unit tests pass
- *Implementation Item Dependencies:* `OV-I24`
- *Evidence:* `src/dq_design/model/ready.py` (`_subsystem_state`), `src/dq_design/output/ready.py` (`_subsystem_state_lines`, `render_json`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_ov_d37_*`) passes

### OV-I27 Yellow background for accepted changes

Summary: OV-I27 Status: done Blocked By: Desc: A non-zero accepted-change count on a local row of the HTML overview gets the same yellow background as an open change.

- *Covers:* `OV-D38`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (`ATTENTION`, the legend)
  - Unit tests: `tests/test_checks.py` (`ov_d38_*`)
  - Manual: `none: CHANGELOG.md (Unreleased)`
- *Done when:*
  - a non-zero `c_accepted` cell on a local row is highlighted like `c_open`, a zero cell and a rollup row are not, the legend names accepted changes, `CHANGELOG.md` notes the change to the HTML page, and unit tests pass
- *Implementation Item Dependencies:* `OV-I25`
- *Evidence:* `src/dq_design/output/html.py` (`ATTENTION`, the legend), `tests/test_checks.py` (`test_ov_d38_accepted_changes_are_yellow_like_open_ones`), `CHANGELOG.md` (Unreleased); `tests/test_checks.py` passes

### OV-I28 Show goals

Summary: OV-I28 Status: done Blocked By: Desc: Show each goal's progress, next item and what waits on the user in ready, STATUS.md, the HTML overview and a goals index.

- *Covers:* `OV-D39`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py`, `src/dq_design/output/markdown.py`, `src/dq_design/output/json.py`,
    `src/dq_design/output/ready.py`, `src/dq_design/model/ready.py`, `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`ov_d39_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `STATUS.md` and the HTML overview have a goals section, the goals index is written and a stale one reported
  - `ready` shows each goal's progress, next ready item and the questions and proposed decisions holding it up, and
    lists a goal with nothing left as waiting on the user
- *Implementation Item Dependencies:* `MI-I11`
- *Evidence:* `src/dq_design/output/markdown.py` (`render_goals_index`), `src/dq_design/output/html.py`,
  `src/dq_design/model/ready.py` (`goal_summaries`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py`
  (`test_ov_d39_*`) passes

### OV-I29 A copy of CHANGELOG.md, linked from the overview

Summary: OV-I29 Status: done Blocked By: Desc: Render the root CHANGELOG.md with the copies of the docs and link to it from the HTML overview.

- *Covers:* `OV-D40`, `OV-D41`
- *Deliverables:*
  - Code: `src/dq_design/output/copies.py`, `src/dq_design/output/html.py`
  - Unit tests: `tests/test_checks.py` (`ov_d40_*`, `ov_d41_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - with a root `CHANGELOG.md`, `build` writes `CHANGELOG.md.html` with its ids linked, a design doc's link to it opens
    the copy, and the HTML overview links to it under the title
  - without the file there is no copy and no link, and removing the file removes the copy
  - `CHANGELOG.md` notes the change to the HTML output (`TR-D5`), and unit tests pass
- *Implementation Item Dependencies:* `OV-I7`, `OV-I15`, `OV-I16`
- *Evidence:* `src/dq_design/output/copies.py` (`has_changelog`, `write_copies`), `src/dq_design/output/html.py` (`render_html`),
  `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_ov_d40_changelog_copy`, `test_ov_d41_changelog_link`)

### OV-I30 No count for a done goal in the goals index

Summary: OV-I30 Status: done Blocked By: Desc: Leave the Done cell of the goals index empty for a done goal.

- *Covers:* `OV-D42`
- *Deliverables:*
  - Code: `src/dq_design/output/markdown.py` (`render_goals_index`)
  - Unit tests: `tests/test_checks.py` (`ov_d42_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `goals.md` has an empty Done cell for a done goal and the count for every other status
  - `CHANGELOG.md` notes the change to the index (`TR-D5`), and unit tests pass
- *Implementation Item Dependencies:* `OV-I28`
- *Evidence:* `src/dq_design/output/markdown.py` (`render_goals_index`), `docs/conventions.md`, `CHANGELOG.md`;
  `tests/test_checks.py` (`test_ov_d42_*`) passes

### OV-I31 Show modifies and modified by in the copies

Summary: OV-I31 Status: done Blocked By: Desc: The HTML copies of the docs show a decision's modifies and modified by ids as links beside it.

- *Covers:* `OV-D43`
- *Deliverables:*
  - Code: `src/dq_design/output/copies.py`
  - Unit tests: `tests/test_checks.py` (`ov_d43_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - in the HTML copy of a design file, each id after `modifies` or `modified by` in a decision's tag links to that
    decision's anchor, and a decision without them is rendered as before
  - `CHANGELOG.md` notes the change to the copies (`TR-D5`), and unit tests pass
- *Implementation Item Dependencies:* `MI-I15`, `OV-I29`
- *Evidence:* `src/dq_design/output/copies.py` (an id in a tag is already linked, `OV-D22`, so no code changed);
  `tests/test_checks.py` (`test_ov_d43_*`) passes

### OV-I32 Compact `ready --ai` text output

Summary: OV-I32 Status: done Blocked By: Desc: The text output of ready --ai has one AI Guidance instruction, a flat list of items, and no subsystems, follow-up hint or wave.

- *Covers:* `OV-D44`
- *Deliverables:*
  - Code: `src/dq_design/output/ready.py`
  - Unit tests: `tests/test_checks.py` (`ov_d44_*`), and the tests that assert on the old `--ai` text
  - Manual: `docs/conventions.md`, `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/conventions.md`
- *Done when:*
  - `ready --ai` prints the header, the target line without `next:`, one `AI Guidance:` line whose instruction follows the
    order of `OV-D44` (including waiting before ready work), then one `- ` line per item, with no headings, subsystems,
    follow-up hint or wave
  - the output without `--ai` and `ready --ai --json` are unchanged
  - the manual pages describe the new output, `CHANGELOG.md` notes it, and unit tests pass
- *Implementation Item Dependencies:* `OV-I26`
- *Evidence:* `src/dq_design/output/ready.py` (`build_ai_instruction`, `render_text`); `tests/test_checks.py`
  (`test_ov_d44_*`) passes; `CHANGELOG.md` (Unreleased)

### OV-I33 Nudge toward a subagent in ready --ai

Summary: OV-I33 Status: done Blocked By: Desc: ready --ai says Start <id> in a subagent while the plain implement guide is in use, the caller is not a subagent and two or more items of the target remain.

- *Covers:* `OV-D45`
- *Deliverables:*
  - Code: `src/dq_design/output/ready.py`, `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`ov_d45_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `docs/conventions.md`
- *Done when:*
  - `build_ai_instruction` says `Start <id> in a subagent` exactly when the six conditions of `OV-D45` hold, and `Start <id>` otherwise
  - a subagent (a `--scope` call), the worktree guide, a target that is not the one being implemented, a single remaining item, Antigravity and a caller without a session get no nudge
  - the plain text, `--ai --json` and the other instructions are unchanged, and `ready` never fails over state
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `OV-I32`, `TC-I57`
- *Evidence:* `src/dq_design/output/ready.py` (`_wants_subagent`, `build_ai_instruction`), `src/dq_design/cli.py`
  (`_ai_context`); `tests/test_checks.py` (`test_ov_d45_*`) passes

### OV-I34 ready --next --ai lists what its guidance names

Summary: OV-I34 Status: done Blocked By: Desc: when nothing is ready, the text of `ready --next --ai` lists the open changes, waiting items or blocked items that its `AI Guidance:` line names.

- *Covers:* `TC-D78`
- *Deliverables:*
  - Code: `src/dq_design/output/ready.py`
  - Unit tests: `tests/test_checks.py` (`tc_d78_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `docs/conventions.md`
- *Done when:*
  - with no item to start, finish or refine, `ready --next --ai` prints the `AI Guidance:` line and then the flat `- ` list of the bucket the instruction names (open changes, waiting items or blocked items)
  - with an item to start, finish or refine the output is as before, and `--next --ai --json` and the output without `--ai` are unchanged
  - the size snapshot holds the new output, `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `OV-I32`
- *Evidence:* `src/dq_design/model/ready.py` (`query`: the `fallback` pool of the `next` mode), `src/dq_design/output/ready.py` (`render_text`: the flat list and the `... N more` line under the budgets of `OV-D44`), `docs/conventions.md` and its bundled copy (the `--next` line); `tests/test_checks.py` (`test_tc_d78_next_ai_lists_what_its_guidance_names_when_nothing_is_ready_to_start`) passes. `CHANGELOG.md` has the entry for `P-C74` under Unreleased.

### OV-I35 One priority for the AI Guidance line

Summary: OV-I35 Status: done Blocked By: Desc: the `AI Guidance:` line follows the seven rows of `OV-D46`, with open changes after implementation work and the new wording for waiting items and open changes.

- *Covers:* `OV-D46`
- *Deliverables:*
  - Code: `src/dq_design/output/ready.py` (`build_ai_instruction`)
  - Unit tests: `tests/test_checks.py` (`ov_d46_*`), and the tests that assert on the old order
  - Docs: `CHANGELOG.md`
  - Manual: `docs/conventions.md`
- *Done when:*
  - the line follows waiting, in progress, ready to start (items and `todo` research topics), ready to refine, open changes, blocked, nothing left, and the first row with something in scope decides
  - in the full view, row 5 says `Ask the user to accept an open change` without a pointer; with `--target` it says `Ask the user whether to accept <id>` naming the open change with the lowest id in scope; the other lines are as in `OV-D44` and `OV-D45`
  - the list under the line, `--json` and the `ai` key are unchanged
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `OV-I32`, `OV-I33`
- *Evidence:* `src/dq_design/output/ready.py` (`build_ai_instruction`: open changes after ready to refine and before blocked, `Ask the user to accept an open change`, and with `--target` `Ask the user whether to accept <id>`; the lowest id is `lowest_id` of `src/dq_design/model/ready.py`); `tests/test_checks.py` (`test_ov_d46_open_changes_rank_below_implementation_work_and_a_target_names_the_lowest_one`, and `test_ov_d44_ai_instruction_is_one_line_in_a_fixed_order` for the new order) passes. `CHANGELOG.md` has the entry for `OV-D46` under Unreleased.

### OV-I36 `ready --next` returns the one item the guidance names

Summary: OV-I36 Status: done Blocked By: Desc: `ready --next` returns one item from the first non-empty row of `OV-D46`, in text, with `--ai` and in `--json`, and the `--next --ai` line names that item; the fallback list of `OV-I34` goes.

- *Covers:* `OV-D46`
- *Deliverables:*
  - Code: `src/dq_design/model/ready.py` (the `next` mode), `src/dq_design/output/ready.py`
  - Unit tests: `tests/test_checks.py` (`ov_d46_*`), and the tests that assert on `--next`
  - Docs: `CHANGELOG.md`, `src/dq_design/skill/guide.md`
  - Manual: `docs/conventions.md`
- *Done when:*
  - `--next` returns the best waiting item (approve, answer, decide, review, close, then score, then id), the top in-progress, ready-to-start or ready-to-refine item, with `--target` the open change with the lowest id in scope, or the top-ranked blocked item, and no item for open changes without `--target` and for nothing left
  - the `--next --ai` line is the line of that row: `Ask the user to <action> <id>`, `Finish <id>`, `Start <id>`, `Refine <id>`, `Ask the user to accept an open change. Get the list via dq-design ready --ai --kind change`, `Ask the user whether to accept <id>`, or `Nothing is ready. Resolve the blocker of <id>` for the returned item
  - the line and the item come from the same row, there is no fallback list, `ready` without `--next`, the `Next:` line of `check` and the options and exit codes are unchanged
  - the size snapshot holds the new output, `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `OV-I35`, `OV-I34`
- *Evidence:* `src/dq_design/model/ready.py` (`_next_item`, `lowest_id`, and the `next` mode of `query`; the fallback of `OV-I34` is removed), `src/dq_design/output/ready.py` (`_next_instruction`, and `render_text` for an open change returned by `--next`), `docs/conventions.md` and its bundled copy (the `--next` line); `tests/test_checks.py` (`test_ov_d46_next_returns_the_one_item_the_guidance_names`; `test_mi_d17_*`, `test_mi_d24_*`, `test_ov_d29_*` and `test_tc_d77_the_next_hint_*` now filter with `--status ready-to-start` where they mean the ready items) passes. `CHANGELOG.md` has the entry for `OV-D46` under Unreleased.

### OV-I37 Link another project's ids through its checkout

Summary: OV-I37 Status: done Blocked By: Desc: the HTML pages and the HTML copies of the docs link a cited `<project>-<id>` to its definition in the checkout of a project with a `[projects]` `path`.

- *Covers:* `OV-D47`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py`, `src/dq_design/output/copies.py`
  - Unit tests: `tests/test_checks.py` (`ov_d47_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `docs/conventions.md`
- *Done when:*
  - in the overview, the deferred pages and the HTML copies, a `<project>-<id>` of a project with a `path` links to the id's anchor in that project's own built HTML copy when it exists, else to its Markdown file
  - an id not found in the checkout, and a project with only a `url`, stay plain text
  - `STATUS.md`, the indexes and the JSON hold no `path` and nothing made from it
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `OV-I6`, `OV-I16`
- *Evidence:* `src/dq_design/output/foreign.py` (`ForeignLinks`), `src/dq_design/output/html.py` (`ids_html`), `src/dq_design/output/copies.py` (`_split_ids`, the stamp), `src/dq_design/checks/projects.py` (`Projects.grammars`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_ov_d47_another_projects_ids_link_through_its_checkout_in_the_html_pages_only`)

### OV-I38 The Spawned column counts the not-pending and lists the pending

Summary: OV-I38 Status: done Blocked By: Desc: the table of open and accepted changes shows `<n> not-pending` and then the pending spawned ids, in the HTML overview and in `STATUS.md`, from one shared helper built on `_is_id_finished`.

- *Covers:* `OV-D48`
- *Deliverables:*
  - Code: `src/dq_design/model/ready.py` (make `_is_id_finished` public, or move it where both renderers can import it, with the helper that splits a change's spawned ids), `src/dq_design/output/html.py`, `src/dq_design/output/markdown.py`
  - Unit tests: `tests/test_checks.py` (`ov_d48_*`)
  - Docs: `CHANGELOG.md`
  - Manual: none: `docs/` does not describe the column
- *Done when:*
  - an open or accepted change with spawned ids shows `<n> not-pending, <pending ids>` in the HTML overview and in `STATUS.md`, with the ids in the order of the `Spawned:` line
  - nothing pending shows `<n> not-pending` alone, nothing not-pending shows the plain list, nothing spawned shows an empty cell
  - an id that does not resolve, and any deferred id, is listed as pending
  - the second Spawned column of the Markdown table of every change and the JSON are unchanged
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `OV-I3`, `OV-I10`
- *Evidence:* `src/dq_design/model/ready.py` (`split_spawned`, `spawned_cell`, built on `_is_id_finished`), `src/dq_design/output/html.py`, `src/dq_design/output/markdown.py` (the table of open and accepted changes); `CHANGELOG.md` has the entry under Unreleased; `tests/test_checks.py` (`test_ov_d48_the_spawned_column_counts_the_not_pending_and_lists_the_pending`) passes

### OV-I39 A blocked column for decisions, questions, research topics and changes

Summary: OV-I39 Status: done Blocked By: Desc: The counts, the HTML and Markdown pages, the JSON and `--show-config` carry `d_blocked`, `q_blocked`, `r_blocked` and `c_blocked`, and a blocked item's detail row names its blockers.

- *Covers:* `OV-D49`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py`, `src/dq_design/output/markdown.py`, `src/dq_design/output/json.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`ov_d49_*`)
  - Manual: none: `docs/` does not describe the overview's columns
  - Docs: `CHANGELOG.md`
- *Done when:*
  - each kind has a blocked column, and a blocked item is counted there and not in `proposed`, `open` or `todo`
  - the detail row of a blocked item names its blockers; the JSON and `--show-config` carry the three counters
  - the "Implemented" percentage is unchanged
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `MI-I19`
- *Evidence:* `src/dq_design/output/__init__.py` (`COLUMNS`: a blocked column in the Changes, Questions, Research and Decisions groups), `src/dq_design/output/html.py` (`CHANGE_STATUS_FIELD`, the detail rows of `c_blocked`, `q_blocked`, `d_blocked`, `r_blocked` that name the blockers), `src/dq_design/output/markdown.py` (the blocked items list); the counters were already in `src/dq_design/config.py` (`COUNTERS`, so `--show-config`) and `src/dq_design/output/json.py` (the counts of every row), by `MI-I19`; `CHANGELOG.md` has the entry under Unreleased; `tests/test_checks.py` (`test_ov_d49_each_group_has_a_blocked_column_in_the_pages_and_the_counters_in_the_json`, `test_ov_d49_the_detail_row_of_a_blocked_item_names_its_blockers`) pass

### OV-I40 Leave the git columns out when `git_age` is off

Summary: OV-I40 Status: done Blocked By: Desc: With `[status] git_age = false` no git call fills the "Last change" and "Oldest waiting" columns, and the HTML and the JSON leave them out.

- *Covers:* `OV-D50`
- *Deliverables:*
  - Code: `src/dq_design/model/build.py`, `src/dq_design/output/html.py`, `src/dq_design/output/json.py`, `src/dq_design/output/markdown.py` (if it shows the columns)
  - Unit tests: `tests/test_checks.py` (`ov_d50_*`: with the setting off the HTML has no such columns, the JSON no `last_change` key, and no `git blame` or `git log` call is made; with it on the output is unchanged)
  - Manual: none: `docs/` does not describe the overview's columns
  - Docs: `CHANGELOG.md`
- *Done when:*
  - with the setting off, no git call is made for the columns and the two columns are absent from the HTML and the JSON
  - with the setting on, the output is unchanged
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `MC-I6`
- *Evidence:* `src/dq_design/model/build.py` (`git_age`), `src/dq_design/output/html.py`, `src/dq_design/output/json.py` (`stale_json`); `tests/test_checks.py` (`test_ov_d50_*`) passes; the Markdown page shows no such columns; the `CHANGELOG.md` entry is written with the last item of `P-C84`

### OV-I41 The Questions columns: done, todo, later, superseded

Summary: OV-I41 Status: done Blocked By: Desc: The Questions group of the HTML, the Markdown and the JSON has the columns done, todo, later and superseded, the JSON `"format"` is 2, and the waiting list of `ready` says "todo questions to answer".

- *Covers:* `OV-D51`
- *Deliverables:*
  - Code: `src/dq_design/output/__init__.py` (`COLUMNS`), `src/dq_design/output/html.py`, `src/dq_design/output/markdown.py`, `src/dq_design/output/json.py`, `src/dq_design/model/ready.py` (the waiting-list text)
  - Unit tests: `tests/test_checks.py` (`ov_d51_*`: the four columns in order with their labels in each rendering, the JSON keys and `"format": 2`, the waiting-list text, a superseded question counted in its own column)
  - Manual: none: `docs/` does not describe the overview's columns
  - Docs: none here: `TC-I79` writes the one `CHANGELOG.md` entry of `P-C86`, which names the format change
- *Done when:*
  - the Questions group is `done`, `todo`, `later`, `superseded` in the HTML (with the first-letter header of `OV-D7`), the Markdown and the JSON, with the keys `q_done`, `q_todo`, `q_deferred` and `q_superseded`
  - the JSON starts with `"format": 2` and no key `q_open` or `q_settled` remains
  - `ready` says "todo questions to answer" where it said "open questions to answer", with the same meaning and place
  - the detail rows and highlights of the overview treat `q_todo` as `q_open` was treated (`OV-D17`, `OV-D38`), and unit tests pass
- *Implementation Item Dependencies:* `MC-I7`
- *Evidence:* `src/dq_design/output/__init__.py` (`COLUMNS`), `src/dq_design/output/json.py` (`JSON_FORMAT = 2`), `src/dq_design/output/markdown.py` (the "Todo questions" waiting list), `src/dq_design/output/ready.py` (`_WAITING_ACTIONS` and the two guidance lines), `src/dq_design/model/ready.py` (the reason "todo question"); `tests/test_checks.py` (`test_ov_d51_*`, and the two `"format"` assertions now 2) passes

### OV-I42 Site mode: a self-contained folder of the pages

Summary: OV-I42 Status: done Blocked By: Desc: `build --site <dir>` writes `index.html`, the four deferred pages, the folder of HTML copies and `.nojekyll` into one folder with relative links, writes nothing outside it, and removes what the run did not write.

- *Covers:* `OV-D52`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (the `--site` flag of `build`), `src/dq_design/output/html.py` (page names and the copies folder name from the target folder, not from `[output] html`), `src/dq_design/output/copies.py` (the stale-file removal in a folder that is not only copies)
  - Unit tests: `tests/test_checks.py` (`ov_d52_*`: the layout, every link between the pages relative and resolving inside the folder, `.nojekyll` present, `STATUS.md`, the changes index and the goals index untouched and `git status` clean, a stale file removed, the default build unchanged)
  - Manual: none here: `TC-I82` writes the page
  - Docs: none here: `TC-I82` writes the one `CHANGELOG.md` entry of `P-C88`
- *Done when:*
  - `build --site out` leaves `out/index.html`, `out/design-overview-deferred-*.html` (the names of `OV-D15` under `index`'s base), the copies folder and `out/.nojekyll`, and the checks of `build` still run
  - no file outside `out` is written, and a clean checkout is still clean after the run
  - a file in `out` that the run did not write is removed
  - without `--site` the output is byte for byte what it was, and unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/cli.py` (`--site`, `SITE_INDEX`; the pages are written under `<dir>/index.html` and the Markdown is not written), `src/dq_design/output/copies.py` (`prune_folder`); `html.py` needed no change, since its page names and copies folder already come from the output path; `tests/test_checks.py` (`test_ov_d52_*`) passes

### OV-I43 Site mode: plain-text project links and the shallow-clone refusal

Summary: OV-I43 Status: done Blocked By: Desc: In site mode a cited id of another project is plain text, and `build --site` stops on a shallow clone while the git columns are on.

- *Covers:* `OV-D53`, `OV-D54`
- *Deliverables:*
  - Code: `src/dq_design/output/foreign.py` and `src/dq_design/output/html.py` (no link in site mode), `src/dq_design/git.py` (a shallow-repository check), `src/dq_design/cli.py` (the refusal and its message)
  - Unit tests: `tests/test_checks.py` (`ov_d53_*`: a cited foreign id is text in site mode and a link without it; `ov_d54_*`: a shallow clone stops with the message, a full clone, a shallow clone with `git_age` off and a run without `--site` do not)
  - Manual: none here: `TC-I82` writes the page
  - Docs: none here: `TC-I82` writes the one `CHANGELOG.md` entry of `P-C88`
- *Done when:*
  - no `file:` link is in any page of the site folder
  - in a shallow clone with `git_age` on, `build --site` exits non-zero before writing, naming the full fetch and `[status] git_age = false`
  - every other case is as it was, and unit tests pass
- *Implementation Item Dependencies:* `OV-I42`
- *Evidence:* `src/dq_design/output/foreign.py` (`links` returns None when `grammar.site_mode` is set, so `html.py` and `copies.py` write the cited id as text), `src/dq_design/git.py` (`is_shallow`), `src/dq_design/cli.py` (`--site` sets `site_mode` and refuses a shallow clone while `[status] git_age` is on); `tests/test_checks.py` (`test_ov_d53_*`, `test_ov_d54_*`) passes

### OV-I44 The subagent nudge fires for any remaining item

Summary: OV-I44 Status: done Blocked By: Desc: `ready --ai --target <id>` says `Start <id> in a subagent` when one or more items of the target remain, not only two or more.

- *Covers:* `TC-D95`
- *Deliverables:*
  - Code: `src/dq_design/output/ready.py` (the count condition of the nudge, `OV-D45` (5))
  - Unit tests: `tests/test_checks.py` (`tc_d95_*`: one remaining item gives the subagent line; none remaining does not; the other conditions of `OV-D45` still hold)
  - Manual: none: no `docs/` page describes the nudge
  - Docs: `src/dq_design/skill/references/conventions.md` (the sentence on the instruction for a target with two or more items), `CHANGELOG.md` (covered by the one entry of `TC-I85`, `TR-D5`: the changed output of `ready`)
- *Done when:*
  - a target with exactly one ready, in progress or blocked item gets `Start <id> in a subagent`
  - every other condition of `OV-D45` is as it was, and `conventions.md` agrees
  - `build --strict` and the tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/output/ready.py` (`_wants_subagent`: at least one ready or blocked item), `src/dq_design/skill/references/conventions.md` (the `ready --ai` paragraph of the implement state); `tests/test_checks.py` (`test_tc_d95_the_nudge_fires_for_one_remaining_item_and_not_for_none`, and the one-item case of `test_ov_d45_start_says_in_a_subagent_only_when_all_six_conditions_hold`) passes
### OV-I45 The Changes group counts superseded

Summary: OV-I45 Status: done Blocked By: Desc: The Changes group counts `superseded` in the HTML, the Markdown and the JSON where it counted `folded into`.

- *Covers:* `OV-D55`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py`, `markdown.py`, `json.py`, `src/dq_design/model/build.py`
  - Unit tests: `tests/test_checks.py` (`ov_d55_*`)
  - Manual: none here: `TC-I92` writes the text
  - Docs: none here: `TC-I92` writes the one `CHANGELOG.md` entry of `P-C90`
- *Done when:*
  - the column reads `superseded` in the three outputs
  - this repository builds clean and unit tests pass
- *Implementation Item Dependencies:* `MI-I23`
- *Evidence:* `src/dq_design/config.py` (`COUNTERS`: a superseded change counts in `c_superseded`), `src/dq_design/model/build.py` (`FIELDS`), `src/dq_design/output/__init__.py` (the `superseded` column of the Changes group, which `html.py` and `markdown.py` read; `html.py` `CHANGE_STATUS_FIELD` gives it a detail row), `src/dq_design/output/json.py` (`JSON_FORMAT` 3, as `c_folded` was renamed); `tests/test_checks.py` (`test_ov_d55_*`) passes

### OV-I46 The open and accepted changes are sorted by change number

Summary: OV-I46 Status: done Blocked By: Desc: The list of open and accepted changes in the HTML page and in `STATUS.md` is sorted by the number of the change id, ascending.

- *Covers:* `OV-D56`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` and `src/dq_design/output/markdown.py` (the `live` list), with one shared sort key so the two agree
  - Unit tests: `tests/test_checks.py` (`ov_d56_*`: a fixture with `P-C20`, `P-C100` and `P-C107` lists them in that order in the HTML and in `STATUS.md`; a change of another year folder and a changed project prefix keep the numeric order; the JSON, the changes index and the deferred page keep their order)
  - Manual: none: no `docs/` page describes the order of the list
  - Docs: `CHANGELOG.md` (one entry for `P-C107`: the generated order of the list changes, `TR-D5`)
- *Done when:*
  - both outputs list the open and accepted changes by ascending change number
  - the JSON, the changes index and the deferred page are byte for byte what they were, and unit tests pass
  - `build --strict` is clean
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/output/__init__.py` (`live_changes`, the one sort key), `src/dq_design/output/html.py` and `src/dq_design/output/markdown.py` (the `live` list); `tests/test_checks.py` (`test_ov_d56_*`) passes

### OV-I47 The generated files are written by a rename

Summary: OV-I47 Status: done Blocked By: Desc: `build` writes each generated overview file to a temporary file and renames it over the target, retrying and then falling back to an in-place write.

- *Covers:* `OV-D57`
- *Deliverables:*
  - Code: `write` in `src/dq_design/cli.py` and the writers of the HTML copies in `src/dq_design/output/copies.py`, so every generated file goes through one atomic write
  - Unit tests: `tests/test_checks.py` (`ov_d57_*`: the target is replaced by a rename and no temporary file is left behind; a failed rename is retried and then falls back to the in-place write; the content and the line endings are as before)
  - Manual: none: no `docs/` page describes how the files are written
  - Docs: `CHANGELOG.md` (one entry for `P-C105`)
- *Done when:*
  - a generated file is never missing or partly written while `build` runs
  - a rename that fails with a sharing violation falls back to the in-place write
  - this repository builds clean and unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/atomic.py` (`write_text`: temporary file in the same folder, `os.replace` retried 5 times, then the in-place write); `cli.write` and the HTML copies in `src/dq_design/output/copies.py` call it; `tests/test_checks.py` (`ov_d57_*`).

### OV-I48 The generated pages carry an icon

Summary: OV-I48 Status: done Blocked By: Desc: `[output] icon` (default `<docs>/favicon.svg`) is embedded as a `data:` URI icon link in the overview, the deferred pages and the HTML copies, and its bytes are part of the copies' hash.

- *Covers:* `OV-D58`
- *Deliverables:*
  - Code: `[output] icon` in `src/dq_design/config.py` (default, empty turns off, validation of a missing file, the type and the 16 KB limit, `--show-config`), the icon link in the three page heads (`src/dq_design/output/html.py`, `src/dq_design/output/copies.py`) built by one shared helper, the icon bytes in the copies' hash, and the mention in `dq-design init`
  - Unit tests: `tests/test_checks.py` (`ov_d58_*`: the default file is embedded in all three kinds of page; no file means no link; an empty setting turns it off; a named missing file, an unknown extension and a file above 16 KB are config errors; `.png` and `.ico` get their MIME type; an edited icon rewrites the copies and an unchanged one keeps them; the variant fixture of `ConfigTests` with a non-default path checks clean)
  - Manual: `docs/conventions.md` (the `[output]` settings) names `[output] icon`, its default, the empty value and the 16 KB limit
  - Docs: `CHANGELOG.md` (one entry for `P-C108`: the generated pages change)
- *Done when:*
  - the three kinds of page carry the icon when one is found, and are byte for byte what they were when none is
  - a missing, mistyped or oversize icon stops the run with a message that names the file
  - this repository builds clean and unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/output/icon.py` (`load`, `link`: the one shared helper), `src/dq_design/config.py` (`[output] icon`), `src/dq_design/output/html.py` and `src/dq_design/output/copies.py` (the link and the stamp), `src/dq_design/cli.py` (the load and the `init` mention), `design/favicon.svg`; `docs/conventions.md`; `tests/test_checks.py` (`test_ov_d58_*`) passes


### OV-I49 The overview links to the archive of superseded decisions

Summary: OV-I49 Status: done Blocked By: Desc: A stub links to its entry in the archive copy, `design-overview-archive.html` lists every archived decision, a superseded-decisions count in the table links to it, and `STATUS.md` and the JSON name each subsystem's archive.

- *Covers:* `OV-D59`, `OV-D60`
- *Deliverables:*
  - Code: `src/dq_design/output/copies.py` (the stub link, the anchor on each archive heading), `src/dq_design/output/html.py` (the archive page and the count link), `src/dq_design/output/markdown.py` (the relative links), `src/dq_design/output/json.py` (the `archive` path and the `"format"` number)
  - Unit tests: `tests/test_checks.py` (`ov_d59_*`: the stub links to the entry; a citation links to the stub; the archive page lists superseded decisions by layer and subsystem and says when there are none; the count links to it; the page is rewritten only when stale; `STATUS.md` links only for a subsystem that has an archive; the JSON key)
  - Manual: `docs/conventions.md` (the archive page and the links)
  - Docs: `CHANGELOG.md` (one entry for `P-C115`, shared with the other items of the change)
- *Done when:*
  - from `design-overview.html` a reader reaches the archive page, and from it, or from a stub, the full entry in the archive copy; `build --strict` and the unit tests pass
- *Implementation Item Dependencies:* `MI-I28`
- *Evidence:* `src/dq_design/output/copies.py` (`_link_stub`, the `archive` map, the anchor on each archive heading, the stamp), `src/dq_design/output/html.py` (`render_archive`, `archive_path`, the count link), `src/dq_design/cli.py` (the archive page written only when its text changed), `src/dq_design/output/markdown.py` (the `[archive]` link), `src/dq_design/output/json.py` (`archive`, `JSON_FORMAT` 4); `docs/conventions.md`; `CHANGELOG.md`; `tests/test_checks.py` (`test_ov_d59_*`) passes

### OV-I51 The HTML copies break the line after a title

Summary: OV-I51 Status: done Blocked By: Desc: the HTML copy of a design file puts the text of a decision, question or research topic on a new line after its title, whatever the source form.

- *Covers:* `OV-D61`
- *Deliverables:*
  - Code: `src/dq_design/output/copies.py`
  - Unit tests: `tests/test_checks.py` (`ov_d61_*`: a one-line record and a two-line record both render the text after a break, the anchor stays on the list item, the lists of the overview print the title alone)
  - Manual: none: the HTML copies of the design files are not described in a manual page
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C127`)
- *Done when:*
  - the copy of a titled record shows its title and its text on separate lines
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I31`
- *Evidence:* `src/dq_design/output/copies.py` (`_break_after_title`); `CHANGELOG.md`; `tests/test_checks.py` (`test_ov_d61_*`) passes

### OV-I52 The Spawned column says done

Summary: OV-I52 Status: done Blocked By: Desc: the Spawned column of the open and accepted changes reads `<n> done` where it read `<n> not-pending`, in the HTML overview and in `STATUS.md`.

- *Covers:* `OV-D62`
- *Deliverables:*
  - Code: `src/dq_design/model/ready.py` (`spawned_cell`)
  - Unit tests: `tests/test_checks.py` (the `ov_d48_*` test now expects the new word)
  - Manual: none: `docs/` does not describe the column
  - Docs: `CHANGELOG.md` (one entry)
- *Done when:*
  - the cell reads `<n> done, <pending ids>`, `<n> done` alone, or the plain list, in the HTML overview and in `STATUS.md`
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `OV-I38`
- *Evidence:* `src/dq_design/model/ready.py` (`spawned_cell`); `CHANGELOG.md`; `tests/test_checks.py` (`test_ov_d48_the_spawned_column_counts_the_done_and_lists_the_pending`, covering `OV-D62`) passes

### OV-I53 Live overlay on the overview page

Summary: OV-I53 Status: done Blocked By: Desc: the HTML overview loads `live-status.js` and draws the strip of active runs, the item highlights, the progress marks, the badges and the freshness line, and is unchanged without the file or scripts.

- *Covers:* `OV-D63`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (the script tag and the overlay script)
  - Unit tests: `tests/test_checks.py` (`ov_d63_*`: the tag is in the overview page only, a missing file leaves the page as it was, the script reads a sample `DQ_LIVE` and marks started, done and ended ids, a stale entry is grey, a pruned entry leaves no mark, site mode and the deferred pages have no tag)
  - Manual: `docs/conventions.md` (what the overlay shows)
  - Docs: `CHANGELOG.md` (one entry for `P-C130`)
- *Done when:*
  - a browser opened from `file:///` shows the overlay from a sample file and re-reads it on the 15 second reload (checked by hand in Chrome or Edge)
  - the page is as it was with no file
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I128`
- *Evidence:* `src/dq_design/output/html.py` (`LIVE_CSS`, `LIVE_JS`, `live_script`, `render_html`), `src/dq_design/cli.py` (the build passes `[live] stale_minutes`, none in site mode or with `[live] enabled` false), `src/dq_design/skill/references/conventions.md`, `docs/conventions.md`, `CHANGELOG.md`, `tests/test_checks.py` (`LiveOverlayTests`, `ov_d63_*`), `tests/live_overlay_check.js` (runs the overlay script against a DOM stub in node); the check by hand in Chrome or Edge from `file:///` is left to the user

### OV-I54 The reload shows no flicker

Summary: OV-I54 Status: done Blocked By: Desc: the overview page hides its body from the head until the overlay, the reopened detail rows and the header fit have run, and reveals it after, so the 15 second reload paints the finished page.

- *Covers:* `OV-D64`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (the head script and CSS, the reveal at the end of the page)
  - Unit tests: `tests/test_checks.py` (`ov_d64_*`: the overview page has the hold in its head and the reveal after the last script, a failing script and the timer still reveal, the deferred pages have neither)
  - Manual: none: the page looks as before, only without the flicker
  - Docs: `CHANGELOG.md` (one entry for the decision)
- *Done when:*
  - the reload of the overview page shows no flicker in Chrome or Edge (checked by hand)
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `OV-I53`
- *Evidence:* `src/dq_design/output/html.py` (`HOLD_CSS`, `HOLD_JS`, `REVEAL_JS`, `render_html`), `CHANGELOG.md`, `tests/test_checks.py` (`ov_d64_*`; `test_open_detail_rows_survive_the_refresh` reads the script before the reveal); the check by hand in Chrome or Edge is left to the user

### OV-I55 The frame mode of the overview page

Summary: OV-I55 Status: done Blocked By: Desc: a page whose URL has `#frame` draws as the overview page does, makes no frame and never reloads, reopens the detail rows named in the hash, and tells its parent its content height and open row ids by `postMessage`.

- *Covers:* `OV-D65`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (the frame branch of the page script: no reload, the rows read from the hash, the messages on load and on each toggle)
  - Unit tests: `tests/test_checks.py` (`ov_d65_*`: the page script has the frame branch, the message carries a height and the open ids, the page without `#frame` still draws as before), and `tests/live_overlay_check.js` style node checks of the frame branch against a DOM stub
  - Manual: none: the frame is not used alone
- *Done when:*
  - the page opened with `#frame` and a list of row ids shows those rows open, does not reload and posts its height and open ids
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `OV-I54`
- *Evidence:* `src/dq_design/output/html.py` (`render_html`: the frame branch of the page script, hash `#frame&open=<id>,<id>`, `tell()` posts `{dqFrame:1,height,open}`), `tests/test_checks.py` (`ov_d65_*`), `tests/frame_check.js` (node check against a DOM stub); the shell that uses it is `OV-I56`

### OV-I56 The shell swaps a hidden frame at each refresh

Summary: OV-I56 Status: done Blocked By: Desc: the overview page adds a hidden frame of itself every 15 seconds, shows it and removes the old one when it has loaded and revealed itself, sizes it to the height it reports, keeps the open ids in `sessionStorage`, and drops a frame that has not loaded after 10 seconds.

- *Covers:* `OV-D65`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (the shell branch of the page script in place of `location.reload()`, the frame styles)
  - Unit tests: `tests/test_checks.py` (`ov_d65_*`: the page has no `location.reload()` for the overview page and keeps it for the deferred pages, the frame is added with `#frame` and the open ids in its hash, the swap waits for the load, a frame not loaded after 10 seconds is dropped and the old one stays, no scripts leaves the page as it was), with node checks against a DOM stub
  - Manual: none: the page looks as before, only without a blank frame
  - Docs: `CHANGELOG.md` (one entry for the decision)
- *Done when:*
  - a `file:///` page in Chrome or Edge refreshes with no blank frame or jump and keeps its open rows and its scroll position (checked by hand)
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `OV-I55`
- *Evidence:* `src/dq_design/output/html.py` (`render_html`: the shell branch of the page script, `tick()` adds the frame
  every 15 s, `ready()` swaps it in once its `load` event has fired and it has sent two messages, a 10 s timer drops it;
  `SHELL_CSS`; in a frame, `<base target=_top>`), `tests/test_checks.py` (`ov_d65_*`), `tests/shell_check.js` (node check
  against a DOM stub with timers, iframes and messages), `tests/frame_check.js`; the hand check of the Done-when line on a
  `file:///` page in Chrome or Edge is still to be made by the user

### OV-I57 One strip line per holder and branch, naming what is in progress

Summary: OV-I57 Status: done Blocked By: Desc: the overlay strip has one line per holder and branch, names the started ids, lists reserved ids on their own line (the newest 6 and `+N items` with a tooltip), and shows how many items are in progress in the freshness line and a border on the strip, with a pastel green in place of the yellow for everything in progress.

- *Covers:* `OV-D66`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (`LIVE_JS` `model` and `draw`, `LIVE_CSS`)
  - Unit tests: `tests/test_checks.py` (`ov_d66_*`: a started entry is named on its run line and a done one is not, an id in the strip is a link with the href of the page's other links to it and plain text when the page has none, several runs of one holder and branch are one line, two branches are two lines, a group with no started entry says `no item in progress` and is hidden after `stale_minutes`, reserved ids are their own line, those older than `stale_minutes` are not shown and more than 6 fold into `+N items` with every id in the tooltip, the freshness line counts the items in progress, a stale run stays grey), with node checks in `tests/live_overlay_check.js`
  - Manual: `docs/conventions.md` (what the strip shows)
  - Docs: `CHANGELOG.md` (one entry for `P-C130`)
- *Done when:*
  - a sample file with one started item shows `▶ in progress: <id>` in the strip, the count in the freshness line and the border, and the page is as it was without the file
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `OV-I53`
- *Evidence:* `src/dq_design/output/html.py` (`LIVE_JS`: `model` groups the entries with a target by holder and branch and
  counts the items in progress, `draw` writes the run lines, the reserved line and the freshness line and copies the
  href of an existing link of the page for each id; `LIVE_CSS`: pastel green and the border of the strip),
  `tests/test_checks.py` (`ov_d66_*`), `tests/live_overlay_check.js` (node check against a DOM stub with links);
  `docs/conventions.md` and `CHANGELOG.md` updated

### OV-I58 The strip and the progress mark count the items of the target

Summary: OV-I58 Status: done Blocked By: Desc: the page carries the non-dropped items of each change and goal and which of them are done, and the strip and the progress mark of the live overlay count those instead of the live entries.

- *Covers:* `OV-D67`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (the data the page embeds for each change and goal, and `LIVE_JS` `model` and `draw`)
  - Unit tests: `tests/test_checks.py` (`ov_d67_*`: a change with many items and one started entry says `1 of 40`-style numbers of the change, not of the entries; a dropped item is in neither number; a goal sums the items of its changes; an item whose live entry is `done` and that the page shows as `todo` raises N; a target with no embedded data counts the live entries), with node checks in `tests/live_overlay_check.js`
  - Manual: `docs/conventions.md` (what the strip and the progress mark count)
  - Docs: `CHANGELOG.md` (one entry for `P-C131`)
- *Done when:*
  - a sample file with one started item of a change of several items shows the items of the change in `N of M items done` and in the progress mark
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `OV-I57`
- *Evidence:* `src/dq_design/output/html.py` (`live_script` embeds `ITEMS`; `LIVE_JS`: `cnt` counts the ids of a target and
  raises N by the entries that say `done`, `model` uses it for the strip and the progress mark and falls back to the
  live entries for a target with no data), `src/dq_design/model/ready.py` (`live_items`: the non-dropped items of each
  change and of each goal through its changes; `goal_summaries` records the changes of each goal),
  `tests/test_checks.py` (`ov_d67_*`), `tests/live_overlay_check.js` (the node check the tests run);
  `docs/conventions.md` and `CHANGELOG.md` updated

### OV-I59 The overview shows what a deferred record waits for, lists what can be revisited, and does not count a deferred spawned record

Summary: OV-I59 Status: done Blocked By: Desc: the pages of deferred records show "until" and "can be revisited", the overview has a "To revisit:" line, and the Spawned column and the strip leave out a deferred spawned record.

- *Covers:* `OV-D68`, `OV-D70`
- *Deliverables:*
  - Code: `src/dq_design/output/ready.py`, `src/dq_design/model/ready.py` (`decide` removed, done by `MI-I35`; `OV-D70`), `src/dq_design/output/html.py`, `markdown.py`, `json.py`, `copies.py` if needed, `src/dq_design/model/build.py` (the Spawned helper of `OV-D48`, the strip data of `OV-D67`)
  - Unit tests: `tests/test_checks.py` (`ov_d68_*`: the entry with its linked ids and status, the revisitable entry first, the "To revisit:" line in the HTML and in `STATUS.md` and absent when empty, the Spawned cell and the strip counts without a deferred id, `changes.md` still listing every id)
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`)
- *Done when:*
  - a deferred record with the clause shows what it waits for and whether it can be revisited
  - a deferred spawned id is in neither number of the Spawned cell and the strip
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I34`, `MI-I35`
- *Evidence:* `src/dq_design/output/html.py` (`deferred_entry` shows `until` and "can be revisited", `revisit_first`, the
  "To revisit:" line), `src/dq_design/output/markdown.py` (the same line), `src/dq_design/output/__init__.py`
  (`revisitable_ids`, shared), `src/dq_design/model/docs.py` and `build.py` (`refs` of a deferred record are its
  `until`), `src/dq_design/model/ready.py` (`split_spawned` and `live_items` leave a deferred id out),
  `src/dq_design/output/ready.py` (the fallback action is `review`, no `decide`), `tests/test_checks.py`
  (`DeferredOverviewTests`, `ov_d68_*`, `ov_d70_*`); `docs/conventions.md` and `references/conventions.md` updated

### OV-I60 The overview lists blocked changes with what they wait on

Summary: OV-I60 Status: done Blocked By: Desc: the list of changes in `design-overview.html` and `STATUS.md` holds the blocked changes too, under the heading "Changes: open, accepted and blocked", with `blocked` in the status column and a first sentence naming the blocking ids.

- *Covers:* `OV-D71`
- *Deliverables:*
  - Code: `src/dq_design/model/build.py` (the set of live changes), `src/dq_design/output/html.py`, `markdown.py`
  - Unit tests: `tests/test_checks.py` (`ov_d71_*`: a fixture with a blocked change; the heading, the `blocked` status and the first sentence in the HTML page and in `STATUS.md`, the number order, the JSON unchanged); the existing tests that quote the old heading
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`), where it names the list
  - `CHANGELOG.md`: an entry for the generated overview
- *Done when:*
  - both outputs list a blocked change with its status and the first sentence
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/model/build.py` (`LIVE_CHANGE` holds `blocked`), `src/dq_design/output/__init__.py`
  (`change_status_cell`, `change_description`, shared), `src/dq_design/output/html.py` and `markdown.py` (the heading,
  the status and the first sentence), `tests/test_checks.py` (`ov_d71_*`; the tests that quoted the old heading
  updated); `docs/conventions.md` and `references/conventions.md` updated

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `OV-D1` | `OV-I1` | `tests/test_checks.py` |
| `OV-D2` | `OV-I2` | `tests/test_checks.py` |
| `OV-D3` | `OV-I1` | `tests/test_checks.py` |
| `OV-D4` | `OV-I3` | `tests/test_checks.py` |
| `OV-D7` | `OV-I4` | none: checked by eye |
| `OV-D8` | `OV-I5` | `test_links_to_other_files_open_in_a_new_tab` |
| `OV-D11` | `OV-I6`, `OV-I7` | `test_ids_link_to_their_definition_in_a_rendered_copy`, `test_copy_renders_the_docs_markdown` |
| `OV-D12` | `OV-I8` | `test_copies_are_rewritten_only_when_stale` |
| `OV-D13` | `OV-I9` | `test_blocker_table_has_no_defined_at_column_in_html` |
| `OV-D14` | `OV-I10` | `test_deferred_items_are_on_pages_of_their_own` |
| `OV-D15` | `OV-I10` | `test_deferred_items_are_on_pages_of_their_own` |
| `OV-D17` | `OV-I12` | `test_first_sentence`, `test_wrapped_items_show_their_first_sentence` |
| `OV-D18` | `OV-I13` | `test_status_md_generated_before_a_commit_is_current_after_it` |
| `OV-D19` | `OV-I14` | `test_open_detail_rows_survive_the_refresh` |
| `OV-D20` | `OV-I14` | `test_page_works_without_scripts` |
| `OV-D21` | `OV-I14` | `test_page_works_without_scripts` |
| `OV-D22` | `OV-I15, OV-I16` | `test_copy_links_defined_ids` |
| `OV-D23` | `OV-I16` | `test_copy_links_defined_ids` |
| `OV-D24` | `OV-I17` | `tests/test_checks.py` |
| `OV-D25` | `OV-I18` | `test_ov_d25_root_row_has_project_prefix` |
| `OV-D26` | `OV-I19` | `test_ov_d26_direct_change_subrows_and_outdented_totals` |
| `OV-D27` | `OV-I20` | `test_ov_d27_all_change_cells_are_interactive` |
| `OV-D28` | `OV-I19` | `test_ov_d26_direct_change_subrows_and_outdented_totals` |
| `OV-D29` | `OV-I21` | `ov_d29_*` |
| `OV-D30` | `OV-I22` | `ov_d30_*` |
| `OV-D31` | `OV-I23` | `test_ov_d31_ai_guidance_names_top_item_and_waiting_breakdown` |
| `OV-D32` | `OV-I24` | `test_ov_d32_ov_d33_ov_d34_bounded_combined_output` |
| `OV-D33` | `OV-I24` | `test_ov_d32_ov_d33_ov_d34_bounded_combined_output` |
| `OV-D34` | `OV-I24` | `test_ov_d32_ov_d33_ov_d34_bounded_combined_output` |
| `OV-D35` | `OV-I25` | `test_ov_d35_ov_d36_detail_rows_render_inline_markdown_without_path_and_line` |
| `OV-D36` | `OV-I25` | `test_ov_d35_ov_d36_detail_rows_render_inline_markdown_without_path_and_line` |
| `OV-D37` | `OV-I26` | `ov_d37_*` |
| `OV-D38` | `OV-I27` | `test_ov_d38_accepted_changes_are_yellow_like_open_ones` |
| `OV-D39` | `OV-I28` | `ov_d39_*` |
| `OV-D40` | `OV-I29` | `ov_d40_*` |
| `OV-D41` | `OV-I29` | `ov_d41_*` |
| `OV-D42` | `OV-I30` | `ov_d42_*` |
| `OV-D43` | `OV-I31` | `ov_d43_*` |
| `OV-D44` | `OV-I32` | `ov_d44_*` |
| `OV-D45` | `OV-I33` | `ov_d45_*` |
| `OV-D46` | `OV-I35`, `OV-I36` | `ov_d46_*` |
| `OV-D47` | `OV-I37` | `ov_d47_*` |
| `OV-D48` | `OV-I38` | `ov_d48_*` |
| `OV-D49` | `OV-I39` | `ov_d49_*` |
| `OV-D50` | `OV-I40` | `ov_d50_*` |
| `OV-D51` | `OV-I41` | `test_ov_d51_the_questions_group_has_the_columns_done_todo_later_superseded`, `test_ov_d51_the_waiting_list_of_ready_says_todo_questions_to_answer` |
| `OV-D52` | `OV-I42` | `ov_d52_*` |
| `OV-D53` | `OV-I43` | `ov_d53_*` |
| `OV-D54` | `OV-I43` | `ov_d54_*` |
| `OV-D55` | `OV-I45` | `ov_d55_*` |
| `OV-D56` | `OV-I46` | `ov_d56_*` |
| `OV-D57` | `OV-I47` | `ov_d57_*` |
| `OV-D58` | `OV-I48` | `ov_d58_*` |
| `OV-D59` | `OV-I49` | `ov_d59_*` |
| `OV-D60` | `OV-I49` | `ov_d59_*` |
| `OV-D61` | `OV-I51` | `ov_d61_*` |
| `OV-D62` | `OV-I52` | `ov_d48_*` |
| `OV-D63` | `OV-I53` | `ov_d63_*` |
| `OV-D64` | `OV-I54` | `ov_d64_*` |
| `OV-D65` | `OV-I55`, `OV-I56` | `ov_d65_*` |
| `OV-D66` | `OV-I57` | `ov_d66_*` |
| `OV-D67` | `OV-I58` | `ov_d67_*` |
| `OV-D68` | `OV-I59` | `ov_d68_*` |
| `OV-D70` | `OV-I59` | `ov_d70_*` |
| `OV-D71` | `OV-I60` | `ov_d71_*` |
