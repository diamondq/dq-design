# dq-design: implementing a change or a goal

Follow this when the user asks you to implement a change (such as `P-C28`) or a goal (such as `P-G1`). That change or
goal is the **target**. You, the session the user talks to, are the **parent**. Read the guide (`dq-design skill`)
first: its rules on approval, design gaps and item status apply here too.

{{if.claims}}
## Claiming what you work on

Two sessions, on one machine or on two, can take the same id. Claim each id before any work on it starts, and give it
back when it is done.

- **Claim first.** Run `dq-design claim <id>` for the change, research topic or implementation item you are starting on:
  a change before it is accepted, an item before it is marked `in progress`. You claim for a subagent, which claims and
  releases nothing itself.
- **A claim that is refused** (exit 1) means someone else holds the id. Leave it, take the next ready id with
  `dq-design ready --next --ai`, and tell the user when nothing else is ready.
- **Release when done:** `dq-design release <id>` once the item, research topic or change is marked `done`.

## Reaching the user

The user may be away during the run.

- **Name the id** in every question to the user: the change, goal, item, decision or question it is about, or the
  target's when there is no narrower one.
{{text.hooks}}
{{if.no-hooks}}
- **With no hook,** before you ask, start `dq-design notify "<summary>" --id <id> --delay 60 --key <key>` in the
  background, where `<key>` is one word such as the target id. As soon as the user answers, run
  `dq-design notify --cancel <key>` in the same project root. A permission prompt cannot be covered this way.
- **When the run finishes or stops,** for example because a commit failed, send
  `dq-design notify "<summary>" --id <id>` at once, with hooks or without.
- {{text.notify-failure}}
- Only the parent notifies. A subagent sends nothing: it returns its question to you, and you ask the user.

## Recording what you work on

Record what you are working on with `dq-design state`, so the session shows it. If a `state` call fails, stop and report
it.

- **A goal:** `dq-design state implementing-goal <id>` as soon as you start working on it.
- **A change:** `dq-design state implementing-change <id>` as soon as you start working on it, after the goal call when
  the change is part of a goal. Each later change of a goal replaces the earlier value.
- **Each implementation item:** `dq-design state implementing <id>` before you start its work. The value moves on to the
  next item. A standalone item with no change or goal needs only this call.
- **At the very end of the run,** delete each key you set: `dq-design state <key> --delete`.

## 1. Settle the design before any code

Do steps 1 to 3 of "Taking on a change" in `decisions.md` for each open change the target needs; a goal may need several.
A goal or an item may also wait on questions and proposed decisions outside those changes: settle them the same way,
and record any implementation items still missing.

`dq-design ready --ai --target <id>` shows what the target needs and what is waiting on the user. Write no code until
nothing there waits on the user.

## 2. Ask once about committing

Ask the user once whether to commit after each item. Say that the answer covers the whole run and the commit messages,
which you write without asking again. If the user's prompt explicitly says to commit, that is a yes: do not ask.

- **Yes:** commit the settled design now, before the first item.
- **No:** carry on, stage each finished item, and propose one commit message at the end.

Note what `git status` shows now, so that only the run's own changes are committed or staged.

## 3. Implement, one item at a time

Repeat until `dq-design ready --next --ai --target <id>` shows nothing left to implement, or the user must act:

1. **Take the next item** from that command, and record it (see "Recording what you work on").
2. **Give it to a subagent**, every item, however many remain (see "What to tell the subagent"), after printing
   `Handing off <item id> to a subagent: <summary>` (see "Status lines"). Wait for it to return.
3. **Check:** run `dq-design build --strict` yourself and look over the changed files. This is not a full code review.
   Do not rerun the test suite: trust the result the subagent reported. Run the suite yourself only when its report
   names no test result.
4. **Commit** the item, or stage it if the user said not to commit. If a commit fails, for example because the user is
   not there to give a signing passphrase, stop the run and leave the work staged.

Do the item yourself, with the same rules, only when you have no subagents.

## A change stays in the parent

Do everything about a change yourself, also one inside a goal: accepting it, settling its questions and decisions,
recording its items and closing it with an `Outcome:`. Only an implementation item goes to a subagent (a research topic
may too), so a change with no items is done entirely by you.

## Status lines

Print each as plain text, apart from `dq-design state`. The `<summary>` is the `Desc:` text of the `Summary:` line of
the change or item, and its title when it has none.

- Starting a change: `Implementing <change id>: <summary>`.
- Starting a goal, first: `Implementing goal <goal id>: <summary>`, then the change line as each of its changes starts.
- Each hand-off: `Handing off <item id> to a subagent: <summary>`.

## What to tell the subagent

The subagent starts without this conversation, so its task has to say:

- the item id and the target id;
- to read `dq-design skill` first and nothing else from the guide (never `skill --implement`, which is for the parent
  alone), then implement the item with its code, tests, docs and status updates;
- to run the project's full test suite once, at the end of its work, and `dq-design build --strict` before returning;
{{if.claims}}
- to claim and release nothing: you claimed the item before handing it over;
- **never to commit or stage**;
- the rules under "A gap in the design" and "Part of the item, or not", including to record no change and to return
  each observation instead;
- to return what it did, the test result (the command it ran and the outcome), any pending ids, and any observations,
  each with a one-line reason it is not part of the item.

{{text.subagent-no-state}}
{{text.subagent-state}}

## A gap in the design

A gap is something the approved decisions do not settle that changes behaviour, an interface or a file format. Choices
inside the code are the implementer's own. When in doubt whether something is a gap or only an observation, it is a gap.
A decision the item `Covers:` that the implementer cannot meet is a gap too (or part of the item, if it can be met with
more work), never a change.

For a gap, the implementer records **one** of a `*(proposed)*` decision (when it can say what the answer should be) or
an open question (when it cannot), puts its id in the item's `Blocked By`, marks the item `blocked`, stops, and returns
the pending ids.

The parent then stops too and puts them to the user: the unfinished work is still in the tree and would get mixed into
the next commit. Once they are answered, record the answers, unblock the item and give it to a new subagent to resume.

## Part of the item, or not

Anything needed for the item to do what its `Covers:` decisions say, including tests for its edge cases, is part of the
item. Do it; do not record it for later.

Anything else noticed that is outside the item and needs a decision or work of its own, such as a cleanup, an
improvement or a bug in other code, is an observation. The implementer records no change for it and does not fix it: it
carries on with its item and returns the observation. Return one only for that, not for each flaky test, each cleanup or
each place the same thing recurs.

- **Return it with a reason.** For each observation the implementer returns one line saying what was seen, where and
  during which item, and why it is not part of the item.
- **The parent checks, then stops.** The parent moves any observation that is a gap or part of the item back into the
  item, and stops the run at once for the rest, as for a gap. The unfinished work is still in the tree, so it makes no
  commit until the user has answered.
- **Only the user decides on a change.** The parent puts the observations to the user. For each one the user wants
  kept, the parent searches the open changes for one with the same cause or symptom and adds to it, or else records an
  `open` change in `<docs>/<changes>/<year>/` (not added to the target's `Spawned:`), and adds it to the item's `Known
  gaps` as `[tracked: <change id>]`. Then the run resumes.

## Research topics

A subagent may do a research topic that the target needs. The parent then stops for the user to act on the result.

## 4. End of the run

- A change whose `Spawned:` work is all finished is marked `done`, with an `Outcome:`. Run `dq-design build --strict`,
  and commit or stage it like an item.
- Only the user marks a goal `done`: ask.
- List the commits and their messages, or propose the one commit message if the user said not to commit.
- List the changes the user had recorded during the run.
- Send the notification, as "Reaching the user" says.
