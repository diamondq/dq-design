# TC-R9 What does the `PostToolUse` hook of Claude Code receive when a subagent runs a shell command in the background

Findings for `TC-R9`, observed on 2026-12-20 for `P-C104` and `TC-D101`. Subsystem: `TC` (command line). Claude Code
2.1.332 on Windows, Sonnet 5.5, auto mode.

## Summary

- **The payload is enough for `TC-D101` (2).** A `PostToolUse` event for a shell call made inside a subagent carries
  `agent_id` and `agent_type` at the top level. A main-agent call has neither key.
- **`tool_input.run_in_background` is `true` for a background call** and absent for a foreground call. The tool names
  are `PowerShell` and `Bash`, both with the same fields.
- **`tool_response.backgroundTaskId`** names the shell (for example `b6z9377g6`); a foreground call has none. A marker
  could be kept per task id instead of per `agent_id`.
- **Order against the hand-off:** `PreToolUse`, `PostToolUse` of the shell call, then the subagent's `SubagentHandback`
  `PreToolUse` and `PostToolUse` (its final report, a tool call of the subagent), then `UserPromptSubmit` and
  `SubagentStop` of the subagent. The `PostToolUse` of the shell call comes before the `SubagentStop`, by 2 seconds in
  run 1 and 2.6 seconds in run 4, so a waiting marker is already set when `SubagentStop` runs.
- **No hook for the end of a background shell.** The only signs are a `SubagentStart` of the same `agent_id` (about the
  time the shell was due to end: 90 seconds after its start in run 1, 15 seconds in run 4), then a `SubagentHandback`,
  a `UserPromptSubmit` and a `SubagentStop`.
- `idle_prompt` came again while the shell ran (run 1: 13:42:11, 60 seconds after the main `Stop`), which repeats the
  finding of `TC-R7`.

## Method

The same throwaway project as `TC-R7`: a git repository outside this one, in the session scratchpad, whose
`.claude/settings.json` ran one command for `UserPromptSubmit`, `PreToolUse`, `PostToolUse` (both with the matcher
`*`), `SubagentStart`, `SubagentStop`, `Stop` and `Notification`. The command wrote a time stamp and the whole of stdin
to a log, and a script summarised it. Claude Code ran in a `tmux` session; the prompts were typed in one after the other
and nothing else was typed.

## Runs

| Run | Prompt | Shell call event |
|---|---|---|
| 1 | background subagent runs `Start-Sleep 90` with `run_in_background` | subagent `PowerShell`, `run_in_background: true`, `agent_id` `a5cca2...`, `agent_type` `general-purpose`, `backgroundTaskId` set |
| 2 | background subagent runs `Get-Date` in the foreground | subagent `PowerShell`, no `run_in_background`, `agent_id` set |
| 3 | main agent runs `Start-Sleep 20` with `run_in_background` | main `PowerShell`, `run_in_background: true`, no `agent_id`, no `agent_type` |
| 4 | background subagent runs `sleep 15` with the `Bash` tool, `run_in_background` | subagent `Bash`, `run_in_background: true`, `agent_id` set, `backgroundTaskId` set |

Run 1 timeline (13:41 to 13:42):

| Time | Event |
|---|---|
| 13:41:05.847 | `PostToolUse` subagent `PowerShell`, background |
| 13:41:07.829 | `SubagentStop` (the hand-off) |
| 13:42:11.249 | `Notification` `idle_prompt` |
| 13:42:36.181 | `SubagentStart` (the shell ended, 90 seconds after 13:41:05) |
| 13:42:39.354 | `SubagentStop` |

In run 2 the foreground call gave a `PostToolUse` with `agent_id` and no `run_in_background`, and no further
`SubagentStart` came. In run 3 the main agent's own background shell ended with a `UserPromptSubmit` at 13:43:52 and no
subagent event.

## What this means for `TC-D101` and `TC-I97`

- The waiting marker of `TC-D101` (2) can be set by a `PostToolUse` event whose `agent_id` is present and whose
  `tool_input.run_in_background` is true, for the tools `Bash` and `PowerShell`. Nothing about it needs another hook
  event, and the matcher can be the two tool names.
- A main-agent background shell is told apart by the missing `agent_id` and sets no marker: the main agent is not idle
  while it waits on its own shell, and the main `idle_prompt` sends the end message correctly.
- The marker is cleared by the next `SubagentStart` of the same `agent_id`, as `TC-D101` (2) says.

## Not covered

- A subagent with two background shells: whether each shell's end gives its own `SubagentStart` (a marker per
  `backgroundTaskId` could not be cleared by `SubagentStart` alone, which names only the agent).
- A subagent that starts a background shell and keeps working before it ends its turn.
- A subagent of a subagent, and foreground subagents.
- Other shell tools (a `Monitor`), other Claude Code versions, and the desktop and IDE forms.
