# P-C63 The implement guide lets an implementer defer too much to changes

Summary: P-C63 Status: done Scope: TC Desc: `dq-design skill --implement` steers an implementer to settle gaps and finish what the item covers, and records a change only for what is truly outside the item.

- *Created:* 2026-12-15
- *Spawned:* `TC-D63`, `TC-I51`
- *Outcome:* Both implement guides steer an implementer to treat doubts and unmet covered decisions as gaps, deduplicate changes, report a reason for each and track it in `Known gaps`; the parent tells the user at 3 changes (`TC-D63`, `TC-I51`).

Seen in the `healthly` repository (`C:\DQGitHub\healthly`), where one run of `skill --implement` for a hardened
self-upgrade (about 20 items over several days) left 25 changes in that repository. The agent that did the run, asked why, read
them and sorted them. About a third should not have been changes at all, and the wording of `src/dq_design/skill/implement.md`
made that the easy thing to do:

1. **A gap became a change.** "A gap in the design" says to record a proposed decision or an open question, block the item,
   stop and return the pending ids. That is the expensive path, because it interrupts the user. "Part of the item, or not" says to
   record anything else noticed as an `open` change, "do not fix it; carry on", and costs nothing. Changes with a "Questions to
   settle when accepted" section were recorded for real gaps (five in `healthly`) and the
   run went on, so the stop never happened and the user was not asked. Nothing says that a doubt about which of the two it is
   counts as a gap.
2. **Work the item covers was deferred.** A decision of its upgrade design said the download goes "straight into the staging file"; the item buffered it in
   memory and recorded a change. The item's account test did not run the account (another change). Both are what the item's `Covers:`
   decisions require, which the guide says is part of the item, but the guide does not say that an implementer who finds it
   cannot meet a covered decision must stop and not record it.
3. **The same symptom was recorded again and again.** Four tests that failed once under load became four changes (four changes of one,
   merged afterwards). The guide does not say to look for an open change that already covers it and add to that.
4. **The changes do not show up.** They are not in the target's `Spawned:`, so the target does not show them piling up, and the
   guide lists them only at the end of the run, which can be days later.

What to change in the wording (the guide, and `implement-worktrees.md` where it repeats the rules):

- A doubt whether something is a gap or an observation is treated as a gap.
- A covered decision the item cannot meet is a gap or part of the item, never a change.
- Before recording a change, look for an open one with the same cause or symptom and add to it, and say so in the subagent's
  task, since it starts without the conversation.
- Record a change only for something outside the item that needs a decision or work of its own, not for each flaky test, each
  cleanup or each place the same thing recurs.
- The parent tells the user when the run has recorded a few changes (a number to settle), not only at the end, and asks
  before a third from one item.

## Questions to settle when accepted

1. *(settled by TC-D63)* How many changes in one run, or from one item, is "a few": a fixed number in the guide, or a project setting?
2. *(settled by TC-D63)* Should the guide say what the implementer returns for a change it recorded (a one-line reason it is not part of the item), so
   that the parent can check it before the commit?
3. *(settled by TC-D63)* Does a change recorded during an item belong in the item's own record (for example its `Known gaps`), so that it shows with
   the item and not only in the list at the end of the run?
