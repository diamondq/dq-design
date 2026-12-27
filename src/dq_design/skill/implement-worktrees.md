# dq-design: implementing with worktrees

Follow this when the user asks you to implement with worktrees. It is the run of `dq-design skill --implement`, with each
item implemented in a child worktree instead of in your working tree. You, the session the user talks to, are the
**parent**; a **child** is the agent working in one child worktree. Where a section below says subagent or implementer,
it means the child.

The **target** is a change (such as `P-C28`), a goal (such as `P-G1`), one or several implementation items, or, when the
user names none, the items that are ready. Read the guide (`dq-design skill`) first: its rules on approval, design gaps
and item status apply here too.

{{shared.The run: start-work, do what it prints, repeat}}

In this run `start-work` sets the goal and change keys in your own session, and the task it prints tells each child to
set and delete its own `implementing`, because a child is a separate session that cannot see yours.

{{if.claims}}
- A child you did not start through `start-work` (one the user starts by hand) claims and releases its own id.

{{shared.Reaching the user}}

{{shared.1. Settle the design before any code}}

{{if.commit-per-item}}
## 2. Commit before each child worktree and after each item

`[work] commit_per_implementation_item` is on in this project, so you do not ask about committing: `start-work` starts
the run with the answer `yes`, which a worktree run needs because each child commits on its own branch. An explicit
`dq-design start-work --commit no` still wins for that run, and a worktree run with the answer `no` does not start: say
so, run `dq-design end-work --abort`, and stop. The setting allows this one pattern and no other commit.

- **Before each child worktree,** you do the check, not the child, because a new worktree holds only committed work:
  `start-work` looks at `git status` before it hands off the item. A changed file that is clearly related to the run
  (under `{{setting.docs}}/`, or named in the `Deliverables` or `Evidence` of the target or of its items) is committed by
  you, with a message you write without asking. Any other changed file stops the run: ask the user what to do with it
  (commit, stash or leave it), then run `dq-design start-work` again. The children do not check their own tree.
- **After each item,** the child commits it on its own branch, and you commit what the merge and the regeneration of
  the generated files changed (step 6 of "Implement, in child worktrees"). The commit messages are yours.
- The acceptance step of `decisions.md` ("Ask whether to commit the acceptance") is unchanged: the setting does not make
  that commit automatic.

Note the branch you are on and what `git status` shows (`start-work` records it), so that only the run's own changes are
committed. If uncommitted changes would get in the way of the merges, ask the user what to do with them.

{{if.no-commit-per-item}}
## 2. Ask once about committing

`start-work` prints this as the next action when nothing else waits on the user. Note the branch you are on and what
`git status` shows (`start-work` records it), so that only the run's own changes are committed. If uncommitted changes would get in the way of the merges, ask the user what to do with
them.

A worktree run needs the user's permission to commit: each child commits on its own branch, which is how its work is
brought back, and you merge that branch into yours. Ask once, before the first worktree, and say that the answer covers
the whole run: the children's commits, your merges and the commit messages, which are written without asking again. If
the user's prompt explicitly says to commit, that is a yes: do not ask. Give the answer with `dq-design start-work
--commit yes` or `dq-design start-work --commit no` (a first call may carry it: `dq-design start-work <target id>
--commit yes`).

- **Yes:** commit the settled design now, before the first worktree. A new worktree holds only committed work.
- **No:** the run does not start. Say so, run `dq-design end-work --abort`, and stop. `dq-design skill --implement` runs
  without worktrees and can leave its work staged.

## 3. Implement, in child worktrees

Repeat until `dq-design start-work` says nothing is left, or the user must act:

1. **Find the items.** `dq-design ready --ai --target <id>` shows what a target still needs; `--target` takes one id, so
   run it for each item when several are the target. When the user named none, take the items `dq-design ready --ai`
   lists as ready at the start of the run. Read decisions through `dq-design show <id> [<id>...]` and `dq-design ready`, which print
   a superseded decision as its first line only; do not open `archive.md` unless the user asks (`--history` prints the
   whole text).
2. **Order them.** `dq-design ready --order` (and `--explain`) shows what depends on what. Items that do not depend on
   each other run in parallel, one child worktree each, when the user asks for that: `start-work` hands off one item at
   a time, so otherwise run one child at a time. An item that depends on another starts after that one is merged; tell
   the user when items they wanted in parallel cannot be. Every item gets its own child worktree, a single one too.
3. **Run `dq-design start-work`.** It prints the hand-off line (see "Status lines") and the task for the child. Give
   the task to a child in a new worktree (see "Worktrees"), exactly as printed: it starts without this conversation, and
   the tool builds the task so that it says what the child must do. The task has the child run the suite in the
   foreground and leave no background work running (`TC-D124`). Take no action on a repeated report of an item that is
   already finished. Where you cannot start a child, do the item yourself, with the same rules.
4. **Wait** until every child of that batch has returned before merging any of them. If one failed, report it to the
   user instead of merging.
5. **Merge** each finished branch into yours with `git merge <branch>`. Regenerate generated files that conflict
   (`STATUS.md`, the changes and goals indexes, the HTML) in the next step. For a non-trivial conflict in code or
   design, stop and ask the user.
6. **Check:** run the project's tests on the merged tree, and look over the changed files. This is not a full code
   review. `start-work` runs `dq-design build --strict` for you. Commit what the regeneration and any renumbering
   changed.

   A child can give a new record (a change, decision, question, research topic or item) a number that your branch
   already has. That is not a conflict to ask the user about: renumber it. The record already on your branch keeps its
   id, and the one from the branch you are merging gets the next free number, in its file name, its `Summary:` line and
   every reference that branch added, test names included. An id that was on your branch before the run never changes.
{{if.ids}}
   - A child numbers each new record with `dq-design next-id <series>`, which reserves the number, so this clash happens only for an id that was numbered by hand. Renumber that one as above. `check` and `build` report such an id (`id-unreserved`) before the merge. A child whose `next-id` fails (exit 1) waits until the remote can be reached or asks you, and never numbers a record by hand.
7. **Repeat:** run `dq-design start-work`. It checks the merged item is `done` in your tree, so merge first.

If a commit or a merge commit fails, for example because the user is not there to give a signing passphrase, stop the
run and leave the work staged.

A child's question or pending ids go to the user: say which child and item they come from, wait for the answer and pass
it back. Do not answer a design question yourself. A child that stopped at a gap has not failed: put the pending ids to
the user. Do not merge the branch of the stopped child, and keep its worktree. Once the user has answered, a new child in
that same worktree records the answers, unblocks the item and finishes it.

{{text.worktrees}}

{{shared.A change stays in the parent}}

## Status lines

`start-work` prints an instruction, then the status as one fenced `text` block of three lines (the change line, the hand-off
line and the summary), then the rest of its output for the child. Tool output is not shown to the user, so report the
block exactly, as the text of your next message and before any tool call. The `<summary>` is the `Desc:` text of the
`Summary:` line of the change or item, and its title when it has none.

- Starting a change: `Implementing <change id>: <summary>`.
- Starting a goal, first: `Implementing goal <goal id>: <summary>`, then the change line as each of its changes starts.
- Each hand-off: `<change id> stands at <n> of <m> items done. Handing off <item id> to a child: <summary>`, with `m`
  the items the change spawned and `n` those that are `done`, counted per change, also inside a goal. A change that
  spawned no items has no prefix.

{{shared.A gap in the design}}

With worktrees the unfinished work is in the stopped child's worktree, not in your tree.

{{shared.Part of the item, or not}}

{{shared.Research topics}}

## 4. End of the run

- A change whose `Spawned:` work is all finished is marked `done`, with an `Outcome:`. In the same change, unblock every
  record that waits on it (the last prompt of `start-work` names them): remove its id from each `Blocked By` or
  `blocked; by`, and when nothing is left an item becomes `todo`, a decision `proposed`, a question or research topic
  `todo`, and a change `open` (always `open`, never the status it had before). Run `dq-design build --strict`,
  and commit it.
- Only the user marks a goal `done`: ask.
- Run `dq-design end-work`. It lists the commits since the start and the changes recorded during the run, and sends the
  notification. List them for the user, with the branches merged and the results of the tests and checks.
- List the records you renumbered, with their old and new ids.
- Ask the user to review the merged result. **Remove no worktree or branch before the user says they are happy with
  it.**
- Then clean up as "Worktrees" says, and confirm that no child, worktree or branch of the run is left.
- Send `dq-design notify "<comment>" --id <id> --kind question` when you ask for the review.
