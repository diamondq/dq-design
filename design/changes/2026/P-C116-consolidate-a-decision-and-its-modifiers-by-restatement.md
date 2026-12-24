# P-C116 One decision restates a base decision and everything that modifies it

Summary: P-C116 Status: done Scope: project Desc: One new decision states the whole current rule and supersedes a base decision and all the decisions that modify it, the tool repoints the citations, and a finding flags a decision with several modifiers.

- *Created:* 2026-12-23
- *Spawned:* MI-D51, CX-D38, TC-D110, MI-I29, CX-I31, TC-I105, CX-D39, TC-I106, TC-I107
- *Outcome:* A decision may now supersede several (`MI-D51`, `MI-I29`): the `supersedes` clause takes several ids, and the checks match it and report a decision with several modifiers as a notice (`CX-D38`, `CX-I31`). `dq-design consolidate <id>` repoints the citations of the superseded decisions, renames the test functions named after them and reports collisions and repeated rows (`TC-D110`, `TC-I105`, `TC-I107`). The approval guard accepts the revision of an approved decision that cites them only when the id is the whole change (`CX-D39`, `TC-I106`). The command has not yet been run on this repository: the 30 notices point at the decisions that could be consolidated, and the first consolidation is the first review of its diff.

Raised by the user on 2026-12-23. `P-C66` added `modifies` and `modified by` tags so that a reader of either decision
finds the other, but the current rule is then spread over a base decision and its modifiers, and the reader has to merge
them. The old text stays live next to the changes to it. A consolidation replaces the whole group with one decision that
states the current rule.

What to add:

- **Many-to-one supersession.** A new decision states the whole current rule and supersedes the base decision and every
  decision that modifies it. Today a decision is superseded by exactly one other, and the new one may need to supersede
  several.
- **Citations repointed by the tool.** A citation of a superseded id usually means "the rule", so the tool rewrites it to
  the new decision. It leaves alone a citation inside a history sentence (the words the tool already reads, such as
  "supersedes"), and reports what it changed so the diff can be reviewed.
- **A finding for a long chain** (name to be settled, such as `modification-chain-deep`): an approved decision with two
  or more `modified by` tags. Off by default, like `modification-untagged`, and a project can turn it on.
- **The archive of `P-C115`** takes the superseded bodies, so the consolidation leaves one live decision and stubs.

What the user settled before recording this change:

- A consolidation always needs the user's approval, as a revision does: the user approves the new decision, and the
  repointed citations are shown as a diff for the user's review.

Things to watch:

- This builds on `P-C115` for what happens to the old bodies; it can be taken on first, but the old bodies then stay in
  `design.md` until `P-C115` is done.
- The new decision must carry everything that still holds from the old ones. The tool cannot check that, so the user's
  review of the text covers it.
- Approved decisions that cite a superseded one are today reviewed one by one (`P-C49`); a consolidation changes many of
  them at once.

## Questions to settle when accepted

1. *(done; by MI-D51)* How does a decision name the several it supersedes: `superseded by` on each old one pointing at the new one (the
   present tag), with the new decision carrying a `supersedes XX-Dn, XX-Dm` clause that the checks match, or something
   else? (Answered 2026-12-23: each old decision keeps `superseded by`, and the new one carries a `supersedes` clause that the checks match.)
2. *(done; by TC-D110)* Does the citation rewrite run in `build`, or as an explicit command the AI runs (for example `consolidate`), and does
   it edit approved decisions' text (a citation corrected) under the approval guard? (Answered 2026-12-23: an explicit `consolidate` command the AI runs; it may edit approved decisions' citations, which the approval guard allows.)
3. *(done; by CX-D38)* What number of modifiers makes the finding fire: two, three, or a setting? (Answered 2026-12-23: two, as the setting `modification_chain_depth`.)
4. *(done; by MI-D51)* Does a consolidation also cover a decision superseded by one decision with no modifiers, or only chains? (Answered 2026-12-23: only chains.)
