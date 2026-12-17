# P-C89 The approval guard and the citation check do not read the new tag shapes that the migration writes

Summary: P-C89 Status: done Scope: TC Desc: After `migrate tags --write` on this repository, `build --strict` reports 11 `approved-text-changed` and 1 `cites-superseded` finding, because the guard reads only comma lists of ids in `modifies` and `modified by`, and the citation check stops its sentence at the `;` of `superseded; by`.

- *Created:* 2026-12-17
- *Spawned:* `CX-I27`
- *Outcome:* Fixed as a bug of `CX-D31` (2) and `CX-D3`, with no new decision (`CX-I27`): the guard reads an `and` list of ids in `modifies` and `modified by`, and the citation check keeps the `by` clause of a `superseded; by` tag with the word before it. A test covers each.

Found while implementing `TC-I80` (`TC-D89`, `TC-D91`, `P-C86`), which ran `migrate tags --write` on this repository.
`build --strict` then fails, so the migration cannot be committed as it stands. Two causes, both in code that the
earlier items of `P-C86` should have made read the new tag shapes.

1. *The guard does not read an `and` list.* `modifies_re` and `modified_by_re` in `src/dq_design/grammar.py` (lines 92
   and 93) take ids separated by commas only, and `_mod_ids` in `src/dq_design/checks/approval.py` uses them. The
   migration writes `modifies TC-D59, OV-D24 and TC-D22` (`MI-D38`), so the guard reads only `TC-D59, OV-D24`, finds
   that the decision it edited, `TC-D22`, is not named back, and reports `approved-text-changed`: 11 decisions,
   `TC-D22`, `TC-D27`, `TC-D31`, `TC-D32`, `TC-D37`, `TC-D39`, `TC-D40`, `TC-D54`, `TC-D56`, `TC-D65` and `TC-D66`, all
   in `design/tool/cli/design.md`. The cross-file check `modifies-mismatch` reads the new grammar and is clean, so only
   the guard is wrong. This is the tag-only edit `CX-D31` (2) says to accept, so no decision needs to change.
2. *The citation check cuts the sentence at the `;`.* `HISTORY_WORDS` (`src/dq_design/checks/source.py`) finds
   `supersed` in the old tag `superseded by OV-D10`, which excused the id. The new tag `superseded; by OV-D10` is split
   by `sentence_at` at the semicolon, so the `by OV-D10` part has no history word and `cites-superseded` is reported for
   `design/output/overview/design.md:30` (the tag of `OV-D9`). The id in a `by` clause of a superseded tag is the
   replacement, not a citation.

Both are fixes to the code, with a test each (the guard with an `and` list in the tag, the check with a `superseded; by`
tag of a decision whose replacement is itself superseded). The migration of this repository has to wait for them
(`TC-I80` is not done until `build --strict` is clean).

## Questions to settle when accepted

1. *(done; by CX-I27)* Is this a bug fix of `CX-D31` (2) and `CX-D3` (no new decision), or does it need a decision of its own? The proposal is a bug fix, since `MI-D38` already allows the `and` list and `CX-D31` (2) already accepts the edit.
