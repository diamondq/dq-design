# P-C101 An implementation item with an unreadable Summary line is read by `ready` as a ready `todo`

Summary: P-C101 Status: done Scope: MI Desc: `ready` takes the status of an implementation item as `it["status"] or "todo"`, so an item whose Summary line is malformed or missing (and so has no status) is listed as a ready `todo`; it should not be offered as work.

- *Created:* 2026-12-17
- *Spawned:* MI-D45, MI-I26
- *Outcome:* Done on 2026-12-20 through MI-D45 and MI-I26. `ready` no longer reads an item without a status as a `todo`: an item with an unreadable Summary line is in no list and `--next` never offers it, and `check` still reports it as `item-malformed`.

Observed by the implementer of `MI-I24` (`P-C93`) on 2026-12-17 and kept by the user. This change is the record only: no
decision is written and nothing is implemented.

`src/dq_design/model/ready.py` computes `status = it["status"] or "todo"` for each implementation item. Since `MI-D44`
(4) an item whose Summary line is malformed is not counted (`CX-D34` (4)): its heading stays registered and `check`
reports `item-malformed`. Such an item has no status, so `ready` defaults it to `todo` and, with no blockers, lists it as
ready to start or to refine, so that `ready --next` can hand a broken item to an agent. The default predates the closed
grammar, when an unreadable line was a warning only.

## Questions to settle when accepted

1. *(done; by MI-D45)* Should `ready` leave an item with an unreadable Summary line out of every list (the finding already tells the author),
   or list it under its own stage (such as `malformed`) so that it is visible? I recommend leaving it out of the ready
   lists and counting it nowhere, as `CX-D34` (4) says.
