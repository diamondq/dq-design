# P-C39 Handle dropped implementation items in the coverage checks

Summary: P-C39 Status: done Scope: project Desc: A dropped implementation item must not have to stay in its subsystem's Coverage table, must not count as covering a decision, and the other checks must treat it consistently.

- *Created:* 2026-12-10
- *Spawned:* `CX-D19`, `CX-I12`
- *Outcome:* A dropped item is out of coverage: the coverage, reading and `Covers` checks skip it, a Coverage row with only dropped items needs `none`-style `no code: <reason>`, and the conventions say an item may cover another subsystem's decision (`CX-D19`, `CX-I12`).

Found in the financial-modelling project on 2026-12-10 and passed on by the user. The item `financialmodelling-PS-I3` was dropped and its work moved into `financialmodelling-DL-I1` in another subsystem. `build --strict` then failed with:

`check[coverage-mismatch]: financialmodelling-PS-I3 covers financialmodelling-PS-D1, but the Coverage table of design/spreadsheet/implementation.md does not list it`

To get a clean build, the project had to keep the row `financialmodelling-PS-D1 | financialmodelling-PS-I3 | ps_d1_*` in the spreadsheet Coverage table although `financialmodelling-PS-I3` is dropped, and add `financialmodelling-PS-D1 | financialmodelling-DL-I1` to the loading table. The spreadsheet table now says a dropped item covers `financialmodelling-PS-D1`, which is misleading.

What the change should settle:

1. A dropped item should not have to appear in its subsystem's Coverage table, and the `coverage-mismatch` check should skip it.
2. A dropped item should not count as covering a decision. A decision whose only coverage is a dropped item should be reported as uncovered.
3. Check whether an item may cover a decision from another subsystem (`financialmodelling-DL-I1` now covers `financialmodelling-PS-D1` and the build accepted it), and say so in the conventions if it is allowed.
4. Check whether other checks treat dropped items wrongly: `Depends on items`, `Blocked By`, test names, deliverables.

Not known yet: nobody has read the checker code for this, so the current behaviour may be deliberate.

## Questions to settle when accepted

1. *(settled by CX-D19)* Is the current `coverage-mismatch` behaviour for a dropped item deliberate? If it is, what is it for? (Answered 2026-12-10: no, an oversight; the code only considers dropped items elsewhere, and the cross-subsystem rule is the deliberate part.)
2. *(settled by CX-D19)* Does a decision covered only by a dropped item become uncovered, and which finding reports it? (Answered 2026-12-10: yes, reported by the existing `coverage-none-reason` unless the row says `none` with `no code: <reason>`; no new kind.)
3. *(settled by CX-D19)* May an item cover a decision of another subsystem, and does the Coverage table of the decision's subsystem or of the item's subsystem list it? (Answered 2026-12-10: allowed and said so in the conventions; the decision's subsystem lists it or not as it chooses.)
4. *(settled by CX-D19)* How do the checks on `Depends on items`, `Blocked By`, test names and deliverables treat a dropped item, and which of them need to change? (Answered 2026-12-10: none of those change, as they already treat a dropped item as finished; every check on `Covers:` skips a dropped item.)
