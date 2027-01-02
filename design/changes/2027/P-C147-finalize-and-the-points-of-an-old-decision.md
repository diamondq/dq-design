# P-C147 Finalize and the points of an old decision

Summary: P-C147 Status: done Scope: TC Desc: rulings of the user on what `consolidate --finalize` does with the points of an old decision, which depart from or fill gaps in `TC-D152`, `TC-D155` and `TC-D156`.

- *Created:* 2027-01-02
- *Spawned:* `TC-D158`, `TC-I169`
- *Outcome:* The user approved `TC-D158` on 2027-01-02, and `TC-I169` carries it out. `--finalize` leaves the
  relation entries inside the set, refuses a `supersedes` clause that lacks a linked decision, keeps what rests on a
  dropped point or a dropped decision listed, and refuses ids of two groups. The set is no longer narrowed at the plan
  step (`TC-D153` (3)).

Raised by the user on 2027-01-02, after the run of `P-C138` reported six observations. `P-C138` is done, so this change
carries the rulings instead of its `Spawned:` list.

## What the user ruled

1. **Points in a tag entry.** The points after `on` in `modified by OLD on (points)` belong to the decision that carries
   the tag, not to OLD, and the clause map says nothing about them. Entries of `modifies` and `modified by` among the
   decisions of the set go away with their carriers (`TC-D153` (1)). The user may not narrow the set at the plan step (option 1 of 2027-01-02), so no decision outside
   the set carries an entry that names one inside it; `--finalize` refuses a set that lacks a linked decision.
2. **Dropped point.** A bare `Covers:` entry and the Coverage row of an old decision with a dropped point stay
   unrewritten, so `TC-D156` (1) and (2) keep listing them.
3. **Wholly dropped decision.** A bare citation of it is listed as a block with the reason from the map.
4. **One group.** One `--finalize` call names new decisions of one group.

The decision is `TC-D158` (proposed); the work waits for the user to approve it (`TC-I169`).

## Questions to settle when accepted

1. *(done; by `TC-D158`)* Does the user approve `TC-D158` as written, in particular that the set can no longer be narrowed (a change to
   `TC-D153` (3))?

Two small fixes that need no decision were made in the same follow-up: the approval guard counts `D (1), E (2)` as one
citation, and a test covers `show --history` of a superseded implementation item.
