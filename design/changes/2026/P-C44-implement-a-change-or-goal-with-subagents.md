# P-C44 A defined process for implementing a change or a goal, one subagent per item

Summary: P-C44 Status: done Scope: project Desc: An AI asked to implement a change or a goal should follow one served workflow that settles the design first, then hands each ready item to a subagent and commits it.

- *Created:* 2026-12-13
- *Spawned:* `TC-D36`, `TC-D37`, `TC-D38`, `TC-I31`
- *Outcome:* `dq-design skill --implement` serves the workflow, and the guide and discovery stub point to it.

The guide says how to take on a change, and `dq-design-orca` says how to run items in Orca worktrees. There is no
process for working through a whole change or goal with plain subagents, one item at a time, and none that covers goals.

## Where the workflow lives

It is part of the `dq-design` skill, not a new companion skill. The body is in the package and `dq-design skill` serves
it when given a parameter of its own, so it matches the installed version. The guide and the discovery stub only say
when to call the tool with that parameter.

## The workflow

The parent is the session the user talks to. It is given a change or a goal as the target.

1. **Settle the design before any code.** The parent works through everything the target needs with the user: accept
   the open changes, put their open questions to the user, get the decisions approved, and record the implementation
   items. An open change usually has no decisions or items yet, and a goal may need several such changes.
2. **Ask once whether to commit after each item.** The answer covers the whole run. With permission, the parent commits
   the settled design before the first item.
3. **Take the next item** from `dq-design ready --target <id> --ai`.
4. **Give it to a subagent.** The subagent implements the item, with its code, tests, docs and status updates, runs the
   tests and `build --strict`, and returns to the parent. It never commits.
5. **Check and commit.** The parent reruns `build --strict` and looks over the changed files (not a full code review),
   commits, and goes back to step 3. If a commit fails, for example because the user is not there to give a signing
   passphrase, the run stops with the work staged.
6. **End of the run.** A change whose `Spawned:` work is all finished is marked `done`. A goal is not: only the user
   marks a goal `done`, so the parent asks.

When the target needs only one item, the item is done in the current session, not by a subagent.

### A gap in the design

A gap is something the approved decisions do not settle that changes behaviour, an interface or a file format. Choices
inside the code are the subagent's own.

On a gap the subagent records a proposed decision (when it can say what the answer should be) or an open question (when
it cannot), puts its id in the item's `Blocked By`, stops, and returns the pending ids to the parent. The parent stops
too and puts them to the user: the unfinished work is still in the tree and would get mixed into the next commit. When
the user has answered, a new subagent resumes the item.

### Part of the item, or not

Anything needed for the item to do what its `Covers:` decisions say, including tests for its edge cases, is part of the
item. The subagent does it before returning and does not record it for later.

Anything else it notices, such as a cleanup, an improvement or a bug in other code, it records as an `open` change: one
file in `design/changes/<year>/` saying what was seen, where, and during which item. It does not fix it, and carries
on. The file is committed with the item, and the parent lists these changes at the end of the run.

This differs from `dq-design-orca`, which records follow-ups as `todo` items, open questions or proposed decisions. A
`todo` item goes straight into the `ready` queue, where a later run could implement it without the user having agreed
to it.

### Research topics

A subagent may do a research topic that the target needs. The parent then stops for the user to act on the result.

### Agents without subagents

The skill is also installed for other agent tools. Where there are no subagents, the same steps run in the one session.

## Things to watch

- The guide already has "Taking on a change" and an "Implement a change" rule that follows the `Next:` line of
  `build --strict --target <id>`. The two descriptions must not disagree.
- The guide says to commit only when the user answers yes and that the commit message is the user's to approve, so the
  one question in step 2 has to say what it covers.
- The discovery stub is deliberately compact (`TC-D17`), and installed stubs are checked for staleness (`TC-D13`).

## Questions to settle when accepted

1. *(settled by TC-D36)* What is the parameter? Proposed: `dq-design skill --implement`.
2. *(settled by TC-D37)* Does the one "commit after each item" answer also cover the commit messages? Proposed: yes, and
   the parent writes them without asking again.
3. *(settled by TC-D37)* What happens when the user says not to commit? Proposed: the run goes on, staging each finished
   item, and proposes a commit message at the end.
4. *(settled by TC-D36)* Does the served workflow replace the guide's "Implement a change" rule? Proposed: yes, the
   guide keeps one sentence pointing to it.
5. *(settled by TC-D36)* Does `dq-design-orca` change? Proposed: no, it stays the way to run items in Orca worktrees.
