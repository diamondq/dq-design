# P-C74 Point the guides and skills at `ready --next --ai`

Summary: P-C74 Status: done Scope: project Desc: change the guide, the skills, the instruction section and the docs so that an AI agent asks "what is next" with `ready --next --ai` (one item) instead of `ready --ai` (every ready, blocked and waiting item and open change).

- *Created:* 2026-12-15
- *Spawned:* `TC-D78`, `TC-I64`, `OV-I34`
- *Outcome:* The guide, the stub skill, the instruction section, `skill --implement` and `migrate.md` tell an agent to run
  `ready --next --ai` (with `--target <id>` for an assigned id) for what is next (`TC-D78`, `TC-I64`), and `ready --next
  --ai` lists what its guidance line names when nothing is ready to start (`OV-I34`). The full `ready --ai` stays for an
  overview.

Found together with `P-C73`. Today the guide, `SKILL.md` (the stub, the packaged skill and the two installed copies), the
instruction section that `init` writes and the implement guides all tell the agent to run `ready --ai`. That prints the
ready, blocked and waiting items and the open changes, though an agent that asks what is next needs one id. It then reads
that id's details, so the longer listing costs tokens on every session start and most of it is never used. `ready --next`
already prints the single highest-ranked ready-to-start item, and `--ai` adds the one `AI Guidance:` line, so
`ready --next --ai` gives the agent its instruction and its one item.

What to change, as proposed (the answers below are the user's to give):

- Every place that names `ready --ai` as the way to find work names `ready --next --ai` instead: `src/dq_design/skill/`
  (the guide, `SKILL.md`, the implement guides, the references), `skills/dq-design/SKILL.md`, the installed stubs under
  `.agents/` and `.claude/`, `src/dq_design/instructions.py`, the help texts in `cli.py` and `docs/conventions.md`.
- The full `ready --ai` stays, and the guide says when to use it: the user asks for an overview, what is blocked or what
  is waiting, or an open change to pick.
- When `--next` finds nothing ready, its output must still send the agent on: today it prints only the guidance line
  ("Present the open changes, and accept one"), without the changes it names, so the agent needs a second call.
- `CHANGELOG.md` records the change of wording.

## Questions to settle when accepted

1. *(settled by TC-D78)* When nothing is ready, should `ready --next --ai` also list the open changes or the waiting items it tells the agent
   to present, so one call is enough? Or does the agent run `ready --ai` after that guidance line?
2. *(settled by TC-D78)* Does the stub that is installed in a project's `.claude/` and `.agents/` need a new `dq-design-stub-version` so that
   projects refresh it, or does the stub only point to the guide?
3. *(settled by TC-D78)* Should a session that runs `ready --next --ai` while an item is already in progress in a sibling worktree
   (`--worktrees`) get the next item that is free, or the one that is in progress?
4. *(settled by TC-D78)* Do the approved decisions that name `ready --ai` (`design/tool/cli/design.md`, `design/output/overview/design.md`)
   stay as they are, since they describe the command, or does one of them need a new decision that modifies it?
