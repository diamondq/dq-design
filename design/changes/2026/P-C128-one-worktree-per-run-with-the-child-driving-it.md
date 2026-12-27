# P-C128 A worktree run is one child worktree that drives the whole implementation

Summary: P-C128 Status: done Scope: TC Desc: `skill --implement --worktrees` gives each item its own child worktree and has the parent drive and merge item by item; change it so that the parent starts one worktree for the requested ids, the child runs the whole implementation there with `skill --implement`, `start-work` and `end-work`, and the parent only starts it, relays questions, then merges and cleans up.

- *Created:* 2026-12-27
- *Spawned:* `TC-D125`, `TC-I126`
- *Outcome:* `TC-D125` replaced the item-by-item worktree variant; `TC-I126` rewrote the served guide, its git and Orca texts, the `start-work` task and the tests to one worktree per run driven by the child.

Raised by the user on 2026-12-27, while using `skill --implement --worktrees` in the `tengri` project (v0.3.13) to
implement change `P-C3` and finding that the guidance does not match how they want to work.

## Why

The goal of the worktree variant (`TC-D39`) is to make it straightforward to tell the parent session: implement these
ids (usually one, usually a change) in a separate worktree. The current text does something else. The parent runs the
cycle item by item: `start-work` hands out one item, a child worktree is made for each item ("every item gets its own
child worktree, a single one too"), the parent waits, merges that branch, runs the tests, and runs `start-work` again.
The children are given a task built per item, and nothing in the guidance has them load `skill --implement`, so they do
not get its rules (subagents to protect the context window, and the rest). The parent also ends up doing most of the
work and holding its context for the whole run.

## What is wanted

The model, as the user described it:

1. **One worktree per run.** The parent is given a set of ids (usually one, usually a change). It makes one worktree for
   the set. Unless the user names one, the worktree and its branch are named for the first id.
2. **The same agent.** The agent in the worktree is the kind of agent that is running the parent (Claude Code in a
   Claude Code parent).
3. **The child drives the run.** The child's first step is `dq-design skill --implement`, and it follows it, including
   the use of subagents to keep its context small. The child runs `start-work` and `end-work` for the ids and claims
   them, not the parent. It runs `dq-design worktree-setup` first (`TC-D51`).
4. **The parent only kicks off, relays and merges.**
   - **Kickoff.** The parent settles the design first (steps 1 to 3 of "Taking on a change") and commits it, because a
     new worktree holds only committed work. It then starts the child with the ids and the commit choice below. The
     parent may do other work while the child runs.
   - **Questions.** A question of the child goes to the parent, which puts it to the user, naming the id, and passes the
     answer back. A child that stopped at a gap keeps its worktree.
   - **Merge.** When the child reports that it is finished, the parent merges the branch, only into a clean tree. If the
     parent's tree is not clean, it asks the user what to do and does nothing else.
   - **Check.** The merge is correct when it has no conflicts, or only conflicts in generated files, which the parent
     regenerates, and when `dq-design build --strict` and the project's full build with tests are clean on the merged
     tree. Any other conflict, or a failing check, stops the parent, which tells the user and keeps the worktree.
   - **Cleanup.** When the merge is correct and the full build with tests is clean, the parent deletes the worktree and
     the branch: with the exact worktree selector, never `active`, and `git branch -d`, never `-D` or `--force`. It
     reports what it deleted.
5. **The commit choice is given by the parent.** The parent passes `--commit yes|no` to the child's first `start-work`,
   so the child asks no question about committing.
   - `yes`: the child commits between the implementation items, as `start-work` prints.
   - `no`: the child does not commit between items. It still commits once, when the requested work is complete, so that
     the branch carries the work for the merge (one large commit instead of many).

## What changes in the design

Compared with the current decisions (`TC-D39` and the decisions that modify or extend it):

- `TC-D39` (the variant: a child per item, parallel where items are independent, the parent merging each) is replaced by
  the model above. The parallelism is gone: a second set of ids is a second run with its own worktree.
- `TC-D43` (a worktree run takes items as its target) still holds, with the target now a set of ids for one worktree.
- `TC-D44` and `TC-D46` (the run needs commit permission; without it the run does not start) are replaced: `--commit no`
  is valid, and what it changes is only the commits between items.
- `TC-D48` (renumbering duplicate ids that two children created) loses most of its use, because one child works in one
  run and ids come from `next-id`. It stays for a branch merged after the parent's branch took the same number.
- `TC-D45` (without Orca, the parent makes the worktree with `git worktree add` and gives it to a subagent) is
  reconsidered: the child must be a session of its own that can run `start-work`, so the question is what the fallback
  is for an agent without worktrees.
- `TC-D51` (the child runs `worktree-setup` first) and `TC-D58` (a child mutes the end-of-turn notification) stay.
- The text served by `skill --implement --worktrees`, its stub text (`TC-D41`), the state it records (`TC-D69`) and the
  tests of the text are rewritten to match.

## Questions to settle when accepted

1. *(done; by TC-D125)* The user decided, 2026-12-27, that `--commit no` means no commits between items but one commit at the end of the
   requested work. Does a child that stops at a gap with `no` commit what it has before it stops, so the branch can be
   kept, or leave it staged?
2. *(done; by TC-D125)* What is the hand-off between the child and the parent when the child finishes: the `worker_done` of Orca, with
   `end-work`'s report of the commits and the records changed in its text? And without Orca, what does the parent read?
3. *(done; by TC-D125)* Does the parent run `start-work` or `end-work` at all in this model, or does it record only the kickoff and the
   merge (so that `dq-design state` shows what the parent is waiting for)?
4. *(done; by TC-D125)* What is the fallback without Orca (`TC-D45`): `git worktree add` and a new agent session started by hand, a subagent
   that cannot run `start-work`, or no worktree variant at all?
5. *(done; by TC-D125)* Is a branch name other than the first id allowed, and what does the parent do if a worktree or branch of that name
   already exists (resume it, or ask)?
6. *(done; by TC-D125)* Is the cleanup also run for a child that was started by hand, and what claims does it release (`dq-design release`)
   if the child is deleted before `end-work`?
