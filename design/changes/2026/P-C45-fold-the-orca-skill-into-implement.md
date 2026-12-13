# P-C45 Replace the dq-design-orca skill with `skill --implement --worktrees`

Summary: P-C45 Status: done Scope: TC Desc: Remove the dq-design-orca companion skill and serve its workflow as the worktree variant of `dq-design skill --implement`.

- *Created:* 2026-12-13
- *Spawned:* `TC-D39`, `TC-D40`, `TC-D41`, `TC-D42`, `TC-D43`, `TC-D44`, `TC-D45`, `TC-D46`, `TC-I32`, `TC-I33`, `TC-I34`, `TC-I35`
- *Outcome:* `dq-design skill --implement --worktrees` serves the worktree variant of the implement workflow, the
  `dq-design` stub names it, the `dq-design-orca` skill is removed, and a leftover copy of it is reported.

`dq-design-orca` is a second skill that says how to implement changes and items with Orca child worktrees. `P-C44`
serves the workflow for implementing a change or a goal from the `dq-design` skill itself, as
`dq-design skill --implement`. The two overlap and already differ. Get rid of the companion skill and make its content a
variant of that workflow, so it shares its rules and matches the installed version.

## The variant

`dq-design skill --implement --worktrees` serves the same run as `--implement`: settling the design before any code,
asking once about commits, handling gaps and ending the run. It replaces only how an item is given out and brought back:
a child worktree instead of a subagent in the shared tree (in parallel where the items do not depend on each other),
relaying a child's questions to the user, merging, regenerating and checking, and cleanup.

The variant is about worktrees. Orca is a detail of how it is carried out: the served text has the Orca instructions
when the `ORCA_*` environment variables are present.

Where the two workflows differ, the rules of `P-C44` win. In particular, something noticed along the way that is not
part of the item is recorded as an `open` change, not as a `todo` item, question or proposed decision. The Orca review by
the user before any worktree or branch is removed stays.

So that a request for worktrees leads to these instructions, the `dq-design` stub, its description included, always names
the variant. `skill install-stub` writes the same stub with or without Orca.

## Installed copies of the old skill

Projects that ran `skill install-stub` keep a `dq-design-orca` folder with outdated instructions. The tool reports it and
the user deletes it; the tool deletes nothing. When an AI agent is the caller (`TC-D21`), the report also tells it,
explicitly, to delete those folders after asking the user and getting approval. That is so on `build`, `check`, `ready`
and `skill`, with or without `--ai`, but not on `skill install-stub`, which does not give the instruction.

## Things to watch

- `TC-D12` (companion skills are bundled, installed and kept in sync) and the last sentence of `TC-D36` (`dq-design-orca`
  does not change) are approved, so new decisions have to supersede them.
- With `dq-design-orca` gone there is no companion skill left. `TC-D13` (version markers) still applies to `dq-design`.
- The package data, the copies under `skills/`, `.agents/skills/` and `.claude/skills/`, `README.md`,
  `RELEASE-INSTRUCTIONS.md` and the tests name the skill.
- `CHANGELOG.md` notes the removal and that an installed copy has to be deleted (`TR-D5`).
- It builds on `P-C44`.

## Questions to settle when accepted

1. *(settled by TC-D42)* When is a leftover `dq-design-orca` reported? Proposed: as an out-of-date stub is now (`TC-D13`): one line on stderr
   on every `build`, `check`, `ready` and `skill` run, for each copy in the repository's `.agents/skills/`,
   `.claude/skills/` or `skills/` that carries the dq-design version marker. It is not a finding and does not change the
   exit status, and it stops once the folder is deleted. Copies in the user's home folder are not looked for.
2. *(settled by TC-D40)* Do the companion-skill mechanics stay in the code for a later companion skill? Proposed: no, remove them.
3. *(settled by TC-D41)* Does the installed stub differ under Orca? No: it always mentions worktrees, and Orca is decided when
   the text is served.
