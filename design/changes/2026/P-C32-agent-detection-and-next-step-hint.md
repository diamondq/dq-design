# P-C32 Detect AI agents, and tell the AI what to do next after a clean strict check

Summary: P-C32 Status: done Scope: TC Desc: Add a reusable function that says which AI agents are installed, a function that says which AI agent is calling dq-design, and a next-step line at the end of a clean `check --strict` so an AI can move straight to the next item.

- *Created:* 2026-12-09
- *Spawned:* `TC-R1`, `TC-D21`, `TC-D22`, `TC-I17`, `TC-I18`
- *Outcome:* `src/dq_design/agents.py` holds one table of Claude Code, OpenCode, Antigravity and Pi, used for the installed agents and the calling agent, and a `check` run with no new findings ends with a `Next:` line and a `next` key in its JSON (`TC-D21`, `TC-D22`, `TC-I17`, `TC-I18`).

Raised by the user on 2026-12-09. The tool already detects installed agent tools inside `skill install-stub` (`P-C30`, `TC-D20`, `_detect` in `src/dq_design/skill/__init__.py`), but that code is private to the installer and knows nothing about who is calling the tool.

The signals were researched on 2026-12-09 by running a probe script inside Claude Code, Antigravity, OpenCode and Pi and in a plain terminal (`TC-R1`, observed on Windows only).

## Proposed direction

1. **Installed agents.** One shared function reports which AI agents are installed on the computer (Claude Code, OpenCode, Antigravity and Pi first, and others later). It is reused by other code, starting with the `P-C30` install-stub implementation, which stops carrying its own copy. The existing table misses Antigravity on the user's machine, because Antigravity's command is `agy` and its folder is `~/.gemini/antigravity-cli`, while `_AGENT_TOOLS` looks for `antigravity`, `~/.antigravity` and `~/.gemini/antigravity`. Pi (`pi`, `~/.pi`) is not in it at all. The shared function fixes both.
2. **Calling agent.** One function reports whether the current caller of dq-design is an AI agent, and which one. `TC-R1` observed these signals (Windows only), with a plain terminal setting none of them:
   - `AI_AGENT` is set by Claude Code, OpenCode and Pi, with the agent's name as the value (Claude Code adds its version and a suffix). Antigravity does not set it.
   - The per-agent variables are `CLAUDECODE=1`, `OPENCODE=1`, `PI_CODING_AGENT=true` and `ANTIGRAVITY_AGENT=1`.
   - Match exact names only. Orca sets `CLAUDE_CODE_PLUGIN_DIRS` in every terminal, plain ones included, and `ORCA_*` variables that name OpenCode. Never print or log the environment: Antigravity and Claude Code put tokens in it.
   - The check cannot tell a command the model chose to run from one the user typed inside the agent.
3. **Next-step line.** When `check --strict` finishes with no failures, its output gains one more line, without removing any existing output. The line carries what `ready --next` reports, worded so an AI can act on it, for example "The next best item to implement is `<id>`", "There are no items left to implement", "The user needs to settle decision `<id>`" or "The user needs to answer question `<id>`". An AI that finishes one item then knows what to take next without asking.

## Questions to settle when accepted

1. *(settled by TC-D21)* Claude Code, OpenCode, Antigravity and Pi have been researched (`TC-R1`). Are those four the first release, or should Codex CLI, Gemini CLI (`gemini` is on the user's `PATH`), Cursor or Copilot be researched too? Is the list a built-in table, or can `dq-design.toml` add agents? (Answered: the four, from a built-in table.)
2. *(settled by TC-D21)* Which test comes first for the calling agent: the shared `AI_AGENT` variable (covers three of the four), or each agent's own variable? What does the function report when `AI_AGENT` names an agent that is not in the table (the raw value, or "unknown agent")? (Answered: the per-agent variable first, `AI_AGENT` as the fallback, reported as its raw value.)
3. *(settled by TC-D21)* Is the Antigravity gap in the installed-agent table (`agy`, `~/.gemini/antigravity-cli`) fixed as part of this change, or as a separate bug against `TC-D20` first? (Answered: as part of this change.)
4. *(settled by TC-D21)* The research covers Windows and each agent's command line only. Is that enough for the first release, or must Linux, macOS, the Antigravity desktop app and the Claude Code IDE extension be observed first? (Answered: enough, recorded as observed on Windows.)
5. *(settled by TC-D21)* Where does the code live (a new `agents.py` module, or inside `skill/`), and what does it return (a list of names, or small records with the name, the command, the per-user folder and the skills folder)? (Answered: a new `agents.py`, with records.)
6. *(settled by TC-D21)* Is "installed" the same test as in `TC-D20` (command on `PATH` or per-user folder exists), or does it also need to confirm that the agent is usable? (Answered: the same test, nothing is run.)
7. *(settled by TC-D21)* Should "is the caller an AI agent" be shown or used anywhere besides the next-step line, such as in `--show-config` output, or to switch the output to the `--ai` style? (Answered: shown in `--show-config` only.)
8. *(settled by TC-D22)* Is the next-step line printed only when the caller is detected as an AI agent, or always on a clean `--strict` run? (Answered: always.)
9. *(settled by TC-D22)* Which streams and formats carry the line: stdout only, and does `--json` get a field instead of a text line? (Answered: a stdout line, plus a `next` key in the JSON.)
10. *(settled by TC-D22)* How exactly is the line worded for each state (an item to implement, nothing left, a decision or question the user must settle, a change to close, items blocked on something external), and does it name the command to run (`ready --next`) as well? (Answered: the `Next:` wording of `TC-D22`.)
11. *(settled by TC-D22)* Should the line appear when `check --strict` is clean only because findings are baselined, or only when there are no findings at all? (Answered: whenever there are no new findings.)
12. *(settled by TC-D22)* Does this need new decisions, or does it extend `TC-D10` (the `ready` query) and `TC-D20` (agent detection)? (Answered: two new decisions, `TC-D21` extending `TC-D20` and `TC-D22` extending `TC-D10`.)
