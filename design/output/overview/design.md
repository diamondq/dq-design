# Overview

*Depends on:* `MI`, `MC`, `CX`, `CR`.
*Used by:* `TC`.

The status overview built from the model (`src/dq_design/build_overview.py`: `build`, `render_html`, `render_markdown`,
`render_json`).

## Decisions

- **OV-D1** *(approved 2026-12-06)* One model, three renderings: an HTML page, a Markdown file (`STATUS.md` in the docs
  folder, generated and never edited by hand; a stale one is a finding) and JSON.
- **OV-D2** *(approved 2026-12-06)* The JSON starts with `"format": 1`. A removed or renamed key, or a changed meaning,
  raises the number; an added key does not.
- **OV-D3** *(approved 2026-12-06)* The project name in the titles and the root row is `--name`, else `[project] name`,
  else the name of the root folder.
- **OV-D4** *(approved 2026-12-06)* The super columns are, in order, Changes, Questions, Research, Decisions,
  Implementations. Changes has at least the columns open, accepted, done, deferred and rejected; folded changes are
  counted without a column of their own.
- **OV-D5** *(approved 2026-12-06)* Change counts roll up like every other column: a row counts the changes of its
  scope and of every row under it, and a layer row and the top row show `total (own)`, own being the changes scoped to
  that row itself.
- **OV-D6** *(approved 2026-12-06)* The open, accepted and deferred changes are listed below the table.
- **OV-D7** *(approved 2026-12-06)* The HTML page uses the full window width. When the table is still wider than the
  window, the column headers shrink to their first letter with the name as a tooltip; for that, two column labels
  are "later" (deferred) and "cancelled" (dropped). The status words and JSON keys are unchanged.
- **OV-D8** *(approved 2026-12-06)* In the HTML page, every link that leads to another file (a subsystem's design
  file, its implementation file, a change file) opens in a new tab (`target="_blank" rel="noopener"`), so the overview
  is never navigated away from. Links within the page (the toggles that show a cell's items) are unchanged.
- **OV-D9** *(superseded by OV-D10)* In the HTML page, every id of a decision, question, research topic, implementation
  item or change that the docs define is a link to where it is defined, wherever it appears (lists, tables and the
  text of descriptions), opening in a new tab (`OV-D8`). The link scrolls to the definition with a text fragment
  (`#:~:text=`, with `-` written `%2D`): `**XX-Dn**` for a decision, question or research topic, `Summary: XX-In`
  for an item, which only the definition contains; a change links to its file. An id that nothing defines stays text.
- **OV-D10** *(approved 2026-12-06)* Replaces `OV-D9`, whose text fragments Chromium browsers ignore in plain-text
  files. With the HTML page, `build` writes an HTML copy of every docs file the page links to, in a folder next to the
  page named after it (`design-overview.files/`, the file's path inside it with `.html` added; the folder is rewritten
  on each build). A copy is the file's text unchanged in a `<pre>`, with an anchor named after each id on the line
  that defines it: a decision's, question's or research topic's `- **XX-Dn**` line, an item's heading. Every link of
  the page to a file opens its copy, in a new tab (`OV-D8`). Every id of a decision, question, research topic,
  implementation item or change that the docs define is such a link wherever it appears (lists, tables, the text of
  descriptions), to `#<id>` in the copy (a change to its copy). An id that nothing defines stays text.
