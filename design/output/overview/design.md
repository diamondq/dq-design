# Overview

*Depends on:* `MI`, `MC`, `CX`, `CR`.
*Used by:* `TC`.

The status overview built from the model (`src/dq_design/build_overview.py`: `build`, `render_html`, `render_markdown`,
`render_json`).

## Decisions

- **OV-D1** *(approved)* **One model, three renderings.** One model, three renderings: an HTML page, a Markdown file (`STATUS.md` in the docs
  folder, generated and never edited by hand; a stale one is a finding) and JSON.
- **OV-D2** *(approved)* **JSON format number.** The JSON starts with `"format": 1`. A removed or renamed key, or a changed meaning,
  raises the number; an added key does not.
- **OV-D3** *(approved)* **Project name.** The project name in the titles and the root row is `--name`, else `[project] name`,
  else the name of the root folder.
- **OV-D4** *(approved)* **Super columns in order.** The super columns are, in order, Changes, Questions, Research, Decisions,
  Implementations. Changes has at least the columns open, accepted, done, deferred and rejected; folded changes are
  counted without a column of their own.
- **OV-D5** *(superseded; by OV-D26)* **Change counts roll up.** Archived: see archive.md.
- **OV-D6** *(superseded; by OV-D14)* **Open changes listed below the table.** Archived: see archive.md.
- **OV-D7** *(approved)* **Full-width page.** The HTML page uses the full window width. When the table is still wider than the
  window, the column headers shrink to their first letter with the name as a tooltip; for that, two column labels
  are "later" (deferred) and "cancelled" (dropped). The status words and JSON keys are unchanged.
- **OV-D8** *(approved)* **Links to other files open in a new tab.** In the HTML page, every link that leads to another file (a subsystem's design
  file, its implementation file, a change file) opens in a new tab (`target="_blank" rel="noopener"`), so the overview
  is never navigated away from. Links within the page (the toggles that show a cell's items) are unchanged.
- **OV-D9** *(superseded; by OV-D10)* **Ids link to their definition.** Archived: see archive.md.
- **OV-D10** *(superseded; by OV-D11)* **HTML copy of every docs file.** Archived: see archive.md.
- **OV-D11** *(approved; modified by OV-D61)* **Rendered HTML copies.** Replaces `OV-D10`: the copies are rendered, not plain text. With the HTML page,
  `build` writes an HTML rendering of every Markdown file of the docs folder, made with markdown-it-py (`TR-D13`;
  CommonMark with tables, raw HTML shown as text), into a folder next to the page named after it
  (`design-overview.files/`, each file at its path in the repository with `.html` added). The anchor of an id is on the
  element that defines it: the list item of a decision, question or research topic (`- **XX-Dn**`), the heading of an
  implementation item (`### XX-In`); every other heading gets a GitHub-style slug. In a copy, a link to another Markdown
  file of the docs folder opens that file's copy, and any other relative link the original file. Every link of the
  page to a file opens its copy, in a new tab (`OV-D8`), and every id of a decision, question, research topic,
  implementation item or change that the docs define is such a link wherever it appears (lists, tables, the text of
  descriptions), to `#<id>` in the copy (a change to its copy). An id that nothing defines stays text.
- **OV-D12** *(approved)* **Copies rewritten only when stale.** A copy is rewritten only when it is stale: its first line holds a stamp made from its source
  file and the renderer (the code of `copies.py`, markdown-it-py's version, the docs folder, the copies folder and the
  id patterns), and a build leaves a copy whose stamp still matches alone. A copy whose source is gone is removed. The
  renderer's own code is in the stamp, not only dq-design's version, so an editable install also refreshes its copies.
- **OV-D13** *(approved)* **Blocker rankings have no Defined at column.** The HTML page's blocker rankings ("Decide next" and "Other things implementation
  items wait on") have no "Defined at" column: a blocker the docs define already links to its definition (`OV-D11`).
  `STATUS.md`, whose ids are not links, keeps the column, and the JSON keeps `where`.
- **OV-D14** *(approved; modified by OV-D71)* **Open and accepted changes listed.** Replaces `OV-D6`: the open and accepted changes are listed below the table, in the
  HTML page and in `STATUS.md`; the deferred ones are not (`OV-D15`). `STATUS.md` lists no deferred item anywhere, and
  its "later" counts are plain numbers. The JSON still lists every change.
- **OV-D15** *(approved; modified by OV-D68)* **Pages for deferred records.** With the HTML page, `build` writes one page per kind that can be deferred
  (changes, questions, research, decisions), next to the page and named after it
  (`design-overview-deferred-changes.html`, `-questions`, `-research`, `-decisions`), each listing that kind's deferred
  items grouped by layer, then subsystem; the changes page starts with a "Project" section for the changes scoped to
  the project, and lists a layer's own changes under the layer. An entry has the item's id (anchored, `#<id>`, and
  linked to its definition, `OV-D11`), its text, and what reopens it when it names something ("until `MI-Q1`"), with
  that id linked and its current status. The overview links to the pages, opening in a new tab (`OV-D8`): each "later"
  column header to its page; a "later" count of the top row to the start of the page, of a layer row to that layer's
  section (`#layer-<letter>`); in a subsystem row the count opens a list of the items, like the other counts that do,
  each entry linking to its place on the page.
- **OV-D16** *(superseded; by OV-D19)* **Page refreshes itself.** Archived: see archive.md.
- **OV-D17** *(approved)* **Summary line of a waiting record.** An open question, proposed decision, research todo or deferred item is shown by
  the first sentence of its text, in `STATUS.md`, the HTML page's lists and the deferred pages (`OV-D15`). Its text is
  the rest of its bullet after the status tag, joined by single spaces with the lines that continue the bullet (indented
  deeper than its `-`, up to a blank line, a less indented line or a nested list item). The first sentence ends at the
  first `.`, `?` or `!` (with any closing `)`, quote, `*` or `_` after it) that is followed by the end of the text, or
  by a space and a word starting with a capital letter, a digit, a backtick, `*`, `(`, `[` or a quote; never inside a
  code span, nor a `.` after `e.g`, `i.e`, `cf`, `vs` or `etc`. With no such end within 300 characters, the text is
  cut at the last space before them, with an ellipsis (`…`). The JSON carries no item text and is unchanged.
- **OV-D18** *(approved)* **STATUS.md holds nothing from git.** `STATUS.md` holds nothing taken from git: its table has no "Last
  change" or "Oldest waiting" column, so a `STATUS.md` generated before a commit is still current after it. The HTML
  page and the JSON keep both.
- **OV-D19** *(approved; modified by OV-D64, OV-D65)* **Counts open without scripts.** Replaces `OV-D16`, whose page went blank in a viewer that runs no scripts
  (`P-C17`). A count that lists its items is a `<label>` for a hidden checkbox in its detail row, and CSS alone shows
  the row while the box is checked (`:has()`), so a row opens and closes without a script and nothing can navigate
  away from the page. The HTML page and the deferred pages (`OV-D15`) refresh every 15 seconds by a script, not a
  `<meta http-equiv=refresh>`, so a viewer that runs no scripts never refreshes them. Where the script runs, it keeps
  the ids of the open detail rows in the tab's `sessionStorage`, under a key made from the page's path, writes them
  on every toggle and before each refresh, and reopens them when the page loads. A new tab starts with every row
  closed, and an id the rebuilt page no longer has is ignored.
- **OV-D20** *(approved)* **Column headers without scripts.** Adds to `OV-D7`: when the page runs no scripts (`@media (scripting: none)`) and the
  window is at most 1000 pixels wide, the column headers show their first letter. Where the script runs, it still
  decides by the table's real width.
- **OV-D21** *(approved)* **Deferred pages without scripts.** The deferred pages stay separate pages (`OV-D15`), but a viewer that runs no
  scripts usually shows one file alone and cannot open them. So when the page runs no scripts
  (`@media (scripting: none)`), every link of the overview to a deferred page (a "later" header, a "later" count of the
  top row or a layer row, an entry of a subsystem's list) shows as plain text and cannot be clicked. CSS cannot tell
  which app shows the page, so a browser with scripts turned off is treated the same way.
- **OV-D22** *(approved)* **Ids in copies are links.** Adds to `OV-D11` and `OV-D12`: in a rendered HTML copy of a Markdown file of the
  docs folder, every id of a decision, question, research topic, implementation item or change that the docs define is
  converted into a link to its definition (`#<id>` in that id's copy, or the change's copy, like on the overview page)
  wherever it appears in prose and inline code, except on its own definition, inside an existing link, or in a code
  block. An id that nothing defines stays text. The copy's staleness stamp (`OV-D12`) includes the defined-id targets
  so adding, moving or removing a definition refreshes the copies that need it.
- **OV-D23** *(approved)* **Relative paths in copies are links.** Adds to `OV-D11` and `OV-D22`: in a rendered copy, a relative path of a Markdown
  file that exists in the docs folder, written in prose or inline code, is a link to that file's copy, just like an
  explicit link (`research/MI-R1-beads.md` opens `research/MI-R1-beads.md.html`). The path stays text when it names no
  file of the docs folder, and a code block is untouched. An id that is only part of a longer file name is not an id
  link.
- **OV-D24** *(approved; modifies MI-D12; modified by TC-D60)* **Changes index.** `build --markdown` also writes a changes index at
  `<docs>/changes.md`, next to `STATUS.md`, from the same model and never edited by hand. It is one page, with no pages
  of its own and no pagination: the changes are grouped by year (newest first, an undated change last) and, in each
  year, by status, and each row links the id to its file and gives the title, scope, created date, source and spawned
  ids. A project reads the JSON when it wants to filter thousands of changes; splitting the page by year is a rendering
  choice for later, not a requirement now. `changes.md` is generated output, so it joins the names directly in the docs
  folder that are not read as design docs (`MI-D12`), and an index that is missing or out of date is `changes-stale`,
  compared the way `status-stale` is, apart from its generation line: the `Created:` dates it shows are content, so a
  changed one is stale too.
- **OV-D25** *(approved)* **Project prefix on the root row.** Adds to `OV-D3`: the top (root) row in both the HTML overview and `STATUS.md`
  prefixes its label with the configured project prefix (`[ids] project_prefix`, default `P`), formatted as
  `<project_prefix>: All of <name>` (e.g. `P: All of dq-design`), matching the `<letter>: <name>` format of layer rows.
- **OV-D26** *(approved)* **Change counts roll up as totals.** Replaces `OV-D5`: change counts roll up like every other column, with rollup rows
  (the top row and layer rows) showing only totals rather than `total (own)`. Whenever the project or a layer has
  changes scoped directly to itself, an indented sub-row appears immediately beneath that rollup row showing only those
  local change counts (with empty cells for questions, research, decisions, implementation and progress), matching the
  structure of subsystem rows. In the HTML overview, count cells on rollup rows (project and layer totals) are
  left-aligned (out-dented) while count cells on all local rows (subsystems and direct project-/layer-scoped sub-rows)
  remain centered. The JSON still carries each row's `own` counts.
- **OV-D27** *(approved)* **Interactive change cells.** Adds to `OV-D8`, `OV-D11`, `OV-D15`, `OV-D19`, `OV-D21` and `OV-D24`: in the HTML
  overview, every non-zero cell in the Changes columns is interactive. On every local row (subsystems and the direct
  project-/layer-scoped sub-rows of `OV-D26`), every non-zero change count (`open`, `accepted`, `done`, `later`,
  `rejected`) opens an expandable inline detail list of those changes (using the CSS-only checkbox toggle of `OV-D19`;
  for `later`, each entry still links to its place on `design-overview-deferred-changes.html` per `OV-D15`). On rollup
  rows (the top row and layer rows), every non-zero change total (including `later`) links to the rendered HTML copy of
  `changes.md` (`changes.md.html` in the copies folder, opening in a new tab per `OV-D8`). The `later` column header
  still links to `design-overview-deferred-changes.html` (`OV-D15`, `OV-D21`).
- **OV-D28** *(approved)* **Rollup cell alignment.** Refines `OV-D26`: in the HTML overview, non-zero count cells on rollup rows
  (project and layer) stay centered with a slight leftward offset (`text-indent: -1.2rem`) rather than flush left, while
  zero dots (`·`) remain centered; the yellow waiting-on-a-person highlight applies only to local rows (`tr.sub`), not
  rollup rows.
- **OV-D29** *(approved; settles OV-Q1; modified by OV-D44, OV-D46)* **Ready output formats.** Output formats for the ready-work query (`P-C19`):
  - Default human output starts with a versioned count header (`dq-design <version> · ready: <n> — <SS> <k>, ...`,
    matching `TC-D9`), followed by one line per item with id, status/stage, title and short reason (wave and unblock
    count for ready items; blocking entries with kind and live state for blocked items; needed action for waiting items).
  - `--explain` prints the full derivation (status, every `Blocked By` entry with kind and live state, refinement
    preconditions, wave, score components and what the item unblocks); `--order` groups by dependency wave; `--tracks`
    groups by subsystem; `--next` prints only the single highest-ranked `ready to start` item; `--ids` prints one id per
    line; `--field <name>` prints one field value per item; `--limit <n>` caps results.
  - `--json` emits a dedicated query JSON object starting with `"format": 1` and `"version": "<version>"` (leaving
    `build --json`'s `OV-D2` contract untouched), carrying counts, checkout context and structured item records (`id`,
    `kind`, `status`, `stage`, `title`, `reason`, `blockers`, `wave`, `score`, `unblocks`, `where`).
- **OV-D30** *(approved; settles OV-Q2; modified by OV-D44)* **Combined ready view.** Extends `OV-D29`:
  - **Combined default view:** when `ready` is called with no mode flag (`TC-D16`), render a single combined overview
    covering ready items, blocked items, waiting items, and `open` changes (one line per change: id, scope, title) with
    a versioned summary header showing counts across all four buckets so one command answers "what's next?" even when
    `ready: 0`. Explicit `--ready` renders the ready-only view of `OV-D29`.
  - **`--ai` guidance:** add an `--ai` option that prepends/includes a concise guidance header and next-step summary
    explaining what is happening in the current state (ready items to start or refine, items waiting on a person,
    blocked items, or open changes to review when `ready: 0`) and what the AI should do next. When combined with
    `--json`, attach that guidance under the top-level key `"ai"` with shape
    `{"state": "<short-state>", "summary": "<1-2 sentence explanation>", "next_steps": ["<action>", ...]}` (keeping
    `"format": 1` per `OV-D2`). (`P-C25`)
- **OV-D31** *(approved; modified by OV-D44, OV-D70)* **AI guidance refinements.** Refines `OV-D30`'s `--ai` guidance (`build_ai_guidance()`):
  - Never suggest running `dq-design ready --next` when the top `ready to start` item is already named in the guidance
    (or when the ready list is already present in the output), so the guidance does not invite an unnecessary second
    query.
  - When `waiting > 0`, include the non-zero breakdown by waiting action (`approve`, `answer`, `decide`, `review`,
    `close`) in the guidance summary/steps so an agent immediately knows what kinds of user action are pending without
    running a follow-up `ready --waiting` filter.
  - Phrase `next_steps` as direct, unambiguous instructions to answer the user from the current output (naming the top
    ready or in-progress item and any pending user actions), reserving follow-up commands (`--explain`, `--blocked`,
    `--waiting`, `--target`) for when the user asks to drill into a specific item or bucket.
- **OV-D32** *(approved; modified by OV-D44)* **Combined ready output is bounded.** Bounds the combined `ready` text output so it fits an agent's tool-output budget
  (`P-C27`). Extends `OV-D30`:
  - **Scope:** the cap applies to every combined `ready` text render (no mode flag, with or without `--ai`), not only
    `--ai`. Explicit single-section modes (`--ready`, `--blocked`, `--waiting`, `--next`, `--order`, `--tracks`,
    `--ids`, `--field`) stay unbounded unless `--limit` is passed.
  - **Section-aware budgets:** `Ready` and `Open changes` show up to 10 rows each; `Blocked` and `Waiting` show up to 3
    rows each plus a count summary. Section order is unchanged, but the header, the `--ai` guidance and the per-section
    summaries come first so that a tool buffer which truncates from the top still keeps the actionable lines.
  - **Overflow indicators:** a capped section header shows both counts (`Ready (10 of 61):`) and is followed by a
    `... N more (dq-design ready --<section>)` line naming the command that lists the rest. The `Waiting` section also
    carries the non-zero breakdown by action (for example `51 approve, 66 answer`), sharing the breakdown of `OV-D31`.
- **OV-D33** *(approved)* **Unbounded and explicit-limit output.** Unbounded and explicit-limit combined output (`P-C27`). Extends `OV-D32`:
  - `--all` is the single documented way to render every item of every section in combined mode (`--limit 0` is not
    accepted as an alias).
  - An explicit `--limit <n>` in combined mode overrides the section budgets of `OV-D32` with a uniform cap of `n` per
    section, and the same `N of M` and `... N more` indicators apply.
  - `--all` combined with `--limit` is a usage error.
- **OV-D34** *(approved)* **JSON of bounded output.** JSON for bounded combined output (`P-C27`). Extends `OV-D29` and `OV-D32`:
  - `ready --json` is not capped by default: machine consumers get the full item lists, as before.
  - Each section object carries `total`, `shown` and `truncated`, so a consumer can tell capped from full output; they
    are `total == shown` and `false` unless `--limit` was passed.
  - With an explicit `--limit <n>`, the section lists are sliced to `n` and `truncated` is set where items were omitted.
- **OV-D35** *(approved)* **Inline Markdown in the HTML page.** Inline Markdown in the HTML overview (`P-C28`). Extends `OV-D11`: every text the
  HTML page takes from the docs (the detail rows, the blocker and change tables, the deferred pages) is rendered as
  inline Markdown, not as plain escaped text, so emphasis (`*x*`, `**x**`) and code spans show as formatting and not as
  literal markers:
  - Raw HTML in the text stays visible as text (it is escaped), as in the copies of `OV-D11`.
  - A Markdown link keeps only its text, because a relative link in a doc does not work from the overview page.
  - Every defined id in the text, and inside a code span, is still a link to its definition (`OV-D8`, `OV-D11`).
  - An id nothing defines stays text.
- **OV-D36** *(approved; revised 2026-12-31)* **Detail row of an open record.** Refines `OV-D27` and `OV-D13`: a detail row of an open question, a proposed
  decision or a research topic that is still to do shows the design record item's id (a link to its definition, `OV-D11`) and its
  text, and no longer the path and line number of the file that holds it. The link says where the design record item is, so the path
  and line only used width, as the "Defined at" column of `OV-D13` did.
- **OV-D37** *(approved; settles P-C35 question 6; modified by OV-D44; revised 2026-12-31)* **Compact state per subsystem.** Extends `OV-D30` and `TC-D25`: the AI no longer reads
  `STATUS.md`, so `ready` gets a compact state per subsystem so that nothing is lost (`P-C35`). (1) The combined `ready`
  view and `ready --ai` list, for each subsystem that has work not yet done, its prefix, the percent of its implementation items that
  are done and the number of open implementation items, questions and proposed decisions, in the bounded budget of `OV-D32`.
  (2) `ready --json` carries the same figures under a new key, without removing or renaming one (`OV-D2`, `OV-D29`).
  (3) The figures come from the same model as the rollups of `STATUS.md`, so the two agree.
- **OV-D38** *(approved)* **Accepted changes warning color.** Extends `OV-D28` and `OV-D27`: in the HTML overview, a non-zero count in the
  `accepted` column of Changes gets the same light yellow warning background as a non-zero `open` count, because an
  accepted change is still work in progress that waits on someone to finish it. As for `open`, the highlight applies
  only to local rows (`tr.sub`), not rollup rows (`OV-D28`), and a zero cell is never highlighted. The legend of the
  overview names the accepted change among the yellow cells.
- **OV-D39** *(approved; settles P-C40 question 9)* **Goals in the overview.** The first version of goals (`MI-D21`) shows: each
  goal's progress (done out of total) and its next ready item, with `ready --target <goal id>`; for each goal, the
  open questions and proposed decisions holding it up, and the goals with nothing left to finish; a goals section in
  `STATUS.md` and the HTML overview, and a goals index like `changes.md`. Showing the chain that pulled an id into a
  goal as a query of its own, and listing the open work no active goal needs, are left for later.
- **OV-D40** *(approved; settles P-C41 questions 1, 3 and 4)* **CHANGELOG copy.** Adds to `OV-D11`, `OV-D22` and `OV-D23`: when
  the repository root holds a `CHANGELOG.md`, `build` renders it with the copies of the docs, as `CHANGELOG.md.html` in
  the copies folder. Only that file counts; there is no setting for another name or place. It is a copy like any other:
  every defined id in it links to its definition (`OV-D22`), it is rewritten only when stale (`OV-D12`) and removed when
  the file is gone. A link or path in a design doc that names it opens the copy, as between docs (`OV-D11`, `OV-D23`).
  A project without the file is unaffected.
- **OV-D41** *(approved; settles P-C41 question 2)* **Changelog link.** When the copy of `OV-D40` exists, the HTML overview has
  a "Changelog" link to it at the top of the page, under the title, opening in a new tab (`OV-D8`). Without a
  `CHANGELOG.md` there is no link. The deferred pages (`OV-D15`) and `STATUS.md` do not link to it.
- **OV-D42** *(approved; settles P-C43 question 4)* **Done goal shows no count.** The goals index (`OV-D39`) shows no done/total count
  for a `done` goal: the cell is empty, so work written since it was closed never reads as unfinished work of it.
- **OV-D43** *(approved; settles P-C66)* **Modifies links in copies.** The copies of the docs in the HTML overview (`OV-D11`) show a
  decision's `modifies` and `modified by` ids (`MI-D31`) as links to the decisions named, beside the decision.
- **OV-D44** *(approved; settles P-C67; modifies OV-D29, OV-D30, OV-D31, OV-D32, OV-D37; modified by OV-D45, TC-D78, OV-D46; revised 2026-12-31)* **Compact ready --ai text.** The text output
  of `ready --ai` is compact, because an AI reads it after every item and each extra line costs tokens. The text
  output without `--ai` and `ready --ai --json` (the `"ai"` key of `OV-D30`) are unchanged. In `--ai` text:
  - **One instruction.** The `AI guidance [state]: ...` line and the `next:` lines are replaced by one line,
    `AI Guidance: <instruction>`, with a single instruction that names at most one id. It is the first of these that
    applies: (1) something waits on a person: `Ask the user to <actions>` (the actions of `OV-D31`, no id);
    (2) there are open changes: `Present the open changes, and accept one`; (3) an implementation item is in progress:
    `Finish <id>`; (4) an item is ready to start: `Start <id>`; (5) an implementation item is ready to refine: `Refine <id>`;
    (6) only blocked items remain: `Nothing is ready. Resolve the blocker of <id>`, naming the blocker that most blocked
    items name; (7) nothing is left: `This target is done. Ask the user what to do next` (`Nothing is left. Ask the user
    what to do next` when there is no target, and `Check 'Done when:' and mark <target id> done` for a target with
    nothing left to implement that is not yet done). Waiting comes first even when items are ready, so that the user's
    part is done early and the user can go away while the rest is built. The id is the highest-ranked item of its kind.
  - **No follow-up hint.** The hint to run `--explain`, `--blocked`, `--waiting` or `--target` is dropped (`OV-D31`).
  - **No subsystems.** The per-subsystem state of `OV-D37` is not printed (it stays in `--json` and in the output
    without `--ai`).
  - **A flat list.** The section headings, the blank lines and the counts in them are dropped (`OV-D32`). Each item is
    one line starting with `- `, in the order ready, in progress, blocked, waiting, open changes, and its bracketed
    tag names the bucket (`[ready to start]`, `[blocked]`, `[waiting: approve]`, `[open change]`). The section budgets
    and the `... N more (<command>)` line of `OV-D32` stay, as `- ... N more (<command>)`.
  - **No wave.** The ready item's reason loses `wave <n>` (`OV-D29`); `unblocks <n>` and the rest stay.
  - **The target line** drops `, next: <id>` (the instruction names it): `target P-C66 (accepted): 3/6 done`.
- **OV-D45** *(approved; settles P-C69; modifies OV-D44; modified by TC-D95)* **Start in a subagent.** Refines instruction (4) of `OV-D44` in the text of
  `ready --ai`: it reads `Start <id> in a subagent` when all of these hold, and `Start <id>` otherwise. (1) The calling
  session's state (`TC-D64`, `TC-D66`) has `implement=loaded` and has no `implement-worktrees=loaded` (`TC-D69`): the
  plain implement guide is the one in use. (2) The caller is not in a subagent (`TC-D69` (3)). (3) The state has
  `implementing-change` or `implementing-goal`. (4) The query is a target view (`--target <id>`) and `<id>` is the value
  of one of those two keys. (5) Two or more items of the target remain: the ready items (ready to start, ready to
  refine and in progress) and the blocked items, not the waiting ones and not the open changes. (6) The calling agent is
  Claude Code or OpenCode, the two that get the `--scope` sentence (`TC-D66` (3)). When the state cannot be read there is
  no nudge and `ready` does not fail. The other instructions of `OV-D44`, `ready` without `--ai`, and `ready --ai
  --json` are unchanged.
- **OV-D46** *(approved; modifies OV-D29, OV-D44, TC-D78; modified by OV-D70; revised 2026-12-31)* **AI Guidance priority.** The `AI Guidance:` line of `ready --ai` and `ready --next`
  follow one priority over the types of work, and `--next` always returns the one item of the first row that has
  anything in scope. (1) *The rows.* The first row with something in scope decides; the rows are, in order:
  (1) *waiting on a person* (a proposed decision to approve, an open question to answer, a deferred decision to decide,
  an implementation item to review, a finished change or goal to close); (2) implementation items *in progress*; (3) implementation
  items and `todo` research topics *ready to start*; (4) implementation items *ready to refine*; (5) *open changes*;
  (6) *blocked* implementation items; (7) nothing is left. This moves open changes from second place of `OV-D44` to
  after all implementation work and before blocked implementation items; the rest of the order is that of `OV-D44`. (2) *The line.* Row 1: `Ask the user to <actions>` in the full view (the actions of `OV-D31`, no id), and
  `Ask the user to <action> <id>` under `--next`. Rows 2 to 4: `Finish <id>`, `Start <id>` (or `Start <id> in a subagent`,
  `OV-D45`) and `Refine <id>`. Row 5 without `--target`: `Ask the user to accept an open change` in the full view, which
  lists them, and with `Get the list via dq-design ready --ai --kind change` appended under `--next`. Row 5 with
  `--target`: `Ask the user whether to accept <id>`, an agent never accepts a change on its own. Row 6:
  `Nothing is ready. Resolve the blocker of <id>`, where under `--next` `<id>` is the top-ranked blocked implementation item and in
  the full view it is the item that most blocked implementation items name, as in `OV-D44`. Row 7 is as in `OV-D44`. (3) *`--next`.*
  `--next` returns one item, in the plain text, with `--ai` and in `--json`: row 1 the best waiting item (the order of
  `OV-D29`: approve, answer, decide, review, close, then the higher score, then the id), rows 2 to 4 the top-ranked item of
  the stage, row 5 with `--target` the open change with the lowest id in scope, row 6 the top-ranked blocked implementation item, and
  for row 5 without `--target` and row 7 no item. The line and the item come from the same row; there is no fallback
  list, which replaces (2) of `TC-D78`. (4) *`--target`.* Every row looks only inside the target's scope as `ready
  --target` scopes it (`TC-D10`); an open change is in scope only when the target is that change or a goal that holds it.
  (5) *Unchanged.* The `Next:` line of `check` (`TC-D22`), the order of the list under the line in the full view
  (`OV-D44`), `ready --json` without `--next`, the `ai` key of `OV-D30`, and the options and exit codes of `ready`.
- **OV-D47** *(approved; settles P-C42 questions 1, 2 and 3; modifies MC-D8)* **Links to another project's ids.** A cited `<project>-<id>` (`MI-D20`)
  of a project that has a `path` in `[projects]` (`MC-D7`) is a link to the id's definition in that checkout. (1) *Which
  files.* Only the HTML pages, which `build` writes under `target/` and which are not committed, may hold such a link,
  so they may hold a link made from a `[projects]` `path`. This narrows (7) of `MC-D8`: `STATUS.md`, the changes and
  goals indexes, the JSON and the other committed generated files still never hold a `path` or anything made from it.
  (2) *Where.* The links are made in the overview and the deferred pages (`OV-D15`) and in the HTML copies of the docs
  (`OV-D11`), wherever a `<project>-<id>` is shown. (3) *The target.* The link opens the id's anchor (`OV-D11`) in the
  HTML copy that the other project has built itself in its checkout, when that copy exists. When it does not, the link
  opens the other project's Markdown file that defines the id. When the id is not found there, or the project has only
  a `url`, the text stays plain, as before. (4) *Unchanged.* The finding for an id that is missing or superseded in the
  checkout (`CX-D20`), and the settings of `MC-D7`.
- **OV-D48** *(approved; settles P-C82 questions 1 and 2; modified by OV-D51, OV-D62, OV-D68)* **Spawned column.** Adds to `OV-D14`: in the table of open and accepted
  changes, in the HTML page and in `STATUS.md`, the Spawned column counts what is not pending and lists only what is.
  (1) *Not-pending.* A spawned id is not-pending exactly when `_is_id_finished` (`model/ready.py`) is true for it: a
  decision that is approved or superseded; a question that is settled, folded or dropped; a research topic that is done;
  an implementation item that is done or dropped; a change that is done, rejected or folded. Every other id is pending:
  an open or proposed id, a todo, blocked or in progress item, an open or accepted change, any deferred id, and an id
  that does not resolve, so a typo stays visible. The word is "not-pending", because "done" and "settled" already mean
  something narrower. (2) *The cell.* It reads `<n> not-pending` followed by the pending ids, in the order of the
  `Spawned:` line, for example `3 not-pending, TC-D85, TC-I73`. With nothing pending it reads `5 not-pending`. With
  nothing not-pending it is the plain list, with no `0 not-pending`. A change that spawned nothing shows an empty cell,
  as before. (3) *One rule.* A single helper splits the ids and both renderers use it. (4) *Unchanged.* The Spawned
  column of the Markdown table of every change (`changes.md`, `OV-D24`) lists every id; the JSON holds the full
  `spawned` list and no new field; an accepted change whose spawned ids are all not-pending is not highlighted
  (`ready` already says it can be closed).
- **OV-D49** *(approved; settles P-C83 question 2; modified by OV-D51)* **Blocked column.** Adds to `OV-D14`: a decision, a question, a research
  topic or a change tagged `blocked by` (`MI-D35`) gets its own column, so the amount of work that cannot start is visible, and is
  not counted in the column it came from (`proposed`, `open`, `todo`; a change, `open`). The overview's counts, the HTML and Markdown
  pages, the JSON and `--show-config` carry the counters `d_blocked`, `q_blocked`, `r_blocked` and `c_blocked`, and the detail row of
  a blocked item names its blockers. The "Implemented" percentage counts implementation items only and is unchanged.
- **OV-D50** *(approved; settles P-C84 question 3)* **Overview without git age.** With `[status] git_age = false` (`MC-D11`), the "Last
  change" and "Oldest waiting" columns are left out: the HTML has no such columns (so no amber cell from `stale_days`),
  and the JSON has no `last_change` key and no oldest waiting item. They are not shown empty. With the default `true`
  nothing changes.
- **OV-D51** *(approved; modifies OV-D48, OV-D49; settles P-C86 question 9)* **Questions group follows question words.** The Questions group of the overview follows
  the question words of `MI-D37` and the counters of `MC-D12`. (1) *Columns.* The group has four columns, in order:
  `done` (`q_done`), `todo` (`q_todo`), `later` (`q_deferred`) and `superseded` (`q_superseded`), in the HTML, the
  Markdown and the JSON; it had `settled`, `open` and `later`. The labels are the user's choice of 2026-12-16: the
  first letters `d`, `t`, `l` and `s` differ, as the narrow page of `OV-D7` needs, which `settled` and `superseded` would
  not (both start with `s`). (2) *JSON.* The keys `q_open` and `q_settled` are renamed `q_todo` and `q_done`, and
  `q_superseded` is added, so the `"format"` number of `OV-D2` becomes 2, and `CHANGELOG.md` says so (`TR-D5`). (3)
  *Waiting list.* The list of `ready` that said "open questions to answer" keeps its meaning and its place and says
  "todo questions to answer"; `ready` counts and the timing report use the new counter names. (4) *What stays.* The
  finding kinds that start with `settled` keep their names (`CX-D30`), so no baseline changes, and the clause
  `settles` of a decision keeps its name: a decision settles a question, which is then `done`. The guide and the
  conventions say "a question is done by a decision" where they said "settled by". `OV-D48` says a question that is
  done, superseded or dropped is not pending, and `OV-D49` counts a blocked question out of `todo`.
- **OV-D52** *(approved)* **Site mode.** Site mode (`P-C88`). `build --site <dir>` writes the pages as one self-contained folder that
  any static host serves. (1) *Layout.* The overview is `<dir>/index.html`; the four deferred pages and the folder of
  the HTML copies of the docs (`OV-D11`) sit beside it, and every link between them is relative, so the folder works
  from any path and from a `file:` open. `<dir>/.nojekyll` is written, which GitHub Pages needs and nothing else
  minds. (2) *Nothing tracked is written.* In site mode `build` writes nothing outside `<dir>`: `STATUS.md`, the
  changes index and the goals index are left as they are, and the checks of `build` still run on the tree as it is, so
  `check --strict` and the site build can run in one job without a dirty checkout. (3) *The default build is
  unchanged.* Without `--site` the pages stay at `[output] html` with the names of `OV-D11` and `OV-D15`. (4) *Stale
  folder.* A file in `<dir>` that the run did not write is removed, as the copies are (`OV-D12`), so a renamed doc
  leaves no page behind.
- **OV-D53** *(approved)* **No cross-project links in site mode.** In site mode a cited id of another project (`OV-D47`) is plain text, with no link. The links
  of `OV-D47` hold a path of the local checkout, which does not exist on a published site, and a base URL per project
  is not added until it is wanted (`P-C88`). Without `--site` the links are as they are.
- **OV-D54** *(approved)* **Site mode refuses a shallow clone.** Site mode refuses to build the age and heat columns from a shallow clone (`P-C88`). When
  `[status] git_age` is on (`MC-D11`) and the repository is shallow (`git rev-parse --is-shallow-repository`), `build
  --site` stops with a message that names the fix (a full fetch, `fetch-depth: 0` on GitHub) and the setting that turns
  the columns off (`OV-D50`); it does not print ages computed from a truncated history. With `git_age` off, or a full
  clone, nothing changes.
- **OV-D55** *(approved)* **Changes counted as superseded.** The Changes group of the overview counts `superseded` where it counted
  `folded into` (`P-C90`). The column is called `superseded`, as for questions (`OV-D51` (1)); the first letters of
  the columns of the group must still differ for the narrow page of `OV-D7`, which is checked when the item is
  built. The JSON key follows the counter, which is a change of the `"format"` number of `OV-D2` if a key is
  renamed, and `CHANGELOG.md` says so (`TR-D5`). A blocked change is counted as before.
- **OV-D56** *(approved)* **Changes sorted by number.** Adds to `OV-D14` (`P-C107`): the open and accepted changes listed below the table, in the HTML
  page and in `STATUS.md`, are sorted by the number of the change id, ascending, so `P-C20` comes before `P-C107`. The key is
  the number read from the id (`<project prefix>-C<number>`), compared as a number, with the year folder of the file
  and the id as tie-breaks; the id's prefix is never part of the order. The sort is made where the two renderers build
  the list. The model's list of changes, the JSON (`OV-D2`), the changes index of `OV-D24` and the deferred page of
  `OV-D15` keep the order they have; they are changed only if they show the same fault.
- **OV-D57** *(approved)* **Overview files written whole.** Every generated overview file is written whole or not at all (`P-C105`). `build` writes the
  text to a temporary file in the same folder and renames it over the target (`os.replace`, as `state.py` does for the
  notify state), so a reader, or a page that reloads itself (`OV-D19`), never finds the file missing or half written.
  The rule covers `design-overview.html`, the deferred pages of `OV-D15`, `STATUS.md`, the changes index, the HTML
  copies of `OV-D12` and the other files `build` writes. On Windows a rename over a file a viewer holds open can fail
  with a sharing violation: the write retries briefly, and when the rename still fails it falls back to writing the
  target in place. The page script of `OV-D19` is not changed: a reload that fails is left to a manual reload. The
  research into what removed `design-overview.html` is not recorded.
- **OV-D58** *(approved; settles P-C108 questions 1, 2, 3, 4 and 5)* **Page icon.** The generated HTML pages carry an icon (`P-C108`). (1) *Where
  it is found.* `[output] icon` in `dq-design.toml` is a path relative to the repository root. Its default is
  `<docs>/favicon.svg` (here `design/favicon.svg`, following `[project] docs`). When the setting is not given and the
  default file is absent, the pages carry no icon, as before, and no finding is raised. An empty value turns the icon
  off even when the default file exists. A path that names a missing file, or a file of another type, stops the run with
  a config error. (2) *Types.* `.svg`, `.png` and `.ico`; the MIME type of the link comes from the extension. (3) *How it
  reaches the pages.* The bytes are embedded in each page as a `data:` URI in `<link rel=icon>`, so a page works on its
  own from `file://`, from a static host (`build --site` copies no extra file) and when a single page is copied. An icon above 16 KB is a config error that names the size. This covers `design-overview.html`, the deferred
  pages of `OV-D15` and the HTML copies of `OV-D12`. (4) *Stale copies.* The icon bytes go into the hash of the first
  line of each copy, so an edited, added or removed icon makes the copies stale and they are rewritten. (5) `init` only
  mentions the setting; it writes no icon.
- **OV-D59** *(approved; modified by MI-D50, OV-D60)* **Overview leads to the archive.** The overview leads to the archive of superseded and dropped decisions (`MI-D48`, `P-C115`).
  (1) *The stub links to its entry.* In the HTML copy of a `design.md` (`OV-D11`), the text `Archived: see archive.md.`
  of a stub is a link to the entry of that id in the copy of `archive.md`, which is written like any other copy and
  carries an anchor on each `## <id>` heading, as the definition of an id does. (2) *Citations go to the stub.* A
  citation of an archived id links to the stub in `design.md`, as every id links to its definition (`OV-D11`); the
  reader sees `superseded by` first and follows the link of (1) for the full text. (3) *The archive page.* With the
  HTML page, `build` writes `design-overview-archive.html` next to it, as for the pages of `OV-D15` (named after the
  page, in its icon and style, rewritten only when stale), listing every archived decision grouped by layer and
  subsystem: its id (a link to the stub), its tag text, the superseding decision as a link, and a link to the full
  entry. Superseded and dropped decisions are both listed, and the page says so when there are none. (4) *The way in.*
  In the table of the HTML overview, a non-zero count of superseded decisions links to this page, as the "later"
  counts link to the pages of `OV-D15`; the page lists every subsystem, so the link is the same from every row. (5)
  *The other outputs.* `STATUS.md` has a plain relative link to each subsystem's `archive.md` in the subsystem table's
  place of the decisions, written only for a subsystem that has one; the JSON has the archive path (`archive`, or
  `null`) of each subsystem, and the `"format"` number of `OV-D2` is raised if a key is added to an existing object,
  with `CHANGELOG.md` saying so (`TR-D5`). (6) *Release.* `CHANGELOG.md` has the one entry of `P-C115`.
- **OV-D60** *(approved; modifies OV-D59)* **Added key keeps the JSON format.** An added key never raises the JSON `"format"` number (`OV-D2`, `P-C115`). In
  `OV-D59` (5), the `archive` key of each subsystem is an added key, so `"format"` stays 3 and `CHANGELOG.md` says that
  the key was added; the clause that raises the number for a key added to an existing object does not apply.
- **OV-D61** *(approved; modifies OV-D11)* **The HTML copies break the line after a title.**
  In the HTML copy of a design file, the text of a decision, question or research topic starts on a new line after its
  title (`P-C127`). Adds to `OV-D11`; the rest of it stands.
  1. *Rule.* A line break follows the title of `MI-D54` in the rendered list item, whether the source puts the text on
     the next line (`MI-D55`) or on the same line. The anchor of the id stays on the list item.
  2. *Not changed.* `STATUS.md`, the overview page and its lists print the title alone, as before (`OV-D17`), and the
     Markdown files themselves are not rewritten.
- **OV-D62** *(approved; modifies OV-D48; modified by OV-D68; revised 2026-12-31)* **The Spawned column says done.**
  In the Spawned column of the table of open and accepted changes, the count of spawned ids that are not pending reads
  `<n> done`, not `<n> not-pending`, because "not-pending" is a confusing turn of phrase. The rest of `OV-D48` stands.
  1. *The cell.* `3 done, TC-D85, TC-I73`; with nothing pending `5 done`; with nothing done the plain list, with no
     `0 done`.
  2. *Meaning.* "done" here still means exactly what `OV-D48` calls not-pending (`_is_id_finished`): an approved or
     superseded decision, a settled, folded or dropped question, a done research topic, a done or dropped implementation item, a done,
     rejected or folded change. It is a label, not the status word `done`.
  3. *Where.* The HTML overview and `STATUS.md`, which share one helper; the other outputs are unchanged.
- **OV-D63** *(approved; modified by OV-D64, OV-D66, OV-D67)* **Live overlay on the overview page.**
  The HTML overview shows what runs in other worktrees as an overlay (`P-C130`); it changes no status word and no count.
  1. *Script.* The page loads `live-status.js` from its own folder with a classic `<script src>`, whose `onerror` does
     nothing (a `file:///` page cannot fetch a data file). The reload of `OV-D19` reads it again every 15 seconds. Without
     scripts or the file the page is as it was. Only the overview page has it, not the deferred pages, the HTML copies,
     `STATUS.md`, the JSON or site mode (`OV-D52`).
  2. *File.* `window.DQ_LIVE = {"format": 1, "updated": ..., "entries": {...}}`, an entry per item id with `state`
     (`reserved`, `started`, `done`, `ended`, `aborted`), `holder`, `worktree`, `branch`, `target`, `since`, `updated`.
     It sits beside the page, in a folder git ignores (`target/` by default); the tool edits no `.gitignore`.
  3. *Display.* A strip of active runs (a line per worktree: branch, holder, target, items done of started, ages, outcome,
     reserved ids); an id is highlighted when `started`, struck through when `done`, muted when `ended` or `aborted`,
     with a tooltip; a progress mark on a change or goal row; a count badge on a subsystem row; a freshness line; an
     entry older than `[live] stale_minutes` (`TC-D127`) is grey with "no news for N min".
- **OV-D64** *(approved; modifies OV-D19, OV-D63; modified by OV-D65)* **The reload shows no flicker.**
  The 15-second reload of the overview page (`OV-D19`) paints the finished page, not a plain one that then changes
  (`OV-D63`).
  1. *Hold.* A script in the head puts a class on the root element, and CSS under it hides the body (`visibility`, so
     the layout is kept). A viewer that runs no scripts never gets the class and shows the page at once.
  2. *Reveal.* The scripts at the end of the page (the live overlay, the reopened detail rows, the narrow column
     headers) run first, and the last of them removes the class, also when one of them failed. A timer of one second
     removes it too, so a failed script or a missing `live-status.js` never leaves the page hidden.
  3. *Scope.* The deferred pages (`OV-D15`) have no overlay and are unchanged. The reload, `sessionStorage` and the
     overlay stay as `OV-D19` and `OV-D63` say.
- **OV-D65** *(approved; modifies OV-D19, OV-D64)* **The refresh swaps a hidden frame.**
  The overview page refreshes without navigating, so a `file:///` page shows no blank frame between two pages.
  1. *Shell.* Where scripts run, the page does not call `location.reload()`. Every 15 seconds it adds a hidden
     `<iframe>` of its own file, with `#frame` in the URL, and when that frame has loaded and revealed itself
     (`OV-D64`) it shows it and removes the old frame in one step. The first frame replaces the page's own content.
  2. *Frame.* A page whose URL has `#frame` draws as the page does (`OV-D63`), makes no frame and does not reload. It
     tells the shell by `postMessage` its content height and the ids of its open detail rows, on load and on each toggle.
  3. *State.* The shell sizes the frame to that height, so the scroll stays in the shell's window. It keeps the open
     ids in `sessionStorage` as `OV-D19` says and passes them in the hash of the next frame, which reopens them (a frame
     of a `file:///` page cannot read the shell's storage).
  4. *Fallback.* A frame not loaded after 10 seconds is dropped and the old one stays until the next refresh. A viewer
     that runs no scripts, and the deferred pages (`OV-D15`), are unchanged.
- **OV-D66** *(approved; modifies OV-D63; modified by OV-D67)* **The strip has one line per holder and branch and names what is in progress.**
  The strip of `OV-D63` (3) says what is in progress, with one line per holder and branch, not per worktree.
  1. *Lines.* The entries with a target are grouped by holder and branch, and each group is one line, however many
     runs it has had. An entry whose id is a target (a change or goal claimed by hand) joins its group. An entry with
     no target is on no line.
  2. *Line.* `▶ in progress: <target> → <started ids> · <N> of <M> items done · <holder> · <branch> · run <age> · last
     event <age>`. Only the started items are named, never the finished or waiting ones; several targets with a started
     item are joined by `;`. The target is shown once when it is the item. N and M count the items (started and done) of
     the targets shown, not the targets. The run age is since their oldest entry, the last event is the group's newest.
     A stale line stays grey with `no news for N min`. The worktree is in the tooltip only. Every id on a line, the
     reserved ones too, is a link to where the page's other links to that id go (plain text when the page has none),
     and has the highlight of its state, green when started.
  3. *No item in progress.* A group with no `started` entry says `no item in progress`, `ended` or `aborted` in place of
     `▶ in progress`, names its newest target, and is faded to half strength. It is hidden once its last event is older
     than `[live] stale_minutes`.
  4. *Reserved.* One line `reserved: <ids>` of the entries newer than `stale_minutes`, the newest 6 named and the rest
     as `+N items`, whose tooltip lists every id.
  5. *Summary.* The freshness line adds `· N items in progress` (all runs, started entries) or `· nothing in progress`.
  6. *Colour.* Work in progress is a light, pastel green (about `#d8f3dc`, with a border of about `#74c69d`), not the
     yellow of `OV-D63` (3): the highlight of every started id, on the page and in the strip, and the left border of the
     strip while an item is in progress. A tooltip stays as `OV-D63` (3) says.
  7. *Unchanged.* The file, the marks on ids, the progress mark, the subsystem badge, the page without the file or without
     scripts, and the other pages.
- **OV-D67** *(approved; modifies OV-D63, OV-D66; modified by OV-D68)* **The strip counts the items of the target, not the live entries.**
  `N of M items done` of the strip (`OV-D66` (2)) and `N of M in a worktree` of the progress mark (`OV-D63` (3)) count the
  items that the target spawned, not the live entries, because an item has an entry only once it was reserved or started
  (`P-C131`).
  1. *Total.* M is the number of items that the target spawned and that are not `dropped`. For a change these are the
     items in its `Spawned:` list; for a goal they are the items of all its changes, summed.
  2. *Done.* N is the number of those items that are `done` when the page is built, raised by every one of them whose live
     entry says `done` and that the page does not yet show as done (an item finished in a worktree and not merged yet).
     An item that is `dropped` is in neither number, whatever its live entry says.
  3. *Build.* The page carries, for each change and goal that has items, the ids of its non-dropped items and the ones
     that are done, so that the script counts the ids, not the entries. A page with no such data for a target (a page
     built before this decision) counts the live entries as `OV-D66` (2) did.
  4. *Unchanged.* The hand-off line of `TC-D97` (4) and its count (a dropped item stays in that one; it is not
     `OV-D67`'s to change), the rest of `OV-D63` and `OV-D66`, and the page without the file or without scripts.
- **OV-D68** *(approved; settles P-C134 question 4; modifies OV-D15, OV-D48, OV-D62, OV-D67)* **Deferred until in the overview.**
  The overview shows a deferred record that names what it waits for and one that can be revisited (`MI-D56`), and
  does not count a deferred record that a change spawned (`MI-D57`).
  1. *Pages.* An entry of a page of deferred records (`OV-D15`) whose tag has the clause shows "until `XX-Qn`" with each
     id linked and its current status, and "can be revisited" when the record is revisitable (`MI-D56` (3)); the
     entries that can be revisited come first in their group.
  2. *The overview.* A line below the table, "To revisit:", lists the revisitable records with their ids linked; it is
     absent when there are none. The Markdown and the HTML overview share one helper, and `--json` carries the same
     records (`MI-D56` (4)). The "later" counts do not change.
  3. *Spawned column.* A deferred spawned id is neither done nor pending: it is left out of the cell and of the count
     (`OV-D48` (1) says that any deferred id is pending, and `OV-D62`'s count of done ids does not include it). The
     Markdown table of every change (`changes.md`) still lists every id.
  4. *Strip.* M of `OV-D67` (1) is the number of items that the target spawned and that are neither `dropped` nor
     `deferred`; N does not count a deferred one.
- **OV-D70** *(approved; settles P-C134 question 4; modifies OV-D31, OV-D46; revised 2026-12-31)* **`revisit` replaces `decide` among the waiting actions.**
  A deferred record whose `until` records have all left `deferred` is revisitable (`MI-D56` (3)) and is listed in the
  `revisit` section, not in the waiting queue, so the waiting action `decide` (`MI-D18`) no longer exists.
  1. *Actions.* The waiting actions are `approve`, `answer`, `review` and `close`. The breakdown of `ready --ai`
     (`OV-D31`) names only these, each when non-zero, and the `revisit` records are counted in a part of their own
     (`MI-D56` (4)), not as a waiting action.
  2. *Next-work choice.* Row 1 of `OV-D46` (1), waiting on a person, no longer holds "a deferred decision to decide": it
     is a proposed decision to approve, an open question to answer, an implementation item to review, and a finished change or goal to
     close. A revisitable record is not in any row of the choice.
  3. *`--next`.* The order of the best waiting item in `OV-D46` (3) is approve, answer, review, close, then the higher
     score, then the id. `--next` never returns a revisitable record.
  4. *Unchanged.* The rest of `OV-D31` and `OV-D46`, and the `revisit` section of `ready` and the "To revisit:" line
     of the overview (`OV-D68` (2)).
- **OV-D71** *(approved; settles P-C135 questions 1, 2, 3 and 4; modifies OV-D14)* **Blocked changes are listed.**
  The changes listed below the table of `OV-D14`, in the HTML page and in `STATUS.md`, are the open, accepted and
  blocked ones; the deferred ones are still left out (`OV-D15`).
  1. *Heading.* "Changes: open, accepted and blocked", in both outputs.
  2. *Status.* The status column of a blocked change reads `blocked`.
  3. *First sentence.* The description of a blocked change starts with `Blocked on <id>, <id> and <id>.`, the bare ids of
     its `Status: blocked; by ...`, and then holds the description the other changes show.
  4. *Order and columns.* The sort of `OV-D56` and the Spawned column of `OV-D48` and `OV-D62` apply to the blocked
     changes as to the others, with no separate group.
  5. *Unchanged.* The JSON (`OV-D2`), which already lists every change with its status, and the changes index of `OV-D24`.

## Questions

- **OV-Q1** *(done; by OV-D29)* **JSON shape of ready.** Does `ready --json` reuse the overview's `OV-D2` key set or define its own
  query JSON shape? `OV-D29` proposes a dedicated query JSON shape starting with `"format": 1` and `"version"` so
  `reason`, `stage`, `wave` and `score` are carried cleanly without altering `build --json`'s contract (`P-C19`).
- **OV-Q2** *(done; by OV-D30)* **Key for AI guidance in JSON.** What exact top-level key name and structure should `ready --ai --json` use for the AI
  guidance/summary (for example, `"ai": {"state": ..., "summary": ..., "next_steps": [...]}` vs `"guidance": {...}`)?
  (`P-C25`)

## Research

- **OV-R1** *(done; findings research/OV-R1-log4brains.md)* **Log4brains.** Log4brains publishes Markdown decision records as a searchable static site
  with a timeline. Find out what dq-design could learn from it: a `new` command that allocates the id and tag word, a
  `rejected` decision word kept as a record, and search that works without scripts.
- **OV-R2** *(done; findings research/OV-R2-adrscope.md)* **adrscope.** adrscope is a Rust CLI that validates structured MADR records and renders a
  self-contained HTML viewer with faceted filters and a relationship graph. Find out what dq-design could learn from it:
  the single-file viewer, a filter panel, and a graph of the links the design already parses.
- **OV-R3** *(done; findings research/OV-R3-adr-viewer.md)* **adr-viewer.** adr-viewer is a Python CLI that renders a directory of Markdown ADRs into
  one HTML page with statuses and relationship links. Find out what dq-design could learn from it: an `amended by`
  relation, a decision-log page, and status roles drawn in the rendered copies.
- **OV-R4** *(done; findings research/OV-R4-adr-tool.md)* **adr-tool.** adr-tool (npm, dormant) writes MADR decision files and appends each to a
  README index. Find out what dq-design could learn from it: a generated block inside a hand-kept README, creating a
  record and its index line in one step, and a `next-id` query.
- **OV-R5** *(todo)* **LinearB.** LinearB is a commercial engineering intelligence tool (about $29 to $59 per contributor a month)
  that reports delivery metrics and AI usage. Find out what dq-design could learn from it: its delivery metrics as the
  nearest analogue to the overview's rollups (`P-C20`).
- **OV-R6** *(todo)* **Jellyfish.** Jellyfish is a quote-only engineering intelligence tool (about $30,800 for 15 seats) that reports
  delivery metrics and AI usage. Find out what dq-design could learn from it: its rollups and how it presents them
  (`P-C20`).
- **OV-R7** *(todo)* **Faros.** Faros is a commercial engineering intelligence tool (quote, or about $15 per user a month) that
  reports delivery metrics and AI usage. Find out what dq-design could learn from it: its rollups and how it presents
  them (`P-C20`).
- **OV-R8** *(todo)* **Swarmia.** Swarmia is a commercial engineering intelligence tool (about $45 per developer a month) that
  reports delivery metrics and AI usage. Find out what dq-design could learn from it: its rollups and how it presents
  them (`P-C20`).
- **OV-R9** *(todo)* **DX.** DX is a commercial engineering intelligence tool that reports delivery metrics and AI usage. Find
  out what dq-design could learn from it: its rollups and how it presents them (`P-C20`).
- **OV-R10** *(todo)* **Haystack.** Haystack is a commercial engineering intelligence tool that reports delivery metrics. Find out
  what dq-design could learn from it: its rollups and how it presents them (`P-C20`).
- **OV-R11** *(todo)* **Waydev.** Waydev is a commercial engineering intelligence tool that reports delivery metrics and AI usage.
  Find out what dq-design could learn from it: its rollups and how it presents them (`P-C20`).
- **OV-R12** *(todo)* **Mintlify.** Mintlify is a commercial docs hosting product that publishes documentation only, with no design
  model. Find out what dq-design could learn from it: how it publishes and searches Markdown, against the HTML copies of
  the docs (`P-C20`).
- **OV-R13** *(todo)* **GitBook.** GitBook is a commercial docs hosting product that publishes documentation only, with no design
  model. Find out what dq-design could learn from it: how it publishes, versions and searches Markdown (`P-C20`).
- **OV-R14** *(todo)* **ReadMe.** ReadMe is a commercial docs hosting product that publishes documentation only, with no design
  model. Find out what dq-design could learn from it: how it publishes and keeps docs current (`P-C20`).
- **OV-R15** *(todo)* **Read the Docs.** Read the Docs is a docs hosting product that publishes documentation only, with no design model.
  Find out what dq-design could learn from it: how it builds and versions docs from files in git (`P-C20`).
