# P-C70 The implement guide checks the project's hooks instead of listing every agent's

Summary: P-C70 Status: done Scope: TC Desc: `skill --implement` stops printing the hook files of all three agents under "Reaching the user"; the tool looks for the calling agent's hooks in the project and prints one short line, or the no-hook instructions.

- *Created:* 2026-12-15
- *Spawned:* `TC-D70`, `TC-I58`
- *Outcome:* `skill --implement` (both variants) checks the project for the calling agent's hooks with the new
  `agent_hooks.present`, which shares its tests with `init`. With the hooks present the guide has one line and no "With
  no hook" bullet; otherwise it keeps the bullet and has no hook line (`TC-D70`).

Seen after `P-C69`, while looking for tokens to save in `dq-design skill --implement`. The bullet "Look for hooks" in
`skill/implement.md` names the hook files of Claude Code (`.claude/settings.json` naming `dq_design_hook.py`), OpenCode
(`.opencode/plugins/dq-design-notify.js`) and Antigravity (a `dq-design-notify` entry in `.agents/hooks.json`), and leaves
the agent to work out which one is its own and whether it is there. The tool already knows the calling agent
(`agents.calling_agent`) and the project root, and `render_implement` already fills per-agent markers
(`{{subagent-state}}`, `{{subagent-no-state}}`), so it can do the looking.

Proposed behaviour, in "Reaching the user" of both the plain and the worktree guide (the worktree guide takes that
section from the plain one):

- **The caller is Claude Code, OpenCode or Antigravity and its hooks are in the project:** one line saying the hooks do the
  delayed send and the agent starts none itself. The "With no hook" bullet is left out.
- **The caller is one of those three and its hooks are not in the project:** no hook line; the "With no hook" bullet stays.
- **The caller has no hooks** (Pi, Gemini CLI, an unknown `AI_AGENT`, or no agent): nothing about hooks; the "With no hook"
  bullet stays.
- The bullet for when the run finishes or stops, and the Antigravity sandbox note on the notify line, are unchanged.

What this needs:

- **No second copy of the detection.** `agent_hooks.py` already knows what it writes (`LAUNCHERS`, `CLAUDE_SETTINGS`,
  `OPENCODE_PLUGIN`, `ANTIGRAVITY_HOOKS`, `ANTIGRAVITY_KEY`), and `_merge_claude` and `_merge_antigravity` already test
  whether a file holds the hooks. Refactor so that one function, for example `agent_hooks.present(agent, root)`, answers
  "does this project have this agent's hooks", built from the same tests that `init` uses to decide that it has nothing to
  add; the guide calls it. `installed(root)` (any agent, by launcher file) stays for `init`.
- The marker in `implement.md` and its rendering in `skill/__init__.py`, with tests for each case above, including the
  false-positive cases (a `.claude/settings.json` that does not name the launcher, an `.agents/hooks.json` without the
  entry).
- `CHANGELOG.md` (the text of `skill --implement` changes), and the decision that records it, which modifies `TC-D68`'s
  neighbours on the per-agent text (`TC-D61`, `TC-D66`) only if they say anything that conflicts.

## Questions to settle when accepted

1. *(settled by TC-D70)* **Hooks present: drop the "With no hook" bullet?** Yes (`TC-D70` (1)), the user answered on
   2026-12-15.
2. *(settled by TC-D70)* **What counts as "the hooks are there" for Claude Code?** Any event naming the launcher
   (`TC-D70` (3)), as the user agreed on 2026-12-15.
3. *(settled by TC-D70)* **Is the launcher copy needed too?** Yes, also required (`TC-D70` (3)), as the user agreed on
   2026-12-15.
