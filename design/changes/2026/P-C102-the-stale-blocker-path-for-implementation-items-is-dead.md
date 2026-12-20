# P-C102 The stale-blocker path for implementation items in `ready` can no longer be reached

Summary: P-C102 Status: done Scope: MI Desc: `ready` still collects the finished blockers of an implementation item (`stale_blockers`), but since `MI-D44` a `Blocked By` on any status but `blocked` is malformed, so the path is dead for items and should be removed or given a purpose.

- *Created:* 2026-12-17
- *Spawned:* MI-D46
- *Outcome:* Done on 2026-12-20 through MI-D46, with no code change. The premise was wrong: only the `todo` case died with `MI-D44`, while a `blocked` item with some or all blockers finished still fills `stale_blockers` and `ready` still reads it (`status blocked with finished blockers`). The field stays for every kind.

Observed by the implementer of `MI-I24` (`P-C93`) on 2026-12-17 and kept by the user. This change is the record only: no
decision is written and nothing is implemented.

`src/dq_design/model/ready.py` builds `stale_blockers` (the blockers of an item that are already finished) for an
implementation item and reports them, as `CX-D28` and `MI-D17` describe for a `todo` item that still names a blocker.
`MI-D44` (1) makes `Blocked By` empty unless the status is `blocked`, so a `todo` with a `Blocked By` is malformed and
never reaches the path. A `blocked` item whose blockers are all finished is reported by `blocked-by-finished`, not as a
stale blocker. The fixture item of `tests/test_checks.py` named "ready with a stale finished blocker" had to become a
plain `todo` with the assertion `[]`. The field is still part of the JSON output for items, and the same field is live
for decisions, questions, research topics and changes (`MI-D35`).

## Questions to settle when accepted

1. *(done; by MI-D46)* Is `stale_blockers` removed for implementation items (and from their JSON), or kept as an always-empty field so that
   the JSON shape is the same for every kind? I recommend keeping the field for the other kinds and removing the item
   code that fills it, with a line in `CHANGELOG.md` if the JSON changes.
