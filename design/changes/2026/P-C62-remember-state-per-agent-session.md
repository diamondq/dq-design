# P-C62 Remember state for the current agent session across dq-design calls

Summary: P-C62 Status: open Scope: TC Desc: dq-design can store and read small pieces of state keyed by the calling agent's session, so a later call in the same session knows what an earlier one did (for example that `skill --implement` was already run), for every supported agent.

- *Created:* 2026-12-15
- *Spawned:*
- *Outcome:*

Each `dq-design` call is a separate process, so it forgets everything the previous call in the same agent session did. For example, `dq-design skill --implement` prints the full implement guide each time, because nothing records that this session has already loaded it, and no later call can tell that the implement workflow is in progress.

The tool should be able to remember state for one agent session and read it back in later calls of the same session, whichever agent runs the call. The first use is recording that `skill --implement` was called, so a later call can skip repeating the guide or change its output. Other uses may follow.

What a call can see (measured on this machine, 2026-12-15): each agent exports an identifier of its session or conversation to the commands it runs.

- Claude Code: `CLAUDE_CODE_SESSION_ID`, the same value in the main agent and in its subagents, so it identifies the session and not the agent. It is not the same across `/clear`.
- OpenCode: `OPENCODE_SESSION_ID` (a value such as `ses_...`).
- Antigravity: `ANTIGRAVITY_CONVERSATION_ID`, plus `ANTIGRAVITY_ROOT_CONVERSATION_ID` (equal here) and `ANTIGRAVITY_TRAJECTORY_ID`. `ANTIGRAVITY_SOURCE_METADATA` also carries a step index and tool call id for each call.

Agents already have a detection table in `src/dq_design/agents.py` (marker variable per agent), so the session identifier could be one more field per agent. A caller outside any known agent has no session, and its calls would carry no remembered state.

## Questions to settle when accepted

- Where is the state stored (a git-ignored folder in the repository, a per-user cache folder, or the system temp folder), and how is it keyed (agent name plus session id)?
- Which state is remembered at first (only "`skill --implement` was called"), and what does a later call do differently because of it?
- How does stale state get removed (age limit, removal when the session ends, a command to clear it)?
- Should subagents share the state of the session they belong to, given that Claude Code gives them the same session id, or should they start without it?
- What happens when no session identifier is found (a person at a terminal, CI, an unsupported agent): no state, or state keyed by the working directory?
- Which other agents need an entry (Codex, Gemini CLI, Qwen Code, Pi), and how is each one's session variable found?
