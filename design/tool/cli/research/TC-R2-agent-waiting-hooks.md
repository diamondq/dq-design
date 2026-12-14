# TC-R2 How agent hooks can tell that the user is being waited for

Findings for `TC-R2`, gathered on 2026-12-13 for `P-C51`. They are **read from documentation and source, not observed**:
no probe hook was run. Nothing here is decided.

Subsystem: `TC` (command line). Versions on this machine: Claude Code 2.1.346, OpenCode 2.4.3, Antigravity CLI (`agy`)
1.5.30.

## Summary

| | Claude Code | OpenCode 2 | Antigravity |
|---|---|---|---|
| A question is asked | `PreToolUse` on `AskUserQuestion` | `form.created` event | `PreToolUse` on `ask_question` (not confirmed) |
| The turn ends | `Notification` `idle_prompt`, after about 60 s | `session.execution.succeeded` | `Stop` |
| A permission prompt | `PermissionRequest`, or `Notification` `permission_prompt` after about 6 s | `permission.asked` | no event |
| The answer is reported | `PostToolUse`, `UserPromptSubmit` | `form.replied`, `form.cancelled`, `permission.replied` | `PostToolUse`, `PreInvocation` |
| Who waits the 60 s | built in for the end of a turn only | the plugin | a process that the hook starts |

- No agent offers a settable "60 seconds after any kind of waiting" event. A delayed send that can be cancelled is
  needed in all three, apart from Claude Code's end of turn. The hook and the delayed send of `P-C51` therefore work
  together: the hook starts and cancels the delay, and does not depend on the model remembering to.
- One shared mechanism, such as `dq-design notify --delay 60 --key <session>` with `dq-design notify --cancel <key>`,
  would leave each agent with a thin hook or plugin.

## Claude Code

- `Notification` hooks fire with a `notification_type`. `idle_prompt` comes "about 60 seconds after Claude finishes
  responding, and only if you haven't typed since and no background agent ... is still running". `permission_prompt`
  comes when "the prompt has waited about six seconds". The documentation gives no setting for either time. The name
  `messageIdleNotifThresholdMs` is in the 2.1.346 program but not in the documentation, and was not tried.
- The documentation does not say which `Notification` type, if any, an `AskUserQuestion` dialog raises. `PreToolUse`
  fires for it and gets the questions in `tool_input`.
- `PostToolUse` runs only when a tool succeeds, and `PermissionDenied` only for a refusal by auto mode. A permission
  prompt that the user refuses raises neither, so the cancel also belongs on `UserPromptSubmit` and `Stop`.
- A hook with `"async": true` runs in the background and cannot block. Nothing says it is stopped when the user answers.
- A hook gets JSON on stdin with `session_id`, `cwd` and `hook_event_name`, plus `agent_id` in a subagent. `Stop` gets
  `last_assistant_message`; `Notification` gets `message` and `notification_type`.
- Hooks go in `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json`, a plugin, or the
  frontmatter of a skill or subagent. On Windows they run in Git Bash unless the hook says `"shell": "powershell"`.

## OpenCode

- A plugin subscribes to events: `ctx.event.subscribe` in a server plugin, `context.data.on` in a TUI plugin.
- The `question` tool creates a form (`form.created`, with `metadata.kind` of `question`), closed by `form.replied` or
  `form.cancelled`. Permissions raise `permission.asked` and `permission.replied`. A turn ends with
  `session.execution.succeeded`, `failed` or `interrupted`.
- The events come at once, so the plugin keeps its own 60 second timer and clears it on the reply.
- A session with a `parentID` is a subagent's. OpenCode's own notification plugin treats those differently, and does
  not call a turn done while a child session is running.
- The built-in notifications are a desktop notice and sound, the notice only when the terminal is not focused. They
  have no hook to run a command.
- Plugins are files in `.opencode/plugins/` or `~/.config/opencode/plugins/`. The plugin documentation pages that could
  be read do not list the events: they were taken from the source at tag `v2.4.3`. Whether a plugin written for
  OpenCode 1 loads in 2 was not established.

## Antigravity

- The hook events are `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation` and `Stop`. None
  means that the agent is waiting for the user.
- `ask_question` is a tool, so a `PreToolUse` matcher should catch it, but the documentation does not say so. A
  `PreToolUse` hook must return a `decision`, so it takes part in permission handling.
- `PreToolUse` cannot tell whether a permission prompt will follow. A delay started for every tool call would also send
  for any command that runs longer than 60 seconds, so permission prompts are not reliably covered.
- A hook has a 30 second timeout by default and no documented async mode, so it has to start a separate process for the
  delay and return.
- A hook gets JSON on stdin with `conversationId`, `rootConversationId` (the top conversation, also from a subagent),
  `cwd` and `transcriptPath`. The documentation does not say outright that hooks fire in subagents.
- Hooks go in `.agents/hooks.json` in the project or `~/.gemini/config/hooks.json`.

## The id of the item of interest

No event carries an item id. It can come from two places:

- **The question's text.** If the workflow requires every question to name the id, the hook can read it from the
  question (`tool_input`, the form's fields, `toolCall.args`, or `last_assistant_message`).
- **A record the agent writes**, such as the current item of its session. This is the only source for a permission
  prompt.

## Installing

All three have user-level and project-level places for hooks or plugins, so `init` could install them. The machine these
findings were gathered on already has another tool's hooks in all three, so an installer has to add to what is there.

## Not covered

- Nothing was run. A probe hook in each agent should confirm: which event an `AskUserQuestion` dialog raises in Claude
  Code; whether Antigravity's `ask_question` and subagents reach `PreToolUse`; and what each agent does on a refused
  permission or an interrupt.
- Desktop and IDE forms of the three agents, Linux and macOS.

## Observed in the running agents

Added on 2026-12-13 for `TC-I45`: the files `init` writes were run by Claude Code 2.1.346, OpenCode 2.4.3 and
Antigravity CLI 1.5.30 on Windows, in a throwaway project whose `[notify]` URL was a local server. Where this differs
from the sections above, this is what happens.

All three loaded the files. A question and an unanswered end of turn each reached the server after about 60 seconds, as
did a permission prompt in Claude Code and OpenCode. The delayed send outlived its hook, and an answer within the delay
cancelled it.

| | Claude Code | OpenCode | Antigravity |
|---|---|---|---|
| A permission refused | no event | `permission.replied`, then an interrupted execution (`shutdown`): nothing sent | no event, nothing sent |
| A question dismissed | no event | `form.cancelled`, then as above: nothing sent | `PostToolUse`, then `Stop`: an end-of-turn message |
| A reply interrupted | no event, nothing sent | interrupted (`user`): nothing sent | no event, nothing sent |

- **Claude Code.** An `AskUserQuestion` dialog raises `PreToolUse`, then `PermissionRequest`, and after about 6 seconds
  a `Notification` `permission_prompt`, as a permission prompt does. A tool that fails raises `PostToolUseFailure` and
  not `PostToolUse`; the hooks now listen for both. Nothing is raised when a prompt is approved until the tool ends, so
  a command approved and still running after 60 seconds sends "needs your permission". A refused prompt or a dismissed
  question sent its message too. `TC-D57` then held these messages until the `permission_prompt` notification, and a
  second run sent nothing for a refusal, a dismissal or an approval given within 6 seconds, and still sent for a prompt
  left unanswered. The hooks are loaded only after the user trusts the folder.
- **OpenCode.** The plugin runs in OpenCode's background service, whose folder is not the project; the launcher finds
  the root from its own path.
- **Antigravity.** A hook runs in `.agents`, under `cmd.exe`. `ask_question` reaches `PreToolUse`, and `allow` still
  leaves the question to the user. The matcher names only `ask_question`, so the reply takes no part in other calls.
- A send that is waiting when the agent is closed is still sent (seen in Antigravity).

## Sources

- <https://code.claude.com/docs/en/hooks> and <https://code.claude.com/docs/en/hooks-guide>
- <https://antigravity.google/docs/hooks>
- <https://opencode.ai/docs/plugins/>
- <https://github.com/anomalyco/opencode> at tag `v2.4.3`: `packages/schema/src/form.ts`, `permission.ts` and
  `session-event.ts`; `packages/core/src/tool/plugin/question.ts`;
  `packages/tui/src/feature-plugins/system/notifications.ts`
- An OpenCode status plugin installed by another tool, read as a working example of these events
