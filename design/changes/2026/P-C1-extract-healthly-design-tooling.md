# P-C1 Extract healthly's design tooling

Summary: P-C1 Status: done Scope: project Desc: healthly's design scripts become a package of their own that healthly runs unchanged.

- *Created:* 2026-12-06
- *Spawned:* `TR-D10`, `TR-D11`, `TR-I1`, `TR-I2`, `TR-I3`, `TC-I1`, `MI-I1`, `CR-I1`, `OV-I1`
- *Outcome:* Release 0.1.0 is healthly's `build-overview.py`, `impl_checks.py` and `test_checks.py` with `--root`,
  package imports and `python -m dq_design`, and no other change (golden run identical). healthly dropped its copies and
  pins the tag.

Phase A of the original plan (`design/history/TODO.md`). The tooling had grown inside healthly's `docs/` folder; other
projects wanted the same design mechanism, in any language.

## Questions to settle when accepted

None.
