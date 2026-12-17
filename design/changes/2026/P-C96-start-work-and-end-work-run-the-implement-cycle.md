# P-C96 `dq-design start-work` and `end-work` run the implement cycle, and the status line shows how many items are done

Summary: P-C96 Status: done Scope: TC Desc: The parent of an implement run issues five or more separate commands per item (`ready --next`, `claim`, `state`, a hand-written status line, a hand-written subagent task, then `release`), so its output drifts; add `dq-design start-work [<id>]`, which does the right start for a goal, change, item or research topic and, with no id, finishes the item that returned and starts the next, and `dq-design end-work`, which cleans up, and add the progress count to the hand-off line.

- *Created:* 2026-12-17
- *Spawned:* TC-D97, TC-I88, TC-I89, TC-I90, TC-I91
- *Outcome:* Done 2026-12-17. `TC-D97` was approved, and `start-work [<id>]` (with `--commit` and `--restart`), `end-work` (with `--abort`), the printed subagent task and the progress prefix were implemented as `TC-I88` to `TC-I90`. `TC-I91` replaced the claiming, recording and task sections of both implement guides with "run `start-work`, do what it prints, repeat", and `CHANGELOG.md` has the entry.

Raised by the user on 2026-12-17 while using the implement guide after `P-C94`. This change is the record only: no
decision is written and nothing is implemented. It was agreed in discussion before anything was written.

## What the guide does now

`src/dq_design/skill/implement.md` (and `implement-worktrees.md`) has the parent run, for each item: `dq-design ready
--next --ai --target <id>`, `dq-design claim <id>`, `dq-design state implementing <id>`, print `Handing off <item id> to a
subagent: <summary>` by hand (`TC-D95`), write the subagent task by hand ("What to tell the subagent"), then `build
--strict`, commit, and `release <id>`. The status lines and the task text are built by the parent, so they vary from run
to run, and the parent has to remember each step. At the end it deletes each state key it set and lists the commits.

## What the user wants

1. **A progress prefix on the hand-off line.** The user liked this from a run: `P-C88 stands at 8 of 13 items done.
   Handing off TC-I81 to a subagent: the init --ci github command.` The prefix is `<change id> stands at <n> of <m>
   items done.`, where `m` counts the items the change spawned and `n` those that are `done`. The tool computes both,
   not the parent.
2. **`dq-design start-work [<id>]`.** With an id of a goal, change, implementation item or research topic, it records the
   run in `dq-design state` (target, commit answer, the git `HEAD` and `git status` at the start), does the start for
   that type, and prints a status line followed by one next action: what waits on the user, the question about
   committing, or the subagent task for the first item. It claims (when claims are on) and sets `state implementing`
   itself.
3. **`start-work` with no id** continues the run recorded in state. It checks that the item that just returned is
   `done`, that `build --strict` passes and, when the user chose to commit, that nothing beyond the starting `git status`
   is uncommitted. It then releases that item, finds the next item (or the next change of a goal, once the current
   change is closed with an `Outcome:`), and prints its line and task. When a check fails it prints why and exits
   non-zero, so a blocked item, a returned observation or an unclean tree stops the run.
4. **`dq-design end-work`.** It refuses while items remain, then deletes the state keys, releases any claim still held,
   lists the commits since the starting `HEAD` and the changes recorded during the run, and sends the finish
   notification. `end-work --abort` does the same for a run that stopped early.
5. **A stale run.** `start-work <id>` while another run is recorded refuses and names it; `--restart` or `end-work
   --abort` clears it.
6. **Only the parent runs them.** The task text tells the subagent so, and a test checks it. A change stays in the
   parent (`TC-D95`).
7. **The guides shrink.** "Claiming what you work on" and "Recording what you work on" go, and the steps become "run
   `start-work`, do what it prints, repeat". `claim`, `release`, `state` and `notify` stay as the lower-level commands.

## Questions to settle when accepted

1. *(done; by TC-D97)* Does the first version print the subagent task, or only the status line and claim and state, with the task following
   in a later item? Settled 2026-12-17: it prints the task in the first version (the proposal was a later item). The proposal is to build the state machine, the lines, the checks and `end-work` first, and the task
   text second, because the task has conditionals (claims, state) that need their own tests.
2. *(done; by TC-D97)* Is the progress count per change, also inside a goal? Settled 2026-12-17: per change. The proposal is yes, per change, and the goal line stays as
   `TC-D95` fixes it.

## Settled in discussion

- A refused move-on (an item not `done`, a failed build, an unclean tree) exits non-zero, as a refused `claim` does.
- The exact wording of the lines other than the progress prefix stays as `TC-D95` fixes it.
- Both implement guides change together (as in `P-C91` and `P-C94`).

## To record when accepted

- A decision (proposed; modifies `TC-D95`): the two commands, the state they keep, the checks of a no-id call, the
  progress prefix, the stale-run rule.
- Implementation items for the state machine and lines, `end-work`, the task text, and the guides with their tests and
  `CHANGELOG.md`.
