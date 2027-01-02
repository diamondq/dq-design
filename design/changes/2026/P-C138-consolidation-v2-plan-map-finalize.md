# P-C138 Consolidation v2: the tool plans it, a map records each old point, and the tool finalizes it

Summary: P-C138 Status: done Scope: project Desc: rework consolidation into plan, check-map and finalize, so that no old point is dropped without a word and the implementation items, Coverage rows and tests behind a dropped point are found.

- *Created:* 2026-12-31
- *Spawned:* `TC-D152`, `TC-D153`, `TC-D154`, `TC-D155`, `TC-D156`, `TC-D157`, `MI-D66`, `MI-D67`, `MI-D68`, `CX-D65`, `MI-I46`, `MI-I47`, `CX-I53`, `CX-I54`, `CX-I55`, `TC-I163`, `TC-I164`, `TC-I165`, `TC-I166`, `TC-I167`, `TC-I168`
- *Outcome:* Consolidation now runs as three calls, `consolidate --plan`, `--check-map` and `--finalize` (`TC-D152`,
  `TC-I163` to `TC-I168`), with a clause map that gives every old point a row or a reason for dropping it. The tool
  rewrites citations through the map and lists the implementation items, Coverage rows and tests behind a dropped
  point. The tag clause `part of`, the implementation item status `superseded` with `Superseded By`, the kinds
  `part-of-mismatch` and `item-superseded-by`, and the approval guard's acceptance of a replaced decision that becomes
  superseded are in (`MI-I46`, `MI-I47`, `CX-I53`, `CX-I54`, `CX-I55`). `CHANGELOG.md` has the one entry.

Raised by the user on 2026-12-31, in a review of the consolidation of a new decision (never committed) that superseded
`CX-D20`, `CX-D21` and `CX-D47`. It works at the level of a decision and its numbered points, and needs nothing from `P-C139`.

**Scope (the user, 2026-12-31).** The map applies to a consolidation only: the run that the user asks for in that turn
(`TC-D148`), where a new decision supersedes several old ones and `dq-design consolidate` repoints the citations. It does
not apply to a decision written with `replaces`, which archives and stops. A consolidation may take in replaced decisions
as well as superseded ones, so the set it covers can hold a decision that is `replaced; by` another.

Example (the letters stand for decision ids). `A` is replaced by `B` (3 points each), and `C` modifies `B` (2 points). The user asks for a
consolidation; the new `D` has 4 points and supersedes `A`, `B` and `C`. The map has 8 rows, one per old
point (3 + 3 + 2), each going to a point of `D` or "dropped, because ...". `A` gets its own rows and is not
mapped through `B`: the citations of `A (n)` were never corrected when it was replaced (`TC-D148`), so the
consolidation is the first place they are repointed, and a point of `B` may itself be dropped or merged.

## How a consolidation works today

1. **The user asks for it, in chat.** Nothing in the tool records the request. No command or file takes a list of
   decisions to consolidate. The guide (`dq-design skill --consolidate`, `consolidating.md`, `TC-D134`, `TC-D148`) tells
   the AI to run it only when the user asked for a consolidation in that turn.
2. **The AI writes the new decision** (say `D`) with every part of the old ones that still holds, shows the user
   the text ("the tool cannot check that nothing is lost"), and gets the user's approval.
3. **The AI records the set in tags.** It tags the new decision `*(approved; supersedes A, B, C)*` and each
   old one `*(superseded; by D)*`. The `supersedes` clause is the only machine-readable record of which decisions
   are consolidated.
4. **The AI searches who depends on the old decisions** (`dq-design search <old id>`, and a topic search with
   `--history`), and runs `dq-design archive`, which moves the old bodies to `archive.md` and leaves a stub.
5. **The AI runs `dq-design consolidate D`** (`TC-D110`). The command takes only the new id and reads the set from
   its `supersedes` clause; it refuses a decision that is not `approved` or has no such clause. It repoints each bare
   citation of an old id, in the design files and in the sources, to `D`, and marks an approved decision it edits
   `revised`. It leaves alone the tags, the text of `D`, `archive.md`, the history folder, history sentences, and the
   change, goal and research findings files.
6. **A citation with a clause number is held, not repointed**: `B (3)` stays, because "no rule maps an old clause
   to a new one". It is listed for the AI to renumber by reading both texts. The same holds for points in `modifies`,
   `modified by`, `see`, `Covers:` and `Builds On:`. The report also lists other files that name an old id, rows that now
   hold the new id more than once, and test names that could not be renamed. A test `test_<old>_*` is renamed
   `test_<new>_*`, right only when the behaviour is still wanted.
7. **The AI reads each listed citation, repeats `consolidate` until it exits 0, runs `build --strict`, and leaves the
   diff for the user.** Nothing in this run asks what became of a point that the new decision no longer states.

What checks this run today: `supersedes-mismatch` (`CX-D38` (1)) requires each decision named in `supersedes` to exist,
be `superseded`, and be superseded by the new decision. A `replaced` decision fails it, so the example above cannot be
consolidated today (see finding 5).

## What the review found

1. **A point was dropped without a word.** `CX-D47` had six numbered points; the new decision carried them in its point (3), and
   some behaviour is no longer stated: the HTML copy of a goal file, "a goal has no `superseded` state", and "a
   malformed goal is not in the map". Nothing in the procedure makes the AI say what became of each old point, and the
   tool cannot check that nothing is lost (`consolidating.md`: "Show the user the text").
2. **Clause citations are repointed by hand.** `TC-D130` holds a citation with a clause number because "no rule maps an
   old clause to a new one". The change of `CX-D20 (3)` to the new decision's point (4) in `tests/test_checks.py` was a renumbering the AI
   decided by reading.
3. **An item has no honest status when its decision is replaced.** An item can be `dropped` ("will not be built"; the
   reason goes in Evidence; its `Covers:` is not checked; in the Coverage table it is out of coverage, and a row that
   lists only dropped items needs `no code: <reason>`). A `done` item cannot be `dropped`, yet its code may implement a
   behaviour that a later decision removed. There is no `superseded` status for an item, and nothing ties a retired
   decision to the item that implemented it. `consolidate` only repoints `Covers:`.
4. **Tests and Coverage rows of a dropped point are found by nobody.** `consolidate` renames `test_<old>_*` to
   `test_<new>_*`, right only when the behaviour is still wanted. `coverage-tests` reports a test prefix that matches
   no test, but only for a row of a `done` item; a row for a dropped decision is reported by `coverage-mismatch` or
   `coverage-unknown`, depending on how the decision went away.
5. **A replaced decision cannot be consolidated.** `supersedes-mismatch` accepts only a `superseded` target, and the
   consolidation step tags each old decision `superseded; by <new>`. A decision that is `replaced; by B` therefore
   cannot be named in `D`'s `supersedes` clause, although its citations are exactly the ones still to be repointed.

## What the user wants

- **(a) A clause map, for a consolidation.** An explicit mapping from each numbered point of each decision named in
  `supersedes` (replaced ones included) to a point of the new one, or "dropped, because ...". The tool checks that
  every old point has a row, that each target point exists in the new decision (`clause_points()` reads them) and that
  each drop has a reason. It cannot check that a reason is true or that a carried row carries the meaning; it makes a
  drop a visible act the user can review and sample. A decision written with `replaces` needs no map.
- **(b) `consolidate` uses the map.** It repoints a held clause citation mechanically (`CX-D20 (3)` to the new decision's point (4)), and
  lists a citation of a dropped point with its recorded reason.
- **(c) An item status `superseded`.** `*(superseded; by <item>)*` for an item: "built, later replaced by `<item>`". A
  `done` item stays unedited history (`show --history`). The tool checks that the replacement exists.
- **(d) What is listed per dropped point.** The items whose `Covers` rested on it, the Coverage rows, and the tests with
  that prefix, each for the AI to decide (drop or supersede the item, delete or rename the tests), and a line in
  `consolidating.md` for each of item, row and test.
- **(e) A consolidation may take in replaced decisions.** `supersedes` accepts a `replaced` decision, and the guide says
  how it is tagged afterwards.
- **(f) A guided consolidation, in three calls, each selected by a parameter** (the user, 2026-12-31; never one
  argument that means an old decision in one call and the new one in another). Each call is computed from the
  repository, stores nothing, and can be repeated; the guide says the AI starts only when the user asked (`TC-D148`).
  1. `dq-design consolidate --plan <id> [<id>...]` is read-only. It takes the decisions the user named and finds the
     set that must go together: the connected group of live and replaced decisions linked by `modifies`, `modified by`,
     `replaces` and `replaced by`, going up to the base and down to every other modifier, and leaving out a decision an
     earlier consolidation already superseded, and ignoring `see` and plain citations. It prints the set and the
     instruction: show the user the set and get their answer (they may narrow it or add to it), then write a new
     decision that carries every part of the set that still holds, with the map, in the state `proposed`.
     A later `--plan` on a set that a pending new decision already names says so.
  2. `dq-design consolidate --check-map <new id>` works on a `proposed` decision and edits nothing. It checks the map
     (every point of every decision in the set has a row, each target point exists, each drop has a reason), prints
     what is wrong and the instruction for the map, and is run by the AI before it shows the decision and the map to
     the user. The user reviews the new decision and the map together, then approves.
  3. `dq-design consolidate --finalize <new id>` does the repointing of today's `consolidate`, driven by the map. It
     refuses an unapproved decision and an incorrect or missing map. It repoints bare citations and clause citations,
     and returns what it cannot fix (a citation of a dropped point, with its reason from the map, and what (d) lists)
     with the instruction "fix it, or ask the user". The AI does the work and calls it again. The cycle ends when no
     citation of an old id is left and nothing behind a dropped point is outstanding; then `build --strict`, exit 0.
- **(g) A consolidation may be larger than one decision can hold.** Twenty decisions merged into one cannot fit the
  limit (`decision_max_chars`, `CX-D49`; 2100 here). A first consolidation of an existing codebase can bring in a large
  set, so either the limit is lifted for a consolidated decision, or the guide tells the AI to split the result into
  several new decisions (part 1, part 2, ...). The user's idea for the map (2026-12-31): each new decision's
  rationale file lists only the mapping to the points of that decision, and `--check-map <new ids>` and
  `--finalize <new ids>` take the whole group and check that the maps of all the new ids together cover the complete
  set of points of the old decisions. Things to settle with it: an old point that goes to points of two parts is listed
  in both maps, which is allowed; a dropped point goes to no new point, so it is listed in exactly one file (any part
  will do, the user 2026-12-31, as long as the drop appears exactly once), and a point that one map carries and
  another drops is an error; each old decision is `superseded; by` all the parts that take something from it.
  When `--finalize` repoints a citation of an old point that maps to several new points, the citation names all of
  them: with point 2 of `A` mapped to point 1 of `D` and point 2 of `E`, `A (2)` becomes `D (1), E (2)` (the user,
  2026-12-31); inside one new decision the points join, so `A (2)` mapped to points 1 and 3 of `D` becomes `D (1, 3)`.
  The same holds for the points in `modifies`, `modified by`, `see`, `Covers:` and `Builds On:`.

## Notes for the questions below

- The map does not fit in the decision (`decision_max_chars`, 2100 here). It runs across several old decisions into one
  new one, so it is one block per consolidation; candidates are a rationale file of the new decision (`CX-D51`) or a
  block in the new decision's own entry of `archive.md`.
- The order: `--plan`; write the new decision (its points must exist) as `proposed`, with the map; `--check-map` until it
  is clean; the user reviews both and approves; tag the old decisions and run `dq-design archive`; `--finalize`. The map
  is reviewed before the approval, because the drops are what the user wants to see. Check that the approval guard
  lets the map be written, and changed after a review, while the decision is `proposed`, and that the place chosen
  for the map is not blocked once the decision is approved.
- The set can be large on the first consolidations of an existing codebase and small once the codebase is clean. The
  user sees the set before anything is written, and can name several starting ids.
- `check` already points at a long chain of modifiers (`CX-D38` (2)); it could name the id to pass to `--plan`.
- Many-to-one (`CX-D47` (1) and (4) both go to point (3) of the new decision) and one-to-many must be possible. A decision with no
  numbered points is mapped as a whole.
- When it is enforced: `--finalize` refuses to run without a complete map (the user, 2026-12-31), and `--check-map` is
  how the AI finds out before that.
- An AI may write "no longer needed" for every drop; a required reason still makes the drops greppable and sampleable.
  Start with the placement and the completeness check, and see how the AI behaves.
- A later consolidation of the new decision gets its own map; the citations of the first set already point at it.
- `dropped` and `superseded` are handled together in several places, and each needs a decision for the new status:
  coverage, `builds-on-retired`, `claim-finished`, the readiness and blocker rankings, `search` and `show` with
  `--history`. List them when the decision is written.

## Questions to settle when accepted

1. *(done; by `TC-D154`)* Settled by the user, 2026-12-31: the map lives in the rationale file of the new decision (`CX-D51`), because it is
   written and reviewed while the decision is `proposed`, and an entry in `archive.md` is only filled when the old
   decisions are archived, after the approval. To check when the decision is written: the approval guard lets the
   rationale file be edited while the decision is `proposed`, and the guide lets the AI open it for this purpose.
2. *(done; by `TC-D152`)* Settled by the user, 2026-12-31: `--finalize` refuses without a complete map, and the three parameter forms replace
   the old `dq-design consolidate <id>`. With no parameter the command prints a short usage that points at `--plan`;
   the guide text and the tests that call the old form move to `--finalize`.
3. *(done; by `TC-D156`)* Settled by the user, 2026-12-31: for an implementation item whose `Covers` rested only on a dropped point,
   `--finalize` lists the item, its Coverage row and the tests with that prefix, and the AI decides. The tool never
   changes an item's status.
4. *(done; by `CX-D65`)* Settled by the user, 2026-12-31: a `done` item that becomes `superseded` keeps its `Covers` as unedited history and
   leaves the Coverage table, as a dropped item does (a row that lists only superseded items needs `no code: <reason>`).
5. *(done; by `MI-D66`)* Settled by the user, 2026-12-31 (against the recommendation to leave the tag alone): when a consolidation takes in a
   replaced decision (`A`, `replaced; by B`), its tag becomes `superseded; by D`, so the `supersedes` check works as it
   does today. The history stays in the archive: the `archive.md` entry of `A` keeps its original first line
   (`replaced; by B`) and the entry of `B` keeps `replaces A`, since an entry may carry the tag it had at `HEAD` and the
   checks read only the stubs (the user, 2026-12-31). The live stubs of `A` and `B` both say `superseded; by D`, because
   the consolidation step replaces the whole tag, so the `replaces` check (`CX-D61`) has no pair left to check. To
   verify when the decision is written: the approval guard allows an existing archived stub to change from
   `replaced; by B` to `superseded; by D` while its entry keeps the old tag.
6. *(done; by `MI-D67`)* Settled by the user, 2026-12-31: an oversized result is split into several new decisions (part 1, part 2, ...), each
   within the limit and each with the map of its own points (item (g)). Open, for the decision: how a decision says
   it is a part of a group, and how `--check-map` and `--finalize` find the rest of the group (the ids are passed on the
   command line; the `supersedes` clauses of the parts may name the same old decisions).
7. *(done; by `TC-D153`)* Settled by the user, 2026-12-31: `--plan` always returns the whole connected group (`modifies`, `modified by`,
   `replaces`, `replaced by`), prints it with a count and refuses nothing; the user narrows it or names more starting
   ids.
