# P-C56 The hooks notify the user while an agent is only waiting for other agents

Summary: P-C56 Status: accepted Scope: TC Desc: In a worktree run, the end-of-turn hook can notify the user when a parent or a child agent is waiting for another agent, not for the user.

- *Created:* 2026-12-13
- *Spawned:* `TC-D58`, `TC-I47`

Noted while implementing `TC-I44`, from reading the code and the served workflow, not from a run. The notification hooks
(`src/dq_design/agent_hooks.py`) treat the end of a main agent's turn as waiting for the user. In a worktree run under
Orca (`src/dq_design/skill/worktrees-orca.md`) the parent ends its turn to wait for its children, and a child ends its
turn after asking the parent or reporting to it. Where the hooks are committed and a URL is configured, each of these can
send "finished its turn and is waiting for you" although the user has nothing to do.

## Questions to settle when accepted

None.
