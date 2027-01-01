# P-C138 A consolidation records what became of each old point, and of the items, rows and tests behind it

Summary: P-C138 Status: open Scope: project Desc: a consolidation can drop a point of an old decision without saying so, and nothing says what happens to the implementation item, the Coverage row and the tests of a point that no longer holds.

- *Created:* 2026-12-31
- *Spawned:*
- *Outcome:*

Raised by the user on 2026-12-31, in a review of the consolidation of a new decision (never committed) that superseded
`CX-D20`, `CX-D21` and `CX-D47`. It works at the level of a decision and its numbered points, and needs nothing from `P-C139`.

## What the review found

1. **A point was dropped without a word.** `CX-D47` had six numbered points; the new decision carried them in its point (3), and
   some behaviour is no longer stated: the HTML copy of a goal file, "a goal has no `superseded` state", and "a
   malformed goal is not in the map". Nothing in the procedure makes the AI say what became of each old point, and the
   tool cannot check that nothing is lost (`consolidating.md`: "Show the user the text").
2. **Clause citations are repointed by hand.** `TC-D130` holds a citation with a clause number because "no rule maps an
   old clause to a new one". The change of `CX-D20 (3)` to the new decision's point (4) in `tests/test_checks.py` was a renumbering the AI
   decided by reading.
3. **An item has no honest status when its decision is replaced.** An item can be `dropped` ("will not be built"; the
   reason goes in Evidence; its `Covers:` is not checked; in the Coverage table it is out of coverage, and a row that
   lists only dropped items needs `no code: <reason>`). A `done` item cannot be `dropped`, yet its code may implement a
   behaviour that a later decision removed. There is no `superseded` status for an item, and nothing ties a retired
   decision to the item that implemented it. `consolidate` only repoints `Covers:`.
4. **Tests and Coverage rows of a dropped point are found by nobody.** `consolidate` renames `test_<old>_*` to
   `test_<new>_*`, right only when the behaviour is still wanted. `coverage-tests` reports a test prefix that matches
   no test, but only for a row of a `done` item; a row for a dropped decision is reported by `coverage-mismatch` or
   `coverage-unknown`, depending on how the decision went away.

## What the user wants

- **(a) A clause map.** An explicit mapping from each numbered point of each superseded decision to a point of the new
  one, or "dropped, because ...". The tool checks that every old point has a row, that each target point exists in the
  new decision (`clause_points()` reads them) and that each drop has a reason. It cannot check that a reason is true or
  that a carried row carries the meaning; it makes a drop a visible act the user can review and sample.
- **(b) `consolidate` uses the map.** It repoints a held clause citation mechanically (`CX-D20 (3)` to the new decision's point (4)), and
  lists a citation of a dropped point with its recorded reason.
- **(c) An item status `superseded`.** `*(superseded; by <item>)*` for an item: "built, later replaced by `<item>`". A
  `done` item stays unedited history (`show --history`). The tool checks that the replacement exists.
- **(d) What is listed per dropped point.** The items whose `Covers` rested on it, the Coverage rows, and the tests with
  that prefix, each for the AI to decide (drop or supersede the item, delete or rename the tests), and a line in
  `consolidating.md` for each of item, row and test.

## Notes for the questions below

- The map does not fit in the decision (`decision_max_chars`, 2100 here); candidates are a rationale file (`CX-D51`) or a
  block next to each entry of `archive.md`.
- Many-to-one (`CX-D47` (1) and (4) both go to point (3) of the new decision) and one-to-many must be possible. A decision with no
  numbered points is mapped as a whole.
- When it is enforced: `consolidate` refuses to run without a complete map, or never exits 0 without one.
- An AI may write "no longer needed" for every drop; a required reason still makes the drops greppable and sampleable.
  Start with the placement and the completeness check, and see how the AI behaves.
- `dropped` and `superseded` are handled together in several places, and each needs a decision for the new status:
  coverage, `builds-on-retired`, `claim-finished`, the readiness and blocker rankings, `search` and `show` with
  `--history`. List them when the decision is written.

## Questions to settle when accepted

1. Where does the map live: a rationale file, or the entry in `archive.md`?
2. Is the map required (`consolidate` refuses without it, or never exits 0), or reported as an outstanding item?
3. What does `consolidate` do with an item whose `Covers` rested only on a dropped point: list it, or mark it?
4. Does a `done` item that becomes `superseded` keep its `Covers`, and does the Coverage table list it (as a dropped item
   is out of coverage)?
