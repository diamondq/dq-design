# P-C126 The implementer task says how to run the test suite, so a subagent leaves no background work behind

Summary: P-C126 Status: done Scope: TC Desc: The task that `start-work` prints for an implementation item says to run the full suite once but not how, so a subagent starts it in the background (a background shell or a monitor), stops with that work still running and sends its final report again each time the work reports; the task and the guides should say to run it in the foreground and to leave nothing running.

- *Created:* 2026-12-26
- *Spawned:* `TC-D124`, `TC-I125`
- *Outcome:* The task that `start-work` prints and both implement guides tell a subagent to run the suite in the foreground and leave no background work running, and the parent takes no action on a repeated report (`TC-D124`, `TC-I125`).

Seen while implementing `P-C124` with `start-work` in this repository (`dq-design` 0.3.12). The subagent of `CX-I41`
returned its report, and the same report then reached the parent four times, each time with a notice that the agent
"stopped with background work of its own still running". The parent could only ignore the repeats; the user had to ask
why they came.

## What the agent was given

- **The task text.** `start-work` builds the task of each item. It says "Run the project's full test suite once, at the
  end of your work, and `dq-design build --strict` before returning". It does not say how to run it. The suite of this
  repository takes about five minutes, so a subagent is tempted to start it in the background and wait for it.
- **The guides.** `dq-design skill` and `dq-design skill --implement` say nothing about background work by a subagent.
- **What follows from it.** `TC-D101` and `TC-D105` already treat a subagent's background shell as a state that holds
  back the end message, so the design knows the pattern; it does not prevent it. A subagent that returns while its
  background work still runs is woken by each report of that work and sends its final report again.

## The problem

The parent receives the same hand-off report more than once, cannot tell a repeat from new work without reading it, and
the user is told about it. Nothing in the task or the guides tells the subagent to avoid the pattern, and the parent has
no step that stops a subagent whose work is finished.

## Proposed solution

1. **The task text of `start-work`.** The line about the suite becomes: run it in the foreground with a long timeout and
   write its output to a file; start no background command and no monitor; if one was started, wait for it and make
   sure none is still running before the final report.
2. **The guides.** `dq-design skill --implement` (and `--worktrees`), in the section on giving the task to a subagent,
   says the same, and that the parent, on a repeated report of a finished item, takes no action on it.
3. **The parent.** Optionally, the guide tells the parent to stop a subagent whose item is committed and which still
   reports (`TaskStop`), instead of reading each report again.
4. **Tests and release.** A test that the printed task contains the new text, and a `CHANGELOG.md` entry.

## Questions to settle when accepted

1. *(done; by TC-D124)* Is a foreground run always possible? The longest foreground command is ten minutes; a suite
   that outgrows it would need a background run. Should the text then say to wait for it and stop all of it before
   reporting? Yes: foreground first, with a background fallback that is waited for and stopped before the report.
2. *(done; by TC-D124)* Should the text be one line in the task, or also a rule in the guide that every subagent
   reads? Both: the task line and the implement guides.
3. *(done; by TC-D124)* Should the parent be told to stop a subagent that keeps reporting (point 3), or only to ignore
   the repeats? Ignore the repeats; the guide does not tell the parent to run `TaskStop`.

## To record when accepted

- A decision (proposed): the task of an implementation item says how to run the suite and that no background work may
  remain when the report is returned.
- An implementation item for the task text, the guide text, the test and a `CHANGELOG.md` entry.
