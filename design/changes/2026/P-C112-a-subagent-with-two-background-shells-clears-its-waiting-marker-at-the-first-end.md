# P-C112 A subagent with two background shells clears its waiting marker at the end of the first one

Summary: P-C112 Status: done Scope: TC Desc: the waiting-on-a-shell marker of `TC-D101` (2) is one file per subagent that the next `SubagentStart` removes, so when a subagent has two background shells the end of the first clears it while the second still runs; count the shells instead (up on a background shell call, down on a `SubagentStart`).

- *Created:* 2026-12-20
- *Spawned:* `TC-R10`, `TC-D105`, `TC-I101`
- *Outcome:* the waiting state of a subagent is one marker per background shell, named by the `backgroundTaskId` of the `PostToolUse` result, and each `SubagentStart` of the agent removes the oldest (`TC-D105`, `TC-I101`; `TC-R10` found that each shell's end gives its own `SubagentStart`). The one-hour age limit stands and covers a shell that is killed with no event.

Raised on 2026-12-20 while closing `P-C104`, as the limit noted in `TC-R9` and in the outcome of `P-C104`. This change is the
record only: no decision is written and nothing is implemented, apart from the research topic below.

What the code does today (`src/dq_design/agent_hooks.py` and `src/dq_design/notify.py`, for `TC-D101` and `TC-I97`):

- A `PostToolUse` of a subagent's background `Bash` or `PowerShell` call sets one *waiting* marker per `agent_id`, and a
  second such call sets the same file again.
- The next `SubagentStart` of that `agent_id` removes the marker, and the `SubagentStop` after it removes the running one.
- With two shells the first end removes the waiting marker while the second shell runs, so a main `idle_prompt` in that
  time sends the end message, which `TC-D101` means to prevent. The age limit of one hour (the implementation's choice)
  is the only other end of the marker.

What is known: `TC-R10` found that the end of each shell gives its own `SubagentStart` of the subagent, for two shells
that end 42 seconds apart and for two that end 3 seconds apart. A count per `agent_id`, up on each background shell call
and down on each `SubagentStart` of an agent whose count is above zero, would be right in both runs. `SubagentStart`
names the agent only, so the count cannot say which shell ended, which is enough. Not tested: three or more shells that
end in one second, and a shell that is killed early (the age limit covers it).

## Questions to settle when accepted

1. *(done; by TC-D105)* Is the count to be kept as a file per agent that holds the number (read and written under a lock, since two hooks can run
   at the same time), or as one marker file per shell, named by the `backgroundTaskId` of the `PostToolUse` result, with a
   `SubagentStart` removing the oldest one? The second needs no lock, because each hook touches its own file; I
   recommend it.
2. *(done; by TC-D105)* Does the age limit stay one hour for each shell marker? A shell that runs longer than an hour is not seen after that.
   I recommend no change; the length was left to the implementation by `TC-D101`.

## To record when accepted

- A decision (proposed; modifies `TC-D101`) that the waiting state of a subagent is a count of its background shells,
  raised by a background shell call of the subagent and lowered by each `SubagentStart` of it while the count is above
  zero, and that the end message is held back while any subagent of the session has a count above zero.
- An implementation item for the change in `agent_hooks.py` and `notify.py`, with tests for two shells that end apart,
  two that end together and a `SubagentStart` that finds no shell, and a `CHANGELOG.md` entry.
