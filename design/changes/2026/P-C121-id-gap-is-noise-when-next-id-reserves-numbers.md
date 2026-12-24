# P-C121 `id-gap` reports gaps that `next-id` makes normal

Summary: P-C121 Status: done Scope: CX Desc: `TC-D112` (4) accepts a gap in a series because a reservation is never released, yet `id-gap` still reports every gap, so a repository that uses `next-id` collects noise from each abandoned worktree.

- *Created:* 2026-12-24
- *Spawned:* `CX-D46`, `CX-I38`
- *Outcome:* `id-gap` reports nothing while `[ids] enabled` is true and reports gaps as before when it is false (`CX-D46`, `CX-I38`); the kind, its group and its subjects are unchanged.

Found by the user on 2026-12-24. `TC-D112` (4) says no command deletes a reservation, so a number whose branch is
unmerged, cancelled or failed stays taken, and "a gap in a series is accepted". The `id-gap` check
(`src/dq_design/checks/cross.py`, group `layout`) still lists every number below the highest one that no record uses,
and says "ids are never renumbered; was one deleted?". `docs/conventions.md` ("Ids are stable") says a gap is reported.

With `[ids] enabled = true`, a gap is expected and the finding only grows. The case it used to catch indirectly, a record
numbered by hand, is now caught by `id-unreserved` (`TC-D116`). With `[ids] enabled = false` a gap can still mean that a
record was deleted, so the check keeps its meaning there.

Chosen by the user on 2026-12-24 (option 1 of three): `id-gap` reports nothing when `[ids] enabled` is true, and behaves
as it does today when it is false. It reads no remote and no reservation ref. Not chosen: skipping only the numbers that
have a reservation ref (needs the remote read of `id-unreserved`), and retiring the kind (breaks baselines that list it).

What has to change: a decision that modifies `TC-D112` (4) and `TC-D116` and says when `id-gap` is silent (a new
decision, which the user approves); the check in `cross.py`; the sentence in `docs/conventions.md` and its copy under
`src/dq_design/skill/references/`; tests for the silent case and the unchanged case; and a `CHANGELOG.md` entry, since a
finding kind changes behaviour (`TR-D5`).

## Questions to settle when accepted

1. *(done; by `CX-D46`)* When `[ids] enabled` is true but a series has records older than `next-id` (a repository that began before
   it), should `id-gap` still report the gaps below the first reserved number, or is every gap silent as soon as the
   setting is on? (Option 1 as chosen says silent; this confirms it for the old range.) (Answered 2026-12-24, on the
   user's instruction to answer it: every gap is silent, as `CX-D46` (1) proposes; The user approved
   `CX-D46` the same day.)
