# P-C48 Parallel worktrees can give two records the same number

Summary: P-C48 Status: done Scope: TC Desc: Records made by children running in parallel worktrees do not end up with the same id.

- *Created:* 2026-12-13
- *Spawned:* `TC-D48`, `TC-I39`
- *Outcome:* In a worktree run the parent renumbers a new record that clashes at a merge, without asking the user, and
  lists the old and new ids at the end.

Seen while implementing `TC-I32`. Each child of a `skill --implement --worktrees` run takes the next free number in its
own worktree, so two children that run in parallel and each record a change, a decision or a question can pick the same
one. Git merges both without a conflict when they are in different files, and only `build --strict` on the merged tree
reports the duplicate. The worktree workflow (`src/dq_design/skill/implement-worktrees.md`) treats it as a design
conflict and stops to ask the user, which interrupts a run that needed nothing else from them.

## Questions to settle when accepted

None.
