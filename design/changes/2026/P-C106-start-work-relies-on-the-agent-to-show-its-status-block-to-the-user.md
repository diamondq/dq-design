# P-C106 `start-work` relies on the agent to show its status block to the user, and the agent can fail to, so a hook should show it

Summary: P-C106 Status: done Scope: TC Desc: `start-work` asks the agent to report its fenced status block word for word (`TC-D99`, `TC-D100`), but that is only a request to the model and it was paraphrased in use; say whether `init` installs a Claude Code `PostToolUse` hook that shows the block to the user itself, through `systemMessage`.

- *Created:* 2026-12-20
- *Spawned:* TC-R8, TC-D102, TC-I98
- *Outcome:* TC-R8 found that a synchronous `PostToolUse` hook shows its `systemMessage` (headless mode only; an async one does not). TC-D102 is approved and TC-I98 is done: `init` writes a synchronous `PostToolUseShow` group for `Bash` and `PowerShell`, and a `start-work` run shows its status block through it, for Claude Code only. The look in a terminal, the desktop app and an IDE is `P-C113`.

Raised by the user on 2026-12-20, from a run of `dq-design start-work` in another project (medialy). This change is the
record only: no decision is written and nothing is implemented.

What happened: `start-work` printed the status block (`P-C1 stands at 5 of 9 items done.` and `Handing off <item id> to a
subagent: ...`) with the line "Report the block below to the user exactly as it is, as the text of your next message
and before any tool call". The agent replied with its own wording (a sentence that
also named the commit and a new change, and put the hand-off in other words) and then made its tool call. The instruction is a
request to the model, so the tool cannot make it happen.

A mechanism that does not go through the model (as the author knows it; not checked against the Claude Code docs in
this repository): a `PostToolUse` hook is a command that Claude Code runs itself. If it prints JSON with a
`systemMessage` field, Claude Code shows that text to the user as a message from the harness. The same JSON can carry
`additionalContext`, which goes to the model. A hook for `Bash` calls whose command contains `dq-design start-work`
could read the tool result from stdin, take the fenced `text` block and return it as `systemMessage`. The hook lives in
a project's or user's `settings.json`, so `init --agent-hooks` (as for `P-C104`) would have to add it, or print the
snippet for the user to add. `agent_hooks.py` already handles the `Notification`, `Stop`, `SubagentStop` and
`UserPromptSubmit` events (`TC-D54`, `TC-D57`, `TC-D58`).

What is not known:

- Whether `systemMessage` is shown, and how prominently, when the `Bash` call is made by the main agent in a
  terminal session, in the desktop app and in an IDE.
- Whether a hook fires, and its message shows, for a `start-work` run inside a subagent (the guides say only the parent
  runs it, so this may not arise).
- Whether the hook can tell a `start-work` call from a command that merely mentions it (a commit message, a `grep`).

Other ways to reach the user were considered and look weaker: writing to the console directly (`CON`, `/dev/tty`) can
garble the terminal display; an MCP elicitation is a prompt, not a message; `PushNotification` and the `Notification`
hook carry a short alert only.

## Questions to settle when accepted

1. *(done; by TC-D102)* Does `systemMessage` from a `PostToolUse` hook show the block to the user in the places the user works (terminal,
   desktop app, IDE)? This is a research topic: the answer comes from the Claude Code hooks documentation and a test
   run, not from a choice.
2. *(done; by TC-D102)* If it does: does the hook replace the instruction to the agent ("Report the block below ...") or sit beside it? With
   the hook alone, the note of `TC-D99` and the fenced-block layout of `TC-D100` could shrink, but a project that has
   not installed the hook would then show nothing. I recommend both, with the note unchanged, until the hook is known
   to be installed.
3. *(done; by TC-D102)* How does the hook find the block: from the fence in the tool result, or by running `dq-design start-work` output
   through a new subcommand such as `agent-hook` handling `PostToolUse`? Reusing `agent-hook` keeps the launcher
   entries of `init` in one place; I recommend that.
4. *(done; by TC-D102)* Does `init --agent-hooks` add the `PostToolUse` entry on its own (it already writes the other events), or only print
   the snippet? The entry changes a project's `settings.json`, as `P-C104`'s `SubagentStart` would.
5. *(done; by TC-D102)* Does `end-work` need the same? It prints no status block today (`TC-D99`), so I recommend no.

## To record when accepted

- A research topic for question 1, with the documentation and the test run as its findings.
- If the hook works: a decision (proposed; modifies `TC-D99` and `TC-D100`) that `init` installs a `PostToolUse` hook
  which shows the fenced status block of `start-work` to the user, how it finds the block (question 3) and what happens
  to the instruction to the agent (question 2).
- An implementation item for the `PostToolUse` handling in `agent_hooks.py`, the entry in the launcher events and
  `init`, tests (including a command that only mentions `start-work`), the two implement guides, and a `CHANGELOG.md`
  entry (the hooks `init` writes gain an event).
