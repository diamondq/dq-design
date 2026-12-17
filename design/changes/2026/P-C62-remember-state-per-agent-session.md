# P-C62 Remember state for the current agent session across dq-design calls

Summary: P-C62 Status: done Scope: TC Desc: a new `dq-design state <key> [<value>] [--delete]` command stores and reads small pieces of state for the calling agent's session, with a subagent layer that overrides the parent's without changing it, for every supported agent.

- *Created:* 2026-12-15
- *Spawned:* TC-D64, TC-D65, TC-D66, TC-I52, TC-I53, TC-I54
- *Outcome:* `dq-design state <key> [<value>] [--delete] [--scope] [--parent-session]` stores per-session state in a git-ignored folder under the design folder, with subagent layers for Claude Code, OpenCode and Antigravity, pruned after 7 days on any call. `skill --implement` sets `implement=loaded` and carries the per-agent subagent instruction (TC-D64 to TC-D66, TC-I52 to TC-I54).

Each `dq-design` call is a separate process, so it forgets everything the previous call in the same agent session did. For example, `dq-design skill --implement` prints the full implement guide each time, because nothing records that this session has already loaded it, and no later call can tell that the implement workflow is in progress.

The tool should be able to remember state for one agent session and read it back in later calls of the same session, whichever agent runs the call.

## What was talked through (2026-12-15)

The command is `dq-design state <key> [<value>] [--delete]`:

- With a value, it sets the key. Without a value, it gets the key. With `--delete`, it deletes the key; when a value is also given, it deletes only if the key currently equals that value.
- `skill --implement` also sets `implement=loaded`. Nothing reads that value yet; it is there for later use. (`state` replaces the idea of a special record of `skill --implement`; the first use is only this one key.)
- A get of a missing key prints nothing and exits 1; a set prints nothing and exits 0; a delete with a non-matching value does nothing and exits 1. Keys are free-form with a simple pattern such as `[a-z0-9._-]+`, values are one line.
- State lives in a git-ignored folder inside the design folder (whatever `dq-design.toml` defines as that folder). One file per agent and session id.
- State older than 7 days is pruned on any `dq-design` call, not only on a `state` call.
- With no session identifier (a person at a terminal, CI, an unsupported agent), `state` fails with a clear error and does not key by working directory.
- First agents: Claude Code, OpenCode and Antigravity, whose session variables are measured below. Other agents (Codex, Gemini CLI, Qwen Code, Pi) are added when their variable is known.

### Subagent layers

A parent session's state is visible in a subagent. A subagent's own set is visible only in that subagent and never changes what the parent sees when control returns to it.

- A get in a subagent reads the subagent's own value first, then falls back to the parent's.
- A set in a subagent writes only the subagent's layer.
- A delete in a subagent writes a tombstone in the subagent's layer, so the parent's value does not show through again for that subagent; the parent's own value is untouched.
- A parent set made after the subagent started is visible to the subagent unless the subagent has overridden or deleted that key.

How a call knows which layer it is in. Measured on this machine, 2026-12-15, Claude Code 2.1.332: a subagent's environment has the same variable names and the same values as the parent's, including `CLAUDE_CODE_SESSION_ID`, `CLAUDE_PID` and `AI_AGENT`; only the process ids differ, and the process chain between the agent and the call is not a stable signal. So the layer is chosen explicitly:

- `dq-design state --scope <name> ...` (or the environment variable `DQ_DESIGN_SCOPE`) selects a subagent layer; with no scope the call is in the session's own layer. A parent that delegates tells the subagent in its prompt to pass `--scope <name>`, and the `skill --implement` guide carries that instruction. A subagent that ignores it writes into the parent's layer; that limit is accepted.
- Where an agent provides a marker of its own that separates agents, the tool uses it as the layer when no scope is given.

Measured on this machine, 2026-12-15, with a probe run directly and through a subagent (the two runs' variable names were identical in every agent; only values differ as listed):

- Claude Code: nothing differs (above), so a subagent needs `--scope`.
- Antigravity: in a subagent `ANTIGRAVITY_CONVERSATION_ID` and `ANTIGRAVITY_TRAJECTORY_ID` change, and `ANTIGRAVITY_ROOT_CONVERSATION_ID` stays the parent's. So a call is in a subagent exactly when the conversation id differs from the root conversation id; the layer is the conversation id and the parent layer is the root conversation id. No `--scope` is needed.
- OpenCode: `OPENCODE_SESSION_ID` is different in the subagent (its own `ses_...`), and no variable names the parent session. A subagent therefore starts in its own empty layer and cannot reach the parent's state unless it is told the parent's session id.

What a call can see (measured on this machine, 2026-12-15): each agent exports an identifier of its session or conversation to the commands it runs.

- Claude Code: `CLAUDE_CODE_SESSION_ID`, the same value in the main agent and in its subagents, so it identifies the session and not the agent. It is not the same across `/clear`.
- OpenCode: `OPENCODE_SESSION_ID` (a value such as `ses_...`).
- Antigravity: `ANTIGRAVITY_CONVERSATION_ID`, plus `ANTIGRAVITY_ROOT_CONVERSATION_ID` (equal here) and `ANTIGRAVITY_TRAJECTORY_ID`. `ANTIGRAVITY_SOURCE_METADATA` also carries a step index and tool call id for each call.

Across `/clear` (measured on this machine, 2026-12-16, by echoing the variable before and after a `/clear` in each agent): the session identifier changes in all three. In Antigravity all three variables (`ANTIGRAVITY_CONVERSATION_ID`, `ANTIGRAVITY_ROOT_CONVERSATION_ID` and `ANTIGRAVITY_TRAJECTORY_ID`) change. So state set before a `/clear` is not found after it (TC-D65 (4)). Only `/clear` was tried; `/compact` and resuming a session were not.

Agents already have a detection table in `src/dq_design/agents.py` (marker variable per agent), so the session identifier, and an optional agent marker, could be more fields per agent.

## Questions to settle when accepted

- *(settled by TC-D66)* A subagent whose layer has no value for a key reads through to the parent's layer.
- *(settled by TC-D66)* Antigravity separates a subagent by its conversation id against the root conversation id; Claude Code provides nothing; OpenCode gives the subagent its own session id and no link to the parent.
- *(settled by TC-D66)* `--worktrees` needs no wording of its own, because it adds to the `skill --implement` guide.
- *(settled by TC-D66)* An OpenCode subagent reaches its parent's state because the parent passes `--parent-session <its own OPENCODE_SESSION_ID>` along with `--scope` in the subagent's prompt.
- *(settled by TC-D66)* The `skill --implement` guide is kept short, because it is read in nearly every session, so it emits only the instruction for the agent that runs it (found by the same detection as `calling_agent`):
  - Claude Code: "When you delegate work to a subagent, tell it to add `--scope <name>` (a short name, different for each subagent) to every `dq-design state` call. Its sets then stay in its own layer and its gets still see yours."
  - OpenCode: the same, plus "and to add `--parent-session <your OPENCODE_SESSION_ID>`".
  - Antigravity, an unknown agent and a caller that is not an agent: nothing about subagents (Antigravity needs none; the others have no layers to describe). The `DQ_DESIGN_SCOPE` variable still works but the guide does not mention it.
