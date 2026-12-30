# P-C132 A child worktree notifies when its turn ends

Summary: P-C132 Status: done Scope: TC Desc: `worktree-setup --child` mutes end-of-turn hook notifications for the life of the worktree, so a child that finishes its item sends nothing; stop muting in children, and keep the one-turn `notify --skip-end` for a parent that waits.

- *Created:* 2026-12-29
- *Spawned:* `TC-D58`, `TC-D129`, `TC-I47`, `TC-I130`
- *Outcome:* `TC-D129` stopped the permanent end-of-turn mute of a child worktree; `TC-I130` made `worktree-setup --child` an accepted flag that does nothing, made the end-of-turn check delete an old `mute-end-*` marker instead of honouring it, and changed the served text, the manual, the tests and the changelog. The one-turn `notify --skip-end` of a waiting parent stays.

Raised by the user on 2026-12-29, who saw that worktrees running `dq-design worktree-setup --child` send no
notification when an item is finished.

## What was seen

`worktree-setup --child` calls `notify.skip_end(root, permanent=True)` (`src/dq_design/worktree.py`), which writes a
`mute-end-*` marker file. `agent_hooks.py` then drops every end-of-turn send for that root (`end_suppressed`), and
nothing clears the marker, because `clear_skip_end` removes only the one-turn skip. `TC-D58` (2) says the mute lasts
"for its lifetime".

## Cause

The mute was written by `P-C56` for a child that ends its turn only to report to the parent, with the parent as the
reader. Since `P-C128` the child drives the whole run in its own worktree (`TC-D125`), and a child that stops is
waiting for the user, directly or through the parent. `P-C128` kept `TC-D58` unchanged, so the mute now hides the
message the user wants.

## What is wanted

The user chose, 2026-12-29: stop muting in children.

- `worktree-setup --child` no longer writes the permanent mute. A child's end-of-turn notification is sent like any
  other (`TC-D54`).
- The parent under Orca keeps `notify --skip-end` before it ends its turn to wait for children (`TC-D58` (4)), so it
  stays quiet while it waits.
- A new decision modifies `TC-D58`: clause (2) and the child part of clause (4) go. A `mute-end-*` marker that an
  earlier release left in a worktree no longer applies. The `--child` flag stays, so that existing task texts keep
  working, and only the mute goes. The served worktree texts, `docs/conventions.md`, the tests (`tc_d58_*`) and a
  `CHANGELOG.md` entry follow, with a changelog note that a finished child now notifies.

## Questions to settle when accepted

1. *(done; by TC-D129)* Does `--child` stay as an accepted flag that does nothing, or is it removed and the worktree
   texts changed to `worktree-setup`? It stays and does nothing; the texts say `worktree-setup`.
2. *(done; by TC-D129)* Is a `mute-end-*` marker from an earlier release removed by `worktree-setup`, or ignored by the
   hook? The end-of-turn check deletes it and does not honour it, which also fixes worktrees that already exist.
