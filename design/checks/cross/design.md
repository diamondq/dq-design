# Cross-file checks

*Depends on:* `MI`, `MC`.
*Used by:* `CR`, `OV`, `TC`.

The checks that read the whole design tree together (`src/dq_design/impl_checks.py`, `run`). The finding kinds and
what each one means are in `docs/conventions.md`.

## Decisions

- **CX-D1** *(approved)* **Every finding kind is configured.** Every finding has a kind, and every kind is known to the configuration: either in
  a switchable group (`[checks]`) or in the list of other kinds. A test fails when a kind is emitted that the
  configuration does not know, so a new check cannot be added without a way to turn it off.
- **CX-D2** *(approved)* **Check groups and disabled kinds.** Groups of kinds are switched in `[checks]` (approval_guard, manual, source,
  known_gaps, layout, changes, no_code_reason), and single kinds with `disable_kinds`.
- **CX-D3** *(approved; modified by CX-D26, CX-D31, CX-D24)* **Approval guard against HEAD.** The approval guard compares the approved decisions of the working tree with git
  `HEAD`: an approved decision may not be edited, removed, reopened, or approved without a valid date. The person who
  really means it commits with the environment variable named by `[approval] bypass_env` set to `1` (default
  `DQ_DESIGN_ALLOW_APPROVED_EDIT`); automation and agents never set it. A guard finding is never written to the baseline.
- **CX-D4** *(approved)* **Optional manual checks.** The manual checks are an optional group. The manual folder, the keyword of the
  `<!-- covers: ... -->` block and the stub marker are settings; their behaviour is the one healthly specified in its
  healthly-PS-D21 and healthly-PS-D27, now described project-neutrally in `docs/conventions.md`.
- **CX-D5** *(approved; modified by CX-D54)* **Checks of changes.** Checks of changes: a done change whose spawned items are not all finished; an
  accepted change that spawned nothing; a change deferred until something already finished; a done or rejected change
  with no outcome; an unknown scope; a change folded into something that is not another change; a bad heading or
  Summary line. An unknown spawned id is an ordinary `dangling-ref`, and change ids take part in `id-gap`.
- **CX-D6** *(approved)* **Change checks on by default.** The group of change checks is on by default, an exception to `TR-D5`: it can only
  fire on files in the changes folder, which no project had before changes existed.
- **CX-D7** *(approved)* **The checker never uses the network.** The checker never touches the network. Anything that talks to a tracker is a
  separate command.
- **CX-D8** *(approved)* **Checks compare default status words.** A check compares the default word of a status role, never a project's own word
  (`MC-D3`).
- **CX-D9** *(approved)* **Findings name the fix.** A finding about a file's name, its folder or a field's value names the fix in the
  message, not only the fault: the `git mv` source and target, the heading to write, the field to add, or the tag to
  change. It is written for whoever repairs the tree, a person or an agent that did not make it, so it says what to do
  rather than what is wrong alone. The change layout kinds (`MI-D16`) and the two research findings-file kinds
  (`MI-D14`) read this way first; a kind whose fault has no mechanical repair keeps a plain message.
- **CX-D10** *(approved)* **Prefix starts with the layer letter.** Every subsystem prefix starts with its parent layer's single capital letter
  (`<L><S>-`, e.g. `PX-` under `## P: Platform`). A subsystem whose prefix starts with another letter is `prefix-layer`,
  in `[checks] layout` and on by default (an exception to `TR-D5`: every compliant tree is quiet, and a project that
  wants another naming scheme disables `prefix-layer` or `[checks] layout`). The message names the fix (`CX-D9`).
- **CX-D11** *(approved; settles CX-Q1)* **Ready to refine is a ready stage.** "Ready to refine" is a stage in the `ready` query (`MI-D17`), not a
  `check` finding: no `item-unrefined` finding kind is added, leaving `config.py` and `check --strict` unchanged
  (`coverage-missing` and `done-covers-proposed` already enforce the strict invariants).
- **CX-D12** *(approved; settles CX-Q2)* **Guard follows moved design files.** The approval guard (`CX-D3`) follows moved and renamed design files —
  including moving the whole `[project] docs` folder in the same commit — by matching decisions by ID against `HEAD`'s
  live design tree. It reads `HEAD`'s `dq-design.toml` (or the `--config` file's `HEAD` copy, defaulting to the standard
  settings when absent and falling back to the working tree's config if unreadable) to find `HEAD`'s `[project] docs`
  folder and live-file rules. When `[project] docs` changed, it compares every live file under `HEAD`'s `[project] docs`
  (`git ls-tree`) against every live file under the working tree's `[project] docs`, so a folder move (or copy) with
  unchanged decisions makes no findings and no `newly-approved` notices, while edits (`approved-text-changed`),
  reopenings (`approved-reopened`), and deletions (`approved-removed`) during the move are still caught regardless of
  git's rename similarity threshold. When `[project] docs` is unchanged, it compares changed and untracked live files
  under `[project] docs` by decision ID (covering staged `git mv`, unstaged `mv`, and decisions moved between files),
  and also follows `git diff HEAD --name-status -M` renames whose target is a live file under `[project] docs` and whose
  source was outside `[project] docs` (such as a pre-0.3.0 `docs/` tree with no `dq-design.toml`), excluding `history/`
  paths.
- **CX-D13** *(approved; settles CX-Q3)* **Guard fails closed on git errors.** Extends `CX-D3` and `CX-D12`: when the approval guard runs on a
  directory that contains a `.git` entry (directory or gitfile) and a required `git` command fails (after
  config-isolated retry per `TC-D14`), fail closed instead of silently skipping by emitting an ephemeral
  `approval-git-error` finding (in `[checks] approval_guard`, never written to the baseline) whose message includes
  git's `stderr` (`P-C26`). Directories without `.git` remain quiet.
- **CX-D14** *(approved)* **Manual scan ignores fenced code.** Extends `CX-D4`: when `manual_checks` scans a manual page for its `<!-- covers: ... -->`
  block (`[manual] covers_keyword`) and its `[manual] stub_marker`, it ignores Markdown fenced code blocks (backtick or
  tilde fences of three or more characters) and inline code spans (backtick spans), so markers quoted as examples in
  documentation are not taken for the page's own. Inside a covers block, any id whose prefix is not a subsystem of the
  project is skipped (matching `dangling-ref` and `CS-D1`), so another project's ids are not reported as
  `manual-covers-unknown` (`P-C11`).

- **CX-D15** *(approved; modified by CX-D30, CX-D43, CX-D55; revised 2026-12-31)* **More change checks.** Extends `CX-D5` and `MI-D19`, with new finding kinds in `[checks] changes` (each
  with a `config.py` entry, a test and a `CHANGELOG.md` note, `CX-D1`, `TR-D5`): `change-nothing-spawned` also covers
  a `done` change; `change-questions-missing` reports a change with no `## Questions to settle when accepted` section;
  `change-question-untagged` reports an untagged question in an `accepted` or `done` change (`open`, `deferred` and
  `rejected` changes need no tag); `change-question-ref` reports a tag id that does not exist or whose status is not
  allowed. An `accepted` change allows a decision (proposed or approved), an implementation item in any state, or a question in any
  state; a `done` change allows an approved decision, a `done` implementation item, or a settled question. A tag that is present is
  checked in every status, and a dropped implementation item or superseded decision is always rejected (`P-C29`).
- **CX-D16** *(approved; settles P-C35 questions 4 and 5)* **README structure checks.** Extends `CX-D10`: the README's structure is
  checked, where today a line that matches no pattern is skipped without a word (`P-C35`). (1) New finding kinds, in a
  new `[checks] readme` group so a project can switch them off, each with a `config.py` entry, a test with a quiet
  case and a `CHANGELOG.md` note (`CX-D1`, `TR-D5`): no layer heading at all; a level-2 heading that looks like a layer
  but is not one (`## Platform`, `## p: Platform`); two layers with the same letter; two rows with the same prefix or
  the same folder; a table row that nearly matches and is skipped (a prefix without the trailing dash or the backticks,
  fewer than three cells); a subsystem row before the first layer heading; a row whose folder does not exist or has no
  design file. Before any is added it is compared with what `cross.py` and `model/docs.py` already report, so no
  finding is reported twice. The diagram-id checks (a box id that is no layer letter or prefix, an edge naming an id in
  no box) are not wanted. (2) Each is a problem that fails `--strict`, not an advisory finding, and a finding names the
  fix (`CX-D9`). (3) Existing projects get them as ordinary findings: one that already has hits runs `baseline update`
  once when it upgrades, and the release note in `CHANGELOG.md` says so.
- **CX-D17** *(approved; settles P-C35 question 7; revised 2026-12-31)* **Done implementation item covering a proposed decision.** Extends `CX-D15` and `TC-D25`: a `done` implementation
  item that depends on, or covers, a decision still tagged `*(proposed)*` is a problem. The kind is new, in the
  `[checks] changes` group, with a `config.py` entry, a quiet case and a `CHANGELOG.md` note, and the finding names the
  decision and the implementation item (`P-C35`).
- **CX-D18** *(approved; settles CX-Q4; revised 2026-12-31)* **Reuse done-covers-proposed.** Extends `CX-D17`: the kind that `CX-D17` asks for is
  `done-covers-proposed`, which already exists (always on, in `OTHER_KINDS`), so no second kind is added and the kind
  does not move into the `changes` group (`P-C35`). A `done` implementation item that names a `*(proposed)*` decision in `Covers:` is
  a problem, and an implementation item cannot depend on a decision (`Depends on items:` names implementation items only, `depends-unknown`), so
  nothing else is checked. The finding names the decision and the implementation item.
- **CX-D19** *(approved; modified by CX-D25 and CX-D65; revised 2026-12-31)* **Dropped implementation items are out of coverage.** A `dropped` implementation item is out of coverage (`P-C39`). (1) Every check on an implementation item's
  `Covers:` skips a dropped implementation item: `coverage-mismatch` (both ways), `reading-missing`, `covers-unknown`,
  `covers-superseded` and `done-covers-proposed`; its Coverage row is not required, and a dropped implementation item that a row still
  lists is not checked against its `Covers:`. (2) A dropped implementation item does not count as covering: a decision whose Coverage
  row lists only dropped implementation items is treated as a row with no implementation item, so it must say `none` with `no code: <reason>` or
  `coverage-none-reason` reports it (no new kind). (3) An implementation item may cover a decision of another subsystem: its row in
  the decision's subsystem lists it or not as that subsystem chooses, and `docs/conventions.md` says so (the check
  already allows it). (4) `Depends on items`, `Blocked By`, `Evidence`, `Manual` and the test names are unchanged:
  they already treat a dropped implementation item as finished.

- **CX-D20** *(approved; settles P-C14 questions 2 and 3; modified by CX-D21 and CX-D47)* **Cited ids of other projects.** Cited ids of other projects are checked
  (`P-C14`). (1) *Against a checkout.* When the project of a `<project>-<id>` (`MI-D20`) has a `path` (`MC-D7`) and the
  folder exists, the id must be defined in that project's design tree and must not be superseded there; otherwise a
  finding of the new kind `project-id-unresolved` is reported. The checkout is only read. (2) *No checkout, no
  finding.* A project with no `path`, a folder that is missing, or one that holds no design tree is not checked, and
  nothing is printed, so a clean clone and CI see no difference. (3) *A bare unknown prefix.* An id-shaped word whose
  prefix is no subsystem of this project and that is not part of the `<project>-<id>` form is a finding of the new kind
  `id-unknown-prefix`, in the design docs, the manual pages and the source scan (`CS-D10`). The kind is on by default,
  with a `[checks]` switch to turn it off (`TR-D5`), and `CHANGELOG.md` says it is a breaking change for a project that
  cites another's ids bare. There is no exemption for examples or code spans: an example is written with a project
  name, or lives where the scan does not look. It replaces the part of `CS-D1` that ignores such an id.

- **CX-D21** *(approved; modifies CX-D20)* **Folders skipped by unknown-prefix check.** `[checks] unknown_prefix_skip` is a list of folders, relative to
  the project root, whose files `id-unknown-prefix` does not read; the default is none. It switches off only that kind:
  in such a folder a cited `<project>-<id>` is still checked against a checkout (`project-id-unresolved`). A folder
  matches a file by whole path segments (`tests` does not match `tests-old`). It is for a folder whose ids are fixtures
  of other projects, such as a test suite; an example id anywhere else is written with a listed project instead, such
  as `example-PC-D5`.
- **CX-D22** *(approved; settles P-C40 question 9)* **Goal checks.** Checks of goals in the first version (`MI-D22`,
  `MI-D23`): unknown ids, numbering gaps, a badly formed goal file and a cycle between goals; a hard dependency on
  an excluded id; an active goal that needs deferred work, however it is reached; an active goal whose `Needs:` names
  dropped or rejected work (reached through a link, such work is skipped); a goal marked done while something it
  needs is unfinished; an active goal with no `Needs:` or no `Done when:`.
- **CX-D23** *(approved; settles P-C43 questions 2 and 5)* **A done goal is checked as it closes.** A `done` goal is checked as it is closed, not
  ever after: `goal-done-unfinished` and `goal-excluded-needed` are reported for a `done` goal only while it is `done` in
  the working tree and not yet `done` at git `HEAD`. So work written after a goal is closed cannot make it fail, and a
  clean checkout, CI included, reports neither for a committed `done` goal. It replaces the part of `CX-D22` that checks
  these on every run.
- **CX-D24** *(approved; modifies CX-D3; modified by CX-D31, CX-D39, CX-D44)* **Guard accepts a revision.** The approval guard accepts an edit of an approved decision's text,
  as a revision, only when at git `HEAD` the decision cited a decision that is now superseded, in a way
  `cites-superseded` reports (outside a sentence about replacement), and its tag keeps the approval date and gains a
  `revised <date>` that is not in the future. `build` and `check` print `notice[newly-revised]` for it. A second
  revision adds a second `revised <date>`.
- **CX-D25** *(approved; settles P-C65; modifies CX-D19; revised 2026-12-31)* **Reading list checks removed.** The checks on the `Reading list` (`reading-missing`,
  `reading-unknown`, `reading-superseded`) are removed (`MI-D30`). In their place a new finding kind,
  `reading-list-unsupported`, is always on and reports each `## Reading list` heading in an `implementation.md`, naming
  the file and line. Its message says the section is no longer supported and that the AI should delete it; the ids it
  names are not moved. The tool never deletes it itself, so a project that consumes a release with this check cleans
  itself up on its first `build --strict`. The kind stays; it is not a transition aid to be dropped later. It replaces
  `reading-missing` in the list of checks that `CX-D19` (1) says skip a dropped implementation item.
- **CX-D26** *(approved; settles P-C66 questions 1, 2 and 3; modifies CX-D3; modified by CX-D31 and TC-D139)* **Guard accepts tag-only modifies edit.** The approval guard accepts a
  tag-only edit of an approved decision that adds `modifies` or `modified by` ids (`MI-D31`), only when, in the working
  tree, each id named is a decision that exists, is not dropped and names the edited one back (`modifies` and
  `modified by` pair up). The text and the approval date stay as at `HEAD`; `build` and `check` print
  `notice[newly-modified]` for it. Any other edit of the tag stays `approved-text-changed`. (2) A new kind,
  `modifies-mismatch`, always on, reports a `modifies` or `modified by` that names no existing decision or has no
  matching tag on the other side. Citing a modified decision is no finding. (3) A new kind, `modification-untagged`, in
  a check group of its own that is off by default, reports a decision whose text says it replaces, extends, amends or
  changes part of an approved decision, without naming that decision in `modifies`. Its message tells the AI to add
  `modifies` to this decision and `modified by` to the base, which (1) allows. The tool never edits a decision
  itself and does not retrofit the decisions already worded that way (`CX-D24`, `MI-D27`, `MI-D28`, `MI-D29`); with the
  group on, it reports them and the AI fixes them.
- **CX-D27** *(approved; settles P-C71)* **Renamed dependency field reported.** A new finding kind, `depends-on-items-renamed`, is always on and reports each
  field `Depends on items` in an `implementation.md`, naming the file and line (`MI-D32`). Its message gives the new name,
  `Implementation Item Dependencies`, and says the AI should rename the field. The tool never edits the file itself, so a
  project that consumes a release with this check cleans itself up on its first `build --strict`, as for
  `reading-list-unsupported` (`CX-D25`). The kind stays; it is not a transition aid to be dropped later.
- **CX-D28** *(approved; settles P-C72 questions 2 and 3; modified by CX-D65; revised 2026-12-31)* **Builds On and dependency checks.** Checks of `Builds On` (`MI-D34`) and of
  `Implementation Item Dependencies` (`MI-D32`), three new always-on kinds. (1) `builds-on-unknown` reports an id in
  `Builds On` of this project that does not exist. (2) `builds-on-retired` reports an id there that is dropped (an
  implementation item, question, research topic or goal), superseded (a decision) or rejected (a change); the message
  tells the AI to review whether the implementation item still rests on it. It blocks nothing. (3) `depends-wrong-kind` reports each id
  of another kind, and each word that is no id, in `Implementation Item Dependencies`, naming the file and line; its
  message says to move an id to `Builds On`. This replaces the silent drop that the field had; an empty field or `none`
  is no finding, and an id of another project is reported as `project-id-misplaced` already. The tool never edits the
  file. `CHANGELOG.md` names the three kinds as a breaking change for a project that has such ids (`TR-D5`).
- **CX-D29** *(approved; settles P-C83 questions 1 and 3; modified by CX-D30, CX-D54; revised 2026-12-31)* **Blocked by checks.** Checks of the tag `blocked by` of a decision,
  a question, a research topic or a change (`MI-D35`), new always-on kinds. (1) A blocker that does not exist, and a blocker that
  is already finished, are reported as for an implementation item's `Blocked By` entry (`blocked-by-unknown`, `blocked-by-finished`
  already exist; the tag uses them). It replaces `change-deferred-finished`, which is retired. (2) `blocked-by-deferred` reports a blocker that is `deferred`, because waiting
  for something chosen not to do now never ends, as `goal-needs-deferred` does for an active goal. (3) A cycle of
  blockers is reported once for the whole cycle; it crosses kinds and includes the `Blocked By` and
  `Implementation Item Dependencies` edges of implementation items. (4) An item that blocks itself is reported. (5) The
  tag `deferred until` on a decision, a question, a research topic or a change is reported, with the message to write
  `blocked by` (`MI-D35`). Not checked: a research topic marked `done` while a blocker is unfinished, because the tag
  is replaced and nothing is left to compare. `CHANGELOG.md` names the change of the tag word (`TR-D5`).
- **CX-D30** *(approved; modifies CX-D15, CX-D29; settles P-C86 questions 7 and 8; modified by CX-D54, TC-D137, CX-D58; rationale; revised 2026-12-31)* **Malformed tag and design record item line.** Two finding kinds report a
  line that the grammar of `MI-D36` to `MI-D38` does not accept, and the checks of the tag read its clauses.
  1. `tag-malformed` reports a design record item whose tag breaks the shape or the grammar of its word or clause: a word that is
     not one of its kind's (`MI-D37`), a required clause that is missing, a clause after a word that does not take it
     or on a kind that is not listed, a clause twice, an id of the wrong kind, a detail that is not its closed form (a
     date, a list of numbers), a pair of a decision and a question in `superseded; by`, a second tag (a `(` or a `*(`
     directly after the tag, after zero or more whitespace), and the old spellings. The message names the rule, the
     line and the fix (`CX-D9`); an old spelling names the new one, and `deferred until` (also written `deferred;
     until`) says to write `blocked; by`, which replaces the separate report of `CX-D29` (5).
  2. `item-line-malformed` reports a `design.md` bullet that starts with an id of a known prefix and a `D`, `Q` or `R`
     number (any case, bold or not, colon or not) and is not read as a design record item.
  3. A malformed tag keeps its id registered, so that text that cites it is not dangling; the design record item is not counted. An
     `item-line-malformed` line registers its id when it can be read with only its case or bolding changed, and
     registers nothing when no id can be read.
  4. `research-file-missing` and `research-file-name` read `findings`; a `done` research topic with no `findings` and
     a `done` question with no `by` are `tag-malformed`. The `settled` kinds (`settled-no-settler` and the others)
     keep their names and read `by`. The checks of the ids a tag names (an unknown id, a `settles` that the question
     does not name back, `modifies-mismatch`) are unchanged.
  5. Both kinds are ordinary kinds (`CX-D1`), never guard kinds, and can be baselined (`TC-D89`).
  6. Not checked: what the text says, the first-sentence cut at 300 characters (`OV-D17`), the number of clauses.
  7. It modifies `CX-D15` (a question of a change tagged `*(done; by <id>)*`, `MI-D40`) and `CX-D29` (5).
- **CX-D31** *(approved; modifies CX-D3, CX-D24, CX-D26; modified by MI-D42, CX-D60; settles P-C86 question 4; rationale)* **Guard compares no date.** The
  approval guard no longer compares a date (`MI-D39`).
  1. `approved-date-invalid` and `approved-undated-new` leave `config.py`. A tag that is `approved` followed by a date
     is `tag-malformed`.
  2. An approved decision whose tag at `HEAD` has the form of an earlier release may be edited to the tag that the
     migration of `TC-D89` writes from it, with no change to the text after the tag and no bypass variable: the date
     is dropped; `extends` and `adds to` become `modifies`, with the `modified by` that `CX-D26` accepts on the decision it names; `extends ID,
     which supersedes ID` becomes `modifies ID; supersedes ID`; a bare change id (`; P-C66`) becomes `settles P-C66`.
     Every other edit of the tag stays `approved-text-changed`; `notice[newly-modified]` is printed as before.
  3. `notice[newly-approved]` stays a notice: it compares with `HEAD` and does not read the date.
  4. `CX-D3` loses "approved without a valid date", `CX-D24` its tag that keeps the approval date, and `CX-D26` its
     sentence that the approval date stays as at `HEAD`; the rest of each stands.
- **CX-D32** *(approved; modified by TC-D149)* **Outdated workflow pin.** A generated workflow whose pin is older than the installed tool is reported (`P-C88`). (1)
  *What is read.* Each `*.yml` and `*.yaml` under `.github/workflows/` is searched for the pin of `TR-D22`
  (`dq-design.git@v<X.Y.Z>`); a file that has none is not a generated one and is not looked at. (2) *The note.* When
  the pin is older than the installed tool, `check` prints `notice[workflow-pin-old]`, naming the file, the pin, the
  installed version and the command that regenerates it (`init --ci github --force`), the way a stale skill stub is
  reported. It is a notice and never a finding: it does not fail `--strict`, is not baselined, and so a project one
  release behind is not stopped each day. (3) *Newer or equal.* A pin equal to the installed tool, or newer, prints
  nothing; a project that pins an older tool in its workflow on purpose reads the note as information.
- **CX-D33** *(approved; rationale)* **Malformed change or goal.** Two finding kinds report a Summary line, a field or a heading of a change or a goal
  that the grammar of `MI-D43` does not accept (`P-C90`).
  1. `change-malformed` reports a change whose Summary line, field or heading breaks `MI-D43`: a status word that is
     not one of its words, a clause that the word does not take or lacks, an empty `Scope:` or `Desc:`, spacing other
     than one space, an old spelling (`deferred until`, `blocked by` with no `;`, `folded into`), a field outside the
     closed names, a field twice, a bullet that looks like a field and is not, prose or a range in `Spawned`, a
     heading with no title, a line that starts `Summary:` and is not read, and a `done`, `rejected` or `superseded`
     change with no `Outcome`.
  2. `goal-malformed` is the same for a goal (its names and words, and `Needs` and `Excludes` in place of `Spawned`).
  3. The message names the rule, the line and the fix (`CX-D9`), and an old spelling names the new one.
  4. Both are in the findings ratchet and in `config.py`, so a project that has such a file baselines them and is not
     stopped before it migrates.
  5. `change-deferred-finished` goes, since nothing can be written `deferred until` any more, and `change-folded`
     goes in favour of the `superseded` rules: a change superseded by nothing, by itself, or by something that is not
     a change is `change-malformed`. `change-outcome` is subsumed by (1) for the words it covered and keeps its name
     for them.
  6. A file that is not read keeps its id registered, as a malformed tag does (`CX-D30` (3)).
  7. The readers (`ready`, `show`, `build`, `claims`) read `blocked; by <ids>` and `superseded; by <id>`.
- **CX-D34** *(approved; modified by TC-D137; revised 2026-12-31)* **Malformed implementation item.** A new finding kind, `item-malformed`, reports a heading, a Summary line or a field of an
  implementation item that the grammar of `MI-D44` does not accept (`P-C93`). (1) *What it reports.* One finding per line
  that breaks `MI-D44`, with every reason of the line: a status word that is not one of the five or has text after it, a
  `Blocked By` that is not an ids list or is not empty exactly when the status is `blocked`, an empty `Desc:`, spacing
  other than one space, a Summary line out of order or in another case, a heading with no title or with the wrong
  spacing, a field outside the closed names, a field twice, a bullet that looks like a field and is not, an ids list
  (`Covers`, `Implementation Item Dependencies`, `Builds On`) that holds prose, a range, `none`, `nothing` or a final
  period, a parenthetical of `Covers` that is not balanced, and a `Summary:` line outside every implementation item. (2) *`item-summary`
  is kept* for the three things it reports today (the number of Summary lines, the line not directly under the heading,
  the line naming another id), and `item-malformed` does not repeat them; `depends-wrong-kind` is kept as `CX-D28`
  defines it, so a word that is no id in `Implementation Item Dependencies` is reported by both kinds, each for its own
  rule. (3) *The message* names the rule, the line and the fix (`CX-D9`). (4) *A line that is not read.* An
  implementation item whose Summary line is malformed keeps its heading registered, so that text that cites it is not dangling, and is
  not counted; the warnings of the model for an unreadable Summary line, for `blocked` with nothing in `Blocked By` and
  for a `Blocked By` on another status go, being `item-malformed`. (5) *The ratchet.* It is an ordinary kind of
  `OTHER_KINDS` (`CX-D1`), never a guard kind, so a project that has such an implementation item baselines it and is not stopped
  before `migrate tags` (`MI-D44` (5)) rewrites it. (6) *`CHANGELOG.md`* names the new kind and the replaced warnings
  (`TR-D5`).
- **CX-D36** *(approved; modifies CX-D35; modified by CX-D62)* **Only superseded decisions are archivable.** The checks and the approval guard of `CX-D35` know only `superseded`
  decisions as archivable (`MI-D49`, `P-C115`). In `CX-D35` (1), (2) and (3), a `dropped` decision does not exist: the
  guard allows the move for a `superseded` decision only, `decision-unarchived` reports a `superseded` decision whose
  body is still in `design.md`, and `archive-orphan` reports an entry whose stub has a status other than `superseded`.
  `archive.md` is read like any other `.md` file under the docs folder by the checks that scan every file (citations,
  `modifies-mismatch`), and `CX-I29` settles what those checks report on it, which is nothing that they did not report
  before the decision was archived (`CX-D35` (4)).
- **CX-D38** *(approved; modified by CX-D61)* **Supersedes matching and long chains.** The checks match a `supersedes` clause and report a long chain (`P-C116`). (1) *Matching.*
  A decision whose tag has `supersedes XX-Dn` must be the `superseded by` successor of `XX-Dn`, and a decision that two
  or more decisions name in `superseded by` must carry a `supersedes` clause naming all of them. A mismatch is reported
  as `supersedes-mismatch`. (2) *A long chain.* An approved decision with at least a set number of `modified by` tags gets a notice,
  `notice[modification-chain-deep]`, with a hint to consolidate it. It is a notice, not a finding: it fails nothing and
  goes in no baseline, so it is on by default and a project that never reads the settings still sees it. The number is
  the `[checks]` setting `modification_chain_depth`, whose default is 2; `0` turns the notice off. (3) *Citations.* `cites-superseded` is unchanged; `TC-D110` is
  what repoints the citations.
- **CX-D39** *(approved; modifies CX-D24; modified by CX-D56)* **Guard holds a consolidation revision.** The approval guard holds a revision that cites a consolidated decision to the
  citation alone (`P-C116`, `TC-D110` (3)). (1) *When.* `CX-D24` accepts the revision of an approved decision that
  cited a decision now superseded, whatever else the text says. For a citation of a decision that a live approved
  decision names in its `supersedes` clause, the guard accepts the revision only when the text of the decision is, word
  for word, its text at git `HEAD` with each id the clause names replaced by the decision that carries the clause (a run
  of such ids joined by `, ` or ` and ` collapses to one), and the tag is as `CX-D24` says. (2) *How the texts are
  compared.* As the guard compares text today: the text of `parse_decisions`, without the tag and with every run of
  whitespace collapsed to one space, so a different line wrap, or a longer tag that moves the first words of the body to
  another line, is no difference. Any other difference, such as a changed word, an added or removed sentence or an id the
  clause does not name, is `approved-text-changed`. (3) *Other citations.* A citation of a decision that is superseded
  without a `supersedes` clause on its successor, and every other edit, is judged by `CX-D24` as before, so a revision
  made by hand keeps its rule.
- **CX-D37** *(approved)* **Stub without an archive entry.** A stub whose body is missing from the archive is reported (`P-C115`). *`stub-without-entry`.*
  A new finding kind, an ordinary kind of `OTHER_KINDS` (`CX-D1`), on by default, reports a decision in `design.md`
  whose text is the stub text of `MI-D48` (`Archived: see archive.md.`) and that has no `## <id>` entry in the
  `archive.md` of the same folder, because the body of a superseded decision would then be lost. The message names the
  decision and the fix (restore the entry from `git`, or the body of the decision into `design.md`). It complements
  `archive-orphan` of `CX-D35` (3), which reports the opposite case, an entry with no stub. `CHANGELOG.md` names the
  new kind (`TR-D5`).
- **CX-D35** *(approved; modified by CX-D36, CX-D40, CX-D62)* **Checks know the archive.** The checks and the approval guard know the archive of `MI-D48` (`P-C115`). (1) *The guard.*
  Moving the body of an approved decision into `archive.md` is allowed when the decision is `superseded` or `dropped`
  and the entry in `archive.md` is identical to the text the decision had at `HEAD`, with the stub's tag the same as
  the tag at `HEAD` (a `superseded; by` or `dropped` tag that the same working tree adds is allowed as it is today). An
  entry that differs by any character is an approval-guard violation, and so is a stub that is removed or a decision
  that moves out of an archive. (2) *`decision-unarchived`.* A new finding kind, an ordinary kind of `OTHER_KINDS`
  (`CX-D1`), on by default, reports a `superseded` or `dropped` decision whose body is still in `design.md`, with the
  fix `run dq-design archive`. A project that has such decisions and does not archive them baselines the finding. (3)
  *`archive-orphan`.* A new kind reports a `## <id>` entry in `archive.md` whose stub is missing from the `design.md`
  of the same folder, or whose stub has a status other than `superseded` or `dropped`. (4) *Citations.* A citation of an
  archived id is not dangling, and `cites-superseded` and the other checks that read the status of the cited decision
  read it from the stub. A check that reads the text of a decision (`modification-untagged`, the citation findings in
  the text) reads the archived text when it needs it and reports nothing for an archived decision that it did not report
  before. (5) *`CHANGELOG.md`* names the two new kinds (`TR-D5`).
- **CX-D40** *(approved; modifies CX-D35; modified by CX-D42)* **Archived citations not reported.** A citation in archived text is not reported (`P-C120`). In `CX-D35` (4),
  `cites-superseded` reports nothing for a citation inside an entry of `archive.md`: the entry holds the text of a
  decision as it was when the decision was superseded, and `consolidate` leaves it alone (`TC-D110` (2)). A citation in
  a `design.md` is reported as before, whether the cited decision is archived or not. `CHANGELOG.md` names the change
  (`TR-D5`).
- **CX-D41** *(approved; modified by CX-D59; revised 2027-01-01)* **One Coverage row per decision.** A decision heads one row of the Coverage table (`P-C120`). (1) *The rule.* In the Coverage
  table of a subsystem's `implementation.md`, a decision heads one row, which lists every implementation item that implements it (or
  `none`) and every test prefix; `conventions.md` says so. (2) *`coverage-repeated`.* A new finding kind, an ordinary
  kind of `OTHER_KINDS` (`CX-D1`) beside the other coverage kinds, on by default, reports a decision that heads more than
  one row of one table, with the lines of the rows. Its fix says to merge them into one row, with the implementation items joined by
  `, ` and each test prefix once, and to reread the note of the merged row, which may say something that no longer
  holds (such as `modifies` after a consolidation). It blocks like the other kinds. (3) *Existing rows.* A repository
  with such a decision merges the rows or baselines the finding; this repository merges the two rows of `OV-D22`.
  (4) *`CHANGELOG.md`* names the new kind (`TR-D5`).

- **CX-D42** *(approved; modifies CX-D40; modified by CX-D51)* **Research findings may cite superseded ids.** `cites-superseded` reports nothing for a citation inside a research findings
  file (`P-C120`). In `CX-D40`, besides an entry of `archive.md`, a file under a `research/` folder of the design tree
  is not scanned by `cites-superseded`: it records an investigation as it was, and `consolidate` leaves it alone
  (`TC-D111` (2)). The research topics listed in a `design.md` are reported as before. `CHANGELOG.md` names the change
  (`TR-D5`).
- **CX-D43** *(approved; modifies CX-D15; revised 2026-12-31)* **Settled question may name a superseded decision.** A settled question of a `done` change may name a superseded decision whose
  chain leads to a live one (`P-C120`). In `CX-D15`, `change-question-ref` accepts, in a `done` change, a question tag
  that names a superseded decision when following `superseded by` from it reaches an approved decision. A superseded
  decision whose chain ends in no approved decision, and a superseded decision in a change that is not `done`, are
  rejected as before, and so is a dropped implementation item. The change file is not edited: it records which decision settled the
  question when it did. `CHANGELOG.md` names the change (`TR-D5`).

- **CX-D44** *(approved; modifies CX-D24; modified by CX-D56)* **A second revision replaces the date.** A second revision replaces the date of the `revised` clause (`P-C120`). In
  `CX-D24`, the tag of an approved decision has one `revised <date>` clause (the tag grammar allows each clause once,
  `MI-D38` (3)), so a second revision does not add a second clause: the date of the clause is replaced by today's date,
  which is not in the future and later than the date it replaces. The approval guard accepts that edit under the rules
  of `CX-D24` and `CX-D39`, `build` and `check` print `notice[newly-revised]` when the date differs from the one at
  `HEAD`, and `consolidate` replaces the date of a decision that is already revised instead of adding a clause. A tag
  with a repeated `revised` clause stays `tag-malformed`.
  `CHANGELOG.md` names the change (`TR-D5`).

- **CX-D45** *(superseded; by CX-D59)* **Repeated cover is reported.** Archived: see archive.md.

- **CX-D46** *(approved; modifies TC-D112, TC-D116)* **No id-gap with reservation on.** `id-gap` reports nothing when `[ids] enabled` is true (`P-C121`). It
  modifies `TC-D112` (4), which accepts a gap in a series, and `TC-D116`, which reports a hand-numbered record as
  `id-unreserved`. (1) *When.* With `[ids] enabled = true` (the default) the check
  skips every series, the old numbers of a repository that began before `next-id` included, because `TC-D116` (2)
  already leaves its old records alone and a gap there cannot be told from an abandoned reservation. With `[ids]
  enabled = false` the check reports the gaps exactly as before, since nothing then reserves a number and a gap can mean
  a deleted record. (2) *Reads nothing more.* The check reads the setting only: no remote and no reservation ref, so it
  adds no `ids-unchecked` case. (3) *Kind.* The kind and its group (`layout`) stay, so `config.py` changes nothing and a
  `disable_kinds` entry or a baseline line for it stays valid. (4) *Text.* `docs/conventions.md` and its copy under
  `src/dq_design/skill/references/` say that a gap is reported only when `[ids] enabled` is false, and `CHANGELOG.md`
  names the change of behaviour (`TR-D5`).

- **CX-D47** *(approved; modifies CX-D20; revised 2026-12-31)* **A goal is a defined id.** A goal is a defined id, like a change. It modifies `CX-D20` (1), which says the cited id "must
  be defined in that project's design tree". The model's `defined` map (id to the file that defines it, `OV-D11`) holds
  the ids of the design files, the implementation files and the changes but not the goals (`MI-D22`), so a goal cited
  as `<project>-<id>` was reported by `project-id-unresolved` although the checkout has it, and neither the HTML copies
  nor the links into a checkout (`OV-D47`) knew a goal. (1) *The map.* `model["defined"]` also holds each goal id, with
  the path of its file, the first definition winning as for the other kinds. (2) *Whole-file ids.* A change and a goal
  are each one whole file, so a link to either has no `#<id>` anchor; the places that leave the anchor off for a
  change (the HTML copies, the deferred pages and the links into a checkout) do so for a goal too, and the HTML copy of
  a goal file is written like that of a change file. (3) *One way to look an id up.* The places that handle a goal or
  a change on their own because `defined` lacked a goal (the goal union in `tree_ids` and the goal and change fallback
  of the `id-unreserved` text in `ids.py`, and the separate goal branch in `show`) are removed where `defined` now does
  the same; `show` still tells the kinds apart, because a decision, an implementation item, a change and a goal print differently. A
  goal that fails to parse (`goal-malformed`) has no id and is not in the map, as now. (4) *The check.* A goal id
  defined in the checkout satisfies `project-id-unresolved`, whatever its status; a goal has no `superseded` state, so
  `is superseded` never applies to one; an id defined nowhere is reported as before, and a project with no checkout is
  still not checked (`CX-D20` (2)). (5) *Kind.* The kind and its group stay, so `config.py` changes nothing. (6) *Text.*
  `CHANGELOG.md` says a goal cited as `<project>-<id>` is no longer reported, is linked, and has an HTML copy
  (`TR-D5`); `docs/conventions.md` (the HTML copies) says the goal files are among them.
- **CX-D48** *(approved)* **Rationale file checks.** Two checks guard the rationale files of `MI-D52`, in a switchable group `rationale` in
  `[checks]`, on by default (an exception to `TR-D5`: it can only fire on a folder or a clause that no project had
  before, as `CX-D6`). `P-C117`. (1) `rationale-orphan` reports a file in a `rationale/` folder whose name is not
  `<id>.md` of an existing decision of that subsystem, and a file whose decision's tag does not say `rationale`. (2)
  `rationale-missing` reports a decision whose tag says `rationale` and that has no file. (3) Each message names the
  fix: the `git mv` target, the clause to add, or the file to write (`CX-D9`). (4) Both kinds are added to `config.py`
  (`CHECK_GROUPS`) and to `CHANGELOG.md` (`TR-D5`).
- **CX-D49** *(approved; modified by CX-D52)* **Decision too long.** `decision-too-long` reports a decision whose text is longer than the limit. It is an
  ordinary finding, on by default, and the findings ratchet holds it like the others: a decision already over the limit
  goes in `design-baseline.txt` once, and a new long decision fails the build (`CX-D1`). The limit is the setting
  `[checks] decision_max_chars`, default 1400 (about 12 lines of 120 columns). `P-C117`. (1) *Count.* The characters of
  the decision's text, from its first line to the line before the next item, each line trimmed and the lines joined by
  one space, so that a decision counts the same wrapped or on one line (a line limit would miss a decision written as
  one long line); a blank line or a line of whitespace adds nothing. (2) *Scope.* Every long decision, whether or not it
  has a rationale file, approved decisions included; a superseded decision is a one-line stub and never fires. (3)
  *Message.* It names the decision and says to keep the rule and to move the reasons to `rationale/<id>.md` (`MI-D52`).
  (4) *Upgrade.* Being on by default is an exception to `TR-D5`: a project with long decisions fails its first check
  after the upgrade until its user runs `baseline update --allow-new` once. An agent never passes `--allow-new`. The
  `CHANGELOG.md` entry says so. The baseline holds one entry per decision (the kind and the ids of the message), so a
  baselined decision that grows stays known, and one trimmed under the limit is reported as fixed until `baseline
  update` removes its entry. (5) The kind and the setting go in `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry,
  and the validated setting) and in `CHANGELOG.md` (`TR-D5`).
- **CX-D50** *(approved)* **One numbered list per decision.** `decision-multiple-lists` reports a decision that holds more than one numbered list (`MI-D52`
  (7)); none is fine. `P-C117`. (1) *Why.* A number in a citation (`XX-Dn (2)`) names one point only when the decision
  has one numbering; and a consolidation that merges decisions (`MI-D51`, `TC-D110`) renumbers the points of one list,
  not of several. (2) *What counts.* A list starts at an item numbered `1.`: an indented line of the decision that begins
  `1. `. A decision with two or more such lines has more than one list (a second list, or a list nested in an item).
  Items that do not start at 1, and text that merely contains `1.` mid-line, are not counted. (3) *Scope.* Every
  decision, approved ones included; a superseded stub never fires. (4) *Kind.* An ordinary finding, on by default and held
  by the baseline ratchet like `CX-D49` (`CX-D1`). The message names the decision and says to merge the points into one
  list or to move them to `rationale/<id>.md`. (5) The kind goes in `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry)
  and in `CHANGELOG.md` (`TR-D5`).
- **CX-D51** *(approved; modifies CX-D42)* **Rationale files may cite superseded ids.** A rationale file (`MI-D52`) is exempt from `cites-superseded` like a research
  findings file. `P-C117`. In `CX-D42`, besides an entry of `archive.md` and a file under a `research/` folder, a file under
  a `rationale/` folder of the design tree is not scanned by `cites-superseded`: it records why a rule was chosen as it
  was then, and may name a decision that the rule replaced. `consolidate` leaves it alone (`TC-D111` (2)). The decision
  that has the file is reported as before. `CHANGELOG.md` has the one entry of `P-C117` (`TR-D5`).
- **CX-D52** *(approved; modifies CX-D49)* **Title checks.** Two checks guard the titles of `MI-D54`, in a switchable group `titles` in
  `[checks]` (`P-C124`).
  1. `title-missing` reports a decision, question or research topic whose text does not start with a title. The message
     names the fix: a bold lead-in ending in a full stop (`CX-D9`).
  2. `title-too-long` reports a title longer than 80 characters, counted over the text between the bold markers with its
     full stop. Nothing else on the line counts, so the stub words `Archived: see archive.md.` of a superseded decision
     never push a title over the limit.
  3. The limit `[checks] decision_max_chars` of `CX-D49` is counted over the text after the title, so titling a decision
     cannot make it too long.
  4. Both kinds are added to `config.py` (`CHECK_GROUPS`) and to `CHANGELOG.md` (`TR-D5`). The migration (`TC-D121`)
     titles every record, so the baseline holds none of them.
- **CX-D53** *(approved)* **Titles group on by default.** The group `titles` of `CX-D52` is on by default, so a new record cannot be added without a
  title (`P-C124`). It fires on every untitled record of a project that has not migrated, so the `CHANGELOG.md` entry
  says so, and such a project sets the group off in `[checks]` until its records are titled (healthly does this when it
  bumps its pin, `TR-D5`).
- **CX-D54** *(approved; settles P-C134 questions 5 and 6; modifies CX-D5, CX-D29, CX-D30)* **Deferred until checks.**
  Checks of the clause `until` of `deferred` (`MI-D56`) and of a deferred record in `Spawned:` (`MI-D57`).
  1. *Unknown, self, cycle.* `deferred-until-unknown` reports a named id that does not exist, `deferred-until-self` a
     record that names itself, and `deferred-until-cycle` a cycle of records that name each other in `until` clauses,
     once for the whole cycle, because none of them could ever be revisited. Only `until` edges count: a record
     `blocked; by` another one is not an edge. An id of a kind that cannot be deferred is `tag-malformed` (`MI-D38` (5)).
     The three are new always-on kinds, ordinary kinds (`CX-D1`) that can be baselined (`TC-D89`).
  2. *Not reported.* A named record that is not deferred, or is finished: the deferred record is revisitable and
     `ready` says so (`MI-D56` (3)). `blocked-by-deferred` and `goal-needs-deferred` are unchanged; `CX-D29` (3) does not
     read `until`.
  3. *`CX-D30`.* `deferred; until` is no longer an old spelling. `deferred until` (no semicolon) is still reported, and
     the message now names both fixes: `deferred; until <ids>` for a record put off on purpose and `blocked; by <ids>`
     for one that waits. `CX-D29` (5) says only `blocked by`: it is read with this.
  4. *Changes.* `change-unfinished` (`CX-D5`) leaves out a spawned record that is `deferred` (`MI-D57`); a record that
     is taken up again after its change is `done` is reported by it from then on.
  5. *`CHANGELOG.md`.* It names the three kinds and the change of `CX-D30` (`TR-D5`).
- **CX-D55** *(approved; modifies CX-D15; settles P-C134 question 8; revised 2026-12-31)* **A done change may cite a deferred question or decision.**
  In `CX-D15`, `change-question-ref` accepts, in a `done` change, a question tag that names a question or a decision that is
  `deferred`, as well as a `done` question or an approved decision.
  1. *Why.* A change question that the user put off on purpose is settled by the deferred question that carries it
     forward, or by the proposed decision that the user put off (`*(done; by XX-Qn)*`, `XX-Qn` or `XX-Dn` deferred); the
     change can then be closed.
  2. *Unchanged.* A question that is `todo`, `blocked`, `dropped` or `superseded`, and a decision that is `proposed` or
     `blocked`, are rejected in a `done` change as before; an implementation item is never deferred; an `accepted` change allows what
     it allowed.
  3. *`CHANGELOG.md`.* It names the change of `change-question-ref` (`TR-D5`).
- **CX-D56** *(approved; modifies CX-D39 and CX-D44; settles P-C136 questions 11 and 12)* **Guard accepts the fix of a held citation.**
  The approval guard accepts the AI's correction of a citation that `consolidate` held back (`TC-D130`), which `CX-D39`
  would refuse because the new number is not the old one (`P-C136`).
  1. *When.* The text of an approved decision at `HEAD` cites a decision that a live approved decision names in its
     `supersedes` clause, with a clause number after the id or before it.
  2. *Masked.* In the text at `HEAD` and in the new text, each such citation, whether it names the old id or the one that
     replaced it, with or without a number, is replaced by one placeholder before the texts are compared. The rest must
     be word for word as `CX-D39` (2) says. Any other difference is `approved-text-changed`.
  3. *Date.* For this edit the `revised` date may equal the date at `HEAD`; for every other revision it must be later
     (`CX-D44`).
  4. *Order.* The result does not depend on whether `consolidate` or the AI edited first, since the text is judged
     against `HEAD`.
  5. *One function.* The guard and `consolidate` use the one function that finds a held citation, so they agree.
  6. *`CHANGELOG.md`.* It names the change of the guard (`TR-D5`).

- **CX-D58** *(approved; modifies CX-D30; modified by CX-D59)* **A named point must exist.**
  A reference with points to a decision that lacks one of them is a finding (`MI-D60`, `P-C139`).
  1. *Kind.* `decision-point-unknown`, an ordinary kind held by the ratchet (`CX-D1`, `CX-D30` (5)): the decision has no
     such point in its one numbered list (`CX-D50`); a decision with no list has none.
  2. *Where.* Every entry with points: `modifies`, `modified by` (the points of the decision that carries the tag),
     `see`, `Covers:` and `Builds On:`. A reference to a superseded decision is `cites-superseded` and not also this.
  3. *Malformed.* A point after an id that is not a decision, a range, a group that is not numbers and an id named twice
     in `modifies` or `modified by` are `tag-malformed` (in a tag) or `implementation-malformed` (in a field).
  4. *Not here.* That every point of an approved decision is covered by an implementation item.
  5. *Kind and changelog.* The kind goes in `config.py`, and `CHANGELOG.md` names it (`TR-D5`).

- **CX-D59** *(approved; supersedes CX-D45; modifies CX-D41, CX-D58)* **A repeated cover is malformed.**
  A `Covers:` field that names a decision twice is malformed, as every list of references is (`MI-D60` (5), `P-C139`). It
  replaces `CX-D45`, which reported it as `coverage-repeated` so that `consolidate` could leave one behind; `TC-D140` has
  `consolidate` merge it instead.
  1. *The finding.* `implementation-malformed` (`CX-D34`), one finding per field, with the implementation item, the
     repeated decision and the line of the field; the same for `Builds On:`. A decision named once, or in the fields of
     two different implementation items, is not reported, and `Covers: none (<reason>)` is not read as an id. This adds
     the two fields to the list of `CX-D58` (3), which names `modifies` and `modified by`.
  2. *The fix* in the message says to name the decision once in the field and to join the points of the entries
     (`` `CX-D20` (2), `CX-D20` (3) `` becomes `` `CX-D20` (2, 3) ``), and to reread the `Done when` and `Deliverables` of
     the implementation item, which may describe the old split.
  3. *`coverage-repeated`.* It keeps the one case of `CX-D41` (2), a decision that heads more than one row of a Coverage
     table, and no longer reads a `Covers:` field. The kind stays and `config.py` changes nothing.
  4. *Existing fields.* In the survey of 2027-01-01 none of the 323 `Covers:` lines of this repository repeats an id, and
     of about 1,000 lines in the five projects that use dq-design one does (`healthly`,
     `design/trust/signing/implementation.md` line 304). A project with such a field names the decision once
     or baselines the finding.
  5. *`CHANGELOG.md`.* It says that a repeated id in `Covers:` is now `implementation-malformed`, that `coverage-repeated`
     no longer reports it, and that `consolidate` merges it (`TR-D5`).

- **CX-D60** *(approved; modifies CX-D31; settles P-C143 question 4)* **The guard is not tied to a command.**
  The approval guard compares the tag of an approved decision with the rewrite that the tag grammar makes of the tag at
  `HEAD` (`CX-D31` (2)). It does not know which command wrote the edit (`P-C143`).
  1. *No exemption.* The step `tag-spellings` (`TC-D146`) writes that rewrite, so the guard accepts it with no
     exemption and no bypass variable. Any other edit of an approved decision stays `approved-text-changed`.
  2. *The message.* Where the guard's message names `dq-design migrate tags`, it names `dq-design init` (`TC-D147`).

- **CX-D61** *(approved; modifies CX-D38; modified by CX-D62, CX-D63, CX-D64)* **Replaced decisions and their citers.**
  The checks match `replaces`, and a citation of a replaced decision is no finding (`MI-D64`, `P-C144`).
  1. *Matching.* A decision whose tag has `replaces XX-Dn` must be the `replaced; by` successor of `XX-Dn`, and a decision
     named by `replaced; by` must be named in a `replaces` clause of its successor. A mismatch is `replaces-mismatch`.
  2. *Silent.* `cites-superseded`, `covers-superseded` and `source-superseded-ref` report nothing for a replaced id: a
     citation of it, in a tag, a `Covers:` or `Builds On:` of a finished implementation item, a comment or a test, is
     history, as an entry of `archive.md` is (`CX-D40`).
  3. *New work.* An implementation item that is not `done` or `dropped` and covers a replaced decision is
     `covers-replaced`: new work covers a live decision. The new decision needs its own Coverage row as any decision
     does, and a replaced one needs none (`CX-D19`).
  4. *Guard.* The approval guard accepts the tag edit of an approved decision to `replaced; by NEW` when the tag of `NEW`
     names it in `replaces`, as it accepts `superseded; by` (`CX-D26`).
  5. *Kinds and changelog.* `replaces-mismatch` and `covers-replaced` are ordinary kinds held by the ratchet (`CX-D1`),
     in `config.py`, and `CHANGELOG.md` names them (`TR-D5`).

- **CX-D62** *(approved; modifies CX-D35, CX-D36, CX-D61)* **A replaced decision is archivable and guarded as a superseded one.**
  The archive checks and the approval guard treat `replaced` as they treat `superseded` (`MI-D65`, `P-C144`).
  1. *Guard.* In `CX-D35` (1) and `CX-D36`, the move of the body of an approved decision into `archive.md` is allowed
     for a `superseded` or a `replaced` decision, on the same terms: the entry equals the text at `HEAD`, and the stub's
     tag equals the tag at `HEAD` or is the `replaced; by` tag that the same working tree adds.
  2. *Findings.* `decision-unarchived` reports a `replaced` decision whose body is still in `design.md`, and
     `archive-orphan` reports an entry whose stub is neither `superseded` nor `replaced` (`CX-D35` (2), (3)).
  3. *Tag edit.* In `CX-D61` (4) the rule that lets an approved decision become `replaced; by NEW` is `CX-D35` (1), as
     for `superseded; by`, and not `CX-D26`, which is the edit that adds `modifies` or `modified by`.
  4. *Citations.* `CX-D35` (4) holds: a citation of an archived id reads the status from the stub, and `CX-D61` (2)
     makes a citation of a replaced id silent.

- **CX-D63** *(approved; modifies CX-D61)* **A question or change citing a replaced decision is reported.**
  `settled-superseded` and the question and change citation checks in `checks/cross.py` read the status `replaced` as
  they read `superseded` (`CX-D61`, `P-C144`).
  1. *Question.* A question that is `done; by` a decision that is `replaced` is `settled-superseded`: the answer now
     stands in the successor named by `replaced; by`, and the question is corrected by hand to name it.
  2. *Change.* A change that names a replaced decision in `Spawned:` or its text is reported as for a superseded one.
  3. *Unchanged.* `CX-D61` (2) stands: a tag, a `Covers:` or `Builds On:` of a finished implementation item, a comment
     or a test that cites a replaced id is still no finding.

- **CX-D64** *(approved; modifies CX-D61)* **The successor of a replaced decision must be approved.**
  A decision tagged `replaced; by NEW` is reported when `NEW` is not `approved`, as `replaced-unapproved` (`CX-D61`,
  `P-C144`). `replaced-unapproved` is an ordinary kind held by the ratchet (`CX-D1`), in `config.py`, and
  `CHANGELOG.md` names it (`TR-D5`). A `superseded; by` decision keeps the check it has today.

- **CX-D65** *(approved; modifies CX-D19, CX-D28)* **A superseded implementation item is read as a dropped one.**
  A `superseded` implementation item (`MI-D68`) is read as a `dropped` one wherever the tool reads that status, with
  the exceptions below (`P-C138`).
  1. *Same as dropped.* Out of coverage (`CX-D19` (1), (2)): its `Covers:` is not checked, a Coverage row that lists only
     superseded or dropped items needs `no code: <reason>`. Finished for `Blocked By` and dependencies, skipped by
     `ready` and the blocker rankings, and a claim on it is finished (`claim-finished`). `builds-on-retired` reports it
     in `Builds On` (`CX-D28` (2)). `search`, `show` and `list` print it only with `--history`.
  2. *Not the same.* A dropped item gives its reason in `Evidence`; a superseded one names its replacement in
     `Superseded By`. The overview counts them apart.
  3. *Kind.* `item-superseded-by` reports a `superseded` item whose `Superseded By` is missing, is no implementation
     item of this project, or names the item itself, and a `Superseded By` on an item that is not superseded. It is an
     ordinary kind held by the ratchet (`CX-D1`), in `config.py`, and `CHANGELOG.md` names it (`TR-D5`).
  4. *Finding the places.* The implementation item of this decision finds each place that reads `dropped` of an
     implementation item by searching the source for the word, and says for each whether it reads `superseded` the
     same.

## Questions

- **CX-Q1** *(done; by CX-D11)* **Where ready to refine lives.** Is "ready to refine" only a stage in the `ready` query, a `check` finding
  (`item-unrefined`), or both? (`P-C19`).
- **CX-Q2** *(done; by CX-D12)* **How the guard follows moved files.** When following moved design files (`P-C16`), should the approval guard resolve
  `HEAD`'s design folder from `HEAD`'s `dq-design.toml` alone (as `CX-D12` proposes), rely on `git diff HEAD -M` rename
  detection, or combine both so a `git mv` from outside `HEAD`'s configured folder (such as a pre-0.3.0 `docs/` tree
  with no `dq-design.toml`) is also followed?
- **CX-Q3** *(done; by CX-D13)* **Guard when git fails.** When `git` genuinely fails inside a git repository (`.git` exists) during `check --strict`, should
  the approval guard (`CX-D3`) fail closed with a finding/problem (`approval-git-error` including git's `stderr`) rather
  than silently skipping? (`P-C26`).
- **CX-Q4** *(done; by CX-D18)* **Kind for done item covering proposed.** `CX-D17` asks for a new finding kind in `[checks] changes` for a `done` item that depends on or
  covers a `*(proposed)*` decision. The kind `done-covers-proposed` already exists: it is always on (in `OTHER_KINDS`),
  it fires for a `done` item whose `Covers:` names a proposed decision, and a test and `conventions.md` already cover
  it. An item's `Depends on items:` names items only, never decisions (`depends-unknown`), so "depends on" has nothing
  to add. Is `CX-D17` met by the existing `done-covers-proposed` (the item is then dropped or done without code), or
  should that kind move into the `changes` group, or should a second kind be added for another case (for example a
  decision cited in the item's Reading list or Coverage rows)? (`P-C35`).

## Research

- **CX-R1** *(done; findings research/CX-R1-spec-workflow-mcp.md)* **Spec Workflow MCP.** Spec Workflow MCP (`@pimzino/spec-workflow-mcp`) is an MCP server
  that runs a requirements to design to tasks pipeline, with approvals given only from its dashboard. Find out what
  dq-design could learn from it: an approval surface the agent cannot satisfy itself, validation at the gate, and a
  waiting-on-the-user queue in the overview.
- **CX-R2** *(done; findings research/CX-R2-superpowers.md)* **Superpowers.** Superpowers (`obra/superpowers`) is an MIT framework of Markdown skills
  and hooks that gate coding on an approved design, a plan and test-first execution. Find out what dq-design could
  learn from it: checking the approval gate when work starts, binding rules written as the excuses agents make, and a
  ruling line for calls made inside an item.
- **CX-R3** *(done; findings research/CX-R3-adr-tools.md)* **adr-tools.** adr-tools is Nat Pryce's dormant bash CLI for a numbered log of Markdown
  decision records, with supersession, links and an index printed on demand. Find out what dq-design could learn from
  it: a generated decision-lineage page, a `supersede` command that retags the old record, and an example decision
  seeded by `init`.
- **CX-R4** *(done; findings research/CX-R4-adrlint.md)* **adrlint.** adrlint is a Rust linter for MADR records that checks structure, numbering
  gaps and immutability of accepted decisions. Find out what dq-design could learn from it: a committed hash manifest
  for accepted records, one allocator for the next id, and a disciplined `check --fix`.
- **CX-R5** *(done; findings research/CX-R5-adrs.md)* **adrs.** adrs is a Rust rewrite of adr-tools with typed bidirectional links, status
  changes and a `doctor` linter. Find out what dq-design could learn from it: a reciprocal-link finding, severities with
  per-path suppression, and a `settle` command that leaves approval to the user.
- **CX-R6** *(done; findings research/CX-R6-sara.md)* **SARA.** SARA is a Rust CLI that validates requirements-as-code graphs (broken links,
  cycles, orphans) and diffs them across branches. Find out what dq-design could learn from it: `diff <ref>`,
  `check --at <ref>`, and a command that rewrites only one `Summary:` line.
- **CX-R7** *(done; findings research/CX-R7-structurizr.md)* **Structurizr server.** Structurizr server is a commercial tool that keeps architecture decision records with an id, title,
  date and status beside a C4 model in workspace DSL files. Find out what dq-design could learn from it: decisions tied to
  the model elements they affect, and its status and link checks (`P-C20`).
- **CX-R8** *(done; findings research/CX-R8-icepanel.md)* **IcePanel.** IcePanel is a per-seat SaaS that keeps a C4 model and architecture decision records in one tool.
  Find out what dq-design could learn from it: how a decision links to model elements and how it is reviewed (`P-C20`).
- **CX-R9** *(done; findings research/CX-R9-qodo.md)* **Qodo.** Qodo is a commercial repository-aware review tool, priced per seat plus credits. Find out what
  dq-design could learn from it: how it checks a change against the repository's own rules (`P-C20`).
- **CX-R10** *(done; findings research/CX-R10-coderabbit.md)* **CodeRabbit.** CodeRabbit is a commercial review tool, priced per seat plus credits, that reviews a pull request
  against the repository. Find out what dq-design could learn from it: how it is told what to check, and how findings
  are tracked (`P-C20`).
- **CX-R11** *(done; findings research/CX-R11-greptile.md)* **Greptile.** Greptile is a commercial review tool that indexes the whole codebase as a graph before it reviews
  a change. Find out what dq-design could learn from it: how a graph of the code finds a broken link between a change
  and its context (`P-C20`).
- **CX-R12** *(done; findings research/CX-R12-decision-studio.md)* **Decision Studio.** Decision Studio is a commercial Atlassian Marketplace app that keeps a decision register across a
  Confluence site. Find out what dq-design could learn from it: its status, owner, date and supersedes fields, and its
  status history (`P-C20`).
- **CX-R13** *(todo)* **Decision Log for Confluence.** Decision Log for Confluence is a commercial Atlassian Marketplace app that keeps a decision
  register with status, owner, date and supersedes. Find out what dq-design could learn from it: its status history and
  how a superseded decision is shown (`P-C20`).
- **CX-R14** *(todo)* **SAP LeanIX.** SAP LeanIX is a quote-only enterprise-architecture suite (buyers report about $19,000 to $91,000 a
  year) that keeps architecture decisions beside fact sheets. Find out what dq-design could learn from it: how a
  decision attaches to a fact sheet and what its governance checks (`P-C20`).
- **CX-R15** *(todo)* **Ardoq.** Ardoq is a quote-only enterprise-architecture product for decision governance. Find out what
  dq-design could learn from it: how its decisions are governed and linked, if enough is published to read (`P-C20`).
- **CX-R16** *(todo)* **Sparx Enterprise Architect.** Sparx Enterprise Architect is a perpetual-licence modelling tool that keeps requirements,
  traceability and decisions in a file or database. Find out what dq-design could learn from it: its traceability links
  and what its model validation checks (`P-C20`).
- **CX-R17** *(todo)* **Avolution Abacus.** Avolution Abacus is a quote-only enterprise-architecture suite with decisions as one artifact
  type. Find out what dq-design could learn from it: how a decision is related to the rest of the model, if enough is
  published to read (`P-C20`).
- **CX-R18** *(todo)* **Bizzdesign.** Bizzdesign is a quote-only enterprise-architecture suite with decisions as one artifact type. Find
  out what dq-design could learn from it: how a decision is related to the rest of the model, if enough is published to
  read (`P-C20`).
- **CX-R19** *(todo)* **Software AG ARIS.** Software AG ARIS is a quote-only enterprise-architecture suite with decisions as one artifact
  type. Find out what dq-design could learn from it: how a decision is related to the rest of the model, if enough is
  published to read (`P-C20`).
- **CX-R20** *(todo)* **MEGA HOPEX.** MEGA HOPEX is a quote-only enterprise-architecture suite with decisions as one artifact type. Find
  out what dq-design could learn from it: how a decision is related to the rest of the model, if enough is published to
  read (`P-C20`).
- **CX-R21** *(todo)* **ADOIT.** ADOIT is a quote-only enterprise-architecture suite with decisions as one artifact type. Find out
  what dq-design could learn from it: how a decision is related to the rest of the model, if enough is published to read
  (`P-C20`).
- **CX-R22** *(todo)* **Confluence.** Confluence is a commercial wiki used for decision logs by template and convention, with no checks.
  Find out what dq-design could learn from it: what a decision-log template leaves unchecked, as the case for `check`
  (`P-C20`).
- **CX-R23** *(done; findings research/CX-R23-cortex.md)* **Cortex.** Cortex is a commercial service catalogue (reported median about $75,000 a year) with standards as
  scorecards. Find out what dq-design could learn from it: how a scorecard rule is written and tracked over time,
  against `check --strict` (`P-C20`).
- **CX-R24** *(done; findings research/CX-R24-opslevel.md)* **OpsLevel.** OpsLevel is a commercial service catalogue (reported median about $28,800 a year) with scorecards
  and an MCP server for agents. Find out what dq-design could learn from it: its checks as scorecards and what its MCP
  server gives an agent (`P-C20`).
- **CX-R25** *(todo)* **Roadie.** Roadie is a commercial service catalogue with scorecards. Find out what dq-design could learn from
  it: its scorecards as checks over catalogue entries (`P-C20`).
