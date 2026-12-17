# P-C91 An implementer returns what it notices outside the item, and the parent asks the user before any change is recorded

Summary: P-C91 Status: done Scope: TC Desc: In a `skill --implement` run the implementer records an `open` change itself for anything outside its item and carries on; make it return the observation instead, so the parent stops and discusses it with the user, who decides whether a change is recorded, and make that the default so the prompt need not say so.

- *Created:* 2026-12-17
- *Spawned:* `TC-D94`, `TC-I84`
- *Outcome:* Both implement guides now have the implementer return an observation with a one-line reason and record no
  change; the parent stops the run at once and records a change only when the user says so (`TC-D94`, `TC-I84`).

Seen after a run of `P-C86` ("using subagents, committing between implementation items; stop if something is raised;
don't create new change items without discussing it with me first"). The subagents recorded changes themselves and
returned them to the parent afterwards. The user wants the order the other way round: the subagent returns the
observation, the parent discusses it with the user, and only then is a change written.

What the guide does now (`TC-D38` (3), `TC-D63` (3) to (7); `src/dq_design/skill/implement.md` and
`implement-worktrees.md`, "Part of the item, or not"): the implementer records the `open` change, adds it to the item's
`Known gaps`, returns a one-line reason, and carries on; the parent checks the reason, tells the user at 3 changes, and
asks before a third change from one item. A gap (something the decisions do not settle) already stops the run
(`TC-D38` (1)), so that part needs no change.

The user also wants the short prompt "Let's implement change P-C86, using subagents and committing between
implementation items" to be enough. Two parts of that need nothing new: stopping on a gap is already the rule, and
subagents are already the default when two or more items remain (`P-C69`, `TC-D69`, `OV-D45`: `ready --ai --target <id>`
says `Start <id> in a subagent`; the guide says to do a single item yourself). The commit question stays the user's
(`TC-D37` (2)): "committing" in the prompt is the yes. Only the handling of observations changes.

## Questions to settle when accepted

1. *(done; by TC-D94)* When does the parent bring an observation to the user? The user chose to stop the run at once, as for a gap.
2. *(done; by TC-D94)* Is the rule for subagents ("two or more items remain") left as `P-C69` has it, with the mode (subagents or
   worktrees) still named in the prompt? Proposed: yes, nothing changes.
3. *(done; by TC-I84)* Do `implement.md` and `implement-worktrees.md` change together? The user said yes.
