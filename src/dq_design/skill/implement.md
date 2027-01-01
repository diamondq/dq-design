# dq-design: implementing a change or a goal

Follow this when the user asks you to implement a change (such as `P-C28`) or a goal (such as `P-G1`). That change or
goal is the **target**. You, the session the user talks to, are the **parent**. Read the guide (`dq-design skill`)
first: its rules on approval, design gaps and implementation item status apply here too.

## The run: start-work, do what it prints, repeat

`dq-design start-work` and `dq-design end-work` run the cycle, so you record nothing by hand.

- **Start:** `dq-design start-work <target id>`. It records the run (the target, the answer about committing, and the git
  `HEAD` and `git status` at the start), starts what the target is, sets the `implementing` keys the session shows, and
  prints a status line and then one next action: what waits on the user, the question about committing, or the task for
  the next implementation item.
- **Repeat:** do what it prints, then run `dq-design start-work` with no id. It continues the run: it checks that the
  implementation item that just returned is `done`, that `dq-design build --strict` passes and, when the user chose to commit, that
  nothing beyond the starting `git status` is uncommitted, and then prints the next line. A check that fails prints why
  and exits non-zero: stop, deal with it (a gap or an observation goes to the user, an unclean tree is committed), and run
  it again.
- **End:** when it says nothing is left, run `dq-design end-work`. It deletes what the run recorded and prints the
  commits and the changes recorded during the run, and sends the finish notification. `dq-design end-work --abort` does
  the same for a run that stops early.
- **Live status.** `start-work`, each finished implementation item and `end-work` also update `live-status.js` beside the overview
  page of the main worktree (`[live] enabled`), so a run in a worktree shows there; you do nothing for it, and a write
  that fails prints one note and changes no exit status.
- **A run already recorded** in this session makes `start-work <id>` refuse and name it: `--restart` or `end-work --abort`
  clears it.
- **Only you** run `start-work` and `end-work`, never a subagent.
{{if.commit-per-implementation-item}}
- **Commit per implementation item.** `[work] commit_per_implementation_item` is on: `start-work` asks no question about committing, you
  commit the clearly related changed files before each implementation item and commit each finished implementation item, and any other changed file
  stops the run for the user (section 2).
{{if.claims}}
- **Claims.** `start-work` claims what it starts and `start-work` (no id) releases the implementation item that returned, when claims are
  on. `dq-design claim <id>` and `dq-design release <id>` stay as the lower-level commands, and a refused claim (exit 1)
  means someone else holds the id.
- **The lower-level commands** `dq-design state` and `dq-design notify` stay too, for what the run does not cover.

## Reaching the user

The user may be away during the run.

- **Name the id** in every question to the user: the change, goal, implementation item, decision or question it is about, or the
  target's when there is no narrower one.
{{text.hooks}}
{{if.no-hooks}}
- **With no hook,** before you ask, start `dq-design notify "<comment>" --id <id> --kind question --delay 60 --key <key>` in the
  background, where `<key>` is one word such as the target id. As soon as the user answers, run
  `dq-design notify --cancel <key>` in the same project root. A permission prompt cannot be covered this way.
- **When the run finishes or stops,** for example because a commit failed, send `dq-design notify "<comment>" --id <id> --kind aborted`
  at once, with hooks or without. `end-work` sends the notification of a run that finishes, so this is for a run that
  stops.
- {{text.notify-failure}}
- Only the parent notifies. A subagent sends nothing: it returns its question to you, and you ask the user.

## 1. Settle the design before any code

Do steps 1 to 3 of "Taking on a change" in `decisions.md` for each open change the target needs; a goal may need several.
A goal or an implementation item may also wait on questions and proposed decisions outside those changes: settle them the same way,
and record any implementation items still missing.

`dq-design ready --ai --target <id>` shows what the target needs and what is waiting on the user. Write no code until
nothing there waits on the user. `start-work` prints what waits on the user before anything else.

Read decisions through `dq-design show <id> [<id>...]` and `dq-design ready`, which print a superseded decision as its first line
only; do not open `archive.md` unless the user asks. `--history` prints the whole text of a superseded decision.

{{if.commit-per-implementation-item}}
## 2. Commit before and after each implementation item

`[work] commit_per_implementation_item` is on in this project, so you do not ask about committing: `start-work` starts the
run with the answer `yes`. An explicit `dq-design start-work --commit no` still wins for that run, and the run then goes
on as if the setting were off (stage each finished implementation item, propose one commit message at the end). The setting allows this
one pattern and no other commit.

- **Before each implementation item,** `start-work` looks at `git status`, before the first implementation item and before each next one. A changed
  file that is clearly related to the run (under `{{setting.docs}}/`, or named in the `Deliverables` or `Evidence` of
  the target or of its implementation items) is committed by you, with a message you write without asking. Any other changed file stops
  the run: ask the user what to do with it (commit, stash or leave it), then run `dq-design start-work` again.
- **After each implementation item,** commit it, as step 4 of "Implement, one implementation item at a time" says. The commit messages are yours.
- The acceptance step of `decisions.md` ("Ask whether to commit the acceptance") is unchanged: the setting does not make
  that commit automatic.

`start-work` recorded what `git status` showed at the start; the check before an implementation item looks at the whole of it.

{{if.no-commit-per-implementation-item}}
## 2. Ask once about committing

`start-work` prints this as the next action when nothing else waits on the user. Ask the user once whether to commit
after each implementation item. Say that the answer covers the whole run and the commit messages, which you write without asking again.
If the user's prompt explicitly says to commit, that is a yes: do not ask. Give the
answer with `dq-design start-work --commit yes` or `dq-design start-work --commit no` (a first call may carry it:
`dq-design start-work <target id> --commit yes`).

- **Yes:** commit the settled design now, before the first implementation item (`start-work` lists what changed since the start).
- **No:** carry on, stage each finished implementation item, and propose one commit message at the end.

`start-work` recorded what `git status` showed at the start, so that only the run's own changes are committed or staged.

## 3. Implement, one implementation item at a time

Repeat until `dq-design start-work` says nothing is left, or the user must act:

1. **Run `dq-design start-work`.** It prints the hand-off line (see "Status lines") and the task for the subagent.
2. **Give the task to a subagent**, every implementation item, however many remain, exactly as printed: it starts without this
   conversation, and the tool builds the task so that it says what the subagent must do. Wait for it to return.
   The task has the subagent run the suite in the foreground and leave no background work running (`TC-D124`). Take no
   action on a repeated report of an implementation item that is already finished.
3. **Check:** look over the changed files. This is not a full code review. `start-work` runs `dq-design build --strict`
   for you. Do not rerun the test suite: trust the result the subagent reported. Run the suite yourself only when its
   report names no test result.
4. **Commit** the implementation item, or stage it if the user said not to commit. If a commit fails, for example because the user is
   not there to give a signing passphrase, stop the run and leave the work staged.

Do the implementation item yourself, with the same rules, only when you have no subagents.

## A change stays in the parent

Do everything about a change yourself, also one inside a goal: accepting it, settling its questions and decisions,
recording its implementation items and closing it with an `Outcome:`. Only an implementation item goes to a subagent (a research topic
may too), so a change with no implementation items is done entirely by you.

## Status lines

`start-work` prints an instruction, then the status as one fenced `text` block of three lines (the change line, the hand-off
line and the summary), then the rest of its output for the subagent. Tool output is not shown to the user, so report the
block exactly, as the text of your next message and before any tool call. The `<summary>` is the `Desc:` text of the
`Summary:` line of the change or implementation item, and its title when it has none.

- Starting a change: `Implementing <change id>: <summary>`.
- Starting a goal, first: `Implementing goal <goal id>: <summary>`, then the change line as each of its changes starts.
- Each hand-off: `<change id> stands at <n> of <m> implementation items done. Handing off <implementation item id> to a subagent: <summary>`, with `m`
  the implementation items the change spawned and `n` those that are `done`, counted per change, also inside a goal. A change that
  spawned no implementation items has no prefix.

## A gap in the design

A gap is something the approved decisions do not settle that changes behaviour, an interface or a file format. Choices
inside the code are the implementer's own. When in doubt whether something is a gap or only an observation, it is a gap.
A decision the implementation item `Covers:` that the implementer cannot meet is a gap too (or part of the implementation item, if it can be met with
more work), never a change.

For a gap, the implementer records **one** of a `*(proposed)*` decision (when it can say what the answer should be) or
an open question (when it cannot), puts its id in the implementation item's `Blocked By`, marks the implementation item `blocked`, stops, and returns
the pending ids.

The parent then stops too and puts them to the user: the unfinished work is still in the tree and would get mixed into
the next commit. Once they are answered, record the answers, unblock the implementation item and give it to a new subagent to resume
(`dq-design start-work` prints its task again).
{{if.ids}}
- The implementer takes the number of a record it writes (a proposed decision, an open question) from `dq-design next-id <series>`, never by looking through the files (several series and counts go in one call, `next-id TC-D:2 TC-Q`). If `next-id` fails (exit 1), it waits until the remote can be reached or returns the question to the parent, and never numbers a record by hand; `check` and `build` report an id that `next-id` did not reserve (`id-unreserved`).

## Part of the implementation item, or not

Anything needed for the implementation item to do what its `Covers:` decisions say, including tests for its edge cases, is part of the
implementation item. Do it; do not record it for later.

Anything else noticed that is outside the implementation item and needs a decision or work of its own, such as a cleanup, an
improvement or a bug in other code, is an observation. The implementer records no change for it and does not fix it: it
carries on with its implementation item and returns the observation. Return one only for that, not for each flaky test, each cleanup or
each place the same thing recurs.

- **Return it with a reason.** For each observation the implementer returns one line saying what was seen, where and
  during which implementation item, and why it is not part of the implementation item.
- **The parent checks, then stops.** The parent moves any observation that is a gap or part of the implementation item back into the
  implementation item, and stops the run at once for the rest, as for a gap. The unfinished work is still in the tree, so it makes no
  commit until the user has answered.
- **Only the user decides on a change.** The parent puts the observations to the user. For each one the user wants
  kept, the parent searches the open changes for one with the same cause or symptom and adds to it, or else records an
  `open` change in `<docs>/<changes>/<year>/` (not added to the target's `Spawned:`), and adds it to the implementation item's `Known
  gaps` as `[tracked: <change id>]`. Then the run resumes.

## Research topics

A subagent may do a research topic that the target needs. The parent then stops for the user to act on the result.

## 4. End of the run

- A change whose `Spawned:` work is all finished is marked `done`, with an `Outcome:`. In the same change, unblock every
  record that waits on it (the last prompt of `start-work` names them): remove its id from each `Blocked By` or
  `blocked; by`, and when nothing is left an implementation item becomes `todo`, a decision `proposed`, a question or research topic
  `todo`, and a change `open` (always `open`, never the status it had before). Run `dq-design build --strict`,
  and commit or stage it like an implementation item.
- Only the user marks a goal `done`: ask.
- Run `dq-design end-work`. It lists the commits since the start and the changes recorded during the run, and sends the
  notification. List them for the user, or propose the one commit message if the user said not to commit.
