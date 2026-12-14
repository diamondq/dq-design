# Configuration: implementation

*Subsystem `MC` (configuration). Design: `design.md`. Implementation item IDs are `MC-I<n>`.*

*Status:* done  (as of 2026-12-13)

## Reading list

The decisions an implementer must read, in order, and nothing else: `MC-D1` to `MC-D8`, `MC-D10`.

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

### MC-I3 The projects table and the local settings file

Summary: MC-I3 Status: done Blocked By: Desc: dq-design.toml may list other projects in [projects], and dq-design.local.toml, ignored by git, is merged over it, with its values marked in --show-config and kept out of the generated files.

- *Covers:* `MC-D7`, `MC-D8`
- *Deliverables:*
  - Code: `src/dq_design/config.py`, `src/dq_design/cli.py` (`--show-config`)
  - Unit tests: `tests/test_checks.py` (`mc_d7_*`, `mc_d8_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `[projects.<name>]` with `path` and `url` is read and validated (a bad name, an unknown key, a non-string value and the project's own name exit 2)
  - `dq-design.local.toml` is merged as `MC-D8` (2) to (5) say, any table is accepted, a missing file changes nothing, and `--show-config` marks the values that came from it
  - the new finding kind `local-config-tracked` is in `config.py` and is reported when git tracks the file
  - a generated file is the same with and without a local file that sets `[projects]` paths
  - `CHANGELOG.md` and `docs/conventions.md` (and its copy under `src/dq_design/skill/references/`) describe both, and this repository checks clean
- *Depends on items:* `MC-I1`
- *Evidence:* `src/dq_design/config.py` (`[projects]`, `load_text`, `load`, `dump`), `src/dq_design/checks/cross.py` (`local-config-tracked`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`ProjectsConfigTests`, `test_mc_d7_*`, `test_mc_d8_*`) passes

### MC-I4 The [notify] settings

Summary: MC-I4 Status: done Blocked By: Desc: dq-design.toml accepts [notify] urls, --show-config masks them, and a URL in the committed file is a finding.

- *Covers:* `MC-D10`
- *Deliverables:*
  - Code: `src/dq_design/config.py`, `src/dq_design/checks/cross.py`
  - Unit tests: `tests/test_checks.py` (`mc_d10_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `[notify] urls` is read and validated, from either settings file, and `--show-config` masks every URL
  - `notify-url-committed` is in `config.py`, is reported for a URL in `dq-design.toml`, not for one in the local file, and its message and baseline subject hold no URL
  - `docs/conventions.md` (and its copy under `src/dq_design/skill/references/`) and `CHANGELOG.md` describe both, and this repository checks clean
- *Depends on items:* `MC-I3`
- *Evidence:* `src/dq_design/config.py` (`[notify]`, the mask in `dump`), `src/dq_design/checks/cross.py` (`notify-url-committed`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`NotifyConfigTests`, `test_mc_d10_*`) passes

### MC-I5 A bad value of the local file names that file

Summary: MC-I5 Status: done Blocked By: Desc: A value of dq-design.local.toml that is rejected after the two files are merged is reported as an error of the local file.

- *Covers:* `MC-D8`
- *Deliverables:*
  - Code: `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`mc_d8_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - an error that only the local file's values cause names `dq-design.local.toml`, and one that `dq-design.toml` has on its own still names `dq-design.toml`
  - `CHANGELOG.md` and `docs/conventions.md` (and its copy under `src/dq_design/skill/references/`) say so, and this repository checks clean
- *Depends on items:* `MC-I3`
- *Evidence:* `src/dq_design/config.py` (`load_text`, `_error`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_mc_d8_*`) passes

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `MC-D1` | `MC-I1` | `ConfigTests` |
| `MC-D2` | `MC-I2` | `ConfigTests` |
| `MC-D3` | `MC-I1` | `ConfigTests` |
| `MC-D4` | `MC-I1` | `ConfigTests` |
| `MC-D5` | `MC-I1` | `ConfigTests` |
| `MC-D6` | `MC-I1` | `ConfigTests` |
| `MC-D7` | `MC-I3` | `mc_d7_*` |
| `MC-D8` | `MC-I3`, `MC-I5` | `mc_d8_*` |
| `MC-D9` | `TC-I41` | `mc_d9_*` |
| `MC-D10` | `MC-I4` | `mc_d10_*` |
