# Items and ids

*Depends on:* `MC`.
*Used by:* `CX`, `CS`, `CR`, `OV`, `TC`.

What a design tree is made of: the folder layout, the five kinds of items, their ids and their status words. The
user-facing description is `docs/conventions.md` and `docs/readme-format.md`; this file records why it is so.

## Decisions

- **MI-D1** *(approved)* **The design is a tree of Markdown files.** A design is a tree of Markdown files under one docs folder. The README in that
  folder names the layers and, in each, the subsystems with their folders; a subsystem's folder holds `design.md` and
  optionally `implementation.md`, and files under a `history/` folder are registered but not counted.
- **MI-D2** *(approved)* **The kinds of item.** There are five kinds of item: decision, question, research topic, implementation
  item and change. A subsystem's item has the id `<prefix>-<letter><number>`; ids are numbered in order of creation and
  never renumbered or reused. A retired item gets a status, it is not deleted. A gap in the numbers is a finding and a
  duplicate id a problem.
- **MI-D3** *(approved; modified by MI-D36, MI-D37)* **One status tag per record.** Every decision, question and research topic carries exactly one status tag in
  italics directly after its id. The status words differ per kind, so a word is never ambiguous, and each word plays a
  fixed role that the checks understand (`MC-D3`).
- **MI-D4** *(approved; modified by MI-D68)* **Implementation item heading and Summary.** An implementation item is a heading followed directly by exactly one single-line
  `Summary:` line (id, status, `Blocked By`, description), so that plain `grep` finds the work. Its statuses are todo,
  blocked, in progress, done and dropped.
- **MI-D5** *(approved; modified by MI-D30, MI-D32)* **Fixed section and field names.** The section and field names of the implementation file (`Reading list`, `Coverage`,
  `Known gaps`, `Covers`, `Depends on items`, `Evidence`, `Manual:`, ...) and the README grammar are fixed and
  documented (`docs/conventions.md`, `docs/readme-format.md`), not configurable. Layer letters are one capital.
- **MI-D6** *(approved; modified by TC-D83)* **A change is a request from outside.** A *change* is a request from outside the design that the design must answer: an idea
  someone records or, later, a tracker ticket. It is the reason for questions, decisions, research and implementation
  items; it replaces none of them. The kind is called change and its letter is `C`: not "proposal" (it clashes with the
  decision status proposed), not "issue" or "request" (`I` and `R` are taken). The word and the letter are settings.
- **MI-D7** *(approved)* **Changes are numbered project-wide.** Changes are numbered once for the whole project, with a project prefix
  (`[ids] project_prefix`, default `P`) that no subsystem prefix can match. The scope of a change is a field (the
  project, a layer letter or a subsystem prefix), not part of the id, because a change's scope moves and its id must not.
- **MI-D8** *(superseded; by MI-D15)* **One file per change.** Archived: see archive.md.
- **MI-D9** *(approved; modified by MI-D35)* **Statuses of a change.** The statuses of a change are open, accepted, deferred (optionally deferred until an
  item), done, rejected and folded into another change.
- **MI-D10** *(approved)* **Change links live on the change.** The links between a change and what it led to live on the change (`Spawned:`), so
  no other kind of item needs a new field. A change file is a record: it may name an item that was superseded or closed
  since without a finding.
- **MI-D11** *(approved)* **Default docs folder.** The default docs folder is `design/`, so that a project's `docs/` stays free for
  its documentation. The generated Markdown overview and the baseline live in the docs folder unless `[output]` names
  them.
- **MI-D12** *(approved; modified by OV-D24)* **Files skipped in the docs folder.** The files skipped by default directly in the docs folder are `README.md`,
  `IMPLEMENTATION.md`, `MIGRATION.md` and `STATUS.md`: they belong to the design mechanism (working rules, a map of
  renamed ids, the generated overview), not to any one project.
- **MI-D13** *(approved)* **One-item file naming.** A file that holds exactly one item is named `<id>-<slug>.md` and its first heading is
  `# <id> <title>`. The slug is a lowercase ASCII, hyphen-separated label written when the file is created and never
  renamed: it is a label, not the identity, so a changed title keeps the old slug. The id is the full id
  (`MI-R16-openspec.md`, never `R16-openspec.md`), so the file is still unambiguous when it is copied out of its folder.
  A file that holds many items is named by its subject. A research findings file takes this shape and lives in its
  subsystem's `research/` folder; the change files take it too once `P-C21` is implemented.
- **MI-D14** *(approved; modified by MI-D38)* **Research findings file in the tag.** A research topic whose status is `done` names its findings file in its tag,
  `*(done: research/<file>.md)*`, relative to the folder of the file that holds the topic; a topic that is not done
  names no file. The file must exist in that `research/` folder, its name must start with the topic's id and end in
  `.md`, and its first heading must name the same id (`MI-D13`). A `done` tag with no path, or a path that names no
  file, is `research-file-missing`; a file outside `research/` or whose name or heading disagrees with the id is
  `research-file-name`. Both are on by default: a project with no research findings files sees neither.
- **MI-D15** *(approved; supersedes MI-D8)* **Change file layout.** One file per change, named `<id>-<slug>.md` like every one-item
  file (`MI-D13`), filed under `<changes>/<year>/<id>-<slug>.md`, or under
  `<changes>/<year>/<tracker>/<id>-<slug>.md` when it was imported from a tracker. `<year>` is the `YYYY` of the
  change's `Created:` date and `<tracker>` is the system it came from (`jira`, `github`, ...); a change raised inside
  the project sits directly in the year folder. The path is fixed for the life of the change: closing it does not move
  it, because a change is a record and moving it rewrites history and every link. A change carries
  `- *Created:* YYYY-MM-DD`, the day it was raised or imported, on every change (a local idea has a date too), and
  `- *Source:* <tracker>:<key>` (`jira:APP-1234`) or `none`; the source is present exactly when there is a
  `<tracker>` folder. The id in the name must equal the id in the heading. A `README.md` in the changes folder is not a
  change, and the rest of the shape is unchanged (`MI-D8`, which this replaces): a heading with the id, one Summary
  line with the scope, the fields `Spawned:` and `Outcome:`, then free text. The folders are by year, not by status or
  scope: those move (the scope may, `MI-D7`) and a path must not.
- **MI-D16** *(approved)* **Change layout findings.** Three findings check the layout of `MI-D15`, in the `[checks] changes` group and
  on by default: `change-file-name` (the file is not `<id>-<slug>.md`, with the heading's id and a lowercase ASCII
  hyphen-separated slug), `change-created` (no `Created:` date, a date that is not `YYYY-MM-DD`, or a year folder other
  than the one that date names, including no year folder at all) and `change-source` (`Source:` and the folder
  disagree: a tracker folder with no `Source: <tracker>:...`, a `Source:` naming a tracker with no such folder, a
  tracker that differs from the folder, or more folders than a year and a tracker). A file with no heading id is
  `change-summary` and gets none of these.
- **MI-D17** *(approved; settles MI-Q3, MI-Q4; modified by MI-D37, MI-D47; revised 2026-12-31)* **Readiness is computed.** Readiness is computed from the live parsed model (`MI-D3`,
  `MI-D4`, `MC-D3`), never stored as a status word. An implementation item is ready when its status is `todo` or
  `in progress` and every `Blocked By` entry is finished (an implementation item `done` or `dropped`, a question `settled by`,
  `folded into` or `dropped`, a research topic `done`, or a decision `approved` or `superseded by`). An unknown id or
  bare subsystem prefix blocks (fail-closed) and is reported as such; a finished id in `Blocked By` does not block
  readiness and is reported as stale while `check --strict` remains the authority via `blocked-by-finished`.
  `Depends on items` is not read for readiness (only for ordering). `todo` research topics are included in the ready
  list as work, while open questions and proposed decisions belong in the `waiting` queue. Ready `todo` implementation items are split
  into two stages using existing fields (`MI-D5`), in the query only (`CX-D11`): `ready to refine` (blockers clear, but
  design preconditions are unmet: no `Covers:` line or a covered decision still `*(proposed)*`) and `ready to start`
  (both blockers and design preconditions met; `--next` picks only from `ready to start`).
- **MI-D18** *(approved; modified by MI-D32, MI-D37, MI-D24, MI-D56, MI-D57; revised 2026-12-31)* **Ready ordering and filtering.** Ready-work ordering, filtering, waiting queue, change progress and checkout context
  are derived from the existing model with no new item fields (`MI-D5`):
  - **Dependency waves** from `Depends on items` (wave 0 is ready now, wave 1 becomes ready when wave 0 finishes, and so
    on), extending subsystem build order (`OV-D1`) to implementation item level.
  - **Score within a wave** from transitive unblock count and longest blocking chain (using the dependency graph and
    blocker rankings of `OV-D13`), with no priority, effort or assignee fields.
  - **Filters, tracks and subtree scoping** by layer, subsystem, kind (`item` or `research`), status, change scope,
    subsystem grouping (`--tracks`), and a target id (implementation item, decision or change; for a change, computing `Spawned:`
    progress such as `done/total` and the next ready id, `MI-D10`).
  - **Waiting-on-a-person queue (`waiting`)**: `*(proposed)*` decisions (`approve`), `*(open)*` and
    `*(open proposed by ...)*` questions (`answer`), deferred items whose `deferred until` target is finished
    (`decide`), `in progress` implementation items covering a proposed decision or unchanged in git for N days (`review`), and
    `accepted` changes whose `Spawned:` items are all finished without an `Outcome:` (`close`).
  - **Checkout context and deltas**: `--worktrees` names the current worktree and branch and marks implementation items `in progress`
    on sibling local worktrees without merging state (`MI-D1`), and `--since <ref|date>` reports readiness and status
    changes since that git ref or date.

- **MI-D19** *(approved; modified by MI-D40; revised 2026-12-31)* **Questions to settle section.** Extends `MI-D15`: every change file has a `## Questions to settle when accepted`
  section, whatever its status; a change with no questions says `None.` there. The questions are a plain numbered list,
  not separate `-Q` design record items, because a change can come from an outside source. A question may start with a
  `*(settled by <id>)*` tag (after the list number) naming one or several decisions, items or questions that answer it
  (`P-C29`).

- **MI-D20** *(approved; settles P-C14 questions 1 and 4; modified by MI-D32, MI-D38)* **Ids of other projects.** An id of another project is written
  `<project>-<id>`, such as `healthly-PS-D21` or `healthly-PS-D27`: `<project>` is a name listed in `[projects]`
  (`MC-D7`) and the id keeps its own grammar (layer, subsystem, kind letter, number). (1) The form is read wherever ids
  are read: the design docs, the manual pages, source comments and test names. It is never counted, covered or
  resolved against this project's own tree. (2) It is not allowed where an id of this project must stand, which are
  `Spawned:`, `Blocked By`, `Covers:`, `Depends on items` and a `settled by` tag: a finding is reported there. The tool
  cannot know when another project's item is finished, so an item waiting on it would stay blocked for ever.
  (3) A bare id with a prefix that is no subsystem of this project is not this form: `CX-D20` says what is reported.
- **MI-D21** *(approved; settles P-C40 question 6; modified by TC-D83)* **The goal kind.** Extends `MI-D2` with a sixth kind of item, the
  *goal*: an outcome to finish, such as a minimum viable product; an open-ended theme is not a goal. The rules of
  `MI-D2` for ids, retirement and gaps apply to it. Goals are numbered once for the whole project, like changes
  (`MI-D7`), as `P-G1`: a goal cuts across subsystems, and what it touches moves while its id must not. Several goals
  may be active at once. The kind's word (`goal`) and its letter (`G`) are settings, as for a change (`MI-D6`).
- **MI-D22** *(approved; settles P-C40 questions 2, 3, 4 and 5)* **Goal file layout.** One file per goal (`MI-D13`),
  `goals/<id>-<slug>.md` in the docs folder, in a flat folder. It has a heading with the id, a `Summary:` line, the
  fields `Created:`, `Needs:` (the goal's end points), `Excludes:`, `Done when:` and `Outcome:`, then free text. It
  has no scope and no questions section. `Needs:` may name another goal, which pulls in everything that goal needs;
  a cycle between goals is reported. The statuses are planned, active, done and dropped; as for implementation items,
  the overview's column for dropped is headed "cancelled" (`OV-D7`). Only a person marks a goal `done`: the tool
  reports that nothing is left, and whether `Done when:` is met is a person's judgement.
- **MI-D23** *(approved; settles P-C40 questions 1 and 8; modified by MI-D32; revised 2026-12-31)* **Goals name only end points.** A goal names only its end points, and what it
  needs is computed. An implementation item pulls in its `Depends on items`, its `Blocked By` and the decisions it covers; a
  decision pulls in the implementation items that cover it; a question or research topic pulls in only what answers it, not what it
  blocks; a change pulls in what it spawned; a goal pulls in what it needs. No other kind gets a new field
  (`MI-D10`). `Excludes:` lists ids left out of the goal. An excluded id reached as a choice (one of the items a
  change spawned, or one of the implementation items covering a decision) is left out silently. An excluded id reached as a hard
  dependency (`Blocked By`, `Depends on items`, `Covers:`) is a finding that shows the chain of links, because the
  goal cannot be met without it.
- **MI-D24** *(approved; settles P-C40 question 7; modifies MI-D18)* **Active goals order ready work.** Active goals affect the order of
  `ready`: within a dependency wave, work needed by more active goals comes first and work no active goal needs comes
  last.
- **MI-D25** *(approved; modified by MI-D37)* **Goal details.** Details of goals that `MI-D21` to `MI-D24` leave open. (1) The line is
  `Summary: P-G1 Status: <status> Desc: <outcome>`; `Needs:` and `Excludes:` are comma-separated ids, like
  `Spawned:`; the folder is a setting, `[goals] folder`, as `[changes] folder` is. (2) An id named or reached is
  itself a member. A settled question pulls in the decisions that settle it, a folded one the question it was folded
  into, and a superseded decision its successor. (3) Progress is finished members out of all members, finished as
  for readiness (`MI-D17`); a change is finished when `done` or `rejected`, a goal when `done` or `dropped`. (4) The
  goals index is `goals.md` in the docs folder; the overview's goals section lists the planned and active goals.
  (5) The goal findings are a `[checks] goals` group, on by default, an exception to `TR-D5` as `CX-D6` is: they can
  only fire on goal files, which no project has yet.

- **MI-D26** *(approved; modified by MI-D37)* **Goal cases from MI-I11.** Cases found while building `MI-I11`. (1) A project whose change letter is already `G`
  and that sets no goal letter gets `O` for goals, so it keeps working; setting both letters the same is an error.
  (2) A folded change pulls in the change it was folded into, as a folded question does (`MI-D25`). (3) A goal that
  another goal needs applies its own `Excludes:` to what it needs, along with the outer goal's. (4) An excluded id
  reached as a hard dependency stays a member of the goal, so progress does not count it as gone.

- **MI-D27** *(approved)* **Goal fields take this project's ids.** Extends `MI-D20` (2): a goal's `Needs:` and `Excludes:` are fields where an
  id of this project must stand, so another project's id there is reported too.
- **MI-D28** *(approved; settles P-C43 question 1; revised 2026-12-31)* **When a decision pulls in its implementation items.** A decision pulls in the implementation items that cover it only when a
  goal's `Needs:`, a change or a question named there leads to it. A decision reached from an implementation item's `Covers:` or
  `Blocked By`, even through a question or a superseding decision, pulls in no other implementation items: a real dependency between
  implementation items is what `Depends on items` and `Blocked By` record. It replaces the part of `MI-D23` that has every decision
  pull in the implementation items that cover it.
- **MI-D29** *(approved; settles P-C43 question 3)* **A done goal counts as one member.** A goal that needs a goal already `done` counts it as one
  finished member and does not follow its links, so work written since it was closed does not reopen it through the
  outer goal. It replaces, for a done goal only, the part of `MI-D23` that has a goal pull in what it needs.
- **MI-D30** *(approved; settles P-C65; modifies MI-D5; revised 2026-12-31)* **Reading list removed.** `Reading list` is no longer a section of `implementation.md`: the
  tool does not read it, and an implementer starts from the subsystem's `Seams` and the decisions that the next implementation item
  names in `Covers:`. A list of the decisions to read had to name every decision the implementation items cover, so it only repeated
  the Coverage table. It replaces `Reading list` in the section names that `MI-D5` fixes. The ids a list named are not
  moved anywhere.
- **MI-D31** *(approved; settles P-C66 question 4; modified by MI-D38 and MI-D60)* **Modifies and modified by clauses.** A decision's status tag may carry `modifies XX-Dn`
  (`*(approved 2026-12-15; modifies MI-D5)*`), and a decision that another one modifies carries `modified by XX-Dn`
  (`*(approved 2026-12-06; modified by MI-D30)*`), each with several ids separated by commas. A decision that says in its
  text that it replaces, extends or changes part of an approved decision names that decision in `modifies`; the tag
  `modified by` on the base is how a reader of the base finds it. Both stay on a decision whose status word is unchanged,
  so its role in Coverage, rollups and the ready query is unchanged (`MC-D3`); `superseded by` still replaces a
  decision as a whole. The words `modifies` and `modified by` are fixed, like `revised` and `settles`, and are not
  configurable.
- **MI-D32** *(approved; settles P-C71 questions 1 and 2; modifies MI-D5, MI-D18, MI-D20, MI-D23)* **Implementation Item Dependencies field.** The field `Depends on items` of an implementation item is
  renamed `Implementation Item Dependencies`, so that its name says what it takes. Its rules do not change: it keeps only
  the ids of implementation items, which must exist and may not form a circle, an unfinished one must also be in
  `Blocked By`, it is read for ordering and for what a goal needs and not for readiness (`MI-D18`, `MI-D23`). An id of
  another kind is not accepted there; the other kinds go in a field of their own (`P-C72`). The decision replaces the
  one name `Depends on items` in `MI-D5`, `MI-D18`, `MI-D20` and `MI-D23`, which stand otherwise.
- **MI-D33** *(approved; settles P-C71 question 3; modified by MI-D58)* **Item is the generic word.** "Item" stays the generic word for every kind: decision, question,
  research topic, implementation item, change and goal (`MI-D2`, `MI-D21`). Where a sentence means only implementation
  items it says "implementation item", and where it means a kind it names the kind (decision, research topic and so on).
  A list of kinds ends with "design, research and implementation items" where that reads naturally. The design
  documents, the guide, the bundled references, `docs/`, the help texts and the messages of the checks follow this.
  `Spawned:` keeps its name, because it takes the ids of every kind. An approved decision whose wording is unclear is
  not edited: this decision is what a reader applies to it.
- **MI-D34** *(approved; settles P-C72 questions 1, 2 and 4; modified by MI-D60; revised 2026-12-31)* **Builds On field.** An implementation item may carry the field `Builds On`: the
  ids, of any kind (decision, question, research topic, implementation item, change, goal), that the implementation item rests on
  without covering them (`Covers:`) or waiting for them (`Blocked By`). (1) It is a permanent record, like
  `Implementation Item Dependencies` (`MI-D32`): it is not edited when what it names finishes, and it is never read
  for readiness or ordering, so an unfinished id there blocks nothing; `Blocked By` stays the only field that
  blocks. (2) Extends `MI-D23`: an implementation item pulls in its `Builds On` ids too, as a link that is not a hard dependency, so
  an excluded id reached this way is left out silently. (3) An id of another project (`MI-D20`) may stand there: it
  is checked as `CX-D20` says and never blocks, so the rule that keeps it out of the other link fields does not
  apply. The field name is fixed, like the other field names (`MI-D5`).
- **MI-D35** *(approved; settles P-C83 question 1; modifies MI-D9; modified by MI-D37, MI-D38, MI-D56)* **Blocked by clause.** A decision, a question, a research topic or a
  change can wait on other items. (1) *The tag.* `*(blocked by XX-In, XX-Rn)*` replaces the first state of each kind: `proposed` for a
  decision, `open` for a question or a change, `todo` for a research topic (a change is written `Status: blocked by
  XX-In`). The ids are a comma-separated list, of any kind
  (decision, question, research topic, implementation item, change). The status word `blocked by` is one more fixed word
  in the tables of `config.py` (`TC-D81`), with no setting and no translation. A decision that is `approved`,
  `deferred` or `superseded`, a question that is `settled`, `folded`, `dropped` or `open proposed by`, and a research
  topic that is `done` or `deferred`, and a change that is `accepted`, `done`, `rejected`, `folded into` or `deferred`,
  cannot be blocked. (2) *It replaces `deferred until`.* `blocked by` takes over
  what `deferred until XX-Dn` did for a decision, a question, a research topic or a change, and `deferred until` is no
  longer accepted for those four kinds: the tool reports it and says to write `blocked by`. A plain `*(deferred)*` stays valid
  and keeps its meaning (chosen to leave alone, in the "later" column, outside the active counts). `MI-D9` is modified so that
  a change's "deferred until an item" is now `blocked by`. (3) *Clearing.* A blocker is
  finished by the test `ready` already uses (`_is_id_finished` in `model/ready.py`). When every blocker is finished,
  whoever finished the last one changes the tag back to `proposed`, `open` or `todo` (a change: `open`), as for an implementation item's
  `Blocked By`; until then the item is ready and the stale tag is reported (`CX-D29`). (4) *Ready.* A blocked decision is
  not listed under the proposed decisions to approve, a blocked question not under the open questions to answer, a
  blocked research topic is not ready, and a blocked change is not offered as an open change to pick. `--blocked` lists them with each blocker's kind and live state, `--next` and
  `--order` follow the blockers, and `show` prints `blocked by ...` as it does for an implementation item. (5) *Role.*
  The role is `blocked`; there is one counter per kind (`d_blocked`, `q_blocked`, `r_blocked`, `c_blocked`, `OV-D49`).

- **MI-D36** *(approved; modifies MI-D3; modified by MI-D62; revised 2026-12-31)* **One shape for the first line.** The first line of a decision, a question and a research topic has one shape,
  and a line that breaks it is reported and not skipped (`P-C86`). (1) *The shape.* `- **<id>** *(<tag>)* <text>`: a
  dash and one space, the id in bold, exactly one space, the tag in italics inside parentheses, exactly one space, and a
  text that is not empty. The id is a prefix of two or three capitals, a hyphen, the kind letter `D`, `Q` or `R` and a
  number with no leading zero. A line that breaks the shape is not read as a design record item, and `CX-D30` reports it. (2) *The
  tag.* `*(<status>[; <clause>]*)*`: exactly one status word, which comes first, then zero or more clauses, each
  separated from what comes before by `; ` (a semicolon and one space). Nothing else stands between the parentheses.
  Nothing tag-like follows the tag either: if a `(` or a `*(` comes directly after the tag, with no whitespace or any
  amount of it, the line is rejected as a second tag (`*(todo)* *(dropped)* text`). Once the text starts with anything
  else, the rest of the line is only text, parentheses included. (3) *A status word is bare.* It is followed by `)` or `;`, never by a
  space or a hyphen, so `open-ish` and the old `settled by XX-Dn` are not words of the tag. Whatever a word must name
  is a clause (`MI-D38`). (4) *One pattern.* The line is read by one pattern whose named groups are `indent`, `id`,
  `prefix`, `kind`, `num`, `status`, `clauses` and `text`, and the `clauses` group is matched in full by a second
  pattern for the clauses (`MI-D38`). The status words (`MI-D37`) and the clause words are the only places the grammar
  lives. The pattern does not know the kind of the word, which clause may follow which word, or whether an id exists;
  the checks keep those (`CX-D30`). (5) The tag stays directly after the id and every word stays fixed (`MI-D3`,
  `TC-D81`); what changes is that a word may belong to two kinds (`MI-D37`).
- **MI-D37** *(approved; modifies MI-D3, MI-D17, MI-D18, MI-D25, MI-D26, MI-D35; modified by MI-D56, MI-D65; revised 2026-12-31)* **Status words of the tag.** The status words of the tag are
  these, and each is a bare word (`MI-D36`). (1) *Decision:* `proposed`, `approved`, `superseded`, `deferred`,
  `blocked`. *Question:* `todo`, `done`, `dropped`, `superseded`, `deferred`, `blocked`. *Research topic:* `todo`,
  `done`, `deferred`, `blocked`. A decision keeps `proposed`, not `todo`: it says the decision is written and waits for
  the user to approve it. (2) *Spelling.* On a question `open` becomes `todo`, `settled by` becomes `done`,
  `open proposed by` becomes `todo` with the clause `proposed by`, and `superseded by` becomes `superseded`; on a
  decision `superseded by` becomes `superseded`. `folded into` on a question is removed: it is the same relation as
  `superseded` on a decision (the design record item is replaced by another of its own kind and stays so that older text resolves),
  so a replaced question is `superseded; by <question id>`. `deferred until` is removed with its clause, since
  `MI-D35` (2) no longer accepts it on these kinds: `deferred` is bare on every kind, and a wait on an item is
  `blocked; by <ids>`. The word `blocked` of `MI-D35` joins the table, with the clause `by` required (`MI-D38`) and
  written `*(blocked; by XX-In, XX-Rn)*`. (3) *Two kinds share a word.* `todo` and `done` are words of a question and of
  a research topic; what each requires follows the kind (`MI-D38`). A word is unambiguous once the kind of the design record item is
  known, which `MI-D3` already relied on. (4) *A pair of the same kind.* A decision is `superseded; by` a decision and
  a question `superseded; by` a question; a mixed pair is `tag-malformed` (`CX-D30`). (5) *What the words mean is
  unchanged.* Finished is as `MI-D17` says with the new spellings (a question `done`, `superseded` or `dropped`; a
  decision `approved` or `superseded`), the waiting queue of `MI-D18` lists `todo` questions with or without
  `proposed by`, and a superseded question pulls in the question that replaced it as a folded one did (`MI-D25`,
  `MI-D26`). The words stay fixed constants in `config.py` (`TC-D81`), with no setting and no translation.
- **MI-D38** *(approved; modifies MI-D14, MI-D20, MI-D31, MI-D35; modified by MI-D41, MI-D56, MI-D60, MI-D65 and MI-D67; settles P-C86 questions 2, 3 and 10; revised 2026-12-31)* **Closed detail of words and clauses.** Each word and
  each clause has its own closed detail, and the second pattern of `MI-D36` checks it. (1) *Clauses of a status
  word.* `by` after `done` on a question (` <ids>`: decisions or research topics), after `superseded` (one id of the
  design record item's own kind: a decision for a decision, a question for a question) and after `blocked` (` <ids>` of any kind);
  `proposed by` after `todo` on a question, optional (` <decision ids>`); `findings` after `done` on a research topic
  (` research/<file>.md`, the path that `done: research/<file>.md` held). A word that requires a clause carries
  exactly one of it, and no other word takes it (`*(done; by XX-Dn)*` on a question, `*(done; findings
  research/XX-Rn-slug.md)*` on a research topic). A word without its required clause, or a clause after another word,
  is `tag-malformed`. The path of `findings` is resolved and its file checked as the path after `done:` was
  (`MI-D14`). The name `findings` is the user's choice. `<ids>` is one or more ids separated by `, ` or ` and `. (2)
  *Clauses that describe the design record item.* These do not depend on the status word (`*(proposed; settles XX-Qn)*` and
  `*(approved; settles XX-Qn)*` are both well formed), but on the kind of the design record item: `settles` (decision only: `
  <question id>`, ` P-Cnn`, or ` P-Cnn question[s] <numbers>` where numbers are `1, 4 and 7` or `2 to 5`),
  `modifies` (decision only, ` <decision ids>`), `modified by` (decision only, after `approved` only, ` <decision
  ids>`), `supersedes` (decision only, ` <decision id>`), `revised` (decision only, after `approved` only, `
  YYYY-MM-DD`) and `see` (decision, question and research topic, ` <ids>` of any kind). A question and a research topic
  take no clause that describes the design record item except `see`. A clause on a kind that is not listed is `tag-malformed`. (3)
  *Once, in any order.* A clause appears at most once in a tag, with several ids in one clause, and the clauses may
  stand in any order. (4) *`extends` and `adds to` are `modifies`.* No check reads `extends` or `adds to`, and the guide
  already says that `modifies` covers a decision that replaces, extends or amends part of an approved one
  (`MI-D31`); a relation that changes nothing in the older decision is `see`. The two clauses are removed. The
  migration (`TC-D89`) turns every one into `modifies`, with no downgrade to `see`, and so gives each older decision a
  `modified by`. (5) *Ids of the right kind.* The ids a clause names must be of the kind its table gives; whether the
  id exists is checked as today (`CX-D30`). It modifies `MI-D14` where the findings path moves from the status word to
  the `findings` clause, `MI-D20` where the tag that may not hold another project's id is `done; by`, and `MI-D31`
  where its words `modifies` and `modified by` are clauses of this grammar. `MI-D35`'s `blocked by` is spelled
  `blocked; by`.
- **MI-D39** *(approved)* **Approved carries no date.** `approved` carries no date. Nothing but the approval guard read it, git holds the date and
  the author of the commit that approved, and an agent that writes "today" cannot be checked. The tag is `*(approved)*`
  or `*(approved; <clauses>)*` (`MI-D36`). `revised <date>` stays dated, since the date of a revision is the only
  record of it in the file (`MI-D38`). The checks that read the date and the guard that accepts its removal are
  `CX-D31`.
- **MI-D40** *(approved; modifies MI-D19)* **Answered question of a change.** A numbered question of a change's `## Questions to settle when accepted`
  section that has been answered starts with `*(done; by <id>)*` after the list number, where `MI-D19` had
  `*(settled by <id>)*`. The ids are as `MI-D19` allows (decisions, items or questions, several separated by `, ` or
  ` and `), and the tag is read in the status word's spelling, so one vocabulary holds in every file. The line shape of
  `MI-D36` does not apply to these lines: they are numbered list items, not bullets that define an id. The migration
  rewrites the tags (`TC-D89`).
- **MI-D41** *(approved; modifies MI-D38)* **Settles clause forms.** The detail of the clause `settles` takes the forms that the approved tags of
  this repository already use, which `MI-D38` (2) does not list (found building `MI-I20`: `MI-D17` and `TC-D10` say
  `settles MI-Q3, MI-Q4` and `settles TC-Q1, TC-Q2`, and `TC-D29` says `settles P-C34 questions 1 to 4 and 7`). (1)
  *Question ids.* `settles` names one or more question ids, separated by `, ` or ` and `, like the other lists of
  ids (`MI-D38` (1)). (2) *Numbers.* After `P-Cnn question[s]` the numbers are a list of single numbers, separated by
  `, ` or ` and `: `1, 4 and 7` is well formed. There are no ranges: the `2 to 5` form of `MI-D38` (2) is removed, so
  `1 to 4 and 7` is `tag-malformed` and is written `1, 2, 3, 4 and 7`. (3) *One of the two.* A `settles` names
  question ids or a change (`P-Cnn`, with or without numbers), not both. (4) Nothing else of `MI-D38` changes: the
  clause is for a decision only and appears once. (5) *This repository.* The tags of `MI-D17` and `TC-D10` already fit
  (1) and need no edit. The tag of `TC-D29` is edited by hand to `settles P-C34 questions 1, 2, 3, 4 and 7`, a tag-only
  edit of an approved decision that the user approves when committing it, like the three of `TC-D89` (7).
- **MI-D42** *(approved; modifies CX-D31, TC-D89)* **Settles ranges kept.** It modifies `TC-D89` (2) and `CX-D31` (2). `MI-D41` (2) removes the ranges of `settles`, but 14 approved decisions of this repository
  carry one (found finishing `MI-I20`: `TC-D31`, `TC-D32`, `TC-D33`, `TC-D50`, `TC-D77`, `TC-D78`, `TC-D79`, `TC-D80`,
  `TC-D81`, `TC-D84`, `TC-D85`, `OV-D47`, `MI-D22` and `CX-D26`, such as `settles P-C77 questions 1 to 5`), and neither
  the migration nor the legacy mode of `TC-D91` rewrites them, so a tree with those tags would not check clean. (1)
  *The rewrite.* The migration of `TC-D89` (2) and the legacy mode (`TC-D91`) rewrite `<n> to <m>` inside the numbers
  of a `settles` clause into the single numbers it stands for: `questions 1 to 5` becomes `questions 1, 2, 3, 4 and
  5`, and `1 to 4 and 7` becomes `1, 2, 3, 4 and 7`. (2) *The guard.* The tag edits that `CX-D31` (2) accepts include
  this one, with the text after the tag unchanged and no bypass variable. (3) *The one by hand.* `TC-D29` (edited by
  hand under `MI-D41` (5)) is the same edit and stays as it is.
- **MI-D43** *(approved; modified by MI-D56)* **Closed change and goal grammar.** The Summary line, the fields and the heading of a change and a goal are closed, as the first
  line of a decision, question and research topic is (`MI-D36`, `MI-D38`), and one pure grammar module reads them (it
  imports nothing of the model, so `migrate tags` and the checks can use it). It returns the line read, a malformed
  line with every reason (each naming the rule and the fix), or nothing. (1) *The line.* A change is `Summary: <id>
  Status: <word>[; <clause>]* Scope: <scope> Desc: <text>` and a goal is `Summary: <id> Status: <word> Desc: <text>`:
  one space between the parts, in this order only, a non-empty `Desc:`, a scope of `project`, a layer letter or a
  subsystem prefix and never empty, and a status word followed by `;` or the next part, never by `-` or by a space and
  text. (2) *The words of a change* are `open`, `accepted`, `deferred`, `done`, `rejected`, `blocked` and `superseded`.
  `blocked` needs the clause `by <ids>` (ids of any kind), `superseded` needs `by <change id>` (exactly one change), and
  no other word takes a clause (`deferred` is bare). `Status: deferred until <ids>`, `Status: blocked by <ids>` (no
  `;`) and `Status: folded into <id>` are old spellings and are rejected with the new one named. A goal's words are
  `planned`, `active`, `done` and `dropped`, bare, and a goal is never `blocked` (its `Needs:` says what it waits on).
  (3) *The fields.* A field line is `- *Name:* text`, with one space after the colon, once per file. The names of a
  change are `Created`, `Source`, `Spawned` and `Outcome`; the names of a goal are `Created`, `Needs`, `Excludes`, `Done
  when` and `Outcome`. A bullet that looks like a field and does not match, a name outside the list, and a name written
  twice are findings. `Spawned`, `Needs` and `Excludes` hold ids only, plain or in backticks, separated by `, ` or ` and
  `, or are empty; a range or prose is a finding, and the reading of ids out of prose goes. `Created` is a date. `Source`
  is `<tracker>:<key>` or `none`, and may also be absent. `Desc`, `Done when`, `Outcome` and the body are free. (4)
  *Outcome.* It is required on a `done`, `rejected` or `superseded` change and on a `done` or `dropped` goal, and a
  `planned` or `active` file may leave it empty. (5) *The heading* is `# <id> <title>`, one space each side of the id and
  a non-empty title. (6) *A line that tries to be a Summary line.* A line that starts `Summary:` anywhere in the file
  and is not read, a heading not directly followed by one, and a Summary line in another case are reported instead of
  the file being called unreadable. (7) *The migration.* `migrate tags` rewrites `Status: deferred until <ids>` and
  `Status: blocked by <ids>` to `Status: blocked; by <ids>`, `Status: folded into <id>` to `Status: superseded; by
  <id>`, and the spacing to one space, and lists every other rejected line with file, line and reason for a person. It
  is a dry run unless `--write` is given, is idempotent, and refuses to write over uncommitted changes to the files it
  would touch. (8) *Not in this decision.* The text of `Desc:`, `Done when`, `Outcome` and the body, and the checks of
  the file name, the year folder, the source folder and what `Spawned` and `Outcome` must hold. (9) *To follow.* The
  finding kinds `change-malformed` and `goal-malformed` (in the ratchet; `change-deferred-finished` and `change-folded`
  go in favour of the `superseded` rules) are a decision of `CX-`, and the `superseded` column of the overview, as for
  questions, is one of `OV-`; both are written once this decision is approved.
- **MI-D44** *(approved; settles P-C93 questions 1, 2, 3, 4 and 5; modified by MI-D47, TC-D137, MI-D60, MI-D61 and MI-D68; revised 2026-12-31)* **Closed implementation item grammar.** The heading, the Summary line and the fields of an implementation
  item are closed, as those of a change and a goal are (`MI-D43`), and one pure grammar module reads them (it imports
  nothing of the model, so `migrate tags` and the checks can use it). It returns the line read, a malformed line with
  every reason (each naming the rule and the fix), or nothing. (1) *The line.* `Summary: <id> Status: <word> Blocked By:
  <ids> Desc: <text>`: one space between the parts, in this order only, and a non-empty `Desc:`. The words are `todo`,
  `blocked`, `in progress`, `done` and `dropped` (`TC-D81`), bare, so `in progress` is the one word with a space and
  `blocked-ish` or `done by bob` are not words. `Blocked By` keeps its column and does not take the clause form of the
  other kinds, because `ready`, `show` and the blocker checks read it and every implementation item would change; the spelling that
  differs from `MI-D38` and `MI-D43` is deliberate. It is an ids list (`, ` or ` and `, plain or in backticks, or bare
  subsystem prefixes), empty unless the status is `blocked` and then not empty. (2) *The heading* is `### <id> <title>`,
  one space each side of the id and a non-empty title. (3) *The fields.* A field line is `- *Name:* text`, once per implementation item.
  The names are `Covers`, `Deliverables`, `Done when`, `Implementation Item Dependencies`, `Builds On`, `Evidence`,
  `Known gaps` and `Manual`; a name outside the list (healthly's `Dropped` and `Seam change`) is a finding, and there is
  no setting to add one. A bullet that looks like a field and does not match, and a name written twice, are findings.
  `Implementation Item Dependencies` and `Builds On` hold ids only (implementation items, and ids of any kind), or are
  empty. `Covers` holds decision ids, each optionally followed by one balanced parenthetical of free text and nothing
  else. `Done when`, `Deliverables` and `Known gaps` keep their free text and nested bullets, and the paths of
  `Deliverables` and `Evidence` are checked as now. (4) *A line that tries to be a Summary line.* A line that starts
  `Summary:` in any case and is not read, a Summary line outside the implementation item it names, a second one, and a heading not
  directly followed by one are reported with the rule, instead of the implementation item being called unreadable. (5) *The migration.*
  `migrate tags` removes a trailing period of an ids list, rewrites `nothing` and `none` to an empty list, and sets the
  spacing of a Summary line to one space, and lists every other rejected line with file, line and reason for a person.
  It is a dry run unless `--write` is given, is idempotent, and refuses to write over uncommitted changes to the files it
  would touch. (6) *Not in this decision.* The text of `Desc:`, `Done when`, `Deliverables` and `Known gaps`, the
  `Coverage` table and the `*Status:*` line of the file header, the `[tracked: …]` markers, and which decisions an implementation item
  may cover. (7) *To follow.* The finding kind (`item-malformed`, in the ratchet, with the overlapping `item-summary`
  kept or folded in) is a decision of `CX-`, written once this decision is approved, and a change of a finding kind goes
  in `CHANGELOG.md` (`TR-D5`).
- **MI-D45** *(approved; settles P-C101 question 1; modified by TC-D137)* **Unreadable Summary has no status.** An implementation item whose Summary line is unreadable has no
  status, and `ready` does not default it to `todo`: it is left out of every list (ready, blocked and waiting, and
  `--next`) and counted nowhere, as `CX-D34` (4) says. Its heading stays registered, and `check` reports it as
  `item-malformed`, which is how the author is told. No stage of its own is added to `ready`.
- **MI-D46** *(approved; settles P-C102 question 1; revised 2026-12-31)* **Stale blockers kept.** `ready` keeps `stale_blockers` for implementation items, in the code
  and in the JSON. Since `MI-D44` a `todo` implementation item takes no `Blocked By`, but a `blocked` implementation item can still name finished
  blockers: with some of them unfinished the finished ones are listed as stale, and with all of them finished `ready`
  says `status blocked with finished blockers` from that list, and `check` reports `blocked-by-finished`. The field
  stays the same for every kind, and nothing is removed.
- **MI-D47** *(approved; modifies MI-D44, MI-D17; settles P-C103 question 1; revised 2026-12-31)* **Implementation item that covers no decision.** An implementation item may cover no
  decision on purpose and still be startable. (1) *The form.* The `Covers:` line reads `none (<reason>)`: the word
  `none`, one space, and one balanced, non-empty parenthetical that says why (`- *Covers:* none (a cleanup of the
  output layout)`), with nothing before or after it. It is the only entry of the list and is never mixed with ids. This
  adds one form to `MI-D44` (3), where `Covers` holds decision ids, each with an optional parenthetical, or is empty;
  a bare `none` or `nothing` stays rejected, and so does `none` with an empty parenthetical. (2) *Readiness.* In
  `ready` (`MI-D17`) an implementation item whose `Covers:` is `none (<reason>)` has no design precondition left, so it is `ready to
  start` when its blockers are clear; an empty `Covers:` or no `Covers:` line is still `no Covers: line`, and so is a
  bare `none`. `show` and the ready output print the `none (<reason>)` text. (3) *Checks.* Nothing else changes: an implementation item
  that covers no decision has no row in the Coverage table, and `coverage-missing` and `coverage-mismatch` are not
  raised for it. (4) *The migration.* `migrate tags` (`MI-D44` (5)) no longer rewrites a bare `none` or `nothing` in
  `Covers` to an empty list, because the reason is for a person to write: it lists the line, as for any other rejected
  line. It still rewrites them in `Implementation Item Dependencies` and `Builds On`, and in a `Blocked By` list.
  (5) *Text.* `conventions.md`, `model-files.md` and the guide name the form, and `CHANGELOG.md` has one entry for
  `P-C103`.
- **MI-D51** *(approved; modified by MI-D66 and MI-D67)* **One decision may supersede several.** One decision may supersede several (`P-C116`). (1) *The clause.* A decision that restates a
  base decision and the decisions that modify it carries `supersedes XX-Dn, XX-Dm` in its tag
  (`*(approved; supersedes XX-Dn, XX-Dm)*`), ids separated by `, ` or ` and `. Each decision it names takes the tag
  `*(superseded; by NEW)*`, as today, so each old decision still has exactly one successor. (2) *Approval.* The user's
  approval of the new decision is also the approval of those tag edits, which cover only the ids named by its
  `supersedes` clause, as for `modifies`. The user also reviews the text of the new decision: it must carry everything
  that still holds from the old ones, which the tool cannot check. (3) *Only chains.* The clause is for a base decision
  and its modifiers. A decision superseded by one decision with no modifiers keeps the present form, one
  `superseded by` tag and no clause; the clause is optional there. (4) *Archive.* The old bodies move to `archive.md`
  (`MI-D48`), so a consolidation leaves one live decision and stubs.
- **MI-D49** *(approved; modifies MI-D48; modified by MI-D65)* **Only superseded decisions are archived.** Only a `superseded` decision is archived (`P-C115`). A decision has no
  `dropped` status: one that is no longer relevant is superseded. So in `MI-D48` (2) and (3), read "a decision whose
  status is `superseded`" and a stub tag of `*(superseded; by XX-Dm)*`, and ignore "or dropped" in its first sentence.
- **MI-D50** *(approved; modifies OV-D59, TC-D107, TC-D108)* **No dropped decisions.** A decision has no `dropped` status, and the archive work
  of `P-C115` never mentions one (`MI-D49`). Where `OV-D59`, `TC-D107` and `TC-D108` say "superseded and dropped",
  "superseded or dropped" or "`dropped`" about decisions, read "superseded": the archive page lists the superseded
  decisions, `show`, `ready` and the other commands print a superseded decision as its first line only, and
  `dq-design archive` moves the bodies of superseded decisions. The titles and text of `OV-I49`, `TC-I103` and
  `TC-I104` say the same.
- **MI-D48** *(approved; modified by MI-D49, MI-D65)* **Archive of superseded decisions.** The body of a superseded or dropped decision lives in an archive file, and `design.md` keeps
  a one-line stub (`P-C115`). (1) *The archive.* One file per subsystem, `archive.md` in the subsystem folder next to
  `design.md`. It holds decisions only: a question, a research topic or an implementation item is never archived. Each
  entry is the whole original text of the decision, first line included, unchanged, under a `## <id>` heading, in id
  order. An archive entry is not a definition: the id is defined once, by its stub in `design.md`, and the model attaches
  the entry to that decision as its full text, so no id is defined twice. (2) *The stub.* The first line of the
  decision stays in `design.md` with its tag exactly as it was (`*(superseded; by XX-Dm)*`, or `*(dropped)*`) and the
  text `Archived: see archive.md.`; the lines after it go. The dates are in git, as for every tag. (3) *Which
  decisions.* A decision whose status is `superseded` or `dropped`, whatever its subsystem. Decisions in other states
  stay whole. (4) *Ids.* The ids stay permanent and resolve as before: a citation of an archived id is a citation of a
  decision that exists (`CX-D35`), and `show --history` reads the entry (`TC-D107`). (5) *Registration.* `archive.md`
  is a registered file that is not counted and holds no definition; a heading in it that names no stub in the same
  folder is reported (`CX-D35`). (6) *Text.* `conventions.md`, `model-files.md` and the guide name the file, the stub
  and the rule that the AI does not read `archive.md` unless asked; `CHANGELOG.md` has the one entry of `P-C115`.
- **MI-D52** *(approved)* **Rationale file.** A decision may have one rationale file, `rationale/<decision id>.md`, in its subsystem's folder
  beside `research/` (the folder name is fixed, `TC-D81`). `P-C117`. (1) *Content.* The alternatives considered, the
  trade-offs and why the rule was chosen. The file is not an item (no id series, no status, no row in the overview) and
  not research: research records what is true outside the project, and a rationale may cite research topics. (2) *Link.*
  The decision's tag carries the clause `rationale` (`*(approved; rationale)*`), and the model records the file for that
  decision. (3) *Non-normative.* The decision is the rule: the approval guard does not apply to the file, and the file
  stays editable. (4) *Archive.* Superseding a decision does not move its rationale file (`MI-D48`). (5) *Registration.*
  The file is registered and not counted, like `archive.md`, and holds no definition. (6) *Short decisions.* A decision
  holds the rule only; the reasons, the alternatives and the history go in the rationale file, the change file or the
  research file. A decision may run over several lines (wrapped at about 120 columns, continuation lines indented by two
  spaces), so one line per decision is not required. (7) *Numbered points.* A decision with several points writes each as
  an item of a Markdown numbered list, one per line (`1. `, `2. `, `3. `), indented two spaces under the decision, its
  wrapped lines indented to the text of the item, and no blank line between items. The numbers stay the references: a
  citation still reads `XX-Dn (2)`, and the HTML copy shows a list. A decision has at most one numbered list (`CX-D50`).
  The points are not run together in one line as `(1) ... (2) ... (3) ...`. An existing decision keeps its inline `(1)` points until it is rewritten, and nothing
  migrates them.
- **MI-D53** *(approved)* **Guard allows the rationale clause.** The approval guard (`CX-D3`) allows a tag-only edit that adds or removes the `rationale` clause
  of an approved decision, as it does for `modified by`, so that a rationale file can be added to a decision after its
  approval. Any other edit of an approved decision is still refused. `P-C117`.
- **MI-D54** *(approved; modified by MI-D55)* **Titles.** A decision, a question and a research topic starts its text with a title, a bold lead-in
  (`P-C124`).
  1. *Form.* After the tag comes `**<title>.**`, then a space or the end of the line, as in
     `- **OV-D7** *(approved)* **Full-width page.** The HTML page uses the full window width.` The bold span must end
     with a full stop inside the bold. Any other bold span at the start of the text is part of the text, not a title.
  2. *Model.* The model keeps the title apart from the rest of the text. The JSON gains a `title` key for each of these
     records (an added key does not raise the format, `OV-D60`). Implementation items, goals and changes have a title
     already and are unchanged.
  3. *Superseded.* The stub that `archive` leaves in `design.md` keeps the title (`**Title.** Archived: see archive.md.`)
     and the body in `archive.md` keeps it too (`MI-D48`). The words `Archived: see archive.md.` are not part of the
     title, so they never count toward its limit (`CX-D52`).
  4. *Approval guard.* Adding a title edits the text of an approved decision, so the guard (`CX-D3`) refuses it and no
     exception is made: the migration (`TC-D121`) is left as a diff for the user, who commits it with the bypass variable.
- **MI-D55** *(approved; modifies MI-D54)* **A new record puts its text on the line after the title.**
  A new decision, question or research topic is written with the title alone on its first line and the text from the
  next line (`P-C127`). Replaces nothing in `MI-D54`: the form it allows, a title followed by a space or the end of the
  line, stands.
  1. *Form.* `- **XX-Dn** *(proposed)* **Title.**`, then the text from the next line, indented as the continuation of
     the list item (two spaces). The guide, `references/decisions.md`, the `init` template and the examples of the
     repository write and show a record in this form.
  2. *Not required.* No check is added and no finding is raised for a record whose text follows its title on the same
     line (`MI-D54` (1)).
  3. *Existing records.* An existing record is not reformatted, and an agent that edits one leaves its form as it is:
     moving the text would change the text of an approved decision for no reason (`CX-D3`).
- **MI-D56** *(approved; settles P-C134 questions 1, 2, 3, 4, 5 and 6; modifies MI-D18, MI-D35, MI-D37, MI-D38, MI-D43)* **A deferred record may name what it waits for.**
  The word `deferred` takes the optional clause `until <ids>` on a decision, a question, a research topic and a change
  (`P-C134`), so that a record put off on purpose keeps a link that the tool can read.
  1. *Form.* `*(deferred; until XX-Qn)*`; a change is `Status: deferred; until P-C12`. The ids are one or more, separated
     by `, ` or ` and `, each one of the kinds that can be deferred (a decision, a question, a research topic or a change,
     `MI-D37`); an id of another kind is `tag-malformed` (`MI-D38` (5)). The bare `*(deferred)*` stays valid and keeps its
     meaning. The old spelling `deferred until` (no semicolon) stays rejected (`MI-D35` (2)); `deferred; until` is no
     longer one. Where `MI-D37` (2) and `MI-D43` (2) say that `deferred` is bare, this clause replaces that.
  2. *Meaning.* The record is put off by the user and does not wait: it is not `blocked`, so `blocked-by-deferred`
     does not apply to it, and it is counted as deferred, in the "later" column and outside the active counts, as a bare
     `deferred` record is. The clause says only what brings it back.
  3. *Revisitable.* A deferred record with the clause is revisitable when every record that it names is no longer
     `deferred`, whatever it is instead (`todo`, `proposed`, `blocked`, `done`, `approved`, `superseded` or `dropped`). It
     is derived on every run and written nowhere; an id that does not exist makes it not revisitable (`CX-D54`). The
     author then retags it by hand: `blocked; by <id>` while the named record still waits, otherwise `todo`,
     `proposed` or `open` (`MI-D35` (3)).
  4. *Ready.* `ready` prints the revisitable records in a section of their own (`revisit`), each with the named records
     and their live state, and not among the ready, blocked or waiting records (`MI-D35` (4)); a deferred record whose
     named record is still deferred is listed nowhere, as a bare one is. `--json` carries the `until` ids and a
     `revisitable` flag of each deferred record.
  5. *Migration.* `migrate tags` stops rewriting `deferred; until`; it never reads prose, so a dependency written in a
     record's text is added to the tag by hand.
- **MI-D57** *(approved; settles P-C134 question 7; modifies MI-D18)* **A change does not count a deferred record it spawned.**
  A record becomes `deferred` only when the user says so, so a change that spawned one does not count it (`P-C134`).
  1. *Counts.* A deferred record in `Spawned:` is left out of the progress of its change, in the total and in the
     done count: `done/total` of `ready --target`, the next ready id, and the test of the close queue (an `accepted`
     change whose other spawned ids are all finished).
  2. *Ready.* `ready --target` does not list it as ready, blocked or waiting and names it nowhere, and it does not stop
     the change from being implemented.
  3. *Closing.* A `done` change may spawn a deferred record (`CX-D54` (4)).
  4. *Kept.* The record stays in `Spawned:`, on the deferred pages and in the deferred counts. An item that is blocked
     by it stays `blocked-by-deferred`, and `goal-needs-deferred` is unchanged.
  5. *Taken up again.* The record is counted again as soon as it is no longer `deferred`.

- **MI-D58** *(approved; modifies MI-D33; modified by MI-D59)* **A design record item is a decision, question or research topic.**
  The word "item" alone is the generic word for every kind, as `MI-D33` says, and never means one kind (`P-C140`).
  1. *Names.* An implementation item is always written "implementation item" (or by its `-I<n>` id). A decision,
     question or research topic, which the tool reads from `design.md` and the other design files and which carries a
     tag, is a "design record item" where one name is needed for the three together; where one kind is meant, its own
     name is used.
  2. *Where it applies.* The design documents, the guide, the bundled references, `docs/`, the help texts, the
     messages of the checks and the bundled templates follow it, as `MI-D33` says they follow the generic word.
  3. *Old text.* An approved decision whose wording is unclear is not edited: this decision is what a reader applies
     to it (`MI-D33`).

- **MI-D59** *(approved; modifies MI-D58)* **The approved decisions are corrected to the names once.**
  The approved decisions written before `MI-D58` are reworded to it once, with the bypass of `CX-D3` run by the user
  (`P-C140`). This modifies `MI-D58` (3) for that one correction.
  1. *What changes.* Only the word "item" or "items", and the article before it, in the text of an approved decision:
     "implementation item" where the reviewed text means an implementation item, "design record item" where it means a
     decision, question or research topic. A generic use, a quoted name (a finding kind, `Depends on items`,
     `--kind item`, a printed string) and an occurrence whose kind the review could not place stay as they are.
  2. *Review.* The user reviews every edit, as a table of the old and the new phrase, before it is made.
  3. *Tag.* Each decision reworded gains `revised <date>` in its tag, or its date replaced as `CX-D44` says.
  4. *Bypass.* The guard accepts the edit only in the run of `build` and the commit that the user makes with the
     variable of `[approval] bypass_env` set; an agent never sets it (`CX-D3`).
  5. *Afterwards.* `MI-D58` (3) applies again: a wording that is unclear later is not edited.

- **MI-D60** *(approved; modifies MI-D31, MI-D34, MI-D38, MI-D44)* **Points in references.**
  A reference to a decision may name points of its one numbered list (`CX-D50`), so that a relation says which part it
  means (`P-C139`).
  1. *Points.* `(2)` or `(2, 3 and 4)`: single numbers separated by `, ` or ` and `, no ranges (`MI-D41` (2)). A bare id
     is the whole decision.
  2. *Where.* `modifies`, `see`, `Covers:` and `Builds On:` write `XX-Dn (points)`. `modified by` writes `XX-Dn on
     (points)`, and the points are those of the decision that carries the tag, not of the id beside them. Every other
     clause and field stays ids only, because it names a whole record or waits for one.
  3. *Only a decision.* A point after any other id is malformed.
  4. *Bare.* A bare `Covers` id implements the whole decision. A bare `modifies` id changes the base in a way it does
     not say, and a consolidation treats all of the base as affected. A bare `modifies` gives a bare `modified by`.
  5. *Lists.* An entry is an id and its points in one group, each id once in a list, separated by `, ` or ` and `.
  6. *Tag.* It ends at the first `)*` outside a point group.

- **MI-D61** *(approved; modifies MI-D44)* **Covers takes points and a note stays read.**
  `Covers:` takes points (`MI-D60`), and the free note of `MI-D44` (3) leaves the guidance (`P-C139`).
  1. *Entry.* A decision id, then optional points, then optional one balanced note. A parenthetical of numbers only is
     the points, any other is the note; with both, the points come first.
  2. *Note.* It is still read, so no existing line changes, and its text is never read as points or ids. No guide,
     reference or message tells an author to write one.
  3. *Done when.* What part of a decision an implementation item takes is written in its `Done when` bullets, each
     beginning with the reference (`CX-D20 (2)`), or left out when the points say it.
  4. *Coverage.* The Coverage table takes no points; `coverage-mismatch` compares ids only.
  5. *None.* `none (<reason>)` of `MI-D47` is unchanged.

- **MI-D62** *(approved; modifies MI-D36)* **One reader of a tag and of a list of references.**
  A tag and a list of references are read in one place, and every other module uses the model it returns (`P-C139`).
  1. *Tag.* `read_item_line()` returns the model, and `read_tag()` the same for a tag found without its line, each
     clause parsed, its references an id and a tuple of points. No other module matches a tag with a pattern of its own.
  2. *Lists.* `read_decision_refs()` (with the `on` form of `modified by`), `read_any_refs()` and `format_refs()`. A
     reader returns the references or the reasons the text is not a list; `Covers`, `Builds On`, `see`, `modifies` and
     `modified by` use them.
  3. *Writer.* A tag is changed by rendering it from the model, the rest of the line as it was.
  4. *Repeat.* A clause named twice stays `tag-malformed` (`MI-D38` (3)); the message merges a list clause, joining the
     points of one id, and says to remove one of a single-value clause.
  5. *Tests.* Every reader of a tag is tested with a point group inside it.

- **MI-D64** *(approved; modifies TC-D81; modified by MI-D66)* **A decision may be replaced.**
  A decision may be replaced by a new one, a relation beside `supersedes` that repoints nothing (`P-C144`).
  1. *Clauses.* The new decision's tag carries `replaces XX-Dn, XX-Dm` (`*(approved; replaces XX-Dn)*`), ids separated by
     `, ` or ` and `. Each decision it names takes `*(replaced; by NEW)*`, so each old decision has one successor. One tag
     may carry `replaces` and `supersedes` when they name different ids.
  2. *Status.* `replaced` is a fixed status word of a decision, like `superseded` (`TC-D81`). A replaced decision is not
     live: it is out of Coverage, the rollups and `ready`, `dq-design archive` moves its body as it does for a superseded
     one (`MI-D48`), and `show` prints its first line.
  3. *No repointing.* The points of the new decision need not match those of the old, so nothing repoints a citation of a
     replaced id: `consolidate` does not read `replaces` (`TC-D148`).
  4. *Approval.* The user's approval of the new decision is also the approval of the tag edits of the ids it names, as
     for `supersedes` (`MI-D51` (2)).
  5. *Choice.* A decision that takes the place of others is written with `replaces`. `supersedes` is for a base and the
     decisions that modify it (`MI-D51` (3)), and the user asks for it.

- **MI-D65** *(approved; modifies MI-D37, MI-D38, MI-D48, MI-D49)* **Replaced joins the tag tables and the archive.**
  `replaced` and `replaces` are entered in the tables of the tag, and a replaced decision is archived as a superseded
  one (`MI-D64`, `P-C144`).
  1. *Word.* `replaced` is a status word of a decision only, with the required clause `by` (one decision id), as
     `superseded` is (`MI-D37` (1), `MI-D38` (1)). On a question or a research topic it is `tag-malformed`: a question
     that another takes the place of stays `superseded; by` (`MI-D37` (4)).
  2. *Clause.* `replaces` is a clause of a decision only, ` <decision ids>`, once in a tag and in any order
     (`MI-D38` (2), (3)). It takes no points (`MI-D60` (2)).
  3. *Finished.* A `replaced` decision is finished as a `superseded` one is (`MI-D37` (5)).
  4. *Archive.* In `MI-D48` (2) and (3) and `MI-D49`, read "`superseded` or `replaced`" for the status and
     `*(replaced; by XX-Dm)*` as a stub tag that `archive` leaves. `MI-D48` (4) and (5) hold as they are.

- **MI-D66** *(approved; modifies MI-D51, MI-D64)* **A consolidation may take in a replaced decision.**
  A `supersedes` clause may name a `replaced` decision (`P-C138`).
  1. *Why.* Nothing repoints the citations of a replaced id (`MI-D64` (3), `TC-D148` (1)), so a consolidation is the
     first place they are repointed, by the clause map (`TC-D154`).
  2. *Tag.* The stub of the old decision becomes `*(superseded; by <new id>)*`, the whole tag replaced as `MI-D51` (1)
     says. So does the stub of the decision that replaced it, when it is in the set. The entry in `archive.md` keeps
     the tag it had at `HEAD`, which `CX-D35` (1) allows.
  3. *Checks.* `supersedes-mismatch` and `replaces-mismatch` read the stubs, so they hold as they are: after the
     consolidation no live tag says `replaces` or `replaced; by` for these ids.
  4. *Guard.* The approval guard accepts a stub that changes from `replaced; by <id>` to `superseded; by <new id>` when
     the new decision's `supersedes` clause names it (`MI-D51` (2)), with the archive entry unchanged.
  5. *Set.* `MI-D51` (3) ("only chains") is read as the set that `consolidate --plan` returns (`TC-D153`), not only a
     base and its modifiers.

- **MI-D67** *(approved; modifies MI-D38, MI-D51)* **A consolidation may be several decisions.**
  A consolidation whose result does not fit `decision_max_chars` (`CX-D49`) is written as a head and parts
  (`P-C138`).
  1. *Head.* The first new decision carries `supersedes <set>`, and each old decision is `superseded; by <head>`, so
     each has one successor (`MI-D51` (1)).
  2. *Parts.* Each further decision carries the clause `part of <head>` (one decision id) and no `supersedes`. The
     clause is valid in any status, and a later retag keeps it (`superseded; by <id>; part of <head>`).
  3. *One status.* The head and its parts have the same status word: all `proposed`, all `approved`, all `deferred`,
     all `superseded` or all `replaced`. A later consolidation that takes in one takes in all (`TC-D153` (1)).
     `part-of-mismatch` reports a part whose head is missing or has another status word, and a head that is `proposed`
     or `approved` without `supersedes`.
  4. *Groups.* The head and the decisions that say `part of <head>` are the group. `consolidate --check-map` and
     `--finalize` take the head and every part, and refuse a group that lacks a part (`TC-D152`).
  5. *Split.* By topic, not by old decision, each within the limit, and each with the rows for its own points
     (`TC-D154` (3)).
  6. *Approval.* The user approves the group in one answer, and it is approval of each part.
  7. *Tables.* `part of` enters the tag tables of `MI-D38` and `config.py`, as does the ordinary kind
     `part-of-mismatch` (`CX-D1`), and `CHANGELOG.md` names both (`TR-D5`).

- **MI-D68** *(approved; modifies MI-D4, MI-D44)* **An implementation item may be superseded.**
  `superseded` is a status of an implementation item: built, later replaced by another implementation item (`P-C138`).
  1. *Word.* `superseded` joins `todo`, `blocked`, `in progress`, `done` and `dropped`, bare in the Summary line with
     an empty `Blocked By` (`MI-D44` (1), `TC-D81`).
  2. *Field.* The field `Superseded By` (`MI-D44` (3)) holds one implementation item id, required with the status and
     not allowed without it.
  3. *Who.* An item that is `done`. One never built is `dropped`. Only the status line and the field change: the
     `Done when`, `Deliverables` and `Evidence` stay as they were, as history.
  4. *Replacement.* It must exist, be an implementation item of this project, and not be the item itself (`CX-D65`).
  5. *By the AI.* The AI sets it when a consolidation leaves a `done` item whose code implements a dropped point
     (`TC-D156`); the tool never sets it.
  6. *Migration.* None: no item has the word today. The word is a fixed constant and no setting names it (`TC-D81`).

## Questions

- **MI-Q1** *(deferred)* **Which tickets are imported.** When tracker tickets are imported, is every ticket imported, or only labelled ones? Most
  tickets are bugs that need only an implementation item.
- **MI-Q2** *(deferred)* **Numbering of imported ideas.** When tracker tickets are imported, do local ideas keep their own change numbers, or are they
  filed in the tracker first?
- **MI-Q3** *(done; by MI-D17)* **Finished id in Blocked By.** Does a finished id in `Blocked By` block readiness? `MI-D17` proposes no (the
  item is ready and the stale entry is reported, while `check --strict` still fails `blocked-by-finished`); the
  alternative is to fail closed and keep the item out of the ready list until the line is cleared (`P-C19`).
- **MI-Q4** *(done; by MI-D17)* **Research topics in ready.** Does `ready` include `todo` research topics? `MI-D17` proposes putting research
  topics in `ready` (they are work) and open questions and proposed decisions in `waiting` (they need a person)
  (`P-C19`).

## Research

- **MI-R1** *(done; findings research/MI-R1-beads.md)* **Beads.** Beads (`bd`, Steve Yegge's issue tracker for coding agents, used by his Gas Town agent
  orchestrator) is an open source product that covers some of what dq-design does: work items with ids, statuses and
  dependencies, kept in the repository, and a query for the work that is ready. Find out what dq-design could borrow or
  learn from it: ideas in what it models (kinds of item, statuses, blockers, its storage and sync), in how agents find,
  claim and finish work with it, and in its commands and output, that would improve dq-design's own items, checks or
  overview.
- **MI-R2** *(done; findings research/MI-R2-task-master-ai.md)* **Task Master AI.** Task Master AI (`task-master-ai`, `tm`) is a Node CLI and MCP server
  that parses a product requirements document into dependency-ordered tasks and subtasks in a JSON file under
  `.taskmaster/`, and hands an agent the next unblocked task. Find out what dq-design could learn from it: its tags and
  per-tag id sequences, its statuses and dependency validator and repair, its ready and blocking queries and cluster
  output, how it appends notes to a subtask, and where its AI-first, cloud-optional model does not fit dq-design's
  plain-text, no-network one.
- **MI-R3** *(done; findings research/MI-R3-backlog-md.md)* **Backlog.md.** Backlog.md (`backlog.md`, `backlog`) is a TypeScript CLI and local board
  that keeps each task as a Markdown file with frontmatter and three review checkpoints, with a recent
  decision-record feature. Find out what dq-design could learn from it: how it finds ready work, keeps blockers in both
  directions, serves per-phase instructions, and settles a question in one command.
- **MI-R4** *(done; findings research/MI-R4-taskmd.md)* **Taskmd.** Taskmd (`taskmd`) is a Go CLI and dashboard that keeps one YAML-frontmatter
  file per task in `tasks/`, with dependency-ordered ready work and claims that hold across git worktrees. Find out what
  dq-design could learn from it: a claim that is a status, typed `verify` checks as runnable Evidence, and a scored
  `next` that explains itself.
- **MI-R5** *(done; findings research/MI-R5-beans.md)* **beans.** beans (`beans`) is a Go CLI that stores typed Markdown issues with blockers and a
  parent hierarchy in the repository and prints a roadmap. Find out what dq-design could learn from it: `archive` into
  `history/`, a `check --fix` limited to one-answer repairs, and a primer generated from its own grammar.
- **MI-R6** *(done; findings research/MI-R6-ai-track-down.md)* **AI Track Down.** AI Track Down (`ai-trackdown`) keeps projects, epics, issues and tasks
  as GFM files with frontmatter and a generated `llms.txt` for low-token session context. Find out what dq-design could
  learn from it: its agent index, a merge or duplicate status, and a change back-reference on every item.
- **MI-R7** *(done; findings research/MI-R7-tisket.md)* **tisket.** tisket is a Rust CLI that keeps Markdown issues under `.tisket/`, adds scratch
  notes and cross-branch divergence, and serves them read-only over MCP. Find out what dq-design could learn from it: a
  divergence view, per-item notes written without rewriting the body, and one-call id lookup.
- **MI-R8** *(done; findings research/MI-R8-git-issues.md)* **git-issues.** git-issues (`steviee/git-issues`) keeps one YAML-frontmatter Markdown file
  per issue in `.issues/`, with `next`/`claim`/`done` and a `check --fix`. Find out what dq-design could learn from it:
  provable repairs, a severity on finding kinds, and an agent command reference generated from the release.
- **MI-R9** *(done; findings research/MI-R9-git-issue.md)* **git-issue.** git-issue (`gi`, Allra-Fintech) keeps one Markdown file per issue in
  `.issues/open/` and `.issues/closed/`, with the folder as the status. Find out what dq-design could learn from it:
  finishing in one command, a next id derived from the tree, and search over the parsed model.
- **MI-R10** *(done; findings research/MI-R10-ticket.md)* **ticket.** ticket (`tk`, `wedow/ticket`) keeps tickets as Markdown with frontmatter in
  `.tickets/`, with ids as filenames, dependency queries and append-only notes. Find out what dq-design could learn from
  it: a timestamped notes log, one file per item, and a recently-finished view.
- **MI-R11** *(done; findings research/MI-R11-grite.md)* **grite.** grite is a Rust, git-ref task tracker for agents with TTL lease locks on items
  and paths, a typed dependency DAG and a disposable local cache. Find out what dq-design could learn from it: a claim
  with an owner and expiry, resource-scoped locks, and `init` writing the instructions it expects.
- **MI-R12** *(done; findings research/MI-R12-git-aint.md)* **git-aint.** git-aint keeps Markdown issues with frontmatter on a branch of their own,
  with random ids, five statuses, derived readiness and a scored agent digest. Find out what dq-design could learn from
  it: the agent digest, readiness derived from dependencies, and `init` installing the release's rules.
- **MI-R13** *(done; findings research/MI-R13-bodega.md)* **bodega.** bodega (`bjia56/bodega`) is a small Python ticket tracker whose Markdown
  tickets can live on a branch of their own. Find out what dq-design could learn from it: a compact list and a full
  detail view, a `howto` that prints the rules, and an importer that keeps an old-to-new id map.
- **MI-R14** *(done; findings research/MI-R14-sprint-md.md)* **aiboard.** aiboard (the tool C18 calls "sprint.md") is a Python, dependency-free
  tracker where a task's folder is its status, with atomic claims, worklogs and stale detection. Find out what
  dq-design could learn from it: folder-as-status, a narrow `check --fix`, and detecting a stale `in progress`.
- **MI-R15** *(done; findings research/MI-R15-trackboi.md)* **Trackboi.** Trackboi is an Electron kanban whose cards, tracks and decisions are
  Markdown in `.trackboi`. Find out what dq-design could learn from it: a managed `AGENTS.md` block, write attribution
  without a lock, and a `rejected` decision status.
- **MI-R16** *(done; findings research/MI-R16-openspec.md)* **OpenSpec.** OpenSpec (`openspec`) keeps current specs and proposed changes in
  `openspec/`, with delta specs, task lists, `list`/`show`/`validate` and archiving. Find out what dq-design could learn
  from it: archiving finished changes by date, a recorded no-design-change marker, and per-change progress.
- **MI-R17** *(done; findings research/MI-R17-spec-kit.md)* **GitHub Spec Kit.** GitHub Spec Kit is GitHub's Python toolkit that runs a coding agent through
  a gated specify to plan to tasks to implement loop, one Markdown artifact per phase. Find out what dq-design could
  learn from it: a stated retention model, a gate a person signs, and limits on how many questions are asked.
- **MI-R18** *(done; findings research/MI-R18-kiro.md)* **Kiro.** Kiro (AWS) is a proprietary agentic IDE whose requirements, design and tasks
  specs give every task a requirements back-reference and run independent tasks in dependency waves. Find out what
  dq-design could learn from it: a reverse trace, dependency waves for ready work, and an analysis pass.
- **MI-R19** *(done; findings research/MI-R19-bmad-method.md)* **BMAD Method.** BMAD Method (`BMAD-METHOD`) is an MIT multi-agent framework and Markdown
  artifact methodology for planning and implementation. Find out what dq-design could learn from it: a `Confirmation:`
  line on a decision, `built` kept distinct from `done`, and a one-way tracker projection.
- **MI-R20** *(done; findings research/MI-R20-zenflow.md)* **Zenflow.** Zenflow (Zencoder) is a commercial desktop orchestrator of coding agents,
  with tasks from To Do to In Progress to In Review to Done in isolated worktrees. Find out what dq-design could learn
  from it: an `in review` status, a recorded reviewer, and a gate installed rather than described.
- **MI-R21** *(done; findings research/MI-R21-gsd.md)* **GSD.** GSD (`gsd-core`) is an MIT meta-prompting and spec-driven CLI workflow that locks
  requirements in discussion and runs each plan in a fresh context window. Find out what dq-design could learn from it:
  a context budget on what agents read, an open-gaps page, and decision coverage governing readiness.
- **MI-R22** *(done; findings research/MI-R22-traycer.md)* **Traycer.** Traycer is a desktop app for running coding agents on specs and
  dependency-ordered tickets, with anchored comment threads and model-driven review. Find out what dq-design could
  learn from it: comments anchored to a passage, a done condition a second party scores, and small named workflow steps.
- **MI-R23** *(done; findings research/MI-R23-cline-memory-bank.md)* **Cline Memory Bank.** Cline Memory Bank is a Markdown directory convention
  (`memory-bank/`) that an agent must read and refresh across sessions. Find out what dq-design could learn from it: a
  short current-focus file, stale `in progress` detection, and a written step for stopping work.
- **MI-R24** *(done; findings research/MI-R24-specstory.md)* **SpecStory.** SpecStory is a freemium tool that saves each AI coding session as Markdown in `.specstory/history/`
  in the repository. Find out what dq-design could learn from it: recording what an agent found as a file in git, and
  what that costs in repository size and context (`P-C20`).
- **MI-R25** *(done; findings research/MI-R25-factory.md)* **Factory.** Factory (Droid) is a commercial agent platform that turns Linear or Jira tickets into approved
  Missions and then pull requests. Find out what dq-design could learn from it: how a Mission is approved, how parallel
  agents are kept apart, and what Agent Readiness checks (`P-C20`).
- **MI-R26** *(done; findings research/MI-R26-cursor.md)* **Cursor.** Cursor is a commercial AI editor with rules files, plan mode, cloud agents and Bugbot review. Find
  out what dq-design could learn from it: how rules files steer an agent, how plans are approved, and how its review
  checks a change against them (`P-C20`).
- **MI-R27** *(done; findings research/MI-R27-jira.md)* **Jira.** Jira (Atlassian) is the commercial tracker with an official Rovo MCP server and the `acli` CLI for
  agents. Find out what dq-design could learn from it: how an agent finds and claims work, and what the deferred tracker
  sync questions `MI-Q1` and `MI-Q2` would meet in it (`P-C20`).
- **MI-R28** *(done; findings research/MI-R28-linear.md)* **Linear.** Linear is a commercial tracker with a remote MCP server and agents that can be assigned an issue and
  open a pull request. Find out what dq-design could learn from it: its agent assignment, its statuses and its
  issue-to-pull-request link (`P-C20`).
- **MI-R29** *(done; findings research/MI-R29-github-issues.md)* **GitHub Issues and Projects.** GitHub Issues and Projects are the commercial tracker beside the repository, with issue to pull
  request links. Find out what dq-design could learn from them: the link both ways, and how the Copilot coding agent
  takes an issue to a branch (`P-C20`).
- **MI-R30** *(done; findings research/MI-R30-gitlab.md)* **GitLab Premium and Ultimate.** GitLab Premium and Ultimate is a commercial DevOps platform whose Ultimate tier adds requirements,
  compliance frameworks and traceability over merge requests. Find out what dq-design could learn from it: how
  requirements and compliance frameworks link to merge requests, and what an agent can read of them (`P-C20`).
- **MI-R31** *(done; findings research/MI-R31-azure-devops-boards.md)* **Azure DevOps Boards.** Azure DevOps Boards is a per-user commercial tracker with work items, test plans and
  requirement-to-test links. Find out what dq-design could learn from it: its work item links and states, and how a
  requirement reaches a test (`P-C20`).
- **MI-R32** *(todo)* **YouTrack.** YouTrack is the JetBrains commercial tracker, SaaS or on-premises, with issues, boards and custom
  workflows. Find out what dq-design could learn from it: its custom workflows and how they constrain a status change
  (`P-C20`).
- **MI-R33** *(todo)* **Shortcut.** Shortcut is a commercial tracker for issues and sprints. Find out what dq-design could learn from
  it: how its stories and iterations model blocked work and ready work (`P-C20`).
- **MI-R34** *(todo)* **Plane.** Plane is an open-core tracker (AGPL core) with a paid cloud, work items and an official MCP
  server. Find out what dq-design could learn from it: its work item model and what its MCP server gives an agent
  (`P-C20`).
- **MI-R35** *(todo)* **Asana.** Asana is a commercial planning SaaS with AI add-ons and no repository coupling. Find out what
  dq-design could learn from it: how its dependencies and statuses compare with `Blocked By`, and whether anything is
  worth borrowing at all (`P-C20`).
- **MI-R36** *(todo)* **ClickUp.** ClickUp is a commercial planning SaaS with AI add-ons and no repository coupling. Find out what
  dq-design could learn from it: its task dependencies and custom statuses, and what its AI agents are given to read
  (`P-C20`).
- **MI-R37** *(todo)* **monday.** monday is a commercial planning SaaS with AI add-ons and no repository coupling. Find out what
  dq-design could learn from it: its dependency columns and automations, and what its agents are given to read
  (`P-C20`).
- **MI-R38** *(todo)* **Height.** Height is a commercial planning SaaS with AI add-ons and no repository coupling. Find out what
  dq-design could learn from it: its tasks and dependencies, and whether anything is worth borrowing (`P-C20`).
- **MI-R39** *(todo)* **Notion.** Notion is a commercial workspace used for planning and for decision logs by template and
  convention. Find out what dq-design could learn from it: its databases as a work queue and its decision-log templates,
  which have no checks (`P-C20`).
- **MI-R40** *(todo)* **Airtable.** Airtable is a commercial database SaaS used as a planning tool, with AI add-ons. Find out what
  dq-design could learn from it: its linked records and views as a work queue (`P-C20`).
- **MI-R41** *(todo)* **Wrike.** Wrike is a commercial planning SaaS with AI add-ons and no repository coupling. Find out what
  dq-design could learn from it: its dependencies and approvals, and whether anything is worth borrowing (`P-C20`).
- **MI-R42** *(todo)* **Hive.** Hive is a commercial planning SaaS with AI add-ons and no repository coupling. Find out what
  dq-design could learn from it: its actions and dependencies, and whether anything is worth borrowing (`P-C20`).
- **MI-R43** *(done; findings research/MI-R43-devin.md)* **Cognition Devin.** Cognition Devin is a commercial autonomous engineer that takes a ticket to a pull request in a
  cloud VM. Find out what dq-design could learn from it: what it is given to read before it starts, and how its plan is
  approved (`P-C20`).
- **MI-R44** *(done; findings research/MI-R44-warp-factories.md)* **Warp Factories.** Warp Factories is a commercial terminal product whose issues from Linear, Jira, GitHub, GitLab or
  Slack drive fleets of agents that end in reviewed pull requests. Find out what dq-design could learn from it: how an
  issue becomes a task for an agent and how a fleet is kept apart (`P-C20`).
- **MI-R45** *(done; findings research/MI-R45-augment-code.md)* **Augment Code.** Augment Code is a commercial coding agent whose Context Engine indexes the codebase so agents
  spend fewer tokens searching. Find out what dq-design could learn from it: how it keeps what an agent reads small,
  against `ready --next --ai` and `show` (`P-C20`).
- **MI-R46** *(todo)* **Sourcegraph.** Sourcegraph is a commercial code search and codebase context product for agents, with Amp billed
  by usage. Find out what dq-design could learn from it: how it gives an agent only the context it needs (`P-C20`).
- **MI-R47** *(done; findings research/MI-R47-github-copilot.md)* **GitHub Copilot.** GitHub Copilot is a commercial coding assistant with custom instructions, Spaces, a coding agent
  and code review (the coding agent beyond what `MI-R29` read). Find out what dq-design could learn from it: its custom
  instructions and Spaces as steering for an agent (`P-C20`).
- **MI-R48** *(todo)* **SpecFlow.ai.** SpecFlow.ai is a paid generator of product requirement documents from one-line ideas. Find out
  what dq-design could learn from it: how an idea becomes a structured requirement, against a change (`P-C20`).
- **MI-R49** *(todo)* **CrewPE.** CrewPE is a closed spec-driven pilot with no published price. Find out what dq-design could learn
  from it: its spec-to-work flow, if enough is published to read (`P-C20`).
- **MI-R50** *(done; findings research/MI-R50-mem0.md)* **Mem0.** Mem0 is an open-core agent memory service ($19 and $249 a month) that keeps memory in a service.
  Find out what dq-design could learn from it: what it remembers and how, as the opposite of files in the repository
  (`P-C20`).
- **MI-R51** *(done; findings research/MI-R51-zep.md)* **Zep.** Zep is a commercial agent memory service ($125 and $375 a month) that keeps memory in a service.
  Find out what dq-design could learn from it: what it remembers and how, as the opposite of files in the repository
  (`P-C20`).
- **MI-R52** *(todo)* **Letta.** Letta is an agent memory product that keeps memory outside the repository. Find out what dq-design
  could learn from it: what it remembers and how, as the opposite of files in the repository (`P-C20`).
- **MI-R53** *(todo)* **Pieces.** Pieces is an agent memory product that keeps memory outside the repository. Find out what
  dq-design could learn from it: what it remembers and how, as the opposite of files in the repository (`P-C20`).
- **MI-R54** *(todo)* **Supermemory.** Supermemory is an agent memory product that keeps memory outside the repository. Find out what
  dq-design could learn from it: what it remembers and how, as the opposite of files in the repository (`P-C20`).
