# P-C144 A superseded decision is only archived, and consolidate collapses a base and its modifiers

Summary: P-C144 Status: done Scope: project Desc: the guide and the decisions reference send every decision that has a `supersedes` clause through `consolidate`, so an agent runs it after a plain supersession, which is not what it is for.

- *Created:* 2027-01-01
- *Spawned:* MI-D64, CX-D61, TC-D148, MI-D65, CX-D62, TC-D150, MI-I45, CX-I51, TC-I159, CX-D63, CX-D64, TC-D151, CX-I52, TC-I162
- *Outcome:* a plain replacement of a decision has its own relation: `replaces` on the new decision and `replaced; by` on the old one (`MI-D64`, `MI-D65`, `MI-I45`). `replaced` is a status word of a decision only; a replaced decision is not live in Coverage, the rollups, `ready`, `list`, `show` and `archive`, and `archive` moves its body like a superseded one. `replaces-mismatch`, `covers-replaced` and `replaced-unapproved` are new finding kinds, the three superseded-citation kinds stay silent for a replaced id, a question settled by a replaced decision is `settled-superseded`, and the approval guard accepts the edit to `replaced; by` (`CX-D61`, `CX-D62`, `CX-D63`, `CX-D64`, `CX-I51`, `CX-I52`). The guide, `decisions.md`, `consolidating.md`, the stub and the output of `consolidate` say that an AI replaces and archives, and that only the user starts a consolidation, and the manual pages name a replaced decision wherever they describe the archive (`TC-D148`, `TC-D150`, `TC-D151`, `TC-I159`, `TC-I162`).

Raised by the user on 2027-01-01, while `P-C139` was implemented with a child in a worktree. A new decision of that run
supersedes one decision (`CX-D45`), and both the parent and the child read the guide as saying they must run
`dq-design consolidate <new id>` after the archive. The user's rule: a decision that is superseded is archived and nothing
more; `consolidate` is for collapsing a base decision and the decisions that modify it (several `modifies` and
`modified by`) into one new decision.

## What was found

1. **The guide ties `consolidate` to any `supersedes`.** `src/dq_design/skill/guide.md` (line 9, "Starting point") says
   "Before you supersede or consolidate decisions (a new decision whose tag says `supersedes`), run
   `dq-design skill --consolidate` and follow it: it holds the whole procedure, including
   `dq-design consolidate <new id>`." The words "supersede or consolidate" and the `supersedes` trigger send every
   supersession there.
2. **The decisions reference runs it after the archive.** `src/dq_design/skill/references/decisions.md` ("Superseding a
   decision", line 19, and the paragraph above it that opens "To consolidate decisions") says "After a consolidation (a
   new decision with `supersedes`), run `dq-design consolidate <new id>` right after the archive". A reader takes it as
   supersede, archive, consolidate.
3. **The design defines `consolidate` by the clause.** `TC-D111`, `TC-D113` and `TC-D134` define what `consolidate` does
   in terms of the `supersedes` clause, because a consolidation is a new decision that carries one. The tool has no other
   trigger, so it cannot tell a one-for-one replacement from a consolidation.
4. **The stub is closer.** `.claude/skills/dq-design/SKILL.md` says "(a new decision that supersedes several)", which
   names the consolidation case; the guide and the reference do not.
5. **What a one-for-one supersession leaves.** The citations of the old id (`cites-superseded`, `covers-superseded`,
   `source-superseded-ref`) are corrected by hand, and a tag of an approved decision that cites it needs the user's
   approval (`decisions.md`, "Superseding a decision"). The guide should say so where it now says "consolidate".

## What the user wants

- **(a)** The guide and `decisions.md` say that a decision that only replaces one decision is superseded and archived
  (`dq-design archive`), and nothing more; its citations are corrected by hand as point 5 says.
- **(b)** The consolidation procedure (`consolidating.md`, `dq-design skill --consolidate`, `dq-design consolidate`) is
  named for what it is, collapsing a base and the decisions that modify it, and the guide sends a reader there only
  then.
- **(c)** `dq-design consolidate <new id>` may refuse, or say in its first line, when the new decision supersedes only one
  decision that nothing modifies, and names the archive as the whole procedure. This is an option to settle below.

## Questions to settle when accepted

1. *(done; by TC-D148)* Does `consolidate` refuse a new decision that supersedes one decision with no modifiers, or only
   print that nothing needs collapsing? Neither: the user decided on 2027-01-01 that the command gets no guard, and that
   only the user starts it.
2. *(done; by MI-D64)* Is a new decision that supersedes two unrelated decisions (neither modifies the other) a
   consolidation? The tool does not classify. A plain replacement, of one decision or several, is `replaces`;
   `supersedes` and `consolidate` are for the user to choose.
3. *(done; by TC-D148)* Do `TC-D111`, `TC-D113` and `TC-D134` need a new decision that modifies them, or is the wording of
   the guide and the reference enough? `TC-D134` is modified. `TC-D111` and `TC-D113` define what `consolidate` does and
   stay as they are.

## What was settled

The user's answers on 2027-01-01 widened the change beyond wording, and (c) above is dropped.

- A decision cannot be superseded by hand without the processing that `consolidate` does: the points of the new decision
  need not match those of the old, so the citations cannot be corrected one for one.
- A plain replacement therefore gets its own relation, `replaces` on the new decision and `replaced; by` on the old one,
  with a new status word `replaced` (`MI-D64`). It repoints nothing and raises no finding for an existing citation
  (`CX-D61`).
- An agent replaces and archives by default. `consolidate` and `supersedes` are started only by the user, and the command
  has no guard (`TC-D148`).
