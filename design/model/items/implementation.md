# Items and ids: implementation

*Subsystem `MI` (items and ids). Design: `design.md`. Implementation item IDs are `MI-I<n>`.*

*Status:* done  (as of 2027-01-01)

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
- *Implementation Item Dependencies:*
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

- *Covers:* `MI-D17`, `MI-D18`, `MI-D46`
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

Summary: MI-I19 Status: done Blocked By: Desc: A decision, question, research topic or change tagged `*(blocked; by ...)*` is parsed with its blockers, and `ready`, `--blocked`, `--next`, `--order` and `show` follow the blockers; `migrate tags` rewrites `deferred until` to it.

- *Covers:* `MI-D35`, `MI-D37`, `MI-D38`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (status tables, the roles, the counters `d_blocked`, `q_blocked`, `r_blocked`, `c_blocked`), `src/dq_design/grammar.py`, `src/dq_design/model/docs.py`, `src/dq_design/model/ready.py`, `src/dq_design/cli.py` (`show`), `src/dq_design/migrate_tags.py` (the `deferred until` rewrite)
  - Unit tests: `tests/test_checks.py` (`mi_d35_*`)
  - Manual: `docs/conventions.md`, `docs/model-files.md`, `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/model-files.md`
  - Docs: `CHANGELOG.md`
- *Done when:*
  - the tag `blocked; by` (the spelling of `MI-D37`, not `blocked by`) is read for a decision, a question and a research topic, with its ids of any kind, and a change's `Status: blocked by ...` is read as before; the word is refused for the states `MI-D35` lists
  - the old spelling `deferred until` is reported by `tag-malformed` (`CX-I25`) with the message to write `blocked; by`, and `migrate tags` rewrites `deferred until <ids>` to `blocked; by <ids>` (`TC-D89`, until now such a line was listed and left alone); a plain `deferred` is unchanged
  - a blocked item is not under the proposed decisions to approve, the open questions to answer, the ready research or the open changes to pick; `--blocked` shows each blocker's kind and live state; `--next` and `--order` follow the blockers, so the first line of `--next` is the unblocked one; `show` prints `blocked by ...`
  - the false-positive cases pass, and `ConfigTests` still checks its non-default fixture clean
  - the status table, the "Querying ready work" section and the item types in the docs and the guide name the word, `CHANGELOG.md` names the tag word (`TR-D5`), and unit tests pass
- *Evidence:* `src/dq_design/config.py` (`STATUS_DEFAULTS`, `COUNTERS`: the word `blocked`, and a change's `blocked by`, with
  `d_blocked`, `q_blocked`, `r_blocked`, `c_blocked`), `src/dq_design/model/docs.py` (`classify_items`, `blockers`),
  `src/dq_design/model/build.py` (`FIELDS`, `blocked_tags`), `src/dq_design/model/ready.py` (`_blocked_record`, the blocked
  records of `_analyze`, stale tags revived as the state they replace), `src/dq_design/model/show.py`,
  `src/dq_design/tag_grammar.py` (`rewrite_tag`, `rewrite_change_summary`), `src/dq_design/migrate_tags.py`,
  `docs/conventions.md`, `docs/model-files.md`, `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/conventions.md`,
  `src/dq_design/skill/references/model-files.md`, `CHANGELOG.md`; `tests/test_checks.py` (`BlockedTagTests`: `test_mi_d35_*`)
  passes.
- *Implementation Item Dependencies:* `MI-I22`

### MI-I20 The tag grammar as a module

Summary: MI-I20 Status: done Blocked By: Desc: One pattern for the first line of a decision, question and research topic and a second for its clauses, with the status words of each kind and the closed detail of each clause, returning the parsed line or the reason it is rejected; not yet wired into the model.

- *Covers:* `MI-D36`, `MI-D37`, `MI-D38`, `MI-D39`, `MI-D41`, `MI-D42`
- *Deliverables:*
  - Code: `src/dq_design/tag_grammar.py` (a new module that imports nothing of the model, so the migration and the checks can use it; it holds the pure rewrite of one old tag to the new one, `TC-D89` (2), that `TC-I78`, `CX-I24` and the legacy mode use), `src/dq_design/config.py` (the words per kind, as constants)
  - Unit tests: `tests/test_checks.py` (`mi_d36_*`, `mi_d37_*`, `mi_d38_*`, `mi_d39_*`): one case per row of the probe in `P-C86` (id and tag not one space apart, a detail on a bare word, `open-ish`, a required clause missing, a clause on the wrong word or kind, anything after the old approval date, a second tag, no text, an almost-item line), and a clean case for each well formed form of each word
  - Manual: none here: `TC-I79` writes the text
  - Docs: none here: `TC-I79` writes the one `CHANGELOG.md` entry of `P-C86`
- *Done when:*
  - the line pattern has the groups `indent`, `id`, `prefix`, `kind`, `num`, `status`, `clauses` and `text`, requires exactly one space on each side of the tag and a text that is not empty, takes a bare status word followed by `)` or `;`, and rejects a `(` or a `*(` that follows the tag after zero or more whitespace as a second tag (text that starts with anything else may hold parentheses)
  - the clause pattern reads the clauses in full and checks each against its table: `by`, `proposed by`, `findings`, `settles` (the three forms, with `1, 4 and 7` and `2 to 5`), `modifies`, `modified by`, `supersedes`, `revised`, `see`, with the ids of the kind the table gives, each clause once and in any order
  - the words of `MI-D37` are accepted for their kind and no other, `todo` and `done` carry the clause of their kind, `modified by` and `revised` follow `approved` only, `approved` takes no date, and `extends`, `adds to`, `folded`, `settled by`, `open`, `deferred until` and `deferred; until` are rejected with a reason that names the new spelling
  - the function returns the status, the clauses and the ids, or a list of reasons, and a line that is not an item at all returns nothing, so that `CX-I25` can tell the two apart
  - the module has the rewrite of an old tag to the new one for every case of `TC-D89` (2) that is mechanical, and a legacy mode (`TC-D91`) that applies the rewrite and then reads the result; with the mode off the old spellings are rejected as above
  - unit tests pass
- *Evidence:* `src/dq_design/tag_grammar.py`, `src/dq_design/config.py` (`TAG_WORDS` and the tables beside it);
  `tests/test_checks.py` (`TagGrammarTests`: `test_mi_d36_*` to `test_mi_d42_*`) passes. The module is not wired into the
  model yet (`MI-I21`).
- *Implementation Item Dependencies:*

### MI-I21 Read the new grammar

Summary: MI-I21 Status: done Blocked By: Desc: The model reads the first line and the tag with the grammar module in its legacy mode and every reader uses the new words, a change's question tags are read as `done; by`, and a tree with old tags still checks clean.

- *Covers:* `MI-D36`, `MI-D37`, `MI-D38`, `MI-D39`, `MI-D40`, `TC-D91`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (`STATUS_DEFAULTS`: the words of `MI-D37`; the old words are only in the legacy rewrite of `MI-I20`), `src/dq_design/grammar.py`, `src/dq_design/model/docs.py` (the line, the tag, `QUESTION_TAG_RE`), `src/dq_design/model/ready.py`, `src/dq_design/model/goals.py`, `src/dq_design/model/build.py`, `src/dq_design/checks/cross.py`, `src/dq_design/checks/source.py`, `src/dq_design/cli.py` (`show`)
  - Unit tests: `tests/test_checks.py` (`mi_d36_*` to `mi_d40_*` and `tc_d91_*`; every test and fixture that writes a tag moves to the new spelling: `build_base`, `build_variant`, the examples; a few cases keep an old spelling to show that the legacy mode reads it)
  - Manual: none here: `TC-I79` writes the text
  - Docs: none here: `TC-I79` writes the one `CHANGELOG.md` entry of `P-C86`
- *Done when:*
  - a line that is not in the shape of `MI-D36` is not read as an item, and a tag is read as `MI-D37` and `MI-D38` say, with the module of `MI-I20` in its legacy mode (`TC-D91`): a tag in the new grammar is read as it is, and a tag in an old spelling (`approved <date>`, `extends`, `adds to`, `settled by`, `open`, `folded into` and the others of `TC-D89` (2)) is rewritten and then read, so that this repository, with its old tags, checks clean
  - the readers of the words (readiness, the waiting queue, goals, `show`, the checks of `Spawned:`, `settles`, `modifies` and `superseded`, the overview) use the new words, so that a question that is `superseded; by` another pulls in that question as `folded into` did
  - the question tags of a change's `## Questions to settle when accepted` section are read as `*(done; by <ids>)*` (`MI-D40`)
  - the word `blocked` is not read yet: `MI-I19` adds it
  - `python -m dq_design build --strict` is clean on this repository, whose design files are not touched by this item
  - the false-positive cases pass, `ConfigTests` still checks its non-default fixture clean, and the full test suite passes
- *Evidence:* `src/dq_design/config.py` (`STATUS_DEFAULTS`), `src/dq_design/grammar.py`, `src/dq_design/tag_grammar.py`
  (`LEGACY_MODE`, `read_legacy`), `src/dq_design/model/docs.py` (`classify_items`, `read_tag_line`, `complete_legacy_pairs`,
  `QUESTION_TAG_RE`), `src/dq_design/model/build.py`, `src/dq_design/model/ready.py`, `src/dq_design/model/goals.py`,
  `src/dq_design/model/show.py`, `src/dq_design/checks/cross.py`, `src/dq_design/checks/source.py`,
  `src/dq_design/checks/projects.py`, `src/dq_design/checks/approval.py`, `src/dq_design/output/html.py`;
  `tests/test_checks.py` (`TagReadingTests`: `test_mi_d36_*` to `test_mi_d40_*` and `test_tc_d91_*`; the fixtures and
  the cases of the checks are in the new spelling, and `approved <date>` stays in the fixture because the guard tests of
  `CX-I24` start from an earlier release's tag) passes, and `build --strict` is clean on this repository.
- *Implementation Item Dependencies:* `MC-I7`, `MI-I20`

### MI-I22 Stop reading the old spellings

Summary: MI-I22 Status: done Blocked By: Desc: The legacy mode of the grammar module is removed, so that an old spelling of a tag is rejected, and the model reads only the new grammar.

- *Covers:* `MI-D36`, `MI-D37`, `MI-D38`, `MI-D39`, `TC-D91`
- *Deliverables:*
  - Code: `src/dq_design/tag_grammar.py` (the legacy mode goes; the rewrite stays for `migrate tags` and the guard), `src/dq_design/model/docs.py`, `src/dq_design/grammar.py`
  - Unit tests: `tests/test_checks.py` (`mi_d36_*` to `mi_d39_*`: each old spelling of `TC-D89` (2) is no longer read as a tag, and the cases of `MI-I21` that kept an old spelling now expect the rejection)
  - Manual: none here: `TC-I79` writes the text
  - Docs: none here: `TC-I79` writes the one `CHANGELOG.md` entry of `P-C86`
- *Done when:*
  - an item with an old spelling is not read with its old meaning (`CX-I25` reports it), `approved <date>`, `extends`, `adds to` and the old words are no longer read, and no legacy mode is left in the code
  - `python -m dq_design build --strict` is clean on this repository, migrated by `TC-I80`
  - the full test suite passes
- *Evidence:* `src/dq_design/tag_grammar.py` (`read_item_line` reads the new grammar only; `LEGACY_MODE`, `read_legacy`
  and the bare-change reading are gone, and `rewrite_line`, `rewrite_tag` and `guard_rewrite` stay for `migrate tags` and
  the approval guard), `src/dq_design/model/docs.py` (`read_tag_line`, `QUESTION_TAG_RE`; `complete_legacy_pairs` is
  gone), `src/dq_design/model/build.py`, `src/dq_design/model/show.py`, `src/dq_design/migrate_tags.py`,
  `src/dq_design/checks/cross.py` (the `settled by` spelling is no longer read), `src/dq_design/config.py`,
  `src/dq_design/cli.py` (the `init` text), `src/dq_design/measure.py`, `tools/perf.py`, `examples/minimal`;
  `tests/test_checks.py` (`TagReadingTests.test_mi_d36_to_mi_d39_each_old_spelling_is_not_read_and_the_new_spelling_is_named`,
  `test_tc_d91_there_is_no_legacy_mode_left_in_the_grammar_module`, `TagGrammarTests.test_mi_d37_an_old_tag_is_rejected_and_the_rewrite_makes_the_new_one`;
  the fixtures are in the new spelling, and `MigrateTagsTests` and the guard test of `CX-D31` date them again, since they
  start from an earlier release's tags) passes, and `build --strict` is clean on this repository.
- *Implementation Item Dependencies:* `MI-I21`, `TC-I80`
### MI-I23 The grammar module for a change and a goal

Summary: MI-I23 Status: done Blocked By: Desc: One pure module reads the Summary line, the fields and the heading of a change and a goal, and the model reads only it.

- *Covers:* `MI-D43`
- *Deliverables:*
  - Code: `src/dq_design/change_grammar.py` (imports nothing of the model), `src/dq_design/grammar.py`, `src/dq_design/model/docs.py`, `src/dq_design/model/impl.py` (`item_fields`), `ready.py`, `show.py`, `build.py`, `claims.py`
  - Unit tests: `tests/test_checks.py` (`mi_d43_*`: one case per row of the probe of `P-C90`, and the clean cases; `ConfigTests` still checks clean)
  - Manual: none here: `TC-I92` writes the text
  - Docs: none here: `TC-I92` writes the one `CHANGELOG.md` entry of `P-C90`
- *Done when:*
  - a malformed line is returned with every reason, and a clean file reads as before
  - `Status: blocked; by <ids>` and `Status: superseded; by <id>` are read, and the old spellings are not
  - this repository checks clean and unit tests pass
- *Evidence:* `src/dq_design/change_grammar.py` (`read_summary`, `read_heading`, `read_fields`, `read_file`: a pure
  module that returns the line read, a `Malformed` with every reason, or nothing), `src/dq_design/model/docs.py`
  (`parse_change` and `parse_goal` read through it and carry `problems`), `src/dq_design/grammar.py` (the Summary and
  heading patterns of a change and a goal are gone), `src/dq_design/config.py` (a change's words are `blocked` and
  `superseded`), `src/dq_design/model/ready.py`, `src/dq_design/model/show.py`, `src/dq_design/model/goals.py`,
  `src/dq_design/claims.py`, `src/dq_design/checks/cross.py`, `src/dq_design/output/html.py`,
  `src/dq_design/output/markdown.py` (the readers use the new words); `tests/test_checks.py`
  (`ChangeGrammarTests.test_mi_d43_*`, and the fixtures of changes in the new spelling) passes, and `build --strict` is
  clean on this repository and on healthly's changes.
- *Implementation Item Dependencies:*

### MI-I24 The grammar module for an implementation item

Summary: MI-I24 Status: done Blocked By: Desc: One pure module reads the heading, the Summary line and the fields of an implementation item, and the model reads only it.

- *Covers:* `MI-D44`, `CX-D34`
- *Deliverables:*
  - Code: `src/dq_design/item_grammar.py` (imports nothing of the model), `src/dq_design/grammar.py`, `src/dq_design/model/impl.py` (`parse_impl`, `classify_impl`, `item_fields`), `src/dq_design/checks/cross.py`, `src/dq_design/checks/goals.py`, `src/dq_design/config.py` (`item-malformed` in `OTHER_KINDS`)
  - Unit tests: `tests/test_checks.py` (`mi_d44_*`: one case per row of the probe of `P-C93`, and the clean cases; `cx_d34_*`: the finding; `ConfigTests` still checks clean)
  - Manual: none here: `MI-I25` writes the text
  - Docs: none here: `MI-I25` writes the one `CHANGELOG.md` entry of `P-C93`
- *Done when:*
  - a malformed line is returned with every reason, and a clean file reads as before
  - the finding kind of the `CX-` decision reports it, and this repository checks clean and unit tests pass
- *Evidence:* `src/dq_design/item_grammar.py` (`read_summary`, `read_heading`, `read_fields`, `read_item`, `read_file`: a pure module), `src/dq_design/model/impl.py` (reads only through it), `src/dq_design/checks/cross.py` and `checks/goals.py` (report `item-malformed`), `src/dq_design/config.py` (`item-malformed` in `OTHER_KINDS`); `tests/test_checks.py` (`ItemGrammarTests.test_mi_d44_*`, `cx_d34_*`) passes, and `build --strict` is clean on this repository.
- *Implementation Item Dependencies:*

### MI-I25 Migrate and document the implementation item grammar

Summary: MI-I25 Status: done Blocked By: Desc: `migrate tags` rewrites the mechanical cases of an implementation item and lists the rest, and the manual, the guide and `CHANGELOG.md` say what is closed.

- *Covers:* `MI-D44`
- *Deliverables:*
  - Code: `src/dq_design/migrate_tags.py`
  - Unit tests: `tests/test_checks.py` (`MigrateTagsTests`: periods, `nothing` and `none`, spacing, idempotence, dry run, refusal over uncommitted changes)
  - Manual: none: the text is in the bundled references and the guide, which are not manual pages
  - Docs: one `CHANGELOG.md` entry for `P-C93`
- *Done when:*
  - `migrate tags` fixes the mechanical cases and lists the others with file, line and reason
  - the text says what is closed, and this repository checks clean
- *Implementation Item Dependencies:* `MI-I24`
- *Evidence:* `src/dq_design/migrate_tags.py` (walks the implementation files), `src/dq_design/item_grammar.py` (`rewrite_summary`, `rewrite_field`), `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/model-files.md`, `src/dq_design/skill/guide.md`, `CHANGELOG.md`; `tests/test_checks.py` (`MigrateTagsTests.test_mi_d44_*`) passes, and `build --strict` is clean on this repository.

### MI-I26 Leave an item with an unreadable Summary line out of `ready`

Summary: MI-I26 Status: done Blocked By: Desc: `ready` no longer defaults an item without a status to `todo`, so an item with an unreadable Summary line is in no list and `--next` never offers it.

- *Covers:* `MI-D45`
- *Deliverables:*
  - Code: `src/dq_design/model/ready.py` (the `it["status"] or "todo"` default)
  - Unit tests: `tests/test_checks.py` (`mi_d45_*`: an item with a malformed Summary line is in no `ready` list and not offered by `--next`, while `check` still reports `item-malformed`; a clean item is unchanged)
  - Manual: none
  - Docs: one `CHANGELOG.md` entry for `P-C101`
- *Done when:*
  - an item with an unreadable Summary line appears in no `ready` list and is never the `--next` item
  - `check` still reports it as `item-malformed`, and this repository checks clean and unit tests pass
- *Implementation Item Dependencies:* `MI-I24`
- *Evidence:* `src/dq_design/model/ready.py` (an item with no status is skipped when the unfinished work is built, and the `or "todo"` default is gone), `CHANGELOG.md` (the `P-C101` entry); `tests/test_checks.py` (`test_mi_d45_an_item_with_an_unreadable_summary_line_is_in_no_ready_list`) passes, and `build --strict` is clean on this repository.

### MI-I27 An item may cover no decision on purpose

Summary: MI-I27 Status: done Blocked By: Desc: `Covers: none (<reason>)` is read by the grammar and makes an item startable in `ready`, a bare `none` stays rejected, and `migrate tags` lists it instead of rewriting it.

- *Covers:* `MI-D47`
- *Deliverables:*
  - Code: `src/dq_design/item_grammar.py` (the form in `_list` for `Covers`, and `rewrite_field`), `src/dq_design/model/impl.py`, `src/dq_design/model/ready.py` (`_refine_reasons`), `src/dq_design/output/ready.py`
  - Unit tests: `tests/test_checks.py` (`mi_d47_*`: the form is read, a bare `none`, `nothing`, an empty parenthetical, text after it and a mix with ids are `item-malformed`, the item is `ready to start`, an empty `Covers:` still `ready to refine`, and `migrate tags` lists a bare `none` in `Covers` but still rewrites it in the other lists)
  - Manual: none: the text is in the bundled references and the guide, which are not manual pages
  - Docs: `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/model-files.md`, `src/dq_design/skill/guide.md`, and one `CHANGELOG.md` entry for `P-C103`
- *Done when:*
  - an item with `Covers: none (<reason>)` is read, is `ready to start` and is shown with that text
  - the other forms of `none` are reported as `MI-D44` says, and this repository checks clean and unit tests pass
- *Implementation Item Dependencies:* `MI-I24`
- *Evidence:* `src/dq_design/item_grammar.py` (`covers_none`, read by `_list` for `Covers`, and `rewrite_field` leaving a bare `none` in `Covers` for a person), `src/dq_design/model/ready.py` (`_refine_reasons` reads `covers_none`), `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/model-files.md`, `src/dq_design/skill/guide.md`, `docs/conventions.md`, `docs/model-files.md`, `CHANGELOG.md` (the `P-C103` entry); `tests/test_checks.py` (`test_mi_d47_*`) passes, and `build --strict` is clean on this repository.


### MI-I28 The model reads the archive and the stubs of superseded decisions

Summary: MI-I28 Status: done Blocked By: Desc: The model reads `archive.md` next to each `design.md`, attaches each entry to the stub of the same id as that decision's full text, registers the file without counting it, and reports no id twice.

- *Covers:* `MI-D48`, `MI-D49`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py` (read the archive file, recognise the stub text, attach the body to the decision), `src/dq_design/model/build.py` (register the file, count the stub as the decision), `src/dq_design/grammar.py` (the file name and the stub text)
  - Unit tests: `tests/test_checks.py` (`mi_d48_*`: a stub with an entry is one decision with its full text; a stub with no entry is read as a stub; an entry defines no id and so is no duplicate; the file is registered and not counted; the counts, the rollups and the coverage rows are the same before and after archiving)
  - Manual: `docs/conventions.md` (the archive file and the stub)
  - Docs: `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/model-files.md`, `src/dq_design/skill/guide.md`, and one `CHANGELOG.md` entry for `P-C115`
- *Done when:*
  - a repository with archived decisions builds the same overview as the same repository with the bodies in `design.md`, and `show` can read an archived body
  - this repository checks clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/model/docs.py` (`parse_archive`, the `stub` key of a tag), `src/dq_design/model/build.py` (`_attach_archives`, the archive keys of the model), `src/dq_design/model/show.py` (an archived decision prints its entry), `src/dq_design/grammar.py` (`ARCHIVE_FILE`, `STUB_TEXT`), `docs/conventions.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/model-files.md`, `src/dq_design/skill/guide.md`, `CHANGELOG.md` (the `P-C115` entry); `tests/test_checks.py` (`MiD48Tests.test_mi_d48_*`) passes, and `build --strict` is clean on this repository.

### MI-I29 The model reads a supersedes clause

Summary: MI-I29 Status: done Blocked By: Desc: The tag grammar accepts `supersedes XX-Dn, XX-Dm` on an approved decision, and the model records the several decisions it supersedes.

- *Covers:* `MI-D51`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py` (the clause), `src/dq_design/grammar.py`
  - Unit tests: `tests/test_checks.py` (`mi_d51_*`: a clause with one, two and three ids; a clause with a repeated id or a malformed list is a tag finding; a decision with no clause still reads as before)
  - Manual: `docs/conventions.md` (the `supersedes` clause)
  - Docs: `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/model-files.md`, `src/dq_design/skill/references/decisions.md` (a consolidation), and one `CHANGELOG.md` entry for `P-C116`
- *Done when:*
  - the model holds each decision's `supersedes` list, and this repository checks clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/tag_grammar.py` (the `supersedes` detail and the repeated-id reason), `src/dq_design/model/docs.py` (the `supersedes` key of a tag), `src/dq_design/grammar.py` (`supersedes_re`), `tests/test_checks.py` (`test_mi_d51_*`).
### MI-I30 The model reads a rationale file and the `rationale` clause

Summary: MI-I30 Status: done Blocked By: Desc: the tag grammar accepts the `rationale` clause on a decision, the model records `rationale/<id>.md` for it, registers the folder without counting it, and the approval guard allows adding or removing the clause as a tag-only edit.

- *Covers:* `MI-D52`, `MI-D53`
- *Deliverables:*
  - Code: `src/dq_design/grammar.py` and `src/dq_design/model/docs.py` (the clause), `src/dq_design/model/build.py` (the file per decision, the registered folder), `src/dq_design/checks/approval.py` (the tag-only edit)
  - Unit tests: `tests/test_checks.py` (`mi_d52_*`, `mi_d53_*`: the clause is accepted with other clauses, the file is recorded and not counted, `archive` leaves it in place, adding the clause to an approved decision passes the guard and another edit still fails)
  - Manual: `docs/conventions.md` (the `rationale` clause and the folder, equal to `references/conventions.md`)
  - Docs: `references/model-files.md` (the folder and the clause)
- *Done when:*
  - a decision whose tag says `rationale` has its file in the model, and no file means no entry
  - the guard accepts the added clause on an approved decision and refuses any other edit
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/tag_grammar.py` (the bare `rationale` clause), `src/dq_design/config.py` (`TAG_ITEM_CLAUSES`, `TAG_BARE_CLAUSES`), `src/dq_design/grammar.py` (`RATIONALE_DIR`), `src/dq_design/model/docs.py` (the `rationale` key of a tag), `src/dq_design/model/build.py` (`rationale`, `rationale_files`, the registered folder), `src/dq_design/checks/approval.py` (`_without_modifications`), `tests/test_checks.py` (`test_mi_d52_*`, `test_mi_d53_*`).

### MI-I31 The model reads the title of a decision, question and research topic

Summary: MI-I31 Status: done Blocked By: Desc: The model reads the bold lead-in title of a decision, question or research topic apart from its text, the JSON carries it, and the stub and archive that `archive` writes keep it.

- *Covers:* `MI-D54`
- *Deliverables:*
  - Code: `src/dq_design/model/docs.py` (the title and the text after it), `src/dq_design/model/build.py` and `src/dq_design/output/json.py` (the `title` key), the `archive` command (the stub `**Title.** Archived: see archive.md.`)
  - Unit tests: `tests/test_checks.py` (`mi_d54_*`: a title with a full stop, a bold span that is not a title, a title at the end of the line, a superseded stub, the archive keeping the title, the JSON key, the approval guard refusing an added title)
  - Manual: `docs/model-files.md` (equal to `references/model-files.md`)
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C124`)
- *Done when:*
  - a record whose text starts with `**<title>.**` has the title in the model and in `--json`, and a record with another leading bold span has none
  - `archive` leaves a stub that keeps the title, and `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/model/docs.py` (`split_title`, the `title` and `body` keys of a tag, the stub read after the title), `src/dq_design/model/build.py` (`title` of a blocker), `src/dq_design/model/show.py` (`title` of a record), `src/dq_design/output/json.py` (the format note), `src/dq_design/archive_move.py` (`_stub` keeps the title), `tests/test_checks.py` (`test_mi_d54_*`), `docs/model-files.md`, `CHANGELOG.md`.

### MI-I33 The guide, the init template and the examples put a new record's text on the line after its title

Summary: MI-I33 Status: done Blocked By: Desc: the guide, `references/decisions.md`, the `init` template and the examples write and show a new decision, question or research topic with the title alone on its line and the text from the next line.

- *Covers:* `MI-D55`
- *Deliverables:*
  - Code: `src/dq_design/skill/guide.md`, `references/decisions.md`, `conventions.md` (and the installed copies of `SKILL.md`), the `INIT_DESIGN` template in `src/dq_design/cli.py`, `examples/minimal/design/*/example/design.md`, `tools/perf.py`
  - Unit tests: `tests/test_checks.py` (`mi_d55_*`: the guide carries the example, the `init` template and the examples use the form and check clean, a one-line record still checks clean)
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`)
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C127`)
- *Done when:*
  - the guide shows a new record with its text on the line after the title
  - a record with its text on the title's line raises no finding
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I31`
- *Evidence:* `src/dq_design/skill/guide.md`, `src/dq_design/skill/SKILL.md` (and the installed copies), `src/dq_design/skill/references/decisions.md`, `conventions.md`, `model-files.md`, `src/dq_design/cli.py` (`INIT_DESIGN`), `examples/minimal/design/*/example/design.md`, `tools/perf.py`, `tests/test_checks.py` (`test_mi_d55_*`), `docs/conventions.md`, `docs/model-files.md`, `CHANGELOG.md`.

### MI-I34 The tag grammar and the model read `deferred; until` and derive what can be revisited

Summary: MI-I34 Status: done Blocked By: Desc: the word `deferred` takes the clause `until <ids>` on a decision, a question, a research topic and a change, the model keeps the ids, derives which deferred records can be revisited, and `migrate tags` leaves the clause alone.

- *Covers:* `MI-D56`
- *Deliverables:*
  - Code: `src/dq_design/tag_grammar.py` and `src/dq_design/config.py` (the clause `until` after `deferred`, ids of the four deferrable kinds), the grammar module of a change's Summary line (`MI-D43`), `src/dq_design/model/docs.py` and `model/build.py` (the `until` ids, `revisitable`), `src/dq_design/output/json.py` (the keys and the format note), `migrate tags` (no rewrite of `deferred; until`)
  - Unit tests: `tests/test_checks.py` (`mi_d56_*`: the clause on each of the four kinds and on a change, an id of another kind, several ids, the bare word, the old spelling `deferred until`, revisitable once every named record has left `deferred` and not before, a record that names an unknown id, the JSON keys, `migrate tags` leaving the clause)
  - Manual: `docs/model-files.md` (equal to `references/model-files.md`)
- *Done when:*
  - `*(deferred; until XX-Qn)*` is read on a decision, a question and a research topic, and `Status: deferred; until P-C12` on a change
  - a deferred record is revisitable exactly when every record it names is no longer `deferred`
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/tag_grammar.py`, `src/dq_design/config.py`, `src/dq_design/change_grammar.py`, `src/dq_design/model/docs.py`, `src/dq_design/model/build.py`, `src/dq_design/output/json.py`, `src/dq_design/skill/references/model-files.md`, `tests/test_checks.py` (`test_mi_d56_*`, `DeferredUntilTests`), `docs/model-files.md`.

### MI-I35 A change leaves a deferred record out of its counts, and `ready` lists what can be revisited

Summary: MI-I35 Status: done Blocked By: Desc: `ready` leaves a spawned deferred record out of the progress, the lists and the close test of its change, and prints the revisitable records in a section of their own.

- *Covers:* `MI-D56`, `MI-D57`
- *Deliverables:*
  - Code: `src/dq_design/model/ready.py` and `model/build.py` (the progress of a change, `--target`, `--next`, the close queue, the `revisit` section in the text, `--ai` and `--json` outputs)
  - Unit tests: `tests/test_checks.py` (`mi_d57_*`: a change that spawned a deferred record leaves it out of its done and total counts, lists nothing for it, can be closed and implemented, counts it again once it is taken up; `mi_d56_*`: the `revisit` section with the named records, a deferred record whose named record is still deferred listed nowhere)
  - Manual: `docs/conventions.md` (equal to `references/conventions.md`)
- *Done when:*
  - `ready --target <change>` does not count, list or name a spawned deferred record
  - `ready` prints a revisitable record under `revisit`, and no other list holds it
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I34`
- *Evidence:* `src/dq_design/model/ready.py`, `src/dq_design/output/ready.py`, `src/dq_design/cli.py` and `src/dq_design/workrun.py` (the unused `decide` waiting action removed), `src/dq_design/skill/references/conventions.md`, `tests/test_checks.py` (`test_mi_d56_*`, `test_mi_d57_*`, `RevisitReadyTests`), `docs/conventions.md`.

### MI-I36 The guide, the references and the changelog describe `deferred; until` and the uncounted deferred record

Summary: MI-I36 Status: done Blocked By: Desc: the guide, `references/conventions.md`, `model-files.md`, `decisions.md` and `migrate.md` describe the clause, what makes a record revisitable and that a change does not count a deferred record, and `CHANGELOG.md` has the entry for `P-C134`.

- *Covers:* `MI-D56`, `MI-D57`
- *Deliverables:*
  - Code: `src/dq_design/skill/guide.md`, `references/conventions.md`, `model-files.md`, `decisions.md`, `migrate.md` (and the installed copies of `SKILL.md`)
  - Unit tests: `tests/test_checks.py` (`mi_d56_*`: the guide and the conventions name the clause, the example in the conventions checks clean)
  - Manual: `docs/conventions.md`, `docs/model-files.md` (equal to the references)
  - Docs: `CHANGELOG.md` (`TR-D5`, one entry for `P-C134`: the clause, the three kinds of `CX-D54`, the change of `CX-D30`, the uncounted deferred record)
- *Done when:*
  - the guide says to write `deferred; until <ids>` for a record put off on purpose and `blocked; by` for one that waits
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:* `MI-I34`, `MI-I35`, `CX-I43`, `CX-I44`, `OV-I59`
- *Evidence:* `src/dq_design/skill/guide.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/decisions.md`, `docs/conventions.md`, `CHANGELOG.md`, `tests/test_checks.py`

### MI-I37 The bundled skill text, the docs and the design text say which kind "item" means

Summary: MI-I37 Status: done Blocked By: Desc: in `src/dq_design/skill/**`, `docs/`, `README.md` and the design text, a bare "item" means every kind, an implementation item is named "implementation item", and a decision, question or research topic is a "design record item" where one name is needed.

- *Covers:* `MI-D58`
- *Deliverables:*
  - Code: `src/dq_design/skill/SKILL.md` and its copies in `skills/`, `.agents/skills/` and `.claude/skills/`, `src/dq_design/skill/guide.md` (with a one-line definition of the three names beside the "Item types" heading, which keeps its name), `implement.md`, `implement-worktrees.md` and every file of `src/dq_design/skill/references/` (each bare use of the word reviewed and reworded where it means one kind), `README.md`, `design/README.md`
  - Unit tests: `tests/test_checks.py` (`mi_d58_*`: a test that the bundled text has no bare "item" next to the words of an implementation item's rules, built from the list of reviewed lines)
  - Manual: `docs/conventions.md`, `docs/model-files.md` and `docs/readme-format.md` (the same rewording, and the three names in "Items and ids")
  - Docs: `CHANGELOG.md` (the one entry for `P-C140`)
- *Done when:*
  - every bare "item" in the files above is generic, or is reworded to the kind it means
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/skill/guide.md`, `src/dq_design/skill/implement.md`, `src/dq_design/skill/implement-worktrees.md`, `src/dq_design/skill/references/conventions.md`, `src/dq_design/skill/references/model-files.md`, `docs/conventions.md`, `docs/model-files.md`, `README.md`, `CHANGELOG.md`, `tests/test_checks.py`

### MI-I38 The comments and docstrings of the source say which kind "item" means

Summary: MI-I38 Status: done Blocked By: Desc: in the comments and docstrings of `src/dq_design/**/*.py`, a bare "item" that means an implementation item says "implementation item", one that means a decision, question or research topic says "design record item", and the generic word stays.

- *Covers:* `MI-D58`
- *Deliverables:*
  - Code: the comments and docstrings of `src/dq_design/**/*.py` (about 220 uses, listed by the scan of `P-C140`), each read in context before it is reworded; no code, string or identifier changes
  - Unit tests: none; the check is that the syntax tree of every file, docstrings left out, is the same before and after
  - Manual: none
  - Docs: none
- *Done when:*
  - every reworded comment or docstring was judged from its context, and the ones that could not be placed are listed and left
  - the tree of every changed file, docstrings left out, is the same as before, `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/checks/cross.py`, `src/dq_design/checks/goals.py`, `src/dq_design/checks/source.py`, `src/dq_design/cli.py`, `src/dq_design/config.py`, `src/dq_design/item_grammar.py`, `src/dq_design/measure.py`, `src/dq_design/migrate_tags.py`, `src/dq_design/model/build.py`, `src/dq_design/model/docs.py`, `src/dq_design/model/goals.py`, `src/dq_design/model/impl.py`, `src/dq_design/model/ready.py`, `src/dq_design/model/show.py`, `src/dq_design/output/copies.py`, `src/dq_design/output/html.py`, `src/dq_design/output/ready.py`, `src/dq_design/tag_grammar.py`, `src/dq_design/timing.py`, `src/dq_design/workrun.py`

### MI-I39 The comments, docstrings and case labels of the tests say which kind "item" means

Summary: MI-I39 Status: done Blocked By: Desc: in `tests/test_checks.py`, a bare "item" in a comment, a docstring or the label of a test case that means an implementation item says "implementation item", one that means a decision, question or research topic says "design record item", and the generic word stays.

- *Covers:* `MI-D58`
- *Deliverables:*
  - Code: `tests/test_checks.py` (the 75 comments and 18 docstrings, and the five labels of cases that name an implementation item or a design record item), each read in context before it is reworded; no assertion, fixture text, expected output, identifier or test logic changes
  - Unit tests: none; the check is that the syntax tree of the file, docstrings left out, differs only in the five labels
  - Manual: none
  - Docs: none
- *Done when:*
  - every reworded comment, docstring or label was judged from its context, and the ones that could not be placed are listed and left
  - the unit tests pass and `build --strict` is clean
- *Implementation Item Dependencies:*
- *Evidence:* `tests/test_checks.py`

### MI-I40 The approved decisions say which kind "item" means

Summary: MI-I40 Status: done Blocked By: Desc: the approved decisions of the design tree say "implementation item" or "design record item" where the reviewed text meant one kind, and the reworded decisions carry `revised <date>`.

- *Covers:* `MI-D59`
- *Deliverables:*
  - Code: the `design.md` files of `tool/cli`, `output/overview`, `model/items`, `checks/cross`, `model/config`, `checks/ratchet` and `checks/source` (183 edits, each reviewed by the user as a table of the old and the new phrase), and the `revised` clause of each reworded decision
  - Unit tests: `tests/test_checks.py` (`mi_d59_*`: the five decisions whose title changed carry the new title and a `revised` date); the reworded files were checked against `HEAD` to differ only in the reviewed phrases and the tags, and `build --strict` must be clean in the run that the user makes with the bypass variable
  - Manual: none
  - Docs: none
- *Done when:*
  - every reviewed edit is made and `build --strict` is clean in the bypass run
- *Implementation Item Dependencies:*
- *Evidence:* `design/tool/cli/design.md`, `design/output/overview/design.md`, `design/model/items/design.md`, `design/checks/cross/design.md`, `design/checks/source/design.md` (183 reviewed phrases, 63 decisions tagged `revised 2026-12-31`, one phrase of `TC-D106` left for the 2100 character limit of `decision_max_chars`).

### MI-I41 The reader of a tag and of a list of references, with points

Summary: MI-I41 Status: done Blocked By: Desc: One module reads a tag and a list of references into a model that holds points, and writes them back, and the message of a clause named twice says how to merge.

- *Covers:* `MI-D60`, `MI-D62` (1, 2, 4)
- *Deliverables:*
  - Code: `src/dq_design/tag_grammar.py` (`read_item_line()` and a new `read_tag()` return each clause parsed; the forms of `modifies`, `modified by` and `see` take points; the text of one clause, with a point group allowed in it, is defined once; the message of a clause named twice), and a pure module `src/dq_design/refs.py` (`Ref`, `read_decision_refs()`, `read_any_refs()`, `format_refs()`)
  - Unit tests: `tests/test_checks.py` (`mi_d60_*`, `mi_d62_*`)
  - Manual: none (`MI-I44` writes the text)
- *Done when:*
  - `MI-D60` (1): `(2)` and `(2, 3 and 4)` are read; a range, an empty group and a number with a leading zero are malformed.
  - `MI-D60` (2, 3): a point is accepted in `modifies`, `modified by` (with `on`) and `see`, in no other clause, and only after a decision id.
  - `MI-D60` (5): an id named twice in one list is refused.
  - `MI-D60` (6): a tag with a point group ends at the first `)*` outside the group, and a tag without points reads as before.
  - `MI-D62` (1): `read_item_line()` and `read_tag()` return each clause parsed, the references as an id and a tuple of points.
  - `MI-D62` (2): the three functions of `refs.py` round-trip a list, and a reader that fails returns the reasons.
  - `MI-D62` (4): the message of a repeated list clause shows the merge with the points of one id joined, and that of a repeated single-value clause says to remove one.
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/refs.py` (`Ref`, `BadRefs`, `read_decision_refs()`, `read_any_refs()`, `format_refs()`, `merge_refs()`), `src/dq_design/tag_grammar.py` (`read_tag()`, `Tag`, `ItemTag.refs`, `_CLAUSE_TEXT` and `_TAG_BODY` defined once, `_read_body()`, `_twice()`), `tests/test_checks.py` (`TagPointsTests`: `test_mi_d60_*`, `test_mi_d62_*`).

### MI-I42 Covers and Builds On take points

Summary: MI-I42 Status: done Blocked By: Desc: `Covers:` and `Builds On:` are read through the shared readers, a parenthetical of numbers only is the points and any other is the note.

- *Covers:* `MI-D60` (2, 3, 4, 5), `MI-D61` (1, 2, 4)
- *Deliverables:*
  - Code: `src/dq_design/item_grammar.py` (`_list()` replaced by `read_decision_refs()` for `Covers` and `read_any_refs()` for `Builds On`, keeping `none (<reason>)` of `MI-D47`), `src/dq_design/model/impl.py` and the checks that read `covers` (the model holds references with points; a Coverage row is compared by id)
  - Unit tests: `tests/test_checks.py` (`mi_d60_*`, `mi_d61_*`)
  - Manual: none (`MI-I44` writes the text)
- *Done when:*
  - `MI-D61` (1): `` `CX-D1` (3, 4) `` is points, `` `CX-D1` (the reader part) `` is a note, and `` `CX-D1` (3, 4) (the reader part) `` is both, in that order; the text of a note is never read as points or ids.
  - `MI-D61` (2): the `Covers` lines of `healthly`, `mobiley`, `medialy`, `financial-modelling` and `tengri` read as before (the survey of 2027-01-01 found no numbers-only note).
  - `MI-D61` (4): `coverage-mismatch` compares ids only.
  - `MI-D60` (2): `Builds On` takes any id, a decision's with points; `Blocked By` and `Implementation Item Dependencies` stay ids only.
  - `MI-D47`: `none (<reason>)` still reads.
  - `MI-D60` (5): an id named twice in `Covers:` or `Builds On:` is refused by the reader and the line is `implementation-malformed`, as `CX-D59` says; `CX-I49` writes the message, and `TC-I145` makes `consolidate` merge the repeat.
- *Implementation Item Dependencies:* `MI-I41`
- *Evidence:* `src/dq_design/item_grammar.py` (`_refs()` normalises each entry and calls `read_decision_refs()` or `read_any_refs()`; `Field.refs`; `_numbers_only()`; `covers_none()` kept), `src/dq_design/model/impl.py` (`covers_refs`, `builds_on_refs`; `covers` and `builds_on` stay id lists, a repeat included, so `coverage-repeated` still reads it until `CX-I49`), `tests/test_checks.py` (`CoversPointsTests`: `test_mi_d60_*`, `test_mi_d61_*`, `test_mi_d47_*`; `Checks.test_mi_d60_covers_with_points_and_a_note_is_clean_and_a_repeat_is_implementation_malformed`).

### MI-I43 Every module reads a tag through the model

Summary: MI-I43 Status: done Blocked By: Desc: The modules that matched a tag with a pattern of their own call the reader and use its model, and a tag with a point group inside is accepted everywhere.

- *Covers:* `MI-D62` (1, 3, 5)
- *Deliverables:*
  - Code: `src/dq_design/grammar.py` (`guard_tag_re`), `src/dq_design/model/docs.py` (`QUESTION_TAG_RE`, `_clause_ids()`), `src/dq_design/model/show.py` (`TITLED_LINE_RE`), `src/dq_design/archive_move.py`, `src/dq_design/migrate_tags.py`, `src/dq_design/checks/cross.py`, `src/dq_design/checks/approval.py` (`_mod_ids()`, `TAG_RE`), `src/dq_design/consolidate.py` (`_mark_revised()`, `repoint_clauses()`), and the writer that renders a tag from the model
  - Unit tests: `tests/test_checks.py` (`mi_d62_*`)
  - Manual: none
- *Done when:*
  - `MI-D62` (1): no module outside the reader matches a tag with a pattern that reads `[^)]*` or `[^;)]+`.
  - `MI-D62` (3): repointing an id, adding `modified by` and marking `revised` render the tag from the model and leave the rest of the line byte for byte as it was.
  - `MI-D62` (5): each module, run on a line whose tag has a point group, gives the result it gives on the same line without points.
  - The whole suite passes and the output on an existing project does not change (`TR-D5`).
- *Implementation Item Dependencies:* `MI-I41`
- *Evidence:* `src/dq_design/tag_grammar.py` (`find_tag()`, `TagSpan`, `clause_parts()`, `render_inner()`, `edit_line_tag()`, `modification_refs()`; `add_modified_by()` renders through them), `src/dq_design/grammar.py` (`guard_tag()` in place of `guard_tag_re`), `src/dq_design/model/docs.py` (`_clause_ids()` reads the references of the model, `QUESTION_TAG_HEAD`), `src/dq_design/model/show.py` (`split_titled_line()`), `src/dq_design/archive_move.py`, `src/dq_design/migrate_tags.py`, `src/dq_design/checks/cross.py` (`_done_by_details()`), `src/dq_design/checks/approval.py` (`_mod_ids()`, `find_tag()`, `blank_tag()`), `src/dq_design/consolidate.py` (`repoint_clauses()`, `_mark_revised()`, `_named()`); `tests/test_checks.py` (`OneTagReaderTests`: `test_mi_d62_*`, `MigrateTagsTests.test_mi_d62_*`). An entry with points is held as written by `repoint_clauses()` (`TC-D139` (2)); reporting it as a block is `TC-I144`.

### MI-I44 The guidance, the references and the changelog name points

Summary: MI-I44 Status: done Blocked By: Desc: The guide and the references show the forms with points and no longer mention the note of `Covers`, and `CHANGELOG.md` has one entry for `P-C139`.

- *Covers:* `MI-D60`, `MI-D61` (2, 3)
- *Deliverables:*
  - Code: `docs/conventions.md` (`Covers`, `modifies`, `modified by`, `see`, `Builds On`), `docs/model-files.md` and their copies in `src/dq_design/skill/references/`, the docstring and the `Covers:` message of `src/dq_design/item_grammar.py`, the guide text of the skill, and `CHANGELOG.md` (one entry: the forms with points, the finding kind `decision-point-unknown`, and that a parenthetical of numbers only in `Covers` is now read as points)
  - Unit tests: `tests/test_checks.py` (`mi_d61_*`: the references name no note)
  - Manual: `docs/conventions.md`, `docs/model-files.md`
- *Done when:*
  - `MI-D61` (2): no guide, reference or message tells an author to write a note in `Covers`, and the copies in `src/dq_design/skill/references/` match `docs/`.
  - `MI-D61` (3): the references say that what part of a decision an implementation item takes goes in its `Done when` bullets.
  - `MI-D60`: the references show the forms with points for each place that takes them.
  - The `CHANGELOG.md` entry names each change of a finding kind (`TR-D5`).
- *Implementation Item Dependencies:* `MI-I42`, `MI-I43`, `CX-I48`, `CX-I49`, `TC-I143`, `TC-I144`, `TC-I145`
- *Evidence:* `docs/conventions.md` and `docs/model-files.md` (the forms with points in the tag clause table, the `modifies` and `modified by` text, the consolidating entry, the `Covers` bullets and the field text), their copies `src/dq_design/skill/references/conventions.md` and `src/dq_design/skill/references/model-files.md`, `src/dq_design/skill/references/consolidating.md` (held entries with points), `src/dq_design/skill/guide.md`, `src/dq_design/item_grammar.py` (the docstring and the messages of a `Covers:` or `Builds On:` list no longer tell an author to write a note), `CHANGELOG.md` (one entry for `P-C139`), `tests/test_checks.py` (`PointsGuidanceTests`: `test_mi_d61_*`, `test_mi_d60_*`).

### MI-I45 The clause `replaces` and the status `replaced`

Summary: MI-I45 Status: done Blocked By: Desc: a decision can carry `replaces`, an old one `replaced; by`, and a replaced decision is not live in Coverage, the rollups, `ready`, `list`, `show` and `archive`.

- *Covers:* `MI-D64`, `MI-D65`, `TC-D150`
- *Deliverables:*
  - Code: `src/dq_design/config.py` (the status word `replaced` of a decision, with the other fixed words), `src/dq_design/tag_grammar.py` (the clause `replaces` and the clause `by` after `replaced`; a decision only), the model of `src/dq_design/model/` (a replaced decision is not live; it has one successor), `src/dq_design/cli.py`, `src/dq_design/archive_move.py` and the archive command (a replaced decision is archived as a superseded one), and the Migration Step `archive-superseded` (it finds `decision-unarchived` for either status; `CX-I51` adds the finding for a replaced decision)
  - Unit tests: `tests/test_checks.py` (`mi_d64_*`, `mi_d65_*`, `tc_d150_*`)
  - Manual: none (`TC-I159` writes the text)
- *Done when:*
  - `MI-D64` (1): `replaces XX-Dn, XX-Dm` and `replaced; by NEW` are read, both clauses may be in one tag for different ids, and a clause named twice is `tag-malformed`.
  - `MI-D64` (2): a replaced decision is out of Coverage, the rollups and `ready`, `archive` moves its body, and `show` prints its first line.
  - `MI-D64` (3): `consolidate` ignores `replaces` and changes nothing for it.
  - `MI-D65` (1) and (2): `replaced` on a question or a research topic, and `replaces` on anything but a decision, is `tag-malformed`; `replaces` with points is malformed.
  - `MI-D65` (3) and (4): a replaced decision is finished, `archive` moves its body and leaves the stub with `*(replaced; by XX-Dm)*`, and a second run changes nothing.
  - `TC-D150` (1) and (2): `archive` handles `superseded` and `replaced` alike, and the step `archive-superseded` fixes both after asking when the project baselined the finding.
  - The status word is the one place `config.py` adds, and every comparison with `superseded` is reviewed for `replaced`.
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/config.py` (the word `replaced`, the clause `replaces`, the counter shared with `d_superseded`), `src/dq_design/tag_grammar.py` (`replaces`, `by:replaced`, an id named once and never in both `supersedes` and `replaces`, no points), `src/dq_design/archive_move.py` (`ARCHIVED_WORDS`, `unarchived_words()`), `src/dq_design/migration.py` (the step `archive-superseded` names the word), `src/dq_design/model/docs.py`, `src/dq_design/model/ready.py`, `src/dq_design/model/goals.py`, `src/dq_design/model/listing.py`, `src/dq_design/model/searching.py`, `src/dq_design/model/show.py`, `src/dq_design/consolidate.py`; `tests/test_checks.py` (`mi_d64_*`, `mi_d65_*`, `tc_d150_*`) passes. The comparisons of `src/dq_design/checks/` with `superseded` are left to `CX-I51`.

### MI-I46 The tag clause `part of`

Summary: MI-I46 Status: done Blocked By: Desc: the tag grammar reads `part of <head>` on a decision in any status, and keeps it when a decision is retagged.

- *Covers:* `MI-D67` (2, 7)
- *Deliverables:*
  - Code: `src/dq_design/tag_grammar.py` (the clause), `src/dq_design/config.py` (the tag tables; no setting), `src/dq_design/model/docs.py` (the clause on the decision, as `supersedes` is)
  - Unit tests: `tests/test_checks.py` (`mi_d67_*`: `*(approved; part of XX-Dn)*` and `*(superseded; by XX-Dm; part of XX-Dn)*` are read; two ids, or the clause on a question or a research topic, is `tag-malformed`; a tag with `part of` and `supersedes` is `tag-malformed`)
  - Manual: `docs/model-files.md` and `docs/conventions.md` (the tag tables), with their copies under `src/dq_design/skill/references/`
- *Done when:*
  - `MI-D67` (2): the clause is read in every status of a decision, once, with one decision id, and the decision model exposes it.
  - `MI-D67` (7): the tag tables name `part of`; `migrate tags` leaves it as written.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/tag_grammar.py` (`part of`, one decision id, never with `supersedes`), `src/dq_design/config.py` (`TAG_ITEM_CLAUSES`), `src/dq_design/model/docs.py` (`part_of` on the decision); `docs/conventions.md`, `docs/model-files.md` and their copies under `src/dq_design/skill/references/`; `tests/test_checks.py` (`mi_d67_*`) passes. `CHANGELOG.md` is left to the entry of the change (`P-C138`).

### MI-I47 The implementation item status `superseded` and the field `Superseded By`

Summary: MI-I47 Status: done Blocked By: Desc: the Summary line reads `Status: superseded`, and the field `Superseded By` names the replacement.

- *Covers:* `MI-D68` (1, 2, 3, 6)
- *Deliverables:*
  - Code: `src/dq_design/item_grammar.py` (the word and the field), `src/dq_design/config.py` (the fixed word, no setting, `TC-D81`), `src/dq_design/model/impl.py` (the status and the field on the implementation item)
  - Unit tests: `tests/test_checks.py` (`mi_d68_*`: `Status: superseded` with an empty `Blocked By` is read; a non-empty `Blocked By` is malformed; `Superseded By` is read once and a second one is malformed; a field name outside the closed list is still rejected; the text of `Done when` and `Evidence` is untouched)
  - Manual: `docs/model-files.md` and `docs/conventions.md` (the Summary line, the status words, the fields), with their copies under `src/dq_design/skill/references/`
- *Done when:*
  - `MI-D68` (1): `superseded` is a status word of an implementation item, bare, with an empty `Blocked By`.
  - `MI-D68` (2): the field `Superseded By` holds one implementation item id and is in the closed field list.
  - `MI-D68` (3), (6): only the status line and the field change for an item, and `migrate tags` needs no step.
  - `build --strict` is clean and the unit tests pass
- *Implementation Item Dependencies:*
- *Evidence:* `src/dq_design/item_grammar.py` (`WORDS`, `FIELD_NAMES`, one implementation item id for `Superseded By`), `src/dq_design/config.py` (the word and its counter, shared with `i_dropped` until `CX-I54`), `src/dq_design/model/impl.py` (`STATUS_FIELD`, `superseded_by` on the implementation item); `docs/conventions.md`, `docs/model-files.md` and their copies under `src/dq_design/skill/references/`; `tests/test_checks.py` (`mi_d68_*`) passes. The presence of `Superseded By` with the status, the replacement checks and the separate overview count are left to `CX-I54`; `CHANGELOG.md` is left to the entry of the change (`P-C138`).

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
| `MI-D36` | `MI-I20`, `MI-I21`, `MI-I22` | `mi_d36_*` |
| `MI-D37` | `MI-I19`, `MI-I20`, `MI-I21`, `MI-I22` | `mi_d37_*` |
| `MI-D38` | `MI-I19`, `MI-I20`, `MI-I21`, `MI-I22` | `mi_d38_*` |
| `MI-D39` | `MI-I20`, `MI-I21`, `MI-I22` | `mi_d39_*` |
| `MI-D41` | `MI-I20` | `mi_d41_*` |
| `MI-D42` | `MI-I20` | `mi_d42_*` |
| `MI-D40` | `MI-I21` | `mi_d40_*` |
| `MI-D43` | `MI-I23`, `TC-I92` | `mi_d43_*` |
| `MI-D44` | `MI-I24`, `MI-I25` | `mi_d44_*` |
| `MI-D45` | `MI-I26` | `mi_d45_*` |
| `MI-D46` | `MI-I8` | `mi_d46_*` |
| `MI-D47` | `MI-I27` | `mi_d47_*` |
| `MI-D48` | `MI-I28` | `mi_d48_*` |
| `MI-D49` | `MI-I28` | `mi_d48_*` |
| `MI-D50` | none | no code: only the wording of three decisions and four items changes; no behaviour does |
| `MI-D51` | `MI-I29` | `mi_d51_*` |
| `MI-D52` | `MI-I30` | `mi_d52_*` |
| `MI-D53` | `MI-I30` | `mi_d53_*` |
| `MI-D54` | `MI-I31` | `mi_d54_*` |
| `MI-D55` | `MI-I33` | `mi_d55_*` |
| `MI-D56` | `MI-I34`, `MI-I35`, `MI-I36` | `mi_d56_*` |
| `MI-D57` | `MI-I35`, `MI-I36` | `mi_d57_*` |
| `MI-D58` | `MI-I37`, `MI-I38`, `MI-I39`, `TC-I137` | `mi_d58_*` |
| `MI-D59` | `MI-I40` | `mi_d59_*` |
| `MI-D60` | `MI-I41`, `MI-I42`, `MI-I44` | `mi_d60_*` |
| `MI-D61` | `MI-I42`, `MI-I44` | `mi_d61_*` |
| `MI-D62` | `MI-I41`, `MI-I43` | `mi_d62_*` |
| `MI-D64` | `MI-I45`, `TC-I159` | `mi_d64_*` |
| `MI-D65` | `MI-I45` | `mi_d65_*` |
| `MI-D66` | `CX-I55` | `mi_d66_*` |
| `MI-D67` | `MI-I46`, `CX-I53` | `mi_d67_*` |
| `MI-D68` | `MI-I47`, `CX-I54` | `mi_d68_*` |
