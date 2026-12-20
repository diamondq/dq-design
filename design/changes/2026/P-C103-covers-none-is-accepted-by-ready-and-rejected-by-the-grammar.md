# P-C103 `ready` still accepts `Covers: none`, which the grammar of an implementation item now rejects

Summary: P-C103 Status: done Scope: MI Desc: `_refine_reasons` in `ready` treats `Covers: none` as a deliberate empty list, but `MI-D44` rejects `none` in an ids list and an empty `Covers:` means "no Covers: line", so an item that covers nothing can only be ready to refine; say whether it may be started.

- *Created:* 2026-12-17
- *Spawned:* MI-D47, MI-I27
- *Outcome:* Done on 2026-12-20 through MI-D47 and MI-I27. `Covers: none (<reason>)` is read by the grammar and makes an item `ready to start`; a bare `none`, `nothing` and an empty parenthetical stay `item-malformed`, and `migrate tags` lists a bare `none` in `Covers` instead of rewriting it. The references, the guide and `CHANGELOG.md` say so.

Observed by the implementer of `MI-I24` (`P-C93`) on 2026-12-17 and kept by the user. This change is the record only: no
decision is written and nothing is implemented.

`_refine_reasons` in `src/dq_design/model/ready.py` (`MI-D17`, `CX-D11`) lets an item with `Covers: none` (or `none:
<reason>`) be ready to start, as an item that implements no decision on purpose. `MI-D44` (3) allows in `Covers` only
decision ids, each with an optional parenthetical, and `migrate tags` (`MI-I25`) rewrites `none` to an empty list. An
empty `Covers:` is read as "no Covers: line", so after the migration every item that covers nothing is ready to refine
and never ready to start. This repository had one such item (in the output overview file), which now has an empty
`Covers:`.

## Questions to settle when accepted

1. *(done; by MI-D47)* May an implementation item cover no decision and still be startable? If yes, how is it written under a closed grammar
   (an empty `Covers:` that is read as a deliberate choice, or a reason in a parenthetical)? If no, `_refine_reasons`
   drops its `none` case and an item needs a decision to cover. I recommend no: an item that implements no decision has
   nothing to be checked against, and a decision can be written for it.
