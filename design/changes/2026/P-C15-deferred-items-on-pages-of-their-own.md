# P-C15 Deferred items on pages of their own

Summary: P-C15 Status: done Scope: OV Desc: Deferred changes, questions, research and decisions each get a page of their own, linked from the "later" columns, instead of sitting in the overview's Changes section.

- *Created:* 2026-12-06
- *Spawned:* `OV-D14`, `OV-D15`, `OV-I10`
- *Outcome:* `build` writes `design-overview-deferred-changes.html`, `-questions`, `-research` and `-decisions` next
  to the overview, grouped by layer and subsystem. The later headers and the top and layer rows' counts link to
  them, and a subsystem's count opens a list of its entries. The Changes section lists only open and accepted
  changes, and `STATUS.md` lists no deferred item.

Raised by the user on 2026-12-06. What was asked for:

- The overview's Changes section ("Changes: open, accepted and deferred") no longer lists deferred changes.
- A separate generated HTML page for each kind that can be deferred: changes, questions, research and decisions, one
  page each, listing that kind's deferred items.
- The header of each "later" column (C later, Q later, R later, D later) links to its page.
- In a subsystem row, a "later" count above zero becomes an expandable list of the items, like the "C open" count's,
  and each item links to its entry on the generated page.
- In a layer row, the "later" count links to the part of the page that covers that layer.

Answered by the user on 2026-12-06:

- `STATUS.md` drops deferred items: its Changes section lists only open and accepted changes, its "later" counts stay
  plain numbers, and there are no Markdown copies of the deferred pages.
- The top row's ("All of ...") "later" count links to the start of that kind's page. The changes page has a "Project"
  section first, for the deferred changes scoped to the project, which belong to no layer.
- An entry that names what reopens it ("deferred until MI-Q1") shows it, with the id linked and that item's current
  status, on the page and in the subsystem's expandable list.

## Questions to settle when accepted

None.
