# dq-design: implementing with worktrees

Follow this when the user asks you to implement with worktrees. It is the run of `dq-design skill --implement`, with each
item implemented in a child worktree instead of in your working tree. You, the session the user talks to, are the
**parent**; a **child** is the agent working in one child worktree. Where a section below says subagent or implementer,
it means the child.

The **target** is a change (such as `P-C28`), a goal (such as `P-G1`), one or several implementation items, or, when the
user names none, the items that are ready. Read the guide (`dq-design skill`) first: its rules on approval, design gaps
and item status apply here too.

{{if.claims}}
## Claiming what you work on

Two sessions, on one machine or on two, can take the same id. Claim each id before any work on it starts, and give it
back when it is done.

- **Claim first.** Run `dq-design claim <id>` for the change, research topic or implementation item being started on: a
  change before it is accepted, an item before it is marked `in progress`. You, the parent, claim for each child's id
  before you hand it out; a child you do not start (one the user starts by hand) claims and releases its own.
- **A claim that is refused** (exit 1) means someone else holds the id. Leave it, take the next ready id with
  `dq-design ready --next --ai`, and tell the user when nothing else is ready.
- **Release after the merge.** Run `dq-design release <id>` for each child's id once you have merged that child's
  branch, never before, so a claim is not given up while the work is still outside your branch.

{{shared.Reaching the user}}

{{shared.Recording what you work on}}

In this run you set the goal and change keys in your own session. A child is a separate session and cannot see yours, so
each child sets and deletes its own `implementing` (see "What to tell the child").

{{shared.1. Settle the design before any code}}

## 2. Ask once about committing

Note the branch you are on and what `git status` shows, so that only the run's own changes are committed. If uncommitted
changes would get in the way of the merges, ask the user what to do with them.

A worktree run needs the user's permission to commit: each child commits on its own branch, which is how its work is
brought back, and you merge that branch into yours. Ask once, before the first worktree, and say that the answer covers
the whole run: the children's commits, your merges and the commit messages, which are written without asking again. If the user's prompt explicitly says to commit, that is a yes: do not ask.

- **Yes:** commit the settled design now, before the first worktree. A new worktree holds only committed work.
- **No:** the run does not start. Say so, and stop. `dq-design skill --implement` runs without worktrees and can leave
  its work staged.

## 3. Implement, in child worktrees

1. **Find the items.** `dq-design ready --ai --target <id>` shows what a target still needs; `--target` takes one id, so
   run it for each item when several are the target. When the user named none, take the items `dq-design ready --ai`
   lists as ready at the start of the run.
2. **Order them.** `dq-design ready --order` (and `--explain`) shows what depends on what. Items that do not depend on
   each other run in parallel, one child worktree each. An item that depends on another starts after that one is merged;
   tell the user when items they wanted in parallel cannot be. If the user asked for one at a time, do that. Every
   item gets its own child worktree, a single one too.
3. **Give each item to a child** in a new worktree (see "Worktrees" and "What to tell the child"), after printing
   `Handing off <item id> to a child: <summary>` for it (see "Status lines"). Start together all the items that can
   run now. Where you cannot start a child, do the item yourself, with the same rules.
4. **Wait** until every child of that batch has returned before merging any of them. If one failed, report it to the
   user instead of merging.
5. **Merge** each finished branch into yours with `git merge <branch>`. Regenerate generated files that conflict
   (`STATUS.md`, the changes and goals indexes, the HTML) in the next step. For a non-trivial conflict in code or
   design, stop and ask the user.
6. **Check:** run `dq-design build --strict` and the project's tests on the merged tree, and look over the changed
   files. This is not a full code review. Commit what the regeneration and any renumbering changed.

   Two children can give a new record (a change, decision, question, research topic or item) the same number. That is
   not a conflict to ask the user about: renumber it. The record already on your branch keeps its id, and the one from
   the branch you are merging gets the next free number, in its file name, its `Summary:` line and every reference that
   branch added, test names included. An id that was on your branch before the run never changes.
7. **Repeat** until nothing is left to implement in the target, or the user must act.

If a commit or a merge commit fails, for example because the user is not there to give a signing passphrase, stop the
run and leave the work staged.

A child's question or pending ids go to the user: say which child and item they come from, wait for the answer and pass
it back. Do not answer a design question yourself. A child that stopped at a gap has not failed: let the children that
are running finish, bring those back, start no new one, and put the pending ids to the user. Do not merge the branch of
the stopped child, and keep its worktree. Once the user has answered, a new child in that same worktree records the
answers, unblocks the item and finishes it.

{{text.worktrees}}

{{shared.A change stays in the parent}}

## Status lines

Print each as plain text, apart from `dq-design state`. The `<summary>` is the `Desc:` text of the `Summary:` line of
the change or item, and its title when it has none.

- Starting a change: `Implementing <change id>: <summary>`.
- Starting a goal, first: `Implementing goal <goal id>: <summary>`, then the change line as each of its changes starts.
- Each hand-off: `Handing off <item id> to a child: <summary>`.

## What to tell the child

The child starts without this conversation, so its task has to say:

- the item id and the target id;
- to work only in its own worktree, on its own branch;
- to run `dq-design worktree-setup --child` in that worktree before anything else, which copies the local settings and
  the listed git-ignored files from the main checkout and mutes end-of-turn hook notifications in that worktree;
- to run `dq-design state implementing <item id>` before it starts the item, to run `dq-design state implementing
  --delete` before returning, and to stop and report when a `state` call fails;
- to read `dq-design skill` first, then mark the item `in progress` and implement it with its code, tests, docs and
  status updates;
- to run the project's tests and `dq-design build --strict` before returning;
{{if.claims}}
- to claim and release nothing: you claimed its id before handing it over, and release it after the merge;
- to **commit the finished item on its own branch**, and never to merge;
- the rules under "A gap in the design" and "Part of the item, or not", including to record no change and to return
  each observation instead;
- how to reach you with a question (see "Worktrees");
- to return its branch, its commits, what it did, the test results, any pending ids, and any observations, each
  with a one-line reason it is not part of the item.

{{text.subagent-state}}

{{shared.A gap in the design}}

With worktrees the unfinished work is in the stopped child's worktree, not in your tree, and you stop only after the
running children are brought back (section 3).

{{shared.Part of the item, or not}}

{{shared.Research topics}}

## 4. End of the run

- A change whose `Spawned:` work is all finished is marked `done`, with an `Outcome:`. Run `dq-design build --strict`,
  and commit it.
- Only the user marks a goal `done`: ask.
- List the branches merged, the commits and their messages, and the results of the tests and checks.
- List the records you renumbered, with their old and new ids.
- List the changes the user had recorded during the run.
- Ask the user to review the merged result. **Remove no worktree or branch before the user says they are happy with
  it.**
- Then clean up as "Worktrees" says, and confirm that no child, worktree or branch of the run is left.
- Send the notification, as "Reaching the user" says, when you ask for the review.
