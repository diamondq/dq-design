# P-C43 A goal pulls in work it does not need, and a done goal can be broken by later work

Summary: P-C43 Status: done Scope: project Desc: A goal should need only what its end points are built on, and work added after it is done should not make it fail the checks.

- *Created:* 2026-12-13
- *Spawned:* `MI-D28`, `MI-D29`, `CX-D23`, `OV-D42`, `MI-I13`, `CX-I16`, `OV-I30`
- *Outcome:* A decision reached from an item pulls in no other items, a needed goal that is done is not followed, a
  done goal is checked only as it is closed, and the goals index gives it no count.

Found on 2026-12-13 while writing the first goal of healthly, `healthly-P-G1` (its minimum viable product), with
dq-design 0.3.6. The work of that goal was already finished.

## 1. The covering items of every decision an item covers are pulled in

`MI-D23` says that an item pulls in the decisions it covers and that a decision pulls in the items that cover it. The
code (`model/goals.py`, `Links.links`) applies the second rule however the decision was reached. So an item that covers
part of a decision pulls in every other item that covers that decision, later work included, and each of those items
repeats the step.

The second rule is what is wanted when a goal's `Needs:`, a change or a settled question names a decision: its whole
implementation is meant. It is not wanted when the decision was reached from an item that covers it. That item does not
depend on the other covering items; a real dependency is what `Depends on items` and `Blocked By` record.

Measured on `healthly-P-G1`, whose `Needs:` names five items and one decision:

| Rule | Members | Unfinished | `Excludes:` entries |
|---|---|---|---|
| Current, nothing excluded | 637 | 115 | none |
| Current, unfinished work excluded | 463 | 0 | 73 |
| A decision reached from an item pulls in no covering items | 195 (51 of them items) | 0 | none |

The last row was simulated by a script against healthly's design, not implemented or tested in dq-design. The 73 were
found by a script too, and may not be the shortest possible list. Nobody would write such a list by hand.

The same membership feeds the goal's progress, its next ready item and the order of `ready` (`MI-D24`), so those are
wrong as well.

## 2. A done goal is recalculated on every check

`goal-done-unfinished` computes the membership of a `done` goal from the design as it is now. An item added later that
covers one of the goal's decisions becomes a member, and because it is not finished, `build --strict` fails on a goal
that was correctly closed. The only remedy is to add the new item to `Excludes:`.

The fix for the first problem does not remove this one: a decision named in `Needs:`, or reached through a change or a
question, still pulls in items written later.

## Things to watch

- `MI-D23` is approved, so a different rule needs a new decision that supersedes it.
- A change in what a finding reports goes in `CHANGELOG.md` (`TR-D5`).
- `healthly-P-G1` has the long `Excludes:` line. It can be removed once healthly uses a release with the fix.

## Questions to settle when accepted

1. *(settled by MI-D28)* When does a decision pull in the items that cover it? Proposed: only when it is reached from
   something other than an item's `Covers:` or `Blocked By`.
2. *(settled by CX-D23)* What holds a `done` goal still? The choices are to record its members when it is marked `done`,
   to stop checking `done` goals for unfinished work, or to leave work created after the goal was closed out of it.
3. *(settled by MI-D29)* When a goal needs a goal that is already `done`, what does the outer goal pull in?
4. *(settled by OV-D42)* What does the goals index show as the count of a `done` goal?
5. *(settled by CX-D23)* Does the finding for an excluded hard dependency follow the same rule as unfinished work for a
   `done` goal?
