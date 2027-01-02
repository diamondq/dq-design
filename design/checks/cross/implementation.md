# Cross-file checks: implementation

*Subsystem `CX` (cross-file checks). Design: `design.md`. Implementation item IDs are `CX-I<n>`.*

*Status:* done  (as of 2027-01-01)

## Seams

- *Needs:* the model of the tree (`MI`) and the settings (`MC`).
- *Offers:* `run(ctx)`: the list of findings, each a kind and a message.

## Items

### CX-I1 Switchable finding kinds

Summary: CX-I1 Status: done Blocked By: Desc: Every finding kind is known to the configuration and can be turned off alone or with its group.

- *Covers:* `CX-D1`, `CX-D2`, `CX-D8`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (`CHECK_GROUPS`, `OTHER_KINDS`), `src/dq_design/checks/cross.py`
  - Unit tests: `tests/test_checks.py` (`ConfigTests`)
  - Manual: `none: the kinds and switches are in docs/conventions.md, documented by CX-I2`
- *Done when:*
  - a test fails when a kind is emitted that the configuration does not know
- *Implementation Item Dependencies:* `MC-I1`
- *Evidence:* `ConfigTests` passes

### CX-I2 Policy features as settings

Summary: CX-I2 Status: done Blocked By: Desc: The approval guard's bypass variable and the manual checks' folder, keyword and stub marker are settings.

- *Covers:* `CX-D3`, `CX-D4`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py` (`approval_guard`), `src/dq_design/checks/source.py` (`manual_checks`)
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - healthly's behaviour is reproduced with healthly's values in a config file
- *Implementation Item Dependencies:* `CX-I1`, `MC-I2`
- *Evidence:* golden run identical (Phase B step 8); `tests/test_checks.py` passes

### CX-I3 Change checks

Summary: CX-I3 Status: done Blocked By: Desc: The change-* kinds, change ids in dangling-ref and id-gap, and the changes switch.

- *Covers:* `CX-D5`, `CX-D6`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - each change kind has a case that fires and a quiet case, and the switch turns the group off
- *Implementation Item Dependencies:* `CX-I1`, `MI-I3`
- *Evidence:* `tests/test_checks.py` passes (47 tests)

### CX-I4 A finding names its fix

Summary: CX-I4 Status: done Blocked By: Desc: A finding about a name, a folder or a field says what to do (the `git mv`, the heading, the field), not only what is wrong.

- *Covers:* `CX-D9`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (`change_layout`, the research findings-file checks)
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - an old flat change file and an old slug-only findings file each produce a message that names the `git mv`, the
    heading or the tag to change
- *Implementation Item Dependencies:* `MI-I5`, `MI-I7`
- *Evidence:* `change-file-name`, `change-created`, `change-source`, `research-file-missing` and `research-file-name`
  name the repair in `src/dq_design/checks/cross.py`; `CHANGELOG.md` (Unreleased); `tests/test_checks.py` passes
  (61 tests).

### CX-I5 Subsystem prefix matches layer letter

Summary: CX-I5 Status: done Blocked By: Desc: Enforce that every subsystem prefix starts with its parent layer's letter (`prefix-layer`) and document the `<L><S>-` rule.

- *Covers:* `CX-D10`
- *Deliverables:*
  - Code: `src/dq_design/config.py`, `src/dq_design/grammar.py`, `src/dq_design/checks/cross.py`, `src/dq_design/cli.py`, `src/dq_design/skill/guide.md`
  - Unit tests: `tests/test_checks.py` (`cx_d10_*`)
  - Manual: `docs/readme-format.md`, `docs/conventions.md`, `docs/model-files.md`
- *Done when:*
  - a subsystem whose prefix does not start with its layer's letter raises `prefix-layer` with a fix message, and
    `[checks] layout = false` or `disable_kinds = ["prefix-layer"]` turns it off
- *Implementation Item Dependencies:* `CX-I1`, `CX-I4`
- *Evidence:* `prefix-layer` in `src/dq_design/checks/cross.py`, `src/dq_design/config.py` and
  `src/dq_design/grammar.py`; docs and skill guide updated; `tests/test_checks.py` (`test_cx_d10_*`) passes.

### CX-I6 Approval guard follows moved files

Summary: CX-I6 Status: done Blocked By: Desc: Compare moved and renamed design files (including a `[project] docs` folder move) against their HEAD copies so moves alone make no approval findings.

- *Covers:* `CX-D12`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py` (`approval_guard`), `src/dq_design/config.py`, `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py` (`cx_d12_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - moving the whole `[project] docs` folder (with `dq-design.toml` updated in the same commit) or moving/renaming
    individual design files produces no approval findings and no `newly-approved` notices for unchanged decisions
    (including undated pre-existing approvals), while edits, reopenings, and removals during a move still emit
    `approved-text-changed`, `approved-reopened`, and `approved-removed`
- *Implementation Item Dependencies:* `CX-I2`
- *Evidence:* `approval_guard` in `src/dq_design/checks/approval.py`, `load_text` in `src/dq_design/config.py`, and
  `src/dq_design/cli.py`; `docs/conventions.md` updated; `tests/test_checks.py` (`test_cx_d12_*`) passes.

### CX-I7 Approval guard fail-closed on git errors

Summary: CX-I7 Status: done Blocked By: Desc: Fail closed with an explicit ephemeral finding and git stderr when the approval guard cannot run git in a git repository instead of silently skipping.

- *Covers:* `CX-D13`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`cx_d13_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - a git failure inside a directory with `.git` emits an ephemeral `approval-git-error` finding containing git's `stderr` (quiet in non-git directories), `docs/conventions.md` and `CHANGELOG.md` document the kind, and unit tests pass
- *Implementation Item Dependencies:* `CX-I6`, `TC-I10`
- *Evidence:* `approval-git-error` in `src/dq_design/checks/approval.py` (`EPHEMERAL`, `_is_unborn_repo`, `_git_error_finding`, `approval_guard`) and `src/dq_design/config.py`; `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, and `CHANGELOG.md` updated; `tests/test_checks.py` (`test_cx_d13_approval_guard_fails_closed_on_git_error_and_quiet_without_git`, `CASES["approval-git-error"]`) passes

### CX-I8 Ignore manual markers in Markdown code and skip unknown-prefix ids

Summary: CX-I8 Status: done Blocked By: Desc: Ignore covers blocks and stub markers inside Markdown code fences or inline code spans, and skip non-project prefixes in covers blocks.

- *Covers:* `CX-D14`
- *Deliverables:*
  - Code: `src/dq_design/checks/source.py` (`manual_checks`), `src/dq_design/checks/cross.py`, `dq-design.toml`
  - Unit tests: `tests/test_checks.py` (`cx_d14_*`)
  - Manual: `docs/conventions.md`, `docs/model-files.md`
- *Done when:*
  - a covers block or stub marker inside a fenced code block or inline code span is ignored while a real marker outside code is still detected; an id with a non-project prefix inside a covers block does not emit `manual-covers-unknown`; the temporary `[manual] stub_marker` override in `dq-design.toml` is removed; docs and unit tests pass
- *Implementation Item Dependencies:* `CX-I2`
- *Evidence:* `_strip_markdown_code` and `manual_checks` in `src/dq_design/checks/source.py` and `src/dq_design/checks/cross.py`; temporary `[manual] stub_marker` override removed from `dq-design.toml`; `docs/conventions.md`, `docs/model-files.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/model-files.md`, and `CHANGELOG.md` updated; `tests/test_checks.py` (`test_cx_d14_manual_markers_in_code_fences_and_inline_spans_are_ignored`, `test_cx_d14_manual_covers_skips_non_project_prefixes`) passes

### CX-I9 Change question checks

Summary: CX-I9 Status: done Blocked By: Desc: Widen change-nothing-spawned to done changes and add change-questions-missing, change-question-untagged and change-question-ref.

- *Covers:* `CX-D15`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`cx_d15_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - each new kind and the widened kind has a case that fires and a quiet case, the status rules of `CX-D15` hold for
    `open`, `accepted` and `done` changes, the switch turns them off, `CHANGELOG.md` notes the kinds, and this
    repository checks clean without baselining
- *Implementation Item Dependencies:* `CX-I3`, `MI-I9`
- *Evidence:* `question_ref_problem`, `change_question_checks` and the widened `change-nothing-spawned` in `src/dq_design/checks/cross.py`; the three kinds in `[checks] changes` in `src/dq_design/config.py`; `docs/conventions.md`, `src/dq_design/skill/references/conventions.md` and `CHANGELOG.md` updated; `tests/test_checks.py` (`CASES["change-questions-missing"]`, `change-question-untagged`, `change-question-ref#*`, `change-nothing-spawned#done`, and the quiet cases for open, accepted and done changes) passes; the nine untagged questions of `P-C25`, `P-C26`, `P-C27` and `P-C31` are now tagged, so this repository checks clean without baselining

### CX-I10 README structure checks

Summary: CX-I10 Status: done Blocked By: Desc: Add the README structure findings in a new readme check group.

- *Covers:* `CX-D16`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/model/docs.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`cx_d16_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - each kind of `CX-D16` has a case that fires and a quiet case, none repeats an existing finding, the `readme` group switches them off, `CHANGELOG.md` notes the kinds and the one-time `baseline update`, and this repository checks clean without baselining
- *Implementation Item Dependencies:* `CX-I5`
- *Evidence:* `src/dq_design/checks/cross.py` (`readme_structure`), `src/dq_design/config.py` (`CHECK_GROUPS`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d16_*`, the `readme-*` cases) passes

### CX-I11 Done item on a proposed decision

Summary: CX-I11 Status: done Blocked By: Desc: A done item that covers a decision still tagged proposed is reported by the existing done-covers-proposed finding.

- *Covers:* `CX-D17`, `CX-D18`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`
  - Unit tests: `tests/test_checks.py` (`cx_d17_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `done-covers-proposed` fires for a `done` item that covers a proposed decision and is quiet for approved ones and for items not done, and this repository checks clean
- *Implementation Item Dependencies:* `CX-I9`
- *Evidence:* `src/dq_design/checks/cross.py` (`done-covers-proposed`), `docs/conventions.md`; `tests/test_checks.py` (`test_cx_d17_*`) passes

### CX-I12 Dropped items are out of coverage

Summary: CX-I12 Status: done Blocked By: Desc: The coverage and Covers checks skip a dropped item, a row with only dropped items needs none and a reason, and the conventions say an item may cover another subsystem's decision.

- *Covers:* `CX-D19`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`
  - Unit tests: `tests/test_checks.py` (`cx_d19_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - a dropped item that a Coverage row lists or does not list raises no `coverage-mismatch`, `reading-missing`, `covers-unknown`, `covers-superseded` or `done-covers-proposed`
  - a row whose items are all dropped is reported by `coverage-none-reason` unless it says `none` with `no code: <reason>`
  - `docs/conventions.md` (and its copy under `src/dq_design/skill/references/`) says a dropped item is out of coverage and an item may cover another subsystem's decision, `CHANGELOG.md` notes the change, and this repository checks clean
- *Implementation Item Dependencies:* `CX-I11`
- *Evidence:* `src/dq_design/checks/cross.py` (the coverage and reading checks), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d19_*`) passes

### CX-I13 Another project's cited ids are checked

Summary: CX-I13 Status: done Blocked By: Desc: A cited <project>-<id> is looked up in the project's local checkout when it has a path, and a bare id with an unknown prefix is reported by default.

- *Covers:* `CX-D20`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/config.py` (the two new kinds and the switch)
  - Unit tests: `tests/test_checks.py` (`cx_d20_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - an id that is missing or superseded in a listed checkout is reported as `project-id-unresolved`, and one that exists is not
  - a project with no `path`, a missing folder or a folder with no design tree raises nothing and prints nothing
  - an id that mistypes the project's own prefix (a `CZ` for the `CX` of a decision) and a bare id of another project (healthly's `PS` decisions) are reported as `id-unknown-prefix`, the same id written with the project name is not, and the switch turns the kind off
  - this repository lists `healthly` in its `dq-design.toml`, writes its healthly ids with the project name, and checks clean with and without a local `path`
  - `CHANGELOG.md` records the two kinds and the default-on breaking change for healthly (`TR-D5`)
- *Implementation Item Dependencies:* `MI-I10`, `MC-I3`
- *Evidence:* `src/dq_design/checks/projects.py`, `src/dq_design/checks/cross.py`, `src/dq_design/config.py` (the group `projects`), `docs/conventions.md`, `dq-design.toml`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d20_*`) passes

### CX-I14 Folders where an unknown prefix is not read

Summary: CX-I14 Status: done Blocked By: Desc: [checks] unknown_prefix_skip lists folders whose files id-unknown-prefix does not read, and project-id-unresolved still reads them.

- *Covers:* `CX-D21`
- *Deliverables:*
  - Code: `src/dq_design/config.py`, `src/dq_design/checks/cross.py`, `src/dq_design/checks/projects.py`
  - Unit tests: `tests/test_checks.py` (`cx_d21_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - a file under a listed folder raises no `id-unknown-prefix`, a folder with a longer name that starts the same way is still read, and a `<project>-<id>` in the folder is still checked against a checkout
  - a bad entry (not a relative path) stops the run with exit 2
  - this repository lists `tests`, lists `example` in `[projects]`, writes its example ids in `design/`, `docs/` and `src/` as `example-<id>`, no longer turns the kind off, and checks clean
  - `docs/conventions.md` (and its copy under `src/dq_design/skill/references/`) and `CHANGELOG.md` describe the setting
- *Implementation Item Dependencies:* `CX-I13`
- *Evidence:* `src/dq_design/config.py` (`unknown_prefix_skip`), `src/dq_design/checks/projects.py` (`skipped`), `dq-design.toml`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d21_*`) passes

### CX-I15 Check goals

Summary: CX-I15 Status: done Blocked By: Desc: Report badly formed goal files, cycles, hard dependencies on excluded ids, and active or done goals that disagree with their work.

- *Covers:* `CX-D22`
- *Deliverables:*
  - Code: `src/dq_design/checks/goals.py`, `src/dq_design/checks/cross.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`cx_d22_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - every case of `CX-D22` has a finding with a test and a quiet case, the finding for an excluded hard dependency
    shows the chain of links, and `CHANGELOG.md` names the new kinds
- *Implementation Item Dependencies:* `MI-I11`
- *Evidence:* `src/dq_design/checks/goals.py`, `src/dq_design/checks/cross.py` (`dangling-ref` and `id-gap` for goal
  ids), `src/dq_design/config.py` (the group `goals`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py`
  (the `goal-*` cases and `test_cx_d22_*`) passes

### CX-I16 Check a done goal only as it is closed

Summary: CX-I16 Status: done Blocked By: Desc: Report unfinished or excluded-but-needed work of a done goal only while the goal is not yet done at git HEAD.

- *Covers:* `CX-D23`
- *Deliverables:*
  - Code: `src/dq_design/checks/goals.py`, `src/dq_design/checks/approval.py` (`EPHEMERAL`)
  - Unit tests: `tests/test_checks.py` (`cx_d23_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - a goal newly `done` in the working tree reports `goal-done-unfinished` and `goal-excluded-needed`, and one `done` at
    `HEAD` reports neither, also after a later item covers one of its decisions
  - neither finding for a done goal can be written to the baseline, since it depends on `HEAD`
  - `CHANGELOG.md` notes when the two kinds are reported (`TR-D5`), and unit tests pass
- *Implementation Item Dependencies:* `CX-I15`
- *Evidence:* `src/dq_design/checks/goals.py` (`_done_at_head`), `src/dq_design/checks/approval.py` (`EPHEMERAL`,
  `is_ephemeral`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d23_*`) passes


### CX-I17 Accept a revision of an approved decision

Summary: CX-I17 Status: done Blocked By: Desc: The approval guard lets an approved decision that cited a superseded one be revised, and prints a notice.

- *Covers:* `CX-D24`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py`, `src/dq_design/model/docs.py`
  - Unit tests: `tests/test_checks.py` (`cx_d24_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - a revision passes with `notice[newly-revised]`; the edit stays `approved-text-changed` without a new valid revised date, with a changed approval date, without a superseded citation at `HEAD`, or when the only mention is in a sentence about replacement; `CHANGELOG.md` notes the notice and the message; and unit tests pass
- *Implementation Item Dependencies:* `CX-I2`
- *Evidence:* `src/dq_design/checks/approval.py` (`_is_revision`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d24_*`)

### CX-I18 A settings file on another drive

Summary: CX-I18 Status: done Blocked By: Desc: The checks run when --config names a settings file on another Windows drive than the project.

- *Covers:* `CX-D12`, `MC-D8`, `MC-D10`
- *Deliverables:*
  - Code: `src/dq_design/grammar.py`, `src/dq_design/checks/cross.py`, `src/dq_design/checks/approval.py`
  - Unit tests: `tests/test_checks.py` (`cx_d12_*`, `mc_d10_*`)
  - Manual: `none: nothing a user sets or runs changes`
- *Done when:*
  - `check --strict` with `--config` naming a file on another drive than the project finishes without an error
  - a URL in that file is still reported as `notify-url-committed`, naming the file by its full path
- *Implementation Item Dependencies:* `CX-I6`, `MC-I3`, `MC-I4`
- *Evidence:* `rel_on_drive` in `src/dq_design/grammar.py`, used by `src/dq_design/checks/cross.py` and `src/dq_design/checks/approval.py`; `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d12_mc_d10_a_config_file_on_another_drive_is_checked`) passes, and `check --strict` ran with `--config` on a mapped drive `Q:`

### CX-I19 Report a leftover Reading list

Summary: CX-I19 Status: done Blocked By: Desc: The three Reading list checks are gone and a new always-on kind reports each Reading list heading, telling the AI to delete it.

- *Covers:* `CX-D25`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/model/impl.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`cx_d25_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `reading-missing`, `reading-unknown` and `reading-superseded` no longer exist, in the code, the configuration or the tests
  - `reading-list-unsupported` is known to the configuration, always on, and reports a `## Reading list` heading with the
    file and line and a message that says the section is unsupported and the AI should delete it; no finding without the heading
  - `CHANGELOG.md` names the removed and the new kind and says a project with the section gets the new error until it deletes it (`TR-D5`), and unit tests pass
- *Implementation Item Dependencies:* `CX-I17`, `MI-I14`
- *Evidence:* `src/dq_design/checks/cross.py` (`reading-list-unsupported`), `src/dq_design/config.py` (`OTHER_KINDS`),
  `src/dq_design/model/impl.py`, `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d25_*`) passes

### CX-I20 Guard and check the modifies tags

Summary: CX-I20 Status: done Blocked By: Desc: The approval guard allows a backed tag-only edit adding modifies or modified by, and the checks report a mismatch and, when switched on, an untagged modification.

- *Covers:* `CX-D26`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py`, `src/dq_design/checks/cross.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`cx_d26_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - a tag-only edit adding `modifies` or `modified by` passes with `notice[newly-modified]` when the other side names it
    back, and stays `approved-text-changed` otherwise, with a changed text or approval date, or with a dropped or
    unknown target
  - `modifies-mismatch` reports an unknown id and a pair that does not agree, and no finding for a decision that cites a
    modified one
  - `modification-untagged` is in a group that is off by default, reports a decision worded as replacing, extends,
    amends or changing part of an approved decision with no `modifies` for it, tells the AI what to add, and has a quiet
    case
  - `CHANGELOG.md` names the new kinds, the group and the notice (`TR-D5`), and unit tests pass
- *Implementation Item Dependencies:* `MI-I15`, `CX-I19`
- *Evidence:* `src/dq_design/checks/approval.py` (`_added_modifications`, `_unbacked_modification`),
  `src/dq_design/checks/cross.py` (`modifies-mismatch`, `modification-untagged`), `src/dq_design/config.py`
  (`modifications` group), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d26_*`) passes

### CX-I21 Report the old name of Implementation Item Dependencies

Summary: CX-I21 Status: done Blocked By: Desc: A new always-on kind reports each `Depends on items` field, naming the new field name and telling the AI to rename it.

- *Covers:* `CX-D27`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`cx_d27_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `depends-on-items-renamed` is known to the configuration, always on, and reports a `Depends on items` field with the file and line and a message that gives the new name and tells the AI to rename it; no finding without the old field
  - `CHANGELOG.md` names the new kind and says a project with the old field gets the new error until it renames it (`TR-D5`), and unit tests pass
- *Implementation Item Dependencies:* `MI-I16`
- *Evidence:* `src/dq_design/checks/cross.py` (`depends-on-items-renamed`), `src/dq_design/model/impl.py` (`old_depends`),
  `src/dq_design/config.py` (`OTHER_KINDS`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py`
  (`test_cx_d27_*`) passes

### CX-I22 Check Builds On and report wrong ids in Implementation Item Dependencies

Summary: CX-I22 Status: done Blocked By: Desc: Three new always-on kinds report an unknown or retired `Builds On` id and an id of the wrong kind (or a non-id word) in `Implementation Item Dependencies`.

- *Covers:* `CX-D28`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py` (`cx_d28_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `builds-on-unknown`, `builds-on-retired` and `depends-wrong-kind` are known to the configuration, always on, and report as `CX-D28` says, with the file and line where the item has one; no finding for an empty field, `none`, or an id of another project
  - the false-positive cases pass: a finished or approved id in `Builds On` is no finding, and a valid `Implementation Item Dependencies` is no finding
  - `CHANGELOG.md` names the three kinds as a breaking change (`TR-D5`), and unit tests pass
- *Implementation Item Dependencies:* `MI-I18`
- *Evidence:* `src/dq_design/checks/cross.py` (`builds-on-unknown`, `builds-on-retired`, `depends-wrong-kind`),
  `src/dq_design/config.py` (`OTHER_KINDS`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py`
  (`test_cx_d28_*`) passes

### CX-I23 Check the blocked by tag

Summary: CX-I23 Status: done Blocked By: Desc: The checks of `blocked by` on a decision, question, research topic or change: unknown, finished and deferred blockers, a cycle across kinds, and an item that blocks itself.

- *Covers:* `CX-D29`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/config.py` (`OTHER_KINDS` or `CHECK_GROUPS`)
  - Unit tests: `tests/test_checks.py` (`cx_d29_*`)
  - Manual: `docs/conventions.md`
  - Docs: `CHANGELOG.md`
- *Done when:*
  - `blocked-by-unknown` and `blocked-by-finished` also report the tag's ids (`change-deferred-finished` is retired), and `blocked-by-deferred`, the cycle finding and the self-block finding are known to the configuration and always on
  - a cycle is reported once for the whole cycle, with the edges of `Blocked By` and `Implementation Item Dependencies` of implementation items included
  - the false-positive cases pass: an unfinished blocker and a chain that is not a cycle are no finding, and a `done` research topic is not compared with a blocker
  - `CHANGELOG.md` names the new kinds (`TR-D5`), and unit tests pass
- *Implementation Item Dependencies:* `MI-I19`
- *Evidence:* `src/dq_design/checks/cross.py` (`blocker_checks`, the cycle pass), `src/dq_design/config.py`
  (`OTHER_KINDS`: `blocked-by-deferred`, `blocked-by-cycle`, `blocked-by-self`; `change-deferred-finished` removed),
  `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d29_*`, the `blocked-by-*` entries of `CASES`
  and `QUIET`) passes

### CX-I24 The approval guard without a date

Summary: CX-I24 Status: done Blocked By: Desc: The approval guard no longer reads an approval date, accepts the tag edits that `migrate tags` writes from the tag at `HEAD` with no bypass variable, and the kinds `approved-date-invalid` and `approved-undated-new` are removed.

- *Covers:* `CX-D31`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py`, `src/dq_design/config.py` (`CHECK_GROUPS`), `src/dq_design/model/docs.py` (the guard's tag read), the rewrite function of `src/dq_design/tag_grammar.py` (`MI-I20`)
  - Unit tests: `tests/test_checks.py` (`cx_d31_*`: a dropped date, `extends` to `modifies` with `modified by`, `extends ID, which supersedes ID` to `modifies ID; supersedes ID`, a bare `; P-C66` to `settles P-C66`, each accepted with no bypass; a changed text, a changed word and any other tag edit still `approved-text-changed`; `newly-approved` still a notice; the two removed kinds unknown to the configuration)
  - Manual: none here: `TC-I79` writes the "Approved decisions are guarded" text
  - Docs: none here: `TC-I79` writes the one `CHANGELOG.md` entry of `P-C86`, which names the two removed kinds
- *Done when:*
  - the guard compares the tag at `HEAD` with the tag in the working tree after the rewrite of `TC-D89`, and accepts an approved decision whose tag is exactly that rewrite, with the text after the tag unchanged and the `modified by` pairs of `CX-D26`
  - `approved-date-invalid` and `approved-undated-new` are gone from `config.py` and from the checks, and a tag `approved <date>` is not a guard finding
  - `notice[newly-approved]` still compares with `HEAD` and does not read a date
  - the false-positive cases pass (an approved decision with an unchanged tag, and a moved file), and unit tests pass
- *Implementation Item Dependencies:* `MI-I20`
- *Evidence:* `src/dq_design/checks/approval.py` (`_tag_edit_ok`, `_is_revision`, the notice `newly-approved`),
  `src/dq_design/tag_grammar.py` (`guard_rewrite`), `src/dq_design/config.py` (`CHECK_GROUPS`); `tests/test_checks.py`
  (`test_cx_d31_*`, `test_cx_d24_*`, `test_cx_d26_*`, `test_cx_d12_*`) passes. `model/docs.py` needed no change:
  `parse_decisions` already returns the word and the detail of the tag.

### CX-I25 Report a tag or a line that breaks the grammar

Summary: CX-I25 Status: done Blocked By: Desc: `tag-malformed` and `item-line-malformed` report an item whose tag breaks the grammar and a bullet that looks like an item and is not read as one, the research file checks read the `findings` clause, and a malformed line keeps its id known.

- *Covers:* `CX-D30`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/model/docs.py` (the id of a malformed line is registered), `src/dq_design/config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry for the two kinds)
  - Unit tests: `tests/test_checks.py` (`cx_d30_*`: one case per row of the probe in `P-C86`, the id still registered for a malformed tag and for a line with only its case or bolding changed, no id registered when none can be read, the baseline accepts both kinds, the research file checks on `findings`)
  - Manual: none here: `TC-I79` writes the text
  - Docs: none here: `TC-I79` writes the one `CHANGELOG.md` entry of `P-C86`, which names the two kinds
- *Done when:*
  - `tag-malformed` is reported for each fault of `CX-D30` (1), including a second tag (`*(todo)* *(dropped)* text`; parentheses later in the text are no fault), with a message that names the rule, the line and the fix, and for `deferred until` that says to write `blocked; by`
  - `item-line-malformed` is reported for a bullet in a `design.md` that starts with a known prefix and a `D`, `Q` or `R` number and is not read as an item (lower case, not bold, a `*` bullet, a colon)
  - a malformed tag keeps its id registered and does not count the item; a line reported by `item-line-malformed` registers its id only when the id is read with its case or bolding changed
  - `research-file-missing` and `research-file-name` read the path of `findings`, and `done` on a research topic with no `findings` is `tag-malformed`
  - both kinds are in the configuration (`CX-D1`), are never guard kinds and can be put in `design-baseline.txt` and removed with `baseline update`
  - this repository checks clean, `ConfigTests` still checks its non-default fixture clean, and unit tests pass
- *Implementation Item Dependencies:* `MI-I22`
- *Evidence:* `src/dq_design/checks/cross.py` (the two kinds are reported from `model["malformed"]`; the `findings` path
  checks skip a topic whose tag was not read), `src/dq_design/model/docs.py` (`classify_items` collects the malformed
  lines and registers their ids, `CANONICAL_ID_RE`), `src/dq_design/model/build.py` (`malformed`),
  `src/dq_design/config.py` (`OTHER_KINDS`), `src/dq_design/tag_grammar.py` (the shape reasons name `MI-D36`);
  `tests/test_checks.py` (`CASES` `tag-malformed#...` and `item-line-malformed#...`, `QUIET`, `CxD30Tests`:
  `test_cx_d30_*`) passes, and `build --strict` is clean on this repository. `settled-no-settler` and
  `settled-wrong-kind` are kept as a defence that the grammar makes unreachable; `test_cx_d30_settled_no_settler_and_settled_wrong_kind_still_read_by`
  runs them on a model whose tags are changed by hand.

### CX-I26 Note a generated workflow whose pin is old

Summary: CX-I26 Status: done Blocked By: Desc: `check` prints `notice[workflow-pin-old]` for a workflow file under `.github/workflows/` whose `dq-design` pin is older than the installed tool, and never as a finding.

- *Covers:* `CX-D32`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (or the module that prints the stale skill stub note), using the reader of `TR-I12`; `src/dq_design/config.py` if a notice kind is listed there
  - Unit tests: `tests/test_checks.py` (`cx_d32_*`: an older pin prints the note with the file, both versions and the regenerate command; an equal or newer pin, a workflow with no pin and a repository with no workflows print nothing; `--strict` still passes; the baseline is not asked to hold it)
  - Manual: none here: `TC-I82` writes the page
  - Docs: none here: `TC-I82` writes the one `CHANGELOG.md` entry of `P-C88`
- *Done when:*
  - the note is printed once per stale file and the run's exit code and finding counts are unchanged
  - a `.yml` and a `.yaml` file are both read, and a file with no pin of `TR-D22` is not looked at
  - this repository checks clean and unit tests pass
- *Implementation Item Dependencies:* `TR-I12`
- *Evidence:* `src/dq_design/checks/cross.py` (`workflow_pin_notices`, which reads each `*.yml` and `*.yaml` under
  `.github/workflows/` with `read_pin` of `src/dq_design/workflow_pin.py` and compares the numbers), `src/dq_design/cli.py`
  (the notices of the run get it, so it prints as `notice[workflow-pin-old]` and is never a finding or in the baseline);
  `tests/test_checks.py` (`WorkflowPinNoticeTests`: `test_cx_d32_*`) passes. No `config.py` change: notice kinds are not
  listed there.

### CX-I27 The guard and the citation check read the new tag shapes

Summary: CX-I27 Status: done Blocked By: Desc: The approval guard reads an `and` list of ids in `modifies` and `modified by`, and `cites-superseded` does not report the id of a `by` clause of a `superseded; by` tag.

- *Covers:* `CX-D31`, `CX-D3`
- *Deliverables:*
  - Code: `src/dq_design/grammar.py` (`modifies_re`, `modified_by_re`), `src/dq_design/checks/source.py` (`SENTENCE_END`, used by `sentence_at`)
  - Unit tests: `tests/test_checks.py` (`cx_d31_*`: an approved decision whose tag gains `modifies A and B` or `modified by A and B` is accepted with no bypass, and a list whose other side does not name it back is refused; `cx_d3_*`: the `by` id of a `superseded; by` tag is no citation, a real citation of a superseded decision is still reported)
  - Manual: none: a bug fix of the checks, no change of what they promise
  - Docs: none here: the `CHANGELOG.md` entry of `P-C86` covers it
- *Done when:*
  - the guard accepts the tag edit of `CX-D31` (2) when `modifies` or `modified by` lists ids with `, ` or ` and `
  - `build --strict` reports no `cites-superseded` for the id after `superseded; by`, and still reports a genuine citation
  - this repository checks clean and unit tests pass
- *Evidence:* `src/dq_design/grammar.py`, `src/dq_design/checks/source.py`; `tests/test_checks.py`
  (`test_cx_d31_the_guard_reads_an_and_list_of_ids_in_modifies_and_modified_by`,
  `test_cx_d3_a_by_clause_of_a_superseded_tag_is_no_citation`) passes.
### CX-I28 Report a change or a goal that breaks the grammar

Summary: CX-I28 Status: done Blocked By: Desc: `check` reports `change-malformed` and `goal-malformed`, and the kinds that they replace are gone.

- *Covers:* `CX-D33`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry)
  - Unit tests: `tests/test_checks.py` (`cx_d33_*`: each finding, the false-positive cases, and the removal of `change-deferred-finished` and `change-folded`)
  - Manual: none here: `TC-I92` writes the text
  - Docs: none here: `TC-I92` writes the one `CHANGELOG.md` entry of `P-C90`
- *Done when:*
  - each rule of `CX-D33` (1) and (2) has a test, and the two kinds are in the ratchet
  - this repository checks clean and unit tests pass
- *Evidence:* `src/dq_design/checks/goals.py` (`malformed_checks`, `SUMMARY_FIRST`), `src/dq_design/checks/cross.py` (the
  change loop reports `change-malformed`, the `superseded` rule replaces `change-folded`), `src/dq_design/config.py`
  (`change-malformed` in the `changes` group, `goal-malformed` in the `goals` group), `src/dq_design/model/build.py` (an
  unreadable Summary line of a change or a goal is no longer a problem that stops `--strict` and cannot be baselined);
  `tests/test_checks.py` (`test_cx_d33_*`, and the `change-malformed*` and `goal-malformed*` cases) passes.
- *Implementation Item Dependencies:* `MI-I23`


### CX-I29 The guard allows an identical move to the archive and two findings report what is left

Summary: CX-I29 Status: done Blocked By: Desc: The approval guard allows an archive move only when the text is identical to `HEAD`, `decision-unarchived` and `archive-orphan` are reported, and the checks read the status of an archived decision from its stub.

- *Covers:* `CX-D35`, `CX-D36`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py` (the identical-move rule), `src/dq_design/checks/cross.py` (the two kinds, and the status read from the stub), `src/dq_design/config.py` (the kinds in `OTHER_KINDS`)
  - Unit tests: `tests/test_checks.py` (`cx_d35_*`: an identical move passes; an entry that differs by one character, a removed stub and a decision moved out of the archive are guard violations; `decision-unarchived` and `archive-orphan` are reported and fixed; a citation of an archived id is not dangling; `cites-superseded` is as before; a false-positive case for a decision that is not superseded)
  - Manual: `docs/conventions.md` (the two kinds)
  - Docs: `src/dq_design/skill/references/conventions.md` (the two kinds), `CHANGELOG.md` (the two new kinds, `TR-D5`)
- *Done when:*
  - the guard, the two findings and the citation rules behave as `CX-D35` says, the variant fixture of `ConfigTests` checks clean, and the unit tests pass
- *Implementation Item Dependencies:* `MI-I28`
- *Evidence:* `src/dq_design/checks/approval.py` (`_archive_findings`, `_entry_is_identical`, `_absorb`), `src/dq_design/model/docs.py` (`parse_archive_lines`), `src/dq_design/checks/cross.py` (`decision-unarchived`, `archive-orphan`, the entry heading is no citation, `decision_text_ids` reads an archived text), `src/dq_design/config.py` (`OTHER_KINDS`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`CxD35Tests.test_cx_d35_*`, `test_cx_d36_*`) passes. This repository has superseded decisions that are not archived yet, so `build --strict` reports `decision-unarchived` for them until they are archived.

### CX-I30 A stub with no entry in the archive is reported

Summary: CX-I30 Status: done Blocked By: Desc: `stub-without-entry` reports a stub in `design.md` whose `## <id>` entry is missing from the `archive.md` of the same folder.

- *Covers:* `CX-D37`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the new kind), `src/dq_design/config.py` (the kind in `OTHER_KINDS`)
  - Unit tests: `tests/test_checks.py` (`cx_d37_*`: a stub with no entry is reported; a stub with its entry is not; a stub in a folder with no `archive.md` is reported; a decision that merely mentions the stub text is not; the variant fixture of `ConfigTests` checks clean)
  - Manual: `docs/conventions.md` (the kind)
  - Docs: `src/dq_design/skill/references/conventions.md` (the kind), `CHANGELOG.md` (the new kind, `TR-D5`)
- *Done when:*
  - the finding behaves as `CX-D37` says and the unit tests pass
- *Implementation Item Dependencies:* `CX-I29`
- *Evidence:* `src/dq_design/checks/cross.py` (`stub-without-entry`), `src/dq_design/config.py` (`OTHER_KINDS`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`CxD35Tests.test_cx_d37_*`) passes

### CX-I31 The checks match a supersedes clause and report a long chain

Summary: CX-I31 Status: done Blocked By: Desc: `supersedes-mismatch` is reported and `notice[modification-chain-deep]` is printed as `CX-D38` says, with the `modification_chain_depth` setting.

- *Covers:* `CX-D38`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/config.py` (the finding kind, the notice, the setting)
  - Unit tests: `tests/test_checks.py` (`cx_d38_*`: a matched clause is clean; a clause naming a decision that is superseded by another is reported; two decisions superseded by one with no clause are reported; a chain of two modifiers prints the notice by default and no finding; depth 0 prints none; the setting changes the number; false-positive cases for a one-to-one supersession with and without a clause)
  - Manual: `docs/conventions.md` (the finding kind, the notice and the setting)
  - Docs: `CHANGELOG.md` (the `P-C116` entry shared with `MI-I29`)
- *Done when:*
  - the checks behave as `CX-D38` says and `--show-config` prints the setting
  - this repository checks clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I29`
- *Evidence:* `src/dq_design/checks/cross.py` (`supersedes-mismatch`, `modification_chain_notices`), `src/dq_design/cli.py` (the notice is printed with the others), `src/dq_design/config.py` (`OTHER_KINDS`, `modification_chain_depth`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`CxD38Tests.test_cx_d38_*`) passes

### CX-I32 `cites-superseded` ignores a citation inside an entry of the archive

Summary: CX-I32 Status: done Blocked By: Desc: `cites-superseded` reports nothing for a citation inside an entry of `archive.md`, and still reports one in a `design.md`.

- *Covers:* `CX-D40`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the `cites-superseded` scan skips the text of `archive.md`)
  - Unit tests: `tests/test_checks.py` (`cx_d40_*`: a citation of a superseded decision inside an archive entry is not reported; the same citation in a `design.md` is; a citation of an archived decision in a `design.md` is still reported; the variant fixture of `ConfigTests` checks clean)
  - Manual: `docs/conventions.md` (what `cites-superseded` skips)
  - Docs: `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md` (`TR-D5`)
- *Done when:*
  - the finding behaves as `CX-D40` says and the unit tests pass
  - `build --strict` is clean on a clone where a consolidation left a citation in archived text
- *Evidence:* `src/dq_design/checks/cross.py` (`cites-superseded` skips `archive.md`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`; `tests/test_checks.py` (`CxD35Tests.test_cx_d40_*`) passes

### CX-I33 A decision that heads more than one Coverage row is reported

Summary: CX-I33 Status: done Blocked By: Desc: `coverage-repeated` reports a decision that heads more than one row of a Coverage table, with the fix, and the two rows of `OV-D22` are merged.

- *Covers:* `CX-D41`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the new kind), `src/dq_design/config.py` (the kind in `OTHER_KINDS`)
  - Unit tests: `tests/test_checks.py` (`cx_d41_*`: two rows for one decision are reported with both lines and the fix; one row listing several items is not; the same decision in the tables of two subsystems is not; a `none` row beside an item row is reported; the variant fixture of `ConfigTests` checks clean)
  - Manual: `docs/conventions.md` (the one-row rule and the kind)
  - Docs: `src/dq_design/skill/references/conventions.md` (the rule and the kind), `design/output/overview/implementation.md` (the two `OV-D22` rows merged into one row), `CHANGELOG.md` (the new kind, `TR-D5`)
- *Done when:*
  - the finding behaves as `CX-D41` says and the unit tests pass
  - this repository checks clean with no baselined `coverage-repeated` finding
- *Evidence:* `src/dq_design/checks/cross.py` (`coverage-repeated`), `src/dq_design/config.py` (`OTHER_KINDS`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `design/output/overview/implementation.md` (the `OV-D22` rows merged); `tests/test_checks.py` (`test_cx_d41_*`) passes

### CX-I34 `cites-superseded` ignores a citation inside a research findings file

Summary: CX-I34 Status: done Blocked By: Desc: `cites-superseded` reports nothing for a citation inside a findings file under a `research/` folder, and still reports one in a research topic line of a `design.md`.

- *Covers:* `CX-D42`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the `cites-superseded` scan skips the files under a `research/` folder of the design tree)
  - Unit tests: `tests/test_checks.py` (`cx_d42_*`: a citation of a superseded decision in a research findings file is not reported; the same citation in a research topic line of a `design.md` is; a citation in an archive entry is still not reported; the variant fixture of `ConfigTests` checks clean)
  - Manual: `docs/conventions.md` (what `cites-superseded` skips)
  - Docs: `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md` (the `P-C120` entry)
- *Done when:*
  - the finding behaves as `CX-D42` says and the unit tests pass
- *Evidence:* `src/dq_design/checks/cross.py` (`cites-superseded` skips files under a `research/` folder), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`; `tests/test_checks.py` (`CxD35Tests.test_cx_d42_*`) passes
- *Implementation Item Dependencies:* `CX-I32`

### CX-I35 `change-question-ref` follows a superseded decision to a live one in a done change

Summary: CX-I35 Status: done Blocked By: Desc: `change-question-ref` accepts, in a `done` change, a question tag naming a superseded decision whose `superseded by` chain reaches an approved decision, and rejects the other cases as before.

- *Covers:* `CX-D43`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (`question_ref_problem` follows `superseded by` for a decision in a `done` change)
  - Unit tests: `tests/test_checks.py` (`cx_d43_*`: a `done` change whose question is settled by a superseded decision with a live successor is clean, also through two steps; a chain ending in no approved decision is reported; an `accepted` change naming a superseded decision is reported; a dropped item is reported; the variant fixture of `ConfigTests` checks clean)
  - Manual: `docs/conventions.md` (the rule of `change-question-ref`)
  - Docs: `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md` (the `P-C120` entry)
- *Done when:*
  - the finding behaves as `CX-D43` says and the unit tests pass
  - this repository checks clean
- *Evidence:* `src/dq_design/checks/cross.py` (`superseded_reaches_approved`, used by `question_ref_problem`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`; `tests/test_checks.py` (`CxD35Tests.test_cx_d43_*`) passes
- *Implementation Item Dependencies:* `CX-I32`

### CX-I36 A second revision replaces the date of the `revised` clause

Summary: CX-I36 Status: done Blocked By: Desc: the approval guard accepts the replacement of the date of the `revised` clause of an approved decision by a later date that is not in the future, `notice[newly-revised]` is printed when the date differs from `HEAD`, and `consolidate` replaces the date instead of adding a second clause.

- *Covers:* `CX-D44`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py` (the revision rules of `CX-D24` and `CX-D39` accept a changed `revised` date, and the notice compares with `HEAD`), `src/dq_design/consolidate.py` (`_mark_revised` replaces the date of an existing clause)
  - Unit tests: `tests/test_checks.py` (`cx_d44_*`: a revision of a decision already revised on an earlier date replaces the date and is accepted; an earlier or future date is refused; a repeated `revised` clause stays `tag-malformed`; `notice[newly-revised]` is printed for the new date; `consolidate` on a decision already revised leaves one clause with today's date)
  - Manual: `docs/conventions.md` (the one `revised` clause and the second revision)
  - Docs: `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/decisions.md`, `CHANGELOG.md` (the `P-C120` entry)
- *Done when:*
  - the guard, the notice and `consolidate` behave as `CX-D44` says and the unit tests pass
  - this repository checks clean
- *Evidence:* `src/dq_design/checks/approval.py` (`_revised_date`, used by `_is_revision` and `_consolidation_tag_edit`), `src/dq_design/consolidate.py` (`_mark_revised`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/decisions.md`; `tests/test_checks.py` (`test_cx_d44_*`, `test_cx_d24_*`) passes
- *Implementation Item Dependencies:* `TC-I112`

### CX-I37 An item that names a decision twice in its `Covers:` field is reported

Summary: CX-I37 Status: done Blocked By: Desc: `coverage-repeated` also reports an implementation item whose `Covers:` field names the same decision more than once, with the item, the decision and the fix.

- *Covers:* `CX-D59`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the `coverage-repeated` check reads each item's `Covers:` field and reports a repeated id)
  - Unit tests: `tests/test_checks.py` (`cx_d59_*`: a `Covers:` field that repeats one decision is reported with the item, the decision and the line; a decision named once, or by two different items, is not; `Covers: none (<reason>)` is not read as an id; a project's baseline holds the finding; the variant fixture of `ConfigTests` checks clean)
  - Manual: `docs/conventions.md` (the `Covers:` field names a decision once, and the finding)
  - Docs: `src/dq_design/skill/references/conventions.md` (the same), `CHANGELOG.md` (`coverage-repeated` also reports it, `TR-D5`)
- *Done when:*
  - the finding behaves as `CX-D59` says and the unit tests pass
  - this repository checks clean with no baselined `coverage-repeated` finding
- *Implementation Item Dependencies:* `CX-I33`
- *Evidence:* `src/dq_design/checks/cross.py` (`coverage-repeated` in the coverage pass; the decisions of a `Covers:` field are then read once each), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d59_*`) passes, the variant fixture of `ConfigTests` checks clean, and this repository checks clean.

### CX-I38 `id-gap` is silent when `next-id` is enabled

Summary: CX-I38 Status: done Blocked By: Desc: `id-gap` reports nothing when `[ids] enabled` is true and reports gaps as before when it is false.

- *Covers:* `CX-D46`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the `id-gap` pass is skipped when `[ids] enabled` is true)
  - Unit tests: `tests/test_checks.py` (`cx_d46_*`: a gap with `[ids] enabled = true` is not reported, the old range of a repository that began before `next-id` included; the same gap with `[ids] enabled = false` is reported as before; the variant fixture of `ConfigTests` checks clean)
  - Manual: `docs/conventions.md` (a gap is reported only when `[ids] enabled` is false)
  - Docs: `src/dq_design/skill/references/conventions.md` (the same), `CHANGELOG.md` (`id-gap` is silent when `next-id` is enabled, `TR-D5`)
- *Done when:*
  - the check behaves as `CX-D46` says and the unit tests pass
  - this repository checks clean with no baselined `id-gap` finding
- *Implementation Item Dependencies:* `CX-I3`
- *Evidence:* `src/dq_design/checks/cross.py` (the `id-gap` pass reports only when `[ids] enabled` is false), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d46_*`) passes, the variant fixture of `ConfigTests` checks clean, and this repository checks clean.

### CX-I39 A goal is a defined id

Summary: CX-I39 Status: done Blocked By: Desc: `model["defined"]` holds the goals, so `project-id-unresolved`, the HTML copies and the links into a checkout know a goal, and the special cases for a goal are gone.

- *Covers:* `CX-D47`
- *Deliverables:*
  - Code: `src/dq_design/model/build.py` (`defined` also holds each goal id and its file); `src/dq_design/grammar.py` (one pattern for the ids that are a whole file, a change or a goal); `src/dq_design/output/copies.py`, `src/dq_design/output/html.py`, `src/dq_design/output/foreign.py` (no `#<id>` anchor and the whole-file heading rule for a goal as for a change, and the HTML copy of a goal file); `src/dq_design/ids.py` (the goal union in `tree_ids` and the goal and change fallback of the `id-unreserved` text removed where `defined` does the same); `src/dq_design/model/show.py` (the separate goal branch removed, the kind still told apart)
  - Unit tests: `tests/test_checks.py` (`cx_d47_*`: a `<project>-<goal id>` that the checkout defines is not reported and one it lacks is reported as before; a goal id is in `defined`; a link to a goal, in the HTML copies and into a checkout, has no anchor; the goal file has an HTML copy; `show` prints a goal, a change and an item as before; `next-id` and `id-unreserved` give the same results as before; the variant fixture of `ConfigTests` checks clean)
  - Manual: `docs/conventions.md` (the HTML copies include the goal files)
  - Docs: `src/dq_design/skill/references/conventions.md` (the same, if it says which files get a copy), `CHANGELOG.md` (a cited goal is no longer reported, is linked and has an HTML copy, `TR-D5`)
- *Done when:*
  - the behaviour is as `CX-D47` says and the unit tests pass
  - no `goal` special case is left that only existed because `defined` lacked goals
  - this repository checks clean with no baselined `project-id-unresolved` finding, the goal of another project cited in `P-C43` included
- *Implementation Item Dependencies:* `CX-I13`
- *Evidence:* `src/dq_design/model/build.py` (`defined` holds each goal), `src/dq_design/grammar.py` (`whole_file_id_re`), `src/dq_design/output/copies.py`, `src/dq_design/output/html.py`, `src/dq_design/output/foreign.py`, `src/dq_design/ids.py`, `src/dq_design/model/show.py`, `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d47_*`) passes, the variant fixture of `ConfigTests` checks clean, and this repository checks clean.
### CX-I40 Rationale checks and the decision-length warning

Summary: CX-I40 Status: done Blocked By: Desc: `rationale-orphan` and `rationale-missing` (group `rationale`, on by default) and `decision-too-long` (a finding held by the baseline, on by default, `[checks] decision_max_chars`, default 1400, counted in characters so that one long line counts as it does wrapped) are reported, with their kinds and the setting in `config.py`.

- *Covers:* `CX-D48`, `CX-D49`, `CX-D50`, `CX-D51`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the four checks: `rationale-orphan`, `rationale-missing`, `decision-too-long`, `decision-multiple-lists`; and `cites-superseded` leaving a file under `rationale/` unscanned, `CX-D51`), `src/dq_design/consolidate.py` (leaves a rationale file alone), `src/dq_design/config.py` (the group, the kind, the validated setting)
  - Unit tests: `tests/test_checks.py` (`cx_d48_*`, `cx_d49_*`: an orphan file, a file without the clause, a clause without a file, a clean pair, a decision over the limit with and without a file, a decision written as one long line and the same text wrapped counting the same, blank lines adding nothing, a superseded stub, a new long decision failing and a baselined one staying known, the setting changed, `cx_d51_*`: a rationale file that cites a superseded decision is not reported and `consolidate` leaves it alone, while the same citation in a `design.md` is reported; `cx_d50_*`: no list, one list, two lists, a list nested in an item, a list starting at 2 and a mid-line `1.` not counted, a superseded stub, and `ConfigTests` clean on the variant fixture)
  - Manual: `docs/conventions.md` (the three finding kinds and the setting, equal to `references/conventions.md`)
  - Docs: `CHANGELOG.md` (`TR-D5`, with the entry of `P-C117`; it says that a project with long decisions runs `baseline update --allow-new` once after the upgrade, which an agent never does)
  - Baseline: `design/design-baseline.txt` of this repository, updated by the user once the check exists
- *Done when:*
  - each of the three kinds fires on its case and on nothing else, and each message names the fix
  - a project with no rationale folder and no clause sees no new finding
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I30`
- *Evidence:* `src/dq_design/checks/cross.py` (`rationale_checks`, `decision-too-long`, `decision-multiple-lists`, the `rationale/` exemption of `cites-superseded`), `src/dq_design/consolidate.py`, `src/dq_design/config.py`, `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`; `tests/test_checks.py` (`test_cx_d48_*`, `test_cx_d49_*`, `test_cx_d50_*`, `test_cx_d51_*` in `CxI40Tests`) passes and the variant fixture of `ConfigTests` checks clean. This repository's own `build --strict` reports the `decision-too-long` findings of its existing long decisions until the user runs `baseline update --allow-new` once; `CHANGELOG.md` is left to `TC-I117`.

### CX-I41 The title checks and the length limit counted after the title

Summary: CX-I41 Status: done Blocked By: Desc: `title-missing` and `title-too-long` report a record without a title and a title over 80 characters, in the `titles` group, and `decision-too-long` counts the text after the title.

- *Covers:* `CX-D52`, `CX-D53`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the two checks and the count after the title), `src/dq_design/config.py` (both kinds in `CHECK_GROUPS`, the group on by default)
  - Unit tests: `tests/test_checks.py` (`cx_d52_*`, `cx_d53_*`: a missing title, a title of 80 and 81 characters, a superseded stub that is not over the limit because of `Archived: see archive.md.`, a decision that stays under `decision_max_chars` once titled, the group switched off, no finding for an item, goal or change; `ConfigTests` clean on the variant fixture)
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`)
  - Docs: `CHANGELOG.md` (`TR-D5`, the entry of `P-C124` says the group is on by default and how to switch it off)
- *Done when:*
  - an untitled record is `title-missing` and a title over 80 characters is `title-too-long`, each with a message that names the fix
  - a decision's length is counted over the text after its title, and a superseded stub never exceeds the title limit by its stub words
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I31`
- *Evidence:* `src/dq_design/checks/cross.py` (`title-missing`, `title-too-long`, `TITLE_MAX_CHARS`, the `decision-too-long` count after `split_title`), `src/dq_design/config.py` (the group `titles` in `CHECK_GROUPS` and the default), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_cx_d52_*`, `test_cx_d53_*` in `CxI41Tests`, and a case for each kind) passes and the variant fixture of `ConfigTests` checks clean. The fixture records of the tests are untitled, so the test `write` helper switches the group off in a fixture `dq-design.toml`; this repository sets `titles = false` in its own `dq-design.toml` until the migration of `TC-I122` titles its records.

### CX-I43 The checks read the clause `until` of `deferred`

Summary: CX-I43 Status: done Blocked By: Desc: `check` reports an `until` that names an unknown id, the record itself or a cycle of `until` records, stops reporting `deferred; until` as an old spelling, and names both fixes for `deferred until`.

- *Covers:* `CX-D54`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (`deferred-until-unknown`, `deferred-until-self`, `deferred-until-cycle`, the message of the old spelling), `src/dq_design/config.py` (the three kinds in `OTHER_KINDS`)
  - Unit tests: `tests/test_checks.py` (`cx_d54_*`: an unknown id, a self name, a cycle reported once, a chain that is no cycle, a named record that is not deferred or is finished raising nothing, `blocked-by-deferred` and `goal-needs-deferred` unchanged, `deferred until` naming both fixes, the three kinds baselined)
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`)
- *Done when:*
  - each of the three kinds fires on its case and on nothing else
  - `deferred; until` raises no finding and `deferred until` names `deferred; until` and `blocked; by`
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I34`
- *Evidence:* `src/dq_design/checks/cross.py` (`deferred-until-unknown`, `-self`, `-cycle`, from the `until` edges of tags and changes), `src/dq_design/config.py` (the three kinds in `OTHER_KINDS`), `src/dq_design/change_grammar.py` (the message of the old change spelling names both fixes; the message of the tag spelling already did, from `MI-I34`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`; `tests/test_checks.py` (`test_cx_d54_*` in `DeferredUntilChecksTests`, a case in `CASES` for each kind, and the `deferred; until` assertion of `test_cx_d30_the_message_names_the_rule_the_line_and_the_fix`) passes. `CHANGELOG.md` is left to `MI-I36`.

### CX-I44 `change-unfinished` leaves out a deferred spawned record

Summary: CX-I44 Status: done Blocked By: Desc: a `done` change that spawned a deferred record is not reported by `change-unfinished`, and is reported again once that record is taken up.

- *Covers:* `CX-D54`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the test of `change-unfinished`)
  - Unit tests: `tests/test_checks.py` (`cx_d54_*`: a done change with a deferred spawned record checks clean, the same record `todo` is reported)
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`)
- *Done when:*
  - a `done` change that spawned a deferred record raises no `change-unfinished`
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/checks/cross.py` (the `change-unfinished` loop skips a spawned record whose state is `deferred`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`; `tests/test_checks.py` (`test_cx_d54_a_done_change_with_a_deferred_spawned_record_is_not_unfinished`, `test_cx_d54_a_spawned_record_taken_up_again_is_reported_by_change_unfinished`) passes. `CHANGELOG.md` is left to `MI-I36`.

### CX-I45 `change-question-ref` accepts a deferred question or decision in a done change

Summary: CX-I45 Status: done Blocked By: Desc: a `done` change whose question tag names a deferred question or decision checks clean; every other state is still rejected.

- *Covers:* `CX-D55`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (`question_ref_problem`)
  - Unit tests: `tests/test_checks.py` (`cx_d55_*`: a done change citing a deferred question or decision checks clean, a `todo` question and a `proposed` decision are still reported)
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`), the `change-question-ref` line
  - `CHANGELOG.md`
- *Done when:*
  - a `done` change whose question is settled by a deferred question raises no `change-question-ref`
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/checks/cross.py` (`question_ref_problem` lets a `done` change name a `deferred` question or decision), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md` (the `change-question-ref` line), `CHANGELOG.md` (in the entry of `P-C134`); `tests/test_checks.py` (`test_cx_d55_a_done_change_may_cite_a_deferred_question_or_decision`, `test_cx_d55_other_states_are_still_reported_in_a_done_change`) passes.

### CX-I46 The approval guard accepts the fix of a held citation

Summary: CX-I46 Status: done Blocked By: Desc: the approval guard compares an approved decision's text with its text at `HEAD` after masking each held citation, and accepts an equal `revised` date for that edit, so the AI can correct a citation that `consolidate` held back.

- *Covers:* `CX-D56`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py` (`_repointed` and `_is_revision` mask each held citation, the old id or the new one with or without a number, with the function `held_citation` of `consolidate.py` (`TC-I131`); `_revised_date` accepts a date equal to the one at `HEAD` for this edit only)
  - Unit tests: `tests/test_checks.py` (`cx_d56_*`: the correction of `TC-D33 (2)` to `TC-D110 (3)` in an approved decision is accepted, with a `revised` date equal to the one at `HEAD` and with a later one; the same edit made before `consolidate` runs is accepted; a changed word, an added sentence and a number changed after an id that carried none at `HEAD` are `approved-text-changed`; an equal date is still refused for any other revision)
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`), the passage on the approval guard
  - Docs: `src/dq_design/skill/references/conventions.md`
- *Done when:*
  - a consolidation followed by the correction of every held citation in an approved decision, on the day of the consolidation, passes the approval guard without the bypass variable
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I131`
- *Evidence:* `src/dq_design/checks/approval.py` (`_held_fix` masks each held citation, the old id or the new one with or without a number, with `held_citation` of `consolidate.py`; `_is_revision` accepts it and `_revised_date` takes an equal date for it only), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`; `tests/test_checks.py` (`test_cx_d56_the_correction_of_a_held_citation_passes_with_an_equal_date_and_with_a_later_one`, `test_cx_d56_the_same_edit_after_consolidate_ran_is_accepted`, `test_cx_d56_a_changed_word_an_added_sentence_or_a_number_after_an_id_without_one_is_refused`, `test_cx_d56_an_equal_date_is_refused_for_any_other_revision`) passes. `CHANGELOG.md` is left to the completion of `P-C136`.

### CX-I48 A named point must exist

Summary: CX-I48 Status: done Blocked By: Desc: `decision-point-unknown` reports a point that the named decision does not have, and a point on the wrong id or a malformed group is a malformed tag or field.

- *Covers:* `CX-D58`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the check, with `clause_points()`), `src/dq_design/config.py` (`OTHER_KINDS`)
  - Unit tests: `tests/test_checks.py` (`cx_d58_*`, with the false-positive cases: a decision with no list, the points of the carrier in `modified by`, a superseded decision; `ConfigTests` still checks clean)
  - Manual: none (`MI-I44` writes the text)
- *Done when:*
  - `CX-D58` (1): a point that the decision's one numbered list lacks is `decision-point-unknown`, and a decision with no list has no point.
  - `CX-D58` (2): the check runs on `modifies`, `modified by` (against the decision that carries the tag), `see`, `Covers:` and `Builds On:`, and a superseded decision is `cites-superseded` only.
  - `CX-D58` (3): a point after an id that is not a decision, a range, a group that is not numbers and an id named twice are `tag-malformed` or `implementation-malformed`.
  - `CX-D58` (5): the kind is in `config.py` and a test fails without it.
- *Implementation Item Dependencies:* `MI-I41`, `MI-I42`
- *Evidence:* `src/dq_design/checks/cross.py` (`clause_points` reads the one numbered list; the check runs on the `modifies`, `modified by` (against the carrier), `see`, `Covers:` and `Builds On:` points of live decisions only), `src/dq_design/model/docs.py` (`see_points` of a tag), `src/dq_design/config.py` (`decision-point-unknown` in `OTHER_KINDS`); `tests/test_checks.py` (`test_cx_d58_*` in `CxD58Tests`) passes and the variant fixture of `ConfigTests` checks clean. The malformed forms (a point after a non-decision, a range, a non-number group, an id named twice) are read by `refs.py` (`MI-I41`, `MI-I42`). `CHANGELOG.md` is left to `MI-I44`.

### CX-I49 A repeated cover is malformed

Summary: CX-I49 Status: done Blocked By: Desc: A `Covers:` or `Builds On:` field that names a decision twice is `implementation-malformed` with the fix in its message, and `coverage-repeated` reports only a decision that heads two Coverage rows.

- *Covers:* `CX-D59`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (`coverage-repeated` no longer reads `Covers:`), `src/dq_design/item_grammar.py` (the message of the repeat, with the merged text), `src/dq_design/model/impl.py` if the model keeps the repeat
  - Unit tests: `tests/test_checks.py` (`cx_d59_*`; the test of `CX-D45` is replaced, and the false-positive cases stay: a decision named once, in two implementation items, and `Covers: none (<reason>)`)
  - Manual: none (`MI-I44` writes the text)
- *Done when:*
  - `CX-D59` (1): a decision named twice in `Covers:` or in `Builds On:` is one `implementation-malformed` finding with the implementation item, the decision and the line.
  - `CX-D59` (2): the message says to name the decision once, shows the merged text with the points joined, and says to reread `Done when` and `Deliverables`.
  - `CX-D59` (3): `coverage-repeated` reports a decision that heads two Coverage rows and nothing in a `Covers:` field, and `config.py` is unchanged.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I42`
- *Evidence:* `src/dq_design/item_grammar.py` (`_repeat_reason()` replaces the generic repeat reason of the shared reader in `_refs()` with the fix: name each decision once, the merged text with the points joined through `merge_refs()`, and reread `Done when` and `Deliverables`; the finding cites the line of the field), `src/dq_design/checks/cross.py` (the `Covers:` repeat check of `coverage-repeated` is removed, the Coverage-row check stays), `config.py` unchanged; `tests/test_checks.py` (`test_cx_d59_*` for the `Covers:` and `Builds On:` repeats, the merged text, the field line, and the false-positive cases: a decision named once, in two implementation items, `Covers: none (<reason>)`) passes and the variant fixture of `ConfigTests` checks clean. `docs/conventions.md` and `references/conventions.md` no longer say that a repeated `Covers:` is `coverage-repeated`; the rest of the manual and `CHANGELOG.md` are left to `MI-I44`.

### CX-I50 The guard's message names `init`

Summary: CX-I50 Status: done Blocked By: Desc: the approval guard's message names `dq-design init` where it names `dq-design migrate tags`, and a test shows that the rewrite of the step `tag-spellings` passes the guard with no exemption.

- *Covers:* `CX-D60`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py` (the message of `approved-text-changed` for a tag edit, and the docstrings that name the command)
  - Unit tests: `tests/test_checks.py` (`cx_d60_*`: the tag an approved decision gets from the step `tag-spellings` is accepted with no bypass variable; any other tag edit is `approved-text-changed`; the message names `dq-design init`)
  - Manual: none (`TC-I158` writes the text)
- *Done when:*
  - `CX-D60` (1): the rewrite of the step is accepted and every other edit of an approved decision's tag is refused
  - `CX-D60` (2): no message of the guard names `migrate tags`
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `TC-I149`
- *Evidence:* `src/dq_design/checks/approval.py` (the message of `approved-text-changed` for a tag edit and the docstrings name `dq-design init`, not a command; the guard compares the tag with the rewrite of `tag_grammar.guard_rewrite` and reads no command); `tests/test_checks.py` (`test_cx_d60_the_rewrite_of_the_step_tag_spellings_passes_the_guard_with_no_exemption`, `test_cx_d60_any_other_tag_edit_is_refused_and_the_message_names_init`) passes

### CX-I51 The checks for a replaced decision

Summary: CX-I51 Status: done Blocked By: Desc: `replaces-mismatch` and `covers-replaced` exist, the three superseded-citation kinds are silent for a replaced id, and the guard accepts the tag edit to `replaced; by`.

- *Covers:* `CX-D61`, `CX-D62`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the matching, `covers-replaced`, and `decision-unarchived` and `archive-orphan` for a replaced decision), `src/dq_design/checks/source.py` (`source-superseded-ref` skips a replaced id), `src/dq_design/checks/approval.py` (the edit to `replaced; by NEW`, and the move of a replaced body into `archive.md`), `src/dq_design/config.py` (the two kinds), `CHANGELOG.md` (one entry for `P-C144`: the status `replaced`, the clause `replaces`, the two kinds, that a citation of a replaced id is silent, and that a project that writes `replaced` needs this release, `TC-D150` (3))
  - Unit tests: `tests/test_checks.py` (`cx_d61_*`, `cx_d62_*`, with the false-positive cases: a done item that covers a replaced decision, and a comment that cites one)
  - Manual: none (`TC-I159` writes the text)
- *Done when:*
  - `CX-D61` (1): a `replaces` with no matching `replaced; by`, and the reverse, is `replaces-mismatch`.
  - `CX-D61` (2): a citation of a replaced id raises none of `cites-superseded`, `covers-superseded` and `source-superseded-ref`.
  - `CX-D61` (3): a `todo`, `blocked` or `in progress` implementation item that covers a replaced decision is `covers-replaced`, and a `done` or `dropped` one is not.
  - `CX-D61` (4): the edit of an approved decision to `replaced; by NEW` is accepted only when `NEW` names it in `replaces`.
  - `CX-D61` (5): the kinds are in `config.py` and the `CHANGELOG.md` entry names them.
  - `CX-D62` (1) and (2): the guard allows the move of a replaced body when the entry equals the text at `HEAD`, a replaced decision left in `design.md` is `decision-unarchived`, and an entry whose stub is neither `superseded` nor `replaced` is `archive-orphan`.
  - `CX-D62` (3): the guard test for `replaced; by NEW` runs the rule of `CX-D35` (1), as for `superseded; by`.
- *Implementation Item Dependencies:* `MI-I45`
- *Evidence:* `src/dq_design/checks/cross.py` (`replaces-mismatch` both ways, `covers-replaced` for an implementation item that is not done or dropped, `decision-unarchived` and `archive-orphan` for a replaced decision, and a replaced decision is not live for `decision-point-unknown`, `decision-too-long`, `decision-multiple-lists` and `modifies-mismatch`; `cites-superseded`, `covers-superseded` and `source-superseded-ref` already read only the word `superseded`, so `src/dq_design/checks/source.py` needed no edit), `src/dq_design/checks/approval.py` (`_unbacked_replacement` for the edit to `replaced; by NEW`, and the archive move of a replaced body), `src/dq_design/config.py` (the two kinds); `tests/test_checks.py` (`CxD61Tests`, `test_cx_d61_*` and `test_cx_d62_*`, with the false-positive cases of a done or dropped implementation item that covers a replaced decision and of a comment, a test name and a `Builds On:` that cite one) passes. `CHANGELOG.md` is left to the parent, and `docs/` to `TC-I159`.

### CX-I52 The checks for a question or change citing a replaced decision, and for an unapproved successor

Summary: CX-I52 Status: done Blocked By: Desc: `settled-superseded` and the change citation checks read `replaced` as `superseded`, and a `replaced; by` successor that is not approved is `replaced-unapproved`.

- *Covers:* `CX-D63`, `CX-D64`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (`settled-superseded` and `question_ref_problem` for a replaced decision, the change check, and `replaced-unapproved`), `src/dq_design/config.py` (the kind), `CHANGELOG.md` (the entry of `P-C144` names the kind)
  - Unit tests: `tests/test_checks.py` (`cx_d63_*`, `cx_d64_*`, with the false-positive cases of a comment, a test name and a finished implementation item that cite a replaced id)
  - Manual: none (`TC-I162` writes the text)
- *Done when:*
  - `CX-D63` (1) and (2): a question `done; by` a replaced decision is `settled-superseded`, and a change that names one is reported as for a superseded one.
  - `CX-D63` (3): a tag, a `Covers:` or `Builds On:` of a finished implementation item, a comment or a test that cites a replaced id stays silent.
  - `CX-D64`: a decision `replaced; by NEW` whose `NEW` is not `approved` is `replaced-unapproved`, and the kind is in `config.py` and the `CHANGELOG.md` entry.
- *Implementation Item Dependencies:* `CX-I51`
- *Evidence:* `src/dq_design/checks/cross.py` (`settled-superseded` reads `replaced` as `superseded`, `question_ref_problem` and `superseded_reaches_approved` read it the same for a change, and `replaced-unapproved` for a `replaced; by` successor that is not approved; the citation kinds stay silent for a replaced id as `CX-I51` made them), `src/dq_design/config.py` (`replaced-unapproved`), `CHANGELOG.md` (the `P-C144` entry names the kind and the silent and reported rules); `tests/test_checks.py` (`CxD61Tests`, `test_cx_d63_*` and `test_cx_d64_*`, plus the kind cases `settled-superseded#replaced`, `change-question-ref#replaced` and `replaced-unapproved`, with the false-positive cases of a comment, a test name, a tag and a finished implementation item that cite a replaced id) passes.

### CX-I53 The finding `part-of-mismatch`

Summary: CX-I53 Status: done Blocked By: Desc: a part whose head is missing or has another status word, and a head that is `proposed` or `approved` without `supersedes`, are reported.

- *Covers:* `MI-D67` (3, 7)
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py` (the check, beside the `supersedes` checks), `src/dq_design/config.py` (`OTHER_KINDS`)
  - Unit tests: `tests/test_checks.py` (`mi_d67_*`: a head and two parts in the same status are clean; a part whose head is missing, a part whose head has another status word, and an approved head with no `supersedes` are each reported; a group that is all `superseded` is clean; no false positive on a decision with no `part of`)
  - Manual: none: the pages are updated together by `TC-I168`
- *Done when:*
  - `MI-D67` (3): each of the three cases is reported once per part, with the id of the part and of its head.
  - `MI-D67` (7): the kind is an ordinary one held by the ratchet (`CX-D1`), a test fails without its entry in `config.py`, and the `CHANGELOG.md` entry of `P-C138` (made by `TC-I168`) names it.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I46`
- *Evidence:* `src/dq_design/checks/cross.py` (the `part of` check beside the `supersedes` checks: a missing head, a head with another status word, and a `proposed` or `approved` head without `supersedes`, each reported once per part), `src/dq_design/config.py` (`part-of-mismatch` in `OTHER_KINDS`); `tests/test_checks.py` (`MiD67Tests`, `test_mi_d67_*`, and the kind case `part-of-mismatch`) passes.

### CX-I54 A superseded implementation item is read as a dropped one

Summary: CX-I54 Status: done Blocked By: Desc: every place that reads `dropped` of an implementation item reads `superseded` the same, and `item-superseded-by` checks the replacement.

- *Covers:* `CX-D65`, `MI-D68` (4, 5)
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/claims.py`, `src/dq_design/model/ready.py`, `src/dq_design/model/listing.py`, `src/dq_design/output/` and any other place that a search for `dropped` of an implementation item finds; `src/dq_design/config.py` (`OTHER_KINDS`: `item-superseded-by`)
  - Unit tests: `tests/test_checks.py` (`cx_d65_*`: for each place, the same case as for a dropped item; `item-superseded-by` for a missing, unknown and self `Superseded By`, and for one on an item that is not superseded; a Coverage row of superseded items only needs `no code: <reason>`; `search`, `show` and `list` print it only with `--history`)
  - Manual: none: the pages are updated together by `TC-I168`
- *Done when:*
  - `CX-D65` (1): each place is either changed or named in `Evidence` as different, with the reason.
  - `CX-D65` (2): the overview counts `superseded` apart from `dropped`.
  - `CX-D65` (3): the kind is an ordinary one held by the ratchet.
  - `MI-D68` (4): the replacement must exist, be an implementation item of this project and not be the item itself.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I47`
- *Evidence:* Changed to read `superseded` as `dropped` (`CX-D65` (1)): `src/dq_design/checks/cross.py` (out of coverage, the Coverage row rule, `header-status`, the Manual check, `depends-unfinished`, `covers-replaced`, the settled-by reference), `src/dq_design/checks/source.py` (`manual-covers-unknown`), `src/dq_design/claims.py` (`claim-finished`), `src/dq_design/model/ready.py` (`ITEM_FINISHED`, the live overlay), `src/dq_design/model/goals.py` (`is_dead`), `src/dq_design/model/docs.py` (`ITEM_RETIRED`). Counted apart (`CX-D65` (2)): `src/dq_design/config.py`, `src/dq_design/model/impl.py`, `src/dq_design/model/build.py`, `src/dq_design/output/__init__.py` (the column `superseded`), `src/dq_design/timing.py`, `src/dq_design/output/html.py` (the note). The kind `item-superseded-by` (`CX-D65` (3)) is in `src/dq_design/config.py` (`OTHER_KINDS`) and `src/dq_design/checks/cross.py`. Already the same, so not changed: `src/dq_design/model/listing.py` (`HIDDEN` lists `superseded`), `src/dq_design/model/searching.py` and `src/dq_design/model/show.py` (they follow `HIDDEN`), `builds-on-retired` and `gap-target-finished` (already name `superseded`), `src/dq_design/consolidate.py` (already reads both). Different on purpose: `implementation-evidence` and the `done`-only Evidence and Deliverables path checks do not apply to a superseded one (its Evidence stays as history, `MI-D68` (3)), and `percent` in `src/dq_design/model/build.py` counts only `done`, `active`, `todo` and `blocked`, so a superseded one is left out as a dropped one is. `tests/test_checks.py` (`test_cx_d65_*` and the kind cases `item-superseded-by`) passes.

### CX-I55 A consolidation takes in a replaced decision

Summary: CX-I55 Status: done Blocked By: Desc: the approval guard accepts a replaced stub that becomes `superseded; by <new>` with its archive entry unchanged, and the supersedes and replaces checks stay clean.

- *Covers:* `MI-D66`
- *Deliverables:*
  - Code: `src/dq_design/checks/approval.py` (the guard), `src/dq_design/checks/cross.py` (only if a test shows a finding)
  - Unit tests: `tests/test_checks.py` (`mi_d66_*`: a fixture with `A` replaced by `B`, `B` superseded by the consolidating `D` with `supersedes A, B`: the stubs of `A` and `B` say `superseded; by D`, their archive entries keep `replaced; by B` and `replaces A`, and `check` reports no `supersedes-mismatch`, `replaces-mismatch` or `approved-text-changed`; an edit of the archive entry is still `approved-text-changed`)
  - Manual: none: the pages are updated together by `TC-I168`
- *Done when:*
  - `MI-D66` (2), (3): the fixture above is clean.
  - `MI-D66` (4): the guard accepts the stub change only when the new decision's `supersedes` clause names the id, and a change for an id it does not name is `approved-text-changed`.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/checks/approval.py` (`_taken_in`: a decision `replaced` at `HEAD` may become `superseded; by NEW` when a live approved `NEW` names it in `supersedes`, applied to an archived stub, to a stub moved in the same tree and to a replaced decision left in `design.md`; any other such change is `approved-text-changed`), with no edit to `src/dq_design/checks/cross.py` (the test showed no finding from `supersedes-mismatch` or `replaces-mismatch`); `tests/test_checks.py` (`MiD66Tests`, `test_mi_d66_*`: the clean consolidation of a replaced pair, an edited archive entry, a clause that does not name the id, a stub that names another successor, and the unarchived case) passes.

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `CX-D1` | `CX-I1` | `ConfigTests` |
| `CX-D2` | `CX-I1` | `ConfigTests` |
| `CX-D3` | `CX-I2`, `CX-I27` | `tests/test_checks.py` |
| `CX-D4` | `CX-I2` | `tests/test_checks.py` |
| `CX-D5` | `CX-I3` | `tests/test_checks.py` |
| `CX-D6` | `CX-I3` | `ConfigTests` |
| `CX-D7` | none | no code: a constraint on every check; the checker imports nothing that opens a connection |
| `CX-D8` | `CX-I1` | `ConfigTests` |
| `CX-D9` | `CX-I4` | `tests/test_checks.py` |
| `CX-D10` | `CX-I5` | `cx_d10_*` |
| `CX-D11` | none | no code: refinement stays in the `ready` query (`MI-I8`), no finding is added to `check` |
| `CX-D12` | `CX-I6`, `CX-I18` | `cx_d12_*` |
| `CX-D13` | `CX-I7` | `cx_d13_*` |
| `CX-D14` | `CX-I8` | `cx_d14_*` |
| `CX-D15` | `CX-I9` | `cx_d15_*` |
| `CX-D16` | `CX-I10` | `cx_d16_*` |
| `CX-D17` | `CX-I11` | `cx_d17_*` |
| `CX-D18` | `CX-I11` | `cx_d17_*` |
| `CX-D19` | `CX-I12` | `cx_d19_*` |
| `CX-D20` | `CX-I13` | `cx_d20_*` |
| `CX-D21` | `CX-I14` | `cx_d21_*` |
| `CX-D22` | `CX-I15` | `cx_d22_*` |
| `CX-D23` | `CX-I16` | `cx_d23_*` |
| `CX-D24` | `CX-I17` | `cx_d24_*` |
| `CX-D25` | `CX-I19` | `cx_d25_*` |
| `CX-D26` | `CX-I20` | `cx_d26_*` |
| `CX-D27` | `CX-I21` | `cx_d27_*` |
| `CX-D28` | `CX-I22` | `cx_d28_*` |
| `CX-D29` | `CX-I23` | `cx_d29_*` |
| `CX-D30` | `CX-I25` | `cx_d30_*` |
| `CX-D31` | `CX-I24`, `CX-I27` | `cx_d31_*` |
| `CX-D32` | `CX-I26`, `TC-I161` | `tc_d149_*` |
| `CX-D33` | `CX-I28` | `cx_d33_*` |
| `CX-D34` | `MI-I24` | `cx_d34_*` |
| `CX-D35` | `CX-I29` | `cx_d35_*` |
| `CX-D36` | `CX-I29` | `cx_d35_*` |
| `CX-D37` | `CX-I30` | `cx_d37_*` |
| `CX-D38` | `CX-I31` | `cx_d38_*` |
| `CX-D39` | `TC-I106` | `tc_d110_*` |
| `CX-D40` | `CX-I32` | `cx_d40_*` |
| `CX-D41` | `CX-I33` | `cx_d41_*` |
| `CX-D42` | `CX-I34` | `cx_d42_*` |
| `CX-D43` | `CX-I35` | `cx_d43_*` |
| `CX-D44` | `CX-I36` | `cx_d44_*` |
| `CX-D45` | none | no code: superseded by `CX-D59` |
| `CX-D46` | `CX-I38` | `cx_d46_*` |
| `CX-D47` | `CX-I39` | `cx_d47_*` |
| `CX-D48` | `CX-I40` | `cx_d48_*` |
| `CX-D49` | `CX-I40` | `cx_d49_*` |
| `CX-D50` | `CX-I40` | `cx_d50_*` |
| `CX-D51` | `CX-I40` | `cx_d51_*` |
| `CX-D52` | `CX-I41` | `cx_d52_*` |
| `CX-D53` | `CX-I41` | `cx_d53_*` |
| `CX-D54` | `CX-I43`, `CX-I44` | `cx_d54_*` |
| `CX-D55` | `CX-I45` | `cx_d55_*` |
| `CX-D56` | `CX-I46` | `cx_d56_*` |
| `CX-D58` | `CX-I48` | `cx_d58_*` |
| `CX-D59` | `CX-I37`, `CX-I49` | `cx_d59_*` |
| `CX-D60` | `CX-I50` | `cx_d60_*` |
| `CX-D61` | `CX-I51` | `cx_d61_*` |
| `CX-D62` | `CX-I51` | `cx_d62_*` |
| `CX-D63` | `CX-I52` | `cx_d63_*` |
| `CX-D64` | `CX-I52` | `cx_d64_*` |
| `CX-D65` | `CX-I54` | `cx_d65_*` |
