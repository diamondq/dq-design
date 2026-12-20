# TC-R8 Does the `systemMessage` of a `PostToolUse` hook show to the user

Findings for `TC-R8`, observed on 2026-12-20 for `P-C106` and `TC-D102`. Subsystem: `TC` (command line). Claude Code
2.1.332 on Windows, Sonnet 5.5.

## Summary

- **It shows, in headless mode, for a main-agent `Bash` call.** A synchronous `PostToolUse` hook that printed
  `{"systemMessage": "..."}` gave a `system` event of subtype `informational`, level `notice`, with the text
  `PostToolUse:Bash says: <message>`.
- **The hook must be synchronous.** The documentation says that for a hook with `"async": true` the `systemMessage` goes
  to Claude on the next turn and "neither field is shown to you". The hooks `init` writes today are all `async: true`
  (`TC-D54`), so the `PostToolUse` entry for `P-C106` has to be written without `async`.
- **A hook fires for a `Bash` call made inside a subagent**, with `agent_id` and `agent_type` in the payload (the
  documentation says the same). In the one headless run, the hook ran and exited 0 with its JSON, but no `informational`
  event came for it, so the message of a subagent's call was not shown there. A `start-work` run belongs to the parent
  (the guides say so), so this does not block `P-C106`.
- **stdin of `PostToolUse` for `Bash`** carries `tool_name` (`Bash`), `tool_input.command`, and `tool_response` as an
  object with `stdout`, `stderr`, `interrupted`, `isImage` and `noOutputExpected`, plus `session_id`, `cwd`,
  `prompt_id`, `permission_mode`, `effort`, `tool_use_id`, `duration_ms`, and `agent_id` and `agent_type` for a
  subagent only. The command and the output are both there, so the hook can test the command and take the block from
  `stdout`.
- **Not observed:** how prominent the text is in an interactive terminal, the desktop app and an IDE. The documentation
  does not say either (it points to the transcript view, Ctrl+O, for "events that show it"). The interactive run was not
  made (see Method).

## Documentation

From the hooks reference (`https://code.claude.com/docs/en/hooks.md`) and guide, read by a documentation agent; some
points were read in chunks and are not fully verified:

- `systemMessage`: "Warning message shown to the user", which "can arrive as an `SDKInformationalMessage`" in the Agent
  SDK and `--output-format stream-json`. "Every event accepts them, but some events discard them or deliver
  `systemMessage` somewhere other than the transcript." `PostToolUse` was not listed among those that discard it.
- Display in the terminal, desktop app and IDE is not described.
- Async hooks: `additionalContext` and `systemMessage` are delivered to Claude on the next turn and not shown to the user.
- Subagents: configured hooks "run inside subagents" and the input carries `agent_id` and `agent_type`.
- `additionalContext` (inside `hookSpecificOutput`) goes to the model as a system reminder and is not shown as a chat
  message. `suppressOutput` has no effect.
- A hook's `systemMessage` is capped at 10,000 characters; longer output is saved to a file and replaced with its path
  and the first 2,000 characters. A status block is far below this.
- Matching hooks run in parallel; nothing says how several `systemMessage` values are ordered.

## Method

A throwaway git repository in the session scratchpad, whose `.claude/settings.json` ran `hook.py` for `PostToolUse`
(matcher `*`, synchronous) and `SubagentStop`. The script logged all of stdin and, for a `Bash` command containing a
marker, printed a `systemMessage`. Two runs with `claude -p ... --output-format stream-json --verbose
--include-hook-events`:

| Run | Prompt | Result |
|---|---|---|
| 1 | main agent runs `echo R8MARK main` with `Bash` | `hook_response` (exit 0, `success`), then `informational` `PostToolUse:Bash says: R8 SYSTEM MESSAGE for: echo R8MARK main` |
| 2 | a subagent runs `echo R8MARK sub` with `Bash` | payload had `agent_id` and `agent_type` `general-purpose`; `hook_response` (exit 0, `success`); no `informational` event |

A run in an interactive session (a `tmux` session, as for `TC-R7`) was not made: the sandbox refused the command.
Headless mode is not what the user sees in a terminal, so the terminal, desktop and IDE questions stay open.

## What this means for `TC-D102` and `TC-I98`

- Write the `PostToolUse` entry of `init` without `async`, with the matcher `Bash` (and `PowerShell`, if `start-work`
  can be run there), and print `{"systemMessage": <block>}`.
- To tell a `start-work` run from a command that mentions it, test `tool_input.command` and also that `tool_response.stdout`
  holds the fenced block; a `grep` or a commit message gives a command that mentions it and no such block in the output
  (a `grep` of this repository's docs could contain a fence, so both tests are needed).
- A hook has to answer within its timeout (30 seconds today) and a synchronous one delays the tool result by its run
  time; a Python start takes a fraction of a second.
- Ask the user to look at one real `start-work` run in the terminal, the desktop app and the IDE once `TC-I98` is in,
  as the display could not be observed here.
