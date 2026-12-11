# P-C39 Handle dropped implementation items in the coverage checks

Summary: P-C39 Status: open Scope: project Desc: A dropped implementation item must not have to stay in its subsystem's Coverage table, must not count as covering a decision, and the other checks must treat it consistently.

- *Created:* 2026-12-10
- *Spawned:*
- *Outcome:*

Found in the financial-modelling project on 2026-12-10 and passed on by the user. The item `PS-I3` was dropped and its work moved into `DL-I1` in another subsystem. `build --strict` then failed with:

`check[coverage-mismatch]: PS-I3 covers PS-D1, but the Coverage table of design/spreadsheet/implementation.md does not list it`

To get a clean build, the project had to keep the row `PS-D1 | PS-I3 | ps_d1_*` in the spreadsheet Coverage table although `PS-I3` is dropped, and add `PS-D1 | DL-I1` to the loading table. The spreadsheet table now says a dropped item covers `PS-D1`, which is misleading.

What the change should settle:

1. A dropped item should not have to appear in its subsystem's Coverage table, and the `coverage-mismatch` check should skip it.
2. A dropped item should not count as covering a decision. A decision whose only coverage is a dropped item should be reported as uncovered.
3. Check whether an item may cover a decision from another subsystem (`DL-I1` now covers `PS-D1` and the build accepted it), and say so in the conventions if it is allowed.
4. Check whether other checks treat dropped items wrongly: `Depends on items`, `Blocked By`, test names, deliverables.

Not known yet: nobody has read the checker code for this, so the current behaviour may be deliberate.

## Questions to settle when accepted

1. *(open)* Is the current `coverage-mismatch` behaviour for a dropped item deliberate? If it is, what is it for?
2. *(open)* Does a decision covered only by a dropped item become uncovered, and which finding reports it?
3. *(open)* May an item cover a decision of another subsystem, and does the Coverage table of the decision's subsystem or of the item's subsystem list it?
4. *(open)* How do the checks on `Depends on items`, `Blocked By`, test names and deliverables treat a dropped item, and which of them need to change?
