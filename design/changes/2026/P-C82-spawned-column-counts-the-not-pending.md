# P-C82 The overview's Spawned column counts what is not pending and lists only what is

Summary: P-C82 Status: done Scope: OV Desc: in the overview's table of open and accepted changes, the Spawned column shows a "not-pending" count and then lists only the spawned ids that are still pending, instead of listing every spawned id.

- *Created:* 2026-12-16
- *Spawned:* `OV-D48`, `OV-I38`
- *Outcome:* The Spawned column of the open and accepted changes shows `<n> not-pending` and the pending ids (`OV-D48`,
  `OV-I38`).

Raised by the user on 2026-12-16. The "Changes: open and accepted" table in the overview (`output/html.py`, and the
matching table in `output/markdown.py`) shows every id in a change's `Spawned:` line. For a change with many spawned
ids that buries the few that still need attention. The user wants a count of what no longer waits on anyone, followed
by the ids that do.

What the user decided on 2026-12-16 (to be recorded as a decision when the change is accepted):

- **Not-pending is `_is_id_finished`.** An id is "not-pending" exactly when `_is_id_finished` in `model/ready.py`
  returns true for it: a decision that is approved or superseded; a question that is settled, folded or dropped; a
  research topic that is done; an implementation item that is done or dropped; a change that is done, rejected or
  folded. Everything else is pending: an open or proposed id, a todo, blocked or in progress item, an open or accepted
  change, any deferred id, and an id that does not resolve (so a typo stays visible). The word is "not-pending" because
  "done" and "settled" already mean something narrower.
- **The cell reads as a label and then the pending ids**, for example `3 not-pending, TC-D85, TC-I73`. When nothing
  is pending it reads `5 not-pending`. When nothing is not-pending it is the plain list, as today, with no
  `0 not-pending` prefix.
- **Where.** The table of open and accepted changes in the HTML overview and in `STATUS.md`. The second Spawned column,
  in the Markdown table of every change (`output/markdown.py`, the one that includes done changes), keeps listing every
  id. The JSON keeps the full `spawned` list.

What changes in the code. One helper splits a change's spawned ids into the not-pending count and the pending ids, using
`_is_id_finished` (made public or moved so the renderers can import it), and both renderers call it, so they cannot
disagree. A change to the overview's output goes in `CHANGELOG.md` (`TR-D5`). The overview design
(`design/output/overview/design.md`) is checked for a decision that already defines this column.

## Questions to settle when accepted

1. *(settled by OV-D48)* Does the JSON gain the count and the pending list as extra fields beside `spawned`, or stay as
   it is? (Answered 2026-12-16: stays as it is.)
2. *(settled by OV-D48)* Is an accepted change whose spawned ids are all not-pending highlighted in the table, since it
   is ready to be closed? (Answered 2026-12-16: no highlight.)
