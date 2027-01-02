# Command line: implementation

*Subsystem `TC` (command line). Design: `design.md`. Implementation item IDs are `TC-I<n>`.*

*Status:* done  (as of 2027-01-02)

## Seams

- *Needs:* everything below it.
- *Offers:* `dq-design` and `python -m dq_design`.

## Items

### TC-I1 Root and import seam

Summary: TC-I1 Status: done Blocked By: Desc: The tool runs on any repository given by --root, as a package, instead of from inside healthly's docs folder.

- *Covers:* `TC-D4`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/__main__.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `none: README.md`
- *Done when:*
  - the tests build a fixture repository and run `python -m dq_design --root <fixture>` on it
- *Implementation Item Dependencies:*
- *Evidence:* Phase A step 3; `tests/test_checks.py` passes

### TC-I2 Commands

Summary: TC-I2 Status: done Blocked By: Desc: build, check, baseline update and init, with every earlier option still working.

- *Covers:* `TC-D2`, `TC-D3`, `TC-D5`, `TC-D6`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (`main`)
  - Unit tests: `tests/test_checks.py`
  - Manual: `none: README.md`
- *Done when:*
  - `check` writes no file, `init` never overwrites, and a run without a command behaves as before
- *Implementation Item Dependencies:* `TC-I1`, `MC-I1`
- *Evidence:* released in 0.2.0; `tests/test_checks.py` passes

### TC-I3 Example change from init

Summary: TC-I3 Status: done Blocked By: Desc: init writes an open example change next to the example subsystem, and the tree still checks clean.

- *Covers:* `TC-D7`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (`init_project`)
  - Unit tests: `tests/test_checks.py`
  - Manual: `none: README.md`
- *Done when:*
  - `init` writes `design/changes/<year>/P-C1-example-change.md` with an open change, and `check --strict` on the new tree is clean
- *Implementation Item Dependencies:* `TC-I2`, `MI-I3`
- *Evidence:* `test_init_writes_a_tree_that_checks_clean_and_never_overwrites` passes

### TC-I4 CLI-served AI usage skill and discovery stub

Summary: TC-I4 Status: done Blocked By: Desc: Bundle the usage guide and docs references in the package and expose them through `dq-design skill` plus a discovery stub.

- *Covers:* `TC-D8`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/skill/__init__.py`, `src/dq_design/skill/guide.md`, `src/dq_design/skill/SKILL.md`, `src/dq_design/skill/references/`, `skills/dq-design/SKILL.md`, `pyproject.toml`
  - Unit tests: `tests/test_checks.py` (`tc_d8_*`)
  - Docs: `CLAUDE.md`, `README.md`
  - Manual: `none: README.md`
- *Done when:*
  - `dq-design skill`, `--references`, `--reference <name>`, `--full`, and `install-stub` work from an installed package, prepend effective `dq-design.toml` settings when in a repo, and pass unit tests
- *Implementation Item Dependencies:* `TC-I2`
- *Evidence:* `tests/test_checks.py` (`test_tc_d8_*`, 65 passed, 139 subtests passed)

### TC-I5 CLI version output

Summary: TC-I5 Status: done Blocked By: Desc: Add -V/--version to the CLI and include the dq-design version in --show-config and skill output headers.

- *Covers:* `TC-D9`
- *Deliverables:*
  - Code: `src/dq_design/__init__.py`, `src/dq_design/cli.py`, `src/dq_design/config.py`, `src/dq_design/skill/__init__.py`
  - Unit tests: `tests/test_checks.py` (`tc_d9_*`)
  - Manual: `none: README.md`
- *Done when:*
  - `-V` and `--version` print `dq-design <version>` and exit `0`, `--show-config` starts with `# dq-design <version>` and round-trips through TOML, and `skill` starts with the version header with or without a config file
- *Implementation Item Dependencies:* `TC-I2`, `TC-I4`
- *Evidence:* `tests/test_checks.py` (`test_tc_d9_cli_version_flag_show_config_and_skill_header` passes)

### TC-I6 Ready-work CLI command

Summary: TC-I6 Status: done Blocked By: Desc: Expose the read-only ready-work query on the CLI with mode, filter and output flags and versioned output.

- *Covers:* `TC-D10`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/skill/guide.md`
  - Unit tests: `tests/test_checks.py` (`tc_d10_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `dq-design ready` (with all mode, filter and output flags) runs read-only against `--root`, prints the versioned
    output from `OV-I21`, updates the bundled skill guide to prefer `dq-design ready` over raw `grep`, and passes unit
    tests
- *Implementation Item Dependencies:* `TC-I2`, `TC-I5`, `MI-I8`, `OV-I21`
- *Evidence:* `src/dq_design/cli.py`, `src/dq_design/skill/guide.md`, `tests/test_checks.py` (`test_tc_d10_*`), `docs/conventions.md`, `CHANGELOG.md` (Unreleased)

### TC-I7 Bundled migration reference

Summary: TC-I7 Status: done Blocked By: Desc: Add src/dq_design/skill/references/migrate.md and serve it via dq-design skill --reference migrate.md, updating the compact skill guide and discovery stub.

- *Covers:* `TC-D11`
- *Deliverables:*
  - Code: `src/dq_design/skill/__init__.py`, `src/dq_design/skill/guide.md`, `src/dq_design/skill/SKILL.md`, `src/dq_design/skill/references/migrate.md`, `skills/dq-design/SKILL.md`
  - Unit tests: `tests/test_checks.py` (`tc_d11_*`)
  - Manual: `none: served via dq-design skill --reference migrate.md`
- *Done when:*
  - `src/dq_design/skill/references/migrate.md` covers the five-step adoption workflow and six conversion gotchas,
    `dq-design skill --references`, `--reference migrate.md`, and `--full` serve it, `guide.md` and `SKILL.md`
    advertise it, and unit tests pass (with the reference-sync test scoped to references that have a `docs/` manual
    counterpart)
- *Implementation Item Dependencies:* `TC-I4`
- *Evidence:* `tests/test_checks.py` (`test_tc_d11_bundled_migration_reference` and all 7 `SkillTests` pass)

### TC-I8 Bundle companion skills and install all stubs

Summary: TC-I8 Status: done Blocked By: Desc: Bundle companion skills (starting with dq-design-orca) in the package and install all bundled skill stubs via skill install-stub.

- *Covers:* `TC-D40`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/skill/__init__.py`, `src/dq_design/skill/` (the companion skill's files are removed by `TC-I33`)
  - Unit tests: `tests/test_checks.py` (`tc_d40_*`)
  - Manual: `none: README.md`
- *Done when:*
  - `dq-design skill install-stub --target <dir>` installs both `dq-design/SKILL.md` and `dq-design-orca/SKILL.md` without overwriting existing files unless `--force` is given, package data matches the repo copies, and unit tests pass
- *Implementation Item Dependencies:* `TC-I4`
- *Evidence:* `src/dq_design/skill/__init__.py`, `src/dq_design/cli.py`, `pyproject.toml`; the companion skill's files and its test are removed by `TC-I33`

### TC-I9 Skill stub version stamping and staleness check

Summary: TC-I9 Status: done Blocked By: Desc: Stamp installed skill stubs with a version marker and report when installed repo stubs are out of date.

- *Covers:* `TC-D13`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/skill/__init__.py`, `src/dq_design/skill/`
  - Unit tests: `tests/test_checks.py` (`tc_d13_*`)
  - Manual: `none: README.md`
- *Done when:*
  - Installed skill stubs carry a version marker, running `dq-design` against a repo with a missing or out-of-date stub prints an update message naming `dq-design skill install-stub --force`, up-to-date or absent stubs stay silent, and unit tests pass
- *Implementation Item Dependencies:* `TC-I4`, `TC-I5`, `TC-I8`
- *Evidence:* `src/dq_design/skill/__init__.py` (`stub_version_marker`, `parse_stub_version`, `stamp_stub`, `find_stale_stubs`, `format_stale_stub_warnings`), `src/dq_design/cli.py` (`_warn_stale_stubs`), stamped stubs under `src/dq_design/skill/`, `skills/`, and `.agents/skills/`; `tests/test_checks.py` (`test_tc_d13_skill_stub_version_stamping_and_staleness_check`) passes

### TC-I10 Resilient git calls and failure diagnostics

Summary: TC-I10 Status: done Blocked By: Desc: Isolate read-only git calls from global/system config and surface git stderr diagnostics in git helpers and default_root.

- *Covers:* `TC-D14`
- *Deliverables:*
  - Code: `src/dq_design/git.py`
  - Unit tests: `tests/test_checks.py` (`tc_d14_*`)
  - Manual: `none: internal git helper and CLI error diagnostic`
- *Done when:*
  - read-only git helpers isolate from unreadable global/system git config, capture git `stderr` on failure, `default_root()` surfaces git `stderr` when `rev-parse` fails, and unit tests pass
- *Implementation Item Dependencies:* `TC-I1`
- *Evidence:* `src/dq_design/git.py` (`_run_git_raw`, `run_git_result`, `run_git`, `default_root`, `extract_tree`); `tests/test_checks.py` (`test_tc_d14_git_retries_isolated_on_bad_global_config_and_surfaces_stderr`) passes

### TC-I11 Config-file root discovery fallback

Summary: TC-I11 Status: done Blocked By: Desc: Resolve default --root by walking up from cwd for dq-design.toml so commands work even when git is unavailable or blocked.

- *Covers:* `TC-D15`
- *Deliverables:*
  - Code: `src/dq_design/git.py`, `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`tc_d15_*`)
  - Manual: `none: README.md`
- *Done when:*
  - `default_root()` and `skill` resolve `--root` by walking up for `dq-design.toml` in the order settled by `TC-Q4`, work in a directory without git when `dq-design.toml` is present in cwd or an ancestor, and pass unit tests
- *Implementation Item Dependencies:* `TC-I1`, `TC-I10`
- *Evidence:* `src/dq_design/git.py` (`find_config_root`, `default_root`), `src/dq_design/cli.py` (`run_skill`); `tests/test_checks.py` (`test_tc_d15_default_root_and_skill_fall_back_to_config_walkup`) passes

### TC-I12 Combined default ready, --ready filter, and --ai CLI flag

Summary: TC-I12 Status: done Blocked By: Desc: Make `dq-design ready` default to the combined view, add explicit `--ready` and `--ai` flags, and update the bundled skill guide.

- *Covers:* `TC-D16`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/skill/guide.md`
  - Unit tests: `tests/test_checks.py` (`tc_d16_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `dq-design ready` with no mode flag runs the combined view, `--ready` selects ready-only items (mutually exclusive with other mode flags), `--ai` passes through to text and JSON renderers, `guide.md` documents the updated flags, and unit tests pass
- *Implementation Item Dependencies:* `TC-I6`, `OV-I22`
- *Evidence:* `src/dq_design/cli.py`, `src/dq_design/skill/guide.md`, `tests/test_checks.py` (`test_tc_d16_ready_combined_default_explicit_ready_and_ai_flag`), `docs/conventions.md`

### TC-I13 Compact SKILL.md stub with static CLI injection and next-work triggers

Summary: TC-I13 Status: done Blocked By: Desc: Update SKILL.md with "what's next" triggers and a quick read-only query hint, and inject a static DQ_DESIGN command in `skill install-stub`.

- *Covers:* `TC-D17`
- *Deliverables:*
  - Code: `src/dq_design/skill/SKILL.md`, `src/dq_design/skill/__init__.py`, `src/dq_design/cli.py`, `skills/dq-design/SKILL.md`, `.agents/skills/dq-design/SKILL.md`
  - Unit tests: `tests/test_checks.py` (`tc_d17_*`)
  - Manual: `none: README.md`
- *Done when:*
  - `SKILL.md` frontmatter includes "what's next" trigger phrases, includes a brief "Quick read-only queries" section pointing to `ready --ai`, `skill install-stub` injects the appropriate static `DQ_DESIGN` command for self-repo vs consuming repo, `.agents/skills/dq-design/SKILL.md` is refreshed, and unit tests pass
- *Implementation Item Dependencies:* `TC-I4`, `TC-I12`
- *Evidence:* `src/dq_design/skill/SKILL.md`, `src/dq_design/skill/__init__.py` (`detect_cli_command`, `render_stub`, `install_stub`), `src/dq_design/cli.py`, `skills/dq-design/SKILL.md`, `.agents/skills/dq-design/SKILL.md`; `tests/test_checks.py` (`test_tc_d17_compact_skill_stub_triggers_and_static_cli_injection`) passes

### TC-I14 Stub triggers and Taking-on-a-change guide

Summary: TC-I14 Status: done Blocked By: Desc: Widen the stub's triggers to design ids, add the "Taking on a change" guide section, and regenerate this repository's stubs.

- *Covers:* `TC-D18`
- *Deliverables:*
  - Code: `src/dq_design/skill/SKILL.md`, `src/dq_design/skill/guide.md`, `src/dq_design/skill/__init__.py`, `skills/dq-design/SKILL.md`, `.agents/skills/dq-design/SKILL.md`, `.claude/skills/dq-design/SKILL.md`
  - Unit tests: `tests/test_checks.py` (`tc_d18_*`)
  - Manual: `none: README.md`
- *Done when:*
  - the stub description names change, decision, question, research and item ids and the verbs implement, accept and
    work on, its body says to run `DQ_DESIGN skill` and read all of it first, the guide has a "Taking on a change"
    section, this repository's installed stubs are regenerated with the new version stamp, and unit tests pass
- *Implementation Item Dependencies:* `TC-I13`
- *Evidence:* the widened `description` and the "run `DQ_DESIGN skill` and read all of it first" line in `src/dq_design/skill/SKILL.md`; the "Taking on a change" section in `src/dq_design/skill/guide.md`; `skills/dq-design/SKILL.md`, `.agents/skills/dq-design/SKILL.md` and `.claude/skills/dq-design/SKILL.md` regenerated with `skill install-stub --force` (the version stamp stays `0.3.3`, the package version); `tests/test_checks.py` (`test_tc_d18_stub_triggers_on_design_ids_and_guide_has_taking_on_a_change`) passes

### TC-I15 UTF-8 for all text input and output

Summary: TC-I15 Status: done Blocked By: Desc: Make `main()` write UTF-8 to stdout and stderr, keep every text file open in UTF-8, and so make the nine Windows test failures pass.

- *Covers:* `TC-D19`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`tc_d19_*`)
  - Manual: `none: internal output encoding`
- *Done when:*
  - `main()` reconfigures stdout and stderr to UTF-8, no `open` of a text file in `src/` or `tests/` lacks an explicit
    encoding, the nine tests named in `P-C31` pass on Windows, and unit tests pass
- *Implementation Item Dependencies:* `TC-I2`
- *Evidence:* `src/dq_design/cli.py` (`_use_utf8_output`, called first in `main`); `tests/test_checks.py` (`test_tc_d19_output_is_utf8_whatever_the_console_code_page`); `pytest -n auto` passes (96 passed), including the nine tests named in `P-C31`

### TC-I16 Install stubs for the agent tools that are installed

Summary: TC-I16 Status: done Blocked By: Desc: Detect Claude Code, Antigravity and OpenCode, install the stubs into `.claude/skills/` and `.agents/skills/` accordingly, add `--claude` and `--agents`, and keep this repository's `.claude/skills/` copy in sync.

- *Covers:* `TC-D20`
- *Deliverables:*
  - Code: `src/dq_design/skill/__init__.py`, `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`tc_d20_*`)
  - Manual: `none: README.md`
- *Done when:*
  - detection (command on `PATH` or per-user folder) picks the folders, `--claude` and `--agents` force their own folder, nothing detected installs nothing and prints a message naming both flags, `init` follows the same rules, `--target` still works, a test keeps `.claude/skills/` in sync with the bundled stub, and unit tests pass
- *Implementation Item Dependencies:* `TC-I8`, `TC-I9`
- *Evidence:* `src/dq_design/skill/__init__.py` (`tool_targets`), `src/dq_design/cli.py` (`_tool_targets`, `add_tool_flags`, `init_project`); `tests/test_checks.py` (`test_tc_d20_*`) passes (104 passed)

### TC-I17 One table of AI agents: installed agents and the calling agent

Summary: TC-I17 Status: done Blocked By: Desc: Add `src/dq_design/agents.py` with one table of Claude Code, OpenCode, Antigravity and Pi, a function for the installed agents and one for the calling agent, switch `skill install-stub` and `init` to it, and show both in `--show-config`.

- *Covers:* `TC-D21`
- *Deliverables:*
  - Code: `src/dq_design/agents.py`, `src/dq_design/skill/__init__.py`, `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`tc_d21_*`)
  - Manual: `none: README.md`
- *Done when:*
  - each agent's command or per-user folder marks it installed (Antigravity as `agy` or `~/.gemini/antigravity-cli`, Pi as `pi` or `~/.pi`), the caller is found from the per-agent variable with exact names, then from `AI_AGENT` (raw value when unknown), and otherwise is not an agent, `ORCA_*` and `CLAUDE_CODE_PLUGIN_DIRS` never count, the environment is never printed, `install-stub` and `init` use the table, `--show-config` lists the installed agents and the caller, and unit tests pass
- *Implementation Item Dependencies:* `TC-I16`
- *Evidence:* `src/dq_design/agents.py` (`AGENTS`, `installed_agents`, `calling_agent`), `src/dq_design/skill/__init__.py` (`tool_targets`), `src/dq_design/cli.py` (`--show-config`, `_tool_targets`); `tests/test_checks.py` (`test_tc_d21_*`) passes (110 passed)

### TC-I18 Next-step line after a clean check

Summary: TC-I18 Status: done Blocked By: Desc: Print a `Next:` line after the output of a `check` run with no new findings, built from the `ready --next` ranking, and add a `next` key to the JSON the run writes.

- *Covers:* `TC-D22`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/model/build.py`
  - Unit tests: `tests/test_checks.py` (`tc_d22_*`)
  - Manual: `none: README.md`
- *Done when:*
  - a clean `check` and a clean `check --strict` print one `Next:` line for each of the states (item to implement, decision to settle, question to answer, change to close, nothing left, blocked on something outside), the line is also printed when only baselined findings remain, it is not printed when there are new findings or problems, no existing output line is removed, `--json` output carries a `next` key, the model is built once, and unit tests pass
- *Implementation Item Dependencies:* `TC-I6`
- *Evidence:* `src/dq_design/output/ready.py` (`next_step`), `src/dq_design/cli.py` (`main`), `src/dq_design/output/json.py` (`render_json`); `tests/test_checks.py` (`test_tc_d22_*`) passes (114 passed)

### TC-I19 Limit the Next line with check --target

Summary: TC-I19 Status: done Blocked By: Desc: Add `--target <id>` to `check` and the default command so the `Next:` line (and the JSON `next` key) looks only inside the target, and tell the skill guide to use `check --strict --target <change id>` while implementing a change.

- *Covers:* `TC-D23`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/output/ready.py`, `src/dq_design/skill/guide.md`
  - Unit tests: `tests/test_checks.py` (`tc_d23_*`)
  - Manual: `none: README.md`
- *Done when:*
  - `--target <id>` is accepted by `check` and the default command and scopes the query as `ready --target` does, an unknown id exits 2, the checks, findings, baseline, summary line and exit status are the same with and without it, the `Next:` line never names an item outside the target and reports a decision, question, review or closing waiting inside it, a target with nothing left says `Next: nothing left to implement in <id>.`, the JSON `next` key follows the target, the skill guide names `check --strict --target <change id>` for implementing a change, and unit tests pass
- *Implementation Item Dependencies:* `TC-I18`
- *Evidence:* `src/dq_design/cli.py` (`COMMAND_OPTIONS`, `add_option`, `main`), `src/dq_design/output/ready.py` (`next_step`), `src/dq_design/skill/guide.md`; `tests/test_checks.py` (`test_tc_d23_*`) passes (119 passed)

### TC-I20 build always writes Markdown, checks, and prints Next

Summary: TC-I20 Status: done Blocked By: Desc: Make `build` always write `STATUS.md` and the changes index, print the `Next:` line and take `--target`, deprecate `--markdown`, and change the skills, README, manuals and stale messages to `build --strict`.

- *Covers:* `TC-D60`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/migrate.md`, `src/dq_design/skill/references/conventions.md`, the companion skill (removed by `TC-I33`)
  - Unit tests: `tests/test_checks.py` (`tc_d60_*`)
  - Manual: `none: README.md`
- *Done when:*
  - `build` and the default command write the Markdown without `--markdown`, `--markdown` still works and prints a deprecation line on stderr, `build` prints the `Next:` line on a clean run and accepts `--target`, `check` still writes no page, the stale messages and every skill, guide, manual and the README say `build --strict`, `CHANGELOG.md` records it, and unit tests pass
- *Implementation Item Dependencies:* `TC-I19`
- *Evidence:* `src/dq_design/cli.py` (`COMMAND_OPTIONS`, `main`), `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/migrate.md`, `README.md`; `tests/test_checks.py` (`test_tc_d60_*`) passes (122 passed)

### TC-I21 Skill guide covers what projects restate

Summary: TC-I21 Status: done Blocked By: Desc: The guide and references say what the README is for, drop STATUS.md and the small-gap route, ask about committing the acceptance, and shorten the find-work list.

- *Covers:* `TC-D25`
- *Deliverables:*
  - Code: `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/migrate.md`, `src/dq_design/skill/references/conventions.md`
  - Unit tests: `tests/test_checks.py` (`tc_d25_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - the guide has the README sentence, no pointer to `STATUS.md`, the `history/` rule, the commit-ask step, the item 2 and item 4 wording of `TC-D25`; `migrate.md` recommends the old-id map and no longer points CLAUDE.md at `STATUS.md`; no bundled text repeats the small-gap route; `CHANGELOG.md` notes it; and unit tests pass
- *Implementation Item Dependencies:* `TC-I20`
- *Evidence:* `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/migrate.md`, `src/dq_design/skill/references/conventions.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d25_*`) passes

### TC-I22 init explains the README

Summary: TC-I22 Status: done Blocked By: Desc: init writes explanatory README text, and the same text is in examples/minimal and readme-format.md.

- *Covers:* `TC-D27`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (`INIT_README`), `examples/minimal/`, `src/dq_design/skill/references/readme-format.md`
  - Unit tests: `tests/test_checks.py` (`tc_d27_*`)
  - Manual: `docs/readme-format.md`
- *Done when:*
  - the README `init` writes has the text of `TC-D27` and checks clean; `examples/minimal/` and `readme-format.md` carry the same text and a test fails when they differ; `CHANGELOG.md` notes it; and unit tests pass
- *Implementation Item Dependencies:* `TC-I21`
- *Evidence:* `src/dq_design/cli.py` (`README_INTRO`, `README_LAYER_TEXT`, `INIT_README`), `examples/minimal/design/README.md`, `src/dq_design/skill/references/readme-format.md`, `docs/readme-format.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d27_*`) passes

### TC-I23 Agent instruction files: one real file and links

Summary: TC-I23 Status: done Blocked By: Desc: init writes the dq-design section once into the real instruction file and links CLAUDE.md, AGENTS.md and GEMINI.md to it, with a pointer-file fallback where symlinks fail.

- *Covers:* `TC-D27`, `TC-D28`
- *Deliverables:*
  - Code: `src/dq_design/agents.py` (`instructions` field, Gemini CLI entry), `src/dq_design/cli.py` (`init_project`), a new module for the link functions
  - Unit tests: `tests/test_checks.py` (`tc_d28_*`)
  - Manual: `none: README.md`
- *Done when:*
  - every case of `TC-D28` (2) to (6) has a test, including the simulated link failures and a git-checked-out link file; real-symlink tests skip when the platform refuses; running `init` twice changes nothing; `CHANGELOG.md` notes it; the suite passes on Windows and in WSL
- *Implementation Item Dependencies:* `TC-I22`
- *Evidence:* `src/dq_design/instructions.py`, `src/dq_design/agents.py` (`instructions` field, Gemini CLI entry), `src/dq_design/cli.py` (`init_project`), `README.md`, `CHANGELOG.md`; `tests/test_checks.py` (`InstructionFileTests`, `test_tc_d28_*`) passes on Windows (137 passed) and in WSL (137 passed)

### TC-I24 init --hooks writes a git pre-commit hook

Summary: TC-I24 Status: done Blocked By: Desc: init --hooks writes .githooks/pre-commit, a POSIX sh script that runs check --strict when design files are staged, and prints the git config command without running it.

- *Covers:* `TC-D29`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (`init_project`, the `--hooks` flag), a new module that generates the script from the settings
  - Unit tests: `tests/test_checks.py` (`tc_d29_*`)
  - Manual: `docs/conventions.md`, `README.md`
- *Done when:*
  - every case of `TC-D29` (1) to (8) has a test, including the script run in a throwaway git repository under `sh`; the generated file has LF endings; running `init --hooks` twice changes nothing; the skill guide and `migrate.md` mention `init --hooks`; `CHANGELOG.md` notes it; the suite passes on Windows (Git Bash) and in WSL
- *Implementation Item Dependencies:* `TC-I23`, `CR-I3`
- *Evidence:* `src/dq_design/hooks.py`, `src/dq_design/cli.py` (`--hooks`), `README.md`, `CHANGELOG.md`; `tests/test_checks.py` (`HookTests`, `test_tc_d29_*`) passes

### TC-I25 init asks questions until every answer is given

Summary: TC-I25 Status: done Blocked By: Desc: init reads its answers from the command line, prints the questions still open from one question table and writes nothing while any is missing, with --json, --yes and exit code 2.

- *Covers:* `TC-D32`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (`init_project`, the answer options, `--yes`, `--json`), a new module holding the question table and the turn logic
  - Unit tests: `tests/test_checks.py` (`tc_d30_*`)
  - Manual: `README.md`, `docs/conventions.md`
- *Done when:*
  - every case of `TC-D32` (1) to (7) has a test, including a dependent question, a wrong value asked again, an existing `dq-design.toml` asking nothing, and a repeat run changing nothing; a test fails when the question table, `init --help` and the skill guide differ; the skill guide and `migrate.md` describe the loop; `CHANGELOG.md` notes it; and the suite passes on Windows and in WSL
- *Implementation Item Dependencies:* `TC-I24`
- *Evidence:* `src/dq_design/initq.py` (`QUESTIONS`, `read_turn`), `src/dq_design/cli.py` (`add_init_options`, `run_init`, `init_project`), `src/dq_design/instructions.py` (`create_as`), `README.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`InitQuestionTests`, `test_tc_d32_*`) passes on Windows (161 passed) and in WSL (161 passed)

### TC-I26 init writes only when an AI agent runs it

Summary: TC-I26 Status: done Blocked By: Desc: init refuses to write unless the caller is an AI agent or --force-human is given, and otherwise prints the full command line with --force-human.

- *Covers:* `TC-D31`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (`init_project`, `--force-human`)
  - Unit tests: `tests/test_checks.py` (`tc_d31_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - every case of `TC-D31` (1) to (4) has a test, with the detection of `TC-D21` replaced; the existing tests and the examples call `init` with `--yes --force-human`; the skill guide and `migrate.md` mention `--force-human`; `CHANGELOG.md` notes the change for `healthly` and other callers; and the suite passes on Windows and in WSL
- *Implementation Item Dependencies:* `TC-I25`, `TC-I17`
- *Evidence:* `src/dq_design/cli.py` (`run_init`, `--force-human`), `src/dq_design/initq.py` (`render_command`, `NOT_AN_AGENT`), `README.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`InitQuestionTests`, `test_tc_d31_*`) passes on Windows and in WSL

### TC-I27 init remembers its answers and asks only what is new

Summary: TC-I27 Status: done Blocked By: Desc: init stores every answer in an [init] section of dq-design.toml, reads the answers an initialised project has from the command line, its files and that section, and asks only the questions still without one.

- *Covers:* `TC-D32`
- *Deliverables:*
  - Code: `src/dq_design/initq.py` (`read_turn`, reading answers back from the files), `src/dq_design/cli.py` (`init_project`, `run_init`, writing the `[init]` section, `--yes`), `src/dq_design/config.py` (the `[init]` section)
  - Unit tests: `tests/test_checks.py` (`tc_d32_*`)
  - Manual: `docs/conventions.md`, `README.md`
- *Done when:*
  - every case of `TC-D32` (1) to (11) has a test, including a new question asked in an initialised project with every earlier answer kept, a stored answer overruled by the README, a changed command-line answer stored with one line saying so, an older project with no `[init]` section, `--yes` filling in only the new questions, and a repeat run changing nothing; the existing `tc_d30_*` tests are renamed or moved; the skill guide, `migrate.md` and `--show-config` describe the section; `CHANGELOG.md` notes it for `healthly` (`TR-D5`); and the suite passes on Windows and in WSL
- *Implementation Item Dependencies:* `TC-I25`, `TC-I26`
- *Evidence:* `src/dq_design/initq.py` (`found_answers`, `known_answers`, `read_turn`), `src/dq_design/cli.py` (`store_answers`, `init_project`, `run_init`), `src/dq_design/config.py` (`[init]`, `with_init_answers`), `README.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`InitQuestionTests`, `test_tc_d32_*`) passes on Windows (176 passed) and in WSL (176 passed)

### TC-I28 init leaves out the examples and the section a project already has

Summary: TC-I28 Status: done Blocked By: Desc: init writes the example change, the example design layer and the instruction section only when the project has no change, no design document and no dq-design section, and says so when it finds a hand-written section.

- *Covers:* `TC-D33`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (`init_project`), `src/dq_design/instructions.py` (the test for an existing section and the line printed)
  - Unit tests: `tests/test_checks.py` (`tc_d33_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - every case of `TC-D33` (1) to (6) has a test, including a project with changes, one with only a README row, one with only an `implementation.md`, one with none of them, a hand-written instruction file that names the skill, and a second run changing nothing; the skill guide and `migrate.md` say what `init` leaves out; `CHANGELOG.md` notes the change of a finding or output for `healthly` (`TR-D5`); and the suite passes on Windows and in WSL
- *Implementation Item Dependencies:* `TC-I25`
- *Evidence:* `src/dq_design/cli.py` (`init_project`, `INIT_README_BARE`), `src/dq_design/initq.py` (`existing_content`), `src/dq_design/instructions.py` (`NAMES_SKILL`, `sync`), `README.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`InitQuestionTests`, `test_tc_d33_*`) passes on Windows (184 passed) and in WSL (184 passed)

### TC-I29 init ignores the local settings file

Summary: TC-I29 Status: done Blocked By: Desc: init adds dq-design.local.toml to .gitignore unless git already ignores it.

- *Covers:* `TC-D34`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (`init_project`)
  - Unit tests: `tests/test_checks.py` (`tc_d34_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `init` in a project with no `.gitignore`, one without the line, and one that already ignores the file (by pattern too) gives a line, one added line, and no change, and a second run changes nothing
  - the skill guide and `CHANGELOG.md` mention it, and this repository checks clean
- *Implementation Item Dependencies:* `MC-I3`, `TC-I28`
- *Evidence:* `src/dq_design/cli.py` (`ignore_local_settings`), `src/dq_design/skill/guide.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d34_*`) passes

### TC-I30 One record for a design gap

Summary: TC-I30 Status: done Blocked By: Desc: The bundled guides tell an implementer to record a design gap as a proposed decision or an open question, never both.

- *Covers:* `TC-D35`
- *Deliverables:*
  - Code: `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/conventions.md`, the companion skill (removed by `TC-I33`)
  - Unit tests: `tests/test_checks.py` (`tc_d35_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - the three texts say which record to make and that it is never both; `CHANGELOG.md` notes it; and unit tests pass
- *Implementation Item Dependencies:* `TC-I21`
- *Evidence:* `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/conventions.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d35_*`)

### TC-I31 Serve the implement workflow from the skill command

Summary: TC-I31 Status: done Blocked By: Desc: `dq-design skill --implement` serves the workflow for implementing a change or a goal, and the guide and discovery stub point to it.

- *Covers:* `TC-D36`, `TC-D37`, `TC-D38`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/skill/__init__.py`, the workflow text under `src/dq_design/skill/`, `src/dq_design/skill/guide.md`, `src/dq_design/skill/SKILL.md` and the installed stub copies
  - Unit tests: `tests/test_checks.py` (`tc_d36_*`)
  - Manual: `none: served via dq-design skill --implement`
- *Done when:*
  - `dq-design skill --implement` prints the workflow from an installed package, with every step and rule of `TC-D37` and `TC-D38`; `skill --full` and `skill --references` do not include it; the guide's rule for implementing a change points to it and no longer describes its own steps; the stub says when to run it; `dq-design-orca` is unchanged; `CHANGELOG.md` notes it; and unit tests pass
- *Implementation Item Dependencies:* `TC-I4`, `TC-I13`, `TC-I19`, `TC-I30`
- *Evidence:* `src/dq_design/skill/implement.md`, `src/dq_design/skill/__init__.py` (`render_implement`), `src/dq_design/cli.py` (`--implement`), `src/dq_design/skill/guide.md`, `src/dq_design/skill/SKILL.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d36_skill_implement_serves_the_workflow`) passes (236 passed)

### TC-I32 Serve the worktree variant of the implement workflow

Summary: TC-I32 Status: done Blocked By: Desc: `dq-design skill --implement --worktrees` serves the worktree variant of the implement workflow, with the Orca instructions under Orca.

- *Covers:* `TC-D125`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/skill/__init__.py`, the workflow text under `src/dq_design/skill/`
  - Unit tests: `tests/test_checks.py` (`tc_d125_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `skill --implement --worktrees` prints the run with every step of `dq-design-orca` that `TC-D125` keeps and no rule
    that contradicts `TC-D37` or `TC-D38`, with the Orca instructions only under Orca, the tests do not depend on where
    they run, `CHANGELOG.md` notes it, and unit tests pass
- *Implementation Item Dependencies:* `TC-I31`
- *Evidence:* `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/worktrees-orca.md`, `src/dq_design/skill/worktrees-git.md`, `src/dq_design/skill/__init__.py` (`load_implement_worktrees`, `under_orca`), `src/dq_design/cli.py` (`--worktrees`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d125_*`, `test_tc_d125_*`, `test_tc_d125_*`, `test_tc_d125_*`, `test_tc_d125_*`)

### TC-I33 Remove the dq-design-orca skill

Summary: TC-I33 Status: done Blocked By: Desc: The companion skill and the companion-skill code are gone.

- *Covers:* `TC-D40`
- *Deliverables:*
  - Code: `src/dq_design/skill/`, the repository's copies of the skill, `README.md`, `RELEASE-INSTRUCTIONS.md`
  - Unit tests: `tests/test_checks.py` (`tc_d40_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - no package data, repository copy or current document installs or names `dq-design-orca` as a skill to use,
    `install-stub` installs only `dq-design`, `CHANGELOG.md` notes the removal and that an installed copy has to be
    deleted, and unit tests pass
  - `TC-D12` is tagged `superseded by TC-D40`, and what cites it is updated
- *Implementation Item Dependencies:* `TC-I32`
- *Evidence:* `src/dq_design/skill/__init__.py` (`SKILL_NAME`, `install_stub`), `src/dq_design/cli.py`, `pyproject.toml`, `README.md`, `RELEASE-INSTRUCTIONS.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d40_*`)

### TC-I34 Point the stub at the worktree variant

Summary: TC-I34 Status: done Blocked By: Desc: The `dq-design` stub always leads a request for worktrees to the worktree variant.

- *Covers:* `TC-D41`
- *Deliverables:*
  - Code: `src/dq_design/skill/SKILL.md` and the repository's copies of the stub
  - Unit tests: `tests/test_checks.py` (`tc_d41_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - an installed stub names the variant in its description and body, is the same under Orca and outside it,
    `CHANGELOG.md` notes it, and unit tests pass
- *Implementation Item Dependencies:* `TC-I32`
- *Evidence:* `src/dq_design/skill/SKILL.md`, `skills/dq-design/SKILL.md`, `.agents/skills/dq-design/SKILL.md`, `.claude/skills/dq-design/SKILL.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d41_*`) passes (245 passed)

### TC-I35 Report a leftover dq-design-orca skill

Summary: TC-I35 Status: done Blocked By: Desc: Each leftover copy of the removed skill is reported, and an AI is told to delete it with the user's approval.

- *Covers:* `TC-D42`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/skill/__init__.py`
  - Unit tests: `tests/test_checks.py` (`tc_d42_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - every case of `TC-D42` has a test, including a same-named skill without the version marker, which is not reported,
    `CHANGELOG.md` notes the report, and unit tests pass
- *Implementation Item Dependencies:* `TC-I33`
- *Evidence:* `src/dq_design/skill/__init__.py` (`find_leftover_skills`, `format_leftover_skill_warnings`), `src/dq_design/cli.py` (`_warn_leftover_skills`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d42_*`) passes (249 passed)

### TC-I36 The working rules say the same about a design gap

Summary: TC-I36 Status: done Blocked By: Desc: The working rules in the conventions manual record a design gap as a proposed decision or an open question, never both.

- *Covers:* `TC-D35`
- *Deliverables:*
  - Code: `src/dq_design/skill/references/conventions.md`
  - Unit tests: `tests/test_checks.py` (`tc_d35_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - rule 5 of the working rules in both copies of the manual agrees with `TC-D35`; `CHANGELOG.md` notes it; and unit tests pass
- *Implementation Item Dependencies:* `TC-I30`
- *Evidence:* `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d35_*`)

### TC-I37 The working rules name build --strict

Summary: TC-I37 Status: done Blocked By: Desc: The working rules in the conventions manual name `build --strict` as the command that regenerates and checks.

- *Covers:* `TC-D60`
- *Deliverables:*
  - Code: `src/dq_design/skill/references/conventions.md`
  - Unit tests: `tests/test_checks.py` (`tc_d60_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - rule 4 of the working rules in both copies of the manual names `build --strict`; `CHANGELOG.md` notes it; and unit tests pass
- *Implementation Item Dependencies:* `TC-I20`, `TC-I36`
- *Evidence:* `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d60_*`)

### TC-I38 State the steps and the commit rule once

Summary: TC-I38 Status: done Blocked By: Desc: The guide and the implement workflow state the steps for taking on a change once, and their commit rules do not seem to conflict.

- *Covers:* `TC-D47`
- *Deliverables:*
  - Code: `src/dq_design/skill/guide.md`, `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`
  - Unit tests: `tests/test_checks.py` (`tc_d47_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - step 4 of the guide applies only to accepting without implementing; section 1 of the workflow points to steps 1 to 3 of the guide; both variants say that a prompt that says to commit is a yes; `CHANGELOG.md` notes it; and unit tests pass
- *Implementation Item Dependencies:* `TC-I31`, `TC-I32`
- *Evidence:* `src/dq_design/skill/guide.md`, `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d47_*`)

### TC-I39 Renumber clashing records after a merge

Summary: TC-I39 Status: done Blocked By: Desc: The worktree workflow has the parent renumber records that two children numbered alike, without asking the user.

- *Covers:* `TC-D48`
- *Deliverables:*
  - Code: `src/dq_design/skill/implement-worktrees.md`
  - Unit tests: `tests/test_checks.py` (`tc_d48_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - the worktree variant, with and without Orca, says which record keeps its id, what is changed with the other and that the pairs are listed at the end, and no longer treats a clash as a design conflict; `CHANGELOG.md` notes it; and unit tests pass
- *Implementation Item Dependencies:* `TC-I32`
- *Evidence:* `src/dq_design/skill/implement-worktrees.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d48_*`)

### TC-I40 Tell the AI to review what cites a superseded decision

Summary: TC-I40 Status: done Blocked By: Desc: The guide says what to review when a decision is superseded and how an approved decision is revised.

- *Covers:* `TC-D49`
- *Deliverables:*
  - Code: `src/dq_design/skill/guide.md`
  - Unit tests: `tests/test_checks.py` (`tc_d49_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - the guide says to review the citing and depending decisions, when one is superseded rather than revised, and that the user approves a revision and what it cites; `CHANGELOG.md` notes it; and unit tests pass
- *Implementation Item Dependencies:* `CX-I17`
- *Evidence:* `src/dq_design/skill/guide.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d49_*`)

### TC-I41 Copy ignored files into a new worktree

Summary: TC-I41 Status: done Blocked By: Desc: worktree-setup copies the local settings and the listed git-ignored files from the main checkout, and a worktree child is told to run it first.

- *Covers:* `MC-D9`, `TC-D50`, `TC-D51`
- *Deliverables:*
  - Code: `src/dq_design/worktree.py`, `src/dq_design/cli.py`, `src/dq_design/config.py`, `src/dq_design/skill/implement-worktrees.md`
  - Unit tests: `tests/test_checks.py` (`mc_d9_*`, `tc_d50_*`, `tc_d51_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - in a new worktree the command copies the local file and the listed ignored files, keeps existing ones, reports skipped and unmatched entries and a broken relative project path; the worktree variant tells a child to run it first; `CHANGELOG.md` notes it; and unit tests pass
- *Implementation Item Dependencies:* `MC-I3`, `TC-I32`
- *Evidence:* `src/dq_design/worktree.py`, `src/dq_design/cli.py`, `src/dq_design/config.py`, `src/dq_design/skill/implement-worktrees.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`WorktreeSetupTests`, `test_tc_d51_*`)

### TC-I42 The notify command

Summary: TC-I42 Status: done Blocked By: Desc: dq-design notify sends a message through Apprise, now or after a delay that can be cancelled.

- *Covers:* `TR-D20`, `TC-D52`, `TC-D53`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/notify.py`, `pyproject.toml`
  - Unit tests: `tests/test_checks.py` (`tr_d20_*`, `tc_d52_*`, `tc_d53_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `notify` behaves as `TC-D52` and `TC-D53` say, with Apprise imported only when sending, and the extra `notify` is in `pyproject.toml`
  - `README.md` or the manual says how to install the extra, `CHANGELOG.md` notes it, and unit tests pass without Apprise installed
- *Implementation Item Dependencies:* `MC-I4`
- *Evidence:* `src/dq_design/notify.py`, `src/dq_design/cli.py`, `src/dq_design/config.py`, `pyproject.toml`, `README.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`NotifyTests`)

### TC-I43 Agent hooks written by init

Summary: TC-I43 Status: done Blocked By: Desc: init asks whether to write notification hooks for Claude Code, OpenCode and Antigravity, which start and cancel the delayed send.

- *Covers:* `TC-D54`, `TC-D55`
- *Deliverables:*
  - Code: `src/dq_design/agent_hooks.py`, `src/dq_design/agent_files/`, `src/dq_design/initq.py`, `src/dq_design/cli.py`, `src/dq_design/notify.py`, `pyproject.toml`
  - Unit tests: `tests/test_checks.py` (`tc_d54_*`, `tc_d55_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `init --agent-hooks` writes the files for the agents of `--install-for`, keeps what they hold, and a second run changes nothing
  - each hook event of `TC-D54` starts or cancels the delayed send, tested with the agent's own input
  - `CHANGELOG.md` notes it and unit tests pass
- *Implementation Item Dependencies:* `TC-I42`
- *Evidence:* `src/dq_design/agent_hooks.py`, `src/dq_design/agent_files/dq_design_hook.py`, `src/dq_design/agent_files/dq-design-notify.js`, `src/dq_design/initq.py`, `src/dq_design/cli.py`, `src/dq_design/notify.py`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`AgentHookInitTests`, `AgentHookTests`)

### TC-I44 The workflow notifies the user

Summary: TC-I44 Status: done Blocked By: Desc: The implement workflow names ids in questions, covers agents with no hook, and notifies when a run ends.

- *Covers:* `TC-D56`
- *Deliverables:*
  - Code: `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`
  - Unit tests: `tests/test_checks.py` (`tc_d56_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - both variants of the served workflow say what `TC-D56` says; `CHANGELOG.md` notes it; and unit tests pass
- *Implementation Item Dependencies:* `TC-I42`
- *Evidence:* `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d56_*`)

### TC-I45 Confirm the agent hooks in the running agents

Summary: TC-I45 Status: done Blocked By: Desc: Each written hook is run by its agent, and the hooks are corrected where the agent differs from its documentation.

- *Covers:* `TC-D54`, `TC-D55`, `TC-D57`
- *Deliverables:*
  - Code: `src/dq_design/agent_hooks.py`, `src/dq_design/agent_files/`
  - Unit tests: `tests/test_checks.py` (`tc_d54_*`, `tc_d55_*`, `tc_d57_*`), with the input the agents were observed to send
  - Manual: `docs/conventions.md`
  - Research: the observations, added to `research/TC-R2-agent-waiting-hooks.md`
- *Done when:*
  - Claude Code, OpenCode and Antigravity have each loaded the files `init` writes and run the hooks for a question and for the end of a turn, and Claude Code and OpenCode for a permission prompt, with a message received at a local test URL
  - an answer within the delay is seen to cancel the message, and the delayed send is seen to outlive its hook
  - Antigravity is seen to run the command in the folder of `hooks.json` on Windows, and `allow` to change nothing that is permitted
  - what each agent does on a refused permission and on an interrupt is recorded
  - what differed is corrected, `CHANGELOG.md` notes it, and unit tests pass
- *Implementation Item Dependencies:* `TC-I43`
- *Evidence:* `design/tool/cli/research/TC-R2-agent-waiting-hooks.md`, `src/dq_design/agent_hooks.py`, `src/dq_design/notify.py`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d57_*`, `test_tc_d54_claude_an_approved_tool_that_fails_cancels`)

### TC-I46 worktree-setup with a settings file on another drive

Summary: TC-I46 Status: done Blocked By: Desc: worktree-setup runs when --config names a settings file on another Windows drive than the project.

- *Covers:* `TC-D50`, `MC-D8`
- *Deliverables:*
  - Code: `src/dq_design/worktree.py`
  - Unit tests: `tests/test_checks.py` (`tc_d50_*`)
  - Manual: `none: nothing a user sets or runs changes`
- *Done when:*
  - `worktree-setup` with `--config` naming a file on another drive than the project finishes without an error and copies the listed ignored files
  - `CHANGELOG.md` notes it and unit tests pass
- *Implementation Item Dependencies:* `TC-I41`
- *Evidence:* `src/dq_design/worktree.py`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d50_mc_d8_a_config_file_on_another_drive_is_read_where_it_is`) passes, and `worktree-setup` ran with `--config` on a mapped drive `Q:`

### TC-I47 Suppress end-of-turn hooks while waiting for other agents

Summary: TC-I47 Status: done Blocked By: Desc: Add `notify --skip-end`, `worktree-setup --child`, and workflow instructions so end-of-turn hooks stay quiet while waiting for other agents.

- *Covers:* `TC-D58`
- *Deliverables:*
  - Code: `src/dq_design/notify.py`, `src/dq_design/agent_hooks.py`, `src/dq_design/worktree.py`, `src/dq_design/cli.py`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/worktrees-orca.md`
  - Unit tests: `tests/test_checks.py` (`tc_d58_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `dq-design notify --skip-end` suppresses the next end-of-turn hook for the project root across Claude Code, OpenCode and Antigravity, clears automatically, and leaves question and permission hooks active
  - `dq-design worktree-setup --child` mutes end-of-turn hooks in that worktree for its lifetime while leaving question and permission hooks active
  - the worktree implement workflow names `worktree-setup --child` and (under Orca) `notify --skip-end`
  - `docs/conventions.md` and `CHANGELOG.md` document the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I41`, `TC-I42`, `TC-I43`, `TC-I44`
- *Evidence:* `src/dq_design/notify.py`, `src/dq_design/agent_hooks.py`, `src/dq_design/worktree.py`, `src/dq_design/cli.py`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/worktrees-orca.md`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d58_*`)

### TC-I48 Default command is `ready`

Summary: TC-I48 Status: done Blocked By: Desc: Default omitting the subcommand to `ready`, accept shared and `ready` options at top level, and remove `build`-only top-level options.

- *Covers:* `TC-D59`, `TC-D60`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`tc_d59_*`, `tc_d60_*`)
  - Docs: `README.md`, `CLAUDE.md`, `GEMINI.md`, `RELEASE-INSTRUCTIONS.md`, `CHANGELOG.md`
  - Manual: `none: README.md and CLI help`
- *Done when:*
  - running `dq-design` (or `python -m dq_design`) without a subcommand runs `ready` (read-only) and writes no files
  - top-level parser accepts shared options (`-V`/`--version`, `--root`, `--config`, `--show-config`, `--stale-days`) and all `ready` options (including `--ready` and boolean `--json`) without naming `ready`
  - `build`-only options (`--strict`, `-o`/`--output`, `--markdown`, `--baseline`, `--update-baseline`, `--allow-new`, `--name`) are no longer accepted at top level; `build`, `check` and `baseline update` keep their own options
  - callers, docs, release instructions, tests and `CHANGELOG.md` are updated and unit tests pass
  - `TC-D1` is tagged `superseded by TC-D59`, `TC-D24` is tagged `superseded by TC-D60`, and what cites them is updated
- *Implementation Item Dependencies:* `TC-I2`, `TC-I6`, `TC-I20`
- *Evidence:* `src/dq_design/cli.py`, `.githooks/pre-commit`, `README.md`, `CLAUDE.md`, `RELEASE-INSTRUCTIONS.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d59_*`, `test_tc_d60_*`)

### TC-I49 Antigravity sandbox note for `notify` in `skill --implement`

Summary: TC-I49 Status: done Blocked By: Desc: Dynamically include the Antigravity command-sandbox note for `dq-design notify` in `skill --implement` (with and without `--worktrees`).

- *Covers:* `TC-D61`
- *Deliverables:*
  - Code: `src/dq_design/skill/__init__.py`
  - Unit tests: `tests/test_checks.py` (`tc_d61_*`)
  - Manual: `none: emitted dynamically in skill --implement output`
- *Done when:*
  - `dq-design skill --implement` and `dq-design skill --implement --worktrees` emit the Antigravity sandbox note in `## Reaching the user` when `calling_agent(environ) == "antigravity"`
  - non-Antigravity callers (and non-agent callers) receive the unchanged wording
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I17`, `TC-I31`, `TC-I32`, `TC-I44`
- *Evidence:* `src/dq_design/skill/__init__.py`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d61_antigravity_implement_notes_notify_sandbox`)

### TC-I50 Help shows the command first

Summary: TC-I50 Status: done Blocked By: Desc: Show the command first in `--help`, keep only the shared options in the top-level help, and hide the top-level `ready` options and `--stale-days` while still accepting them.

- *Covers:* `TC-D62`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`tc_d62_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `none: CLI help`
- *Done when:*
  - the top-level usage line reads `dq-design [shared options] <command> [options]` and the help names `ready` as the default command
  - the top-level help lists only `-h`, `-V`, `--root`, `--config` and `--show-config` as options
  - `dq-design --json --ready` and `dq-design --stale-days 3` still work
  - `dq-design ready --help`, `build --help`, `check --help` and `baseline --help` show `--stale-days`, and `ready --help` shows the `ready` options
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I48`
- *Evidence:* `src/dq_design/cli.py`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d62_top_level_help_shows_command_first_and_only_shared_options`)

### TC-I51 Implement guide: do not defer to changes

Summary: TC-I51 Status: done Blocked By: Desc: Reword the implement guides so gaps and covered decisions are not deferred to changes, changes are deduplicated, reported with a reason and tracked in `Known gaps`, and the parent tells the user at 3 changes; let the `Known gaps` check accept change ids.

- *Covers:* `TC-D63`
- *Deliverables:*
  - Code: `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/checks/cross.py`
  - Unit tests: `tests/test_checks.py` (`tc_d63_*`)
  - Docs: `CHANGELOG.md`, `src/dq_design/skill/references/conventions.md`
  - Manual: `none: skill text and a check`
- *Done when:*
  - both implement guides carry the wording of `TC-D63` (1) to (7), and both subagent and child task lists name the duplicate search, the one-line reason and the `Known gaps` entry
  - a `Known gaps` bullet tracked by an existing change id raises no `gap-target-unknown`, and one tracked by a finished change raises `gap-target-finished`
  - `conventions.md` says a change id is a valid `[tracked:]` target
  - `CHANGELOG.md` notes the change (and that `gap-target-unknown` and `gap-target-finished` now cover changes) and unit tests pass
- *Implementation Item Dependencies:* `TC-I49`
- *Evidence:* `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/checks/cross.py`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d63_a_known_gap_can_be_tracked_by_a_change`, `test_tc_d63_implement_guides_say_how_to_record_changes`)

### TC-I52 Session identifiers and the layer store

Summary: TC-I52 Status: done Blocked By: Desc: Add the session identifier to the agent table, the folder of per-session state files with layers and tombstones, and the 7-day pruning that runs at the start of every call.

- *Covers:* `TC-D65`, `TC-D66`
- *Deliverables:*
  - Code: `src/dq_design/agents.py`, `src/dq_design/state.py`, `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`tc_d65_*`, `tc_d66_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `none: internal store, used through the state command`
- *Done when:*
  - Claude Code, OpenCode and Antigravity name their session variable, and `calling_agent` behaves as before
  - the store reads layers innermost first, writes only the innermost layer, writes a tombstone for a delete, and finds the layers for each agent as `TC-D66` (2) says, including the Antigravity root conversation id
  - files are written under `<docs>/state/` with a `.gitignore` holding `*`, named from the safe characters of the agent and session id
  - every `dq-design` call removes state files last written more than 7 days ago and a removal failure does not fail the call
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I17`
- *Evidence:* `src/dq_design/agents.py`, `src/dq_design/state.py`, `src/dq_design/cli.py` (`_prune_state`), `CHANGELOG.md`; `tests/test_checks.py` (`StateStoreTests`: `test_tc_d65_*`, `test_tc_d66_*`)

### TC-I53 The `state` command

Summary: TC-I53 Status: done Blocked By: Desc: Add `dq-design state <key> [<value>] [--delete] [--scope] [--parent-session]` with its exit codes, key and value rules and the no-session error.

- *Covers:* `TC-D64`, `TC-D66`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`tc_d64_*`)
  - Docs: `README.md`, `CHANGELOG.md`, `src/dq_design/skill/references/conventions.md`
  - Manual: `none: README.md and CLI help`
- *Done when:*
  - get, set, delete and delete-if-equal behave and exit as `TC-D64` (1) to (3) say
  - a key outside `[a-z0-9._-]+` and a value with a line break are refused, and a call with no session prints an error and exits 2
  - `--scope`, `DQ_DESIGN_SCOPE` and `--parent-session` select layers as `TC-D66` (2) says, and a subagent's set and delete do not change what its parent reads
  - `state` is listed in the top-level help with one line (`TC-D62`)
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I52`
- *Evidence:* `src/dq_design/cli.py` (`run_state`, `add_state_options`), `README.md`, `src/dq_design/skill/references/conventions.md` ("Session state"), `CHANGELOG.md`; `tests/test_checks.py` (`StateCommandTests`: `test_tc_d64_*`, `test_tc_d66_*`)

### TC-I54 Implement guide sets state and names the subagent instruction

Summary: TC-I54 Status: done Blocked By: Desc: Make `skill --implement` set `implement=loaded` and emit the per-agent subagent instruction for `state`, and nothing for the other agents.

- *Covers:* `TC-D64`, `TC-D66`
- *Deliverables:*
  - Code: `src/dq_design/skill/__init__.py`, `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`
  - Unit tests: `tests/test_checks.py` (`tc_d66_*`)
  - Docs: `CHANGELOG.md`, `src/dq_design/skill/references/conventions.md`
  - Manual: `none: emitted dynamically in skill --implement output`
- *Done when:*
  - `skill --implement` (with and without `--worktrees`) sets `implement=loaded` in the calling session, and does nothing when the caller has no session
  - the Claude Code output carries the `--scope` sentence of `TC-D66` (3), the OpenCode output carries it with `--parent-session`, and the Antigravity, unknown-agent and non-agent output carries neither
  - the guide text does not mention `DQ_DESIGN_SCOPE`, and the output of the other agents is not longer than before
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I53`, `TC-I51`
- *Evidence:* `src/dq_design/skill/__init__.py` (`subagent_state_instruction`, `render_implement`), `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/cli.py` (`_remember_implement_loaded`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`StateCommandTests`: `test_tc_d64_skill_implement_sets_implement_loaded_in_the_calling_session`, `test_tc_d66_implement_guide_names_the_subagent_instruction_for_the_calling_agent_only`)

### TC-I55 Implement guide runs the suite once per item

Summary: TC-I55 Status: done Blocked By: Desc: Reword `skill --implement` so the subagent runs the full suite once at the end and reports it, and the parent runs only `build --strict` unless the report names no result.

- *Covers:* `TC-D67`
- *Deliverables:*
  - Code: `src/dq_design/skill/implement.md`
  - Unit tests: `tests/test_checks.py` (`tc_d67_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `none: skill text`
- *Done when:*
  - the "Check" step and "What to tell the subagent" say what `TC-D67` (1) to (3) say
  - `implement-worktrees.md` is unchanged
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I54`
- *Evidence:* `src/dq_design/skill/implement.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d67_implement_guide_runs_the_suite_once_per_item`)

### TC-I56 Implement guide records what the AI works on

Summary: TC-I56 Status: done Blocked By: Desc: Add the shared section "Recording what you work on" to both implement guides, the parent's and the child's own rules, and the no-state sentence for Claude Code and OpenCode.

- *Covers:* `TC-D68`
- *Deliverables:*
  - Code: `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/__init__.py`
  - Unit tests: `tests/test_checks.py` (`tc_d68_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `none: skill text`
- *Done when:*
  - both guides carry the shared section with the three commands, the `--delete` clearing and the stop-and-report rule
  - `skill --implement` tells the parent to set the keys before handing an item over, and Claude Code and OpenCode get the sentence that the subagent sets none, while Antigravity, an unknown agent and a non-agent caller do not
  - `skill --implement --worktrees` tells the child to set and delete `implementing` itself, and its `--scope` sentence is unchanged
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I55`
- *Evidence:* `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/__init__.py` (`subagent_no_state_instruction`, `render_implement`), `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d68_implement_guides_record_what_the_ai_works_on`)

### TC-I57 ready tells a subagent from its parent, and the session records the worktree guide

Summary: TC-I57 Status: done Blocked By: Desc: ready takes --scope and --parent-session and reports whether the caller is a subagent; skill --implement --worktrees sets implement-worktrees=loaded and a plain run deletes it; the subagent sentence names ready.

- *Covers:* `TC-D69`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/state.py`, `src/dq_design/skill/__init__.py`
  - Unit tests: `tests/test_checks.py` (`tc_d69_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `docs/conventions.md`
- *Done when:*
  - `ready` and `ready --ai` accept `--scope` and `--parent-session`, and a helper says whether the caller is in a subagent (a scope layer, or more layers than the session's own)
  - `skill --implement --worktrees` sets `implement-worktrees=loaded` and a plain `skill --implement` deletes it, without ever failing the guide
  - the sentence telling the parent how a subagent names its layer says `dq-design state` and `dq-design ready` calls
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I56`
- *Evidence:* `src/dq_design/cli.py` (`_remember_implement_loaded`, the `--scope` and `--parent-session` options of
  `ready`), `src/dq_design/state.py` (`in_subagent`), `src/dq_design/skill/__init__.py`; `tests/test_checks.py`
  (`test_tc_d69_*`) passes

### TC-I58 Implement guide checks the calling agent's hooks

Summary: TC-I58 Status: done Blocked By: Desc: `agent_hooks.present(agent, root)` says whether a project has an agent's hooks, and the implement guide prints one hook line or the no-hook bullet from it instead of listing all three agents' files.

- *Covers:* `TC-D70`
- *Deliverables:*
  - Code: `src/dq_design/agent_hooks.py`, `src/dq_design/skill/implement.md`, `src/dq_design/skill/__init__.py`
  - Unit tests: `tests/test_checks.py` (`tc_d70_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `none: skill text`
- *Done when:*
  - one function in `agent_hooks.py` answers whether the hooks of Claude Code, OpenCode or Antigravity are present, sharing its checks with `init`'s merge functions, and `init` behaves as before
  - the plain and worktree guides print one hook line and no "With no hook" bullet when the caller's hooks are present, and the bullet and no hook line otherwise, including for Pi, Gemini, an unknown agent and a non-agent caller
  - tests cover each case, including a settings file that does not name the launcher, a missing launcher copy, an `.agents/hooks.json` without the entry, and an unreadable file
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I57`
- *Evidence:* `src/dq_design/agent_hooks.py` (`present`, `_names_launcher`, `_has_antigravity`), `src/dq_design/skill/implement.md`, `src/dq_design/skill/__init__.py` (`apply_hooks`, `render_implement`), `CHANGELOG.md`; `tests/test_checks.py` (`AgentHookPresentTests`: `test_tc_d70_*`)

### TC-I59 Size snapshot and measure --compare

Summary: TC-I59 Status: done Blocked By: Desc: `design/token-baseline.json` holds the size in bytes of each measured output on the test fixture, a test holds it so that it only shrinks, and `measure --compare` reports before and after per output and per scenario.

- *Covers:* `TC-D75`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/measure.py`, `design/token-baseline.json`
  - Unit tests: `tests/test_checks.py` (`tc_d75_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `docs/conventions.md`
- *Done when:*
  - the snapshot holds the size of each output of `TC-D75` on the test fixture, and `baseline update` rewrites it
  - a test fails when a size is above the snapshot and when it is below it, with a message to run `baseline update`
  - `measure --compare` prints before and after per output and per scenario, with the saving in bytes and tokens, and runs against a repository given by `--root` without writing a file
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/measure.py` (`collect`, `differences`, `growth`, `render_compare`), `src/dq_design/cli.py` (`run_measure`, `_update_sizes`), `design/token-baseline.json` (the first snapshot, 12 outputs; the size of each is the starting point for `TC-I60` to `TC-I62`), `docs/conventions.md`; `tests/test_checks.py` (`MeasureTests`: `test_tc_d75_*`). `CHANGELOG.md` has no entry yet: its rule gives one entry per change when the change is completed, so `P-C75` writes it when its last item is done.

### TC-I60 build prints what it wrote as one line

Summary: TC-I60 Status: done Blocked By: Desc: `build` prints one line for the files it wrote and lists them with `--verbose`.

- *Covers:* `TC-D72`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`tc_d72_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `docs/conventions.md`
- *Done when:*
  - a clean `build` prints the one line and the result lines, and `build --verbose` prints the list as before
  - the size of a clean `build --strict` on the fixture is in the snapshot, lower than before
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I59`
- *Evidence:* `src/dq_design/cli.py` (`write` with `say`, the `put` helper and the one-line print in the `build` path, the `--verbose` option), `src/dq_design/output/html.py` (`write_copies` returns the count and prints its line only with `say`), `docs/conventions.md` and its bundled copy; `tests/test_checks.py` (`BuildOutputTests`: `test_tc_d72_*`) passes. Snapshot diff of `design/token-baseline.json` (`baseline update`, no `--allow-new`): `build --strict` 563 to 227 bytes (336 saved, about 153 tokens); `skill --reference conventions.md` went from 64822 to 64807 bytes (the manual line was paid for by trimming other wording of that file), and the total went from 142752 to 142401 bytes. `CHANGELOG.md` has no entry yet: its rule gives one entry per change when the change is completed, so `P-C75` writes it when its last item is done.

### TC-I61 The guide has a core and references

Summary: TC-I61 Status: done Blocked By: Desc: `skill` prints a core, and the `init` options and the decision procedures move to the `init.md` and `decisions.md` references, each named in one line of the core.

- *Covers:* `TC-D73`
- *Deliverables:*
  - Code: `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/init.md`, `src/dq_design/skill/references/decisions.md`, `src/dq_design/skill/__init__.py`
  - Unit tests: `tests/test_checks.py` (`tc_d73_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `none: skill text`
- *Done when:*
  - the core keeps the starting point, what to run and the three rules that must never be broken, and one line for each reference saying when to load it
  - a test fails when a rule the core names is missing from its reference, or a listed fact in a reference differs from `conventions.md`
  - the size of `skill` on the fixture is in the snapshot, lower than before
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I59`
- *Evidence:* `src/dq_design/skill/guide.md` (the core: starting point, the reference list with when to load each, "Rules that must never be broken" with ids, only the user approves with the bypass rule and the one-sentence `init` rule, then "Implementing the design" and "Verification before committing"), `src/dq_design/skill/references/decisions.md` (the change record, superseding, modifying, settling and "Taking on a change", moved word for word) and `references/init.md` (the `init` options and settings and the two hook bullets, moved word for word), `src/dq_design/skill/__init__.py` (`REFERENCES`), the stub `src/dq_design/skill/SKILL.md` and the installed copies, `src/dq_design/skill/implement.md` (step 1 now says "in `decisions.md`"); `docs/conventions.md` and its bundled copy only trimmed (they describe no guide text); `tests/test_checks.py` (`SkillTests`: `test_tc_d73_*`; `test_tc_d25_*`, `test_tc_d47_*`, `test_tc_d49_*`, `test_tc_d18_*` and `test_tc_d8_*` now read the moved text from `decisions.md` or the new reference list) passes. Snapshot diff of `design/token-baseline.json` (`baseline update`, no `--allow-new`): `skill` 13196 to 7658 bytes (5538 saved, about 1910 tokens at 2.9 bytes a token); `skill --implement` 8122 to 8110; `skill --implement --worktrees` 13390 to 13395 (within the tolerance); `skill --reference conventions.md` 64807 to 64758; new `skill --reference decisions.md` 4107 and `skill --reference init.md` 2384 (loaded only when needed); total 142401 to 143298 because the two references are new outputs. `CHANGELOG.md` has no entry yet: its rule gives one entry per change when the change is completed, so `P-C75` writes it when its last item is done.

### TC-I62 Load one section of a reference

Summary: TC-I62 Status: done Blocked By: Desc: `skill --reference <name> --section <heading>` prints one section, and `--references` lists the headings.

- *Covers:* `TC-D74`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/skill/__init__.py`
  - Unit tests: `tests/test_checks.py` (`tc_d74_*`)
  - Docs: `CHANGELOG.md`
  - Manual: `docs/conventions.md`
- *Done when:*
  - a prefix that matches one heading prints that section with its subsections, and a prefix that matches none or several prints the headings and exits 2
  - `--reference <name>` without `--section` prints the whole file as before
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I59`
- *Evidence:* `src/dq_design/skill/__init__.py` (`reference_headings`, which skips fenced code, `format_headings`, `reference_section`), `src/dq_design/cli.py` (`run_skill`: `--section`, and `--references` now prints each name with its headings indented under it, so `measure` reads the names from the lines that are not indented), `src/dq_design/measure.py` (the new output `skill --reference conventions.md --section Changes`), `src/dq_design/skill/guide.md` (the `conventions.md` line names `--section`; wording trimmed elsewhere in the file), `docs/conventions.md` and its bundled copy (the option, in "The size of what an agent reads"; the measure text trimmed to pay for it); `tests/test_checks.py` (`test_tc_d74_*`, and `test_tc_d8_skill_references_and_full` for the indented headings) passes. Snapshot diff of `design/token-baseline.json` (`baseline update`, no `--allow-new`): `skill` 7658 to 7634 bytes; `skill --reference conventions.md` 64758 to 64753; new `skill --reference conventions.md --section Changes` 7042 (a section load costs 7042 bytes where the whole file costs 64753, 57711 saved on the call); total 143298 to 150311 bytes because the section load is a new output. `CHANGELOG.md` has the entry for `P-C75` under Unreleased.

### TC-I63 The show command

Summary: TC-I63 Status: done Blocked By: Desc: `dq-design show <id>...` prints each id's definition, follows `Covers` and superseded or modified decisions, and `ready --ai --next` hints at it.

- *Covers:* `TC-D77`
- *Deliverables:*
  - Code: `src/dq_design/cli.py`, `src/dq_design/model/`, `src/dq_design/output/`
  - Unit tests: `tests/test_checks.py` (`tc_d77_*`)
  - Docs: `CHANGELOG.md`, the guide (`src/dq_design/skill/guide.md`), the stub skill
  - Manual: `docs/conventions.md`
- *Done when:*
  - each id prints from its heading or tagged line to the start of the next sibling, under a header with kind, status, blockers, file and line; several ids print in one call, each once
  - an implementation item prints whole and its `Covers` decisions follow; a superseded or modified decision follows to its successor, with cycles cut; `--no-follow`, `--brief` and `--json` work
  - an unknown id errors with exit 1 while the others print; retired and history-only ids print with their status in the header
  - `ready --ai --next` ends with the hint and `ready --ai` does not; the guide, the stub skill and `docs/` name `show` instead of grep and sed
  - the size snapshot holds the new outputs, `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I59`
- *Evidence:* `src/dq_design/model/show.py` (new: `locate`, `show`, `brief`, `header`, `render_text`, `render_json`), `src/dq_design/cli.py` (`show` command, `run_show`), `src/dq_design/output/ready.py` (the hint on `ready --ai --next`), `src/dq_design/skill/guide.md` (step 1 names `show`), the stub `src/dq_design/skill/SKILL.md` and its installed copies, `docs/conventions.md` and its bundled copy (new "Reading one id (`show`)", paid for by trimming the `ready` text); `tests/test_checks.py` (`ShowTests`, `test_tc_d77_*`) passes. Snapshot diff of `design/token-baseline.json` (`baseline update --allow-new`, the growth accepted by the user): `ready --next --ai` 162 to 197 bytes (the hint); `skill` 7634 to 7616; `skill --reference conventions.md` 64753 to 64742. `CHANGELOG.md` has the entry for `P-C73` under Unreleased.

### TC-I64 The guides and skills point at ready --next --ai

Summary: TC-I64 Status: done Blocked By: Desc: every place that names `ready --ai` as the way to find work names `ready --next --ai` (with `--target <id>` for an assigned id), and the guide says when the full `ready --ai` is for.

- *Covers:* `TC-D78`
- *Deliverables:*
  - Code: `src/dq_design/instructions.py`, `src/dq_design/cli.py` (help texts)
  - Unit tests: `tests/test_checks.py` (`tc_d78_*`)
  - Docs: `CHANGELOG.md`, `src/dq_design/skill/` (the guide, `SKILL.md`, the implement guides, the references), `skills/dq-design/SKILL.md`, the installed stubs under `.agents/` and `.claude/`
  - Manual: `docs/conventions.md`
- *Done when:*
  - the guide, the stub quick-read section, the implement guides, the references, the instruction section that `init` writes, the help texts and `docs/` name `ready --next --ai` for what is next, and `ready --next --ai --target <id>` for a session with an assigned id
  - the guide says the full `ready --ai` is for an overview, what is blocked or waiting, or picking an open change
  - the size snapshot holds the new outputs, `CHANGELOG.md` notes the change (and that the stub refreshes with the release) and unit tests pass
- *Implementation Item Dependencies:* `OV-I34`
- *Evidence:* `src/dq_design/skill/guide.md` (the start sentence and item 4), `src/dq_design/skill/SKILL.md` and its three copies (`skills/`, `.claude/skills/`, `.agents/skills/`), `src/dq_design/instructions.py`, `src/dq_design/skill/implement.md` (the loop of step 3), `src/dq_design/skill/references/migrate.md`, `docs/conventions.md` and its bundled copy. Left as they were on purpose: `implement.md` step 1 and `implement-worktrees.md` step 3, which need the full view (what waits on the user, every ready item), and the manual's descriptions of the command. The `cli.py` help texts name no `ready --ai` advice. `tests/test_checks.py` (`test_tc_d25_guide_covers_what_projects_restate`, `test_tc_d41_*`, `test_tc_d78_*`) passes. Snapshot diff of `design/token-baseline.json` (`baseline update`, no `--allow-new`): `skill` 7616 to 7607 bytes; `skill --reference conventions.md` 64742 to 64722. `CHANGELOG.md` has the entry for `P-C74` under Unreleased.

### TC-I65 One renderer for the bundled text

Summary: TC-I65 Status: done Blocked By: Desc: every bundled Markdown file is filled in by one strict `{{kind.key}}` renderer that reads settings through one lookup module, and the old markers move onto it.

- *Covers:* `TC-D79`
- *Deliverables:*
  - Code: `src/dq_design/skill/render.py` (new: renderer and settings lookup), `src/dq_design/skill/__init__.py` (the markers, sentence constants and settings block move onto it), `src/dq_design/cli.py` (`--show-config` reads through the lookup)
  - Unit tests: `tests/test_checks.py` (`tc_d79_*`)
  - Docs: `CHANGELOG.md`, `src/dq_design/skill/` (the guide, the implement guides, the stub, the references use placeholders)
  - Manual: `docs/conventions.md`
- *Done when:*
  - one renderer with the `{{kind.key}}` syntax fills in every bundled text, and `shared`, `if-no-hooks`, `subagent-state`, `subagent-no-state`, `hooks-present` and `worktrees` are includes, conditionals or values of it
  - an unknown placeholder, or a `{{` left after rendering, is an error; `{{{{` writes a literal `{{`
  - the guide's settings block and `--show-config` read settings through the lookup module of the renderer
  - a test renders every bundled file, and a test renders them with the `build_variant` settings and fails if a default setting value survives in the text
  - the stubs stay neutral, the size snapshot is checked with `measure --compare`, `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I61`
- *Evidence:* `src/dq_design/skill/render.py` (`render`, `lookup`), `src/dq_design/skill/__init__.py` (`_values`, `render_implement`, `render_reference`, `render_guide`, `render_stub`, `format_project_settings`), `src/dq_design/cli.py` (`run_skill`, `--show-config`), the bundled guides, stub and references, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d79_every_bundled_text_renders_with_nothing_left_over`, `test_tc_d79_no_default_setting_survives_in_a_project_with_other_settings`, `test_tc_d79_the_renderer_is_strict`, `test_tc_d79_show_config_and_the_guide_read_the_same_lookup`)

### TC-I66 The guide lists the item types

Summary: TC-I66 Status: done Blocked By: Desc: the guide has an "Item types" list that says what each of the six types is, where it lives, its starting status and who may move it on.

- *Covers:* `TC-D80`
- *Deliverables:*
  - Code: `src/dq_design/skill/guide.md` (the "Item types" list; the "IDs are permanent" rule refers to it instead of repeating the id letters)
  - Unit tests: `tests/test_checks.py` (`tc_d80_*`)
  - Docs: `CHANGELOG.md`, `design/token-baseline.json` (snapshot update)
  - Manual: none: `docs/conventions.md` already defines each type, and the guide takes its text from there
- *Done when:*
  - the guide lists decision, question, research topic, implementation item, change and goal, one line each, with where it lives, its starting status and who may move it on
  - the definitions match `conventions.md` and `decisions.md`, and a test fails if the guide omits a type
  - the "IDs are permanent" rule no longer repeats the id letters
  - the size snapshot is checked with `measure --compare`, `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I65`
- *Evidence:* `src/dq_design/skill/guide.md` ("Item types" list; the folder lines of "Starting point" moved into it; the "IDs are permanent" rule points at it), `CHANGELOG.md`, `design/token-baseline.json`; `tests/test_checks.py` (`test_tc_d80_the_guide_lists_the_six_item_types`). The user approved the size increase on 2026-12-16: `skill` 7604 to 8484 bytes (about 304 tokens), raised with `baseline update --allow-new`; no other output changed.

### TC-I67 Remove the configurable words and ids

Summary: TC-I67 Status: done Blocked By: Desc: the id letters, status words and goal word are fixed constants, a project file that sets them stops the run, and the texts state them as plain text.

- *Covers:* `TC-D81`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (removed keys, constants), `src/dq_design/grammar.py` (no translation), the checks that compared translated words, `--show-config`, the guide's settings block
  - Unit tests: `tests/test_checks.py` (`tc_d81_*`; the `build_variant` fixture loses the non-default ids and status words)
  - Docs: `CHANGELOG.md`, `design/token-baseline.json` (snapshot update)
  - Manual: `docs/conventions.md` and `docs/model-files.md` lose the `[ids]` kind letters, `[status.<kind>]` and `[goals] word` (and their `covers` comments name `TC-D81`)
- *Done when:*
  - a project file that sets a removed key stops the run with exit 2
  - `Grammar` has no word translation and the checks compare the fixed words
  - the guide, the references, the manual and `--show-config` no longer mention the removed settings
  - the approved decisions named in `TC-D81` (6) are superseded or modified with the user's approval
  - the size snapshot is checked with `measure --compare`, `CHANGELOG.md` notes the removal and unit tests pass
- *Implementation Item Dependencies:* `TC-I66`
- *Evidence:* `src/dq_design/config.py` (`LETTERS`, `GOAL_WORD`, the removed keys), `src/dq_design/grammar.py` (no translation), `src/dq_design/model/docs.py`, `src/dq_design/model/impl.py`, `src/dq_design/skill/__init__.py`, `src/dq_design/cli.py`, `docs/conventions.md`, `docs/model-files.md`, the bundled references, `CHANGELOG.md`; `tests/test_checks.py` (`test_a_bad_config_is_refused_with_a_message`, `test_mi_d21_goal_summary_line_and_tc_d81_the_goal_word_and_letter_are_fixed`, `test_the_defaults_are_the_agreed_ones`). The approved decisions are modified by `TC-D83`. `measure --compare`: `skill --reference conventions.md` 65661 to 65400 bytes, `model-files.md` 23107 to 22946.

### TC-I68 Show follows a decision to what it modifies

Summary: TC-I68 Status: done Blocked By: Desc: `show` prints the decisions a decision modifies after it, following every chain to its end, and the docs say so.

- *Covers:* `TC-D82`
- *Deliverables:*
  - Code: `src/dq_design/` (the `show` command: the backward step over `modifies`, in both directions, with cycles cut)
  - Unit tests: `tests/test_checks.py` (`tc_d82_*`)
  - Docs: `src/dq_design/skill/references/conventions.md` ("Reading one id (`show`)"), `CHANGELOG.md`, `design/token-baseline.json`
  - Manual: `docs/conventions.md` ("Reading one id (`show`)"; its `covers` comment names `TC-I68`)
- *Done when:*
  - a decision with `modifies` ids prints each base in full after it, headed `modified by <id>`, and an implementation item prints item, decision, bases
  - a chain of any length is followed to its end, each id prints once and a cycle stops
  - `--no-follow` prints none of them, `--brief` prints the bases briefly and `--json` carries them with the new `why`
  - plain citations in the text are not followed and `ready --ai --next` keeps its hint
  - `measure` was run on the "implement one item" scenario of `P-C75` and `CHANGELOG.md` notes the change
  - `TC-D77` carries `modified by TC-D82` once the user approved `TC-D82`, and unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/model/show.py` (`_successors`: the step back over `modifies`), `src/dq_design/skill/references/conventions.md` and `docs/conventions.md` ("Reading one id (`show`)"), `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d82_a_decision_prints_the_decisions_it_modifies_after_it_to_the_end_of_the_chain`, `test_tc_d82_an_item_prints_item_then_decision_then_bases`, `test_tc_d82_a_cycle_of_modifications_stops_where_it_comes_back`, `test_tc_d82_no_follow_prints_none_of_the_bases_and_brief_prints_them_briefly`, `test_tc_d82_json_carries_the_bases_with_the_new_why`, `test_tc_d82_a_plain_citation_in_the_text_is_not_followed`). `measure --compare`: `skill --reference conventions.md` 65298 to 65653 bytes; the "implement one item" scenario is unchanged (17801).

### TC-I69 Check how git treats a claim ref

Summary: TC-I69 Status: done Blocked By: Desc: three facts `TC-D84` rests on are checked in unit tests on a throwaway bare repository, once by hand on the project's remote, and the answers are written down.

- *Covers:* `TC-D84`
- *Deliverables:*
  - Unit tests: `tests/test_checks.py` (`tc_d84_*`: a second unrelated commit pushed to an existing claim ref on a bare repository is refused, a push that names the commit it saw replaces it, and `git commit-tree` with signing off makes the commit with no prompt). The tests use only a bare repository in a temporary folder as the remote and never push to this project's remote, so they leave no ref or commit in the project's git
  - Docs: the findings go in the evidence of this item, and in `TC-D84` if any of them is false. The check on the project's remote is one probe run by hand, not a test: it uses a throwaway namespace (`refs/dq-design/claims-probe/<random>`, never a real item id), deletes its refs straight after, and its result is written in the evidence
  - Manual: none: it records facts for `TC-I70` and changes no behaviour
- *Done when:*
  - the push of a second unrelated commit to an existing `refs/dq-design/claims/<id>` is refused without force, and a renewal with `--force-with-lease` replaces it, in the unit tests on a bare repository
  - the same two pushes were tried once by hand on the remote this project uses, with a throwaway probe namespace, the probe refs are deleted, and `git ls-remote` on that remote lists none of them
  - `git commit-tree` makes the claim commit with `commit.gpgsign` set and asks for no passphrase
  - the time `git ls-remote` takes on the remote is noted during the probe, and a short timeout is chosen for `ready`
  - no test pushes to this project's remote: the `tc_d84_*` tests refuse to run a push whose remote is outside the temporary folder
  - a fact that turns out false is put to the user as a change to `TC-D84`, not worked around
- *Implementation Item Dependencies:*
- *Evidence:* `tests/test_checks.py` (`ClaimRefGitFactTests`: `test_tc_d84_a_second_unrelated_commit_pushed_to_an_existing_claim_ref_is_refused`, `test_tc_d84_a_push_that_names_the_commit_it_saw_replaces_it_and_a_stale_name_does_not`, `test_tc_d84_release_deletes_the_ref_and_ls_remote_then_lists_none`, `test_tc_d84_commit_tree_with_signing_set_makes_an_unsigned_commit_and_asks_nothing`, `test_tc_d84_the_guard_refuses_a_push_to_a_remote_outside_the_temporary_folder`; the helper `_git` refuses a push or `ls-remote` whose remote is outside the temporary folder). Findings, all true, so `TC-D84` needs no change: (1) a second unrelated commit pushed to an existing claim ref without force is rejected as non-fast-forward, on the bare repository and on the project's remote; (2) `--force-with-lease=<ref>:<seen commit> <new>:<ref>` replaces it, and the same push naming a commit that is no longer the ref's value is refused; `push --delete` removes the ref; (3) `git commit-tree` does not sign, even with `commit.gpgsign=true` (here with a signing program that cannot run, and in the probe with the user's real signing set), so it asks for no passphrase and the commit has no `gpgsig` header. Probe by hand on `origin` (github.com, over https) on 2026-12-17, in the throwaway namespace refs/dq-design/claims-probe/cd85ce19a3ec (random, no item id): the first push created the ref (1.9 s), the second unrelated commit was rejected (non-fast-forward, 1.0 s), the renewal with `--force-with-lease` replaced it (2.0 s), the delete took 1.7 s, and `git ls-remote origin "refs/dq-design/*"` then listed nothing; no local ref was made. `git ls-remote origin "refs/dq-design/claims/*"` took 0.46 to 0.57 s (three runs, 0.5 s on average). Timeout chosen for `ready`'s claim read: 5 seconds (about ten times the measured cost; pushes took about 2 s).

### TC-I70 The claim and release commands

Summary: TC-I70 Status: done Blocked By: Desc: `claim <id>` and `release <id>` take and give back an item through a git ref, with the `[claims]` settings.

- *Covers:* `TC-D84`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (the two commands), `src/dq_design/git.py` (the push, the delete, `ls-remote` and the claim commit), `src/dq_design/config.py` (`[claims] enabled`, `remote`, `namespace` and `stale_days`, validated, `--show-config`)
  - Unit tests: `tests/test_checks.py` (`tc_d84_*`, on a bare repository in a temporary folder; a test helper refuses `claim` and `release` when the remote is outside that folder, so no test can push to this project's remote)
  - Docs: `CHANGELOG.md`, the help texts
  - Manual: `docs/conventions.md` ("Claiming an item"; its `covers` comment names `TC-I70`)
- *Done when:*
  - `claim` of an implementation item, a change, a research topic or a goal that is not finished takes the ref, and a second holder is refused with who and since when, exit 1
  - the same holder (user name and worktree folder) claiming again renews it, and a claim taken in between is not overwritten
  - `release` deletes it, refuses another holder's unless `--force`, and no email address is in a claim
  - with `[claims] enabled = false` (default `true`) `claim` and `release` print one line saying claims are switched off and exit 2
  - the ref is `refs/<namespace>/<id>`, the namespace defaults to `dq-design/claims`, and one that is not a valid ref name or starts with `heads/` or `tags/` stops the run with exit 2
  - with no remote the claim is a local ref that the worktrees share
  - the working tree, the index and the current branch are untouched, and unit tests pass
- *Implementation Item Dependencies:* `TC-I69`
- *Evidence:* `src/dq_design/claims.py` (the claim, renew and release flow, the holder, the claim message and `read_all` for `TC-I71`), `src/dq_design/git.py` (`make_claim_commit`, `ls_remote`, `push_ref`, `delete_remote_ref`, the local ref calls), `src/dq_design/config.py` (`[claims]`, `valid_ref_name`, `_validate_claims`, the `claims_*` properties, `--show-config`), `src/dq_design/cli.py` (`run_claim`, the `claim` and `release` commands and their help), `docs/conventions.md` ("Claiming an item"; its `covers` comment names `TC-I70`), `CHANGELOG.md`; `tests/test_checks.py` (`ClaimCommandTests`: `test_tc_d84_claim_takes_the_ref_and_a_second_holder_is_refused_with_who_and_since_when`, `test_tc_d84_the_same_holder_claiming_again_renews_it`, `test_tc_d84_a_claim_taken_in_between_is_not_overwritten_by_a_renewal`, `test_tc_d84_release_deletes_the_ref_and_refuses_another_holders_unless_forced`, `test_tc_d84_no_email_address_is_in_a_claim`, `test_tc_d84_the_working_tree_the_index_and_the_branch_are_untouched`, `test_tc_d84_an_item_a_change_a_research_topic_and_a_goal_that_are_not_finished_can_be_claimed`, `test_tc_d84_a_finished_item_or_something_that_is_not_claimable_is_refused_with_exit_2`, `test_tc_d84_with_claims_switched_off_both_commands_say_so_and_exit_2`, `test_tc_d84_the_namespace_names_the_ref_and_a_bad_one_stops_the_run_with_exit_2`, `test_tc_d84_with_no_remote_the_claim_is_a_local_ref_that_the_worktrees_share`, `test_tc_d84_a_remote_that_is_not_the_configured_one_stops_the_run_with_exit_2`, `test_tc_d84_the_claims_settings_default_and_are_validated`, `test_tc_d84_the_helper_refuses_a_remote_outside_the_temporary_folder`; the helper `tool` refuses `claim` and `release` when the remote is outside the temporary folder). The claim commit has the holder's name and a placeholder address, so no email is in it; `claim` reads the claim first and pushes without force when it is free, so two claims at once end with one accepted. The claim read uses the 5 second timeout of `TC-I69`.

### TC-I71 Ready and check read the claims

Summary: TC-I71 Status: done Blocked By: Desc: `ready` marks held items and `--next` skips them, `check --claims` reports stale and finished claims, and the guides say to claim and release.

- *Covers:* `TC-D84`
- *Deliverables:*
  - Code: `src/dq_design/model/` (the claims on the ready model, text and `--json`), `src/dq_design/cli.py` (`--no-claims`, `--claims`), `src/dq_design/config.py` (`claim-stale` and `claim-finished` in `CHECK_GROUPS` or `OTHER_KINDS`)
  - Unit tests: `tests/test_checks.py` (`tc_d84_*`)
  - Docs: the guide, `implement` and `implement --worktrees`, the stub, `CHANGELOG.md`, `design/token-baseline.json` if a size changes
  - Manual: `docs/conventions.md` ("Claiming an item", for the `ready` output; its `covers` comment also names `TC-I71`)
- *Done when:*
  - `ready` reads the claims with one `ls-remote` and a short timeout, marks an item held by someone else `held by <who> since <date>` in text and `--json`, and `--next` skips it but not one held by the same holder
  - a claim older than `stale_days` is marked stale and a claim on a finished item is noted, and an unreachable remote is said once
  - `--no-claims` turns the read off, and `show` reads no claims
  - with `[claims] enabled = false` there is no claim call, note or JSON key in `ready`, `check` and `build`, `check --claims` exits 2 with the switched-off line, and the guide, the `implement` guides, the references and the help say nothing about claiming (a test renders each with the switch off and finds no mention)
  - the stub says nothing about claims
  - `check` and `build` make no network call without `--claims`, and with it report `claim-stale` and `claim-finished`
  - the `implement` guide and the `implement --worktrees` guide each have a step before any work starts that says to claim the change, research topic or implementation item being started on (an item before it is marked `in progress`, a change before it is accepted) and to release it when it is done, to take the next ready id when a claim is refused, and, in a worktree run, that the parent claims for each child's id and releases it after merging that child's branch
  - a test reads both guides with claims on and finds the step, and the claim of a research topic is marked held in `ready`
  - `measure` was run and `CHANGELOG.md` notes the new `ready` output, and unit tests pass
- *Implementation Item Dependencies:* `TC-I70`
- *Evidence:* `src/dq_design/claims.py` (`View`, `read_view`, `findings`, `finished_word`), `src/dq_design/model/ready.py` (`query(claims=...)`: the `claim` on each item, `--next` skipping an item held by someone else), `src/dq_design/output/ready.py` (`held by <who> since <date>` in the text and `--json`, `claim_lines`, the `claims` key), `src/dq_design/cli.py` (`--no-claims`, `--claims`, `build_parser(claims=...)` and `_claims_on`, which leave the claim commands and options out of the help, the switched-off line), `src/dq_design/config.py` (`claim-stale` and `claim-finished` in `OTHER_KINDS`), `src/dq_design/skill/render.py` (`{{if.<key>}}` before a heading or an indented bullet), `src/dq_design/skill/__init__.py` (`_conditions`), `src/dq_design/skill/guide.md`, `implement.md` and `implement-worktrees.md` (the claiming step, left out with the switch off), `src/dq_design/skill/references/conventions.md` and `docs/conventions.md` ("Claiming an item", for `ready` and `check --claims`; its `covers` comment names `TC-I71`), `CHANGELOG.md`, `design/token-baseline.json` (`measure` run: the guide, the `implement` guides and `conventions.md` grew); `tests/test_checks.py` (`ClaimReadTests`: `test_tc_d84_ready_marks_an_item_held_by_someone_else_in_text_and_json`, `test_tc_d84_next_skips_an_item_held_by_someone_else_but_not_one_held_by_the_same_holder`, `test_tc_d84_the_claim_of_a_research_topic_is_marked_held_in_ready`, `test_tc_d84_a_claim_older_than_stale_days_is_marked_stale`, `test_tc_d84_a_claim_on_a_finished_item_is_noted_and_stays_held`, `test_tc_d84_an_unreachable_remote_is_said_once_and_ready_works_as_before`, `test_tc_d84_no_claims_turns_the_read_off_and_show_reads_none`, `test_tc_d84_check_and_build_make_no_network_call_without_claims`, `test_tc_d84_check_claims_reports_stale_and_finished_claims`, `test_tc_d84_with_claims_switched_off_ready_check_and_build_say_nothing_and_read_nothing`, `test_tc_d84_with_claims_switched_off_the_help_names_no_claim_command_or_option`, `test_tc_d84_the_guides_say_to_claim_and_release_and_leave_it_out_when_switched_off`, `test_tc_d84_the_rendered_manual_page_leaves_out_the_claiming_section_when_switched_off`; `RenderIfSectionTests`; the `ClaimFixture` helper `tool` refuses a remote outside the temporary folder, so no test pushes to this project's remote). `ready` reads the claims with one `ls-remote` and the 5 second limit of `TC-I69`; the stub is unchanged and says nothing about claims.

### TC-I72 The fixture generator

Summary: TC-I72 Status: done Blocked By: Desc: `tools/perf.py generate` builds a throwaway git repository of a stated number of items with a realistic mix, the same every time for one seed.

- *Covers:* `TC-D85`
- *Deliverables:*
  - Code: `tools/perf.py` (the `generate` subcommand)
  - Unit tests: `tests/test_checks.py` (`tc_d85_*`: a small generated repository builds with `build --strict` and no problems, and two runs with one seed give the same files)
  - Docs: none beyond the script's help
  - Manual: none: it is a development tool, not part of a release
- *Done when:*
  - the generated repository has the stated number of items, with every status, decisions citing each other, changes spawning items, items blocking each other, and source and test files citing ids
  - `build --strict` on the generated repository reports no problems
  - the same seed gives the same repository, and unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `tools/perf.py` (`generate`: `build_files` makes the files from the seed, `generate` writes, commits and builds them), `tests/test_checks.py` (`PerfGeneratorTests`: `test_tc_d85_a_small_generated_repository_builds_strict_with_no_problems`, `test_tc_d85_other_seeds_and_sizes_also_check_clean`, `test_tc_d85_the_repository_has_the_stated_number_of_items`, `test_tc_d85_the_mix_has_every_status_and_the_references_between_items`, `test_tc_d85_one_seed_gives_the_same_files_and_another_gives_different_ones`, `test_tc_d85_the_command_line_builds_into_a_given_folder_and_refuses_a_used_one`). Run by hand at 100, 1000 and 5000 items: `build --strict` reports 0 problems and 0 findings, and generating takes about 2, 5 and 15 seconds.

### TC-I73 The timing report

Summary: TC-I73 Status: done Blocked By: Desc: `DQ_DESIGN_TIMINGS` and `[perf] timings` turn on a per-phase timing report with git call counts and item counts, and cost nothing when off.

- *Covers:* `TC-D85`
- *Deliverables:*
  - Code: `src/dq_design/` (a small span recorder and the spans `TC-R6` recommends: git calls as their own line split by `blame_times`, `last_change` and the rest, and nested inside the phases, not a sibling; parsing the docs; assembling the model and the `ready` analysis; each check group, the cross-file checks, the approval guard and the source scan; each renderer; and the HTML copies with the files rewritten against skipped; the counts also carry the number of design files), `src/dq_design/config.py` (the `[perf]` table), `src/dq_design/git.py` (count the calls)
  - Unit tests: `tests/test_checks.py` (`tc_d85_*`: the report appears on stderr with the switch on, in neither stdout nor the JSON of `ready`, `check` writes nothing, the environment variable wins over the setting, and with the switch off nothing is printed)
  - Docs: `CHANGELOG.md`, `--show-config`
  - Manual: `docs/conventions.md` ("Timing the tool", the setting and the variable; its `covers` comment also names `TC-I73`)
- *Done when:*
  - the switch works as `TC-D85` (1) and (2) say, and the table lists the phases, the git call count and time, and the counts of the run
  - with the switch off, a run is not measurably slower and prints and writes nothing extra
  - `measure` was run and unit tests pass
- *Implementation Item Dependencies:*
- *Known gaps:*
  - The cross-file checks are one phase with `goal checks`, `source scan`, `manual checks` and `source checks` inside it; the other check groups run interleaved inside `cross.run` and are not timed one by one. [accepted: a span for each would mean splitting a function of 600 lines, and `TC-R6` found the cross-file checks as a whole to be the unit worth reading]
- *Evidence:* `src/dq_design/timing.py` (the recorder, the report and the JSON), `src/dq_design/git.py` (`_run` counts and times each subprocess call), `src/dq_design/config.py` (the `[perf]` table, `perf_timings`, `perf_json`), `src/dq_design/cli.py` (`TIMED_COMMANDS`, the spans around the model, the renderers, the cross-file checks and the approval guard, the report in `main`), `src/dq_design/model/build.py`, `src/dq_design/model/ready.py`, `src/dq_design/checks/cross.py`, `src/dq_design/output/html.py`, `docs/conventions.md` ("Timing the tool"), `tests/test_checks.py` (`TimingTests`: `test_tc_d85_the_report_is_on_stderr_with_the_switch_on_and_stdout_is_unchanged`, `test_tc_d85_with_the_switch_off_nothing_is_printed_or_written`, `test_tc_d85_check_writes_nothing_to_the_repository_with_the_switch_on`, `test_tc_d85_a_path_in_the_variable_also_receives_the_report_as_json`, `test_tc_d85_a_build_counts_the_html_copies_written_and_skipped`, `test_tc_d85_the_setting_turns_the_report_on_and_the_variable_wins`, `test_tc_d85_the_setting_is_validated_and_shown_by_show_config`). `measure --compare` was run: only `skill --reference conventions.md` changed, by +2076 bytes (the new manual section), and the +15 bytes of `skill` are older (`P-C85`).

### TC-I74 The baseline, the compare script and the release step

Summary: TC-I74 Status: done Blocked By: Desc: `tools/perf.py baseline` and `compare` write and read `design/perf-baseline.json`, and the release instructions run the comparison.

- *Covers:* `TC-D85`
- *Deliverables:*
  - Code: `tools/perf.py` (`baseline` and `compare`), `design/perf-baseline.json`
  - Unit tests: `tests/test_checks.py` (`tc_d85_*`: `compare` flags a phase whose share rose more than 10 points and one that grew faster than the item count by more than 25%, flags a changed git call count, never flags absolute times, and always exits 0)
  - Docs: `RELEASE-INSTRUCTIONS.md` (the step), `CLAUDE.md` if the commands belong there
  - Manual: none
- *Done when:*
  - `baseline` runs the three sizes and writes the counts, git calls, shares and times with the machine and the Python version
  - `compare` prints the hotspots as `TC-D85` (5) says and exits 0 whatever it finds
  - `RELEASE-INSTRUCTIONS.md` has the step, and a first baseline is committed
  - unit tests pass
- *Implementation Item Dependencies:* `TC-I72`, `TC-I73`
- *Known gaps:*
  - The baseline times `check` only, not `ready` or `build`; `TC-D85` (4) does not say which command. [accepted: `check` is the read-only command that runs every phase the other two share, and `TC-R6` measured it at all three sizes]
  - `compare` skips the growth test for a phase under 0.02 s at the smaller size (`MIN_SECONDS`), a noise floor `TC-D85` (5) does not mention. [accepted: a millisecond phase grows by any factor between runs, so the test would flag noise]
- *Evidence:* `tools/perf.py` (`baseline`, `compare`, `measure`, `hotspots`, `render_compare`; the constants `SHARE_POINTS`, `GROWTH_EXTRA`, `MIN_SECONDS` at the top), `design/perf-baseline.json`, `RELEASE-INSTRUCTIONS.md` (step 1.4), `CLAUDE.md` (Commands), `tests/test_checks.py` (`PerfCompareTests`: `test_tc_d85_a_share_that_rose_more_than_ten_points_is_flagged`, `test_tc_d85_a_time_that_grew_more_than_a_quarter_faster_than_the_items_is_flagged`, `test_tc_d85_a_changed_git_call_count_is_flagged_exactly`, `test_tc_d85_absolute_times_are_shown_and_never_flagged`, `test_tc_d85_compare_exits_0_with_hotspots_and_with_none`, `test_tc_d85_baseline_and_compare_run_on_a_small_generated_size` and others).

### TC-I75 The size check is manual

Summary: TC-I75 Status: done Blocked By: Desc: the snapshot test runs only with `DQ_DESIGN_TOKEN_CHECK=1`, and `baseline update` warns about a growth instead of refusing it.

- *Covers:* `TC-D86`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` and `src/dq_design/measure.py` (`baseline update` warns, no `size-grew` refusal)
  - Unit tests: `tests/test_checks.py` (`tc_d86_*`: the snapshot test is skipped without the variable; `baseline update` writes a size above the snapshot, warns, and exits 0 without `--allow-new`; the existing `tc_d75_*` tests that expect the refusal change to match)
  - Docs: `docs/conventions.md` ("token-baseline.json" paragraph), `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`
  - Manual: `docs/conventions.md`
- *Done when:*
  - without `DQ_DESIGN_TOKEN_CHECK` the full test run passes with the snapshot out of date, and with it set the test fails on a difference
  - `baseline update` rewrites the snapshot to the current sizes and warns of each growth
  - `baseline update` was run once so the snapshot matches the current sizes, and the open change about the sizes above the snapshot is closed
  - unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/cli.py` (`_update_sizes` writes the sizes and prints `warning: <name> grew to N bytes, the snapshot had M` for each growth; no `check[size-grew]`; `--allow-new` unused for sizes); `tests/test_checks.py` (`MeasureTests`: `test_tc_d75_the_snapshot_holds_the_size_of_each_output_on_the_fixture` skips unless `DQ_DESIGN_TOKEN_CHECK=1`; `test_tc_d86_baseline_update_writes_a_size_above_the_snapshot_and_warns`, `test_tc_d86_the_snapshot_test_is_skipped_without_the_variable`; the refusal test replaced); `docs/conventions.md` and `src/dq_design/skill/references/conventions.md` ("token-baseline.json" paragraph), `CHANGELOG.md`; `design/token-baseline.json` (`measure --compare` then `baseline update` without `--allow-new`: `skill --reference conventions.md` 78517 to 78705, +188 bytes, from the reworded paragraph; all other outputs unchanged).

### TC-I76 Cut the git time of build, check and ready

Summary: TC-I76 Status: done Blocked By: Desc: the git calls run side by side, one `git log --name-only` pass replaces the `log` per subsystem, `blame -L` reads only the used lines, and `check` makes no git age call it does not need.

- *Covers:* `TC-D87`
- *Deliverables:*
  - Code: `src/dq_design/git.py`, `src/dq_design/model/build.py`, `src/dq_design/model/ready.py`, `src/dq_design/checks/`
  - Unit tests: `tests/test_checks.py` (`tc_d87_*`: the output is the same as before for each step; `check` makes no `blame` or `log` call)
  - Docs: `CHANGELOG.md`
  - Manual: none: `docs/` does not describe how the git data is read
- *Done when:*
  - each of steps (1) to (3) of `TC-D87` is done in its own commit, with `tools/perf.py compare` read before and after, and the cache of step (4) is recorded as not needed or is built
  - `check` makes no git age call unless a check needs the result
  - the output of `build`, `check` and `ready` is unchanged
  - `CHANGELOG.md` notes the change and unit tests pass
- *Implementation Item Dependencies:* `TC-I74`
- *Known gaps:*
  - The review flag of `ready` ages the line after an item's heading, which is a blank line in these docs, not the Summary line; `TC-I76` keeps that so the output does not change. [accepted: fixed by `TC-I77` under `P-C87`]
  - The steps of `TC-D87` were measured one after the other but are one change, not three commits: the implementer was told not to commit. [accepted: the measurements are below, the parent commits as it sees fit]
- *Evidence:* `src/dq_design/git.py` (`parallel`, `last_changes`, `blame_lines`), `src/dq_design/model/build.py` (`_fill_stale`, `build(git_age=)`), `src/dq_design/model/ready.py` (`_analyze` blames only the Summary lines, one call per file, side by side; `query(git_age=)`), `src/dq_design/cli.py` (`check` builds with no ages unless `--json`, and asks again for the `Next:` line only when no item is ready to implement), `src/dq_design/checks/projects.py`, `tests/test_checks.py` (`GitCutTests`: `test_tc_d87_one_log_pass_names_the_same_commit_as_a_log_per_group`, `test_tc_d87_blame_lines_gives_the_times_blame_times_gives_for_those_lines`, `test_tc_d87_check_makes_no_blame_or_log_call_and_writes_the_same_output`, `test_tc_d87_check_json_still_writes_the_columns_and_asks_git_for_them` and others). `tools/perf.py compare` at 100, 1000 and 5000 items (seconds of `check`; git calls): baseline 0.55, 3.73, 10.13 (12, 76, 149); after step 1 (side by side) 0.43, 2.20, 6.95 (same calls); after step 2 (one `log` pass) 0.43, 2.05, 6.57 (11, 52, 102); after step 3 and `check` asking for no age 0.25, 0.58, 1.74 (6, 6, 6). The cache of step 4 is not needed: what is left of git is a few calls.

### TC-I77 The review flag reads the Summary line

Summary: TC-I77 Status: done Blocked By: Desc: the review flag of `ready` ages the `Summary:` line of an in-progress item, with the line number taken from the implementation parser, not the line after the heading.

- *Covers:* `TC-D88`
- *Deliverables:*
  - Code: `src/dq_design/model/impl.py`, `src/dq_design/model/ready.py`
  - Unit tests: `tests/test_checks.py` (`tc_d88_*`: an item with a blank line under its heading is flagged by the age of its Summary line, and an edit of the Summary renews the flag)
  - Docs: `CHANGELOG.md`
  - Manual: none: `docs/` does not describe which line the flag reads
- *Done when:*
  - the flag reads the age of the `Summary:` line
  - the flag still needs one blame of only that line per file
  - `CHANGELOG.md` notes the change of output and unit tests pass
- *Implementation Item Dependencies:* `TC-I76`
- *Evidence:* `src/dq_design/model/impl.py` (`summary_line`), `src/dq_design/model/ready.py` (`_analyze` blames and reads that line), `tests/test_checks.py` (`test_tc_d88_the_review_flag_ages_the_summary_line_not_the_line_under_the_heading`; `test_tc_d87_the_review_flag_of_ready_is_the_same_when_one_line_is_blamed` now uses the Summary line)

### TC-I78 The migrate tags command

Summary: TC-I78 Status: done Blocked By: Desc: `dq-design migrate tags` rewrites a project's design files from the old tag spellings to the new grammar, as a dry run that prints diffs or with `--write`, idempotent, and lists every line it cannot rewrite.

- *Covers:* `TC-D89`
- *Deliverables:*
  - Code: `src/dq_design/migrate_tags.py` (the walk over the files, the diffs, `--write` and the list of lines left alone; the pure rewrite of one tag is in `src/dq_design/tag_grammar.py`, `MI-I20`), `src/dq_design/cli.py` (the `migrate` command and its `tags` subcommand, `--root`, `--write`)
  - Unit tests: `tests/test_checks.py` (`tc_d89_*`: each rewrite of `TC-D89` (2) on a fixture tree, the dry run changes nothing, a second run finds nothing, `--write` over uncommitted changes to a file it would touch is refused, the lines it lists and leaves alone, `history/` and the change files are covered, `nothing to migrate` on a clean tree, a `modified by` added to the decision that `extends` names)
  - Manual: none here: `TC-I79` writes the text
  - Docs: none here: `TC-I79` writes the one `CHANGELOG.md` entry of `P-C86`
- *Done when:*
  - the edits of `TC-D89` (2) are made, each shown as a diff in the dry run, and `--write` applies them and prints a summary
  - every other line the grammar rejects (`MI-I20`) is printed with its file, its line and a reason, and is not edited; a `deferred until` line is among them until `MI-I19`
  - a second run prints `nothing to migrate`, and `--write` refuses uncommitted changes to the files it would touch with a message that says to commit or stash them
  - the false-positive cases pass: a tag already in the new grammar, a tag-shaped text inside a code block, and a line that is not an item are not touched; unit tests pass
- *Implementation Item Dependencies:* `MI-I20`
- *Known gaps:*
  - A decision that an old `extends` or `adds to` names and that is not approved cannot take `modified by` (`MI-D38` (2)), so the command writes the `modifies` and lists that decision for a person. [accepted: this repository has no such case, and `TC-D89` (2) says nothing for it]
- *Evidence:* `src/dq_design/migrate_tags.py` (`plan`, `run`), `src/dq_design/tag_grammar.py` (`add_modified_by`), `src/dq_design/cli.py` (`run_migrate`, the `migrate` command), `tests/test_checks.py` (`MigrateTagsTests`: `test_tc_d89_the_dry_run_prints_each_edit_as_a_diff_and_changes_nothing`, `test_tc_d89_write_makes_every_rewrite_of_the_decision`, `test_tc_d89_the_lines_it_cannot_rewrite_are_listed_and_left_alone`, `test_tc_d89_a_second_run_finds_nothing_and_a_clean_tree_says_so`, `test_tc_d89_write_refuses_uncommitted_changes_to_a_file_it_would_touch` and others, 11 tests). A dry run on this repository rewrites 554 lines in 49 files and lists the one bare `; P-C66` (`OV-D43`).

### TC-I79 Describe the grammar and release it

Summary: TC-I79 Status: done Blocked By: Desc: The manual, the guide and its references describe the closed grammar, the removed date and the migration, the one `CHANGELOG.md` entry of `P-C86` is written, and the size of the guide is measured.

- *Covers:* `TC-D90`
- *Deliverables:*
  - Manual: `docs/conventions.md` (the status table, "What a tag's detail holds", "Approved decisions are guarded", the Questions columns), `docs/model-files.md`, `docs/readme-format.md` if it shows a tag, and the copies under `src/dq_design/skill/references/` (`conventions.md`, `model-files.md`, `migrate.md`, `decisions.md` for "Settling a question", `init.md` if it shows a tag)
  - Code: `src/dq_design/skill/guide.md` (the item types and the rules that show a tag), `src/dq_design/skill/implement.md` and `implement-worktrees.md` where they show a tag, `src/dq_design/initq.py` and the `init` starter tree if they write a tag
  - Unit tests: `tests/test_checks.py` (`tc_d90_*`: every tag the bundled text and the starter tree show is read by the grammar, and the guide is rendered with the `build_variant` settings)
  - Docs: `CHANGELOG.md` (one entry for the whole change, naming the two new kinds, the two removed kinds, the renamed words, the Questions columns, the JSON `"format"` 2 and `migrate tags`, `TR-D5`)
- *Done when:*
  - the text names every word of each kind, every clause with its detail, the line shape, `approved` with no date and the way for a consumer (upgrade, `migrate tags`, read the diff, `--write`, `build --strict`, commit)
  - "a question is done by a decision" replaces "settled by" where the guide and the conventions name the tag, and the item types of the guide say `*(todo)*` for a question
  - the `measure --compare` result of the guide is looked at, and a growth that it flags is reported to the user (`TC-D86`)
  - the checked-in tag examples in `docs/` and in the guide pass `build --strict`, and unit tests pass
- *Implementation Item Dependencies:* `MI-I22`, `CX-I24`, `CX-I25`, `OV-I41`, `TC-I78`
- *Evidence:* `docs/conventions.md` and `docs/model-files.md` with their copies `src/dq_design/skill/references/conventions.md` and `model-files.md` ("Status tags", "What a tag's detail holds", "Approved decisions are guarded", "Moving a project to this grammar", the Questions columns), `src/dq_design/skill/references/migrate.md` ("A project with tags of an earlier release") and `decisions.md`, `src/dq_design/skill/guide.md`, `CHANGELOG.md` (the one entry of `P-C86`), `design/token-baseline.json` (sizes updated by hand), `tests/test_checks.py` (`SkillTests`: `test_tc_d90_every_tag_the_bundled_text_shows_is_read_by_the_grammar`, `test_tc_d90_the_old_spellings_the_text_names_are_rejected`, `test_tc_d90_the_text_names_the_grammar_and_the_way_for_a_consumer`, the last rendering the guide and references with the `build_variant` settings). `implement.md`, `implement-worktrees.md`, `init.md`, `readme-format.md`, `initq.py` and the `init` starter tree show no old tag. `measure --compare` shows the core guide up 393 bytes (8,874 to 9,267), `conventions.md` up 5,349, `migrate.md` up 1,595 and `model-files.md` up 1,269.

### TC-I80 Migrate this repository's tags

Summary: TC-I80 Status: done Blocked By: Desc: `migrate tags --write` is run on this repository's design files and the one bare `; P-C66` is edited by hand, as a change of its own that the user commits.

- *Covers:* `TC-D89`, `TC-D91`
- *Deliverables:*
  - Design files: every file under `design/` that holds a tag (the `design.md` files, `history/` and the change files), rewritten by `python -m dq_design migrate tags --write` run from the source tree, and the one bare `; P-C66` that the command lists edited by hand to `settles P-C66`
  - Code: none: the tool is not changed here
  - Unit tests: none: `TC-I78` and `CX-I24` test the command and the guard, and this item only runs them
  - Manual: none
  - Docs: none here: `TC-I79` writes the one `CHANGELOG.md` entry of `P-C86`
- *Done when:*
  - the working tree is clean before the command is run, a dry run was read, and `--write` was made with no change to the source or the tests in the same commit, so the diff is only the migration (`TC-D89` (1))
  - `python -m dq_design build --strict` is clean with the legacy mode still on, and the tag-only edits of the approved decisions pass the approval guard with no bypass variable (`CX-I24`)
  - a second run of the command prints `nothing to migrate`, and no old spelling is left (the listing of the command is empty)
  - the user is shown the diff and commits it; the item is not marked `done` before that
- *Implementation Item Dependencies:* `MI-I21`, `TC-I78`, `CX-I24`
- *Evidence:* `python -m dq_design migrate tags` (dry run) on a clean tree listed 554 lines in 49 files and the one bare `; P-C66` (`OV-D43`); `migrate tags --write` rewrote 554 lines in 49 files; `OV-D43` in `design/output/overview/design.md` was then edited by hand to `*(approved; settles P-C66)*`; a second `migrate tags` prints `nothing to migrate`. `build --strict` first reported 11 `approved-text-changed` (the guard read only comma lists in `modifies`) and 1 `cites-superseded` (the `; by` of `superseded; by`); `P-C89` fixed both in a commit of its own, the migration was then applied again on top of it, and `build --strict` is clean (0 problems, notices only for the tag-only edits of approved decisions, no bypass variable). No source or test file changed in the migration.

### TC-I81 The init --ci github command

Summary: TC-I81 Status: done Blocked By: Desc: `init --ci github [--public] [--force]` writes `.github/workflows/design-site.yml`, which checks and builds the site on every push and pull request, uploads it as an artifact, and with `--public` deploys it to GitHub Pages from the default branch.

- *Covers:* `TC-D92`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (the options of `init`), a module for the workflow text under `src/dq_design/`, using the pin of `TR-I12`
  - Unit tests: `tests/test_checks.py` (`tc_d92_*`: the file is written with `fetch-depth: 0`, the pin, `check --strict`, `build --site` and the artifact upload; without `--public` it has no Pages job or permission; with it the deploy job runs on the default branch only; an existing file is kept without `--force`; an untagged tool is refused; the file parses as YAML)
  - Manual: none here: `TC-I82` writes the page
  - Docs: none here: `TC-I82` writes the one `CHANGELOG.md` entry of `P-C88`
- *Done when:*
  - the generated file is valid for GitHub Actions and holds the choices of `TC-D92` (3), with the public choice carried only by its content
  - `init --ci github` over an existing file stops unless `--force` is given
  - the command needs no setting in `dq-design.toml`, and unit tests pass
- *Implementation Item Dependencies:* `OV-I42`, `TR-I12`
- *Evidence:* `src/dq_design/ci_workflow.py` (`render`, `write`; the pin comes from `workflow_pin.pin_line`), `src/dq_design/cli.py` (`--ci`, `--public` and `--force` of `init`, handled at the start of `run_init` before any question; `--public` and `--force` without `--ci` are an error); `tests/test_checks.py` (`CiWorkflowTests`, `test_tc_d92_*`) passes

### TC-I82 Describe CI publishing and release it

Summary: TC-I82 Status: done Blocked By: Desc: A manual page gives the recipe for GitHub, GitLab Pages, Azure DevOps and Jenkins, the skill guide and `--help` name the new command and flag, and `CHANGELOG.md` has the one entry of `P-C88`.

- *Covers:* `TC-D92`
- *Deliverables:*
  - Code: none: the text is the deliverable
  - Unit tests: `tests/test_checks.py` (`tc_d92_*`: the manual page exists and is covered by the manual check, the guide and `--help` name `--site` and `init --ci`)
  - Manual: `docs/ci-publishing.md`, a new page for CI publishing, with a `<!-- covers: ... -->` comment (`TC-D92`, `OV-D52`, `CX-D32`), and the steps for GitLab Pages (a `pages` job publishing `public/`), Azure DevOps and Jenkins
  - Docs: `CHANGELOG.md` (one entry for the whole change, naming `build --site`, `init --ci github` and the notice kind `workflow-pin-old`, `TR-D5`), `src/dq_design/skill/` text if the guide lists commands, and the size of the guide measured with `measure --compare` (`TC-D75`)
- *Done when:*
  - the page, the guide and `--help` agree with the commands as built
  - `CHANGELOG.md` has the entry, and `build --strict` and the tests pass
- *Implementation Item Dependencies:* `OV-I43`, `CX-I26`, `TC-I81`
- *Evidence:* `docs/ci-publishing.md` (the covers comment, the site mode, `init --ci github`, `workflow-pin-old`, GitLab Pages, Azure DevOps, Jenkins), `src/dq_design/skill/guide.md` (one bullet naming `build --site`, `init --ci github` and the page), `CHANGELOG.md` (the `P-C88` entry), `design/token-baseline.json` (`skill` 9673 to 10041 bytes, +368, measured with `measure --compare`); `tests/test_checks.py` (`CiWorkflowTests`, `test_tc_d92_the_manual_page_exists_and_is_covered`, `test_tc_d92_the_guide_and_help_name_the_site_flag_and_the_ci_command`) passes

### TC-I83 The AI Guidance line skips an item held by someone else

Summary: TC-I83 Status: done Blocked By: Desc: `ready --ai` without `--next` never names an item held by someone else in its `Start <id>` line, and prints the skipped note as `--next` does.

- *Covers:* `TC-D93`
- *Deliverables:*
  - Code: `src/dq_design/model/ready.py` and `src/dq_design/output/ready.py` (the guidance builds from the list without items held by someone else; the note is printed in the combined view)
  - Unit tests: `tests/test_checks.py` (`tc_d93_*`)
  - Manual: `docs/conventions.md` ("Claiming an item", if it says only `--next` skips; its `covers` comment also names `TC-I83`)
  - Docs: `CHANGELOG.md` (the changed output of `ready`, `TR-D5`), `src/dq_design/skill/references/conventions.md` if it says only `--next` skips, `design/token-baseline.json` if a size changes
- *Done when:*
  - `ready --ai` names no item held by someone else in the `Start <id>` line and prints the "skipped, held by someone else" note, and an item held by the caller's own name is still named
  - the listed items keep their `held by` marks
  - with `--no-claims`, an unreachable remote or `[claims] enabled = false`, nothing is skipped and no note is printed
  - `CHANGELOG.md` has the entry, and `build --strict` and the tests pass
- *Implementation Item Dependencies:* `TC-I71`
- *Evidence:* `src/dq_design/model/ready.py` (`query(ai=...)`: with the claims read, the `guidance` counts and lists without the items held by someone else, and the skipped ids for the note), `src/dq_design/output/ready.py` (`_guided`, used by `build_ai_guidance` and `build_ai_instruction`), `src/dq_design/cli.py` (passes `ai`), `docs/conventions.md` and `src/dq_design/skill/references/conventions.md` ("Claiming an item"), `src/dq_design/skill/guide.md`, `CHANGELOG.md`, `design/token-baseline.json` (`measure` run: the guide and `conventions.md` grew); `tests/test_checks.py` (`ClaimReadTests`: `test_tc_d93_the_ai_guidance_line_skips_an_item_held_by_someone_else_and_the_lists_keep_it`, `test_tc_d93_nothing_is_skipped_without_ai_or_without_the_claims`).

### TC-I84 The implement guides return observations and stop for the user

Summary: TC-I84 Status: done Blocked By: Desc: Both implement guides tell the implementer to return an outside-the-item observation with a reason and record no change, and the parent to stop at once and record a change only when the user says so.

- *Covers:* `TC-D94`
- *Deliverables:*
  - Code: `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md` and the shared text they use ("Part of the item, or not"; the task text for a subagent or child; the end-of-run list)
  - Unit tests: `tests/test_checks.py` (`tc_d94_*`: both guides tell the implementer to record no change and return the observation, tell the parent to stop and ask, and no longer say to record an `open` change or to count to 3)
  - Manual: none: no `docs/` page describes the implement workflow (the guide text is the deliverable)
  - Docs: `CHANGELOG.md` (one entry for `P-C91`), and the size of the guide measured with `measure --compare` (`TC-D75`, `design/token-baseline.json`)
- *Done when:*
  - both guides carry the same rule, with no text that has the implementer record a change
  - `CHANGELOG.md` has the entry, and `build --strict` and the tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/skill/implement.md` ("What to tell the subagent", "Part of the item, or not", "End of the run") and `src/dq_design/skill/implement-worktrees.md` (the child's task, "End of the run"; the shared section is the one in `implement.md`), `CHANGELOG.md`, `design/token-baseline.json` (`measure` run: the guide shrank); `tests/test_checks.py` (`test_tc_d94_implement_guides_return_observations_and_the_parent_asks`, and `test_tc_d63_implement_guides_say_how_to_record_changes`, `test_tc_d38_*`, `test_tc_d125_skill_implement_worktrees_serves_the_variant` updated).

### TC-I85 The implement guides hand every item to a subagent and print status lines

Summary: TC-I85 Status: done Blocked By: Desc: Both implement guides tell the parent to give every item to a subagent, to print the change line and the hand-off line, and to do every part of a change itself.

- *Covers:* `TC-D95`
- *Deliverables:*
  - Code: `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md` and the shared text they use (step 3 without the one-item case, a new rule that a change stays in the parent, the two status lines with their fixed formats)
  - Unit tests: `tests/test_checks.py` (`tc_d95_*`: both guides give every item to a subagent or child, say the fallback for an agent with no subagents, give the three line formats, and no longer say to do the item yourself when the target needs only one)
  - Manual: none: no `docs/` page describes the implement workflow (the guide text is the deliverable)
  - Docs: `CHANGELOG.md` (one entry for `P-C94`), and the size of the guide measured with `measure --compare` (`TC-D75`, `design/token-baseline.json`)
- *Done when:*
  - both guides carry the same rules, with the formats of `TC-D95` (4) and (5)
  - `CHANGELOG.md` has the entry, and `build --strict` and the tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/skill/implement.md` (step 3 gives every item to a subagent; "A change stays in the parent"; "Status lines") and `src/dq_design/skill/implement-worktrees.md` (step 3, the shared "A change stays in the parent", its own "Status lines" with `to a child`), `docs/conventions.md` and its reference copy, `CHANGELOG.md`, `design/token-baseline.json` (`measure --compare`: `skill --implement` 8939 to 9788, `--worktrees` 14336 to 15278, `conventions.md` 78340 to 78517; the guides grew by the new rules); `tests/test_checks.py` (`test_tc_d95_implement_guides_hand_every_item_over_and_print_status_lines`; `test_tc_d36_skill_implement_serves_the_workflow` updated).

### TC-I86 This repository publishes its own design site

Summary: TC-I86 Status: done Blocked By: Desc: `init --ci github` is run on this repository and its `.github/workflows/design-site.yml` is committed, so the design site of dq-design is built on every push and pull request.

- *Covers:* `TC-D92`
- *Deliverables:*
  - Code: `.github/workflows/design-site.yml`, written by `init --ci github` from the source tree with `--public`, since this repository is public, so the workflow also deploys the site to GitHub Pages from the default branch
  - Unit tests: none: the generator is tested by `TC-I81`
  - Manual: none
  - Docs: none: `TC-I82` writes the one `CHANGELOG.md` entry of `P-C88`
- *Done when:*
  - the file is generated, not hand-written, holds the Pages deployment job, and `check` prints no `workflow-pin-old` notice for it
  - `build --strict` passes
- *Implementation Item Dependencies:* `TC-I81`
- *Evidence:* `.github/workflows/design-site.yml` (written by `init --ci github --public` from the source tree, pinned at `v0.3.9`, with the `build` job and the `deploy` job for GitHub Pages on the default branch); `check` prints no `workflow-pin-old` notice for it; no unit tests (the generator is tested by `TC-I81`).

### TC-I87 The init --ci github --from-source option

Summary: TC-I87 Status: done Blocked By: Desc: `init --ci github --from-source` writes the workflow with `pip install .` as the install step and no pin, and this repository's workflow is regenerated with it.

- *Covers:* `TC-D96`
- *Deliverables:*
  - Code: `src/dq_design/ci_workflow.py` (the install step and the comment of the file), `src/dq_design/cli.py` (the `--from-source` option of `init`, an error without `--ci`, the `pyproject.toml` check), and `.github/workflows/design-site.yml` regenerated with `init --ci github --public --from-source --force`
  - Unit tests: `tests/test_checks.py` (`tc_d96_*`: the install step is `pip install .` and the rest of the file is as without the option, with and without `--public`; no pin in the file and no refusal from an untagged tool; `check` prints no `workflow-pin-old` notice for it; the refusal when there is no `pyproject.toml`; the option without `--ci` is an error)
  - Manual: `docs/ci-publishing.md` (the option and when to use it)
  - Docs: `CHANGELOG.md` (the one entry of `P-C97`), the size of the guide measured with `measure --compare` (`TC-D75`) if the guide text changes
- *Done when:*
  - the regenerated workflow installs the checkout, holds the Pages deployment job, and `check` prints no note for it
  - the tests and `build --strict` pass
- *Implementation Item Dependencies:* `TC-I81`
- *Evidence:* `src/dq_design/ci_workflow.py` (`render` and `write` take `from_source`: `pip install .`, the comment, the `pyproject.toml` check), `src/dq_design/cli.py` (`--from-source` of `init`, an error without `--ci`), `.github/workflows/design-site.yml` (regenerated with `init --ci github --public --from-source --force`: installs the checkout, holds the `deploy` job, `check` prints no `workflow-pin-old` notice), `docs/ci-publishing.md` ("The tool's own repository: `--from-source`"), `CHANGELOG.md` (the entry of `P-C97`); the guide text did not change, so no `measure` run; `tests/test_checks.py` (`test_tc_d96_*`).

### TC-I88 The start-work state machine, status lines and checks

Summary: TC-I88 Status: done Blocked By: Desc: `dq-design start-work [<id>]` records the run, does the start for each target type, continues a recorded run with the move-on checks, and prints the status line with the progress prefix.

- *Covers:* `TC-D97`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` and a new module for the run (the state keys, the start for a goal, change, item and research topic, the no-id continuation with its checks, the stale-run refusal and `--restart`, the progress count)
  - Unit tests: `tests/test_checks.py` (`tc_d97_*`: the state recorded, the line for each target type, the progress prefix per change and inside a goal, each failed move-on check exits non-zero, the stale-run refusal and `--restart`)
  - Manual: none: no `docs/` page describes the implement commands (the guide text is the deliverable)
  - Docs: none beyond `TC-I91`
- *Done when:*
  - a run can be started and continued with `start-work` alone, and a failed check stops it with a message
  - the tests and `build --strict` pass
- *Implementation Item Dependencies:* `TC-I85`
- *Evidence:* `src/dq_design/workrun.py` (the run: the `work-*` state keys, the start for a goal, change, item and research topic, the no-id continuation with its move-on checks, the progress count, the stale-run refusal; `task_lines` is the place `TC-I90` fills in), `src/dq_design/cli.py` (`run_start_work`, `--commit`, `--restart`, `_strict_build`), `src/dq_design/model/ready.py` (`run_analysis`); `tests/test_checks.py` (`StartWorkTests`, `test_tc_d97_*`).

### TC-I89 The end-work command

Summary: TC-I89 Status: done Blocked By: Desc: `dq-design end-work` refuses while items remain, cleans up the state and claims, lists the commits and changes of the run and sends the finish notification, and `--abort` does it for a run that stopped early.

- *Covers:* `TC-D97`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` and the run module of `TC-I88`
  - Unit tests: `tests/test_checks.py` (`tc_d97_*`: the refusal while items remain, the state keys deleted, a held claim released, the commits and changes listed, `--abort`)
  - Manual: none: no `docs/` page describes the implement commands (the guide text is the deliverable)
  - Docs: none beyond `TC-I91`
- *Done when:*
  - `end-work` and `end-work --abort` leave no state key and no claim of the run, and the tests and `build --strict` pass
- *Implementation Item Dependencies:* `TC-I88`
- *Evidence:* `src/dq_design/workrun.py` (`end`, `remaining`, and the commits and changes listings; `Run.clear` deletes the keys and releases the claims), `src/dq_design/cli.py` (`run_end_work`, `--abort`, the finish notification through `notify.send`); `tests/test_checks.py` (`RunCase` and `EndWorkTests`, `test_tc_d97_*`).

### TC-I90 The subagent task text printed by start-work

Summary: TC-I90 Status: done Blocked By: Desc: `start-work` prints the subagent task, built by the tool with its claim and state conditionals, and the task says only the parent runs `start-work` and `end-work`.

- *Covers:* `TC-D97`
- *Deliverables:*
  - Code: the run module of `TC-I88` (the task text from "What to tell the subagent", for both modes)
  - Unit tests: `tests/test_checks.py` (`tc_d97_*`: the task text with and without claims and state, the sentence that only the parent runs `start-work` and `end-work`, the worktrees wording)
  - Manual: none
  - Docs: none beyond `TC-I91`
- *Done when:*
  - the printed task replaces the hand-written one, and the tests and `build --strict` pass
- *Implementation Item Dependencies:* `TC-I88`
- *Evidence:* `src/dq_design/workrun.py` (`task_lines` builds the task for both modes: the subagent or child wording from `implement-worktrees` state, the claim line only when claims are on, the `--scope <item id in lower case>` and no-`implementing` lines for the agents that get them, the sentence that only the parent runs `start-work` and `end-work`, the gap and observation rules and the return format; `scope_name`); `tests/test_checks.py` (`StartWorkTests`, `test_tc_d97_the_task_*` and `test_tc_d97_a_research_topic_task_*`; the hand-off-line tests no longer anchor at the end of the output). The hand-written "What to tell the subagent" and "What to tell the child" stay in the guides until `TC-I91`.

### TC-I91 The implement guides use start-work and end-work

Summary: TC-I91 Status: done Blocked By: Desc: Both implement guides drop "Claiming what you work on" and "Recording what you work on" and say to run `start-work`, do what it prints and repeat, then `end-work`, and `CHANGELOG.md` has the entry of `P-C96`.

- *Covers:* `TC-D97`
- *Deliverables:*
  - Code: `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md` and the shared text
  - Unit tests: `tests/test_checks.py` (`tc_d97_*`: both guides name `start-work` and `end-work` and no longer carry the two removed sections; `tc_d95_*` updated for the progress prefix)
  - Manual: none
  - Docs: `CHANGELOG.md` (one entry for `P-C96`), and the size of the guide measured with `measure --compare` (`TC-D75`)
- *Done when:*
  - both guides carry the same rules, and `CHANGELOG.md` has the entry, and `build --strict` and the tests pass
- *Implementation Item Dependencies:* `TC-I88`, `TC-I89`, `TC-I90`
- *Evidence:* `src/dq_design/skill/implement.md` (new "The run: start-work, do what it prints, repeat"; "Claiming what you work on", "Recording what you work on" and "What to tell the subagent" removed; the commit question, "Status lines" with the progress prefix, the gap and observation rules, "A change stays in the parent" kept), `src/dq_design/skill/implement-worktrees.md` (the same run section as shared text; "What to tell the child" removed; merge steps kept, one child at a time through `start-work`), `src/dq_design/skill/worktrees-git.md`, `src/dq_design/cli.py` (module docstring names `start-work` and `end-work`), `docs/conventions.md` and `src/dq_design/skill/references/conventions.md` (one sentence on the cycle), `CHANGELOG.md` (the entry of `P-C96`), `design/token-baseline.json` (`measure --compare`: `skill --implement` 9788 to 10079 bytes, `skill --implement --worktrees` 15278 to 15173); `tests/test_checks.py` (`SkillTests`, `test_tc_d97_both_guides_*`, `test_tc_d97_the_guides_*`; `test_tc_d36_*`, `test_tc_d125_*`, `test_tc_d51_*`, `test_tc_d66_*`, `test_tc_d67_*`, `test_tc_d68_*`, `test_tc_d69_*`, `test_tc_d84_*` and `test_tc_d94_*` updated for the removed text).
### TC-I92 Migrate a change and a goal, and write the text

Summary: TC-I92 Status: done Blocked By: Desc: `migrate tags` rewrites the old spellings of a change and lists the other rejected lines, and the guide, the references and `CHANGELOG.md` say what is closed.

- *Covers:* `MI-D43`
- *Deliverables:*
  - Code: `src/dq_design/migrate_tags.py`, `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`mi_d43_*` for the migration: dry run, `--write`, idempotence, refusal over uncommitted changes)
  - Manual: none here: `TC-I92` writes the text
  - Docs: `conventions.md`, `model-files.md`, the guide and one `CHANGELOG.md` entry for `P-C90` (the new and removed kinds and the migration named, `TR-D5`)
- *Done when:*
  - the migration of `MI-D43` (7) works as stated
  - the text says what is closed and the entry is written
  - this repository checks clean and unit tests pass
- *Implementation Item Dependencies:* `MI-I23`
- *Evidence:* `src/dq_design/migrate_tags.py` (change and goal files are walked; the Summary lines go through `tag_grammar.rewrite_change_summary`, then every problem `change_grammar.read_file` still finds is listed), `src/dq_design/tag_grammar.py` (`rewrite_change_summary` writes `blocked; by` and `superseded; by`, one space, for a change and a goal), `src/dq_design/cli.py` (unchanged), `docs/conventions.md`, `docs/model-files.md`, their bundled copies and `src/dq_design/skill/guide.md`, `CHANGELOG.md` (the entry of `P-C90`); `tests/test_checks.py` (`test_mi_d43_the_old_spellings_of_a_change_*`, `test_mi_d43_a_goal_gets_one_space_*`, `test_mi_d43_the_migration_of_a_change_is_idempotent_*`, `test_mi_d35_*` updated).

### TC-I93 Every subcommand accepts --scope and --parent-session

Summary: TC-I93 Status: done Blocked By: Desc: Each subcommand adds `--scope NAME` and `--parent-session ID` to its own options, `state` and `ready` read them as before, and the others ignore them silently and hide them from `--help`.

- *Covers:* `TC-D98`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (one helper that adds the two options to a subcommand, used by every subcommand; `state` and `ready` keep their own meaning and help text, the rest pass `argparse.SUPPRESS`)
  - Unit tests: `tests/test_checks.py` (`tc_d98_*`: every subcommand of the parser accepts both options and exits as it does without them; `show`'s output and exit code are unchanged with `--scope x`; `state` and `ready --ai` still use the layer; the help of a command that ignores them does not list them)
  - Manual: none
  - Docs: none beyond `TC-I94`
- *Done when:*
  - `dq-design show <id> --scope x` prints what `dq-design show <id>` prints, for every subcommand the same holds, and the tests and `build --strict` pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/cli.py` (`add_ignored_scope_options` adds both options with `argparse.SUPPRESS` help and default to every subcommand except `SCOPE_COMMANDS` = `state`, `ready`, which keep their own); `tests/test_checks.py` (`StateCommandTests`, `test_tc_d98_*`).

### TC-I94 The text of the --scope change

Summary: TC-I94 Status: done Blocked By: Desc: `references/conventions.md` says that every subcommand accepts the two options and only `state` and `ready` read them, and `CHANGELOG.md` has the entry of `P-C98`.

- *Covers:* `TC-D98`
- *Deliverables:*
  - Code: none
  - Unit tests: none beyond `TC-I93`
  - Manual: none
  - Docs: `src/dq_design/skill/references/conventions.md` (the `state` section, about line 909 and 922) and its `docs/` copy if one exists, `CHANGELOG.md` (one entry for `P-C98`), and the size of the guide measured with `measure --compare` (`TC-D75`) if the guide text changes
- *Done when:*
  - the text and the entry are written, and `build --strict` and the tests pass
- *Implementation Item Dependencies:* `TC-I93`
- *Evidence:* `src/dq_design/skill/references/conventions.md` and `docs/conventions.md` (the `state` section says every other subcommand accepts the two options and ignores them), `CHANGELOG.md` (the entry of `P-C98`), `design/token-baseline.json` (`measure --compare`: `skill --reference conventions.md` 78999 to 81087 bytes).

### TC-I95 start-work tells the agent to report the status lines

Summary: TC-I95 Status: done Blocked By: Desc: `start-work` prints a note after the status lines that start its output, asking the agent to repeat them to the user, the two implement guides say so, and `CHANGELOG.md` has the entry of `P-C99`.

- *Covers:* `TC-D99`
- *Deliverables:*
  - Code: `src/dq_design/workrun.py` (`with_report_note`), `src/dq_design/cli.py` (done in `5f4c1e7`; waits for `TC-D99` to be approved)
  - Unit tests: `tests/test_checks.py` (`tc_d99_*`: the note follows the leading status lines and is absent when there is none; the existing change-start and guide tests were updated in `94fb3cb`)
  - Manual: none
  - Docs: `src/dq_design/skill/implement.md` and `implement-worktrees.md` ("Status lines", done in `5f4c1e7`), `CHANGELOG.md` (one entry for `P-C99`), and the size of the guide measured with `measure --compare` (`TC-D75`)
- *Done when:*
  - the note, the guides and the entry are in, a test covers the note and its absence, and `build --strict` and the tests pass
- *Implementation Item Dependencies:* `TC-I91`
- *Evidence:* `src/dq_design/workrun.py` (`REPORT_NOTE`, `is_status_line`, `with_report_note`), `src/dq_design/cli.py` (`run_start_work` prints through it), `src/dq_design/skill/implement.md` and `implement-worktrees.md` ("Status lines"), `CHANGELOG.md` (the entry of `P-C99`), `design/token-baseline.json` (`measure --compare`: the "implement one item" scenario 21227 to 21329 bytes); `tests/test_checks.py` (`test_tc_d99_*`; `test_tc_d97_a_change_start_*` and `test_tc_d97_the_guides_*` updated for the note).

### TC-I96 start-work prints its status as one fenced block, with the instruction first

Summary: TC-I96 Status: done Blocked By: Desc: `start-work` prints the instruction to report first, then the status as three lines (the change line, the hand-off line, the item's summary) in one fenced `text` block with the backticks of the summary removed, then the rest of its output, and the guides, `CHANGELOG.md` and the tests follow.

- *Covers:* `TC-D100`
- *Deliverables:*
  - Code: `src/dq_design/workrun.py` (`with_report_note` and `REPORT_NOTE` become one function that builds the instruction and the fenced block from the leading status lines: the instruction line, then a line of three backticks and `text`, the change line, the hand-off line, the summary line, a line of three backticks, then a line saying that what follows is for the subagent and is not repeated to the user; every backtick is removed from the summary and nothing else is), `src/dq_design/cli.py` (`run_start_work` prints through it). The change line is `<change id> stands at <n> of <m> items done.`, the hand-off line is `Handing off <item id> to a subagent:`, and the summary line is the item's summary alone, with no leading space; when the item has no `Desc`, check what the summary line holds today and print that. When the output has no status line, nothing of this is printed. `end-work` is unchanged. The `Implementing <change id>: <summary>` line that starts a change's run stays as it is, outside the block.
  - Unit tests: `tests/test_checks.py` (`tc_d99_*`: the instruction comes first and the block holds exactly three lines; a summary with backticks prints without them and with its other characters unchanged; the fence closes once; no block and no instruction without a status line; the text after the block still holds the subagent task; `end-work` prints neither; the existing change-start and guide tests updated for the new shape)
  - Manual: none
  - Docs: `src/dq_design/skill/implement.md` and `implement-worktrees.md` ("Status lines": the block is reported exactly, as the next message text and before any tool call), `CHANGELOG.md` (one entry for `P-C100`), and the size of the guide measured with `measure --compare` (`TC-D75`)
- *Done when:*
  - `start-work` prints the instruction, the fenced three-line block and then the rest, the guides and the entry say so, the tests cover the block, the backtick removal and the absence of both, and `build --strict` and the tests pass
- *Implementation Item Dependencies:* `TC-I95`
- *Evidence:* `src/dq_design/workrun.py` (`report_block`, `REPORT_INSTRUCTION`, `FOR_SUBAGENT`), `src/dq_design/cli.py` (`run_start_work` prints through it), `src/dq_design/skill/implement.md` and `implement-worktrees.md` ("Status lines"), `CHANGELOG.md` (the entry of `P-C100`), `design/token-baseline.json` (`measure --compare`: the "implement one item" scenario 21481 to 21635 bytes); `tests/test_checks.py` (`test_tc_d99_*`, `test_tc_d97_*` updated for the block).

### TC-I97 No end message while a subagent runs

Summary: TC-I97 Status: done Blocked By: Desc: `agent-hook` keeps a running marker (`SubagentStart`, removed by `SubagentStop`) and a waiting-on-a-shell marker (a subagent's background shell call, removed by the next `SubagentStart`), each with an age limit, and drops the end message while either stands, `init` adds the events, and `CHANGELOG.md` has the entry of `P-C104`.

- *Covers:* `TC-D101`
- *Deliverables:*
  - Code: `src/dq_design/agent_hooks.py` (`SubagentStart` and the subagent shell `PostToolUse` in `CLAUDE_EVENTS`, the marker handling in `_claude`; a `PostToolUse` of `Bash` or `PowerShell` with an `agent_id` and `tool_input.run_in_background` true, per `TC-R9`), `src/dq_design/notify.py` (the two marker files per `agent_id` in the state folder and their age limit)
  - Unit tests: `tests/test_checks.py` (`tc_d101_*`: a running marker stands after `SubagentStart` and is gone after `SubagentStop`; a background shell call of a subagent leaves a waiting marker that `SubagentStop` keeps and the next `SubagentStart` removes; a foreground shell call or a main-agent call leaves none; a main `idle_prompt` sends nothing while either marker stands and sends when none stands; an old marker is ignored; `init --agent-hooks` adds the new entries to a project that has the other events)
  - Manual: none
  - Docs: `CHANGELOG.md` (one entry for `P-C104`)
- *Done when:*
  - a main `idle_prompt` sends no end message while a running or waiting marker stands, `init` adds the events, the tests cover both, and `build --strict` and the tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/agent_hooks.py` (`SubagentStart` in `CLAUDE_EVENTS`, the `sub_run`, `sub_stop` and `sub_wait` actions, the end message dropped in `handle`), `src/dq_design/notify.py` (`subagent_mark`, `subagent_clear`, `subagent_active`, `SUBAGENT_AGE`), `CHANGELOG.md` (the entry of `P-C104`); `tests/test_checks.py` (`test_tc_d101_*`).

### TC-I98 A PostToolUse hook shows the start-work status block

Summary: TC-I98 Status: done Blocked By: Desc: `agent-hook` handles `PostToolUse` for `Bash` calls that run `dq-design start-work` and returns the fenced status block as `systemMessage`, `init` adds the event, and `CHANGELOG.md` has the entry of `P-C106`.

- *Covers:* `TC-D102`
- *Deliverables:*
  - Code: `src/dq_design/agent_hooks.py` (the handling in `_claude` and a way for `handle` to print the JSON of one event to stdout, which no hook does today; only the Claude path changes, `_opencode`, `_antigravity` and their installs stay as they are, as `TC-D102` is Claude's only: find the fenced `text` block in `tool_response.stdout` of a `start-work` run (the command is `tool_input.command`) and return it as `systemMessage`), `init` (`PostToolUse` is already in `CLAUDE_EVENTS` with the async waiting-marker entry of `TC-D101`, and `claude_entries` makes one async group per event while `_merge_claude` skips an event that already names the launcher, so both change: `PostToolUse` gets a second group, and a project that already has the async one, as this repository does, still gets the new one; the new group has matcher `Bash` (and `PowerShell` if `start-work` can run there), and **no `async`**, because the `systemMessage` of an async hook is not shown to the user (`TC-R8`; every other entry `init` writes is async)). A subagent's `systemMessage` was not shown in the `TC-R8` run, which does not matter because the parent runs `start-work`
  - Unit tests: `tests/test_checks.py` (`tc_d102_*`: a `start-work` result gives the block as `systemMessage`; a command that only mentions `start-work` gives nothing, including a `grep` whose output holds a fence; a result without a block gives nothing; a call with an `agent_id` is handled like any other; `init --agent-hooks` adds the `PostToolUse` entry without `async` to a project that has the other events, and to one that already has the async `PostToolUse` entry, without duplicating either; the same `PostToolUse` payload sent as `opencode` or `antigravity` prints nothing and the `init` files of those two are unchanged)
  - Manual: none
  - Docs: `CHANGELOG.md` (one entry for `P-C106`)
- *Done when:*
  - a `start-work` run shows its block through the hook, `init` adds the event, the tests cover both and the false match, and `build --strict` and the tests pass- *Implementation Item Dependencies:*
- *Known gaps:*
- *Evidence:* `src/dq_design/agent_hooks.py` (`SHOW`, `_runs_start_work`, `_status_block`, the `message` action and `out` of `handle`, the second `PostToolUse` group of `claude_entries` and its merge), `src/dq_design/agent_files/dq_design_hook.py` (passes the output on; copied to `.claude/hooks/`), `tests/test_checks.py` (`tc_d102_*`), `CHANGELOG.md` (the entry of `P-C106`)

### TC-I99 Notifications are sent as markdown with glyphs, the item text and a comment

Summary: TC-I99 Status: done Blocked By: Desc: one function builds the title line, the lead line, the item text as a quote and the comment, `notify` sends them to Apprise as markdown, and `notify`, the agent hooks and `end-work` call it, with the event glyph, the `--kind` option, the id lookup and the skill, manual and `CHANGELOG.md` texts.

- *Covers:* `TC-D103`
- *Deliverables:*
  - Code: `src/dq_design/notify.py` (the builder, the markdown escape, the body format on the send), `src/dq_design/cli.py` (`notify` with `--kind`, `--id` looked up, the help calls the argument the comment; `end-work`), `src/dq_design/agent_hooks.py` (the waiting process looks the id up and falls back to the bare id), `src/dq_design/workrun.py` (the finish message passes `Finished` or `Aborted` and the comment), `src/dq_design/skill/implement.md` and `implement-worktrees.md` (the comment)
  - Unit tests: `tests/test_checks.py` (`tc_d103_*`: the four event glyphs and the lead lines; the quote line for a found id and none for an unknown id; the escape of the id and the item text and none for the comment; a comment with markdown reaches Apprise unchanged; no id, no comment, no `--kind`; the hook falls back to the bare id when the model cannot be built; Apprise gets the markdown body format)
  - Manual: `docs/conventions.md` (the `notify` section: the comment, the layout, `--kind`)
  - Docs: `CHANGELOG.md` (one entry for `P-C110`)
- *Done when:*
  - a message sent by `notify`, a hook and `end-work` has the title line, the lead line, the item text as a quote and the comment as `TC-D103` says, and Matrix shows the heading, not `# <project>` as text
  - the tests cover the cases above and the false matches, and `build --strict` and the tests pass
- *Implementation Item Dependencies:* `MC-I8`
- *Evidence:* `src/dq_design/notify.py` (`compose`, `escape`, `item_text`); `tc_d103_*` in `tests/test_checks.py` pass

### TC-I100 A notification with only an event glyph puts the comment on that line

Summary: TC-I100 Status: done Blocked By: Desc: `compose` puts the comment on the lead line when that line is only the event glyph, with a test and the manual and `CHANGELOG.md` texts.

- *Covers:* `TC-D104`
- *Deliverables:*
  - Code: `src/dq_design/notify.py` (`compose`)
  - Unit tests: `tests/test_checks.py` (`tc_d104_*`: a kind with a comment and no id is `âœ… <comment>`; a multi-paragraph comment keeps its other paragraphs; a kind with no comment is the glyph alone; an id or an event word keeps the layout of `TC-D103`; no kind keeps the comment alone)
  - Manual: `docs/conventions.md` (the `notify` section: the layout)
  - Docs: `CHANGELOG.md` (one entry for `P-C111`)
- *Done when:*
  - `notify --kind finished "<comment>"` sends `âœ… <comment>` as the body, and every other layout of `TC-D103` is unchanged
  - the tests cover the cases above and the false matches, and `build --strict` and the tests pass
- *Implementation Item Dependencies:* `TC-I99`
- *Evidence:* `src/dq_design/notify.py` (`compose`); `tc_d104_*` in `tests/test_checks.py` pass

### TC-I101 A subagent's waiting state is one marker per background shell

Summary: TC-I101 Status: done Blocked By: Desc: `agent-hook` keeps one waiting marker per background shell of a subagent (named by its `backgroundTaskId`), each `SubagentStart` of the agent removes the oldest, and the end message is dropped while any marker of the session stands, with tests for two shells and a `CHANGELOG.md` entry.

- *Covers:* `TC-D105`
- *Deliverables:*
  - Code: `src/dq_design/agent_hooks.py` (the `sub_wait` and `sub_run` handling), `src/dq_design/notify.py` (the waiting markers per shell, the removal of the oldest, `subagent_active`)
  - Unit tests: `tests/test_checks.py` (`tc_d105_*`: two shells that end apart leave a marker after the first end and none after the second; two that end together leave none after two starts; a `SubagentStart` that finds no waiting marker removes nothing; a second call with the same `backgroundTaskId` makes no second marker; a shell call without a `backgroundTaskId` still makes a marker; an old marker is ignored)
  - Manual: none
  - Docs: `CHANGELOG.md` (one entry for `P-C112`)
- *Done when:*
  - a main `idle_prompt` sends no end message while a subagent has a background shell marker, the first end of two shells leaves one, the tests cover the cases above, and `build --strict` and the tests pass
- *Implementation Item Dependencies:* `TC-I97`
- *Evidence:* `src/dq_design/agent_hooks.py` (the `sub_wait` action carries the `backgroundTaskId`, `sub_run` removes the oldest waiting marker), `src/dq_design/notify.py` (`subagent_mark` with a task, `subagent_clear_oldest`), `CHANGELOG.md` (the entry of `P-C112`); `tests/test_checks.py` (`test_tc_d105_*`).

### TC-I102 A setting makes an implement run commit before and after each implementation item

Summary: TC-I102 Status: done Blocked By: Desc: `[work] commit_per_implementation_item` (off by default) makes `start-work` answer the commit question with yes, check and commit the related dirty files before each item, and the implement guides, the skill guide and the `start-work` and `end-work` output describe the pattern, with tests and a `CHANGELOG.md` entry.

- *Covers:* `TC-D106`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (the `[work]` section, validation, `--show-config`), `src/dq_design/workrun.py` (the starting answer, the clean-start check and the related-file rule, the note texts), `src/dq_design/cli.py` (`--commit` overrides the setting)
  - Guides: `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/guide.md` (the text for the setting on, unchanged text for off)
  - Unit tests: `tests/test_checks.py` (`tc_d106_*`: off by default; on starts with `yes` and asks nothing; `--commit no` wins; a related dirty file is committed, an unrelated one stops the run; the parent checks before each child worktree; the guides differ with the setting; `ConfigTests` variant sets it)
  - Manual: `docs/conventions.md` (the `[work]` section of `dq-design.toml`)
  - Docs: `CHANGELOG.md` (one entry for `P-C114`)
- *Done when:*
  - with the setting on, a run asks no commit question, commits related dirty files before each item and each finished item, and stops on an unrelated dirty file; with it off nothing changes; the tests cover the cases above, and `build --strict` and the tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/config.py` (the `[work]` table, `work_commit_per_item`), `src/dq_design/workrun.py` (the starting answer, `per_item`, `_clean_start`, `_related`, `per_item_note`, the `end` line, `report_block` keeps the parent note out of the subagent part), `src/dq_design/cli.py` (the `--commit` help), `src/dq_design/skill/__init__.py` and `src/dq_design/skill/render.py` (the `commit-per-item` conditions, a conditional section ends at the next condition), `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/guide.md`, `docs/conventions.md`, `CHANGELOG.md` (the entry of `P-C114`); `tests/test_checks.py` (`test_tc_d106_*`, the variant of `ConfigTests`).


### TC-I103 Commands print only live decisions unless `--history` is given

Summary: TC-I103 Status: done Blocked By: Desc: `show`, every view of `ready` and any other command that prints decision text print a superseded decision as its first line only, and `--history` prints the whole text, with the guides updated.

- *Covers:* `TC-D107`, `TC-D109`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (the flag on each command that prints decision text), `src/dq_design/model/show.py`, `src/dq_design/model/ready.py` (the one-line form), `src/dq_design/output/` where a renderer prints decision text for an AI
  - Guides: `src/dq_design/skill/guide.md`, `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md` (read through the commands, leave `archive.md` alone unless asked)
  - Unit tests: `tests/test_checks.py` (`tc_d107_*`: the default prints one line for a superseded decision whether archived or not; `--history` prints the whole text from either place; `show` prints a hidden decision reached by following as one line and goes on to its successors (`TC-D109`); a command with no decision text takes no flag; the `--json` and `--ai` forms)
  - Manual: `docs/conventions.md` (the `--history` flag)
  - Docs: `CHANGELOG.md` (one entry for `P-C115`, shared with `TC-I104`)
- *Done when:*
  - the default and `--history` behave as `TC-D107` says in every command that prints decision text, and `build --strict` and the unit tests pass
- *Implementation Item Dependencies:* `MI-I28`
- *Evidence:* `src/dq_design/model/show.py` (`_hidden`, `show`, `_design_record`: the stub line by default, the archive entry with `history`), `src/dq_design/cli.py` (`--history` on `show` and on every `ready` view, `HISTORY_HELP`), `src/dq_design/skill/guide.md`, `src/dq_design/skill/SKILL.md`, `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`TcD107Tests.test_tc_d107_*`) passes. `ready` prints no text of a superseded decision, so its `--history` changes nothing today.

### TC-I104 The `archive` command moves superseded bodies and converts a repository

Summary: TC-I104 Status: done Blocked By: Desc: `dq-design archive` moves the body of every superseded decision (`MI-D49`: there is no dropped status) into `archive.md`, leaves the stub, verifies the text is identical, is idempotent, and is run on this repository with its diff reviewed by the user.

- *Covers:* `TC-D108`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (the subcommand), a new module for the move and the identity check
  - Guides: `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/decisions.md` (run it in the same step as a supersession)
  - Unit tests: `tests/test_checks.py` (`tc_d108_*`: one decision moves and the entry equals the original; a second run changes nothing; a decision in another state, and any other kind of item, stay where they are; a repository with many superseded decisions converts in one run; the approval guard passes the result)
  - Manual: `docs/conventions.md` (the `archive` command)
  - Docs: `CHANGELOG.md` (one entry for `P-C115`, shared with `TC-I103`)
- *Done when:*
  - the command behaves as `TC-D108` says, and this repository's superseded decisions are archived by it, with the diff shown to the user and reviewed before any commit
  - `build --strict` is clean with no `decision-unarchived`, and the unit tests pass
- *Implementation Item Dependencies:* `MI-I28`, `CX-I29`
- *Evidence:* `src/dq_design/archive_move.py` (`archive_file`, `run`, the identity check), `src/dq_design/cli.py` (`run_archive`, the `archive` subcommand), `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/decisions.md`, `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`TcD108Tests.test_tc_d108_*`) passes. The command was run on this repository and archived its 15 superseded decisions; the diff is for the user's review before any commit.

### TC-I105 The `consolidate` command repoints citations

Summary: TC-I105 Status: done Blocked By: Desc: `dq-design consolidate <id>` rewrites the citations of the decisions a consolidation supersedes, leaves history sentences alone, edits approved decisions only for the citation, and reports every change.

- *Covers:* `TC-D110`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (the subcommand), a new module for the rewrite, `src/dq_design/checks/approval.py` (allow the citation-only edit)
  - Guides: `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/decisions.md` (run it after the archive, in the same step)
  - Unit tests: `tests/test_checks.py` (`tc_d110_*`: a citation in a design file, an implementation item, a research file and a source comment is repointed; a history sentence, a tag, the archive and the history folder are not; an approved decision gets only the citation and the `revised` mark, and any other edit is still refused; a second run changes nothing; a decision that is not approved or has no clause is refused)
  - Manual: `docs/conventions.md` (the `consolidate` command)
  - Docs: `CHANGELOG.md` (the `P-C116` entry shared with `MI-I29`)
- *Done when:*
  - the command behaves as `TC-D110` says, and the diff of a consolidation of this repository's decisions is shown to the user and reviewed before any commit
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I29`, `CX-I31`
- *Evidence:* `src/dq_design/consolidate.py` (`superseded_by`, `repoint_line`, `consolidate_file`, `run`), `src/dq_design/cli.py` (`run_consolidate`, the `consolidate` subcommand), `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/decisions.md`, `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d110_*`) passes. `src/dq_design/checks/approval.py` is unchanged: the revision path of `CX-D24` already accepts the edit (an approved decision that cited a decision now superseded, with `revised <today>` added to its tag), and the tests show the guard passes it without the bypass variable and refuses the same edit without the mark. The command was not run on this repository: no approved decision here has a `supersedes` clause yet, so the review of its diff is still to be done on the first consolidation.

### TC-I106 The approval guard allows a consolidation edit only when a cited id is the change

Summary: TC-I106 Status: done Blocked By: Desc: The approval guard accepts the revision of an approved decision that cites a consolidated decision only when the only change in its text is an id named by the new decision's `supersedes` clause, as `TC-D110` (3) and `CX-D39` say.

- *Covers:* `TC-D110`, `CX-D39`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py` (for a citation of a decision that a live approved decision names in its `supersedes` clause, compare the `text` of `parse_decisions` at git `HEAD` with the new `text` after replacing each id the clause names by the decision that carries it, a run of such ids joined by `, ` or ` and ` collapsing to one, and refuse any other difference as `approved-text-changed`; every other revision stays under `CX-D24`)
  - Unit tests: `tests/test_checks.py` (`tc_d110_*`: a revision whose only change is such an id passes, also when several old ids collapse to one; a body wrapped differently with the same words passes; a longer tag that moves the first words of the body to another line passes; the same edit with one word changed, an id the clause does not name, or a sentence added or removed is refused; a revision made by hand of a decision superseded without a `supersedes` clause keeps the rule of `CX-D24`)
  - Manual: `docs/conventions.md` (the approval guard paragraph for a consolidation)
- *Done when:*
  - the guard refuses an edit of such a citation that changes anything but the ids the clause names, ignores line wrapping and spacing, and still accepts what `consolidate` writes
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I105`
- *Evidence:* `src/dq_design/checks/approval.py` (`_consolidated`, `_cites_consolidated`, `_repointed`, `_is_revision`), `docs/conventions.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d110_*`, the revision cases) passes. The expected text is built with `repoint_line` of `consolidate.py`, so the guard accepts exactly what the command writes, and a citation inside a history sentence is not replaced, as `TC-D110` (2) says.

### TC-I107 The `consolidate` command renames the test functions named after an old decision and reports the repeated rows

Summary: TC-I107 Status: done Blocked By: Desc: `dq-design consolidate <id>` renames the test functions named after a decision the consolidation supersedes (such as `tc_d108_*`) to the new decision's spelling, reports a name that would collide without renaming it, and lists the coverage rows and `Covers:` fields that now cite `<id>` twice.

- *Covers:* `TC-D110`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (a test function or test name in the source whose name carries an old id in its lower-case spelling, with or without the `test_` prefix, takes the spelling of `<id>`, and so does each place that cites that name; a name that already exists for `<id>` in the same file is not renamed and is reported; then a second part of the report, after the changes, listing each coverage table row or `Covers:` field that holds `<id>` more than once after the rewrite)
  - Unit tests: `tests/test_checks.py` (`tc_d110_*`: a function named after an old decision is renamed, with and without the `test_` prefix, and a reference to it is repointed; a name that would collide is left and reported; a name of an unrelated decision is untouched; two coverage rows that become one id are listed; a `Covers:` field that repeats the id is listed; a second run changes nothing; a repository with none of these prints no second part)
  - Manual: `docs/conventions.md` (that the command renames the test functions and what it lists for the user to merge by hand)
- *Done when:*
  - after `consolidate`, no test function in the source carries the spelling of an old decision except those it reported as colliding, and `source-superseded-ref` has no finding for a renamed one
  - the report names every collision and every repeated row
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I105`
- *Evidence:* `src/dq_design/consolidate.py` (`name_pattern`, `rename_names`, `repeated_rows`, `consolidate_file`, `run`), `docs/conventions.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d110_*`, the name and repeated-row cases) passes. Names are renamed in the sources and in the design files outside decision text (the approval guard accepts only an id as the edit of an approved decision); a name colliding in one source file is left in the design tree too.

### TC-I108 The `consolidate` command repoints a `see` citation in a tag and leaves the history files alone

Summary: TC-I108 Status: done Blocked By: Desc: `dq-design consolidate <id>` repoints a citation of a superseded decision in a `see` clause of a tag, marks the approved decision `revised`, leaves the change, goal and research findings files alone, and its list of repeated rows points at the `coverage-repeated` finding.

- *Covers:* `TC-D111`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (the `see` clause of a tag is repointed, the other clauses are not; the research findings files are skipped as the change and goal files are; the list of repeated rows names the finding), `src/dq_design/checks/approval.py` (the guard accepts a tag edit whose only change is an id named by the clause, with `; revised`)
  - Unit tests: `tests/test_checks.py` (`tc_d111_*`: a `see` citation in a tag is repointed and the decision is marked revised; the guard accepts the edit; a `modifies` or `superseded by` clause is untouched; a research findings file is untouched; a research topic line in a `design.md` is repointed; a second run changes nothing)
  - Manual: `docs/conventions.md` (the command, what it leaves alone)
  - Docs: `src/dq_design/skill/references/decisions.md`, `CHANGELOG.md` (`TR-D5`)
- *Done when:*
  - after `consolidate` on a consolidation like the one of `P-C120`, `build --strict` reports no `cites-superseded` finding for a tag or for the archive
  - the unit tests pass
- *Implementation Item Dependencies:* `TC-I107`
- *Evidence:* `src/dq_design/consolidate.py` (`_see_spans`, `repoint_line`, `_doc_files`, `run`), `src/dq_design/checks/approval.py` (`_repointed_tag`, `_revision_bases`, `_is_revision`, `approval_guard`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/decisions.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d111_*`) passes. The guard accepts a tag edit (with or without a text edit) only when the text is otherwise as at `HEAD` with each id the clause names replaced, and its tag differs in the `see` ids and the added `revised` only; the `tc_d110_*` research-file test now expects the findings file untouched.

### TC-I109 The `[ids]` settings table

Summary: TC-I109 Status: done Blocked By: Desc: `dq-design.toml` accepts an `[ids]` table with `enabled`, `remote` and `namespace`, validated in `config.py` and shown by `--show-config`, with the namespace refused when it equals or lies inside the claims namespace.

- *Covers:* `TC-D112`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (the `[ids]` table with its defaults `true`, `origin` and `dq-design` and `ids` joined by a slash; validation as `[claims]` has it, and also when switched off; the namespace is refused when it is the claims namespace or inside it; accessors `ids_enabled`, `ids_remote`, `ids_namespace`; the `--show-config` dump and its help text)
  - Unit tests: `tests/test_checks.py` (`tc_d112_*`: the defaults; a bad ref name, a `heads/` or `tags/` start, a remote name that is not a string, and a namespace equal to or inside the claims namespace are each refused; a typo in a switched-off table still shows; `--show-config` lists the table)
  - Manual: `docs/conventions.md` (the `[ids]` table and its keys)
- *Done when:*
  - a repository with no `[ids]` table behaves as before and `--show-config` shows the defaults
  - each invalid value stops the run with a message naming the key
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/config.py` (`DEFAULTS["ids"]`, `_validate_ref_settings`, `Config.ids_enabled`, `ids_remote`, `ids_namespace`, the `[ids]` help text), `docs/conventions.md`; `tests/test_checks.py` (`test_tc_d112_the_ids_settings_default_and_are_validated`, `test_the_defaults_are_the_agreed_ones`) passes.

### TC-I110 The `next-id` command reserves the next number through a git ref

Summary: TC-I110 Status: done Blocked By: Desc: `dq-design next-id <series>` takes the highest number of the series in the checked-out tree, skips above the reservations it reads, reserves the next number with a ref pushed without force, retries on a refusal, and prints the id, working with a remote, with no remote and switched off.

- *Covers:* `TC-D112`
- *Deliverables:*
  - Code: `src/dq_design/ids.py` (the series check, the highest number of a series in the model including the archive files, the reservation commit and ref of `claims.py` reused, the read of the reservations of the series with one `ls-remote` or from the local refs, the push without force or the local `update-ref` with no old value, the retry up to 20 times, the errors), `src/dq_design/cli.py` (the `next-id` subcommand and its help, exit 1 for an unreachable remote or too many refusals and exit 2 for a bad series or a switched-off feature), `src/dq_design/git.py` (a helper only if the claim helpers do not fit)
  - Unit tests: `tests/test_checks.py` (`tc_d112_*`: a series of an empty or a populated tree gives the next number; the number is reserved and a second call gives the following one; a reservation made from another worktree makes the first worktree skip it; two calls racing for one number give two different ids; a refused push retries and the 21st refusal stops with an error; a repository with no remote uses local refs shared by its worktrees; an unreachable remote gives exit 1 and no id; a bad series gives exit 2; `enabled = false` gives one line and exit 2; the ref and its message hold no email address; `release` leaves a reservation alone)
  - Manual: `docs/conventions.md` (the command, its output and exit codes, that a reservation is never released and a gap is expected)
- *Done when:*
  - two worktrees of one repository, and two clones of one remote, never receive the same id from `next-id`
  - the command prints the id only, and creates or edits no file
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I109`
- *Evidence:* `src/dq_design/ids.py` (`next_id`, `check_series`, `tree_highest`, `reserved_highest`), `src/dq_design/cli.py` (`run_next_id`, the `next-id` subcommand), `docs/conventions.md` ("Numbering a new record: `next-id`"); `tests/test_checks.py` (`NextIdTests`, the `test_tc_d112_*` tests) passes.

### TC-I111 The guides tell the AI to take every new number from `next-id`

Summary: TC-I111 Status: done Blocked By: Desc: the skill guide, the `implement` guides, the references and `docs/` tell the AI to number each new record with `next-id` and keep the renumbering step as the fallback, every such sentence is left out when `[ids] enabled = false`, and `CHANGELOG.md` has the entry of `P-C119`.

- *Covers:* `TC-D112`
- *Deliverables:*
  - Code: `src/dq_design/skill/guide.md` (the "IDs are permanent" rule and the item types say to take the number from `next-id`), `src/dq_design/skill/implement-worktrees.md` (the renumbering step stays, said to be for an id numbered by hand), the other `implement` guide and `src/dq_design/skill/references/decisions.md` where they tell the AI to give a record the next number, `src/dq_design/skill/render.py` and its conditions (each sentence about `next-id` is left out when the feature is off, as the claim sentences are)
  - Unit tests: `tests/test_checks.py` (`tc_d112_*`: the guide names `next-id` by default; with `[ids] enabled = false` no guide, reference or help text mentions it and the old wording is used)
  - Manual: `docs/conventions.md` (how to number a new record)
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C119`)
- *Done when:*
  - an agent that follows the guide never looks through the files for a number while the feature is on
  - with the feature off, the guides read as they did before this change
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I110`
- *Evidence:* `src/dq_design/skill/guide.md`, `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/references/decisions.md` (each sentence about `next-id` under `{{if.ids}}`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d112_the_guides_name_next_id_by_default_and_leave_it_out_when_switched_off`) passes.

### TC-I112 The `consolidate` command repoints the relation clauses of other decisions

Summary: TC-I112 Status: done Blocked By: Desc: `dq-design consolidate <id>` replaces an old id in the `modifies` and `modified by` clauses of other decisions' tags with `<id>`, adds `modified by <id>` to each decision that `<id>` modifies, marks an approved decision whose tag changed `revised`, and the approval guard accepts those tag edits.

- *Covers:* `TC-D113`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (the `modifies` and `modified by` clauses of a tag are repointed with the `see` clause, a repeated id in a clause is kept once, the other clauses are not touched; each decision named by the `modifies` clause of `<id>` gains `modified by <id>` when it lacks it), `src/dq_design/checks/approval.py` (the guard accepts a tag edit whose only change is such an id or the added `modified by <id>`, with `; revised <date>`)
  - Unit tests: `tests/test_checks.py` (`tc_d113_*`: `modified by` and `modifies` clauses naming an old id are repointed and a duplicate is merged; `supersedes`, `superseded by` and `settles` are untouched; a decision that `<id>` modifies gains `modified by <id>`; the guard accepts the edit and refuses a text edit on top of it or an id the clause does not name; a second run changes nothing; after the run `build --strict` reports no `modifies-mismatch` and no `cites-superseded` for a tag)
  - Manual: `docs/conventions.md` (what `consolidate` rewrites in a tag)
  - Docs: `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/decisions.md`, `CHANGELOG.md` (the `P-C120` entry)
- *Done when:*
  - after `consolidate` on a consolidation like the `TC-D27`, `TC-D28`, `TC-D33` trial of `P-C120`, the tags that named an old decision in a relation clause name the new one, and the unit tests pass
- *Implementation Item Dependencies:* `TC-I108`
- *Evidence:* `src/dq_design/consolidate.py` (`repoint_clauses`, `repoint_line`, `modified_by`, `consolidate_file`, `run`), `src/dq_design/checks/approval.py` (`_repointed_tag`, `_consolidation_tag_edit`, `_is_revision`, `approval_guard`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/decisions.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d113_*`) passes, and `check` on the trial reports no `modifies-mismatch`, `cites-superseded` or `tag-malformed`. A clause is rebuilt as `a, b and c` when an id in it changed.

### TC-I113 The `consolidate` command adds the reverse `modified by` to the consolidating decision

Summary: TC-I113 Status: done Blocked By: Desc: `dq-design consolidate <id>` adds `modified by <decision>` to the tag of `<id>` for each decision whose `modifies` clause it repointed to `<id>`, so that `modifies-mismatch` does not fire, and the approval guard accepts the added id.

- *Covers:* `TC-D114`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (the tag of `<id>` gains the decisions whose `modifies` clause was repointed to it, none twice), `src/dq_design/checks/approval.py` (the guard accepts the added `modified by` of a `<id>` that is approved at `HEAD`, backed by the `modifies` clause of the named decision)
  - Unit tests: `tests/test_checks.py` (`tc_d114_*`: a decision that said `modifies <old id>` is repointed and `<id>` gains `modified by` it; one already listed is not added twice; a second run changes nothing; `build --strict` reports no `modifies-mismatch` after the run; the guard accepts the addition for an approved `<id>` at `HEAD` and refuses an id no decision's clause backs)
  - Manual: `docs/conventions.md` (what `consolidate` adds to the tag of `<id>`)
  - Docs: `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/decisions.md`, `CHANGELOG.md` (the `P-C120` entry)
- *Done when:*
  - after `consolidate` on the `TC-D27`, `TC-D28`, `TC-D33` trial of `P-C120`, `build --strict` reports no `modifies-mismatch` for `TC-D34` and the new decision, and the unit tests pass
- *Implementation Item Dependencies:* `TC-I112`
- *Evidence:* `src/dq_design/consolidate.py` (`modifies_map`, `add_reverse_links`, `run`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/decisions.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d114_*`) passes, and `check` after the run reports no `modifies-mismatch`. The approval guard needed no change: the added `modified by` of a `<id>` approved at `HEAD` is the tag-only edit that `CX-D26` accepts (the named decision's `modifies` clause backs it), and `<id>` is not marked `revised`, since its text and the other clauses of its tag do not change.

### TC-I114 The `consolidate` command lists the citations whose clause number may now be wrong

Summary: TC-I114 Status: done Blocked By: Desc: `dq-design consolidate <id>` prints a "Clause numbers to review" list of the repointed citations that carry a clause number (`TC-D33 (2)`), so that the AI checks each against the numbering of the new decision.

- *Covers:* `TC-D115`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (a repointed citation followed by a parenthesised clause number or a list of them is collected with its file, line and old text, and printed after the repointed citations; nothing is printed when there is none; the files are not changed by the list)
  - Unit tests: `tests/test_checks.py` (`tc_d115_*`: `TC-D33 (2)` in a design file and in a source comment is listed; `TC-D33 (1), (2)` and `(2) to (6)` are listed once per citation; a citation without a number is not listed; a second run lists nothing; the files are the same as without the list)
  - Manual: `docs/conventions.md` (the report of `consolidate`)
  - Docs: `src/dq_design/skill/references/decisions.md` (the AI reviews each listed line against the new decision), `CHANGELOG.md` (the `P-C120` entry)
- *Done when:*
  - after `consolidate` on a consolidation like the `TC-D27`, `TC-D28`, `TC-D33` trial of `P-C120`, every citation of an old id followed by a clause number is listed, and the unit tests pass
- *Implementation Item Dependencies:* `TC-I113`
- *Evidence:* `src/dq_design/consolidate.py` (`CLAUSE_NUMBER`, `_eligible`, `clause_numbers`, `consolidate_file`, `run`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/decisions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d115_*`) passes. Re-run on the clone of the `TC-D27`, `TC-D28`, `TC-D33` trial, `consolidate` lists 12 repointed citations that kept a clause number (`TC-D33 (4), (5)`, `TC-D28 (2) to (6)`), and the files hold the same text as before the list existed.

### TC-I115 `check` and `build` report an added id that `next-id` did not reserve

Summary: TC-I115 Status: done Blocked By: Desc: `check` and `build` report `id-unreserved` for each id that the tree defines and the merge base with the default branch does not, when no reservation ref exists for it, and print the notice `ids-unchecked` when the reservations or the base cannot be read; nothing runs when `[ids] enabled = false`.

- *Covers:* `TC-D116`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (`id-unreserved` in `OTHER_KINDS`, the notice `ids-unchecked`, both with the comment `TC-D116`), `src/dq_design/ids.py` (the ids defined in the tree and not at the merge base of `HEAD` and the default branch of `[ids] remote`, uncommitted and untracked design files included; the reservations read with one `ls-remote`, or from the local refs when there is no remote, and only when an id was added), `src/dq_design/checks/` (the finding with the id, its file and line, and the message of `TC-D116` (6); the notice with the reason when the reservations or the base cannot be read; nothing when `[ids]` is switched off), `src/dq_design/cli.py` (the check runs in `check` and `build`)
  - Unit tests: `tests/test_checks.py` (`tc_d116_*`: an id added on a branch with no ref is reported; the same id reserved by `next-id` is not; an id that was already at the merge base is not; an uncommitted new file counts as added; a run that adds no id makes no `ls-remote`; an unreadable remote and a missing base print `ids-unchecked` and report no finding; a repository with no remote reads the local refs; `enabled = false` reports nothing; `disable_kinds` turns the finding off; the finding is an ordinary one for the baseline)
  - Manual: `docs/conventions.md` (the finding, the notice and what they need)
- *Done when:*
  - a record numbered by hand on a branch is reported by `check` and `build` before the merge, and one numbered with `next-id` is not
  - a run that cannot read the reservations passes and says so with `ids-unchecked`
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I110`
- *Evidence:* `src/dq_design/ids.py` (`tree_ids`, `unreserved`, `_all_reserved`, `_line_of`), `src/dq_design/git.py` (`default_branch_ref`, `merge_base`, `ids_defined_at`), `src/dq_design/config.py` (`id-unreserved` in `OTHER_KINDS`), `src/dq_design/cli.py` (the check runs after the cross-file checks, `ids-unchecked` joins the notices), `docs/conventions.md` and `src/dq_design/skill/references/conventions.md` ("The check for an id that `next-id` did not reserve"); `tests/test_checks.py` (`IdReservationCheckTests`, the `test_tc_d116_*` tests, the `id-unreserved` case in `CASES`) passes, and the full suite passes (906 tests). The fixture repositories switch the check off in their `dq-design.toml` (`build_base`, `write`), since their tests add ids by hand. The base is read from every Markdown file of the merge base, not only the docs folder, so a branch that moves the docs folder does not add every id.

### TC-I116 `next-id` failure text and the guides name the check

Summary: TC-I116 Status: done Blocked By: Desc: the error of `next-id` when the remote cannot be read or pushed to says to wait or to ask the user and never to number by looking at the tree, the guides and `docs/` say the same and say that `check` and `build` report an unreserved id, all left out when `[ids] enabled = false`, and `CHANGELOG.md` has the entry.

- *Covers:* `TC-D116`
- *Deliverables:*
  - Code: `src/dq_design/ids.py` (the one-line error of the exit 1 case), `src/dq_design/skill/guide.md`, `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md` and `src/dq_design/skill/references/decisions.md` (the sentences of `TC-D116` (8) and (9), each under `{{if.ids}}`)
  - Unit tests: `tests/test_checks.py` (`tc_d116_*`: the error names waiting or asking the user; the guides name the check and the outage rule by default and leave them out when `[ids] enabled = false`)
  - Manual: `docs/conventions.md` (when `next-id` fails, and the finding that catches a hand-numbered id)
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `TC-Q5`)
- *Done when:*
  - an agent that gets the `next-id` error is told not to number by hand
  - with the feature off, the guides and the error read as they did before this change
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I115`
- *Evidence:* `src/dq_design/cli.py` (`run_next_id` adds the hint to the first line of an exit 1 error), `src/dq_design/skill/guide.md`, `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/references/decisions.md` (each sentence under `{{if.ids}}`), `src/dq_design/skill/references/conventions.md` and `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d116_the_next_id_error_says_to_wait_or_ask_and_not_to_number_by_hand`, `test_tc_d116_the_guides_name_the_outage_rule_and_the_check_and_leave_them_out_when_switched_off`) passes.
### TC-I117 `show --rationale` and the guides carry the rationale and short-decision rules

Summary: TC-I117 Status: done Blocked By: Desc: `show` prints the rationale pointer line and, with `--rationale`, the file, and the guide and the stub carry only a short core of the short-decision rule while the references and the manual hold the wrapping, the numbered list, the limit, the rationale file and the request to shorten existing decisions.

- *Covers:* `TC-D117`, `TC-D118`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` and `src/dq_design/model/show.py` (the flag, the pointer line, the JSON key), `src/dq_design/skill/guide.md`, `src/dq_design/skill/SKILL.md` (and the copies in `skills/dq-design/`, `.agents/skills/dq-design/` and `.claude/skills/dq-design/`), `src/dq_design/skill/references/decisions.md`, `conventions.md` and `model-files.md`
  - Unit tests: `tests/test_checks.py` (`tc_d117_*`, `tc_d118_*`: the pointer line holding the path relative to the root, as the header's location is, `--rationale` with and without a file, the JSON key, `ready` unchanged, `guide.md` carries the core of `TC-D118` (1) and none of its detail (no limit, no check name, no mention of the bypass), the stub names `--rationale` and nothing else (2), `references/decisions.md` carries the detail of (3) and (4), including the numbered-list rule, and the text added to `guide.md` and `SKILL.md` stays under a size set in the test (5); and a decision with an indented `1.`, `2.` list parses as one decision, its text holds the points, and its HTML copy shows a list)
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`)
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C117`)
- *Done when:*
  - `show <id> --rationale` prints the decision and its file, and plain `show` prints only the pointer line
  - the guide says in a few sentences that a decision may be several lines and sends the reasoning to `rationale/<id>.md`, and `references/decisions.md` holds the limit, the check names, the numbered-list rule and how to shorten an existing decision
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I30`, `CX-I40`
- *Evidence:* `src/dq_design/cli.py` (the `--rationale` flag of `show`), `src/dq_design/model/show.py` (`_attach_rationale`, the pointer line, the `rationale` and `rationale_text` keys), `src/dq_design/skill/guide.md`, `src/dq_design/skill/SKILL.md` and its three installed copies, `src/dq_design/skill/references/decisions.md` ("Keeping a decision short"), `conventions.md`, `model-files.md`, `docs/conventions.md`, `docs/model-files.md`, `CHANGELOG.md`; `tests/test_checks.py` (`TcD117Tests`: `test_tc_d117_*`, `test_tc_d118_*`) passes.

### TC-I118 The `list` command prints one compact line per record

Summary: TC-I118 Status: done Blocked By: Desc: `dq-design list` prints one line per decision, question, research topic, implementation item, change or goal, filtered by kind, subsystem or status, with a count summary when no filter is given, and the guide, the stub and `measure` know it.

- *Covers:* `TC-D119`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (the subcommand and its flags), a new `src/dq_design/model/listing.py` (the lines and the JSON list, read through the model), `src/dq_design/skill/guide.md` and `SKILL.md` (and the installed copies), and the `measure` code (counts the output)
  - Unit tests: `tests/test_checks.py` (`tc_d119_*`: each filter, the 100-character cut, a superseded record left out and shown with `--history`, the count summary without a filter and `--all`, goals and changes, the JSON keys, the sort order, nothing written)
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`; a short "Listing records (`list`)" section)
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C122`)
- *Done when:*
  - `list --subsystem XX` prints the live records of the subsystem sorted by id, one line each
  - `list` with no filter prints counts and a hint, and `--all` prints every record
  - the guide and the stub say to run it before writing a decision, and `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/cli.py` (`run_list` and the flags of `list`), `src/dq_design/model/listing.py`, `src/dq_design/measure.py` (the `list` output), `src/dq_design/skill/guide.md`, `src/dq_design/skill/SKILL.md` and its three installed copies, `conventions.md` ("Listing records (`list`)"), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`ListTests`: `test_tc_d119_*`) passes.

### TC-I119 The `search` command finds records by topic

Summary: TC-I119 Status: done Blocked By: Desc: `dq-design search <terms>` prints the live records whose text matches, ranked, with id, status, file and line range and the matching line, and `measure` counts its output.

- *Covers:* `TC-D120`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (the subcommand and its flags), a new `src/dq_design/model/searching.py` (the matching, the ranking and the JSON list, read through the model), and the `measure` code (counts the output)
  - Unit tests: `tests/test_checks.py` (`tc_d120_*`: substring, `--word`, a quoted phrase, any-of with ranking, an id as a whole token, the defining record before the citing ones, a superseded record left out and shown with `--history`, a rationale hit, `--findings`, each filter, the limit, the JSON keys, nothing written)
  - Manual: none: `TC-I120` writes the "Searching records (`search`)" section of `docs/conventions.md`
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C123`)
- *Done when:*
  - `search supersed` finds the decisions that say `superseded`, and `search TC-D10` does not return `TC-D100`
  - `search <id>` prints the defining record and then the records that cite it
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I118`
- *Evidence:* `src/dq_design/cli.py` (`run_search` and the flags of `search`), `src/dq_design/model/searching.py`, `src/dq_design/measure.py` (the `search` output), `CHANGELOG.md`; `tests/test_checks.py` (`SearchTests`: `test_tc_d120_*`) passes.

### TC-I120 The skill, the guides and the conventions send an agent to `search` instead of `grep`

Summary: TC-I120 Status: done Blocked By: Desc: The stub, the guide, the references and the manual tell an AI agent to run `search` (and `show` and `list`) wherever the logs show it reaching for `grep`, `ls` or `cat` over the design, so the agent uses the command and not its own pipeline.

- *Covers:* `TC-D120`
- *Deliverables:*
  - Code: `src/dq_design/skill/SKILL.md` ("Quick read-only queries": when to run `search`, with `--kind`, `--subsystem`, `--status`, `--history` and `--findings`) and its three installed copies (`.agents/skills/dq-design`, `.claude/skills/dq-design`, `skills/dq-design`); `src/dq_design/skill/guide.md` ("Implementing the design" step 1 names `search` for an unknown id or a topic and `search <id>` for who cites it; "Update status and unblock dependents" says to run `search <id>` for the items whose `Blocked By` names it, replacing "Grep for every implementation item")
  - Manual: `src/dq_design/skill/references/decisions.md` ("Superseding a decision": `search <id>` finds the citers, a topic search finds the decisions that depend on it without citing it; "Taking on a change" and "Modifying part of a decision": search first), `conventions.md` and its twin `docs/conventions.md` (a short "Searching records (`search`)" section, which the tests hold equal); `design/README.md` or the project's `CLAUDE.md` rule that says not to `grep` the design, if one exists
  - Unit tests: `tests/test_checks.py` (`tc_d120_docs_*`: the guide, the stub and its installed copies name `search`, the guide no longer tells the agent to grep for dependents, and the bundled references equal `docs/`)
  - Tool: `tools/session_greps.py`, which reads a folder of session logs and prints the count of hand-written searches over `design/` by kind (id, outline, status, topic), as the P-C123 analysis did
  - Measure: `dq-design measure` shows the added size of the guide and the stub, which stays inside the budget of `P-C85` (`TC-D85`)
  - Docs: `CHANGELOG.md` (the entry of `TC-I119` names the guide change)
- *Done when:*
  - every place in the stub, the guide and the references that tells an agent to look something up in the design names the command to use (`show` by id, `list` by subsystem, `search` by topic or by who cites an id), and none tells it to `grep`, `ls` or `cat` the design
  - the three installed copies of the stub equal the bundled one
  - after a release, a sample of new session logs (the script that sorted the old ones, kept in `tools/`) shows the share of hand-written `grep` calls over `design/` that `search`, `show` and `list` replace; the number goes in this item's `Evidence`, and a share that stays high is raised as a new change
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I118`, `TC-I119`
- *Known gaps:*
  - The "after a release, sample new session logs" point of Done when cannot be met yet: no release holds the guide change, so there are no new logs to count. Run `python tools/session_greps.py <logs folder>` on the logs written after the release and put the share in this item's `Evidence`; raise a new change if the share of `grep` calls stays high. On the 1395 distinct searches over `design/` in the 161 logs of this repository now, by kind: id 641, outline 160, status 251, topic 343 (the baseline). [accepted: it needs a release first, and the parent decides whether a change tracks it]
- *Evidence:* `src/dq_design/skill/SKILL.md` and its installed copies in `.agents/skills/dq-design`, `.claude/skills/dq-design` and `skills/dq-design`, `src/dq_design/skill/guide.md` (step 1 names `search`, step 6 runs `search <id>`), `src/dq_design/skill/references/decisions.md`, `src/dq_design/skill/references/conventions.md` and `docs/conventions.md` ("Searching records (`search`)"), `tools/session_greps.py`, `CHANGELOG.md`; `tests/test_checks.py` (`SearchDocsTests`: `test_tc_d120_docs_*`) passes; `measure` shows the guide 441 bytes, the conventions reference 1477 bytes and the decisions reference 418 bytes larger (`design/token-baseline.json` rewritten; the size check is advice, `TC-D86`, and `P-C85` is rejected).

### TC-I121 `show`, `ready` and `list` print the title, and the guides say how to write one

Summary: TC-I121 Status: done Blocked By: Desc: `list` prints the title instead of the cut first sentence (keeping the fallback for an untitled record), `show` and `ready` print it, and the guide, the stub and the references say how to write a title.

- *Covers:* `TC-D121`
- *Deliverables:*
  - Code: `src/dq_design/model/listing.py` and `src/dq_design/model/show.py` (the title), the `ready` renderers, `src/dq_design/skill/guide.md`, `SKILL.md` (and the installed copies) and `references/decisions.md`, `conventions.md`, `model-files.md`
  - Unit tests: `tests/test_checks.py` (`tc_d121_*`: `list` prints the title, an untitled record falls back to the cut first sentence, `show` and `--brief` print it, `ready` uses it, the guide text stays small)
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`)
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C124`)
- *Done when:*
  - `list --subsystem XX` prints one title per record, and an untitled record still prints its first sentence
  - the guide tells an agent to write a title when it records a decision, question or research topic
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I31`
- *Evidence:* `src/dq_design/model/listing.py` (the title, with the first sentence for an untitled record), `src/dq_design/model/show.py` (header and `--brief`), `src/dq_design/model/docs.py` (the summary `ready` reads), `src/dq_design/skill/guide.md`, `SKILL.md` and its three installed copies, `references/decisions.md` ("Writing a title"), `conventions.md`, `model-files.md`, `docs/conventions.md`, `docs/model-files.md`, `CHANGELOG.md`; `tests/test_checks.py` (`TitlePrintTests`: `test_tc_d121_*`) passes.

### TC-I122 A model titles every existing decision, question and research topic

Summary: TC-I122 Status: done Blocked By: Desc: A model writes a title for each existing decision, question and research topic, one batch per subsystem for the user to review and commit, and the last batch turns the `titles` group on.

- *Covers:* `TC-D121`
- *Deliverables:*
  - Code: none: the design files of every subsystem (and their `archive.md`), and `dq-design.toml` (the `titles` group off before the first batch, on after the last)
  - Manual: `none: only the design files change`
  - Docs: none
- *Done when:*
  - each of the subsystems CR, CS, CX, MC, MI, OV, TR and TC has a batch with a title on every decision, question and research topic, and on the stub and the archive entry of each superseded decision, committed by the user with the bypass variable after review
  - a batch adds the title and changes nothing else in the text
  - the last batch turns the `titles` group on, and `build --strict` reports no `title-missing` or `title-too-long`
- *Implementation Item Dependencies:* `MI-I31`, `CX-I41`, `TC-I121`
- *Evidence:* the `design.md` and `archive.md` files of CR, CS, CX, MC, MI, OV, TR and TC (511 records titled, the stubs and archive entries of the superseded decisions included), `dq-design.toml` (the `titles = false` line removed); `build --strict` reports no `title-missing` or `title-too-long`, only `approved-text-changed` for the approved decisions, which the user commits with the bypass variable.

### TC-I123 `show` prints the text on the line after the title

Summary: TC-I123 Status: done Blocked By: Desc: `show` prints a titled decision, question or research topic with its title on its own line and the text after it, whatever the source form, and `--brief` and `--json` are unchanged.

- *Covers:* `TC-D122`
- *Deliverables:*
  - Code: `src/dq_design/model/show.py`
  - Unit tests: `tests/test_checks.py` (`tc_d122_*`: a one-line record and a two-line record print the same, `--brief` prints the title alone, `--json` is unchanged)
  - Manual: none: the layout of the `show` output is not described in a manual page
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C127`)
- *Done when:*
  - `show` prints the title and the text on separate lines for every titled record
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I121`
- *Evidence:* `src/dq_design/model/show.py` (`text_after_title`, used by `render_text`; `--brief` and `--json` untouched), `CHANGELOG.md`; `tests/test_checks.py` (`TitlePrintTests`: `test_tc_d122_*`) passes.

### TC-I124 Finishing a record reports the records that wait on it

Summary: TC-I124 Status: done Blocked By: Desc: The guide and the implement guides say to unblock every record that waits on a finished one, `start-work` and `end-work` name those records, and the `blocked-by-finished` message names the fix and prints first in the summary.

- *Covers:* `TC-D123`
- *Deliverables:*
  - Code: `src/dq_design/skill/guide.md`, `implement.md` and `implement-worktrees.md` (and the installed copies), the `start-work` and `end-work` code, `src/dq_design/checks/cross.py` (the message), the summary order of `build`
  - Unit tests: `tests/test_checks.py` (`tc_d123_*`: the last prompt of `start-work` names a waiting change and an item, nothing when none waits, `end-work` lists a record still blocked, the message names the fix, the finding comes first)
  - Manual: none: the guide texts are the manual
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C125`)
- *Done when:*
  - `start-work` and `end-work` name the records that wait on the target
  - the guide and both implement guides say to unblock them in the same commit, with the status each kind returns to
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/skill/guide.md` (step 6), `implement.md` and `implement-worktrees.md` ("End of the run"), `references/conventions.md` and `docs/conventions.md` (working rules), `src/dq_design/workrun.py` (`waiting_on`, the last prompt of `start-work`, the list of `end-work`), `src/dq_design/checks/cross.py` (the `blocked-by-finished` message), `src/dq_design/cli.py` (that finding printed first), `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d123_*`) passes.

### TC-I125 The implementer task and the guides say how to run the suite without background work

Summary: TC-I125 Status: done Blocked By: Desc: The `start-work` task and the implement guides tell a subagent to run the suite in the foreground and leave no background work running, and tell the parent to ignore a repeated report of a finished item.

- *Covers:* `TC-D124`
- *Deliverables:*
  - Code: `src/dq_design/workrun.py` (the line about the suite in the task text)
  - Docs: `src/dq_design/skill/implement.md` and the worktrees guide (the section that gives the task to a subagent), `CHANGELOG.md` (`TR-D5`, one entry for `P-C126`)
  - Unit tests: `tests/test_checks.py` (`tc_d124_*`: the printed task says foreground, a file for the output, no background command or monitor, and the fallback)
  - Manual: none: the task text is not described in a manual page
- *Done when:*
  - The printed task and both guides carry the new text
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/workrun.py` (the task line), `src/dq_design/skill/implement.md` and `implement-worktrees.md`, `tests/test_checks.py` (`test_tc_d124_the_task_says_to_run_the_suite_in_the_foreground`), `CHANGELOG.md` (the `P-C126` entry)

### TC-I126 The worktree guide serves one worktree per run, driven by the child

Summary: TC-I126 Status: done Blocked By: Desc: `skill --implement --worktrees`, its stub text and the recorded state describe one worktree per run that the child drives with `start-work` and `end-work`, with the parent only starting, relaying, merging and cleaning up.

- *Covers:* `TC-D125`
- *Deliverables:*
  - Code: `src/dq_design/skill/implement-worktrees.md` and the code that serves it, the stub text (`TC-D41`), the state recorded for the guide (`TC-D69`)
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C128`)
  - Unit tests: `tests/test_checks.py` (`tc_d125_*`: the served text has the one worktree, the child's steps, the `--commit` choice, the merge check and the cleanup)
  - Manual: none: the guide text is not described in a manual page
- *Done when:*
  - The served guide and the stub carry the new text and nothing of the item-by-item cycle
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/skill/implement-worktrees.md`, `worktrees-git.md` and `worktrees-orca.md` (the one worktree, the child's steps, the `--commit` answer, the merge check and the cleanup), `src/dq_design/workrun.py` (no worktree wording left in `start-work`), `src/dq_design/skill/references/conventions.md` and `docs/conventions.md`, `tests/test_checks.py` (`test_tc_d125_*`), `CHANGELOG.md` (the `P-C128` entry); the stub (`TC-D41`) and the state recorded for the guide (`TC-D69`) already said what `TC-D125` needs and are unchanged

### TC-I127 `next-id` reserves several numbers of several series in one call

Summary: TC-I127 Status: done Blocked By: Desc: `next-id` takes `SERIES[:COUNT]` arguments, builds the tree and reads each series once, reserves up to 100 numbers per call, and prints one id per line, with the ids already reserved when a later reservation fails.

- *Covers:* `TC-D126`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (`run_next_id` and its parser and help line), `src/dq_design/ids.py` (a function that reserves several numbers from one tree build and one read per series)
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C129`), the served guides and references that name `next-id` (`implement.md`, `implement-worktrees.md`, `decisions.md`, `conventions.md`, `guide.md`) and `docs/`
  - Unit tests: `tests/test_checks.py` (`tc_d126_*`: several numbers of one series, several series in the order given, the default count, a bad count, a repeated series and a total above 100 (exit 2, nothing reserved), a failure after the first reservation (the reserved ids printed, exit 1), and one tree build per call)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `next-id TC-D:3 TC-I:2` prints five ids and reserves five refs with one tree build
  - The guides tell an agent to number a whole change in one call
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/ids.py` (`parse_specs`, `next_ids`, `MAX_RESERVED`), `src/dq_design/cli.py` (`run_next_id`, the parser and the help line), `src/dq_design/skill/guide.md`, `implement.md`, `implement-worktrees.md` and `references/decisions.md` and `references/conventions.md`, `docs/conventions.md`, `CHANGELOG.md`, `tests/test_checks.py` (`NextIdTests`, `tc_d126_*`)

### TC-I128 The commands write the live file

Summary: TC-I128 Status: done Blocked By: Desc: `start-work`, each finished item, `end-work`, `next-id`, `claim` and `release` write `live-status.js` under a lock, prune merged entries, and `dq-design live refresh` does the prune alone.

- *Covers:* `TC-D127`
- *Deliverables:*
  - Code: `src/dq_design/live.py` (the lock, the read and write of the file, the pruning, the main worktree lookup), `src/dq_design/cli.py` (the calls from the commands and the `live refresh` command), `src/dq_design/config.py` (`[live]` with `enabled` and `stale_minutes`)
  - Unit tests: `tests/test_checks.py` (`tc_d127_*`: each event writes its entry, a worktree writes into the main worktree's folder, two writers lose no update, a stale lock is broken, an unreadable file is read as empty, merged and removed worktrees are pruned, a failed write leaves the exit status, `[live] enabled = false` writes nothing)
  - Manual: `docs/conventions.md` (the `[live]` settings and `live refresh`)
  - Docs: `CHANGELOG.md` (one entry for `P-C130`, `TR-D5`), the served guides that describe `start-work` and `end-work`
- *Done when:*
  - a run in a worktree changes `live-status.js` next to the main worktree's overview page at start, at each finished item and at the end
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/live.py`, `src/dq_design/cli.py` (`run_live`, `run_claim`, `run_next_id`, the `live` command), `src/dq_design/workrun.py` (`Run.live_started`, `live_done`, `live_end`), `src/dq_design/config.py` (`[live]`), `src/dq_design/skill/implement.md`, `src/dq_design/skill/references/conventions.md`, `docs/conventions.md`, `CHANGELOG.md`, `tests/test_checks.py` (`LiveStatusTests`, `LiveIdsTests`, `tc_d127_*`)

### TC-I129 Reserved and idle entries are dropped

Summary: TC-I129 Status: done Blocked By: Desc: each write of the live file and `live refresh` drop a `reserved` entry whose id is defined in the design of its worktree or of the main worktree, or that is older than `[live] stale_minutes`, and all the entries of a holder and branch with no started entry and none newer than `stale_minutes`, with one parse of each design per write however many ids `next-id` reserved.

- *Covers:* `TC-D128`
- *Deliverables:*
  - Code: `src/dq_design/live.py` (`prune` and the lookup of the defined ids), `src/dq_design/cli.py` if the call needs the roots
  - Unit tests: `tests/test_checks.py` (`tc_d128_*`: a reserved id that the worktree's design defines is dropped, one defined only in main is dropped, one defined nowhere stays until it is older than `stale_minutes` and is then dropped, a holder and branch with no started entry and nothing newer than `stale_minutes` loses its done, ended and aborted entries while one with a started entry loses none, a block of 70 reserved ids costs one parse per write, a design that cannot be parsed drops nothing, a started entry is never dropped by this rule)
  - Manual: none: the file and the page show less, nothing new to describe
  - Docs: `CHANGELOG.md` (one entry for `P-C130`)
- *Done when:*
  - an id reserved by `next-id` and then written into the design is gone from `live-status.js` at the next write or `live refresh`
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I128`
- *Evidence:* `src/dq_design/live.py` (`prune`, `_prune_idle`, `_defined_ids`, `_age_minutes`, `_write`), `src/dq_design/skill/references/conventions.md`, `docs/conventions.md`, `CHANGELOG.md`, `tests/test_checks.py` (`LiveStatusTests`, `tc_d128_*`)

### TC-I130 A child worktree is not muted

Summary: TC-I130 Status: done Blocked By: Desc: `worktree-setup --child` stops writing the permanent end-of-turn mute, the end-of-turn check deletes an old `mute-end-*` marker instead of honouring it, and the served worktree texts and the manual say `worktree-setup`.

- *Covers:* `TC-D129`
- *Deliverables:*
  - Code: `src/dq_design/worktree.py` (`setup`), `src/dq_design/notify.py` (`end_suppressed`, `skip_end`), `src/dq_design/cli.py` (the `--child` help), `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/worktrees-orca.md`, `src/dq_design/skill/worktrees-git.md`
  - Unit tests: `tests/test_checks.py` (`tc_d129_*`: `worktree-setup --child` writes no mute and prints no mute line, an end-of-turn send in that worktree is sent, an old `mute-end-*` marker is deleted and does not suppress, the one-turn `notify --skip-end` still suppresses once, a question and a permission prompt still notify); the `tc_d58_*` tests of the child mute are changed to match
  - Manual: `docs/conventions.md`
  - Docs: `CHANGELOG.md` (one entry for `P-C132`, saying that a finished child now notifies)
- *Done when:*
  - a child worktree sends its end-of-turn notification like any other session
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I47`
- *Evidence:* `src/dq_design/worktree.py` (`setup`), `src/dq_design/notify.py` (`skip_end`, `end_suppressed`), `src/dq_design/cli.py` (the `--child` help), `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/references/conventions.md`, `docs/conventions.md`, `CHANGELOG.md`, `tests/test_checks.py` (`tc_d129_*`, `tc_d58_skip_end_and_child_mute_leave_questions_and_permissions_active`, `tc_d51_a_child_sets_up_its_worktree_first`)

### TC-I131 The `consolidate` command holds back citations that carry a clause number

Summary: TC-I131 Status: done Blocked By: Desc: `dq-design consolidate <id>` repoints a bare id and leaves as written any citation with a clause number after or before the id, or a nearby word that may name a clause, so that no old clause number is carried to the new decision unchecked.

- *Covers:* `TC-D130`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (one function, `held_citation`, that says whether a citation is held: the number after the id, the number before the id with `of` or `in` and a run of ids, a weak signal within 40 characters in the same sentence; `repoint_line` leaves a held citation as written and repoints the bare ones of a run; the approval guard imports the same function, `CX-I46`)
  - Unit tests: `tests/test_checks.py` (`tc_d130_*`: every form of `TC-D130` (1) to (3) is held and left as written, in a design file and in a source comment; the lines of this repository that carry numbers, such as `(2) of TC-D78` and `rule 4 of MI-D43`, are held; in `A, B (2)` only `A` is repointed; a citation with no number and no signal is repointed; a held citation is still reported by `source-superseded-ref` and `cites-superseded`; a second run changes nothing)
  - Manual: `docs/conventions.md` (what `consolidate` holds back)
  - Docs: `src/dq_design/skill/references/conventions.md` (the contract: held citations, and that the rule is a heuristic)
- *Done when:*
  - `consolidate` never rewrites a citation that carries a clause number or a possible clause reference, and repoints every other citation as before
  - the unit tests pass
- *Implementation Item Dependencies:* `TC-I114`
- *Evidence:* `src/dq_design/consolidate.py` (`held_citation`, `_eligible`, `held_citations`, `repoint_line`, `run`; the approval guard reaches it through `repoint_line`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d130_*`) passes. The old "Clause numbers to review" list is now a plain "Held citations" list of the citations left as written, until `TC-I132` replaces it with blocks.

### TC-I132 The `consolidate` report lists each held citation as a block

Summary: TC-I132 Status: done Blocked By: Desc: `dq-design consolidate <id>` prints one block per held old id and number, with the old clause text, the numbered points of the new decision and each place that cites it, and a plain warning when code cannot extract a clause.

- *Covers:* `TC-D131`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (the old clause read from the archived decision, or from `design.md`, by the markers `(1)`, `(2)` in sequence or an indented `1.` list; the points of the new decision; the block, with the text cut at about 160 characters and `...`; the cannot-extract text and the "possible clause reference" heading; the block replaces the "Clause numbers to review" list)
  - Unit tests: `tests/test_checks.py` (`tc_d131_*`: a block for a run-in decision and for a `1.` list; one block for many places of one old id and number; the cannot-extract text for a decision with no points and for a number that is not in the sequence, and that it says the citation is not thereby correct; the weak-signal heading; the text is cut and the cut is shown)
  - Manual: `docs/conventions.md` (the report of `consolidate`)
  - Docs: `src/dq_design/skill/references/conventions.md`
- *Done when:*
  - after `consolidate`, each held citation is in a block that names its old clause or says that code could not extract it
  - the unit tests pass
- *Implementation Item Dependencies:* `TC-I131`
- *Evidence:* `src/dq_design/consolidate.py` (`numbers_in`, `held_numbers`, `held_citations`, `clause_points`, `decision_lines`, `print_held`, `run`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d131_*`) passes.

### TC-I133 The `consolidate` command lists the other files that name an old id

Summary: TC-I133 Status: done Blocked By: Desc: `dq-design consolidate <id>` searches every other text file that git lists for the old ids and lists the files and lines, never editing them, with a `[consolidate] ignore` setting for the paths to skip.

- *Covers:* `TC-D132`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (one pass over the files that git lists, tracked or untracked and not ignored, that the source scan and the design scan did not read; a file with a NUL byte or over 1 MB is skipped; the files `TC-D111` (2) leaves alone, a citation inside a history sentence and the `ignore` paths are skipped; one item per file with at most 10 lines), `src/dq_design/config.py` (the `[consolidate]` table, `ignore`, validated and in `--show-config`)
  - Unit tests: `tests/test_checks.py` (`tc_d132_*`: a script, a YAML file and a root README that name an old id are listed and not edited; a file already repointed by the scans is not listed; a history file, a binary file and an `ignore` path are skipped; a history sentence is skipped; a bad `ignore` value stops the run with the usual configuration error)
  - Manual: `docs/conventions.md` (the setting and the list)
  - Docs: `src/dq_design/skill/references/conventions.md` (the setting)
- *Done when:*
  - a stale id in a file that no scan reads is listed by `consolidate`, and a path in `ignore` is not
  - the unit tests pass
- *Implementation Item Dependencies:* `TC-I131`
- *Evidence:* `src/dq_design/consolidate.py` (`glob_regex`, `ignored`, `git_files`, `other_files`, `run`), `src/dq_design/config.py` (`[consolidate] ignore`, `consolidate_ignore`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d132_*`) passes.

### TC-I134 The `consolidate` output is the same on every run, with an exit code and a batch

Summary: TC-I134 Status: done Blocked By: Desc: `dq-design consolidate <id>` computes the outstanding work from the repository, prints the same sorted lists on every run, exits 0, 1 or 2, and shows a batch of 5 items with `--limit`, `--all` and a `[consolidate] batch` default.

- *Covers:* `TC-D133`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (the outstanding lists built from the state of the repository: held citations, other files, repeated rows and `Covers:` fields, collided test names; sorted by relative path, line and id; the batch, the subset lines at the start and the end, at most 10 places per item), `src/dq_design/cli.py` (`--limit`, `--all`, the exit code), `src/dq_design/config.py` (`[consolidate] batch`)
  - Unit tests: `tests/test_checks.py` (`tc_d133_*`: a second run prints the same lists as the first and no edits; the output is the same on a second tree with the files created in another order; exit 0, 1 and 2; `--limit` and `--all`; the subset line counts each list and the last line says to run the command again; the tests of `TC-D110` that assert exit 0 are changed)
  - Manual: `docs/conventions.md` (the exit code, the batch and the setting)
  - Docs: `src/dq_design/skill/references/conventions.md`
- *Done when:*
  - two runs on an unchanged tree print the same bytes, and the exit code is 1 while anything is outstanding
  - the unit tests pass
- *Implementation Item Dependencies:* `TC-I131`, `TC-I132` and `TC-I133`
- *Evidence:* `src/dq_design/consolidate.py` (`held_groups`, `sections`, `run`), `src/dq_design/cli.py` (`run_consolidate`, `--limit`, `--all`), `src/dq_design/config.py` (`[consolidate] batch`, `consolidate_batch`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d133_*`) passes.

### TC-I135 The consolidation guide and `skill --consolidate`

Summary: TC-I135 Status: done Blocked By: Desc: a reference `consolidating.md` holds the whole consolidation procedure for the AI, `skill --consolidate` prints it, and the guide, `decisions.md` and the output of `consolidate` point to it.

- *Covers:* `TC-D134`
- *Deliverables:*
  - Code: `src/dq_design/skill/references/consolidating.md` (the steps before the command, the lists of the report and what to do for each, the rule that a comment of a non-design file gets the new id and nothing else, the dropped-rule rule, the reading by hand, the finish), `src/dq_design/skill/__init__.py` (`REFERENCES`), `src/dq_design/skill/SKILL.md` (the list of references), `src/dq_design/cli.py` (`skill --consolidate`), `src/dq_design/skill/guide.md` (the line for superseding or consolidating a decision), `src/dq_design/skill/references/decisions.md` (the first sentence of "Superseding a decision" points to the guide and the long paragraph on `consolidate` is cut), the first and last lines of the output of `consolidate`
  - Unit tests: `tests/test_checks.py` (`tc_d134_*`: the reference is listed and loads; `skill --consolidate` prints the same text; `SKILL.md` and `guide.md` name it; the output of `consolidate` names it in its first and last lines)
  - Manual: `docs/conventions.md`
  - Docs: `CHANGELOG.md` (the one entry for `P-C136`, naming the held citations, the report, the search and its setting, the exit code, the batch, the guard rule and the guide); the installed copies of the stub in this repository follow `SKILL.md` (`TC-D118` (2))
- *Done when:*
  - an AI that runs `dq-design skill --consolidate` reads the whole procedure, and the guide and `decisions.md` lead to it
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I134`
- *Evidence:* `src/dq_design/skill/references/consolidating.md`, `src/dq_design/skill/__init__.py` (`REFERENCES`), `src/dq_design/skill/SKILL.md`, `src/dq_design/cli.py` (`--consolidate`), `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/decisions.md`, `src/dq_design/consolidate.py` (`GUIDE_LINE`, `run`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`TcD134Tests.test_tc_d134_*`, `TcD110Tests.test_tc_d134_*`) passes.

### TC-I136 The `consolidate` command leaves history files alone

Summary: TC-I136 Status: done Blocked By: Desc: `dq-design consolidate <id>` neither edits nor lists the files that match `[consolidate] history_files`, whose default is the root `CHANGELOG.md`.

- *Covers:* `TC-D135`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (`[consolidate] history_files`, default `["CHANGELOG.md"]`, a list the project sets replaces it, entries validated as those of `ignore`, shown by `--show-config`, property `consolidate_history_files`), `src/dq_design/consolidate.py` (the files that match are left out of `_doc_files`, `_source_files` and `other_files`, with the glob syntax of `ignore`)
  - Unit tests: `tests/test_checks.py` (`tc_d135_*`: a root `CHANGELOG.md` that names an old id is neither edited nor listed and the run exits 0; a file a project adds to the list is skipped in the design tree, the sources and the other files; a list the project sets replaces the default, so the root `CHANGELOG.md` is then listed; a script or config that names an old id is still listed; `ignore` set alone keeps the default history file; a bad entry stops the run with the usual configuration error; `--show-config` prints the setting)
  - Manual: `docs/conventions.md` (the setting and the default)
  - Docs: `src/dq_design/skill/references/conventions.md` and `src/dq_design/skill/references/consolidating.md` (the setting, and that the list of other files no longer holds a history file), `CHANGELOG.md` (the one entry for `P-C137`, naming the setting and that the root `CHANGELOG.md` is no longer listed)
- *Done when:*
  - a consolidation of a project with a root `CHANGELOG.md` that names an old id exits 0 with nothing listed for it
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I133`
- *Evidence:* `src/dq_design/config.py` (`[consolidate] history_files`, `consolidate_history_files`), `src/dq_design/consolidate.py` (`run`, `other_files`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/consolidating.md`, `CHANGELOG.md`; `tests/test_checks.py` (`TcD110Tests.test_tc_d135_*`) passes.

### TC-I137 The messages and help texts of the tool say which kind "item" means

Summary: TC-I137 Status: done Blocked By: Desc: the strings of the tool (help, messages of the checks, the text of the commands) use "implementation item" where they mean one kind and "design record item" for a decision, question or research topic.

- *Covers:* `MI-D58`
- *Deliverables:*
  - Code: the strings of `src/dq_design/**/*.py` that print "item" or "items" (`cli.py`, `config.py`, `checks/cross.py`, `model/ready.py`, `output/ready.py`, `workrun.py`, `output/html.py`, `agent_hooks.py`, `consolidate.py`, `claims.py` and the rest), each reviewed and reworded where one kind is meant
  - Unit tests: `tests/test_checks.py` (`mi_d58_*`: the messages that named an implementation item as "item" now say so)
  - Manual: `docs/conventions.md`
  - Docs: `CHANGELOG.md` (the one entry for `P-C140`)
- *Done when:*
  - every message and help line that meant one kind names it
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/cli.py`, `checks/cross.py`, `item_grammar.py`, `initq.py`, `model/build.py`, `output/ready.py`, `output/html.py`, `output/markdown.py`, `output/__init__.py`, `skill/__init__.py`, `workrun.py` (the strings), `src/dq_design/skill/implement.md`, `docs/conventions.md` and its reference copy, `CHANGELOG.md`; `tests/test_checks.py` (`test_mi_d58_*`) passes.

### TC-I138 The kind of an implementation item is `implementation` in filters and output

Summary: TC-I138 Status: done Blocked By: Desc: `--kind implementation` in `list`, `search` and `ready` (with `item` still accepted), and `"kind": "implementation"` in the JSON output and the live status file.

- *Covers:* `TC-D136`
- *Deliverables:*
  - Code: `src/dq_design/model/listing.py` (`KINDS`, `PLURAL`, `LETTER_KIND`), `src/dq_design/model/ready.py`, `src/dq_design/model/show.py`, `src/dq_design/output/ready.py`, `src/dq_design/cli.py` (the `--kind` choices and the `item` alias), `src/dq_design/workrun.py` (`HAND_OFF_KINDS`), `src/dq_design/claims.py` (`KINDS`, `FINISHED`, and a stored old kind read as the new one), the writer of `live-status.js`
  - Unit tests: `tests/test_checks.py` (`tc_d136_*`: `--kind implementation` and `--kind item` give the same output, help names only the new value, the JSON of `list`, `search`, `show` and `ready` and `live-status.js` carry `implementation`, a claim made with the old kind is still read)
  - Manual: `docs/conventions.md` (the filters of `list`, `search` and `ready`, and the JSON kind)
  - Docs: `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/guide.md`, `src/dq_design/skill/SKILL.md` and its copies (the `--kind` lists), `CHANGELOG.md` (the one entry for `P-C140`, naming the value, the JSON output and the alias, `TR-D5`)
- *Done when:*
  - `--kind implementation` and the old `--kind item` select the same records, and no output names the kind `item`
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/model/listing.py`, `model/ready.py`, `model/show.py`, `output/ready.py`, `cli.py`, `workrun.py`, `claims.py`, `docs/conventions.md` and its reference copy, `src/dq_design/skill/guide.md`, `SKILL.md` and its copies, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d136_*`) passes. `live-status.js` holds no kind, so its writer needed no change.

### TC-I139 The template conditions say `commit-per-implementation-item`

Summary: TC-I139 Status: done Blocked By: Desc: the conditions `commit-per-item` and `no-commit-per-item` of the bundled templates become `commit-per-implementation-item` and `no-commit-per-implementation-item`.

- *Covers:* `TC-D136`
- *Deliverables:*
  - Code: `src/dq_design/skill/__init__.py` (the two condition keys), `src/dq_design/skill/guide.md`, `implement.md` and `implement-worktrees.md` (the `{{if.*}}` lines)
  - Unit tests: `tests/test_checks.py` (`tc_d136_*`: the rendered guide and implement text with the setting on and off is unchanged, and the old condition names are gone)
  - Manual: `docs/conventions.md` (only if it names the conditions)
  - Docs: `CHANGELOG.md` (covered by the entry for `P-C140`)
- *Done when:*
  - the rendered text is the same as before, with the new condition names in the templates
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/skill/__init__.py`, `guide.md`, `implement.md`, `implement-worktrees.md`; `tests/test_checks.py` (`test_tc_d136_the_template_conditions_say_implementation_item_and_the_old_names_are_gone`) passes. `docs/conventions.md` does not name the conditions; no `CHANGELOG.md` change, the rename shows in no user text.

### TC-I140 The finding kinds that say "item" are renamed

Summary: TC-I140 Status: done Blocked By: Desc: `item-malformed`, `item-summary`, `item-deviations`, `item-evidence`, `item-manual`, `coverage-unknown-item` and `item-line-malformed` are renamed as `TC-D137` says.

- *Covers:* `TC-D137`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (`OTHER_KINDS`, `CHECK_GROUPS`), `src/dq_design/checks/cross.py`, `src/dq_design/model/impl.py`, `src/dq_design/model/docs.py`, `src/dq_design/checks/source.py` and every other place that writes or tests a renamed kind, and the messages that name one
  - Unit tests: `tests/test_checks.py` (`tc_d137_*`: each renamed kind is reported under the new name in the case that reported the old one; the fixture baselines and the config that name a kind are updated)
  - Manual: `docs/conventions.md` and `docs/model-files.md` (the names in the finding lists)
  - Docs: `src/dq_design/skill/guide.md`, `references/*.md` and `SKILL.md` and its copies (the names), `design/design-baseline.txt` (regenerated with `baseline update` only if it holds a renamed kind), `CHANGELOG.md` (the one entry for `P-C140`, listing every rename, `TR-D5`)
- *Done when:*
  - no finding is reported under an old name, and the new names are in `config.py`, the messages, the docs and the tests
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/config.py` (`OTHER_KINDS`, `CHECK_GROUPS`), `src/dq_design/checks/cross.py`, `src/dq_design/model/docs.py`, `src/dq_design/model/impl.py`, `src/dq_design/tag_grammar.py`, `docs/conventions.md`, `docs/model-files.md`, `src/dq_design/skill/guide.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d137_*` and the renamed kinds in the case table) passes.

### TC-I141 The old finding kind names are still read

Summary: TC-I141 Status: done Blocked By: Desc: a baseline or a `[checks]` setting that names an old finding kind is read as the new kind, and `baseline update` writes the new names.

- *Covers:* `TC-D138`
- *Deliverables:*
  - Code: `src/dq_design/checks/baseline.py` (reading and writing the kind), `src/dq_design/config.py` (the old names read as the new in `[checks]`, and `--show-config`)
  - Unit tests: `tests/test_checks.py` (`tc_d138_*`: a baseline with an old kind tolerates the finding under its new name, `baseline update` rewrites the names, a `[checks]` setting with an old kind disables the new kind, the output names only the new kind)
  - Manual: `docs/conventions.md` (the aliases)
  - Docs: `CHANGELOG.md` (covered by the entry for `P-C140`)
- *Done when:*
  - a project with an old baseline and an old `[checks]` setting checks clean after taking the release
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I140`
- *Evidence:* `src/dq_design/config.py` (`RENAMED_KINDS`, read in `disable_kinds`), `src/dq_design/checks/baseline.py` (`renamed_line`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_tc_d138_*`) passes.

### TC-I143 The modified by clause carries points and the guard accepts it

Summary: TC-I143 Status: done Blocked By: Desc: The `modified by` that the tool adds to a base mirrors the `modifies` entry with its points, an equal one is left alone and a different one is reported, and the guard accepts that tag-only edit.

- *Covers:* `TC-D139` (1, 3)
- *Deliverables:*
  - Code: `src/dq_design/tag_grammar.py` (`add_modified_by` writes the entry with the points of the `modifies` entry, leaves an equal one alone and is idempotent), `src/dq_design/checks/cross.py` (`modifies-mismatch` compares points), `src/dq_design/checks/approval.py` (the guard compares the points with those of the `modifies` entry on the other side)
  - Unit tests: `tests/test_checks.py` (`tc_d139_*`)
  - Manual: none (`MI-I44` writes the text)
- *Done when:*
  - `TC-D139` (1): a base gains `modified by <id> on (points)` for a `modifies` entry with points, and a bare `modified by <id>` for a bare entry.
  - `TC-D139` (1): an existing `modified by <id>` that equals the `modifies` entry is left alone and a second run changes nothing; one that differs is not rewritten and `modifies-mismatch` reports the points that disagree.
  - `TC-D139` (3): the guard accepts that edit, and refuses a `modified by` whose points differ from those of the `modifies` entry with `approved-text-changed`.
- *Implementation Item Dependencies:* `MI-I41`, `MI-I43`
- *Evidence:* `src/dq_design/tag_grammar.py` (`add_modified_by`), `src/dq_design/model/docs.py` (`modifies_points`, `modified_by_points`), `src/dq_design/checks/cross.py` (`modifies-mismatch`), `src/dq_design/checks/approval.py` (`_mod_points`, `_tag_edit_ok`, `_unbacked_modification`); `tests/test_checks.py` (`test_tc_d139_*`) passes.

### TC-I144 Consolidate holds back an entry with points and migrate tags keeps it

Summary: TC-I144 Status: done Blocked By: Desc: `consolidate` repoints a bare id as before and holds an entry that carries points, reported as a block, and `migrate tags` keeps points and the `on` form.

- *Covers:* `TC-D139` (2, 4)
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (an entry with points is held as `TC-D130` holds a numbered citation, and reported as a block of `TC-D131`), `src/dq_design/migrate_tags.py`
  - Unit tests: `tests/test_checks.py` (`tc_d139_*`)
  - Manual: none (`MI-I44` writes the text)
- *Done when:*
  - `TC-D139` (2): a bare id in `modifies`, `modified by` and `see` is repointed as before, and an entry with points stays as written and is listed as a block.
  - `TC-D139` (2): a held entry is still reported by `cites-superseded`, and a second run changes nothing.
  - `TC-D139` (4): `migrate tags` keeps points and the `on` form, and a second run changes nothing.
- *Implementation Item Dependencies:* `TC-I143`
- *Evidence:* `src/dq_design/consolidate.py` (`held_tag_entries`, `modifies_points`, `add_reverse_links` and `consolidate_file` pass the points of the `modifies` entry to `add_modified_by`); `src/dq_design/migrate_tags.py` needed no change (an old `extends` has no points, and a tag already in the new form passes through as written); `tests/test_checks.py` (`test_tc_d139_*`) passes.

### TC-I145 Consolidate merges a repeated cover

Summary: TC-I145 Status: done Blocked By: Desc: `consolidate` merges the entries of a `Covers:` or `Builds On:` field that name the new decision more than once, joining their points, and lists only Coverage rows as repeated.

- *Covers:* `TC-D140`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (the merge of the entries, a bare entry absorbing entries with points, held entries left alone, the report lines and the list of `TC-D111` (3) cut to rows)
  - Unit tests: `tests/test_checks.py` (`tc_d140_*`)
  - Manual: none (`MI-I44` writes the text)
- *Done when:*
  - `TC-D140` (1): two bare entries become one, entries with points become one with each number once and in order, and a bare entry with an entry with points becomes the bare one.
  - `TC-D140` (2): an entry with points to a superseded decision stays as written and is never merged with an entry of `<id>`.
  - `TC-D140` (3): each merge is printed as file, line, old field and new field, a second run changes nothing, and only Coverage rows are listed as repeated.
  - `TC-D140` (4): the text around the entries is unchanged and the report says to reread `Done when` and `Deliverables`.
- *Implementation Item Dependencies:* `MI-I41`
- *Evidence:* `src/dq_design/consolidate.py` (`merge_field` merges the entries of the new id in a `Covers:` or `Builds On:` field that the run repointed, `consolidate_file` returns the merges and `run` prints each with the reread line, `repeated_rows` lists only Coverage rows); `src/dq_design/skill/references/consolidating.md` and `conventions.md` (with `docs/conventions.md`) no longer say that the list holds `Covers:` fields; `tests/test_checks.py` (`test_tc_d140_*`) passes.

### TC-I146 The project state file is read and written

Summary: TC-I146 Status: done Blocked By: Desc: a module reads, validates and writes `.dq-design-state.toml` at the project root, with `version`, `target` and `done`.

- *Covers:* `TC-D141`
- *Deliverables:*
  - Code: `src/dq_design/project_state.py` (read, validate and write the file; a missing file is unversioned, read as 0.3.9; a write is atomic and keeps LF line endings)
  - Unit tests: `tests/test_checks.py` (`tc_d141_*`: the place is the project root whatever `[layout]` says; a missing file reads as 0.3.9; `target` and `done` are read and written; a file that is not valid TOML or holds another key is reported; no date is written)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - the module finds the file from the root alone, with no settings read
  - a second write of the same content changes nothing
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/project_state.py` (`read`, `write`, `render`, `state_path`, `release_key`); `tests/test_checks.py` (`ProjectStateTests`, `test_tc_d141_*`) passes.

### TC-I147 The running version is one constant

Summary: TC-I147 Status: done Blocked By: Desc: `__version__` is the one version, `pyproject.toml` reads it, and `DQ_DESIGN_VERSION` overrides it for the gate and `init`.

- *Covers:* `TC-D142`
- *Deliverables:*
  - Code: `src/dq_design/__init__.py` (`__version__`; `package_version()` returns it or the override), `pyproject.toml` (a dynamic version read from the constant), `src/dq_design/skill/__init__.py` (the stub stamp reads it)
  - Unit tests: `tests/test_checks.py` (`tc_d142_*`: `-V`, `--show-config` and the `skill` header print the constant; the override changes all three; an installed package needs no metadata)
  - Docs: `RELEASE-INSTRUCTIONS.md` (one place to bump; no reinstall step; this repository's own stub copies are refreshed by `init`, the published `skills/dq-design/SKILL.md` is edited by hand)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - `pip install -e .` and a run from `src/` print the same version, with no `dev`
  - the override is read by `package_version()` and by nothing else
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/__init__.py` (`__version__`, `package_version`), `pyproject.toml` (dynamic version), `src/dq_design/output/html.py` (`tool_origin` reads the constant), `RELEASE-INSTRUCTIONS.md`, `CLAUDE.md`; `tests/test_checks.py` (`RunningVersionTests`, `test_tc_d142_*`) passes.

### TC-I148 Every command checks the project's version first

Summary: TC-I148 Status: done Blocked By: Desc: before any settings are read, a command is refused with exit code 3 when the state file does not match the running version, except the commands that are not gated.

- *Covers:* `TC-D143`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (the gate, run after the arguments are parsed and before the settings are loaded; the numeric comparison of dotted releases; the two messages)
  - Unit tests: `tests/test_checks.py` (`tc_d143_*`: no file, an older `version`, a newer `version` with the minimum version named, an unreadable `version`; exit code 3 each; `init`, `--version`, `--help`, `skill`, `agent-hook` and `notify` pass; `0.3.10` is after `0.3.9`; a broken `dq-design.toml` does not stop the gate from refusing)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - every gated command prints one message naming `dq-design init` or the minimum tool version, and exits 3
  - the fixture projects of the tests hold a state file at the running version
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I146`, `TC-I147`
- *Evidence:* `src/dq_design/cli.py` (`_gate`, `UNGATED_COMMANDS`, `GATE_EXIT`, run first in `_run`), `.dq-design-state.toml` at this repository's root (`version = "0.3.17"`, written by `project_state.write`); `tests/test_checks.py` (`GateTests`, `test_tc_d143_*`, and `tools/perf.py` writes one into a generated project; the shared helper `write` is the one place that gives a fixture project a state file at the running version, when its `dq-design.toml` is written, so tests that merge later and run commands on fixtures need nothing of their own) passes.

### TC-I149 `init` migrates, with Migration Steps

Summary: TC-I149 Status: done Blocked By: Desc: `init` on an existing project lists the pending Migration Steps, runs the automatic fixes, prints the manual ones, records progress in the state file and ends by running `check`.

- *Covers:* `TC-D144`, `TC-D145`
- *Deliverables:*
  - Code: `src/dq_design/migration.py` (the registry and the definition of a Migration Step with its optional check and fix), `src/dq_design/cli.py` (`init` migrating, `--done <migration-step-id>`), `src/dq_design/config.py` (the lenient read of `init`: unknown keys and invalid values take the default and are reported, a TOML syntax error stops it)
  - Unit tests: `tests/test_checks.py` (`tc_d144_*`, `tc_d145_*`: a pending step is listed in order; an automatic fix is followed by its check; a manual step is printed; `--done` records a step with no check; `target` and `done` survive an interrupted run; a clean run writes `version` and removes `target` and `done`; exit 0 clean and 1 otherwise; a syntax error stops with exit 2; an unknown key is reported and the default used; the summary of `check` is printed last and never delays the state update; `DQ_DESIGN_VERSION` acts as the running version)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - the flow works on a fixture project at an older version with a test step of each kind (automatic, manual with a check, manual with none)
  - a new project is scaffolded as before and gets a state file at the running version
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I146`, `TC-I147`
- *Evidence:* `src/dq_design/migration.py` (`Step`, `Context`, `STEPS`, `migrate`), `src/dq_design/cli.py` (`run_init` chooses migrating for a design tree whose state file is missing, unreadable, at another version or holds `target`, or when `--done` is given; `run_migrate_project`; `--done`; a new project gets its state file from `run_init`), `src/dq_design/config.py` (`load_lenient`, `ConfigSyntaxError`); `tests/test_checks.py` (`MigrationTests`, `test_tc_d144_*`, `test_tc_d145_*`) passes. A project already at the running version keeps the earlier job of `init` (`TC-D32`, `TC-D33`: the questions of new answers, the missing files). `STEPS` is empty: the two built-in steps are `TC-I150`.

### TC-I150 The built-in Migration Steps

Summary: TC-I150 Status: done Blocked By: Desc: creating the state file of an unversioned project and refreshing the stamped skill stubs are Migration Steps of every release, and the stale-stub warning goes.

- *Covers:* `TC-D145`, `TC-D147`
- *Deliverables:*
  - Code: `src/dq_design/migration.py` (the two built-in steps), `src/dq_design/skill/__init__.py` (`find_stale_stubs` becomes the check of the refresh step and `format_stale_stub_warnings` and the message of `check` are removed)
  - Unit tests: `tests/test_checks.py` (`tc_d145_*`, `tc_d147_*`: an unversioned project gets its file; a stale stub is refreshed and a current one is left; no "skill stub is out of date" note is printed)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - `init` on a project with stale stubs leaves them at the running version and the project at the running version
  - no code path prints the stale-stub note
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I149`
- *Evidence:* `src/dq_design/migration.py` (`STEPS`: `state-file` and `skill-stubs`, both of every release, each with a check and an automatic fix), `src/dq_design/skill/__init__.py` (`find_stale_stubs` is the check of `skill-stubs`; `format_stale_stub_warnings` is gone), `src/dq_design/cli.py` (`_warn_stale_stubs` and its two calls are gone); `tests/test_checks.py` (`MigrationTests`, `test_tc_d145_*`, `test_tc_d147_*`; `test_tc_d13_skill_stub_version_stamping_and_staleness_check` now asserts no note) passes

### TC-I151 The Migration Step for old tag spellings

Summary: TC-I151 Status: done Blocked By: Desc: the step `tag-spellings` finds an old spelling of a tag, a change, a goal or an implementation item and makes the rewrite of `migrate tags`.

- *Covers:* `TC-D146`, `TC-D147`
- *Deliverables:*
  - Code: `src/dq_design/migrate_tags.py` (the rewrite becomes the fix and the list of what it cannot rewrite becomes the instructions), `src/dq_design/migration.py` (the check: an old spelling exists; the refusal to write over uncommitted changes to the files it would touch)
  - Unit tests: `tests/test_checks.py` (`tc_d146_*`: the existing `migrate tags` cases run as the step; a clean project is clean; a second run changes nothing; the lines it cannot rewrite are listed with file, line and reason)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - every case the tests of `migrate tags` cover is covered by the step
  - the approval guard accepts the rewrite of an approved decision's tag with no bypass variable
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I149`
- *Evidence:* `src/dq_design/migration.py` (`tag-spellings`, release `0.3.17`: the check lists each file the rewrite would change and each line it cannot rewrite with file, line and reason; the fix refuses to write over uncommitted changes to the files it would touch and otherwise writes the rewrite; `migrate` prints the instructions of a step that is still found after its fix), `src/dq_design/migrate_tags.py` (`write_plan` and `uncommitted` are shared by the command and the step; the command stays until `TC-I157`); `tests/test_checks.py` (`MigrationTests`, `test_tc_d146_tag_spellings_*`, `test_tc_d147_tag_spellings_*`) passes

### TC-I152 The Migration Step for removed settings

Summary: TC-I152 Status: done Blocked By: Desc: the step `removed-settings` finds a removed `[ids]` letter, `[status.<kind>]` table or `[goals] word` in `dq-design.toml` and removes it when it equals the default.

- *Covers:* `TC-D146`
- *Deliverables:*
  - Code: `src/dq_design/migration.py` (the check reads the file as it is, the fix removes the keys whose value is the default and leaves the rest as manual instructions)
  - Unit tests: `tests/test_checks.py` (`tc_d146_*`: each removed key found; a default value removed; a non-default value left and reported as manual; a project that never set them is clean)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - a project that sets the removed keys reaches `init` and ends clean or with only the manual instruction
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I149`
- *Evidence:* `src/dq_design/migration.py` (`removed-settings` of release 0.3.10: the check reads `dq-design.toml` as it is and finds each `[ids]` letter, `[status.<kind>]` table and `[goals] word`; the fix removes, line by line, those equal to the old default and leaves a value of the project's own, which the check then reports as manual); `tests/test_checks.py` (`MigrationTests`, `test_tc_d146_*`) passes

### TC-I153 The Migration Step for agent hooks

Summary: TC-I153 Status: done Blocked By: Desc: the step `agent-hooks` finds hook files without `SubagentStart` or `PostToolUseShow`, or a launcher that differs from the bundled one, and rewrites them.

- *Covers:* `TC-D146`
- *Deliverables:*
  - Code: `src/dq_design/agent_hooks.py` (a check of the installed hooks and launcher, reusing the writer of `init --agent-hooks`), `src/dq_design/migration.py`
  - Unit tests: `tests/test_checks.py` (`tc_d146_*`: a project without hooks is clean; one with the old launcher or a missing event is found and fixed; a second run changes nothing)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - a project that ran `init --agent-hooks` on 0.3.10 ends with the launcher and every event of the running release
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I149`
- *Evidence:* `src/dq_design/agent_hooks.py` (`stale` finds, for each agent with a launcher copy, a launcher that differs from the bundled one, a Claude Code event or `PostToolUseShow` hook the settings lack, a missing OpenCode plugin or Antigravity entry; `refresh` rewrites the launchers and calls the writer of `init --agent-hooks`); `src/dq_design/migration.py` (`agent-hooks` of release 0.3.11); `tests/test_checks.py` (`MigrationTests`, `test_tc_d146_*` hooks cases) passes

### TC-I154 The Migration Step for the CI workflow

Summary: TC-I154 Status: done Blocked By: Desc: the step `ci-workflow` finds a generated `design-site.yml` pinned to an older release and regenerates it.

- *Covers:* `TC-D146`
- *Deliverables:*
  - Code: `src/dq_design/ci_workflow.py` (the check is the `workflow-pin-old` test, the fix is the writer of `init --ci github --force` with the options the file records), `src/dq_design/migration.py`
  - Unit tests: `tests/test_checks.py` (`tc_d146_*`: no workflow is clean; an older pin is found and regenerated; `--public` and `--from-source` files keep their form)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - a project with an older workflow ends with the pin of the running release
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I149`
- *Evidence:* `src/dq_design/ci_workflow.py` (`stale` finds a workflow this tool generated whose pin is older than the running release, and is clean for no file, a file not generated by the tool, a `--from-source` file and a running tool that is not a release; `refresh` regenerates it with the writer of `init --ci github --force`, keeping the Pages deployment when the file has one); `src/dq_design/migration.py` (`ci-workflow` of release 0.3.10); `tests/test_checks.py` (`MigrationTests`, `test_tc_d146_*` workflow cases) passes

### TC-I155 The Migration Step for superseded decisions

Summary: TC-I155 Status: done Blocked By: Desc: the step `archive-superseded` finds the finding `decision-unarchived` and runs `dq-design archive`, after asking when the project baselined it.

- *Covers:* `TC-D146`
- *Deliverables:*
  - Code: `src/dq_design/migration.py` (the check is the finding; the fix calls the archive command; when `design-baseline.txt` holds the finding the step is manual and says to ask the user)
  - Unit tests: `tests/test_checks.py` (`tc_d146_*`: a superseded decision in `design.md` is found and archived; a baselined finding is left and reported; the approval guard accepts the move)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - a project with superseded decisions in `design.md` ends with none, and a second run changes nothing
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I149`
- *Evidence:* `src/dq_design/migration.py` (`archive-superseded` of release 0.3.12: the check lists each superseded decision whose text is still in a `design.md`, and for one that `design-baseline.txt` holds as `decision-unarchived` it says to ask the user; the fix archives the others and leaves the baselined one, so the step stays pending); `src/dq_design/archive_move.py` (`unarchived`, and `archive_file` takes the ids to skip); `tests/test_checks.py` (`MigrationTests`, `test_tc_d146_*` archive cases) passes

### TC-I156 The Migration Step for renamed finding kinds

Summary: TC-I156 Status: done Blocked By: Desc: the step `renamed-finding-kinds` finds an old kind name in `[checks]` or `design-baseline.txt` and writes the new name.

- *Covers:* `TC-D146`
- *Deliverables:*
  - Code: `src/dq_design/migration.py` (the check uses `RENAMED_KINDS`; the fix rewrites `dq-design.toml` and `design-baseline.txt`)
  - Unit tests: `tests/test_checks.py` (`tc_d146_*`: each old name found in each file and rewritten; a project with none is clean)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - a project with an old name in either file ends with the new name, and a second run changes nothing
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I149`
- *Evidence:* `src/dq_design/migration.py` (`renamed-finding-kinds` of release 0.3.18: the check reads `[checks] disable_kinds` of `dq-design.toml` as written and the lines of the baseline file, against `RENAMED_KINDS`; the fix rewrites the names in place with `renamed_line` of `checks/baseline.py` for the baseline and keeps the comments and the rest of the toml); `tests/test_checks.py` (`MigrationTests`, `test_tc_d146_*` renamed-kind cases) passes

### TC-I157 The command `migrate tags` is removed

Summary: TC-I157 Status: done Blocked By: Desc: the command, its help and every message, reference and guide line that names it are gone or name `dq-design init`.

- *Covers:* `TC-D147`
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (the command, its options and its help), `src/dq_design/tag_grammar.py` and `src/dq_design/checks/approval.py` (the messages that name it), the messages of the checks that reject an old spelling
  - Unit tests: `tests/test_checks.py` (`tc_d147_*`: `migrate` is an unknown command; no message names `migrate tags`)
  - Docs: `src/dq_design/skill/guide.md` and `references/*.md`, `docs/*.md` (`migrate.md` and the others name `init`)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - a search of the source, the docs and the skill text finds no `migrate tags` outside `CHANGELOG.md` and history files
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I151`
- *Evidence:* `src/dq_design/cli.py` (the command `migrate`, its options, its help and `run_migrate` are gone), `src/dq_design/migrate_tags.py` (only the rewrite the step uses is left: `plan`, `write_plan`, `uncommitted`), `src/dq_design/checks/approval.py`, `src/dq_design/tag_grammar.py`, `src/dq_design/change_grammar.py` and `src/dq_design/item_grammar.py` (the messages and comments name `dq-design init`), `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/conventions.md`, `migrate.md` and `model-files.md`, `docs/conventions.md` and `docs/model-files.md` (they name `init`); `tests/test_checks.py` (`MigrationTests`, `test_tc_d147_migrate_is_an_unknown_command_and_the_help_does_not_name_it`, `test_tc_d147_no_source_doc_or_skill_text_names_the_removed_command`; the cases of `MigrateTagsTests` now run the step) passes

### TC-I158 The text and the release notes of the project version

Summary: TC-I158 Status: done Blocked By: Desc: the guide, the references and the manual describe the state file, the gate, `init` and the Migration Steps, and one entry of `CHANGELOG.md` names the change.

- *Covers:* `TC-D141`, `TC-D142`, `TC-D143`, `TC-D144`, `TC-D145`, `TC-D146`, `TC-D147`
- *Deliverables:*
  - Docs: `src/dq_design/skill/guide.md`, `references/init.md`, `references/migrate.md`, `references/conventions.md`, `docs/*.md` (the state file, the gate and its exit code 3, `init` migrating, `--done`), `CHANGELOG.md` (one entry for `P-C143`: the gate, the state file, the removed command `migrate tags`, the removed stale-stub note, and that every project runs `init` once, `TR-D5`)
  - Unit tests: `design/token-baseline.json` is refreshed with `measure` and the size change reported
  - Manual: `docs/conventions.md`
- *Done when:*
  - a project that takes the release can follow the text from the gate message to a clean `init`
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I148`, `TC-I150`, `TC-I151`, `TC-I152`, `TC-I153`, `TC-I154`, `TC-I155`, `TC-I156`, `TC-I157`
- *Evidence:* `docs/conventions.md` and `src/dq_design/skill/references/conventions.md` (the section "The project's release, the gate and the Migration Steps": the state file, the gate and exit code 3, `init` migrating, `--done`, the steps with their releases, the guard), `src/dq_design/skill/references/init.md` and `src/dq_design/skill/guide.md` (the gate and `init`), `CHANGELOG.md` (one entry for `P-C143`), `design/token-baseline.json` (refreshed with `baseline update`; the size change is in the report of the run)

### TC-I159 The guide replaces by default and consolidates on request

Summary: TC-I159 Status: done Blocked By: Desc: the guide, `decisions.md`, `consolidating.md`, the stub and the output of `consolidate` say that an AI replaces and archives, and that only the user starts a consolidation.

- *Covers:* `TC-D148`, `MI-D64` (5)
- *Deliverables:*
  - Code (find each text by its content, not by line): `src/dq_design/skill/guide.md` (the "Starting point" bullet that says "Before you supersede or consolidate decisions", and the line of "Item types" that says "Before consolidating decisions"), `src/dq_design/skill/references/decisions.md` ("Superseding a decision": `replaces` and `replaced; by`, the paragraph that opens "To consolidate decisions", and the sentence that runs `consolidate` right after the archive goes), `src/dq_design/skill/references/consolidating.md` (the opening), `src/dq_design/skill/SKILL.md` and `docs/conventions.md` (the clause, the status word and the archive of a replaced decision) with its copy, `.claude/skills/dq-design/SKILL.md` and the stub text in the source that writes it (it says "a new decision that supersedes several"; it says instead that only the user starts a consolidation), the first and last lines of the output of `consolidate`, and `CHANGELOG.md` (covered by the entry of `CX-I51`)
  - Unit tests: `tests/test_checks.py` (`tc_d148_*`: the guide and the references name `replaces` for a plain replacement, no text tells an AI to run `consolidate` after an archive, and the copies in `src/dq_design/skill/references/` match `docs/`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `TC-D148` (1): the guide and `decisions.md` tell an AI to write `replaces`, tag `replaced; by`, run `archive` and stop.
  - `TC-D148` (2): no text tells an AI to run `consolidate` or write `supersedes` unasked, and `consolidate` has no flag.
  - `TC-D148` (3): the pointers of `TC-D134` (2) are split as the decision says, and `consolidating.md`, its output and the stub open with what it collapses and who starts it.
  - `MI-D64` (5): the guide says when `supersedes` is written.
- *Implementation Item Dependencies:* `MI-I45`, `CX-I51`
- *Evidence:* `src/dq_design/skill/guide.md`, `src/dq_design/skill/SKILL.md` and its three installed copies, `src/dq_design/skill/references/decisions.md`, `consolidating.md` and `conventions.md`, `docs/conventions.md`, `src/dq_design/consolidate.py` (`GUIDE_LINE`); `tests/test_checks.py` (`tc_d148_*`).

### TC-I160 The init example tests do not depend on the year of the run

Summary: TC-I160 Status: done Blocked By: Desc: the `InitQuestionTests` that look for `P-C1-example-change.md` take the year folder from the date of the run, so the suite passes on any day.

- *Covers:* none (a fix of tests that hardcode a year; the rule of `TC-D33` does not change)
- *Deliverables:*
  - Unit tests: `tests/test_checks.py` (one constant or helper for the path of the example change, built from `datetime.date.today().year` as the test at line 5684 already does, used by the four places of `InitQuestionTests` that write `2026`, among them `test_tc_d33_a_project_with_neither_gets_both_examples`, `test_tc_d33_a_readme_row_alone_means_the_project_has_design_documents` and `test_tc_d33_a_removed_example_comes_back_when_the_project_has_none`)
  - Manual: `none: a fix of tests, no behaviour changes`
- *Done when:*
  - no test of `InitQuestionTests` names a year in the path of the example change, and the full suite shows no failure on 2027-01-01
- *Evidence:* `example_change_path` in `tests/test_checks.py`; `pytest -n auto -q` on 2027-01-01: 1188 passed, 1 failed (`test_tc_d127_two_writers_lose_no_update`, a lock race under load, passes alone); `InitQuestionTests` 40 passed
- *Implementation Item Dependencies:*

### TC-I161 The CI workflow step runs in every release

Summary: TC-I161 Status: done Blocked By: Desc: the step `ci-workflow` names no release, so each migration refreshes a stale workflow pin, and the notice `workflow-pin-old` and the function that prints it are removed.

- *Covers:* `TC-D149`, `CX-D32`
- *Deliverables:*
  - Code: `src/dq_design/migration.py` (`ci-workflow` with no release), `src/dq_design/checks/cross.py` (`workflow_pin_notices` and its call in `check` go), `src/dq_design/ci_workflow.py` (`stale` stays the check of the step)
  - Unit tests: `tests/test_checks.py` (`tc_d149_*`: a project migrating between two recent releases gets its workflow pin refreshed; `check` prints no `workflow-pin-old`; the `--public` and `--from-source` forms are kept; a file the tool did not generate is left alone)
  - Manual: `docs/conventions.md` (the section on Migration Steps names `ci-workflow` as a step of every release), and the `CHANGELOG.md` entry of `P-C143` says the notice is removed
- *Done when:*
  - `TC-D149` (1): a project at the previous release ends `init` with the workflow pinned to the running release.
  - `TC-D149` (2): no code path prints `workflow-pin-old`, and `check` reads nothing under `.github/workflows/`.
  - `TC-D149` (3): the `--from-source` and not-generated cases stay clean.
  - `build --strict` is clean and the unit tests pass
- *Evidence:* `src/dq_design/migration.py` (`ci-workflow` names no release, so `applies` is true at every migration); `src/dq_design/checks/cross.py` (`workflow_pin_notices` removed) and `src/dq_design/cli.py` (its call in `check` removed, so `check` reads nothing under `.github/workflows/`); `docs/ci-publishing.md` ("An old pin" now describes the step) and `CHANGELOG.md` (the entry of `P-C143`); `tests/test_checks.py` (`MigrationTests`, `test_tc_d149_*`; the `WorkflowPinNoticeTests` cases of the notice are removed with it, and the manual-page, untagged-tool and built-in-step tests are rewritten) passes
- *Implementation Item Dependencies:*

### TC-I162 The manual names a replaced decision wherever it names a superseded one in the archive

Summary: TC-I162 Status: done Blocked By: Desc: `docs/conventions.md` and the other manual pages that name only `superseded` for the archive name `replaced` too, and the archive page says so.

- *Covers:* `TC-D151`
- *Deliverables:*
  - Code: `src/dq_design/output/html.py` (its archive page wording is already changed; check it only)
  - Manual: `docs/conventions.md` (the section "The archive of superseded decisions") and every other page under `docs/` that names only `superseded` for the archive, with its copy under `src/dq_design/skill/references/`
- *Done when:*
  - `TC-D151`: each page names `replaced` with `superseded` for the archive, and says an agent replaces and archives while only the user starts a consolidation.
- *Implementation Item Dependencies:* `TC-I159`
- *Evidence:* `docs/conventions.md` and `docs/model-files.md` (the archive sections, the findings, the Migration Step table) with their copies under `src/dq_design/skill/references/`; `src/dq_design/output/html.py` (wording already "superseded or replaced and archived"); `tests/test_checks.py` (`test_tc_d151_*`)

### TC-I163 The clause map: reading and checking it

Summary: TC-I163 Status: done Blocked By: Desc: a module reads the `## Clause map` of the rationale files of a group and checks it against the points of the old decisions.

- *Covers:* `TC-D154`
- *Deliverables:*
  - Code: `src/dq_design/consolidate_map.py` (new: the reader, the rows, the checks), using `clause_points()` for the points and the archive for the old text
  - Unit tests: `tests/test_checks.py` (`tc_d154_*`: a complete map is clean; a missing point, a target that is no point of the named decision, a drop with no reason, a drop listed twice, a point both carried and dropped, a decision with no numbered points mapped as a whole, many-to-one, one-to-many, and a group whose maps together cover the points are each handled as the decision says)
  - Manual: none: the pages are updated together by `TC-I168`
- *Done when:*
  - `TC-D154` (1), (2): rows are read from the section `## Clause map` of `rationale/<id>.md`, in both forms.
  - `TC-D154` (3), (4): across a group, every old point has a row, each target exists, each drop has a reason and appears once, and no point is carried and dropped.
  - `TC-D154` (5): the module makes no claim about whether a reason is true.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I46`
- *Evidence:* `src/dq_design/consolidate_map.py` (`read_rows`, `check_rows`, `check_group`); `tests/test_checks.py` (`test_tc_d154_*`)

### TC-I164 `consolidate --plan`

Summary: TC-I164 Status: done Blocked By: Desc: `--plan <id>...` finds the set that must go together and prints it with the instruction.

- *Covers:* `TC-D153`
- *Deliverables:*
  - Code: `src/dq_design/consolidate_plan.py` (new: the connected group over `modifies`, `modified by`, `replaces`, `replaced by` and `part of`)
  - Unit tests: `tests/test_checks.py` (`tc_d153_*`: the example of `P-C138` (`A` replaced by `B`, `C` modifying `B`) gives the set of three from `C`; another modifier of `B` joins; a group joins whole; an already superseded decision is left out; `see` and plain citations add nothing; a `proposed` member is named; a set over any size is not refused; a pending new decision is reported; an unknown id exits 2)
  - Manual: none: the pages are updated together by `TC-I168`
- *Done when:*
  - `TC-D153` (1), (2): the set and the output (count, id, title, status, points) match the fixture.
  - `TC-D153` (3): the instruction says to show the user the set, wait, and write the decision and the map as `proposed`.
  - `TC-D153` (4), (5): the pending case and the exit codes hold.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I46`
- *Evidence:* `src/dq_design/consolidate_plan.py` (`read_decisions`, `plan_set`, `pending`, `run`); `src/dq_design/cli.py` (`consolidate --plan`); `tests/test_checks.py` (`test_tc_d153_*`)

### TC-I165 `consolidate --finalize` repoints numbered citations by the map

Summary: TC-I165 Status: done Blocked By: Desc: a citation with a point is rewritten to the points of its map row, joined as the decision says, and a citation of a dropped point stays with its reason.

- *Covers:* `TC-D155`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (the rewrite, where it held a numbered citation back), using `src/dq_design/consolidate_map.py`
  - Unit tests: `tests/test_checks.py` (`tc_d155_*`: `A (2)` becomes `D (1), E (2)` for two new decisions and `D (1, 3)` for one; a bare id becomes the new id, or every part that takes a point of it; the entries with points of `modifies`, `modified by`, `see`, `Covers:` and `Builds On:` are joined as `TC-D140` says; a dropped point is not rewritten and its block names the reason; a number that is no row and a weak signal stay held; a second run changes nothing)
  - Manual: none: the pages are updated together by `TC-I168`
- *Done when:*
  - `TC-D155` (1), (2): the rewrites above hold in design files, sources and tests.
  - `TC-D155` (3), (4): a dropped point and a number outside the map are blocks, with the map row where there is one.
  - The approval guard accepts the edits as it does for `TC-D110` (3).
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I163`
- *Evidence:* `src/dq_design/consolidate.py` (`repoint_line`, `repoint_clauses` and `run` take the map; `_numbered_rewrite`; `held_groups` names the map row and the reason of a drop); `src/dq_design/consolidate_map.py` (`ClauseMap`, `load_map`); `src/dq_design/checks/approval.py` (the guard computes the same rewrite with the map); `tests/test_checks.py` (`test_tc_d155_*`)

### TC-I166 `consolidate --finalize` lists what rests on a dropped point

Summary: TC-I166 Status: done Blocked By: Desc: the report lists the implementation items, Coverage rows and tests that rest on a dropped point, until the AI deals with each.

- *Covers:* `TC-D156`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py` (the three lists in the outstanding work of `TC-D133`; tests with the old prefix of a decision that has a dropped point are not renamed)
  - Unit tests: `tests/test_checks.py` (`tc_d156_*`: an item whose `Covers:` names the dropped point, and one that names the decision whole, are listed and stop being listed when corrected or set `dropped` or `superseded`; a Coverage row is listed; a test with the old prefix is not renamed and is listed until renamed or deleted; the batch, the order and the exit code follow `TC-D133`)
  - Manual: none: the pages are updated together by `TC-I168`
- *Done when:*
  - `TC-D156` (1), (2), (3): each list matches the fixture and is computed from the repository, so a second run prints the same.
  - `TC-D156` (4): the exit code is 1 while any list has an entry and 0 when none has.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I165`, `MI-I47`
- *Evidence:* `src/dq_design/consolidate.py` (`dropped_work`, `impl_files`, `hold_bare`; `run` and `sections` add the three lists; `consolidate_file` leaves the Coverage row and the bare `Covers:` entry of a decision with a dropped point as written, and no test name of such a decision is renamed); `src/dq_design/consolidate_map.py` (`ClauseMap.dropped`); `tests/test_checks.py` (`test_tc_d156_*`)

### TC-I167 The three calls: `--plan`, `--check-map` and `--finalize`

Summary: TC-I167 Status: done Blocked By: Desc: `consolidate` takes one of three parameters, replaces the bare form, and refuses as the decision says.

- *Covers:* `TC-D152` (1, 2, 3, 4, 5)
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (the parameters, the usage and exit 2 with none), `src/dq_design/consolidate.py` (`--check-map` on a `proposed` or `approved` decision, `--finalize` refusing an unapproved decision, one with no `supersedes` clause, or a map that fails `--check-map`, and a group that lacks a part)
  - Unit tests: `tests/test_checks.py` (`tc_d152_*`: each call on the fixture of the example; the refusals; `--check-map` edits nothing; the old bare form prints the usage and exits 2; the whole order of point (4) runs to exit 0 on a fixture and a second run changes nothing)
  - Manual: none: the pages are updated together by `TC-I168`
- *Done when:*
  - `TC-D152` (1), (2), (3): each call does what the decision says, and stores nothing.
  - `TC-D152` (4), (5): the order runs end to end on the fixture, and the bare form no longer runs.
  - The existing tests that call `consolidate <id>` are moved to `--finalize`.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I163`, `TC-I164`, `TC-I165`, `TC-I166`, `CX-I55`
- *Evidence:* `src/dq_design/cli.py` (`run_consolidate`, `CONSOLIDATE_USAGE`, the parameters `--plan`, `--check-map`, `--finalize`; the bare form prints the usage and exits 2); `src/dq_design/consolidate.py` (`read_decisions`, `resolve_group`, `check_map`, `finalize`; `superseded_by` takes the status words; `run` names `--finalize` in its last line); `src/dq_design/consolidate_map.py` (`MISSING`); `tests/test_checks.py` (`test_tc_d152_*`, and `write_map`, which gives the older `consolidate` fixtures the clause map that `--finalize` needs)

### TC-I168 The guides, the manual, the help text and the changelog name the three calls

Summary: TC-I168 Status: done Blocked By: Desc: no page tells the AI to run `consolidate <id>`, and one `CHANGELOG.md` entry records the change.

- *Covers:* `TC-D157`, `TC-D152` (6)
- *Deliverables:*
  - Code: `src/dq_design/cli.py` (`consolidate --help` and the first and last lines of each call)
  - Manual: `src/dq_design/skill/references/consolidating.md` (the whole procedure and a line for each list), `guide.md`, `references/decisions.md`, `references/conventions.md` with its copy `docs/conventions.md`, the stub `src/dq_design/skill/SKILL.md` with the installed copies under `.agents` and `.claude` and the stub version as `RELEASE-INSTRUCTIONS.md` says, and `CHANGELOG.md` (one entry for `P-C138`: the three calls, the map, the status, the clause and the two finding kinds, `TR-D5`)
  - Unit tests: `tests/test_checks.py` (`tc_d157_*`: no page still names the bare `consolidate <id>`; each page names the three calls in order)
- *Done when:*
  - `TC-D157` (1), (2), (3): every page named there says how a consolidation now runs, that only the user starts it, and that it may take in replaced decisions and be a group.
  - `TC-D157` (4), (5): the test and the `CHANGELOG.md` entry exist.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I167`, `MI-I47`, `CX-I53`, `CX-I54`
- *Evidence:* `src/dq_design/cli.py` (the help of `consolidate` names the user and the guide); `src/dq_design/consolidate.py` and `src/dq_design/consolidate_plan.py` (each call opens with `GUIDE_LINE` and ends with what to run next); `src/dq_design/skill/references/consolidating.md`, `guide.md`, `references/decisions.md`, `references/conventions.md` with `docs/conventions.md`, `src/dq_design/skill/SKILL.md` with `skills/`, `.agents` and `.claude` copies (the stub version is bumped at a release, not here); `CHANGELOG.md` (one entry for `P-C138`); `tests/test_checks.py` (`test_tc_d157_*`)

### TC-I169 Finalize leaves the points of an old decision as the decision says

Summary: TC-I169 Status: done Blocked By: Desc: `--finalize` does not rewrite the relation entries inside the set, refuses a set that lacks a linked decision, and keeps what rests on a dropped point or a dropped decision listed.

- *Covers:* `TC-D158`
- *Deliverables:*
  - Code: `src/dq_design/consolidate.py`, `src/dq_design/consolidate_map.py`, `src/dq_design/consolidate_plan.py` (the instruction), `src/dq_design/cli.py` (one group), `src/dq_design/checks/approval.py` (the guard computes the same rewrite)
  - Manual: `src/dq_design/skill/references/consolidating.md`, `docs/conventions.md` and its copy, and one entry of `CHANGELOG.md`
  - Unit tests: `tests/test_checks.py` (`tc_d158_*`)
- *Done when:*
  - `TC-D158` (1): an entry of `modifies` or `modified by ... on (points)` between decisions of the set is not rewritten.
  - `TC-D158` (2): `--finalize` refuses a `supersedes` clause that lacks a decision linked by `modifies` or `modified by` to one it names, and names it; `consolidating.md` and the plan instruction say the set is not narrowed (`TC-D153` (3)).
  - `TC-D158` (3), (4), (5): another numbered citation goes through the map; a bare `Covers:` entry and the Coverage row of an old decision with a dropped point stay listed; a bare citation of a wholly dropped decision is a block with the reason.
  - `TC-D158` (6): ids of two groups are refused.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I165`, `TC-I166`, `TC-I167`
- *Evidence:* `src/dq_design/consolidate.py` (`consolidate_file` protects the decisions of the set, `lacking_from_set` and `finalize` refuse a clause that lacks a linked decision, `dropped_bare` and `held_groups` list a bare citation of a wholly dropped decision, `resolve_group` refuses two groups, `repoint_line` and `repoint_clauses` leave that citation as written); `src/dq_design/consolidate_map.py` (`whole_dropped`); `src/dq_design/consolidate_plan.py` (the instruction); `src/dq_design/checks/approval.py` (`_held_fix` accepts the fix of such a citation); `src/dq_design/skill/references/consolidating.md`, `references/conventions.md` with `docs/conventions.md`, `CHANGELOG.md` (in the entry of `P-C138`); `tests/test_checks.py` (`test_tc_d158_*`)

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `TC-D1` | none | no code: superseded by `TC-D59` |
| `TC-D2` | `TC-I2` | `tests/test_checks.py` |
| `TC-D3` | `TC-I2` | `tests/test_checks.py` |
| `TC-D4` | `TC-I1` | `tests/test_checks.py` |
| `TC-D5` | `TC-I2` | `tests/test_checks.py` |
| `TC-D6` | `TC-I2` | `tests/test_checks.py` |
| `TC-D7` | `TC-I3` | `tests/test_checks.py` |
| `TC-D8` | `TC-I4` | `tc_d8_*` |
| `TC-D9` | `TC-I5` | `tc_d9_*` |
| `TC-D10` | `TC-I6` | `tc_d10_*` |
| `TC-D11` | `TC-I7` | `tc_d11_*` |
| `TC-D12` | none | no code: superseded by `TC-D40` |
| `TC-D13` | `TC-I9` | `tc_d13_*` |
| `TC-D14` | `TC-I10` | `tc_d14_*` |
| `TC-D15` | `TC-I11` | `tc_d15_*` |
| `TC-D16` | `TC-I12` | `tc_d16_*` |
| `TC-D17` | `TC-I13` | `tc_d17_*` |
| `TC-D18` | `TC-I14` | `tc_d18_*` |
| `TC-D19` | `TC-I15` | `tc_d19_*` |
| `TC-D20` | `TC-I16` | `tc_d20_*` |
| `TC-D21` | `TC-I17` | `tc_d21_*` |
| `TC-D22` | `TC-I18` | `tc_d22_*` |
| `TC-D23` | `TC-I19` | `tc_d23_*` |
| `TC-D24` | none | no code: superseded by `TC-D60` |
| `TC-D25` | `TC-I21` | `tc_d25_*` |
| `TC-D26` | none | no code: superseded by `TC-D27` |
| `TC-D27` | `TC-I22`, `TC-I23` | `tc_d27_*` |
| `TC-D28` | `TC-I23` | `tc_d28_*` |
| `TC-D29` | `TC-I24` | `test_tc_d29_*` |
| `TC-D30` | none | no code: superseded by `TC-D32` |
| `TC-D31` | `TC-I26` | `tc_d31_*` |
| `TC-D32` | `TC-I25`, `TC-I27` | `tc_d32_*` |
| `TC-D33` | `TC-I28` | `tc_d33_*` |
| `TC-D34` | `TC-I29` | `tc_d34_*` |
| `TC-D35` | `TC-I30`, `TC-I36` | `tc_d35_*` |
| `TC-D36` | `TC-I31` | `tc_d36_*` |
| `TC-D37` | `TC-I31` | `tc_d36_*` |
| `TC-D38` | `TC-I31` | `tc_d36_*` |
| `TC-D40` | `TC-I8`, `TC-I33` | `tc_d40_*` |
| `TC-D41` | `TC-I34` | `tc_d41_*` |
| `TC-D42` | `TC-I35` | `tc_d42_*` |
| `TC-D47` | `TC-I38` | `tc_d47_*` |
| `TC-D48` | `TC-I39` | `tc_d48_*` |
| `TC-D49` | `TC-I40` | `tc_d49_*` |
| `TC-D50` | `TC-I41`, `TC-I46` | `tc_d50_*` |
| `TC-D51` | `TC-I41` | `tc_d51_*` |
| `TC-D52` | `TC-I42` | `tc_d52_*` |
| `TC-D53` | `TC-I42` | `tc_d53_*` |
| `TC-D54` | `TC-I43`, `TC-I45` | `tc_d54_*` |
| `TC-D55` | `TC-I43`, `TC-I45` | `tc_d55_*` |
| `TC-D56` | `TC-I44` | `tc_d56_*` |
| `TC-D57` | `TC-I45` | `tc_d57_*` |
| `TC-D58` | `TC-I47` | `tc_d58_*` |
| `TC-D59` | `TC-I48` | `tc_d59_*` |
| `TC-D60` | `TC-I20`, `TC-I37`, `TC-I48` | `tc_d60_*` |
| `TC-D61` | `TC-I49` | `tc_d61_*` |
| `TC-D62` | `TC-I50` | `tc_d62_*` |
| `TC-D63` | `TC-I51` | `tc_d63_*` |
| `TC-D64` | `TC-I53`, `TC-I54` | `tc_d64_*` |
| `TC-D65` | `TC-I52` | `tc_d65_*` |
| `TC-D66` | `TC-I52`, `TC-I53`, `TC-I54` | `tc_d66_*` |
| `TC-D67` | `TC-I55` | `tc_d67_*` |
| `TC-D68` | `TC-I56` | `tc_d68_*` |
| `TC-D69` | `TC-I57` | `tc_d69_*` |
| `TC-D70` | `TC-I58` | `tc_d70_*` |
| `TC-D71` | none | no code: the rule applied by `TC-I60` and `TC-I61` |
| `TC-D72` | `TC-I60` | `tc_d72_*` |
| `TC-D73` | `TC-I61` | `tc_d73_*` |
| `TC-D74` | `TC-I62` | `tc_d74_*` |
| `TC-D75` | `TC-I59` | `tc_d75_*` |
| `TC-D76` | none | no code: `P-C75` changes no layout or grammar |
| `TC-D77` | `TC-I63` | `tc_d77_*` |
| `TC-D78` | `TC-I64`, `OV-I34` | `tc_d78_*` |
| `TC-D79` | `TC-I65` | `tc_d79_*` |
| `TC-D80` | `TC-I66` | `tc_d80_*` |
| `TC-D81` | `TC-I67` | `tc_d81_*` |
| `TC-D82` | `TC-I68` | `tc_d82_*` |
| `TC-D83` | none | no code: the edits to approved decisions that TC-D81 calls for |
| `TC-D84` | `TC-I69`, `TC-I70`, `TC-I71` | `tc_d84_*` |
| `TC-D85` | `TC-I72`, `TC-I73`, `TC-I74` | `tc_d85_*` |
| `TC-D86` | `TC-I75` | `tc_d86_*` |
| `TC-D87` | `TC-I76` | `tc_d87_*` |
| `TC-D88` | `TC-I77` | `tc_d88_*` |
| `TC-D89` | `TC-I78`, `TC-I80` | `tc_d89_*` |
| `TC-D90` | `TC-I79` | `tc_d90_*` |
| `TC-D91` | `MI-I21`, `MI-I22`, `TC-I80` | `tc_d91_*` |
| `TC-D92` | `TC-I81`, `TC-I82`, `TC-I86` | `tc_d92_*` |
| `TC-D93` | `TC-I83` | `tc_d93_*` |
| `TC-D94` | `TC-I84` | `tc_d94_*` |
| `TC-D95` | `TC-I85`, `OV-I44` | `tc_d95_*` |
| `TC-D96` | `TC-I87` | `tc_d96_*` |
| `TC-D97` | `TC-I88`, `TC-I89`, `TC-I90`, `TC-I91` | `tc_d97_*` |
| `TC-D98` | `TC-I93`, `TC-I94` | `tc_d98_*` |
| `TC-D99` | `TC-I95` | `tc_d99_*` |
| `TC-D100` | `TC-I96` | `tc_d99_*` |
| `TC-D101` | `TC-I97` | `tc_d101_*` |
| `TC-D102` | `TC-I98` | `tc_d102_*` |
| `TC-D103` | `TC-I99` | `tc_d103_*` |
| `TC-D104` | `TC-I100` | `tc_d104_*` |
| `TC-D105` | `TC-I101` | `tc_d105_*` |
| `TC-D106` | `TC-I102` | `tc_d106_*` |
| `TC-D107` | `TC-I103` | `tc_d107_*` |
| `TC-D109` | `TC-I103` | `tc_d109_*` |
| `TC-D108` | `TC-I104` | `tc_d108_*` |
| `TC-D110` | `TC-I105`, `TC-I106`, `TC-I107` | `tc_d110_*` |
| `TC-D111` | `TC-I108` | `tc_d111_*` |
| `TC-D113` | `TC-I112` | `tc_d113_*` |
| `TC-D114` | `TC-I113` | `tc_d114_*` |
| `TC-D115` | `TC-I114` | `tc_d115_*` |
| `TC-D112` | `TC-I109`, `TC-I110`, `TC-I111` | `tc_d112_*` |
| `TC-D116` | `TC-I115`, `TC-I116` | `tc_d116_*` |
| `TC-D117` | `TC-I117` | `tc_d117_*` |
| `TC-D118` | `TC-I117` | `tc_d118_*` |
| `TC-D119` | `TC-I118` | `tc_d119_*` |
| `TC-D120` | `TC-I119`, `TC-I120` | `tc_d120_*` |
| `TC-D121` | `TC-I121`, `TC-I122` | `tc_d121_*` |
| `TC-D122` | `TC-I123` | `tc_d122_*` |
| `TC-D123` | `TC-I124` | `tc_d123_*` |
| `TC-D124` | `TC-I125` | `tc_d124_*` |
| `TC-D125` | `TC-I32`, `TC-I126` | `tc_d125_*` |
| `TC-D126` | `TC-I127` | `tc_d126_*` |
| `TC-D127` | `TC-I128` | `tc_d127_*` |
| `TC-D128` | `TC-I129` | `tc_d128_*` |
| `TC-D129` | `TC-I130` | `tc_d129_*` |
| `TC-D130` | `TC-I131` | `tc_d130_*` |
| `TC-D131` | `TC-I132` | `tc_d131_*` |
| `TC-D132` | `TC-I133` | `tc_d132_*` |
| `TC-D133` | `TC-I134` | `tc_d133_*` |
| `TC-D134` | `TC-I135` | `tc_d134_*` |
| `TC-D135` | `TC-I136` | `tc_d135_*` |
| `TC-D136` | `TC-I138`, `TC-I139` | `tc_d136_*` |
| `TC-D137` | `TC-I140` | `tc_d137_*` |
| `TC-D138` | `TC-I141` | `tc_d138_*` |
| `TC-D139` | `TC-I143`, `TC-I144` | `tc_d139_*` |
| `TC-D140` | `TC-I145` | `tc_d140_*` |
| `TC-D141` | `TC-I146`, `TC-I158` | `tc_d141_*` |
| `TC-D142` | `TC-I147`, `TC-I158` | `tc_d142_*` |
| `TC-D143` | `TC-I148`, `TC-I158` | `tc_d143_*` |
| `TC-D144` | `TC-I149`, `TC-I158` | `tc_d144_*` |
| `TC-D145` | `TC-I149`, `TC-I150`, `TC-I158` | `tc_d145_*` |
| `TC-D146` | `TC-I151`, `TC-I152`, `TC-I153`, `TC-I154`, `TC-I155`, `TC-I156`, `TC-I158` | `tc_d146_*` |
| `TC-D147` | `TC-I150`, `TC-I151`, `TC-I157`, `TC-I158` | `tc_d147_*` |
| `TC-D148` | `TC-I159` | `tc_d148_*` |
| `TC-D149` | `TC-I161` | `tc_d149_*` |
| `TC-D150` | `MI-I45` | `tc_d150_*` |
| `TC-D151` | `TC-I162` | `tc_d151_*` |
| `TC-D152` | `TC-I167`, `TC-I168` | `tc_d152_*` |
| `TC-D153` | `TC-I164` | `tc_d153_*` |
| `TC-D154` | `TC-I163` | `tc_d154_*` |
| `TC-D155` | `TC-I165` | `tc_d155_*` |
| `TC-D156` | `TC-I166` | `tc_d156_*` |
| `TC-D157` | `TC-I168` | `tc_d157_*` |
| `TC-D158` | `TC-I169` | `tc_d158_*` |
