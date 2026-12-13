# P-C49 Revise an approved decision when what it cites is superseded

Summary: P-C49 Status: done Scope: project Desc: An approved decision that cites a superseded one can be revised with the user's approval, so every such decision gets reviewed.

- *Created:* 2026-12-13
- *Spawned:* `CX-D24`, `TC-D49`, `CX-I17`, `TC-I40`
- *Outcome:* The approval guard accepts a revision of an approved decision that cited a superseded one, with
  `notice[newly-revised]`, and the guide says what to review and that the user approves a revision.

Seen while implementing `TC-I33`. Tagging `TC-D12` as superseded by `TC-D40` reports `cites-superseded` on the approved
decisions `TC-D13` and `TC-D20`, and the approval guard does not let their text change. The finding is wanted: each
citing decision has to be checked against what replaced the old one.

## Proposed

- The approval guard accepts a text change to an approved decision only if, before the change, that decision cited a
  decision that is now superseded. Its tag gains `revised <date>`, and `build` prints a notice, as for a new approval.
- The revision keeps the trail: it cites the new decision and says which one that supersedes.
- A decision whose own rule would change is superseded instead, and the decisions citing it are reviewed the same way.
- Only the user approves a revision.
- The guide tells the AI to review every citing decision, and to search for decisions that depend on the old one without
  citing it.

## Things to watch

- The guard cannot tell a corrected citation from a change of meaning, so the user's review of the diff covers that.
- A history word such as "supersedes" clears `cites-superseded` for its sentence, whether or not anyone reviewed it.

## Questions to settle when accepted

None.
