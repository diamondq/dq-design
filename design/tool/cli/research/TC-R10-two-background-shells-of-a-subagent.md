# TC-R10 When a subagent has two background shells, does the end of each give its own `SubagentStart`

Findings for `TC-R10`, observed on 2026-12-20 for `TC-D101` (2) and the limit noted in `TC-R9`. Subsystem: `TC`
(command line). Claude Code 2.1.332 on Windows, Sonnet 5.5, auto mode.

## Summary

- **Yes: each shell's end gives its own `SubagentStart` of the subagent**, followed by its own `SubagentStop`. This held
  for two shells that end 42 seconds apart and for two that end 3 seconds apart.
- A count of background shells per subagent, up on each `PostToolUse` of a background shell call and down on each
  `SubagentStart` of an agent whose count is above zero, would therefore stay right in both runs, and be zero only after
  the last shell ended. The marker of `TC-D101` (2), which the first `SubagentStart` clears, would be wrong after the
  first end of two.
- `SubagentStart` names only the agent, not the shell, so the count cannot say which shell ended; only that one did.

## Method

The throwaway project of `TC-R7` and `TC-R9`, with the same hook log. Claude Code ran in `tmux`.

## Run 1: two shells that end well apart

Prompt: a background subagent starts `Start-Sleep 20`, then `Start-Sleep 60`, each with `run_in_background`, and ends
its turn.

| Time | Event |
|---|---|
| 14:03:32.2 | `PostToolUse` background shell 1 (20 s) |
| 14:03:34.0 | `PostToolUse` background shell 2 (60 s) |
| 14:03:36.3 | `SubagentStop` (the hand-off) |
| 14:03:52.5 | `SubagentStart` (shell 1 ended, 20 s after its start), `SubagentStop` at 14:03:53.7 |
| 14:04:34.3 | `SubagentStart` (shell 2 ended, 60 s after its start), `SubagentStop` at 14:04:35.5 |

Between 14:03:53 and 14:04:34 the second shell still ran, and no marker set by the first `SubagentStart` and cleared by
it would have said so.

## Run 2: two shells that end at nearly the same time

Prompt: a background subagent starts two `Start-Sleep 20` in one message, each with `run_in_background`, and ends its
turn.

| Time | Event |
|---|---|
| 14:05:28.8 and 14:05:28.9 | `PostToolUse` of both background shells |
| 14:05:30.1 | `SubagentStop` (the hand-off) |
| 14:05:49.1 | `SubagentStart` (first end), then the subagent's report |
| 14:05:52.4 | `SubagentStop` |
| 14:05:52.5 | `SubagentStart` (second end), `SubagentStop` at 14:05:53.8 |

The two `SubagentStart` events came 3 seconds apart, the second right after the first run's `SubagentStop`.

## Not covered

- Whether three or more shells that end in one second give one event each.
- A shell that is killed before its time: whether a `SubagentStart` follows.
- Two shells of two different subagents (the `agent_id` keeps them apart).
