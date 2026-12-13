# P-C47 The guide and the implement workflow restate each other

Summary: P-C47 Status: done Scope: TC Desc: `skill` and `skill --implement` state the steps for taking on a change and the rule for commit messages once, without a seeming conflict.

- *Created:* 2026-12-13
- *Spawned:* `TC-D47`, `TC-I38`
- *Outcome:* Section 1 of the implement workflow points to steps 1 to 3 of "Taking on a change", and step 4 of the guide
  applies only when a change is accepted without being implemented. A prompt that says to commit answers the run's
  commit question (`TC-D47`).

The `dq-design` stub has the agent read `dq-design skill` and then `dq-design skill --implement`, so both texts are in
front of it at once. Seen in version 0.3.6, by reading the two served texts (`src/dq_design/skill/guide.md` and
`src/dq_design/skill/implement.md`).

- **Settling the design.** Steps 1 to 3 of "Taking on a change" in the guide (accept, ask the open questions, record the
  decisions and items) are restated more briefly in section 1, "Settle the design before any code", of the workflow,
  which extends them to goals.
- **Commit messages.** Step 4 of "Taking on a change" says the commit message is the user's to approve. Section 2 of the
  workflow asks once about committing and then writes the messages without asking again. Step 5 says the workflow's
  question takes the place of the one in step 4, but says nothing about the approval of messages, so an agent reads the
  stricter rule first and has to work out that it no longer applies.

## Proposed

- Section 1 of the workflow points to steps 1 to 3 of "Taking on a change" and adds only what differs for a goal.
- Step 4 of the guide says that its commit question and its approval of the message both apply only when a change is
  accepted without being implemented.

The rule for a gap in the design and the step that marks a change `done` also appear in both texts. They stay: they are
short, and each reads correctly on its own. The same holds for the version and settings header that both print.

## Things to watch

- `P-C45` adds a worktree variant of the same workflow, so this is best done after it.

## Questions to settle when accepted

None.
