# P-C64 The implement guide makes the test suite run twice per item

Summary: P-C64 Status: done Scope: TC Desc: `dq-design skill --implement` has the subagent run the full test suite once at the end and report the result, and the parent trust that result, rerunning the suite only when the report names none, and otherwise run only `build --strict`.

- *Created:* 2026-12-15
- *Spawned:* `TC-D67`, `TC-I55`
- *Outcome:* `TC-D67` approved and `TC-I55` done: `skill --implement` has the subagent run the suite once and report it, and the parent runs only `build --strict` unless the report names no result.

Seen in another repository, in a run of `dq-design skill --implement`. The "Check" step and "What to tell the subagent" in
`src/dq_design/skill/implement.md` say the subagent runs "the project's tests and `dq-design build --strict`" before
returning, and the parent then checks each item itself. A project with a slow suite therefore runs it twice per item, even
when the whole suite is a single command.

What to change in the wording of `implement.md`:

- The subagent runs the full test suite once, at the end of its work, and reports the result (command and outcome).
- The parent does not rerun the suite. It trusts the reported result and runs only `dq-design build --strict`.
- If the subagent's report names no test result, the parent runs the suite itself.

`implement-worktrees.md` is out of scope: its children work in separate worktrees and its parent runs the tests on the
merged tree, which no child has seen, so the suite there is not a duplicate run.

## Questions to settle when accepted

None. Both questions raised on recording were answered by the user on 2026-12-15 (the worktrees guide is out of scope; the
parent reruns the suite when the report names no result), and the answers are in the wording above.
