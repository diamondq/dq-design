# P-C55 Confirm the agent hooks against the running agents

Summary: P-C55 Status: done Scope: TC Desc: The notification hooks were written from documentation and source; run each in its agent and correct what differs.

- *Created:* 2026-12-13
- *Spawned:* `TC-I45`
- *Outcome:* All three agents run the written hooks. OpenCode and Antigravity needed nothing; Claude Code now cancels
  on a failed tool and holds a prompt's message until the prompt is seen still open (`TC-D57`).

Noted while implementing `TC-I43`. The tests give the hooks the input each agent is documented to send; no hook was run
by Claude Code, OpenCode or Antigravity. To confirm: that each agent loads the written files and raises the events used
(`src/dq_design/agent_hooks.py`); that Antigravity runs a hook in the folder of `hooks.json` under `cmd` on Windows,
takes `allow` without changing what is permitted, and raises `PreToolUse` for `ask_question`; that the process of a
delayed send outlives the hook; and what each agent does on a refused permission or an interrupt (`TC-R2`, "Not
covered").

## Questions to settle when accepted

None.
