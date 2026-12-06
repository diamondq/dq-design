# Configuration: implementation

*Subsystem `MC` (configuration). Design: `design.md`. Implementation item IDs are `MC-I<n>`.*

*Status:* done  (as of 2026-12-06)

## Reading list

The decisions an implementer must read, in order, and nothing else: `MC-D1` to `MC-D6`.

## Seams

- *Needs:* nothing.
- *Offers:* `Config` and `configure(cfg)`: every other module builds its regexes, status tables and file names from it.

## Items

### MC-I1 The config file

Summary: MC-I1 Status: done Blocked By: Desc: dq-design.toml sets layout, ids, status words, output, source and checks, and bad settings stop the run with exit 2.

- *Covers:* `MC-D1`, `MC-D3`, `MC-D4`, `MC-D5`, `MC-D6`
- *Deliverables:*
  - Code: `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`ConfigTests`)
  - Manual: `none: the settings are listed by --show-config and in the docstring of config.py`
- *Done when:*
  - a variant project with non-default settings in every table checks clean with the same counts as the default fixture
- *Depends on items:* nothing
- *Evidence:* `src/dq_design/config.py`; `ConfigTests` passes; golden run identical (Phase B step 3)

### MC-I2 Generic defaults

Summary: MC-I2 Status: done Blocked By: Desc: The defaults carry no healthly policy; healthly states its own in its dq-design.toml.

- *Covers:* `MC-D2`
- *Deliverables:*
  - Code: `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`ConfigTests`)
  - Manual: `none: CHANGELOG.md says what a project must now set`
- *Done when:*
  - the broken healthly copy, run with healthly's settings in a config file, gives the same output as before
- *Depends on items:* `MC-I1`
- *Evidence:* `CHANGELOG.md` (0.2.0, "Upgrading from 0.1.0"); golden run identical (Phase B step 8)

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `MC-D1` | `MC-I1` | `ConfigTests` |
| `MC-D2` | `MC-I2` | `ConfigTests` |
| `MC-D3` | `MC-I1` | `ConfigTests` |
| `MC-D4` | `MC-I1` | `ConfigTests` |
| `MC-D5` | `MC-I1` | `ConfigTests` |
| `MC-D6` | `MC-I1` | `ConfigTests` |
