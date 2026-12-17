# P-C95 `baseline update` still refuses a size above the snapshot, though TC-D86 says it no longer does

Summary: P-C95 Status: done Scope: TC Desc: `TC-D86` (2) says `baseline update` writes a larger size and prints a warning, but `_update_sizes` in `cli.py` still refuses with `check[size-grew]` unless `--allow-new` is passed, and `references/conventions.md` still describes the refusal.

- *Created:* 2026-12-17
- *Spawned:* `TC-I75`
- *Outcome:* `baseline update` now writes a size above the snapshot and prints a warning for each growth instead of
  refusing with `check[size-grew]`; the snapshot test runs only with `DQ_DESIGN_TOKEN_CHECK=1`; both `conventions.md`
  copies, the tests and `CHANGELOG.md` say so (`TC-D86`, `TC-I75`).

Seen by the implementer of `TC-I85` during the run of `P-C94`: after the two implement guides grew, `dq-design baseline
update` refused to raise the three sizes in `design/token-baseline.json` and asked for `--allow-new`, which an
implementer never passes. It edited the numbers by hand instead. The parent confirmed the cause in the code:

- `src/dq_design/cli.py` `_update_sizes` (about line 559): "like the findings baseline it only shrinks, so a size above
  the snapshot is refused without --allow-new", and it prints `check[size-grew]` and returns 1. This is the behaviour
  of `TC-D75`.
- `TC-D86` (2) (approved, modifies `TC-D75`): `baseline update` no longer refuses a size above the snapshot; it writes
  the new sizes, prints each growth as a warning, accepts `--allow-new` as a no-op for the sizes, and the
  `check[size-grew]` refusal goes.
- `src/dq_design/skill/references/conventions.md` (about line 681) still says a size above the snapshot is refused
  without `--allow-new`.

So the code and one reference still follow `TC-D75`, and `TC-D86` has not been fully implemented.

## Questions to settle when accepted

1. *(done; by TC-I75)* Is the code brought in line with `TC-D86` (the proposal: yes, the decision is approved), or does the user
   want `TC-D86` changed? If the code is fixed, `conventions.md` and any test that asserts the refusal change with it.
