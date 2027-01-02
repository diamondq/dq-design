<!-- {{setting.covers}}: MI-I1, MI-I2, MI-I3, MI-I6, MI-I9, CX-I5, CX-I8, MI-I14, MI-I16, MI-I17, MI-I18, TC-I67, MI-I19, TC-I79, MI-I30, TC-I117, MI-I31, MI-I34, MI-I36, TC-I140, MI-I37, MI-I44, MI-I46, MI-I47 -->
# The files the model is read from

dq-design reads a tree of Markdown files into one in-memory model and checks that model. This page is the file-by-file
reference: what each file is for, which lines and fields the parser reads, which of them are required, and what is
reported when one is missing or malformed. `conventions.md` gives the meaning of the checks and `readme-format.md` the
README grammar; this page is the shape of the files themselves, as `model/docs.py`, `model/impl.py` and
`model/build.py` read them. The settings named in brackets are in `dq-design.toml` (`--show-config` prints them), and
`examples/minimal/` is a tree that checks clean.

Three words are used throughout:

- **required** — the parser cannot read that part. Without it there is a *problem* (`warning: ...` on stderr, counted in
  "N problems"; `--strict` fails on any of them, and a problem cannot be baselined).
- **expected** — the parser reads the file without it, but a check reports its absence as a *finding*
  (`check[kind]: ...`).
- **optional** — read when present; nothing is reported when it is absent.

## The tree

| File (default) | Setting | Holds | Required |
|---|---|---|---|
| `README.md`, in the docs folder | `[project] readme` | layers, subsystem rows, the diagram | yes: the tool stops with exit 2 without it |
| `<subsystem>/design.md` | `[layout] design_file` | the subsystem's decisions, questions and research | expected: a subsystem without one is a problem |
| any other `*.md` in a subsystem folder | — | more design record items, same grammar (`process.md`, `wasm.md`, ...) | optional |
| `<subsystem>/implementation.md` | `[layout] implementation_file` | the status, implementation items and Coverage table | optional |
| `<subsystem>/research/<id>-<slug>.md` | — | the findings of one research topic, named and headed after it | expected: a `done` topic names one |
| `changes/<year>/<id>-<slug>.md`, `changes/<year>/<tracker>/...` | `[changes] folder` | one change per file, named and filed after its record | optional |
| `history/**/*.md` | `[layout] history_dir` | preserved documents: their ids are registered, nothing is counted | optional |
| `<subsystem>/archive.md` | — (the name is fixed) | the bodies of superseded and replaced decisions, one `## <id>` entry each | optional |
| `<subsystem>/rationale/<decision id>.md` | — (the name is fixed) | the reasoning behind one decision, linked by the `rationale` clause of its tag | optional |
| `STATUS.md`, `changes.md`, `goals.md`, `IMPLEMENTATION.md`, `MIGRATION.md`, `README.md` | `[layout] top_level_ignore` | nothing | optional |
| the manual pages | `[manual] folder` | the `covers` block and the stub marker (a check, not the model) | optional |

- "The docs folder" is `[project] docs`, here `{{setting.docs}}/`. This repository's own `docs/` is its manual instead.
- Every `*.md` under the docs folder is read for design record items, except the files in `top_level_ignore` (matched by name, and only
  directly in the docs folder), the README, and any file named like `implementation.md`, in any folder.
- Design record items are attributed by their prefix, not by the folder they sit in: a decision written in `wasm.md` belongs to the
  subsystem its prefix names, and the folder only decides which file the overview lists it under.
- A subsystem folder with no `design.md` is a problem, even when its design record items live in another file of that folder.

## README.md

The one required file. It is read line by line; the whole grammar is in `readme-format.md`. From the model's point of
view:

- `## <letter>: <name>` starts a layer. A subsystem row before the first layer heading is ignored, and with no layers
  there are no subsystems at all.
- `` | `PC-` | Control | `control/pc/` | `` adds a subsystem to the layer above it: the prefix must match
  `[ids] prefix` and start with that layer's letter (`prefix-layer`), and the folder is relative to the docs folder (a
  leading `{{setting.docs}}/` is accepted, and the trailing slash is optional).
- The first ```` ```mermaid ```` block, if any, is the diagram: `subgraph`/`end`, `ID["label"]` boxes, and the dotted
  (`-.->`, `-. "reason" .->`) and two-way (`<-->`) edges.
- An item whose prefix is in no row is a problem, and the item is not counted.

## design.md

### Where design record items may live

Design record items may sit in `design.md` and in any other Markdown file of the subsystem's folder. They may not sit in an
implementation file (it is skipped by the design record item reader), and the files in `top_level_ignore` are not read.

### The design record item line

A decision, question or research topic is a bullet:

```markdown
- **example-PC-D5** *(proposed)* The service refuses to start twice.
```

- A `-` bullet, indented or not, then the id in double asterisks, then the status tag. `*` and `+` bullets are not
  design record items.
- The id is `<prefix>-<letter><number>`: `D`, `Q` and `R` here, `I` in an implementation file, `C` in a change. The
  letters are fixed; the prefix is the one in the README row.
- The parser reads no headings: `## Decisions` and `## Questions` are conventions, and a decision written under
  `## Questions` is still a decision.
- The text starts with a title, a bold lead-in that ends with a full stop inside the bold and is followed by a space or
  the end of the line. A new record writes the title alone and the text from the next line, indented two spaces
  (`- **example-PC-D5** *(proposed)* **One instance.**`, then `  The service refuses to start twice.`, `MI-D55`); the text
  on the title's line is also valid. The
  model keeps the title (with its full stop, without the bold markers) apart from the rest of the text, and the JSON
  of `show` carries it as `title` (`null` without one). `list`, `show` and `ready` print it (`TC-D121`). Any other bold span at the start of the text is part of the
  text, not a title. The stub of a superseded decision keeps it (`**Title.** Archived: see archive.md.`), and the
  entry in `archive.md` is the whole text, so it keeps it too (`MI-D54`).
- An id defined twice is a problem; the first definition is the one kept.
- Numbers run from 1 without gaps (`id-gap`), and an id is never renumbered or reused.

### The status tag

Every decision, question and research topic has exactly one tag, on the design record item's first line, directly after the id: `*(`
a status word, zero or more clauses, `)*`. The line is read by one pattern (`MI-D36`): a dash and one space, the id in
bold, exactly one space, the tag, exactly one space and a text that is not empty. The id has a prefix of two or three
capitals, the letter and a number with no leading zero. Inside the parentheses stand one status word, which comes first
and is bare (followed by `)` or `; `), then any clauses, each after `; `. Nothing tag-like may follow the tag: a `(` or a
`*(` directly after it, with or without spaces, is a second tag. The word must be one of the words below for that kind.

A line that breaks this is not skipped. A design record item whose id and tag are there but whose tag breaks its grammar (a word of
another kind, an old spelling, a missing or misplaced clause, a detail that is not its form) is `tag-malformed`: the id
stays registered (so text that cites it is not dangling), but the design record item is not counted and has no status. A bullet that
starts with an id of a known prefix and a `D`, `Q` or `R` number (in any case, bold or not) and is not read as a design record item
is `design-record-malformed`.

| Kind | Tag | Means | Counted as |
|---|---|---|---|
| decision | `*(proposed)*` | written, not approved | proposed |
| | `*(approved)*` | approved; no date, git holds it | approved |
| | `*(deferred)*` | not now | deferred |
| | `*(deferred; until XX-Qn)*` | not now; the ids say what brings it back (`MI-D56`) | deferred |
| | `*(blocked; by XX-In, XX-Rn)*` | waits on the ids it names, of any kind (`MI-D35`) | blocked |
| | `*(superseded; by XX-Dn)*` | replaced; kept so older text still resolves | superseded |
| question | `*(todo)*` | nobody has answered it | todo |
| | `*(todo; proposed by XX-Dn)*` | the proposed decision would answer it | todo |
| | `*(deferred)*` | as for a decision | deferred |
| | `*(blocked; by XX-In, XX-Rn)*` | as for a decision | blocked |
| | `*(done; by XX-Dn)*`, `*(done; by XX-Dn, XX-Rn)*`, `*(done; by example-XX-D1 and example-XX-D2)*` | answered | done |
| | `*(superseded; by XX-Qn)*` | replaced by another question | superseded |
| | `*(dropped)*` | no longer asked | done |
| research | `*(todo)*` | not done | todo |
| | `*(deferred)*` | not now | deferred |
| | `*(blocked; by XX-In, XX-Dn)*` | not until the ids it names are finished | blocked |
| | `*(done; findings research/example-PC-R1-ports.md)*` | finished; the findings are in that file | done |

The words are fixed and no setting changes them (`TC-D81`). `todo`, `done`, `deferred` and `blocked` belong to more than
one kind, and what a word requires follows the kind of the design record item.

### What a tag's detail holds

Each clause has its own closed detail, matched in full (`MI-D38`, `MI-D41`); the clauses may stand in any order and each
appears once, with its ids in one list separated by `, ` or ` and `. Every id it names must exist, and be of the kind the
clause gives. What the checks read from them:

- `by` after `done` on a question (required): decisions or research topics. After `superseded` (required): one id of the
  design record item's own kind, a decision for a decision and a question for a question. After `blocked` (required): ids of any kind;
  `ready` follows them, and once every one is finished the tag is stale and the design record item is ready again. `deferred until` is an
  old spelling and is reported.
- `until` after `deferred` (optional, on a decision, a question and a research topic; a change writes `Status: deferred;
  until P-C12`): one or more ids of a decision, a question, a research topic or a change (an id of another kind is
  `tag-malformed`). The record is still deferred, not blocked: it is counted as deferred and `blocked-by-deferred` does not
  apply. It is revisitable (`MI-D56`) when every record it names is no longer `deferred`, whatever it is instead; a named
  id that does not exist makes it not revisitable. Nothing is written for that: the model derives it on every run
  (`revisitable` in the JSON output, with the `until` ids), and the author retags the record by hand. the Migration Step `tag-spellings` leaves
  `deferred; until` alone, and a dependency written in the text is added to the tag by hand.
- `proposed by` after `todo` on a question (optional): decision ids.
- `findings` after `done` on a research topic (required): `research/<file>.md`, resolved from the folder of the file
  that holds the design record item; the file must exist in that `research/` folder and be named and headed after the id
  (`research-file-missing`, `research-file-name`). A topic that is not `done` needs no path.
- `settles` on a decision: question ids, `P-C12`, or `P-C12 questions 1, 4 and 7` (single numbers, no ranges). The question
  must name the decision in its own `done; by` or `todo; proposed by` (`settled-*`, `open-proposed-stale`).
- `modifies`, `supersedes` (decisions; `supersedes` names one or more, each once, `MI-D51`) and `modified by`, `revised YYYY-MM-DD` (decisions, after `approved` only): decision
  ids and the one date a tag holds. `modifies` may follow an id with the points it changes (`modifies example-PC-D20 (2, 3)`) and `modified by` with `on (points)` (`modified by example-PC-D47 on (2)`), the points of the decision that carries the tag (`MI-D60`); a point the decision does not have is `decision-point-unknown`. `approved` itself has no date; a date after it is `tag-malformed`.
- `part of <head>` (a decision, in any status): one decision id, the head of a consolidation written as a head and parts (`MI-D67`). It is not in a tag with `supersedes`, the decision model holds it as `part_of`, and a retag keeps it (`superseded; by XX-Dn; part of XX-Dm`).
- `see`: ids of any kind, on any design record item; a decision's may be followed by its points (`see example-PC-D20 (2)`).

### The text of a design record item

The rest of the line after the tag, joined with the lines that continue it, whitespace collapsed:

- a continuation line belongs to the design record item while it is indented deeper than the bullet, up to a blank line, a line
  indented no deeper, or a nested list item;
- the overview shows the first sentence (it ends at a `.`, `?` or `!` outside a code span; a text longer than 300
  characters is cut at a space, with an ellipsis);
- the approval guard compares the whole text of an approved decision against git `HEAD`, so editing it is a finding.

### The subsystem header

`*Depends on:*` and `*Used by:*` at the top of `design.md` are optional and read by one check only: when both markers
appear, the ids between them are the subsystem's dependencies, and a dependency on a later layer needs a dotted or
two-way edge in the README diagram (`layer-direction`). Nothing else reads them.

### history/

A file under any `history/` folder (`[layout] history_dir`) is a preserved, superseded document: its ids are
registered, so live text can still cite them, but it is not counted and its design record items need no tag. It is not scanned for
dangling references, and a `design.md` in it is not a `folder-unlisted` problem.

### archive.md

`archive.md` in a subsystem folder holds the full text of the decisions whose first line in `design.md` is a stub
(`- **XX-Dn** *(superseded; by XX-Dm)* Archived: see archive.md.`, or `replaced; by` for a replaced one). It is registered and not counted, and it defines no id:
under each `## <id>` heading the entry is the original text of the decision, which the model attaches to the stub of the
same id in the `design.md` of the same folder. The stub is counted as the decision (`MI-D48`). An entry with no such stub
is attached to nothing. An AI does not open the file unless asked; `show <id>` prints an entry.

### rationale/<id>.md

`rationale/<decision id>.md` in a subsystem folder (beside `research/`, the folder name is fixed) is the optional
reasoning behind one decision: the alternatives, the trade-offs and why the rule was chosen. A decision points at it with
the bare `rationale` clause in its tag (`*(approved; rationale)*`), and the model records the file for that decision (no
file, no entry). It is registered and not counted, defines no id, is not a design record item and is not guarded by the approval
guard; `archive` leaves it in place (`MI-D52`). `show <id>` prints a `Rationale: <path>` line after the decision, and
`show <id> --rationale` the file (`TC-D117`); an AI does not open it unless asked. Adding or removing the clause on an approved decision is a tag-only
edit that the guard allows (`MI-D53`).

## implementation.md

### The skeleton

A worked file is in `conventions.md`, "The implementation file", and in
`examples/minimal/design/platform/example/implementation.md`.

### The sections the parser reads

| Section | Required | Read as |
|---|---|---|
| the text before the first `## ` heading | no | the header, for `*Status:*` |
| `## Seams` | no | nothing: free text for the reader |
| `## Items` | no | nothing: implementation items are found by their heading anywhere in the file |
| `## Coverage` | when the subsystem has a live decision | table rows |

Section names are matched exactly, with two hashes and a space. Any other `## ` section is ignored, except `## Reading
list`, which is no longer supported and is reported (`reading-list-unsupported`).

### The header *Status:*

`*Status:* not started`, `in progress` or `done`, optionally with `(as of <date>)` after it. The checks compare the
first words only (`done (as of 2026-12-06)` is `done`), and only to report a disagreement with the implementation items
(`header-status`): `done` with an implementation item not done, `not started` with one under way or done, `in progress` with every
implementation item done or dropped. A missing header is not reported.

### The implementation items

```markdown
### example-PC-I1 Command model

Summary: example-PC-I1 Status: todo Blocked By: Desc: One command model serves the console and chat.
```

- `### <id> <title>`: three hashes, one space, the implementation item id, one space and a non-empty title (`MI-D44`; a heading
  that breaks this is `implementation-malformed`).
- The body runs to the next `## ` heading or the next `### <id>` heading. Another `### ` heading does not end it.
- Implementation items are read wherever they are in the file, not only under `## Items`.

### The Summary line

Exactly one, on its own line directly under the heading (the first non-blank line of the body), never a bullet:

```
Summary: <id> Status: <status> Blocked By: <blocked> Desc: <description>
```

The line is closed (`MI-D44`): one space between the parts, in this order only, and a non-empty `Desc:`. One grammar module,
`item_grammar.py`, reads it (it imports nothing of the model).

- `<id>` is the implementation item's own id; naming another id is `implementation-summary`.
- `<status>` is one of `todo`, `blocked`, `in progress`, `done`, `dropped`, `superseded`, bare (nothing after the word).
- `<blocked>` is a list of ids separated by `, ` or ` and `, plain or in backticks, or of bare subsystem prefixes when no
  implementation item of that subsystem exists yet; no `none`, no `nothing` and no final period. It is empty unless the status is
  `blocked`, and a `blocked` implementation item must name something: both a `blocked` implementation item with an empty list and a non-empty list on
  any other status are `implementation-malformed`.
- `<description>` is a one-sentence outcome and must not contain `Status:` or `Blocked By:`.
- A line that starts `Summary:` in any case and is not read, a Summary line outside the implementation item it names, a second one, and a heading
  not directly followed by one are reported with the rule (`implementation-malformed`, or `implementation-summary` for the number and the place),
  instead of the implementation item being called unreadable. A Summary line copied into prose outside every implementation item is reported too. An implementation item whose
  line is malformed keeps its heading registered and is not counted.

| Status | `Blocked By` | Means |
|---|---|---|
| `todo` | empty | ready to implement |
| `blocked` | not empty | waits on a person or an unfinished id |
| `in progress` | empty (work that found a dependency becomes `blocked`, which is the only status that may list one) | under way |
| `done` | empty | code, tests and docs exist (see Evidence) |
| `dropped` | empty | will not be built; the reason goes in Evidence |
| `superseded` | empty | built, later replaced by another implementation item named in `Superseded By` (`MI-D68`) |

An entry clears when the thing it names finishes. An entry that names nothing, or something already finished, is
`blocked-by-unknown` or `blocked-by-finished`.

### The implementation item fields

A field is a bullet at the left margin: `- *<Name>:*` followed by its text, which continues until the next blank line
or the next field. The name is letters and spaces only (`Implementation Item Dependencies`, not `Implementation-Item-Dependencies`). Nested bullets do
not start a field: a `  - Code: ...` line under `Deliverables` is appended to the field above it.

| Field | Form | Required | What is read |
|---|---|---|---|
| `Covers` | `- *Covers:* \`example-PC-D2\` (2, 3), \`example-PC-D3\`` | no (a Coverage row naming the implementation item makes it required) | only decision ids are kept, each with its optional points (`MI-D60`); they must exist and not be superseded, the points must exist (`decision-point-unknown`), and a `done` implementation item may not cover a proposed decision |
| `Deliverables` | `- *Deliverables:*` with nested bullets | no | its text, for the paths of a `done` implementation item (each backticked path with a known extension must exist); the labels (`Code:`, `Unit tests:`, ...) are free |
| `Done when` | `- *Done when:*` with bullets | no | nothing |
| `Implementation Item Dependencies` | `- *Implementation Item Dependencies:* \`example-PC-I0\`` | no | only implementation item ids are kept; they must exist, may not form a circle, and an unfinished one must also be in `Blocked By` |
| `Builds On` | `- *Builds On:* \`example-PC-D1\` (2), \`example-PC-R1\`` | no | ids of any kind that the implementation item rests on (a decision's may carry its points, `MI-D60`); read for what a goal pulls in, never for readiness or ordering (`MI-D34`) |
| `Evidence` | `- *Evidence:*` | yes, for `done` and `dropped` | non-empty once spaces, backticks, `.`, `*` and `_` are ignored; for `done`, its paths must exist |
| `Known gaps` | `- *Known gaps:*` with one bullet per gap | no | each bullet's `[tracked: ID]` or `[accepted: reason]` marker |
| `Manual` | a `Manual:` line, normally under `Deliverables` | yes, unless `dropped`, when `[checks] manual` is on | a `[manual] folder` page, `generated`, or `none: <why>` |
| `Superseded By` | `- *Superseded By:* \`example-PC-I4\`` | with the status `superseded`, and not without it (`MI-D68`) | one implementation item id of this project, plain or in backticks; an empty field, a list or another kind of id is `implementation-malformed` |

Only `Evidence` and `Manual` are required by a check; the others are conventions that the checks read when they are
there. The names are closed (`MI-D44`): a field outside the table, a name written twice, and a bullet that looks like a field
and does not match `- *Name:* text` are `implementation-malformed`, one finding per line. `Covers` holds decision ids, each optionally
followed by its points (`example-PC-D2 (2, 3)`; a bare id implements the whole decision, `MI-D60`), or it is `none (<reason>)` when the implementation item covers no decision on purpose (`MI-D47`);
`Implementation Item Dependencies` holds implementation item ids only and `Builds On` ids of any kind, a decision's with its points; each is a list
separated by `, ` or ` and `, or empty, and prose, a range, a bare `none`, `nothing` or a final period in one is `implementation-malformed`, and so is an id named twice in `Covers` or `Builds On` (`CX-D59`). What part of a decision an implementation item takes goes in its `Done when` bullets (`MI-D61`).
`Implementation Item Dependencies` also reports an id of another kind (`depends-wrong-kind`); `Builds On` keeps ids of every
kind (`builds-on-unknown`, `builds-on-retired`).

### The Coverage table

```markdown
## Coverage

| Decision | Item | Test names |
|---|---|---|
| `example-PC-D1` | none | no code: statement of intent, realised by `example-PC-D2` |
| `example-PC-D2` | `example-PC-I1` | `pc_d2_*` |
```

- One row per live decision (approved or proposed) of the subsystem; a missing row is `coverage-missing`.
- The first cell is the decision id in backticks, the second the implementation items (or `none`), the third the test names.
- A `none` row needs `no code: <reason>` only when `[checks] no_code_reason = true`.
- A row may name another subsystem's decision; a row of this subsystem's implementation item must be matched by that implementation item's `Covers`
  and the reverse (`coverage-mismatch`).
- With no live decision the section is not needed, and a subsystem with no Coverage section and no live decision is
  not reported.

### No Deviations

A heading whose text contains `deviations`, at any level, is `implementation-deviations`: an implementation file records the
plan and the traceability, never a departure from the design.

## goals/<id>-<slug>.md

One file per goal, directly in `[goals] folder`; a `README.md` there is not a goal. See "Goals" in
`conventions.md`.

| Part | Form | What is read |
|---|---|---|
| heading | `# P-G1 <title>` | the goal's id |
| Summary line | `Summary: P-G1 Status: <status> Desc: <outcome>` | the status, one of `planned`, `active`, `done`, `dropped` |
| `Needs` | `- *Needs:* \`example-PC-I4\`, \`P-C12\`` | every id, of any kind, other goals included |
| `Excludes` | `- *Excludes:* \`example-PC-I7\`` | every id, as for `Needs` |
| `Created`, `Done when`, `Outcome` | `- *Done when:* <text>` | the text |

## changes/<year>/<id>-<slug>.md

One file per change, anywhere under `[changes] folder` (the walk is recursive): `changes/2026/P-C12-plugin-support.md`
for a change raised inside the project, one folder deeper under the tracker for an imported one
(`changes/2026/jira/P-C12-plugin-support.md`). A `README.md` there is not a change, and any other `*.md` is read,
whatever its name; the name, the year folder and the source folder are checked (`change-file-name`, `change-created`,
`change-source`).

```markdown
# P-C12 Plugin support

Summary: P-C12 Status: accepted Scope: PC Desc: Third parties can add commands.

- *Created:* 2026-12-03
- *Source:* jira:APP-1234
- *Spawned:* `example-PC-Q4`, `example-PC-D9`, `example-PX-R2`
- *Outcome:* (once closed: what was done, or why not)

Free text: the request, its background, the discussion.
```

### The heading and the Summary line

- `# <id> <title>`: one hash, the change id (the project prefix and the change letter), then the title. No such
  heading is `change-summary`.
- Exactly one Summary line, the first non-blank line after the heading:

  ```
  Summary: <id> Status: <status> Scope: <scope> Desc: <description>
  ```

- The Summary line names the heading's id, the status is one of the change statuses, the scope is
  `project`, a layer letter or a subsystem prefix (`change-scope`), and `Desc:` is a one-sentence outcome.
- The line is closed (`MI-D43`): one space between the parts, in this order only, and a status word followed by `;` or
  the next part. A Summary line that is not read is reported as `change-malformed` with every reason, each naming the
  rule and the fix, and so is a field outside the closed names, a field written twice, a bullet that looks like a
  field and is not one, and a heading without one space each side of the id and a title.

### The fields

| Field | Form | Required | What is read |
|---|---|---|---|
| `Created` | `- *Created:* 2026-12-03` | always | the date, and its year against the year folder |
| `Source` | `- *Source:* jira:APP-1234`, or `none` | with a tracker folder | the tracker, against the tracker folder |
| `Spawned` | `- *Spawned:* \`example-PC-Q4\`, \`example-PC-D9\`` | expected for `accepted` | every id, of any kind, including another change |
| `Outcome` | `- *Outcome:*` | expected for `done` and `rejected` | the text, for its emptiness |

The links live on the change; no other item needs a field for it. A change may name an item that was superseded or
closed since: it is a record.

### The questions section

Every change has a `## Questions to settle when accepted` section, whatever its status, ending at the next `##` heading.
A change with no questions says `None.` in it. The questions are a plain numbered list (`1.`, `2.`, ...; a question may
wrap onto following lines), not separate `-Q` design record items, because a change can come from an outside source and its questions
cannot be required to exist as design record items. A question may start, right after its number, with a tag:

```
1. *(done; by `example-PC-D9`)* Which formats does it read?
2. *(done; by `example-PC-D9`, `example-PC-I4`)* Where does it write?
```

The tag names one or several ids (any kind, in backticks or not). The model reads each question's number, text, whether
it has a tag, and the ids in the tag.

### The statuses

| Status | Means | The checks require |
|---|---|---|
| `open` | raised; nobody has looked at it | nothing |
| `accepted` | taken on | at least one id in `Spawned` |
| `deferred` | not now | nothing |
| `deferred; until P-Cn` | not now; the ids (a decision, question, research topic or change) say what brings it back (`MI-D56`) | each id must exist; revisitable once none of them is `deferred` |
| `blocked; by XX-In, XX-Qn` | waits on the ids it names, of any kind (`MI-D35`); `deferred until` and `blocked by` are rejected | each id must exist; once all are finished, change it back to `open` |
| `done` | everything it spawned is finished | every spawned id finished, and an `Outcome` |
| `rejected` | not done | an `Outcome` |
| `superseded; by P-Cn` | replaced by another change (`folded into` is rejected) | exactly one other change, and an `Outcome` |

## Manual pages

A page under `[manual] folder` (`docs/` in this repository) is read by the manual checks, not by the model:

- it is a `*.md` file, except `[manual] ignore_files` (`README.md`, `SUMMARY.md`);
- it carries `<!-- {{setting.covers}}: example-PC-I1, example-PC-I4 -->` somewhere outside Markdown code, conventionally on the first line. A page
  without it is `manual-no-covers`; an id in it whose prefix is a subsystem of the project and that does not exist or is
  dropped is `manual-covers-unknown` (non-project prefixes are skipped); one that is not done is a `manual-early`
  warning; a `done` implementation item whose page does not list it is `manual-covers-missing`.
- a page that is a placeholder carries `[manual] stub_marker` outside Markdown fenced code blocks and inline code spans;
  a `done` implementation item whose page still carries it is `manual-stub`.

## What the parser does not read

- Prose and headings, except the structural ones above: the README's layer headings, `## ` sections and
  `### <id>` headings in an implementation file, and the `# <id>` heading of a change.
- The names of the sections in `design.md`: `## Decisions`, `## Questions` and `## Research` are free.
- `Seams`, `Done when`, and the labels under `Deliverables`.
- `STATUS.md`, the HTML, the JSON and the baseline: they are output. The Markdown overview is also ignored if it sits
  in the docs folder.
- The body of a manual page beyond its covers block and stub marker.
- Anything that is not `*.md`, and YAML front matter at the top of a file (it is prose, not a header).

## What the model keeps

| From | The model keeps |
|---|---|
| the README | each layer's letter and name, each subsystem's prefix, name and folder, and the diagram's groups and edges |
| `design.md` and the other files | per design record item: its tag word, the ids in the tag, the ids it settles, its file and line; per waiting or deferred design record item, the first sentence of its text; per subsystem, a count of each status |
| `implementation.md` | the header status, each implementation item's Summary fields and body, its Covers, Depends, Evidence and Manual, and the Coverage rows |
| `changes/**/*.md` | the id, title, status, scope, description, Created, Source, Spawned, Outcome and file |
| `history/` | the ids, as defined, so a live citation resolves |
| `archive.md` | per entry: its id, file, lines and text, attached to the stub of the same id (not a definition) |
| `rationale/<id>.md` | per decision whose tag says `rationale`: the decision id and the file, when the file exists (not a definition, not counted) |
| manual pages | the ids in the covers block, and whether the page is a stub |

The counts, the rollups, the blocker ranking and the build order are derived from this; the Markdown overview
(`STATUS.md` in the docs folder) and the HTML pages are rendered from it.

## Where the parsing lives

| Module | Reads |
|---|---|
| `src/dq_design/grammar.py` | the regexes and status tables, built from the settings |
| `src/dq_design/model/docs.py` | the README, the design record items of `design.md` and the other files, and the change files |
| `src/dq_design/model/impl.py` | `implementation.md`: sections, fields, Summary lines, Coverage rows and Known gaps |
| `src/dq_design/model/build.py` | assembles the model, its counts, the blocker ranking and the build order |
| `src/dq_design/checks/cross.py` | the checks that read the parsed model |
