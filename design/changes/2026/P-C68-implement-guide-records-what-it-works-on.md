# P-C68 The implement guide records what the AI is working on

Summary: P-C68 Status: done Scope: TC Desc: `skill --implement` (and `--worktrees`) tells the AI to record the goal, the change and the item it is working on with `dq-design state`, and to delete those keys at the end, with the subagent and child rules each agent needs.

- *Created:* 2026-12-15
- *Spawned:* `TC-D68`, `TC-I56`
- *Outcome:* `TC-D68` approved and `TC-I56` done: both implement guides carry the shared section "Recording what you work
  on"; the parent sets the keys in the plain run (Claude Code and OpenCode are told the subagent sets none) and each child
  sets its own `implementing` in the worktree run.

The implement guide does not tell the AI to record what it is working on, so the session's state does not say it. Add one
section to `src/dq_design/skill/implement.md`, and name it in `implement-worktrees.md` with `{{shared: ...}}` so both
guides carry the same text (`load_implement_worktrees` already takes shared sections that way).

The rule, in order:

1. Work on a goal: `dq-design state implementing-goal <id>` as soon as it starts.
2. Work on a change: `dq-design state implementing-change <id>` as soon as it starts, after the goal call when the
   change is part of a goal. Each later change of a goal replaces the earlier value.
3. Before each implementation item: `dq-design state implementing <id>`. The value moves on to the next item.
4. A standalone item with no change or goal: only `state implementing <id>`.
5. At the very end of the run, delete each key that was set, with `dq-design state <key> --delete` (no value), for
   `implementing`, `implementing-change` and `implementing-goal`.
6. If a `state` call fails, stop and report; do not carry on.

Who sets what:

- **Plain `--implement`:** the parent sets all three keys in its own layer, before it hands an item to a subagent. The
  subagent sets nothing.
- **`--implement --worktrees`:** the children are separate sessions, not subagents, so they cannot see the parent's state.
  Each child sets its own `implementing <item id>` in its own session, and deletes it when it finishes. The parent sets the goal and change keys in its own session.

The agent-specific rules for subagents stay as `TC-D66` (3) has them, for `skill --implement` only: Claude Code gets the
`--scope` instruction, OpenCode gets the `--scope` and `--parent-session` instruction, and Antigravity, an unknown agent
and a caller that is not an agent get nothing (Antigravity handles subagents itself, and the guide stays short). This
change does not touch the worktree variant for that.

What is new for subagents: for Claude Code and OpenCode only (the two agents that get the `--scope` sentence), the guide
adds one short sentence telling the parent to say that the subagent sets no `implementing` key itself, because the parent
does. A subagent that ignores `--scope` would otherwise write into the parent's layer and overwrite `implementing`.
Antigravity, an unknown agent and a caller that is not an agent get no such sentence.

## Questions to settle when accepted

None. Both questions raised on recording were answered by the user on 2026-12-15 (the parent sets the keys in the plain
run, each child sets its own in the worktree variant, the keys are cleared with `--delete` and no value; Claude Code and
OpenCode get the extra sentence, Antigravity does not, and the worktree variant is left alone for the subagent rules).
