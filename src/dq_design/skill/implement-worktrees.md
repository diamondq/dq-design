# dq-design: implementing with worktrees

Follow this when the user asks you to implement with worktrees. The whole run happens in **one worktree**, driven by a
**child**: an agent of the same kind as you, started in that worktree, which follows `dq-design skill --implement` there
with its own `start-work` and `end-work`. You, the session the user talks to, are the **parent**. You settle the design,
kick the child off, relay its questions, and then merge its branch into yours, check the result and clean up. You run
neither `start-work` nor `end-work`, and you make no worktree for an implementation item: the child's own run hands the implementation items to its
subagents.

The **target** is a set of ids: usually one change (such as `P-C28`) or a goal (such as `P-G1`), or one or several
implementation items, or, when the user names none, the implementation items that are ready. Read the guide (`dq-design skill`) first:
its rules on approval, design gaps and implementation item status apply here too.

{{shared.Reaching the user}}

{{shared.1. Settle the design before any code}}

## 2. Make the worktree and kick off the child

- **One worktree.** Make one worktree and branch for the whole set of ids, named for the first id (such as `P-C28` or
  `PX-I4`) unless the user names another. If that worktree or branch already exists, ask the user whether to resume it
  or pick another name; never reuse it unasked. A second set of ids is a second run, with its own worktree.
- **Commit the settled design** first: a new worktree holds only committed work, so this is needed whatever the answer
  below. Note the branch you are on and what `git status` shows, so that only the run's own changes are merged. If
  uncommitted changes would get in the way of the merge, ask the user what to do with them.
{{if.commit-per-implementation-item}}
- **The answer about committing.** `[work] commit_per_implementation_item` is on in this project, so you do not ask: the
  answer is `yes`, unless the user's prompt says not to commit, which makes it `no`. The setting allows this one
  pattern and no other commit.
{{if.no-commit-per-implementation-item}}
- **The answer about committing.** Ask the user once whether to commit, and say that the answer covers the child's
  whole run, the merge and the commit messages, which are written without asking again. If the user's prompt
  explicitly says to commit, that is a yes: do not ask.
- **Start the child** with a task that says all of this, since it starts without this conversation:
  - Work only in this worktree, on this branch, and run `dq-design worktree-setup` in it before anything else:
    it copies the local settings and the listed git-ignored files from the main checkout.
  - Read `dq-design skill`, then run `dq-design skill --implement` and follow it. Run `dq-design start-work <first id>
    --commit <yes or no>` as the first `start-work`, with the answer given above; with several ids, run `start-work` and
    `end-work` for one after the other, in the order given, passing the same answer. With no ids named, take the implementation items
    that `dq-design ready --next --ai` gives, one after the other.
  - `yes`: commit before and after each implementation item, as the guide says. `no`: make no commit between implementation items; when all the work is
    complete, make one commit, and at a gap stop with the work staged and uncommitted.
  - Never merge, and touch no other worktree.
  - Put a question for the user to the parent, naming the id, and do not guess an answer (the way is below). The
    parent asks the user.
  - When done, return the report of `end-work`, the branch and its commits, the test result (the command you ran and
    the outcome), any pending ids, and any observations, each with a one-line reason it is not part of the implementation item.

{{text.worktrees}}

## 3. While the child works

- **Questions.** A question of the child goes to you. Ask the user, naming the id it is about, wait for the answer and
  pass it back. Do not answer a design question yourself. Only the user marks a goal `done`: when the child asks, ask the
  user.
- **A gap.** A gap is something the approved decisions do not settle that changes behaviour, an interface or a file
  format. When in doubt whether something is a gap or only an observation, it is a gap. A decision the implementation item covers that
  the child cannot meet is a gap too, never a change. A child that stopped at a gap has not failed: it recorded a
  `*(proposed)*` decision or an open question, put its id in the implementation item's `Blocked By`, marked the implementation item `blocked` and
  returned the pending ids. Put them to the user. Do not merge the branch, and keep its worktree, which holds the
  unfinished work. Once the user has answered, a new child in that same worktree records the answers, unblocks the implementation item
  and starts the run again.
- **An observation.** The child returns anything it noticed that is outside the implementation item and needs a decision or work of its
  own, one line saying what was seen, where and during which implementation item, and why it is not part of the implementation item. Check each
  reason: the parent moves back to the child anything that is a gap or part of the implementation item, and stops the run at once for
  the rest, as for a gap, before the merge. Only the user decides on a change. For each observation the user wants
  kept, the parent searches the open changes for one with the same cause or symptom and adds to it, or else records an
  `open` change in `<docs>/<changes>/<year>/` (not added to the target's `Spawned:`), and adds it to the implementation item's `Known
  gaps` as `[tracked: <change id>]`.
- **A failed commit.** If a commit or a merge commit fails, for example because the user is not there to give a signing
  passphrase, stop the run and leave the work staged.

## 4. Merge and clean up

When the child has finished, merge its work and remove the worktree.

1. **Merge only into a clean tree.** If your working tree is not clean, ask the user what to do with it before anything
   else. Then run `git merge <branch>`.
2. **Conflicts.** Regenerate the generated files that conflict (`STATUS.md`, the changes and goals indexes, the HTML). A
   conflict in code or design is not yours to settle: stop, keep the worktree and ask the user.
3. **Renumbering.** The child can give a new record (a change, decision, question, research topic or implementation item) a number that
   your branch took in the meantime. That is not a conflict to ask the user about: renumber it. The record already on
   your branch keeps its id, and the one from the branch you are merging gets the next free number, in its file name,
   its `Summary:` line and every reference that branch added, test names included. An id that was on your branch before
   the run never changes.
{{if.ids}}
   - A child numbers each new record with `dq-design next-id <series>` (all the numbers it needs in one call, such as `next-id TC-D:2 TC-Q`), which reserves the numbers, so this clash happens only for an id that was numbered by hand. Renumber that one as above. `check` and `build` report such an id (`id-unreserved`) before the merge. A child whose `next-id` fails (exit 1) waits until the remote can be reached or asks you, and never numbers a record by hand.
4. **Check.** The merge is correct when it has no conflicts, or only in generated files, and `dq-design build --strict`
   and the project's full build with its tests are clean on the merged tree. Look over the changed files; this is not a
   full code review. Commit what the regeneration and any renumbering changed. If the check is not clean, stop and keep
   the worktree.
5. **Clean up.** Delete the worktree by its exact selector, never `active`, and then its branch with `git branch -d
   <branch>`, also when the child was started by hand. Confirm that no child, worktree or branch of the run is left.
{{if.claims}}
   - A worktree deleted before the child ran `end-work` leaves its claims held: run `dq-design release <id>` for each id the run was to implement.
6. **Report** to the user: the merged branch, the commits, the changes recorded during the run, and the results of the
   tests and checks. List the records you renumbered, with their old and new ids.
