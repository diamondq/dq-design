# P-C28 Tidy the expandable detail rows in the overview

Summary: P-C28 Status: done Scope: OV Desc: The expandable detail rows of `design-overview.html` drop the redundant path and line number and render inline Markdown instead of showing raw asterisks.

- *Created:* 2026-12-09
- *Spawned:* `OV-D35`, `OV-D36`, `OV-I25`
- *Outcome:* The HTML overview renders inline Markdown in the docs' text, with ids still linked (`OV-D35`), and the detail rows of open questions, proposed decisions and research topics no longer show the path and line number (`OV-D36`). Built as `OV-I25`; the `CHANGELOG.md` notes it.

Raised by the user on 2026-12-09 after looking at the expandable sections in `design-overview.html`.

## Problems observed

1. **Redundant path and line number.** The expandable section still shows the path and line number of the file that holds the item. Now that the item's ID is a hyperlink to its definition, this is not needed and wastes space.
2. **Unformatted Markdown.** The detail text shows literal Markdown, such as `*...*` asterisks. `ids_html()` in `src/dq_design/output/html.py` (used for the detail rows) only HTML-escapes the raw text and turns design IDs into links; it does not render inline Markdown. Seen with dq-design 0.3.3 in a consuming repository, in `target/design-overview.html`.

## Proposed direction

- Remove the path and line number from the expandable detail rows (keep the hyperlinked ID).
- Render inline Markdown (emphasis, code spans, links) in the detail text, or at least strip the emphasis markers, while keeping the ID linking and HTML escaping safe. `markdown-it-py` is already a dependency (`TR-D13`), so no new dependency is needed.
- Add tests that cover both: no path/line in the detail row, and `*text*` coming out as emphasis (not literal asterisks).

## Questions to settle when accepted

1. *(settled by `OV-D35`)* Render full inline Markdown, or strip the markers to plain text?
2. *(settled by `OV-D35`)* Should the same treatment apply to every place `ids_html()` is used (summary cells, tooltips), or only the detail rows?
3. *(settled by `OV-I25`)* A change to the HTML output goes in `CHANGELOG.md` (`TR-D5`) when it is done.

The path and line number (problem 1) is `OV-D36`.
