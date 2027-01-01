# P-C139 Clause points in modifies, modified by and Covers

Summary: P-C139 Status: open Scope: project Desc: a tag and a `Covers:` field name only ids, so which point of a decision is modified or implemented is written in prose that no tool reads.

- *Created:* 2026-12-31
- *Spawned:*
- *Outcome:*

Raised by the user on 2026-12-31, in a review of the consolidation of a new decision (never committed) that superseded
`CX-D20`, `CX-D21` and `CX-D47`. Optional and later; it benefits from the clause map of `P-C138` (the modified points of a base are half of
that map), and `P-C138` does not need it.

## What the review found

1. **`Covers:` names only ids.** An item that implements part of a decision cannot say which part.
2. **`modifies` and `modified by` hold only decision ids** (`tag_grammar.py`: a list of ids separated by `, ` or
   ` and `). Which point is changed is in prose, as `CX-D47` wrote it ("It modifies `CX-D20` (1)"). `modified by` is
   added to the base by the tool (`TC-D113` (2)) and never written by hand.

## What the user wants

- **(a) Clause-level `Covers`.** An item may name the points it implements (`Covers: CX-D20 on 3, 4`); a bare id means
  the whole decision. A consolidation with a clause map repoints the item to the new points, or lists it when a point it
  covered was dropped; the items of a dropped point are found exactly; `Done when` and Coverage could be checked against
  the points.
- **(b) Clause points in `modifies`.** `modifies CX-D20 on 2`: the modifier names the points of the base that it changes.
  A consolidation of a base and its modifiers then knows which base points were replaced, and `show` could mark them.
- **(c) A generated `modified by`** that carries the points, so the two halves cannot drift.

## Notes for the questions below

- **The number's direction.** In `modifies X on 2` the number is a point of X, as every citation reads. In the reverse
  link the number is also a point of the base, but `modified by Y (2)` would read as a point of Y.
- **Several points of one id, several ids.** `modifies CX-D20 on 2, 3 and 4, CX-D21 on 1`: an entry is an id,
  optionally `on` and a run of numbers (ranges as `2 to 4`, as `numbers_in()` reads them). Ids and numbers are different
  tokens, so after `on` the parser takes numbers while the next token is a number, and the next id starts an entry;
  `,` and `and` stay interchangeable. `;` cannot separate, because `repoint_clauses()` splits the tag on `; `. The
  bracket form `modifies CX-D20[2, 3, 4], CX-D21[1]` is simpler to parse but unlike the prose of the other clauses.
  The form preferred so far is `on`, for `modifies`, `modified by` and `Covers` alike.
- **No brackets of the `(2)` kind in a tag.** A tag is `*( ... )*`. `_mark_revised()` in `consolidate.py` matches
  `\*\([^)]*\)\*`, so a `(2)` inside the tag would stop it (no `revised <date>`, or in the wrong place). `TAG_RE` in
  `approval.py` is non-greedy and survives. Write points without brackets, or change the regexes with the grammar.
- **A silent failure to test.** `repoint_clauses()` compares each piece of a clause to an old id, so `CX-D20 on 2` would
  not be repointed and would stay on the superseded decision; the `_list(DEC)` validator rejects it too.
- **The reverse link.** `tag_grammar.add_modified_by` must merge points into an existing entry, not only add an id, and
  stay idempotent (a second `consolidate` run changes nothing).
- **Checks.** A named point must exist in the decision (`clause_points()`); a second check, that every point of an
  approved decision is covered by some item or by `none` with a reason, is a later step.
- **Guard and migration.** The approval guard accepts only an id repoint in a tag; a point inside a tag is new.
  `migrate tags` and the repointing of `see`, `modifies` and `modified by` (`TC-D111`, `TC-D113`) keep the points or
  hold them like a citation with a clause number (`TC-D130`).

## Questions to settle when accepted

1. Which syntax: `on` (preferred so far) or brackets?
2. Is a point optional everywhere (a bare id means the whole decision)?
3. May a modifier change points of the base and also say which of its own points do it?
4. What happens when a base is edited and its points renumber (an approved decision is held, so rarely)?
5. Does the Coverage table take points too, or only `Covers:`?
