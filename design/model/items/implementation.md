# Items and ids: implementation

*Subsystem `MI` (items and ids). Design: `design.md`. Implementation item IDs are `MI-I<n>`.*

*Status:* in progress  (as of 2026-12-16)

## Seams

- *Needs:* the settings (`MC`).
- *Offers:* the model of a design tree that the checks and the overview read.

## Items

### MI-I1 Read the design tree

Summary: MI-I1 Status: done Blocked By: Desc: The README, the subsystem folders, the items, their ids and their status tags are read into one model.

- *Covers:* `MI-D1`, `MI-D2`, `MI-D3`, `MI-D4`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py`, `src/dq_design/model/impl.py`, `src/dq_design/model/build.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - healthly's docs tree reads to the same overview as with healthly's own script (the golden run)
- *Implementation Item Dependencies:* nothing
- *Evidence:* extracted from healthly in Phase A and checked by the golden run (`TR-I2`); `tests/test_checks.py` passes

### MI-I2 Document the conventions and the README grammar

Summary: MI-I2 Status: done Blocked By: Desc: A project can write a design tree from the documentation alone, without reading healthly or the code.

- *Covers:* `MI-D5`, `MI-D12`
- *Deliverables:*
  - Docs: `docs/conventions.md`, `docs/readme-format.md`, `examples/minimal/design/README.md`
  - Unit tests: `tests/test_checks.py` (`ExampleTests`)
  - Manual: `docs/readme-format.md`
- *Done when:*
  - the example tree checks clean under `--strict`, and its items and diagram are read
- *Implementation Item Dependencies:* `MI-I1`
- *Evidence:* `docs/conventions.md`, `docs/readme-format.md`, `examples/minimal/design/platform/example/implementation.md`; `ExampleTests` passes

### MI-I3 Change items

Summary: MI-I3 Status: done Blocked By: Desc: Change files in the changes folder are read, with their id, status, scope, Spawned and Outcome.

- *Covers:* `MI-D6`, `MI-D7`, `MI-D9`, `MI-D10`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py` (`parse_changes`), `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - the fixture's three changes and the example's three changes are read, and a duplicate id or unreadable Summary line is a problem
- *Implementation Item Dependencies:* `MI-I1`, `MC-I1`
- *Evidence:* `examples/minimal/design/changes/2026/P-C1-refuse-a-second-start.md`; `tests/test_checks.py` passes (47 tests). It read the one flat changes folder of `MI-D8`, which `MI-D15` replaced.

### MI-I4 Default docs folder design/

Summary: MI-I4 Status: done Blocked By: Desc: Without settings, the design lives in design/, and the Markdown overview and baseline follow the docs folder.

- *Covers:* `MI-D11`
- *Deliverables:*
  - Code: `src/dq_design/config.py`, `src/dq_design/cli.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - a project with no settings and no `design/` folder stops with exit 2 and a message naming `[project] docs`
- *Implementation Item Dependencies:* `MC-I1`
- *Evidence:* `CHANGELOG.md` (Unreleased); `tests/test_checks.py` passes

### MI-I5 Name research findings after their item

Summary: MI-I5 Status: done Blocked By: Desc: A done research topic's findings file is `<id>-<slug>.md`, its heading names the id, and the tool checks the file exists and agrees.

- *Covers:* `MI-D13`, `MI-D14`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/model/docs.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - every findings file is named and headed after its topic and `check --strict` is clean, and a missing or misnamed file is reported
- *Implementation Item Dependencies:* `MI-I1`, `MI-I3`
- *Evidence:* the 40 files renamed and reheaded (`design/model/items/research/MI-R1-beads.md`); `CHANGELOG.md` (Unreleased); `tests/test_checks.py` passes

### MI-I6 Name and file the change files

Summary: MI-I6 Status: done Blocked By: Desc: A change file is `<id>-<slug>.md` under `changes/<year>[/<tracker>]/` and carries Created and Source.

- *Covers:* `MI-D15`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py` (`change_files`, `parse_change`), `src/dq_design/cli.py` (`init`)
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`, `docs/model-files.md`
- *Done when:*
  - a change under `changes/2026/` and one under `changes/2026/jira/` are read with their Created and Source, and every change file of this project and of `examples/minimal/` is moved, named and dated by the scheme
- *Implementation Item Dependencies:* `MI-I3`
- *Evidence:* the 22 change files moved to `design/changes/2026/<id>-<slug>.md` (e.g.
  `design/changes/2026/P-C1-extract-healthly-design-tooling.md`), and `examples/minimal/design/changes/2026/` likewise;
  `CHANGELOG.md` (Unreleased); `tests/test_checks.py` passes (61 tests).

### MI-I7 Check the change layout

Summary: MI-I7 Status: done Blocked By: Desc: A change file whose name, year folder or source folder disagrees with its record is reported.

- *Covers:* `MI-D16`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/config.py`
  - Unit tests: `tests/test_checks.py`
  - Manual: `docs/conventions.md`
- *Done when:*
  - a misnamed file, a missing or misplaced Created date and a source that names no folder are each reported, and this project's migrated tree is clean
- *Implementation Item Dependencies:* `MI-I6`
- *Evidence:* the messages that name the `git mv` and the field to add, in `src/dq_design/checks/cross.py`; each kind
  has a case in `tests/test_checks.py`; `CHANGELOG.md` (Unreleased); `tests/test_checks.py` passes (61 tests).

### MI-I8 Ready-work query engine

Summary: MI-I8 Status: done Blocked By: Desc: Compute readiness, two-stage refinement, dependency waves, scores, waiting queue, change progress, worktree status and --since deltas from the parsed model.

- *Covers:* `MI-D17`, `MI-D18`
- *Deliverables:*
  - Code: `src/dq_design/model/ready.py`, `src/dq_design/git.py`
  - Unit tests: `tests/test_checks.py` (`mi_d17_*`, `mi_d18_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - the query engine computes ready (split into `ready to refine` and `ready to start`), blocked with per-blocker kind
    and state (fail-closed on unknown ids and bare subsystem prefixes), dependency waves, transitive unblock and chain
    scores, filters/tracks/target subtree (including change `Spawned:` progress), the waiting queue, sibling worktree
    `in progress` markers, and `--since` deltas deterministically from the parsed model
- *Implementation Item Dependencies:* `MI-I1`, `MI-I3`
- *Evidence:* `src/dq_design/model/ready.py`, `src/dq_design/git.py`, `tests/test_checks.py` (`test_mi_d17_*`, `test_mi_d18_*`), `docs/conventions.md`, `CHANGELOG.md` (Unreleased)

### MI-I9 Questions section in every change

Summary: MI-I9 Status: done Blocked By: Desc: Document the required questions section and the settled-by tag, and give every existing change the section.

- *Covers:* `MI-D19`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py` (`change_questions`), `src/dq_design/cli.py` (`INIT_CHANGE`)
  - Unit tests: `tests/test_checks.py` (`mi_d19_*`)
  - Manual: `docs/conventions.md`, `docs/model-files.md`
- *Done when:*
  - the model reads each change's questions and their `settled by` ids, `docs/conventions.md` and
    `docs/model-files.md` describe the section and the tag, the example change from `init` has the section, and every
    change file in this repository has it (`None.` where there are no questions)
- *Implementation Item Dependencies:* `MI-I6`
- *Evidence:* `change_questions` in `src/dq_design/model/docs.py` and `INIT_CHANGE` in `src/dq_design/cli.py`;
  `docs/conventions.md`, `docs/model-files.md` and their copies under `src/dq_design/skill/references/` updated; the 27
  change files that lacked the section (24 in `design/changes/`, 3 in `examples/minimal/`) now have it;
  `tests/test_checks.py` (`ChangeQuestionTests`, `test_mi_d19_*`) passes.

### MI-I10 The cross-project id form

Summary: MI-I10 Status: done Blocked By: Desc: The id grammar reads <project>-<id> for a listed project and keeps it out of the project's own ids, and a Spawned, Blocked By, Covers, Implementation Item Dependencies or settled-by field that holds one is reported.

- *Covers:* `MI-D20`
- *Deliverables:*
  - Code: `src/dq_design/grammar.py`, `src/dq_design/model/docs.py`, `src/dq_design/model/impl.py`
  - Unit tests: `tests/test_checks.py` (`mi_d20_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `healthly-PS-D21` and `healthly-PS-D27` are read as another project's ids and are not counted, covered or resolved in this tree, including inside a longer word-bounded text
  - the five fields of `MI-D20` (2) report the form with a finding (the kind is added to `config.py`)
  - `docs/conventions.md` (and its copy under `src/dq_design/skill/references/`) and `design/README.md` (which now says the tool skips another project's ids) describe the form, and this repository checks clean
- *Implementation Item Dependencies:* `MC-I3`
- *Evidence:* `src/dq_design/grammar.py` (`Grammar.foreign_re`, `foreign_refs`), `src/dq_design/checks/cross.py` (`project-id-misplaced`), `docs/conventions.md`, `design/README.md`, `CHANGELOG.md`; `tests/test_checks.py` (`test_mi_d20_*`) passes

### MI-I11 Read goals and compute what they need

Summary: MI-I11 Status: done Blocked By: Desc: Goal files are read, each goal's members are computed from the links with its exclusions, and ready ranks the work of active goals first.

- *Covers:* `MI-D21`, `MI-D22`, `MI-D23`, `MI-D24`, `MI-D25`, `MI-D26`
- *Deliverables:*
  - Code: `src/dq_design/config.py`, `src/dq_design/grammar.py`, `src/dq_design/model/docs.py`,
    `src/dq_design/model/build.py`, `src/dq_design/model/goals.py`, `src/dq_design/model/ready.py`
  - Unit tests: `tests/test_checks.py` (`mi_d21_*` to `mi_d25_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - goal files are read, with the word and letter settings, and a goal's members follow `MI-D23`, including another
    goal it needs, with excluded choices left out
  - `ready` orders work needed by more active goals first within a wave, and `ready --target <goal id>` gives the
    goal's progress and next ready item
- *Implementation Item Dependencies:* `MI-I8`, `MI-I10`
- *Evidence:* `src/dq_design/model/goals.py`; `tests/test_checks.py` (`test_mi_d21_*` to `test_mi_d26_*`) passes;
  `docs/conventions.md`, `docs/model-files.md`, `CHANGELOG.md`.


### MI-I12 Another project's id in a goal is reported

Summary: MI-I12 Status: done Blocked By: Desc: Another project's id in a goal's Needs or Excludes is reported as misplaced.

- *Covers:* `MI-D27`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`
  - Unit tests: `tests/test_checks.py` (`mi_d27_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - `project-id-misplaced` fires for another project's id in a goal's `Needs:` or `Excludes:`, and is quiet for one in
    the goal's free text
- *Implementation Item Dependencies:* `MI-I10`, `MI-I11`
- *Evidence:* `src/dq_design/checks/cross.py` (`project-id-misplaced`), `docs/conventions.md`, `CHANGELOG.md`;
  `tests/test_checks.py` (`test_mi_d27_*`) passes

### MI-I13 A goal pulls in only what its end points are built on

Summary: MI-I13 Status: done Blocked By: Desc: A decision reached from an item no longer pulls in other covering items, and a done goal needed by another goal is not followed.

- *Covers:* `MI-D28`, `MI-D29`
- *Deliverables:*
  - Code: `src/dq_design/model/goals.py`
  - Unit tests: `tests/test_checks.py` (`mi_d28_*`, `mi_d29_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - a goal's members follow `MI-D28`: covering items are pulled in through `Needs:`, a change or a question named
    there, and not through an item's `Covers:` or `Blocked By`, also when a question or superseded decision lies between
  - a decision reached both ways pulls in its covering items, whichever way is followed first
  - a done goal needed by another goal is one finished member (`MI-D29`)
  - `CHANGELOG.md` notes the change in what a goal needs (`TR-D5`), and unit tests pass
- *Implementation Item Dependencies:* `MI-I11`
- *Evidence:* `src/dq_design/model/goals.py` (`Links.links`), `docs/conventions.md`, `CHANGELOG.md`; `tests/test_checks.py`
  (`test_mi_d28_*`, `test_mi_d29_*`) passes

### MI-I14 The Reading list is no longer a section

Summary: MI-I14 Status: done Blocked By: Desc: The tool does not read a Reading list, the docs and guide send an implementer to Seams and the item's covered decisions, and this repository's files have no such section.

- *Covers:* `MI-D30`
- *Deliverables:*
  - Code: `src/dq_design/model/impl.py`
  - Unit tests: `tests/test_checks.py` (`mi_d30_*`)
  - Manual: `docs/conventions.md`, `docs/model-files.md`
- *Done when:*
  - `parse_impl` no longer returns the section's text, and the section is gone from the format in `docs/conventions.md`,
    `docs/model-files.md`, their bundled copies, the guide's working rule and `examples/minimal`
  - the working rule says to read Seams, then the decisions the next item covers
  - no `implementation.md` in `design/` has a `Reading list`, and the fixtures and tests use none
  - `CHANGELOG.md` notes the removal of the section, and unit tests pass
- *Implementation Item Dependencies:* `MI-I13`
- *Evidence:* `src/dq_design/model/impl.py` (`parse_impl`), `src/dq_design/skill/guide.md`, `docs/conventions.md`,
  `docs/model-files.md`, `examples/minimal/design/platform/example/implementation.md`, `CHANGELOG.md`;
  `tests/test_checks.py` (`test_mi_d30_*`) passes

### MI-I15 Read modifies and modified by in a decision's tag

Summary: MI-I15 Status: done Blocked By: Desc: The parser reads `modifies` and `modified by` ids from a decision's tag without changing its status, and the docs and guide tell the AI to use them.

- *Covers:* `MI-D31`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py`, `src/dq_design/grammar.py`
  - Unit tests: `tests/test_checks.py` (`mi_d31_*`)
  - Manual: `docs/conventions.md`
- *Done when:*
  - the ids after `modifies` and `modified by` in an approved or proposed tag are in the model, and the decision's status
    word and role are as without them
  - `docs/conventions.md` and the guide (`dq-design skill`) say when to use the tags, and unit tests pass
- *Implementation Item Dependencies:* `MI-I14`
- *Evidence:* `src/dq_design/model/docs.py` (`classify_items`), `src/dq_design/grammar.py` (`modifies_re`,
  `modified_by_re`), `src/dq_design/skill/guide.md`, `docs/conventions.md`; `tests/test_checks.py`
  (`test_mi_d31_*`) passes

### MI-I16 Rename Depends on items to Implementation Item Dependencies

Summary: MI-I16 Status: done Blocked By: Desc: The field is read, documented and written as `Implementation Item Dependencies` everywhere, with the same rules as before.

- *Covers:* `MI-D32`
- *Deliverables:*
  - Code: `src/dq_design/checks/cross.py`, `src/dq_design/model/build.py`, `src/dq_design/model/ready.py`, `src/dq_design/model/goals.py`, `src/dq_design/model/impl.py`, `src/dq_design/output/markdown.py`
  - Unit tests: `tests/test_checks.py` (`mi_d32_*`)
  - Manual: `docs/conventions.md`, `docs/model-files.md`
- *Done when:*
  - the parser reads `Implementation Item Dependencies` with the rules of the old field, and the old name is no longer read as a field
  - the guide, the docs and their bundled copies, the help and overview texts, `examples/minimal`, the fixtures and tests, and every `implementation.md` in `design/` use the new name
  - `CHANGELOG.md` records the rename (`TR-D5`), and unit tests pass
- *Implementation Item Dependencies:* `MI-I15`
- *Evidence:* `src/dq_design/model/impl.py` (`parse_impl`), `src/dq_design/checks/cross.py`, `src/dq_design/skill/guide.md`,
  `docs/conventions.md`, `docs/model-files.md`, `examples/minimal/design/platform/example/implementation.md`,
  `CHANGELOG.md`; `tests/test_checks.py` (`test_mi_d32_*`) passes

### MI-I17 Say implementation item where only implementation items are meant

Summary: MI-I17 Status: done Blocked By: Desc: The design documents, guide, references, docs, help texts and check messages name the kind wherever "item" does not mean every kind.

- *Covers:* `MI-D33`
- *Deliverables:*
  - Manual: `docs/conventions.md`, `docs/model-files.md`, `src/dq_design/skill/guide.md`
- *Done when:*
  - each sentence in those files, in the help texts and in the check messages that means only implementation items says "implementation item", and each that means a kind names it (`MI-D33`)
  - approved decisions are not edited, and `build --strict` is clean
- *Implementation Item Dependencies:* `MI-I16`
- *Evidence:* `src/dq_design/skill/guide.md`, `docs/conventions.md` and `docs/model-files.md` and their bundled copies,
  `src/dq_design/cli.py` (help texts), `src/dq_design/checks/cross.py` (messages); `build --strict` and the test suite pass

### MI-I18 Read the Builds On field

Summary: MI-I18 Status: done Blocked By: Desc: The parser reads `Builds On` ids of any kind, and a goal pulls them in without making them hard dependencies.

- *Covers:* `MI-D34`
- *Deliverables:*
  - Code: `src/dq_design/model/impl.py`, `src/dq_design/model/goals.py`
  - Unit tests: `tests/test_checks.py` (`mi_d34_*`)
  - Manual: `docs/conventions.md`, `docs/model-files.md`, `src/dq_design/skill/guide.md`
- *Done when:*
  - an item's `Builds On` ids are parsed (kept raw as well) and are read for neither readiness nor ordering, so an unfinished id there blocks nothing
  - a goal pulls in the ids as links that are not hard, so an excluded one is left out silently; an id of another project is accepted
  - the guide, `docs/conventions.md` and `docs/model-files.md` (and the bundled copies) say how `Covers:`, `Blocked By`, `Implementation Item Dependencies` and `Builds On` differ, and `CHANGELOG.md` records the field
- *Evidence:* `src/dq_design/model/impl.py` (`builds_on`), `src/dq_design/model/goals.py`, `src/dq_design/skill/guide.md`,
  `docs/conventions.md`, `docs/model-files.md`; `tests/test_checks.py` (`test_mi_d34_*`) passes

### MI-I19 Read the blocked by tag and make ready follow it

Summary: MI-I19 Status: todo Blocked By: Desc: A decision, question, research topic or change tagged `*(blocked by ...)*` is parsed with its blockers, `deferred until` is refused for those kinds, and `ready`, `--blocked`, `--next`, `--order` and `show` follow the blockers.

- *Covers:* `MI-D35`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (status tables, the roles, the counters `d_blocked`, `q_blocked`, `r_blocked`, `c_blocked`), `src/dq_design/grammar.py`, `src/dq_design/model/docs.py`, `src/dq_design/model/ready.py`, `src/dq_design/cli.py` (`show`)
  - Unit tests: `tests/test_checks.py` (`mi_d35_*`)
  - Manual: `docs/conventions.md`, `docs/model-files.md`, `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/model-files.md`
  - Docs: `CHANGELOG.md`
- *Done when:*
  - the tag `blocked by` is read for a decision, a question, a research topic and a change (`Status: blocked by ...`), with its ids of any kind, and is refused for the states `MI-D35` lists
  - `deferred until` on those four kinds is reported with the message to write `blocked by`; a plain `deferred` is unchanged
  - a blocked item is not under the proposed decisions to approve, the open questions to answer, the ready research or the open changes to pick; `--blocked` shows each blocker's kind and live state; `--next` and `--order` follow the blockers, so the first line of `--next` is the unblocked one; `show` prints `blocked by ...`
  - the false-positive cases pass, and `ConfigTests` still checks its non-default fixture clean
  - the status table, the "Querying ready work" section and the item types in the docs and the guide name the word, `CHANGELOG.md` names the tag word (`TR-D5`), and unit tests pass

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `MI-D1` | `MI-I1` | `tests/test_checks.py` |
| `MI-D2` | `MI-I1` | `tests/test_checks.py` |
| `MI-D3` | `MI-I1` | `tests/test_checks.py` |
| `MI-D4` | `MI-I1` | `tests/test_checks.py` |
| `MI-D5` | `MI-I2` | `ExampleTests` |
| `MI-D6` | `MI-I3` | `tests/test_checks.py` |
| `MI-D7` | `MI-I3` | `tests/test_checks.py` |
| `MI-D9` | `MI-I3` | `tests/test_checks.py` |
| `MI-D10` | `MI-I3` | `tests/test_checks.py` |
| `MI-D11` | `MI-I4` | `tests/test_checks.py` |
| `MI-D12` | `MI-I2` | `ConfigTests` |
| `MI-D13` | `MI-I5` | `tests/test_checks.py` |
| `MI-D14` | `MI-I5` | `tests/test_checks.py` |
| `MI-D15` | `MI-I6` | `tests/test_checks.py` |
| `MI-D16` | `MI-I7` | `tests/test_checks.py` |
| `MI-D17` | `MI-I8` | `mi_d17_*` |
| `MI-D18` | `MI-I8` | `mi_d18_*` |
| `MI-D19` | `MI-I9` | `mi_d19_*` |
| `MI-D20` | `MI-I10` | `mi_d20_*` |
| `MI-D21` | `MI-I11` | `mi_d21_*` |
| `MI-D22` | `MI-I11` | `mi_d22_*` |
| `MI-D23` | `MI-I11` | `mi_d23_*` |
| `MI-D24` | `MI-I11` | `mi_d24_*` |
| `MI-D25` | `MI-I11` | `mi_d25_*` |
| `MI-D26` | `MI-I11` | `mi_d26_*` |
| `MI-D27` | `MI-I12` | `mi_d27_*` |
| `MI-D28` | `MI-I13` | `mi_d28_*` |
| `MI-D29` | `MI-I13` | `mi_d29_*` |
| `MI-D30` | `MI-I14` | `mi_d30_*` |
| `MI-D31` | `MI-I15` | `mi_d31_*` |
| `MI-D32` | `MI-I16` | `mi_d32_*` |
| `MI-D33` | `MI-I17` | `tests/test_checks.py` |
| `MI-D34` | `MI-I18` | `mi_d34_*` |
| `MI-D35` | `MI-I19` | `mi_d35_*` |
