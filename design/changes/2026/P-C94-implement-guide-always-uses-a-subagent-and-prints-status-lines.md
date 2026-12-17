# P-C94 The implement guide hands every item to a subagent, prints a status line at the start and at each hand-off, and keeps a change in the parent

Summary: P-C94 Status: done Scope: TC Desc: The implement guide uses a subagent only when two or more items remain; use one for any item. The parent prints a status line when it starts a change and when it hands an item off, and a change inside a goal is done in the parent, with only its items handed to a subagent.

- *Created:* 2026-12-17
- *Spawned:* `TC-D95`, `TC-I85`, `OV-I44`
- *Outcome:* Both implement guides now hand every item to a subagent (a child in the worktrees guide), keep a change in
  the parent and have the parent print the change, goal and hand-off status lines; `ready --ai` says `Start <id> in a
  subagent` for any remaining item (`TC-D95`, `TC-I85`, `OV-I44`).

Asked for by the user while using the guide. Four parts, all agreed in discussion before anything was written.

## What the guide does now

`src/dq_design/skill/implement.md` (and `implement-worktrees.md`), "3. Implement, one item at a time": "Do the item
yourself ... when the target needs only one item, or when you have no subagents" (`TC-D37` (6)). `ready --ai --target
<id>` says `Start <id> in a subagent` only when two or more items of the target remain (`OV-D45` (5),
`output/ready.py`, and the matching text in `conventions.md`). The guide prints no status line for the user; the only
record is `dq-design state`, which feeds the session display. A change's own work (accepting it, settling its
questions and decisions, recording its items, closing it with an `Outcome:`) is in the parent in steps 1 and 4, but
the guide never says so.

## What the user wants

1. **A subagent for any item.** Whenever there is an implementation item to do, the parent gives it to a subagent, not
   only when two or more remain. The fallback stays: an agent with no subagents does the item itself. The
   `ready --ai` nudge drops its count condition so it agrees with the guide, and both guides change together.
2. **A status line when the run starts.** The parent prints the id of the change it is implementing and a one-line
   summary of it, in a fixed format. The summary is the change's `Summary:` `Desc:` text when it has one, and the
   title otherwise. For a goal, one line for the goal and then one for each change as it starts.
3. **A status line at each hand-off.** When the parent hands an item to a subagent it prints the item id and a
   one-line summary, in a fixed format. The summary is the item's `Desc:` text, and the title when there is none. It
   is plain text from the parent, separate from `dq-design state`.
4. **A change is done in the parent.** In a goal, a change is never handed to a subagent: the parent accepts it,
   settles its questions and decisions, records its items and closes it. Only an implementation item goes to a
   subagent. A change with no items is therefore done entirely in the parent. Research topics stay as they are (a
   subagent may do one).

The format of the two status lines is fixed so a test can check the guide text.

## Questions to settle when accepted

1. *(done; by TC-D95)* What is the exact fixed format of the two status lines? The user chose `Implementing <change id>:
   <summary>` at the start, and `Handing off <item id> to a subagent: <summary>` at each hand-off.
2. *(done; by TC-D95)* Does the goal line use the same shape? The user chose `Implementing goal <goal id>:
   <summary>`, then one change line for each change as it starts.

## Settled in discussion

- A subagent for any item: yes; the fallback when the agent has no subagents stays.
- The `ready --ai` nudge changes in this same change.
- Both implement guides change together (as in `P-C91`).

## Recorded when accepted

- `TC-D95` (proposed; modifies `TC-D37` and `OV-D45`): every item to a subagent, the nudge for any remaining item, a
  change stays in the parent, the two status-line formats.
- `TC-I85` (both guides and their tests) and `OV-I44` (the nudge, its tests and the `conventions.md` wording), both
  ready now that `TC-D95` is approved.
