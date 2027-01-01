## CX-D45

- **CX-D45** *(superseded; by CX-D59)* **Repeated cover is reported.** An implementation item that names a decision twice in its `Covers:` field is reported as
  `coverage-repeated` (`P-C120`). In `CX-D41` (2), `coverage-repeated` also reports an implementation item whose `Covers:` field names the same decision
  more than once, as `consolidate` leaves it when two decisions that one implementation item covered are replaced by one new decision
  (`Covers: TC-D115, TC-D115`). (1) *The finding.* The same kind, with the implementation item, the repeated decision and the line of
  the field, in any `implementation.md`; a decision named once, or in the `Covers:` fields of two different implementation items, is not
  reported, and `Covers: none (<reason>)` is not read as an id. (2) *The fix* in the message says to name the decision
  once in the field and to reread the implementation item's `Done when` and `Deliverables`, which may describe the old split. (3) *The
  kind* is not new, so `config.py` changes nothing; a project that has such an implementation item removes the repeat or baselines the
  finding, and `CHANGELOG.md` says that `coverage-repeated` now also reports it (`TR-D5`).
