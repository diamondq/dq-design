# P-C99 `start-work` prints the status lines but the user never sees them, so it must tell the agent to report them

Summary: P-C99 Status: done Scope: TC Desc: `TC-D95` (4) says the parent prints the status lines as plain text and `TC-D97` has `start-work` print them, but the user sees the agent's reply and not tool output, so the lines never reach them; `start-work` prints a note after the status lines telling the agent to repeat them in its reply, and the decisions and the guides say so.

- *Created:* 2026-12-17
- *Spawned:* TC-D99, TC-I95
- *Outcome:* `start-work` prints a note after the status lines that start its output, asking the agent to repeat them
  to the user in its reply, word for word; no note when there is no status line, and `end-work` is unchanged; the two
  implement guides say so and `CHANGELOG.md` has the entry (`TC-D99`, `TC-I95`).

Seen in use: `start-work` prints `Implementing <change id>: <summary>` and `<change id> stands at <n> of <m> items done.
Handing off <item id> to a subagent: <summary>`, and the guides say "you print none of them yourself". The lines are
tool output, which the user does not see, so the status lines that `TC-D95` (4) wants the user to read never reach
them. The agent has to say them in its reply.

Already done in code, before this change was recorded (commit `5f4c1e7`, tests in `94fb3cb`):

- `src/dq_design/workrun.py`: `with_report_note` puts the note `Report the status line(s) above to the user in your
  reply, word for word: the user does not see tool output.` after the status lines that start the output, and nothing
  when there are none (a question or a next action only).
- `src/dq_design/cli.py`: `start-work` prints its lines through it.
- `implement.md` and `implement-worktrees.md`: "Status lines" now says to repeat the lines in the reply as the note
  says, in place of "you print none of them yourself".
- `tests/test_checks.py`: the change-start test expects the note, and the guide test expects the new wording.

What is left is the design record: `TC-D95` (4) says "The parent prints each as plain text" and `TC-D97` (1) says
`start-work` "prints a status line and then one next action"; both stand, but neither says the note exists, and the
output now has three lines, not two.

## Questions to settle when accepted

1. *(done; by TC-D99)* Is the fix a new decision that modifies `TC-D97` (adding the note to (1)), or is it enough to
   edit nothing and record only an implementation item for the already-committed code? Settled 2026-12-17: a new
   decision that modifies `TC-D97`, because the output shape it fixes has changed.
2. *(done; by TC-D99)* Does `end-work` need the same note? Settled 2026-12-17: no; it prints no status line today (it
   lists commits and changes).
3. *(done; by TC-D99)* Is the note's wording fixed by the decision, or left to the tool? Settled 2026-12-17: the
   decision fixes only that the note exists, comes right after the leading status lines and asks the agent to repeat
   them word for word; the exact text is the tool's.

## To record when accepted

- A decision (proposed; modifies `TC-D97`): `start-work` prints a note after the status lines that start its output,
  asking the agent to report them to the user, because tool output is not shown; no note when there is no status line.
- An implementation item, created as `done` with evidence `5f4c1e7` and `94fb3cb`, for the code, the two guides and the
  tests.
- A `CHANGELOG.md` entry (`TC-D97`'s output gains a line).
