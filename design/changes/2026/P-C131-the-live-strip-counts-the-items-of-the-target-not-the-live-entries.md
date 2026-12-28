# P-C131 The live strip counts the items of the target, not the live entries

Summary: P-C131 Status: done Scope: project Desc: The live strip and the progress mark of the overview page count the items done and the items in all from the live entries (the started and done ones), so a run of a change with 40 items shows "0 of 1 items done"; count the items the change spawned instead.

- *Created:* 2026-12-28
- *Spawned:* `OV-D67`, `OV-I58`
- *Outcome:* `OV-D67` made the strip and the progress mark count the non-dropped items that the change spawned (a goal: those of all its changes), raised by items whose live entry says done; `OV-I58` embedded those items in the page and changed the overlay script, with tests, the manual and a changelog entry. The hand-off line of `TC-D97` still counts dropped items.

Raised by the user on 2026-12-28, while watching the live status of `P-C16` in the `tengri` repository, which runs in a
worktree (`C:/Users/me/orca/workspaces/tengri/P-C16`, branch `diamondq/P-C16`). The strip said `0 of 1 items done`,
while `P-C16` has 40 implementation items. Nothing has been decided; this file records the fault and the fix that the
discussion reached, so that it can be accepted and turned into a decision and an item.

## What was seen

In the worktree, `dq-design ready --ai --target P-C16` says `20/40 done`: the tool knows the real numbers. The page's
`live-status.js` (in `design-output/` of `tengri`) held two entries only, `P-C16` itself and an item of that change (`started`, target
`P-C16`), and the strip read `0 of 1 items done`.

## Cause

In `LIVE_JS` of `output/html.py`, N and M of the strip (`g.done`, `g.total`, from the loop over `b.items`) and the
progress mark on a change row (`o.target[k].done`, `.total`, the text "N of M in a worktree") count the live entries whose
state is `started` or `done`. An item has an entry only once it was reserved or started in a run, so:

- M is the number of items started or finished in the live file, and grows by one as each item starts (here 1, never 40);
- an item finished before the run began, or by another run of an earlier day, is in neither N nor M.

`OV-D66` (2) says the same: "N and M count the items (started and done) of the targets shown", and so does `OV-D63` (3)
("items done of started") and the overlay section of `conventions.md`. The code does what the decisions say; the
decisions give a number that is of no use for a change with many items.

## The fix that was proposed

- At build time, embed in the overview page, for each change and goal, the items it spawned and how many of them are
  `done` (the model already has both: `progress()` in `workrun.py` and the `20/40 done` of `ready`).
- The strip and the row mark use those numbers as M and N, and the page's `done` count is raised by any item whose live
  entry is `done` and that the built page does not yet show as done (the page is built from the main branch, so an item
  finished in the worktree and not yet merged shows only in the live file). When the page has no numbers for a target
  (a page built before this change), they fall back to counting the live entries as now.
- A new decision modifies `OV-D66` (2) and `OV-D63` (3); the overlay section of `conventions.md`, a test of the page
  script with a change of many items, and a `CHANGELOG.md` entry follow.

## Questions to settle when accepted

1. *(done; by OV-D67)* Is the count of a target with several changes (a goal) the sum of its changes' items, as `progress()` counts per change?
2. *(done; by OV-D67)* Does a `dropped` item count in M? (`ready` counts `20/40 done` over every spawned item that is not dropped, to be
  checked.)
