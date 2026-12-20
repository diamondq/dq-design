# TC-R7 Does Claude Code raise `idle_prompt` while a background subagent is running

Findings for `TC-R7`, observed on 2026-12-20 for `P-C104`. Subsystem: `TC` (command line). Claude Code 2.1.332 on
Windows, Sonnet 5.5, auto mode.

## Summary

- **A subagent that is actively working holds `idle_prompt` back.** No `idle_prompt` came in the 154 seconds between the
  main agent's `Stop` and the subagent's `SubagentStop`. `idle_prompt` came 60 seconds after the main agent's next `Stop`,
  which followed the subagent's end.
- **A subagent that is waiting on its own background shell does not.** `idle_prompt` came 60 seconds after the main
  `Stop`, while Claude Code's task list still showed the subagent ("waiting on 1 shell"). Its `SubagentStop` had already
  fired 6 seconds after the main `Stop`, and a `SubagentStart` followed when the shell ended.
- The documentation's rule (`TC-R2`: `idle_prompt` only if no background agent is still running) holds for the first
  case and is not the whole story for the second: "running" for `idle_prompt` follows the hook events, not the task
  list.
- A marker set by `SubagentStart` and removed by `SubagentStop` (`TC-D101` (2)) therefore does not cover the second
  case: the marker is gone when `idle_prompt` arrives. In the first case the marker is not needed, because Claude Code
  sends no `idle_prompt` anyway.
- Every subagent end also woke the main agent: a `UserPromptSubmit` (the task notification) at the same second as the
  `SubagentStop`, then a `Stop`. An end message after that `idle_prompt` is correct, since the main agent has ended its
  turn and the user is the one it waits for.

## Method

A throwaway project (a git repository outside this one, in the session scratchpad) whose `.claude/settings.json` ran one
command for `Notification`, `Stop`, `SubagentStart`, `SubagentStop` and `UserPromptSubmit`. The command wrote a time
stamp and the event name, `notification_type`, `agent_id` and `agent_type` to a log. Claude Code ran in a `tmux` session
and was given the prompt below; nothing was typed after it. The hooks load only after the user trusts the folder.

## Run 1: a subagent that waits on a background shell

Prompt: launch one background general-purpose subagent that runs `Start-Sleep 170`, then end the turn with "launched".

| Time | Event |
|---|---|
| 13:17:23 | `UserPromptSubmit` |
| 13:17:25 | `SubagentStart` ab42 (general-purpose) |
| 13:17:25 | `Stop` (main) |
| 13:17:26 | `SubagentStop` a025 (`agent_type` empty; not the subagent, probably a helper of Claude Code) |
| 13:17:31 | `UserPromptSubmit`, `SubagentStop` ab42: the subagent moved its sleep to a background shell and ended |
| 13:17:33 | `Stop`, `UserPromptSubmit`, `SubagentStop` a46d (empty `agent_type`) |
| 13:17:34 | `Stop` |
| **13:18:34** | **`Notification` `idle_prompt`** (60 s after the last `Stop`) |
| 13:20:19 | `SubagentStart` ab42 again (the shell ended) |
| 13:20:20 | `SubagentStop` ab42, `UserPromptSubmit` |
| 13:20:22 | `Stop` |

From 13:17:31 to 13:20:19 the task list showed the subagent as "waiting on 1 shell". `idle_prompt` came inside that time.

## Run 2: a subagent that works the whole time

Prompt: launch one background general-purpose subagent that makes 14 sequential PowerShell calls of `Start-Sleep 10`,
then end the turn with "launched".

| Time | Event |
|---|---|
| 13:20:50 | `UserPromptSubmit` |
| 13:20:52 | `SubagentStart` a561 |
| 13:20:53 | `Stop` (main) |
| | no event for 154 seconds; the task list shows the subagent working ("2m 10s") |
| 13:23:27 | `UserPromptSubmit`, `SubagentStop` a561 |
| 13:23:28 | `Stop` |
| **13:24:28** | **`Notification` `idle_prompt`** (60 s after the `Stop`) |

## What this means for `P-C104` and `TC-D101`

- `TC-D101` (6) withdraws the decision if Claude Code never raises `idle_prompt` while a subagent runs. That is not the
  finding: it does, in the case of a subagent that has handed its work to a background shell.
- The case of that message is the one the user saw in medialy only if the subagents there waited on background shells.
  The medialy log of six `SubagentStop` one second after a main `Stop` is consistent with this, and also with the plain
  case of a subagent that simply finishes: a `Stop` and a `SubagentStop` a second apart, and no `idle_prompt` unless the
  main agent then stays idle for 60 seconds.
- A `SubagentStart` and `SubagentStop` marker would not catch the shell case, because `SubagentStop` fires when the
  subagent hands off to the shell. Another source of "work is still going" is needed, or the decision should say that
  this case is accepted.

## Not covered

- A subagent that waits on something other than a background shell (a monitor, a long tool call that is not a shell).
- Foreground subagents, and subagents of a subagent.
- The `agent_type` empty `SubagentStop` events (a025, a46d): they came in run 1 only and what they are is a guess.
- Other Claude Code versions, and the desktop and IDE forms.
