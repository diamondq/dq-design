# P-C104 The end-of-turn notification of Claude Code fires on `idle_prompt` even while subagents still work

Summary: P-C104 Status: accepted Scope: TC Desc: for Claude Code the hook sends "finished its turn and is waiting for you" on every main-agent `idle_prompt`, with no check for subagents that are still running, and the message says nothing about which task ended; say whether and how `agent-hook` holds it back while subagents work.

- *Created:* 2026-12-20
- *Spawned:* `TC-R7`, `TC-D101`, `TC-I97`
- *Outcome:*

Raised by the user on 2026-12-20 while debugging a notification "Claude Code finished its turn and is waiting for you" in
the medialy project. This change is the record only: no decision is written and nothing is implemented.

What the code does today (`src/dq_design/agent_hooks.py`, `_claude`, for `TC-D54`, `TC-D57` and `TC-D58`):

- A `Notification` event with `notification_type == "idle_prompt"` and no `agent_id` (the main agent) cancels the
  session's waiting sends and starts an `end` send with a delay of 0. Claude Code raises `idle_prompt` after the main
  agent has been idle for about 60 seconds, which is the 60 seconds of `TC-D54`; the tool adds no delay of its own.
  (The 60 seconds of `idle_prompt` is Claude Code's behaviour as the author knows it; it was not checked in this
  repository.)
- `Stop` of the main agent sends nothing: it cancels the main agent's own waiting sends and notes the id of the last
  question. `SubagentStop` cancels that subagent's sends only. `UserPromptSubmit` cancels everything.
- Only `notify --skip-end` and the mute of `worktree-setup --child` (`TC-D58`) stop an end message, and both are set by
  the agent or the worktree set-up before the turn ends. Nothing looks at whether other agents are still running.

The gap: the main agent may end its turn while a background subagent still works (the medialy log of 2026-12-20 shows a
`SubagentStop` one second after a main `Stop` six times in 25 minutes). If the main agent then stays idle for the
`idle_prompt` interval, the user is told the agent "is waiting for you" while work continues. The message also carries no
text about what finished, only the id of a question the agent asked in its last paragraph, if any (`TC-D54`).

What is not known: whether Claude Code raises `idle_prompt` while a background subagent runs. A log of `Notification`,
`Stop`, `SubagentStart` and `SubagentStop` events with timestamps, kept for a run with subagents, would show it.

## Questions to settle when accepted

1. *(done; by TC-D101)* Does Claude Code raise `idle_prompt` for the main agent while a background subagent is still running? This is a
   research topic: the answer comes from a logged run, not from a choice. If it does not, the rest of this change has
   nothing to fix.
2. *(done; by TC-D101)* If it does: how does `agent-hook` know that a subagent is running? One way is a `SubagentStart` hook (an event
   `CLAUDE_EVENTS` does not list today, which `init` would add to a project's settings on its next run, since
   `_merge_claude` adds an event that has no launcher entry) that records a marker per `agent_id` in the notify state
   folder, with `SubagentStop` removing it. A marker needs an age limit, because a subagent that dies leaves no
   `SubagentStop`.
3. *(done; by TC-D101)* While a marker stands, is the end message dropped, or held and sent when the last subagent stops? Dropped is
   simpler, and the user still gets the message of the next `idle_prompt`, if the main agent is still idle then. I
   recommend dropped.
4. *(done; by TC-D101)* Should the end message say anything more than the fixed summary? `TC-D54` keeps the question's text out of a
   message, and the agent records no current item for a hook to read. I recommend no change; the user can tell the task
   from the title and the id.
5. *(done; by TC-D101)* Is the same needed for OpenCode and Antigravity? OpenCode's `payload.subagent` is already checked, and
   Antigravity's `rootConversationId` is, so only Claude Code seems affected; research topic 1 may show more.

## To record when accepted

- A research topic for question 1, with the logged run as its findings.
- If it is a problem: a decision (proposed; modifies `TC-D54`) that the Claude Code end message is not sent while a
  subagent of the session is running, how that is known (question 2) and what happens to the held message (question 3).
- An implementation item for the `SubagentStart` entry in `CLAUDE_EVENTS`, the marker handling in `agent_hooks.py` and
  `notify.py`, tests, and a `CHANGELOG.md` entry (the hooks `init` writes gain an event).
- No edit of `settings.json` in a project is needed by hand: `init --agent-hooks` adds the missing event.
