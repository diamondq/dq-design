# CX-D30: rationale

The decision states the rule, including the lists of faults and the clauses (`TC-D117`, `TC-D118`). The clause numbers
are those of the decision, which the code and the tests cite.

## (3) Why the id stays known

A malformed tag keeps the id registered, as a missing tag does, so that text that cites the item is not reported as
dangling.

## (4) Why the `settled` kinds keep their names

So that no baseline changes.

## (5) The ratchet

A project that has such a line baselines it as it does every other kind, and the migration (`TC-D89`) then shrinks the
baseline.
