# Configuration: implementation

*Subsystem `MC` (configuration). Design: `design.md`. Implementation item IDs are `MC-I<n>`.*

*Status:* done  (as of 2026-12-20)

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
- *Implementation Item Dependencies:*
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
- *Implementation Item Dependencies:* `MC-I1`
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
- *Implementation Item Dependencies:* `MC-I1`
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
- *Implementation Item Dependencies:* `MC-I3`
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
- *Implementation Item Dependencies:* `MC-I3`
- *Evidence:* `src/dq_design/config.py` (`load_text`, `_error`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_mc_d8_*`) passes

### MC-I6 The `[status] git_age` setting

Summary: MC-I6 Status: done Blocked By: Desc: `dq-design.toml` accepts `[status] git_age` (boolean, default `true`), validates it and lists it in `--show-config`.

- *Covers:* `MC-D11`
- *Deliverables:*
  - Code: `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`mc_d11_*`: the default is `true`, a non-boolean stops the run, `--show-config` lists it)
  - Manual: `docs/conventions.md`
  - Docs: none here: the one `CHANGELOG.md` entry for `P-C84` is written with its last item, `OV-I40`
- *Done when:*
  - the default is `true` and a value that is not a boolean stops the run with exit 2
  - `--show-config` lists the key; `docs/conventions.md` (and its copy under `src/dq_design/skill/references/`) describe it
  - unit tests pass
- *Implementation Item Dependencies:* `MC-I1`
- *Evidence:* `src/dq_design/config.py` (`DEFAULTS["status"]`, `status_git_age`), `docs/conventions.md`; `tests/test_checks.py` (`test_mc_d11_*`) passes

### MC-I7 Rename the question roles and counters

Summary: MC-I7 Status: done Blocked By: Desc: The question counters are `q_todo`, `q_done`, `q_deferred` and the new `q_superseded`, and the roles follow, in `config.py` and everywhere a counter is read; the spelling of the tags is not changed yet.

- *Covers:* `MC-D12`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (`STATUS_DEFAULTS` roles, `COUNTERS`), `src/dq_design/model/build.py` (`FIELDS`), `src/dq_design/model/docs.py`, `src/dq_design/model/ready.py`, `src/dq_design/timing.py`, `src/dq_design/output/` (the field names only; the labels and the JSON `"format"` are `OV-I41`)
  - Unit tests: `tests/test_checks.py` (`mc_d12_*`: the old words still read, `folded into` counts in `q_superseded`, `dropped` in `q_done`, a `todo-proposed` question in `q_todo`, `--show-config` lists the new names), and the tests that read `q_open` or `q_settled`
  - Manual: none: `docs/` does not name the counters
  - Docs: none here: `TC-I79` writes the one `CHANGELOG.md` entry of `P-C86`
- *Done when:*
  - the roles of a question are `todo`, `todo-proposed`, `deferred`, `done`, `superseded` and `dropped`, and the table of `config.py` maps the words that are read today to them (`folded into` to `superseded`)
  - `q_open` and `q_settled` are renamed `q_todo` and `q_done` wherever they are read, `q_superseded` is new, and the numbers in the overview, `ready` and the timing report are the same as before for a tree with no folded question
  - unit tests pass
- *Implementation Item Dependencies:* `MC-I1`
- *Evidence:* `src/dq_design/config.py` (`STATUS_DEFAULTS`, `COUNTERS`), `src/dq_design/model/build.py` (`FIELDS`), `src/dq_design/model/docs.py`, `src/dq_design/model/ready.py`, `src/dq_design/timing.py`, `src/dq_design/output/`; `tests/test_checks.py` (`QuestionRoleTests`, `test_mc_d12_*`) passes

### MC-I8 The project glyph of a notification

Summary: MC-I8 Status: done Blocked By: Desc: `[notify]` takes `glyph`, and a project without one gets a square picked by the SHA-256 of its name, validated and listed by `--show-config`.

- *Covers:* `MC-D13`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (`DEFAULTS["notify"]`, the validation of `glyph`, the default from the hash, `--show-config`)
  - Unit tests: `tests/test_checks.py` (`mc_d13_*`: a set glyph, an empty glyph, a glyph with whitespace or too long stops the run with exit 2, the default is the same on two runs and for two checkouts, `--show-config` says set or default; the variant fixture of `ConfigTests` sets it)
  - Manual: `docs/conventions.md` and its copy under `src/dq_design/skill/references/` (the `[notify]` table)
  - Docs: none here: `TC-I99` writes the one `CHANGELOG.md` entry of `P-C110`
- *Done when:*
  - the setting is read, validated and shown, and the default is stable
  - unit tests pass
- *Implementation Item Dependencies:* `MC-I1`
- *Evidence:* `src/dq_design/config.py` (`DEFAULTS["notify"]`, `_check_glyph`, `Config.notify_glyph`, `dump`), `src/dq_design/cli.py` (`--show-config` passes the root), `docs/conventions.md` and its copy under `src/dq_design/skill/references/`; `tests/test_checks.py` (`NotifyGlyphTests`, `test_mc_d13_*`, the variant fixture of `ConfigTests`) passes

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
| `MC-D11` | `MC-I6` | `mc_d11_*` |
| `MC-D12` | `MC-I7` | `mc_d12_*` |
| `MC-D13` | `MC-I8` | `mc_d13_*` |
