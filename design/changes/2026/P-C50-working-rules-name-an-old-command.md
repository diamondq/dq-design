# P-C50 The manual's working rules name the old way to regenerate and check

Summary: P-C50 Status: done Scope: TC Desc: The working rules in the conventions manual name `build --strict` as the one command that regenerates and checks.

- *Created:* 2026-12-13
- *Spawned:* `TC-D24`, `TC-I37`
- *Outcome:* Rule 4 of the working rules, in both copies of the manual, says to run `dq-design build --strict`.

Seen while implementing `TC-I36`. Rule 4 under "Working rules for an implementer (human or agent)" in
`docs/conventions.md`, and in its bundled copy `src/dq_design/skill/references/conventions.md`, says to regenerate the
Markdown overview and run `dq-design --strict`. `TC-D24` says the manuals name `build --strict`, which does both.

## Questions to settle when accepted

None.
