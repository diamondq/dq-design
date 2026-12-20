# P-C104 The end-of-turn notification of Claude Code fires on `idle_prompt` even while subagents still work

Summary: P-C104 Status: done Scope: TC Desc: for Claude Code the hook sends "finished its turn and is waiting for you" on every main-agent `idle_prompt`, with no check for subagents that are still running, and the message says nothing about which task ended; say whether and how `agent-hook` holds it back while subagents work.

- *Created:* 2026-12-20
- *Spawned:* `TC-R7`, `TC-R9`, `TC-D101`, `TC-I97`
- *Outcome:* `agent-hook` drops the end message of the main agent's `idle_prompt` while a subagent runs or waits on a background shell (`TC-D101`, `TC-I97`). Claude Code already holds `idle_prompt` back for a working subagent (`TC-R7`), so the markers cover the shell case, using the `PostToolUse` payload found in `TC-R9`. Known limit: a subagent with two background shells clears its waiting marker at the first shell's end, and the one-hour age limit covers the rest.

Raised by the user on 2026-12-20 while debugging a notification "Claude Code finished its turn and is waiting for you" in
the medialy project. `TC-R7` (done) found that Claude Code holds `idle_prompt` back while a subagent works, but raises it
when the subagent has handed its work to a background shell. `TC-D101` (approved) was written for that case: a
running marker plus a waiting-on-a-shell marker. `TC-R9` confirmed that the `PostToolUse` payload allows it, and `TC-I97`
built it.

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

Answered by `TC-R7`: Claude Code does not raise `idle_prompt` while a subagent actively works, and does raise it while a
subagent waits on its own background shell (`SubagentStop` fires at the hand-off, `SubagentStart` again when the shell
ends). Open in `TC-R9`: what the `PostToolUse` payload of such a shell call carries.

## Questions to settle when accepted

1. *(done; by TC-D101)* Does Claude Code raise `idle_prompt` for the main agent while a background subagent is still running? This is a
   research topic: the answer comes from a logged run (`TC-R7`), not from a choice. If it does not, the rest of this
   change has nothing to fix. Answer: not while the subagent works; yes while it waits on a background shell.
2. *(done; by TC-D101)* How does `agent-hook` know that a subagent waits on a shell? A `SubagentStart` marker removed by
   `SubagentStop` does not (the stop fires at the hand-off), so `TC-D101` adds a waiting-on-a-shell marker, set by the
   `PostToolUse` of a subagent's background shell call and removed by the next `SubagentStart`. Both events are ones
   `CLAUDE_EVENTS` does not list today, which `init` adds to a project's settings on its next run, since
   `_merge_claude` adds an event that has no launcher entry. Markers need an age limit, because a subagent or shell that
   dies leaves no event.
3. *(done; by TC-D101)* While a marker stands, is the end message dropped, or held and sent when the last subagent stops? Dropped is
   simpler, and the user still gets the message of the next `idle_prompt`, if the main agent is still idle then. I
   recommend dropped.
4. *(done; by TC-D101)* Should the end message say anything more than the fixed summary? `TC-D54` keeps the question's text out of a
   message, and the agent records no current item for a hook to read. I recommend no change; the user can tell the task
   from the title and the id.
5. *(done; by TC-D101)* Is the same needed for OpenCode and Antigravity? OpenCode's `payload.subagent` is already checked, and
   Antigravity's `rootConversationId` is, so only Claude Code seems affected; research topic 1 may show more.

## To record when accepted

- A research topic for question 1, with the logged run as its findings (`TC-R7`, done), and one for the payload the
  marker rests on (`TC-R9`).
- If it is a problem: a decision (proposed; modifies `TC-D54`) that the Claude Code end message is not sent while a
  subagent of the session is running or waits on a shell, how that is known (question 2) and what happens to the held
  message (question 3).
- An implementation item for the two new entries in `CLAUDE_EVENTS`, the marker handling in `agent_hooks.py` and
  `notify.py`, tests, and a `CHANGELOG.md` entry (the hooks `init` writes gain two events).
- No edit of `settings.json` in a project is needed by hand: `init --agent-hooks` adds the missing event.
