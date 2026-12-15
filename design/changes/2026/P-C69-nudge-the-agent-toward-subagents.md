# P-C69 `ready --ai` nudges the agent to start an item in a subagent

Summary: P-C69 Status: done Scope: project Desc: while an AI implements a change or goal in the plain (no worktrees) run and is not itself a subagent, `ready --ai --target <id>` says `Start <id> in a subagent` when two or more items remain; `ready` learns `--scope` and `--parent-session` to tell a subagent from its parent, and `skill --implement --worktrees` records `implement-worktrees=loaded`.

- *Created:* 2026-12-15
- *Spawned:* `TC-D69`, `OV-D45`, `TC-I57`, `OV-I33`
- *Outcome:* While the plain implement guide is in use, `ready --ai --target <id>` says `Start <id> in a subagent` to a
  parent (Claude Code or OpenCode) that is implementing that change or goal, with two or more items left (`OV-D45`).
  `ready` takes `--scope` and `--parent-session` to tell a subagent, and `skill --implement --worktrees` records
  `implement-worktrees=loaded` (`TC-D69`).

Seen after `P-C68`. The implement guide (`dq-design skill --implement`) tells the parent to give each item to a subagent,
but over a long run the parent drifts into doing the items itself and its context fills up. The parent runs
`dq-design ready --ai --target <id>` after every item (`OV-D44`), so the line it reads there is the place for a gentle
reminder. The session state of `P-C68` already says what it needs to know: `implement=loaded` (`TC-D64` (6)),
`implementing-change` and `implementing-goal`.

The rule, in the text of `ready --ai` only (the plain text and `--ai --json` stay as `OV-D44` has them): instruction (4),
`Start <id>`, becomes `Start <id> in a subagent` when all of these hold:

1. The session state has `implement=loaded` and does not have `implement-worktrees=loaded` (in the worktree variant the
   children are separate sessions, not subagents).
2. The caller is not a subagent.
3. The state has `implementing-change` or `implementing-goal`. A standalone item sets neither, and is one item.
4. The query is a target view (`--target <id>`) and `<id>` is the value of `implementing-change` or `implementing-goal`.
   Without it the count would cover the whole repository, and a stray `ready --ai` would nudge about unrelated work.
5. Two or more implementation items of that target remain: ready, in progress and blocked items, not waiting ones and
   not open changes. (One item gains nothing from a subagent, and the guide already says to do it yourself.)
6. The agent is Claude Code or OpenCode, the two that get the `--scope` sentence (`TC-D66` (3)). Antigravity handles
   subagents itself, and an unknown agent or a caller that is not an agent has no session state.

The instructions for waiting, open changes, `Finish <id>`, `Refine <id>` and the rest are unchanged. If the state cannot
be read (no session, a missing or unreadable file), the nudge does not appear and `ready` does not fail.

What this needs:

- **Telling a subagent from its parent.** A subagent has a state layer of its own only when it passes `--scope`, and
  `ready` has no such option, so a subagent running `ready --ai` looks like the parent and would be told to start the item
  in a subagent. `ready` gets `--scope <name>` and `--parent-session <id>`, with the meaning they have for `state`
  (`TC-D66` (2)), and `ready` finds its layers like `state` does (`find_layers`). It is a subagent when `find_layers`
  returns a subagent layer: a scope was given (Claude Code, OpenCode), or, for Antigravity, the conversation has a root
  other than itself (and Antigravity gets no nudge anyway, by 6). The guide's instruction to a subagent says to pass
  `--scope` to every `state` and `ready` call (`TC-D66` (3)).
- **An `implement-worktrees=loaded` key.** `skill --implement --worktrees` sets it in the calling session, next to
  `implement=loaded`. A plain `skill --implement` in the same session deletes it, so a session that once ran the worktree
  variant is nudged again in a plain run. A failure to write it never fails the guide, as for `implement` (`TC-D64` (6)).

What to change:

- A decision in `TC` for the key `implement-worktrees`, the options `--scope` and `--parent-session` on `ready`, and the
  subagent instruction that now names `ready`; it modifies `TC-D64` and `TC-D66`.
- A decision in `OV` for the nudge; it modifies `OV-D44`. Each approved decision it changes gets `modified by` in its tag
  (`MI-D31`), which the user approves.
- Items in `TC` (the key, the options, the guide text) and in `OV` (`build_ai_instruction`, which reads the state), with
  tests that write a state file for each case above, including a subagent (`--scope`) that is not nudged.
- `docs/conventions.md` and its bundled copy, `skill/implement.md` (the subagent sentence), and `CHANGELOG.md` (the text
  of `ready --ai` changes, and `ready` has two new options).

## Questions to settle when accepted

None. The four questions raised on recording were answered by the user on 2026-12-15: the nudge fires only in a target
view whose id matches `implementing-change` or `implementing-goal`; either key will do; a state that cannot be read
means no nudge and no failure; and `ready` becomes dependent on the session, which tests cover with fixture state files.
The threshold of two or more remaining items was proposed with them and is taken as agreed unless the user says
otherwise when the change is accepted.
