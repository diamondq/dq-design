# P-C90 A change written `Status: deferred until <ids>` is still read, though MI-D35 no longer accepts it

Summary: P-C90 Status: open Scope: MI Desc: `MI-D35` (2) says `deferred until` is no longer accepted for a decision, a question, a research topic or a change, and the tool reports it, but the report (`tag-malformed`, `CX-I25`) covers the first line of a decision, question and research topic only, so a change with `Status: deferred until <ids>` is read as before and nothing reports it.

- *Created:* 2026-12-17
- *Spawned:*
- *Outcome:*

Found while implementing `MI-I19`. The item reads `Status: blocked by <ids>` of a change and makes `migrate tags` rewrite
`Status: deferred until <ids>` to it, and for a decision, a question and a research topic the grammar module rejects
`deferred until` and names `blocked; by`. A change has no tag grammar of its own: its Summary line is read by
`change_summary_re` in `src/dq_design/grammar.py`, whose word `deferred` takes any text after it as its detail, and
`change-deferred-finished` still reads that detail as what the change waits on. So a change written `Status: deferred
until <ids>` is accepted and nothing tells its author to write `Status: blocked by <ids>`.

The proposal is a finding on a change whose `deferred` word is followed by `until`, with the message to write `blocked by`,
and the removal of `change-deferred-finished` and of the fixtures that use the old spelling once it is in. It touches the
checks of changes (`CX-I3`) and needs a finding kind, so it is not part of `MI-I19`.

*Consistency with the item grammar (the user's note).* `migrate tags` turned `deferred until <ids>` into `blocked; by
<ids>` for a decision, a question and a research topic (`MI-D35`). When a grammar is enforced on a change, and on a goal,
it should be the same one: the same status word and clause, `blocked; by <ids>`, with the `;` and the ids of any kind.
`MI-I19` as built reads and writes a change as `Status: blocked by <ids>` (no `;`); the work of this change makes the
change and the goal spelling agree with the item spelling, and moves `migrate tags` and the readers to it, with the
migration of this repository's changes, so the finding for `deferred until` names that spelling.

## Questions to settle when accepted

None.
