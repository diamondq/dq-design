# P-C129 `next-id` reserves several numbers in one call

Summary: P-C129 Status: done Scope: TC Desc: `next-id` builds the whole design tree and talks to the remote on every call, so numbering a large change (about 70 records over several series) takes over two minutes; let one call reserve several numbers of one series and of several series.

- *Created:* 2026-12-28
- *Spawned:* `TC-D126`, `TC-I127`
- *Outcome:* `TC-D126` modified `TC-D112` so that `next-id` takes `SERIES[:COUNT]` arguments, reserves up to 100 numbers per call and prints the ids already reserved when a later reservation fails; `TC-I127` implemented it with one tree build and one read per series, and updated the guides, `docs/conventions.md` and `CHANGELOG.md`.

Raised by the user on 2026-12-28, after an agent in the `tengri` project numbered the records of a large change with a
shell loop of 70 `dq-design next-id` calls (16 series, from 1 to 13 numbers each) that took over two minutes.

## Why

`next-id <series>` (`TC-D112`) reserves one number. Each call:

- parses the whole design tree (`run_next_id` in `cli.py` calls `build`) only to find the highest number defined for the
  series;
- reads the reservations of the series with one `git ls-remote`;
- makes one reservation commit and pushes it (`ids.next_id`).

The tree build and the two network round trips are the same for every number, so a change that records many decisions
and items pays them again for each one, about 1.7 seconds per call here. Accepting a large change is the case where an
agent needs many numbers at once, and it must not number by hand (`TC-D116`).

## What is wanted

1. One call reserves several numbers of one series: `next-id <series> --count N`, printing the N ids, one per line, in
   increasing order.
2. One call takes several series, each with an optional count (for example `next-id TC-D:3 TC-I:5 P-C`), and prints the
   ids in the order asked, so an agent can number a whole change in one call. The exact spelling of the argument is for
   the decision.
3. The tree is built once and each remote is read once per call, and the reservations are pushed together where git
   allows it (one `push` with several refspecs), not one process per number.
4. The guarantees of `TC-D112` and `TC-D116` hold for every number: each is reserved through its own ref before it is
   printed, a refused number is skipped and the next tried, and when the call fails (exit 1 or 2) it prints no id. The
   plain `next-id <series>` prints one id as it does now.
5. The served guide, the stub and the conventions text (`implement.md`, `implement-worktrees.md`, `decisions.md`,
   `conventions.md`) tell an agent to take all the numbers of a change in one call.

## What changes in the design

- `TC-D112` (the `next-id` command, one number per call) is modified, or superseded if the new rule changes most of it.
- `TC-D116` (an id that `next-id` did not reserve) is read for the effect of the new form on its message and hint, which
  name `dq-design next-id <series>`.
- The tests of `next-id`, the CLI help line, the served guide text and `CHANGELOG.md` (the interface grows) follow.

## Questions to settle when accepted

1. *(done; by TC-D126)* The user decided, 2026-12-28, that the call prints the ids it reserved and exits 1. What happens when some of the reservations of one call fail after others were made: are the made ones kept (a gap is
   already expected, `TC-D112`), and does the call print nothing and exit 1, or print the ids it did reserve?
2. *(done; by TC-D126)* The user decided, 2026-12-28, on a limit of 100 numbers per call. Is there an upper limit on the count of one call, and on the numbers of all the series of one call?
3. *(done; by TC-D126)* The user decided, 2026-12-28, on `SERIES:COUNT` arguments. Is the multi-series spelling `SERIES:COUNT` arguments, or repeated `--count` after each series, or a count only for
   one series with the several-series form left to a second call?
