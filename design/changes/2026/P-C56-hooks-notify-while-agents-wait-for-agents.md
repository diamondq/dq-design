# P-C56 The hooks notify the user while an agent is only waiting for other agents

Summary: P-C56 Status: done Scope: TC Desc: In a worktree run, the end-of-turn hook can notify the user when a parent or a child agent is waiting for another agent, not for the user.

- *Created:* 2026-12-13
- *Spawned:* `TC-D58`, `TC-I47`
- *Outcome:* Added `dq-design notify --skip-end` (one-turn end-of-turn hook suppression, auto-cleared on consumption or next turn start) and `dq-design worktree-setup --child` (lifetime end-of-turn mute for a child worktree), while keeping question and permission-prompt hooks active and leaving committed hook files unchanged (`TC-D58`, `TC-I47`). Updated the worktree implement workflow and `docs/conventions.md`.

Noted while implementing `TC-I44`, from reading the code and the served workflow, not from a run. The notification hooks
(`src/dq_design/agent_hooks.py`) treat the end of a main agent's turn as waiting for the user. In a worktree run under
Orca (`src/dq_design/skill/worktrees-orca.md`) the parent ends its turn to wait for its children, and a child ends its
turn after asking the parent or reporting to it. Where the hooks are committed and a URL is configured, each of these can
send "finished its turn and is waiting for you" although the user has nothing to do.

## Questions to settle when accepted

None.
