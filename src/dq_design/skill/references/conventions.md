<!-- {{setting.covers}}: MI-I1, MI-I3, MI-I4, MI-I5, MI-I6, MI-I7, MI-I8, MI-I9, MI-I11, CX-I2, CX-I3, CX-I4, CX-I5, CX-I6, CX-I7, CX-I8, CX-I9, CR-I1, CR-I2, CR-I3, TC-I24, TC-I25, TC-I26, TC-I27, TC-I28, OV-I1, OV-I3, OV-I10, OV-I17, OV-I19, OV-I20, OV-I21, OV-I22, OV-I23, OV-I24, TC-I6, TC-I12, TC-I21, OV-I26, CX-I10, CX-I11, CX-I12, MC-I3, MC-I4, MC-I5, MI-I10, CX-I13, TC-I29, CX-I14, TC-I30, CX-I15, MI-I12, OV-I28, OV-I29, MI-I13, CX-I16, OV-I30, TC-I32, TC-I33, TC-I34, TC-I35, TC-I36, TC-I37, TC-I38, TC-I39, TC-I40, TC-I41, TC-I42, CX-I17, MI-I14, MI-I15, CX-I20, OV-I31, CX-I19, TC-I43, TC-I44, TC-I45, TC-I47, OV-I32, TC-I57, OV-I33, MI-I16, CX-I21, MI-I17, MI-I18, CX-I22, CX-I23, TC-I59, TC-I60, TC-I62, TC-I63, OV-I34, TC-I64, OV-I35, OV-I36, OV-I37, TC-I65, TC-I68, TC-I67, TC-I73, MC-I6, MI-I19, TC-I79, TC-I70, TC-I71, TC-I83, TC-I75, OV-I48, OV-I49, MC-I8, TC-I99, TC-I100, TR-I13, TC-I102, MI-I28, CX-I29, TC-I104, CX-I30, TC-I103, TC-I106, MI-I29, CX-I31, TC-I105, TC-I107, CX-I32, CX-I33, TC-I108, CX-I34, CX-I35, TC-I112, CX-I36, TC-I113, TC-I114, CX-I37, CX-I38, TC-I109, TC-I110, TC-I111, TC-I115, TC-I116, CX-I39, MI-I30, CX-I40, TC-I117, TC-I118, TC-I119, TC-I120, CX-I41, TC-I121, MI-I33, TC-I127, TC-I128, OV-I53, OV-I57, OV-I58, TC-I130, MI-I35, CX-I43, CX-I44, CX-I45, OV-I59, MI-I36, OV-I60, TC-I131, TC-I132, TC-I133, TC-I134, TC-I135, CX-I46, TC-I136, TC-I140, MI-I37, TC-I137, TC-I138, TC-I139, TC-I141, MI-I44, TC-I158, TC-I159, TC-I161, TC-I162, MI-I46, MI-I47, TC-I168, TC-I169 -->
# The conventions dq-design checks

dq-design reads a tree of Markdown design docs and checks that it follows these conventions. This page is the whole
contract: what an item is, how a status is written, what an implementation file holds, and how code points back at the
design. The words (`approved`, `in progress`, ...) and the id letters (`D`, `Q`, `R`, `I`, `C`) are the defaults; a project
can spell them differently in `dq-design.toml` (see `dq-design --show-config` and the docstring of `config.py`), and the
checks keep their meaning. A small working tree is in `examples/minimal/`; the README layout is in `readme-format.md`,
and the shape of each file (what the parser reads, and what is required) is in `model-files.md`.

## The tree

```
{{setting.docs}}/{{setting.readme}}                        layers and subsystems (readme-format.md)
{{setting.docs}}/<folder>/<subsystem>/design.md   what and why: decisions, questions, research
{{setting.docs}}/<folder>/<subsystem>/implementation.md   what to build, in what order, how to know it is done (optional)
{{setting.docs}}/<folder>/<subsystem>/research/<id>-<slug>.md   the findings of one research topic
{{setting.docs}}/<folder>/<subsystem>/history/    preserved, superseded documents: registered, not counted, need no tags
{{setting.docs}}/<folder>/<subsystem>/archive.md    the bodies of superseded and replaced decisions: registered, not counted, defines no id (see "The archive of superseded decisions")
{{setting.docs}}/<folder>/<subsystem>/rationale/<decision id>.md   the reasoning behind one decision: registered, not counted, defines no id (see the `rationale` clause)
{{setting.changes}}/<year>/<id>-<slug>.md    one change each: an idea or request the design answers (see "Changes")
{{setting.changes}}/<year>/<tracker>/...     the same, for a change imported from a tracker
{{setting.docs}}/changes.md                       generated index of the change files (build); never edited by hand
{{setting.docs}}/goals.md                         generated index of the goals (build), when there are any
{{setting.overview}}                        generated Markdown overview (dq-design build); never edited by hand
```

The folder and file names, the docs folder and the output files are settings (`[project]`, `[layout]`, `[output]`). The
docs folder is `{{setting.docs}}/` here (its own folder, so that a project's `docs/` can stay free for its documentation); `[project] docs`
moves it, and `STATUS.md` and the baseline move with it unless `[output]` names them.
Design record items may sit in `design.md` and in any other Markdown file of a subsystem's folder (`wasm.md`, `process.md`, ...), except
the files in `[layout] top_level_ignore` and the README. A design record item belongs to the subsystem its prefix names, wherever it is
written.

The files directly in the docs folder that the tool does not read as design record items are, by default, the README (the subsystem
tables and diagram, see `readme-format.md`), `IMPLEMENTATION.md` (the project's own working rules and conventions, the
project's copy of this document), `MIGRATION.md` (a map from old ids and files to the current ones, for a project that
renumbered or moved its docs), `STATUS.md` (the generated overview) and `changes.md` (the generated change index, see
"Changes"). A project that has none of them loses nothing; a project that keeps another such file (a checklist, say)
adds its name to `top_level_ignore`.

## Items and ids

Three names: an **item** is any record (a decision, question, research topic, implementation item, change or goal); a **design record item** is a decision, question or research topic; an **implementation item** is a unit of work in an `implementation.md`.

An item has an id `<prefix>-<kind letter><number>`: `example-PC-D5` is decision 5 of the subsystem whose prefix is `PC` (`P` for
the layer `## P: Platform`, `C` for the Control subsystem). The prefix is the one in the README table (`[ids] prefix` is
its pattern, by default two or three capitals) and must start with its parent layer's single capital letter (`<L><S>-`;
a mismatch is `prefix-layer`). There are four kinds:

| Kind | Letter | What it is |
|---|---|---|
| decision | `D` | something settled about behaviour; text lives in `design.md` only |
| question | `Q` | something not settled yet |
| research | `R` | something to find out, with the findings in a file |
| implementation item | `I` | a unit of work in `implementation.md` |

Ids are stable: numbered in order of creation, never renumbered, never reused. A retired item gets a status (superseded,
dropped), it is not deleted. A gap in the numbers is reported (`id-gap`) only when `[ids] enabled` is false, since a reserved number is never released and a gap is then normal (`CX-D46`); a duplicate id is a problem.

Decisions, questions and research topics are bullets starting with the id in bold, then the status tag, then the text (the exact shape is under "Status tags"):

```
- **example-PC-D5** *(approved)* The service refuses to start twice.
- **example-PC-Q2** *(todo)* Which port does it use?
- **example-PC-R1** *(done; findings research/example-PC-R1-ports.md)* Port survey.
```

Implementation items are `### example-PC-I1 Title` headings (see below).

A fifth kind sits above these four and belongs to no subsystem: the *change* (`P-C12`, see "Changes").

### Another project's ids

An id of another project is written `<project>-<id>`, such as `healthly-PS-D21` or `healthly-PS-D27` (`MI-D20`). The
project is listed in `[projects]` (see "Other projects and the local settings file"), and the id keeps its own grammar.
The tool reads the form in the design docs, the manual pages, source comments and test names, and it is never counted,
covered or looked up in this project's tree, even when its prefix is also a subsystem here. It may not stand where an
id of this project must: `Spawned:`, `Blocked By`, `Covers:`, `Implementation Item Dependencies`, a goal's `Needs:` and
`Excludes:`, and a `done; by` tag (a finding of
the kind `project-id-misplaced`), because the tool cannot know when another project's item is finished.

In the HTML pages, a cited `<project>-<id>` of a project with a `path` links to its definition in that checkout: the
project's own built HTML copy when it has one, else its Markdown file (`OV-D47`). Other ids stay text.

Two checks look at other projects' ids in the design docs (not the history folder), the manual pages and the source
scan's files, comments and test names included (`CX-D20`, `CS-D10`), both in the group `[checks] projects`, on by
default:

- `project-id-unresolved`: the listed project has a `path` to a checkout that holds a design tree, and the cited id is
  not defined there, or is superseded there. A project with no `path`, a missing folder or a folder with no design tree
  is not checked and nothing is printed.
- `id-unknown-prefix`: an id-shaped word (a decision number with a prefix such as `ZZ`) whose prefix is no subsystem of
  this project and that is not written with a listed project's name. It is reported once per file. Fix a mistyped
  prefix, or list the project and write `<project>-<id>`. A project that shows example ids on purpose lists a project
  called `example` and writes them `example-<id>` (`example-PC-D5`). A folder whose ids are fixtures of other projects,
  such as a test suite, goes in `[checks] unknown_prefix_skip = ["tests"]` (`CX-D21`): its files are not read for this
  kind (a cited `<project>-<id>` in them is still checked), and only whole path segments match. The kind is turned off
  with `[checks] disable_kinds = ["id-unknown-prefix"]`, or the whole group with `[checks] projects = false`.

## Status tags

Every decision, question and research topic has exactly one tag, in italics, directly after its id, and its first line
has one shape (`MI-D36`):

```text
- **XX-Dn** *(word; clause; clause)* The text.
```

- A dash and one space, the id in bold, exactly one space, the tag, exactly one space and a text that is not empty. The
  id is a prefix of two or three capitals, a hyphen, `D`, `Q` or `R` and a number with no leading zero.
- A new record puts its title alone on this line and its text from the next line, indented two spaces as the
  continuation of the list item (`- **example-PC-D5** *(proposed)* **One instance.**`, then `  The service refuses to start
  twice.`, `MI-D55`). A record whose text follows the title on the same line raises no finding, and an existing record
  keeps its form.
- The tag holds exactly one status word, which comes first, then zero or more clauses, each after `; ` (a semicolon and
  one space). Nothing else stands between the parentheses, and a clause holds no `;` or `)`.
- A word is bare: it is followed by `)` or `; `, never by a space and more words, so `open` and `settled by XX-Dn` are
  not words. What a word must name is a clause.
- Nothing tag-like follows the tag: a `(` or a `*(` directly after it, with or without spaces, is a second tag and is
  rejected. Once the text starts with anything else, the rest of the line is only text.
- A line that breaks this is reported, never skipped. `tag-malformed` is a design record item whose id and tag are there but whose
  tag breaks its grammar (the id stays registered, so text that cites it is not dangling, but the design record item is not counted).
  `design-record-malformed` is a bullet that starts with an id of a known prefix and a `D`, `Q` or `R` number (in any case,
  bold or not) and is not read as a design record item. The message names the rule and the fix. Both kinds go to the baseline as any
  finding does.

The words are fixed per kind and no setting changes them (`TC-D81`). A word may belong to two kinds: `todo` and `done`
to a question and a research topic, `deferred` and `blocked` to all three, `superseded` to a decision and a question.

| Kind | Tag | Meaning |
|---|---|---|
| decision | `*(proposed)*` | written but not approved |
| | `*(approved)*` | approved; it has no date, git holds who approved it and when |
| | `*(deferred)*` | chosen not to do now |
| | `*(blocked; by XX-In, XX-Rn)*` | waits on the ids it names, of any kind; it replaces `proposed` until they are finished |
| | `*(superseded; by XX-Dn)*` | replaced; kept so older text still resolves |
| | `*(replaced; by XX-Dn)*` | taken over by a decision that carries `replaces`; not live, archived like a superseded one (`MI-D64`) |
| question | `*(todo)*` | nobody has answered it |
| | `*(todo; proposed by XX-Dn)*` | the proposed decision would answer it |
| | `*(deferred)*` | as for a decision |
| | `*(blocked; by XX-In, XX-Rn)*` | as for a decision; it replaces `todo` |
| | `*(done; by XX-Dn, XX-Rn)*` | answered by the decisions or research topics it names |
| | `*(superseded; by XX-Qn)*` | replaced by another question; kept so older text still resolves |
| | `*(dropped)*` | no longer asked |
| research | `*(todo)*`, `*(deferred)*`, `*(blocked; by XX-In, XX-Dn)*` | not done; not now; not until the ids it names are finished |
| | `*(done; findings research/<id>-<slug>.md)*` | finished; the findings are in that file |

Each clause has its own closed detail (`MI-D38`, `MI-D41`). Ids in a list are separated by `, ` or ` and `.

| Clause | Where | Detail |
|---|---|---|
| `by` | after `done` on a question, required | one or more decision or research topic ids |
| | after `superseded`, required | one id of the design record item's own kind: a decision for a decision, a question for a question |
| | after `blocked`, required | one or more ids of any kind |
| `proposed by` | after `todo` on a question, optional | one or more decision ids |
| `findings` | after `done` on a research topic, required | `research/<file>.md` |
| `settles` | a decision, after any word | question ids, `P-C12`, or `P-C12 questions 1, 4 and 7` (single numbers, no ranges) |
| `modifies` | a decision, after any word | one or more decision ids, each optionally followed by the points it changes: `XX-Dn (2, 3)` (`MI-D60`) |
| `modified by` | a decision, after `approved` only | one or more decision ids, each optionally followed by `on (points)`: `XX-Dn on (2, 3)`, the points of the decision that carries the tag (`MI-D60`) |
| `supersedes` | a decision, after any word | one or more decision ids, each once (`MI-D51`); written only when the user asks for a consolidation (`TC-D148`) |
| `replaces` | a decision, after any word | one or more decision ids, each once; each names the new decision in `replaced; by`, and nothing is repointed (`MI-D64`) |
| `part of` | a decision, after any word | one decision id, the head of a consolidation written as a head and parts; kept when the decision is retagged (`superseded; by XX-Dn; part of XX-Dm`); not in a tag with `supersedes` (`MI-D67`) |
| `revised` | a decision, after `approved` only | a date `YYYY-MM-DD`; the only date a tag holds |
| `rationale` | a decision, after any word | none: the clause stands alone, and the decision has a file `rationale/<id>.md` (`MI-D52`) |
| `see` | any design record item, after any word | one or more ids, a decision's optionally followed by its points: `XX-Dn (2)` (`MI-D60`) |

A word that needs a clause carries exactly one of it, and no other word takes it. A clause appears once in a tag, with
its ids in one list, and the clauses may stand in any order. A clause on a kind that does not list it, a clause after a
word that does not take it, an id of the wrong kind, a detail that is not its form, a pair of a decision and a question
in `superseded; by`, and a clause twice are `tag-malformed`. The message of a clause given twice says how to fix it: for a
clause that takes a list it shows the merged clause, joining the points of an id named in both (`modifies example-PC-D20 (1);
modifies example-PC-D20 (2)` becomes `modifies example-PC-D20 (1, 2)`), and for a clause that takes one value (`by` after `superseded`,
`settles P-C12`, `findings`, `revised`) it says to remove one of them (`MI-D62` (4)).

**Points.** A reference to a decision may name the points of its one numbered list, so that a relation says which part it
means (`MI-D60`). The points are single numbers in parentheses, separated by `, ` or ` and `, with no range: `(2)`,
`(2, 3 and 4)`. A bare id is the whole decision. `modifies`, `see`, `Covers:` and `Builds On:` write `XX-Dn (points)`;
`modified by` writes `XX-Dn on (points)`, and the points are those of the decision that carries the tag, not of the id
beside them (`*(approved; modifies CX-D20 (2))*` on the new decision, `*(approved; modified by CX-D47 on (2))*` on
`CX-D20`). A point after any id that is not a decision, a range, a group that is not numbers, and an id named twice in
one list are malformed (`tag-malformed` in a tag, `implementation-malformed` in a field). A point that the decision does
not have, or a decision with no numbered list, is `decision-point-unknown` (`CX-D58`; an ordinary kind that the
ratchet holds). A bare `modifies` id changes the base in a way it does not say, and a consolidation treats all of the
base as affected. The tag ends at the first `)*` outside a point group. The Migration Step `tag-spellings` of `dq-design init` keeps points and the `on` form (`TC-D139`).

A decision that restates a base decision and the decisions that modify it takes `supersedes XX-Dn, XX-Dm` (ids separated by `, ` or ` and `, each once; a repeated id is `tag-malformed`), after `approved`. The model records the list as the `supersedes` of that decision (`MI-D51`). A decision superseded by one decision with no modifiers needs no clause. A decision that takes the place of others without collapsing a base and its modifiers takes `replaces XX-Dn, XX-Dm` instead, each named decision is tagged `replaced; by` it, and `dq-design archive` moves its body as for a superseded one; the AI writes `replaces` by default, runs `archive` and stops, and writes `supersedes` only when the user asks for a consolidation in that turn (`MI-D64`, `TC-D148`).

A decision may take the bare clause `rationale` (`*(approved; rationale)*`, no detail) when it has a rationale file (`MI-D52`). The file is `rationale/<decision id>.md` in the subsystem's folder, beside `research/`. It holds the alternatives considered, the trade-offs and why the rule was chosen; it is not a design record item (no id series, no status, no row in the overview) and not research, and the decision is the rule, so the approval guard does not apply to the file and it stays editable. The model records the file for the decision whose tag says `rationale`, and no file means no entry. The folder is registered and not counted, like `archive.md`, and holds no definition. Superseding a decision does not move its rationale file. The approval guard allows a tag-only edit that adds or removes `rationale` on an approved decision, as it does for `modified by` (`MI-D53`); any other edit is still refused. A decision holds the rule only: the reasons, the alternatives and the history go in the rationale file, the change file or the research file.

The checks match the clause (`CX-D38`). A decision that says `supersedes XX-Dn` must be the `superseded; by` successor of `XX-Dn`, and a decision that two or more decisions name in `superseded; by` must carry a `supersedes` clause naming all of them; a mismatch is `supersedes-mismatch`. An approved decision with at least `[checks] modification_chain_depth` `modified by` tags (default 2, `0` turns it off) gets `notice[modification-chain-deep]`, a hint to consolidate it. The notice is not a finding: it fails nothing and goes in no baseline, and it is on by default. A project that never consolidates can silence it with `[checks] modification_chain_depth = 0` in `dq-design.toml`; that turns off only this notice.

A research topic that is `done` names its findings file in the clause `findings`: `*(done; findings research/example-PC-R1-ports.md)*`. The path is
relative to the folder of the file that holds the topic and stays in that subsystem's `research/` folder, and the file's
first heading names the same id (`# example-PC-R1 Port survey`). A file that holds exactly one research topic is named `<id>-<slug>.md`,
with the full id and a lowercase ASCII slug fixed when the file is created; a file that holds many research topics is named by its
subject. The tool checks that the named file exists (`research-file-missing`) and that it is a `research/<id>-<slug>.md`
file whose heading names the id (`research-file-name`); both are in the `[checks] research` group, on by default. A
topic that is not `done` needs no findings file, and a `done` one with no `findings` is `tag-malformed`.

A question is done by a decision: the decision says `settles XX-Qn` and the question names it in `done; by`; the two
must agree (the `settled-*` findings, which keep their names). A question that is only partly answered stays `done; by`
and ends with `Still open: ...` in its text. A decision, question or research topic that waits on other items is
`blocked; by XX-In, XX-Rn` (the ids are of any kind, separated by `, ` or ` and `; `deferred until` (no `;`) is an old
spelling, reported with both fixes: `deferred; until <ids>` for a record put off on purpose and `blocked; by <ids>` for
one that waits). `deferred; until <ids>` is checked by `deferred-until-unknown` (a named id that does not exist),
`deferred-until-self` (a record that names itself) and `deferred-until-cycle` (records that name each other, reported
once for the whole cycle; `CX-D54`); a named record that is not deferred, or is finished, raises nothing. When every blocker is finished the tag is stale: whoever finished the last
one changes it back to `proposed`, `todo` or `open` (a change).

A decision that changes part of an approved decision, without superseding it, says so in its tag with
`modifies XX-Dn` (`*(approved; modifies example-PC-D5)*`), and the approved decision it changes carries
`modified by XX-Dn` (`*(approved; modified by example-PC-D30)*`); several ids are separated by `, ` or ` and `. When only
some points of the base change, `modifies` names them (`modifies example-PC-D5 (2)`) and `modified by` on the base carries
the same points (`modified by example-PC-D30 on (2)`). Use
the tags when a new decision replaces, extends or amends part of an approved one, and not only a sentence in its text;
`extends` and `adds to` are not clauses, they are written `modifies`. The tags leave the status word alone: the decision
stays `approved`, and its role in Coverage, rollups and the ready query is as before (`MI-D31`).

The words and the id letters are the same in every project; no setting changes them (`TC-D81`).

### Moving a project to this grammar

`approved` has no date any more (`MI-D39`), and the spellings of earlier releases are no longer read. Each is reported as
`tag-malformed`, with the new spelling in the message: `approved <date>` (now `approved`), a question's `open` (`todo`),
`open proposed by <ids>` (`todo; proposed by <ids>`), `settled by <ids>` (`done; by <ids>`), `folded into <id>` and
`superseded by <id>` (`superseded; by <id>`), `done: <path>` (`done; findings <path>`), `extends` and `adds to`
(`modifies`), `deferred until <ids>` (`blocked; by <ids>`), a range in `settles` such as `1 to 4` (`1, 2, 3, 4`), and an id
and its tag with no single space between them. The numbered question of a change reads `*(done; by <id>)*` where it read
`*(settled by <id>)*` (`MI-D40`). The finding kinds `approved-date-invalid` and `approved-undated-new` are gone.

To bring a project over (`TC-D89`, `TC-D147`): upgrade the tool and run `dq-design init`, whose Migration Step
`tag-spellings` writes the rewrite (it refuses to write over uncommitted changes to the files it would touch, so that
the commit holds the migration alone); read the diff with `git diff`, run `dq-design build --strict`, and commit. A line
it cannot rewrite is printed with its file, line and reason and left for a person to fix, and the step stays pending
until it is fixed. The approval dates are not kept: git holds them.

The same command moves a change and a goal to the closed grammar (`MI-D43`, `TC-I92`): `Status: deferred until <ids>` and
`Status: blocked by <ids>` become `Status: blocked; by <ids>`, `Status: folded into <id>` becomes `Status: superseded;
by <id>` (a change only), and the parts of the Summary line get one space between them. Every other line of a change or a
goal that breaks the grammar (the Summary line, a field, the heading, a missing `Outcome`) is listed with its file, line
and reason, and left for a person. It is a dry run unless `--write` is given, and it is idempotent.

It does the same for an implementation item (`MI-D44`, `MI-I25`): a final period of a `Blocked By:` list or of an ids field
(`Covers`, `Implementation Item Dependencies`, `Builds On`) is removed, `nothing` and `none` become the empty list (except in `Covers`, where a bare `none` needs a reason that a person writes,
so it is listed), and the Summary line gets one space between its parts; every other line the grammar rejects is listed with its
file, line and reason.

### Approved decisions are guarded

An approved decision does not change in place. The approval guard compares the working tree with git `HEAD` and reports:

| Kind | When |
|---|---|
| `approved-text-changed` | the text of an approved decision was edited |
| `approved-removed` | an approved decision is gone |
| `approved-reopened` | an approved decision went back to proposed or untagged |
| `approval-git-error` | `.git` is present, but `git` failed when checking against `HEAD` (includes git's `stderr`) |

To change an approved decision, add a decision that supersedes it. Three edits are allowed. One adds `modifies` or `modified by` ids to the tag (`CX-D26`): the text stays, and each id named is an approved decision that names this one back; that is a `notice[newly-modified]`, and `modifies-mismatch` reports a pair that does not agree. `[checks] modifications` (off by default) adds `modification-untagged`, for a decision worded as changing part of an approved one with no `modifies`. The other is a revision
(`CX-D24`): a decision that at `HEAD` cited a superseded decision, outside a sentence about replacement (as
`cites-superseded` reports it), may change its text when its tag gains
`; revised YYYY-MM-DD`, not in the future. That is a `notice[newly-revised]`. A tag holds one `revised` clause, so a
second revision replaces its date by today's, which is later than the old one (`CX-D44`); the notice is printed when the
date differs from the one at `HEAD`, and a repeated clause is `tag-malformed`. The correction of a citation that
`consolidate` held back (`TC-D130`) is also a revision (`CX-D56`): the guard replaces each such citation, whether it names
the old id or the new one, with or without a number, by one placeholder in the text at `HEAD` and in the new text, and
accepts the edit when the rest is word for word the same; for that edit alone the `revised` date may equal the date at
`HEAD`, and the result does not depend on whether `consolidate` or you edited first. Any other difference, such as a
changed word, an added sentence or a number added after an id that carried none at `HEAD`, is `approved-text-changed`, and
an equal date is refused for every other revision. The user approves a revision; it
cites the new decision and says which one that supersedes. A decision whose own rule changes is superseded
instead. The third is the move to the closed grammar (`CX-D31`): the tag of an earlier release rewritten to the tag that
the Migration Step `tag-spellings` of `dq-design init` writes from it, with the text after the tag unchanged and no bypass variable (the date dropped,
`extends` or `adds to` turned into `modifies` with the `modified by` on the decision it names, a bare `; P-C66` turned
into `settles P-C66`); any other edit of a tag is `approved-text-changed`. A decision that newly becomes approved is
a `notice[newly-approved]`, so whoever commits sees every approval. Moved and renamed design files — including moving
the whole `[project] docs` folder in the same commit — are compared against their `HEAD` copies by decision id, so a
move alone makes no findings or `newly-approved` notices while edits, reopenings, and removals during the move are still
caught. The person who really means to edit an approved
decision commits with the environment variable named by `[approval] bypass_env` set to `1`; the findings then become
notices. Automation and agents never set it. These findings are never written to the baseline. Turn the whole group
off with `[checks] approval_guard = false`.

### The archive of superseded decisions

The body of a superseded or replaced decision lives in `archive.md`, next to the `design.md` it came from, and `design.md` keeps a
one-line stub (`MI-D48`, `TC-D151`). A decision that a new decision takes the place of (its `replaces` clause) is archived like a
superseded one, and the stub keeps its tag (`*(replaced; by example-PC-D40)*`). An agent replaces and archives; only the user
starts a consolidation (`TC-D148`, `P-C144`):

```
- **example-PC-D12** *(superseded; by example-PC-D40)* Archived: see archive.md.
```

and, in `archive.md`:

```
## example-PC-D12

- **example-PC-D12** *(superseded; by example-PC-D40)* The whole original text of the decision,
  first line included, unchanged.
```

- *The archive* holds decisions only, one `## <id>` entry per decision, in id order. Each entry is the whole original text
  of the decision, first line included. An entry is not a definition: the id is defined once, by its stub, and the model
  attaches the entry to the stub as that decision's full text, so no id is defined twice.
- *The stub* is the first line of the decision with its tag exactly as it was and the text `Archived: see archive.md.`.
  It is counted as the decision it stands for, so the counts, the rollups and the Coverage rows are the same before and
  after archiving. The file name and the stub text are fixed, not settings.
- *Which decisions:* those whose status is `superseded` or `replaced`, in any subsystem. Questions, research topics and implementation
  items are never archived.
- *Registration:* `archive.md` is registered and not counted. `show <id>` prints the entry of an archived decision. An
  entry whose id has no stub in the `design.md` of the same folder is not attached to anything.
- *The command:* `dq-design archive` moves the body of every superseded or replaced decision whose text is still in `design.md` into
  the `archive.md` next to it (entries in id order), checks that each entry equals the text it removed, and leaves the
  stub. A second run changes nothing, and it edits no other text and no other kind of design record item. It also converts a
  repository that has such decisions already (`TC-D108`). Run it in the same step as a supersession, then review the
  diff before committing; `build` never runs it.
- *Consolidating:* a consolidation is three calls, in this order (`TC-D152`): `dq-design consolidate --plan <id>...` finds
  the set of decisions that go together (`TC-D153`); `--check-map <new id>...` checks the clause map of the new decision
  (`TC-D154`); `--finalize <new id>...` repoints the citations of the decisions that the approved decision `<new id>`
  supersedes (its `supersedes` clause, `MI-D51`) to `<new id>`, in the design tree and in the sources (`TC-D110`). The bare
  `consolidate <id>` no longer exists. Only the user starts a consolidation, which may take in replaced decisions
  (`MI-D66`) and may be a group of a head and its parts (`MI-D67`). Run `--finalize` by hand after the user approved
  `<new id>` and `dq-design archive` ran; `build` never runs it. It repoints a citation in the
  `see`, `modifies` and `modified by` clauses of a tag (`TC-D111`, `TC-D113`; a run of old ids becomes one `<id>` and
  an id then named twice in a clause is kept once). An entry that carries points (`CX-D20 (2)`, `CX-D20 on (2)`) and any
  other numbered citation go through the clause map (`TC-D155`); one the map does not give, or whose point is dropped,
  is held back as written and reported as a block, and `cites-superseded` keeps reporting it until a person corrects it
  (`TC-D139`). The `modifies` and `modified by` entries of the decisions of the set are not rewritten, as those
  decisions go away with it, and `--finalize` refuses a `supersedes` clause that lacks a decision linked by `modifies`
  or `modified by` to one it names, and names it: the set is never narrowed, only added to, and one call takes one
  group (`TC-D158`). A bare `Covers:` entry and the Coverage row of an old decision that has a dropped point, and a
  bare citation of a decision whose map row is `dropped`, are not rewritten and are listed (`TC-D156`, `TC-D158`). It leaves alone the other clauses of a tag (`supersedes`,
  `superseded by`, `settles`), the tag of `<id>` itself, the text of `<id>` and of a superseded decision, `archive.md`,
  the history folder, the change and goal files, the findings files under a `research/` folder, and a citation inside a
  history sentence (one with a word such as `supersedes`, `replaced` or `previously`). The research topics listed in a
  `design.md` are repointed. Each approved decision that the `modifies` clause of `<id>` names and that lacks it gains
  `modified by <id>` in its tag (`TC-D113`), with `on (points)` when the `modifies` entry had points (`TC-D139`). The tag of `<id>` gains `modified by <decision>` for each decision whose
  `modifies` clause was repointed to it, none twice, so that `modifies-mismatch` does not fire (`TC-D114`); the guard
  accepts it for an `<id>` approved at `HEAD` as any `modified by` that the named decision's `modifies` clause backs
  (`CX-D26`), and a new `<id>` needs none. An approved decision whose citation (in the text or in one of those
  clauses) changed, or that gained `modified by <id>`, gains `; revised YYYY-MM-DD` (today) in its tag, or has the date of its clause replaced by today's, which the approval guard accepts as a
  revision (`CX-D24`), but only when the text is otherwise word for word its text at git `HEAD`, with each such citation
  replaced by `<id>` (a run of them collapsing to one; line wrapping and spacing do not count, `CX-D39`); any other
  difference is `approved-text-changed`. It prints each change as file, line, old id and new id, changes nothing on a second run, and
  refuses a decision that is not approved or has no `supersedes` clause. Review the diff before committing. It also
  renames a test function (or test name) in the sources whose name carries an old id in its lower-case spelling, with or
  without the `test_` prefix (`tc_d108_flag` becomes `tc_d110_flag`), and each place that cites the name, including the
  test names of a coverage row (`tc_d108_*`), outside the text of the decisions. A name whose new spelling already exists
  in the same file is not renamed; the report lists it. After the changes the report lists, for you to merge by hand,
  each coverage row of an id that now has two rows, and says that `check` reports them (`coverage-repeated`, `CX-D41`). A
  `Covers:` or `Builds On:` field that would now name `<id>` twice is merged into one entry at the place of the first (the
  points joined, each number once and in order; an entry with no points is the whole decision and absorbs the others),
  printed as the field as it was and as it is, with a reminder to reread the `Done when` and `Deliverables` of the
  implementation item (`TC-D140`). It leaves as written (holds back) a citation that carries a clause number, since no rule maps an old clause to a
  new one (`TC-D130`): a number right after the id (`TC-D33 (2)`, `(1), (2)`, `(1) to (3)`); numbers before it with `of`
  or `in` (`(2) of TC-D33`, `rule 4 of TC-D33`, which also holds every id of the run that follows); or a clause word
  (clause, part, step, rule, point, instruction, condition, item, section), `§` or an ordinal word (first to tenth,
  last, final) within 40 characters of the id in the same sentence, as a possible clause reference. In a run of ids the
  bare ones are repointed and the numbered one is kept. A held citation still names the superseded decision, so
  `source-superseded-ref` and `cites-superseded` report it until you correct it. The rule is a heuristic: a phrasing it
  does not recognise is repointed. The report lists the held citations under "Held citations" as one block per old id
  and number (`TC-D131`): the old clause text (read from the archived decision, or from `design.md`, by the markers
  `(1)`, `(2)` in sequence or an indented `1.` list), the numbered points of `<id>`, and under "Cited at" each file and
  line with its comment line (a text is cut at about 160 characters and the cut shows as `...`). When code cannot find
  the old clause, or `<id>` has no numbered points, the block says in capitals that code cannot extract it and that this
  is no sign the citation is correct: read `show <old id> --history` and `show <id>`, find the point that carries the
  meaning and correct the number, or cite the decision alone when it has no points. A citation held only as a possible
  clause reference is a block headed "possible clause reference": correct the number if the comment relies on part of
  the old decision, otherwise replace the id. It also searches the other text files that git lists (tracked, or
  untracked and not ignored) for the old ids of the `supersedes` clause, and lists under "Other files that name" each
  file that no scan read with its lines (at most 10, then a count of the rest), for you to correct by hand; it never edits
  them (`TC-D132`). A file with a NUL byte or over 1 MB, the Markdown files and the history, findings and rationale folders of the design folder (any other file there is searched), the generated outputs, the files that
  `[consolidate] ignore` names, the `[consolidate] history_files` (the root `CHANGELOG.md` by default, `TC-D135`) and a
  citation inside a history sentence are skipped. `check` has no finding for these
  files. The outstanding work (`TC-D133`) is computed from the repository, not from the edits of the run: the held
  citations, the other files, the coverage rows that hold `<id>` more than once and the test names not
  renamed, in that order, each list by relative path (with `/`), then line, then id, as plain strings, so a second run
  prints the same lists and no edits. The exit code is 0 when nothing is outstanding, 1 while items remain and 2 on an
  error. One run shows a batch of 5 items (a group of held citations, a file, a row or field, a test name; a group or
  file shows at most 10 places and says how many more): `--limit N` sets the number, `--all` shows every item, and
  `[consolidate] batch` sets the default. The first line of the report reads "SHOWING 5 OF 143 OUTSTANDING ITEMS; 138
  NOT SHOWN" with the count of each list, and the last line repeats it, says that the edits were applied and how many
  items need review before `build --strict` passes, and tells you to correct the shown items and run the command
  again. Only the report is limited: the first run repoints every bare id.
  The whole procedure (the steps before the command, what to do for each list of the report, what a comment of a
  non-design file says, the reading by hand and the finish) is the reference `consolidating.md`, which
  `dq-design skill --consolidate` prints (`TC-D134`); the first and last lines of the report name it.
- *Reading:* read the design through `show` and the other commands, and do not open `archive.md` unless asked.
- *The overview* leads to the archive (`OV-D59`). In the HTML copy of `design.md`, the text of a stub is a link to its
  entry in the copy of `archive.md`, which carries an anchor on each `## <id>` heading; a citation of an archived id
  links to the stub, as every id links to its definition. With the HTML page, `build` writes
  `design-overview-archive.html` next to it, listing every archived decision by layer and subsystem (its id, its tag,
  the superseding decision and a link to the full entry; it says so when there are none), and the count of superseded
  decisions in the table links to it. `STATUS.md` has a `[archive]` link beside a subsystem that has an `archive.md`,
  and the JSON has an `archive` key (the path, or `null`) on each subsystem, an added key that leaves its `"format"` at 3.
- *The approval guard* allows the body of a decision to move into `archive.md` only as an identical copy: the entry is
  the text the decision had at `HEAD`, character for character (its first line may carry the tag it had at `HEAD` or the
  tag of the stub). An entry that differs, a stub that is removed, a stub whose tag is edited and a decision that leaves
  the archive are `approved-text-changed` or `approved-removed` (`CX-D35`).
- *Findings:* `decision-unarchived` reports a superseded or replaced decision whose text is still in `design.md` (the fix is
  `dq-design archive`; a project that does not archive them baselines the finding), and `archive-orphan` reports an
  entry in `archive.md` whose stub is not in the `design.md` of the same folder, or whose stub is neither superseded nor replaced
  (`CX-D35`, `CX-D36`); `stub-without-entry` reports the opposite case, a stub in `design.md` whose `## <id>` entry is
  missing from the `archive.md` of the same folder (restore the entry from git, or the body into `design.md`;
  `CX-D37`). A citation of an archived id is not `dangling-ref`, and `cites-superseded` and the other checks
  read its status from the stub. `archive.md` is read like any other page: the heading of an entry is not a citation,
  and nothing is reported on an archived decision that was not reported before it was archived.

## The implementation file

`implementation.md` holds the plan, the status and the traceability, never a decision: it cites ids and the reader follows
them. If building shows that a decision is wrong, unclear or missing, the implementer records one of two things in
`design.md`, never both for the same gap: a proposed decision when there is an answer to recommend (the proposal is the
request for approval, so no question asks for it), or an open question when there is none. The implementer puts its id
in the implementation item's `Blocked By` and stops that implementation item; an implementation item is not marked `done` while a proposed decision stands behind
it. There is no "Deviations" section
(`implementation-deviations`). A worked file, with a done and a blocked implementation item, is
`examples/minimal/design/platform/example/implementation.md`.

````markdown
# <Subsystem name>: implementation

*Subsystem `PC` (control). Design: `design.md`. Implementation item IDs are `PC-I<n>`.*

*Status:* not started | in progress | done  (as of <date>)

## Seams

- *Needs:* ...
- *Offers:* ...

## Items

### example-PC-I1 Command model

Summary: example-PC-I1 Status: blocked Blocked By: example-PM-Q3 Desc: One command model serves the console and chat.

- *Covers:* `example-PC-D2`, `example-PC-D3`
- *Deliverables:*
  - Code: `core/src/command.rs`
  - Unit tests: `core/tests/pc_i1.rs` (`pc_d2_*`)
  - Api: rustdoc
  - Manual: `{{setting.manual}}/command.md`, or `generated`, or `none: <why>`
  - End-to-end: `<path>` or `none: <why>`
- *Done when:*
  - an observable outcome, checkable by a test or a command
- *Implementation Item Dependencies:* `example-PC-I0`, `example-PD-I2`
- *Builds On:* `example-PC-D1`, `example-PC-R1`
- *Evidence:* files or test run, once done; empty before
- *Known gaps:* (optional, see below)

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `example-PC-D1` | none | no code: statement of intent, realised by `example-PC-D2` |
| `example-PC-D2` | `example-PC-I1` | `pc_d2_*` |
````

What the checks read from it:

- **Header `*Status:*`**: `not started`, `in progress` or `done`. It must agree with the implementation items (`header-status`).
- **No Reading list**: a `## Reading list` section is no longer supported (`reading-list-unsupported`). Delete it; the
  ids it names are not moved anywhere. An implementer starts from Seams and the decisions the next implementation item covers.
- **No `Depends on items`**: the field was renamed `Implementation Item Dependencies` (`MI-D32`), and a bullet with the
  old name is reported (`depends-on-items-renamed`) and not read. Rename it; the ids stay as they are.
- **Coverage**: a row for every live (approved or proposed) decision of the subsystem, `none` or the implementation item that implements
  it, and the test-name prefix (`coverage-missing`, `coverage-unknown`, `coverage-unknown-implementation`, `coverage-row`,
  `coverage-mismatch`). A decision heads one row, which lists every implementation item that implements it (or `none`) and every test
  prefix; a decision that heads more than one row of a table is reported (`coverage-repeated`, `CX-D41`): merge the rows,
  with the implementation items joined by `, ` and each test prefix once, and reread the note of the merged row. `coverage-repeated` reads only the Coverage table, never a `Covers:` field. The `Covers:` or `Builds On:` field of an implementation item names a decision once; a repeat is `implementation-malformed` (`CX-D59`): name it once, with the points joined (`` `CX-D20` (2), `CX-D20` (3) `` becomes `` `CX-D20` (2, 3) ``), and reread the implementation item's `Done when` and `Deliverables`. `consolidate` merges a repeat that it makes itself (`TC-D140`). A project whose field already repeats an id names the decision once or baselines the finding. A row for another subsystem's decision is allowed. With `[checks] no_code_reason = true` a `none`
  row must say `no code: <reason>` (`coverage-none-reason`; off by default). A `dropped` implementation item is out of coverage: it need
  not be listed, and a row that lists only dropped implementation items counts as a row with no implementation item, so it needs the same `no code:
  <reason>`. An implementation item may cover a decision of another subsystem (`example-PD-I4` implements `example-PM-D6`); that subsystem's table
  lists it or not.
- **Covers**: the decisions an implementation item implements, each optionally with the points it takes (`CX-D20 (2, 3)`; a bare id is the whole decision, `MI-D60`, `MI-D61`); they must exist, not be superseded, the points must exist (`decision-point-unknown`), and a `done` implementation item may not cover a
  decision that is still proposed (`covers-unknown`, `covers-superseded`, `done-covers-proposed`). A `done` implementation item whose
  decision depends on a still-open question is reported (`done-open-question`). A decision covered in the table must be
  in the implementation item's `Covers` and the reverse (`coverage-mismatch`). A `dropped` implementation item's `Covers` is not checked by any of
  these.
- **Implementation Item Dependencies**: the permanent list of the implementation items an implementation item is built on; ids must exist, may not form a circle, and an
  unfinished one must also be in `Blocked By` (`depends-unknown`, `depends-cycle`, `depends-unfinished`). It is not
  edited when those implementation items finish. The build order of the subsystems shown in the overview is derived from it.
- **Builds On** (`MI-D34`): the permanent list of ids of any kind (decision, question, research topic, implementation
  item, change, goal) that an implementation item rests on without covering them or waiting for them. It is not edited
  when they finish, it is never read for readiness or ordering, so an unfinished id there blocks nothing, and a goal
  that needs the implementation item pulls the ids in (as links that are not hard: an excluded one is left out
  silently). An id of another project (`example-PC-D1` form) may stand there. Which field to use: `Covers:` for the
  decisions the implementation item implements, `Blocked By` for ids that are unfinished and in the way,
  `Implementation Item Dependencies` for the implementation items it is built on, `Builds On` for any other id it rests on.
  An id that does not exist is reported (`builds-on-unknown`), and so is one that is dropped, superseded or rejected
  (`builds-on-retired`; review whether the implementation item still rests on it). Neither blocks anything. An id of
  another kind, or a word that is no id, in `Implementation Item Dependencies` is reported too
  (`depends-wrong-kind`): move the id to `Builds On` (`CX-D28`).
- **Evidence** (and **Deliverables**): a `done` or `dropped` implementation item has a non-empty Evidence (`implementation-evidence`). For a `done`
  implementation item, a file named in backticks in Evidence or Deliverables must exist (`evidence-missing-path`,
  `deliverable-missing-path`): a path starting at a top-level entry of the repository must be exactly there, a bare or
  partial one must match the end of some file; patterns, type paths, operating-system paths and build output are not
  checked. `[evidence]` says which extensions make a bare token a path and which folders are not checked.
- **Manual** (a Deliverables line, checked under `[checks] manual`): see "Manual pages".
- **Known gaps**: see below.

### The Summary line

Every implementation item has exactly one, on its own line directly under its heading, no bullet, on a single line:

```
Summary: <id> Status: <status> Blocked By: <blocked_items> Desc: <description>
```

The line is closed (`MI-D44`, `CX-D34`): one space between the parts, in this order only, and a non-empty `Desc:`.

- `<id>` is the implementation item's own id.
- `<status>` is `todo`, `blocked`, `in progress`, `done`, `dropped` or `superseded`, bare: `in progress` is the one word with a space, and
  `blocked-ish` or `done by bob` are not words.
- `<blocked_items>` is a list separated by `, ` or ` and `: each entry an id (`example-KC-Q4`, `example-KC-I2`), plain or in backticks, or a
  bare subsystem prefix (`TS`) when no implementation item of it exists yet. Empty is written as nothing: `Blocked By: Desc: ...`
  (not `none`, not `nothing`, and no final period). It keeps its column and does not take the `; by <ids>` clause of the other kinds.
- `<description>` is a one-sentence outcome. It never contains `Status:` or `Blocked By:`.

The heading is `### <id> <title>`, one space each side of the id and a non-empty title. A field is `- *Name:* text`, once per
implementation item, and the names are closed: `Covers`, `Deliverables`, `Done when`, `Implementation Item Dependencies`, `Builds On`,
`Evidence`, `Known gaps`, `Manual` and `Superseded By` (there is no setting to add one; `Superseded By` holds one implementation item id and goes with the status `superseded`, `MI-D68`). `Covers` holds decision ids, each optionally followed by
its points (`CX-D20 (2, 3)`, a parenthetical of numbers only; a bare id implements the whole decision, `MI-D60`, `MI-D61`), or is `none (<reason>)` for an implementation item that covers no decision on purpose (`MI-D47`; a
bare `none` is rejected, and the implementation item is then `ready to start`); `Implementation Item Dependencies` holds implementation item ids only and `Builds On` ids of any kind (a decision's with its points); each is a
list separated by `, ` or ` and `, empty when it has nothing, with no `none`, no range and no final period, and names an id once. `Done when`,
`Deliverables` and `Known gaps` keep their free text. What part of a decision an implementation item takes is written in its `Done when` bullets, each beginning with the reference (`CX-D20 (2)`), or left out when the points say it. The Coverage table takes no points and `coverage-mismatch` compares ids only. A line that breaks any of this is `implementation-malformed`, one finding per
line with every reason, each naming the rule and the fix. It is an ordinary kind of the ratchet, so a project baselines it
until the Migration Step `tag-spellings` of `dq-design init` rewrites what it can: a final period of a list, `nothing` or `none` as the empty list, and one
space between the parts of a Summary line. Every other rejected line is listed with its file, line and reason for a person.
An implementation item whose Summary line is malformed keeps its heading registered, so text that cites it is not dangling, and is not
counted.

| Status | `Blocked By` |
|---|---|
| `todo` | empty: ready to implement |
| `blocked` | not empty |
| `in progress` | empty while work goes on; not empty if work found a new dependency |
| `done` | empty; code, tests and docs exist (see Evidence) |
| `dropped` | empty; the reason goes in Evidence |
| `superseded` | empty; a `done` implementation item later replaced by the one in `Superseded By` |

An entry clears when an implementation item is `done`, a question or research topic is done, a decision is approved, or a bare
subsystem gets the implementation item that provides what is needed (the entry is then replaced by that id). An entry that names an id
that does not exist, or one already finished, is reported (`blocked-by-unknown`, `-finished`, `-deferred`, `-cycle`, `-self`; also for the tag `blocked; by`, `CX-D29`). A wrong number
of Summary lines, one not directly under the heading, or one naming another id is `implementation-summary`; every other break of the
grammar above is `implementation-malformed`. To find the work, use
the read-only `dq-design ready` (see "Querying ready work" below).

### Querying ready work

`dq-design ready` reads the parsed design tree without writing any file and prints a versioned count header followed by
one line per item:

- **Combined default view**: with no mode flag, prints a single compact overview covering ready items, blocked items,
  waiting items, and `open` changes (one line per change: id, scope, title) under a summary header, so one command
  answers "what's next?".
- **Ready (`--ready`)**: unfinished `todo` / `in progress` implementation items whose `Blocked By` entries are all
  finished, plus `todo` research topics. Ready `todo` implementation items are split into `ready to refine` (missing or empty `Covers:`, or
  covering a `*(proposed)*` decision; `Covers: none (<reason>)` has no precondition left) and `ready to start` (design preconditions met). Unknown ids and bare subsystem
  prefixes in `Blocked By` fail closed (blocking); already-finished entries do not block readiness and are reported as
  stale.
- **Blocked decisions, questions, research topics and changes**: one tagged `blocked; by <ids>` (a change `Status: blocked by <ids>`,
  `MI-D35`) is not listed as a proposed decision to approve, a todo question to answer, ready research or an open change to pick.
  `--blocked` lists it with each blocker's kind and live state, `--next` and `--order` follow its blockers, and `show` prints
  `blocked by ...`. Once every blocker is finished it is listed again as what it was.
- **Deferred records that can be revisited**: a record tagged `deferred; until <ids>` (a change `Status: deferred; until <ids>`,
  `MI-D56`) is listed under `Revisit` in the combined view once every record it names has left `deferred`, with each named
  record and its live state (`--json`: `sections.revisit`, `counts.revisit`, and `until` on each row). It is in no other list;
  while a named record is still deferred, or the tag is a bare `deferred`, it is listed nowhere. A change does not count a
  `deferred` record in its `Spawned:` (`MI-D57`): `ready --target` leaves it out of `done/total`, the lists and the next
  ready id, a change whose other spawned work is finished is offered for closing, and the record counts again as soon as it
  is no longer `deferred`.
- **Modes and guidance**: `--ready` (ready items only), `--blocked` (complement with per-blocker kind and live state),
  `--waiting` (proposed decisions to approve, todo questions to answer, stale or
  proposed-covering `in progress` implementation items to review, and `accepted` changes whose `Spawned:` work is all finished without
  an `Outcome:` to close), `--next` (one item: the first of waiting, in progress, ready to start, ready to refine, open change, blocked), `--order` (dependency waves from
  `Implementation Item Dependencies`), `--tracks` (by subsystem), `--ai` (compact text: one `AI Guidance:` line, then a flat `- ` list
  without headings, subsystems or wave; `--json` carries top-level `"ai": {"state", "summary",
  "next_steps"}` and `counts.waiting_by_action`), `--explain` (full derivation of blockers,
  refinement, wave, score and unblocks), `--worktrees` (checkout branch/worktree and sibling worktree `in progress`
  markers without merging state), `--since <ref|date>` (readiness and status delta since a git ref or date).
- **Goals**: within a wave, work needed by more active goals comes first (see "Goals"), and `--target <goal id>`
  limits the list to what one goal needs.
- **Filters and outputs**: `--layer`, `--subsystem`, `--kind` (`decision`, `question`, `research`, `implementation`, `change` or `goal`; the `kind` of an implementation item in the output is `implementation`), `--status`, `--target <id>` (upstream subtree of an implementation item,
  decision or change, with `Spawned:` `done/total` progress for a change), `--ids`, `--field <name>`, `--limit <n>` (a per-section cap), `--all` (no row budgets), and
  `--json` (a versioned query JSON shape starting with `"format": 1` and `"version"`; combined JSON is
  uncapped by default and adds `sections_meta` with `total`, `shown` and `truncated` per section).
- **Bounded combined view**: combined text output shows at most 10 `Ready`, 10 `Open changes`, 3 `Blocked` and 3
  `Waiting` rows, with `N of M` headers, `... N more (<command>)` lines and, for `Waiting`, the action counts.
- **Subsystem state**: the combined view ends with a `Subsystems` list (at most 10 rows unless `--all` or `--limit`): each subsystem's percent done and open counts; `--json` carries it under `subsystem_state`.

### Known gaps

What an implementation item leaves unfinished on purpose (a stand-in, a hook nothing calls yet). Not a place for departures from the
design. One bullet per gap, each ending in what follows it up, so a gap on a `done` implementation item is not lost:

- `[tracked: example-PC-I9]`: the implementation item, question, proposed decision or change that closes it (more than one is fine);
- `[accepted: <reason>]`: nobody will close it, and why.

Findings: `gap-untracked` (neither marker, an empty reason, or no id), `gap-target-unknown`, `gap-target-finished` (every
target is already done or settled: close the gap by deleting the bullet, or track what is left), `gap-target-self`.
Switch the group off with `[checks] known_gaps = false`.

## Changes

A change is a request from outside the design that the design must answer: an idea someone records, or (later) a
ticket from an issue tracker. It is the reason questions, decisions, research and implementation items exist; it does
not replace them. Changes are numbered for the whole project, with the project prefix (`[ids] project_prefix`, default
`P`) and the change letter `C`: `P-C12`. The id never changes, so the scope of a change is a
field and not part of the id: an idea that starts project-wide and narrows to one subsystem keeps its number.

Each change is one file in the changes folder (`[changes] folder`, here `{{setting.changes}}/`), named
`<id>-<slug>.md` like every one-item file: `P-C12-plugin-support.md`. It is filed by the year of its `Created:` date,
`changes/2026/P-C12-plugin-support.md`, or, when it was imported from a tracker, one folder deeper:
`changes/2026/jira/P-C12-plugin-support.md`. The path is fixed for the life of the change: a change that closes does
not move, because it is a record. A `README.md` in the changes folder is not a change.

```markdown
# P-C12 Plugin support

Summary: P-C12 Status: accepted Scope: PC Desc: Third parties can add commands.

- *Created:* 2026-12-03
- *Source:* jira:APP-1234
- *Spawned:* `example-PC-Q4`, `example-PC-D9`, `example-PX-R2`
- *Outcome:* (once closed: what was done, or why not)

Free text: the request, its background, the discussion.
```

- **Summary line**: exactly one, directly under the heading, naming the heading's id. `Desc:` is a one-sentence outcome.
- **Scope**: `project`, a layer letter (`P`) or a subsystem prefix (`PC`).
- **Status**:

| Status | Meaning |
|---|---|
| `open` | raised; nobody has looked at it |
| `accepted` | taken on; design work is spawned and named in `Spawned` |
| `deferred` | not now |
| `deferred; until P-Cn` | not now; the ids say what brings it back (`MI-D56`); it does not wait, and a change does not count it in its `Spawned:` (`MI-D57`) |
| `blocked; by XX-In, XX-Qn` | waits on the ids it names, of any kind; `deferred until` and `blocked by` (no `;`) are old spellings and are rejected |
| `done` | everything it spawned is finished; `Outcome` says what was done |
| `rejected` | not done; `Outcome` says why |
| `superseded; by P-Cn` | replaced by exactly one other change (a duplicate); `Outcome` says why; `folded into` is the old spelling and is rejected |

- **Created**: `YYYY-MM-DD`, the day the change was raised or imported. It is on every change: a local idea has a date
  too, and it decides the year folder. The two must agree (`change-created`).
- **Source**: `<tracker>:<key>` (`jira:APP-1234`) for a change imported from a tracker, absent or `none` for one raised
  inside the project. It is present exactly when the file sits in a `<tracker>` folder, and the tracker must match that
  folder (`change-source`).
- **Spawned**: the ids that answer this change—items created for it as well as pre-existing items that already cover
  part of it (any kind, other changes too). An `open` change may already name existing items in `Spawned` before it is
  accepted. The links live on the change, so no other item needs a field for it. A change file may name an item that was
  superseded or closed since: it is a record.
- **Questions to settle when accepted**: every change has a `## Questions to settle when accepted` section, whatever
  its status; a change with no questions says `None.` there. The questions are a plain numbered list, not separate `-Q`
  design record items, because a change can come from an outside source. A question may start, after its number, with a
  `*(done; by <id>)*` tag naming one or several decisions, implementation items or questions that answer it (the ids may be in
  backticks), as in `1. *(done; by example-PC-D9)* Which formats?`.

Findings (the group `[checks] changes`, on by default): `change-summary` (no heading, not one Summary line, not directly
under the heading, or naming another id), `change-scope` (the scope is not the project, a layer or a subsystem),
`change-file-name` (the file is not `<id>-<slug>.md`, with the heading's id and a lowercase ASCII hyphen-separated
slug), `change-created` (no `Created:` date, one that is not a date, or a year folder other than the one the date
names), `change-source` (`Source:` and the source folder disagree), `change-unfinished` (a `done` change spawned
something that is not finished and not `deferred`, `CX-D54`), `change-nothing-spawned` (an `accepted` or `done` change names nothing in
`Spawned`), `change-questions-missing` (no `## Questions to settle when accepted` section, in any status),
`change-question-untagged` (an `accepted` or `done` change has a question with no `*(done; by ...)*` tag; `open`,
`deferred` and `rejected` changes need none), `change-question-ref` (a tag names an id that does not exist or whose
status is not allowed: an `accepted` change allows a decision that is proposed or approved, an implementation item that is not dropped,
or a question in any state; a `done` change allows an approved decision, a `done` implementation item or a `done` question, and a question or decision that is `deferred` (`CX-D55`); a
superseded decision is rejected, except in a `done` change when following `superseded by` from it, through any number of steps, reaches an approved decision (`CX-D43`); a tag that is present is checked in every status),
`change-outcome` (a `done`, `rejected` or `superseded` change with an empty `Outcome`), `change-malformed` (the Summary
line, a field or the heading breaks the closed grammar, with every reason; it replaces `change-folded`). A change id that
does not exist is a `dangling-ref` wherever it is cited, and a gap in the numbers an `id-gap`. A duplicate id is a
problem.

The Summary line, the fields and the heading of a change are closed, as the first line of a decision is (`MI-D43`): one
space between the parts, in the order `Summary: <id> Status: <word>[; <clause>]* Scope: <scope> Desc: <text>`; the words
`open`, `accepted`, `deferred`, `done`, `rejected`, `blocked` (needs `; by <ids>`) and `superseded` (needs `; by <change
id>`), no other word taking a clause; the fields `Created`, `Source`, `Spawned` and `Outcome`, each `- *Name:* text`
once; `Spawned` holding ids only (no range, no prose). `Outcome` is required on a `done`, `rejected` or `superseded`
change. A line that starts `Summary:` and is not read is reported, not the whole file called unreadable.

`build` also writes `<docs>/changes.md`, the index of every change grouped by year and then status, each id
linking to its file. It is generated like `STATUS.md` and never edited by hand; one that is missing or out of date is
`changes-stale`.

`build` prints the files it wrote as one line; `--verbose` lists them (`TC-D72`).

In the overview, the Changes columns come first. A change counts in its own row and rolls up into the layer and top
rows above it; rollup rows show plain totals (slightly offset left from center in HTML, without the yellow highlight),
and whenever the project or a layer has changes scoped directly to itself, an indented sub-row appears immediately
beneath it showing those local change counts. In HTML, every non-zero Changes count is interactive: local rows
(subsystems and project-/layer-scoped sub-rows) expand an inline list across all five change columns, while rollup
totals link to the rendered `changes.md` index. The
open, accepted and blocked changes are listed below the table, headed "Changes: open, accepted and blocked"; a blocked change shows `blocked` in the status column and starts its description with `Blocked on <id>, <id> and <id>.` (`OV-D71`). The deferred changes,
questions, research topics and decisions each have an HTML page of their own next to the overview
(`design-overview-deferred-changes.html`, `-questions`, `-research`, `-decisions`), grouped by layer and subsystem;
the "later" column headers (and the non-change rollup "later" counts) link to them. `STATUS.md` does not list deferred items.
An entry of those pages whose tag has the clause shows "until `XX-Qn`" with each id linked and its current status, and
"can be revisited" when every record it names has left `deferred` (`OV-D68`); the entries that can be revisited come
first in their group. A line "To revisit:" below the table of the HTML page and of `STATUS.md` lists those records, and
is absent when there are none. A `deferred` id in the `Spawned:` of a change is neither done nor pending: the Spawned
column leaves it out, and so does the count of the progress strip (`changes.md` still lists every id).

The Questions group has four columns, in this order: `done`, `todo`, `later` and `superseded` (`OV-D51`), in the HTML,
the Markdown and the JSON (`q_done`, `q_todo`, `q_deferred`, `q_superseded`). A `dropped` question counts in `done`, and a
`blocked` one is counted out of `todo`. The keys `q_open` and `q_settled` of the JSON were renamed, so its `"format"`
number is 2.

The overview links to HTML copies of the Markdown files of the docs folder, which `build` writes next to the page. A
`CHANGELOG.md` at the repository root gets a copy too (only that name and place count): its ids link to their
definitions, a relative link to it from a doc opens the copy, and the overview has a "Changelog" link under its title.
The goal files are among the copies, like the change files: a change or a goal is one whole file, so an id of
either links to its file with no `#<id>` anchor, in the copies, on the pages and into another project's checkout
(`CX-D47`).

## Goals

A goal is an outcome to finish, such as a minimum viable product. It names only its end points; what it needs is
computed from the links. An open-ended theme is not a goal. Several goals may be active at once. Goals are numbered
for the whole project, with the project prefix and the goal letter `G`: `P-G1`.

Each goal is one file directly in the goals folder (`[goals] folder`, here `{{setting.goals}}/`), named
`<id>-<slug>.md`. A `README.md` there is not a goal.

```markdown
# P-G1 First usable release

Summary: P-G1 Status: active Desc: A user can do the one thing end to end.

- *Created:* 2026-12-13
- *Needs:* `example-PC-I4`, `example-PM-D2`, `P-C12`
- *Excludes:* `example-PC-I7`
- *Done when:* (what a person checks)
- *Outcome:* (once closed)
```

The statuses are `planned`, `active`, `done` and `dropped`. Only a person marks a
goal `done`: that nothing is left does not show that `Done when:` is met.

What a goal needs, starting from `Needs:`:

- an implementation item pulls in its `Implementation Item Dependencies`, `Blocked By` and the decisions it covers, and its
  `Builds On` ids as links that are not hard (`MI-D34`);
- a decision pulls in the implementation items that cover it when `Needs:`, or a change or question named there, leads to it, and
  not when it is reached from an implementation item's `Covers:` or `Blocked By`; a superseded one pulls in its successor;
- a question pulls in what answers it (the decisions of `done; by` or `todo; proposed by`, or the question that
  replaced it with `superseded; by`), never what it blocks; a research topic pulls in nothing;
- a change pulls in what it spawned (a superseded one, the change that superseded it);
- a goal pulls in what it needs, with its own exclusions; a `done` one is a single finished member and is not
  followed.

Dropped and rejected work reached through a link is skipped; named in `Needs:`, it counts as finished. `Excludes:`
leaves out an id that is one choice among several (something a goal or change lists, or one of the implementation items covering a
decision). An excluded id that something needed depends on stays in the goal.

`ready --target P-G1` limits the list to the goal and shows its progress (finished members out of all) and next
item. In `ready`, work needed by more active goals comes first within a dependency wave.

`ready` also lists every planned and active goal with its progress, its next ready item and the todo questions and
proposed decisions holding it up, and puts a goal with nothing left under what waits on a person (`close`).
`STATUS.md` and the HTML overview have a section of the planned and active goals, and `build` writes
`<docs>/goals.md`, the index of every goal by status, never edited by hand; an out-of-date one is `goals-stale`.
The index gives no count for a `done` goal.
A project with no goal has none of the three.

Findings (the group `[checks] goals`, on by default):

- `goal-summary`: no `# P-G1 Title` heading, not one `Summary:` line, one that is not directly under the heading, or one
  that names another goal;
- `goal-file-name`: a file that is not `<id>-<slug>.md`, or one in a folder under the goals folder, which is not read;
- `goal-created`: no `Created:` date as `YYYY-MM-DD`;
- `goal-malformed`: the Summary line, a field or the heading of a goal breaks the closed grammar (`MI-D43`): the words
  are `planned`, `active`, `done` and `dropped`, bare (a goal is never `blocked`; its `Needs:` says what it waits on),
  the fields are `Created`, `Needs`, `Excludes`, `Done when` and `Outcome`, and `Outcome` is required on a `done` or
  `dropped` goal;
- `goal-incomplete`: an active goal whose `Needs:` names nothing, or with no `Done when:`;
- `goal-cycle`: goals that need each other in a circle;
- `goal-excluded-needed`: an excluded id that something needed depends on, in a goal that is planned, active or newly
  `done`;
- `goal-needs-deferred`: an active goal that needs a deferred decision, question, research topic or change, however it
  is reached;
- `goal-needs-dead`: an active goal whose own `Needs:` names dropped or rejected work;
- `goal-done-unfinished`: a newly `done` goal with something it needs not finished;
- `goals-stale`: `<docs>/goals.md` is out of date.

A `done` goal is checked as it is closed, not ever after: it is newly `done` while it is `done` in the working tree
and not yet at git `HEAD`, so work written later cannot make it fail. Neither finding of such a goal can be written
to the baseline.

A finding about something reached through links shows the chain, such as `P-G1 -> example-PC-I4 -> example-PC-I2`. A
goal file that names an unknown id is a `dangling-ref`, and goal ids take part in `id-gap`. An unknown goal id is
reported only in a goal file, so other pages may write one as an example.

## Manual pages

Checked under `[checks] manual` (on by default; switch it off if the project keeps no user manual in the repository). Each
implementation item that is not dropped names the manual page it changes in its `Manual:` line: a page under the `[manual] folder`, `generated`, or
`none: <why>` (`implementation-manual`; a `done` implementation item's page must exist). A page starts with a comment naming what it covers:

```
<!-- {{setting.covers}}: example-PC-I1, example-PC-I4 -->
```

(the keyword is `[manual] covers_keyword`). A page with no such block is `manual-no-covers`; one that covers an id that
does not exist or is dropped is `manual-covers-unknown`; one that covers an implementation item not yet done is a `manual-early`
warning; a `done` implementation item whose page does not list it is `manual-covers-missing`. A page that is a placeholder carries the
`[manual] stub_marker` (`<!-- stub -->`); a `done` implementation item whose page still carries it is `manual-stub`. Covers blocks and
stub markers inside Markdown fenced code blocks or inline code spans are ignored so quoted examples are not taken for
the page's own, and ids in a covers block whose prefix is not a subsystem of the project are skipped.

## Traceability: code points back at the design

- A test is named after the decision it tests, in the project's case style: `pc_d5_pipe_denies_second_instance`. The rule
  is `[source] test_name` (default: the lower-cased prefix and `_d<number>_`, optionally after `test_`, so
  `test_pc_d5_...` counts too and a Coverage cell's `pc_d5_*` finds it).
- Code that exists because of a decision carries a comment with its id (`// example-PC-D5`, `# example-PC-D5`).
- Only the folders in `[source] roots` and the languages in `[source] languages` are scanned (adapters: rust, python, wit,
  java). What counts as a test is the language's own rule: a Rust `fn` under a `#[test]`-like attribute, a Java method
  under `@Test`, a Python `def` whose name matches one of the glob patterns in `[source] python_tests` (default
  `["test_*"]`); WIT holds ids only.

Findings: `source-unknown-ref` (an id in a comment, doc comment or function name does not exist),
`source-superseded-ref` (it is superseded, unless the sentence talks about the replacement), `test-not-a-test` (a
function named after a decision is not a test, so it would satisfy a Coverage row without testing anything),
`test-ignored` (a test is skipped with no reason: `#[ignore]` bare is a finding, `#[ignore = "needs root"]` is not; Java
`@Disabled` likewise), `coverage-tests` (a Coverage row of a `done` implementation item names a test prefix that matches no test).
The group is `[checks] source`.

## Cross-references

- `dangling-ref`: text names an id that does not exist.
- `decision-unarchived`, `archive-orphan`: a superseded or replaced decision whose text is still in `design.md`, and an entry of
  `archive.md` with no superseded or replaced stub in the `design.md` of the same folder (see "The archive of superseded
  decisions").
- `stub-without-entry`: a stub (`Archived: see archive.md.`) in `design.md` with no `## <id>` entry in the `archive.md`
  of the same folder.
- `cites-superseded`, `cites-closed`: text cites a superseded decision, or a dropped or superseded question, outside a
  sentence about replacement (words like "supersedes", "replaced", "formerly"). `cites-superseded` skips the text of
  `archive.md` (`CX-D40`): an entry is the text as it was when the decision was superseded, and `consolidate` leaves it
  alone. It also skips a findings file under a `research/` folder (`CX-D42`), which records an investigation as it was;
  a research topic line in a `design.md` is checked as before. A file under a `rationale/` folder is skipped the same
  way (`CX-D51`): it records why a rule was chosen as it was then, and `consolidate` leaves it alone.
- `rationale-orphan`, `rationale-missing` (group `[checks] rationale`, on by default, `CX-D48`): a file in a
  `rationale/` folder whose name is not `<id>.md` of an existing decision of that subsystem, or whose decision's tag
  does not say `rationale`; and a decision whose tag says `rationale` and that has no file. Each message names the
  fix: the `git mv` target, the clause to add or the file to write.
- `decision-too-long` (`CX-D49`): a decision longer than `[checks] decision_max_chars` characters (default 1400,
  about 12 lines of 120 columns). The count is the text of the decision from its first line to the line before the
  next design record item, each line trimmed and the lines joined by one space, so a decision counts the same wrapped or on one
  line; blank lines add nothing. A superseded stub never fires. It is an ordinary finding that the baseline holds:
  keep the rule and move the reasons to `rationale/<id>.md`. The count starts after the title (`CX-D52`), so titling a
  decision never makes it too long.
- `title-missing`, `title-too-long` (group `[checks] titles`, on by default, `CX-D52`, `CX-D53`): a decision, question
  or research topic whose text does not start with a bold lead-in ending in a full stop (`**Title.** The rule`), and a
  title longer than 80 characters, counted over the text between the bold markers with its full stop (the stub words of
  a superseded decision never count). A project whose records are not titled yet sets `titles = false` in `[checks]`
  until they are.
- `decision-multiple-lists` (`CX-D50`): a decision with more than one numbered list, that is two or more indented
  lines that begin `1. ` (a second list, or a list nested in an item). Merge the points into one list or move them to
  `rationale/<id>.md`. A list that starts at another number, and a `1.` in the middle of a line, are not counted.
- `settled-superseded`, `settled-unapproved`, `settled-wrong-kind`, `settled-no-settler`, `open-proposed-stale`: a
  question's `done; by` / `todo; proposed by` does not name a live decision of the right status. The kinds keep their names: a decision settles a question, which is then `done`.
- `layer-direction`: a design that depends on a subsystem in a later layer needs an edge in the README diagram
  (`readme-format.md`).
- `prefix-layer`: a subsystem prefix in the README does not start with its parent layer's letter.
- `folder-unlisted`: a `design.md` in a folder that is in no README table (`[layout] unlisted_dirs` exempts some).
- The README's structure (group `readme`, `[checks] readme = false` switches them off): `readme-no-layer` (no layer
  heading), `readme-layer-heading` (a level-2 heading over a subsystem table that is not `## <LETTER>: <Name>`),
  `readme-layer-duplicate` (a layer letter used twice), `readme-row-duplicate` (a prefix or a folder in two rows),
  `readme-row-malformed` (a row that nearly matches and is skipped), `readme-row-before-layer` (a subsystem row above
  the first layer heading) and `readme-folder-missing` (a row whose folder has no design file). Prose, other tables
  and fenced examples are not read as rows.
- `line-endings`: a file with CRLF. `status-stale`: the generated Markdown overview is out of date.

## Findings, the baseline and the ratchet

Every run prints `check[kind]: message` lines on stderr. `--strict` fails (exit 1) on any finding the baseline does not
allow. The baseline (`[output] baseline`, here `{{setting.baseline}}`) lists the findings that already existed
when the tool was adopted: a finding is identified by its kind and the *subjects* of its message (item ids, test names,
file paths without `:line`), so editing a line above it or rewording a message does not make it new. `--strict` fails
on any finding not in the file, and on any entry in it that is no longer found (`--update-baseline` removes it). The file
only shrinks: `--update-baseline` refuses to add an entry without `--allow-new`, which an automated implementer never
passes. Fix a finding rather than baselining it. An approval-guard finding is never baselined.

`check` and `build` also print a baseline-growth notice (`CR-D5`): when the baseline file has lines that git `HEAD` does
not, they list them under a heading that says by how many entries the file grew, before the `Next:` line. The notice is
not a finding; it never changes the findings, the JSON or the exit status. Nothing is printed when the file is unchanged,
shrank, is new in the repository, or there is no git repository or `HEAD`.

`dq-design init` asks before it writes (`TC-D32`). Each run reads the answers on the command line (`--name`, `--docs`, `--layer`, `--layer-name`, `--subsystem`, `--subsystem-name`, `--install-for`, `--instruction-file`, `--hooks` or `--no-hooks`, `--agent-hooks` or `--no-agent-hooks`) and, in a project that already has a `dq-design.toml`, the answers the project holds. While any is missing it writes nothing, prints the questions still open with their defaults, what they affect and their options, and exits 2. A default is shown but is not an answer. A question that depends on an earlier answer (the subsystem prefix depends on the layer letter) is asked once that answer is known. A wrong value is asked again with the reason. `--yes` takes the default for every question that has no answer yet, and `--json` prints the open questions as data. Every answer is stored in an `[init]` table of `dq-design.toml`, one key per question id, each a string, so a project that has been through `init` supplies its answers on the next run. For each question the command line comes first, then what the project's files hold (the name and docs folder in `[project]`, the first layer and subsystem in the README table, the real instruction file, the hook file), then the stored answer; when the files and the stored answer disagree, the files win, so a hand edit of the README is not undone. `init` therefore asks only the questions that have no answer, such as one that a newer release added, and a project from before the table existed is asked only what leaves no trace in its files (the agents to install for, a "no" to the hook). A command-line answer that differs from the project's replaces the stored one and `init` says so in one line; it never rewrites an existing file, so a change to `[project]` is made by editing it. When every answer is found, `init` writes the project and exits 0, but only when an AI agent runs it, as `calling_agent` of `TC-D21` finds (`TC-D31`). Any other caller still goes through the whole loop; when every answer is given it writes nothing, prints a message to run `init` from its AI agent and the full command with every answer plus `--force-human`, and exits 1. `--force-human` skips the test, for a person, a script, CI or the tests, and does not skip the questions; `--yes` does not override the test.

`init` writes the starter examples and the instruction section only when the project does not already have what they show (`TC-D33`). The example change is written only when the project has no change, meaning no `.md` file under the changes folder in any year folder. The example design layer (the starter layer and subsystem row in the README, and the subsystem's `design.md`) is written only when the project has no design document, meaning no `design.md` or `implementation.md` under the docs folder and no subsystem row in the README table; a project that has documents but no README gets a README with its explanation and no starter layer. Both are judged on every run from what the project has, so a project that has deleted all of its changes gets the example change again, as it gets back any file `init` defines. The real instruction file counts as having the section when it has the `<!-- dq-design:begin -->` and `<!-- dq-design:end -->` markers, or when it names the `dq-design` skill; in the second case `init` adds nothing and prints one line naming the file and the markers to put round the text. A run with the same version, the same effective answers and no other change to the project changes nothing.

`dq-design init --hooks` writes `.githooks/pre-commit` (`TC-D29`), a POSIX `sh` script that runs `check --strict` when the
commit stages a file under the docs folder, the baseline file or `dq-design.toml`. It is generated from the settings of
the project, so after moving the docs folder or the baseline, delete it and run `init --hooks` again. A hook file that
exists is kept, and the lines to add to it are printed. `init` prints `git config core.hooksPath .githooks`, to run once
per clone, and never runs it.

`dq-design init --agent-hooks` writes the notification hooks of the agents in `--install-for` (`TC-D55`); see "Agent
hooks" under "Notification targets".

A kind can be turned off alone (`[checks] disable_kinds`) or as a group (`[checks] approval_guard`, `manual`, `source`,
`known_gaps`, `layout`, `changes`, `goals`, `readme`, `no_code_reason`, `modifications`). `--show-config` prints the effective settings.

The finding kinds that said "item" were renamed (`TC-D137`): `item-malformed`, `item-summary`, `item-deviations`,
`item-evidence`, `item-manual`, `coverage-unknown-item` and `item-line-malformed` are now `implementation-malformed`,
`implementation-summary`, `implementation-deviations`, `implementation-evidence`, `implementation-manual`,
`coverage-unknown-implementation` and `design-record-malformed`. The old names are aliases (`TC-D138`): a baseline line
or a `[checks] disable_kinds` entry that names an old kind is read as the new kind, so a project need not edit either.
Findings are printed and written under the new name only, `baseline update` rewrites the baseline with the new names,
and `--show-config` prints the new name. The aliases stay until a later decision removes them.

### Reading one id (`show`)

`dq-design show <id> [<id>...]` prints each id's definition (`TC-D77`), read-only, under a header
`== ID (kind, status); file:first-last ==`: a bullet to the next one, an implementation item with its `Coverage` rows, a change or goal
whole. It follows forward: an implementation item prints the decisions it `Covers`, and a decision `superseded by` or `modified by`
another prints that one too, once each, the header saying why (`covered by`, `supersedes`, `modifies`). It also follows
a decision back to the decisions it `modifies` (`TC-D82`), printed in full after it under `modified by <id>`, since a
decision written as a change to older ones cannot be read without the parts that still stand; every chain is followed to
its end and a cycle stops where it comes back. Plain citations in the text are not followed. `--no-follow`
stops all of that, `--brief` prints the heading and first paragraph, `--json` prints JSON. A superseded decision prints
as its first line only, whether its body is archived or not, even when it was only followed to (the chain to the live decision is kept, `TC-D109`); `--history` (also on `ready`,
`TC-D107`) prints the whole text, from `archive.md` when it is archived. A decision whose tag says `rationale` is
followed by a `Rationale: <path>` line (the path relative to the project root, `TC-D117`); `--rationale` prints the file
as well, and `--json` gives the entry a `rationale` key (the path) and, with the flag, `rationale_text`. `ready` prints
no rationale. An unknown id is an error and exit 1,
the others still print. `ready --ai --next` ends with a `read it with: dq-design show <id>` hint.

### The size of what an agent reads (`measure`)

`dq-design measure` prints the size in bytes of each output an AI agent reads (`build --strict`, `check`, `skill`,
`skill --implement`, `skill --implement --worktrees`, `ready --ai`, `ready --next --ai`, `ready --json`, each
`skill --reference` file), then the five scenarios of `P-C75` (what is next, implement one implementation item, settle a question, run
the checks and fix findings, record a new change), each the sum of its outputs, in bytes and tokens (`TC-D75`). Tokens
are bytes divided by 2.2 for `build`, 2.9 for the guide and 2.6 for any other output (for the report only). Design
files an agent opens are not counted.
- Without `--root` it measures a built-in fixture, so a changed number means a changed tool, not a changed tree. With `--root <repo>` it measures a copy of that repository (nothing in `<repo>` is written), whose numbers
  drift. The agent environment variables are removed.
- `--json` prints the sizes as the snapshot's JSON. `--compare [BEFORE]` prints before, after and the saving per
  output and scenario; BEFORE is a file from `measure --json`, by default `<docs>/token-baseline.json` (the fixture's
  sizes, so not the default for `--root`).
- `<docs>/token-baseline.json` is the snapshot, in bytes, and is advice, not a ratchet (`TC-D86`). A test fails when a
  size is above it or below it by more than 8 bytes, with a message to run `baseline update`, but it runs only when the
  environment variable `DQ_DESIGN_TOKEN_CHECK` is set to `1` (otherwise it is skipped). `baseline update` rewrites the
  snapshot when the file exists; it writes a size above the snapshot too and prints each growth as a warning, and
  `--allow-new` does nothing for the sizes. A change that cuts or grows size cites the snapshot difference in its
  `Evidence`.
- `dq-design skill --reference <name> --section <heading>` prints one section of a reference (`TC-D74`): the
  heading is a case-insensitive prefix, and the section holds its subsections. A prefix that matches none or several
  prints the headings and exits 2; `--references` lists them for each file.

### Timing the tool

`build`, `check` and `ready` can print where their time goes (`TC-D85`, `TC-I73`). It is off by default, and with it off
nothing is recorded, printed or written. There is no command-line option. Turn it on with either:

- the environment variable `DQ_DESIGN_TIMINGS`: `1` prints the report, and any other non-empty value is a file path that
  also receives the report as JSON (relative to the current directory);
- the settings `[perf] timings = true` and, optionally, `[perf] json = "target/timings.json"` (a path relative to the
  project root; default empty, and it is used only when `timings` is true).

The variable wins over the settings: when it is set, `[perf]` is not read at all. Other commands (`show`, `skill`, ...)
print no report.

The report goes to stderr at the end of the run, so stdout and the JSON of `ready` do not change, and `check` still
writes nothing to the repository (a JSON path you name is the one file written). It lists:

- the phases, each with its seconds, its share of the run and how many times it ran: `model` (and the `parse docs`
  inside it), `ready analysis`, `cross-file checks` (with `goal checks`, `source scan`, `manual checks` and
  `source checks` inside it), `approval guard`, each renderer (`render markdown`, `render html`, `render json`,
  `render ready`) and `html copies`. A phase includes what runs inside it, git calls too, and `(outside the phases)` is
  the rest;
- the git subprocess calls on a line of their own, with their count and seconds, split into `blame_times`,
  `last_change` and `other`. They are inside the phases, not a row that adds up with them;
- the counts of the run: decisions, questions, research topics, changes, implementation items, design files (the files
  that define a design record item), files and bytes (every Markdown file under the docs folder), and, for `build`, the HTML copies
  written and skipped, so that a cold run and a warm one show apart.

The JSON has the same numbers (`format`, `command`, `python`, `platform`, `total_seconds`, `phases`, `git`, `counts`).

{{if.claims}}
### Claiming an item

Two sessions can take the same item. `dq-design claim <id>` keeps them apart through a git
ref (`TC-D84`, `P-C80`): it pushes `refs/<namespace>/<id>` to the remote, and git refuses a second claim of the same id.
It makes the claim with `git commit-tree` on the empty tree with signing off, so the working tree, the index and the
current branch are untouched and no passphrase is asked for. The claim commit names its holder: the git user name and
the folder name of the worktree, never an email address.

- An implementation item, a change, a research topic or a goal that is not finished may be claimed; anything else, an
  unknown id or a finished one, stops with exit 2.
- A claim that someone else holds is refused with `<id> is held by <name> (<worktree>) since <date>`, exit 1. The same
  holder (the same user name and worktree folder) claiming again renews it: the ref is replaced by a push that names the
  commit it saw (`--force-with-lease`), so a claim someone took in between is never overwritten, and the date starts
  again.
- `dq-design release <id>` deletes the ref. It refuses a claim held by someone else unless `--force`, which is also how
  a stale claim is reclaimed. Nothing releases a claim by itself; releasing an id nobody holds exits 0.
- With no remote at all, the claim is a local ref in the same namespace, which the worktrees of the repository share.
  A repository that has remotes but not the one named by `remote` stops with exit 2.
- The `implement` guides tell the agent to claim the change, research topic or implementation item it starts on (a change
  before it is accepted, an implementation item before it is marked `in progress`) and to release it when it is done, and, when a claim
  is refused, to take the next ready id. In a worktree run the child makes the claims through its own `start-work` and `end-work`; a worktree
  that is deleted before `end-work` leaves them held, and the parent releases each requested id.

`ready` reads the claims with one `git ls-remote` (a 5 second limit) and writes nothing. An item held by someone else
is marked `held by <name> (<worktree>) since <date>` in the text, and has a `claim` key in `--json` (`holder`,
`worktree`, `since`, `mine`, `stale`); `--next` and the `AI Guidance` line of `--ai` skip it, but not an item held by the same holder. A claim older than
`stale_days` is marked `stale`. A claim on an item that is finished is noted below the list (it stays held until
`release`), and so is what was skipped; `--json` has them in a `claims` key, which is there only when there is
something to note. When the remote cannot be read, `ready` works as before and says once that the claims were not
checked (`claims` then holds `checked: false` and the reason). `--no-claims` turns the read off. `show` reads no claims.

`check` and `build` make no network call. With `--claims` they read the claims and report two findings:

- `claim-stale`: a claim older than `stale_days` on an item that is not finished.
- `claim-finished`: a claim on an item that is finished (`done`, `dropped`, `rejected` or `superseded`).

```toml
[claims]
enabled = true
remote = "origin"
namespace = "team/claims"  # the default is "dq-design" and "claims", joined by a slash
stale_days = 2
```

`enabled` (default `true`) switches the feature off when `false`: `claim`, `release` and `check --claims` print one line
saying claims are switched off in `dq-design.toml` and exit 2, `ready`, `check` and `build` read no claims and say
nothing about them, and the guides, the references and the help leave out everything about claiming. `remote` is the git remote the claims go to. `namespace` is the part of the
ref name between `refs/` and the id; it must make a valid ref name and may not start with `heads/` or `tags/`, which
would turn a claim into a branch or a tag (exit 2). `stale_days` is the age at which a claim is stale. The keys are
checked even when claims are off, and `--show-config` lists them.

{{if.ids}}
### Numbering a new record: `next-id`

Two worktrees or two machines can give one number to two new records. `dq-design next-id <series>` gives the next free
number and reserves it through a git ref (`TC-D112`, `P-C119`). Number every new change, goal, decision, question,
research topic and implementation item with it, and never look through the files for the number. A series is an id prefix with its kind letter: `TC-D`
(a decision of the subsystem `TC`), `TC-I`, `TC-Q`, `TC-R`, or `P-C` and `P-G` (a change and a goal, which carry the
project prefix).

```
$ dq-design next-id TC-D
TC-D116
```

Take all the numbers of a change in one call (`TC-D126`, `P-C129`): `next-id` takes several series, each with an optional
count (`SERIES` or `SERIES:COUNT`, the count defaulting to 1).

```
$ dq-design next-id TC-D:2 TC-I:1 P-C
TC-D117
TC-D118
TC-I127
P-C130
```

- It prints the ids and nothing else, one per line, in the order of the arguments and increasing within a series, and
  creates or edits no file. The tree is built once and the reservations of each series are read once per call.
- A call reserves at most 100 numbers; a series may be given once. A bad series, a bad count (not a whole number of at
  least 1), a repeated series or a total above 100 exits 2 and reserves nothing.
- If a reservation fails after others were made (exit 1), it prints the ids already reserved, which are taken, one per
  line, and the error on stderr.
- The candidate is one more than the highest number of the series defined in the checked-out design tree (the archive
  files included) and above every reservation of the series that it reads: one `git ls-remote` of the remote named by
  `[ids] remote`, or the local refs when the repository has no remote at all.
- The reservation is the ref `refs/<namespace>/<id>` on a parentless commit on the empty tree (the holder is the git user
  name and the worktree folder, never an email address), pushed without force; with no remote it is a local ref that the
  worktrees of the repository share. A refusal means the number is taken, so it adds one and tries again, up to 20 more
  times, and then stops with an error.
- Exit 0 with the id; exit 1 when the remote cannot be read or pushed to (no id is given) or the reservation was refused
  21 times; exit 2 for a bad series (not the project prefix with `C` or `G`, nor a subsystem prefix with `D`, `Q`, `R` or
  `I`), for a `[ids] remote` that the repository does not have, and with one line when `[ids] enabled` is `false`.
- A reservation is never released: no command deletes one, and `release` does not touch one. A number whose branch is
  never merged stays taken, so a gap in a series is expected.
- When `next-id` exits 1 (no network, a remote that cannot be pushed to), its error says to wait until the remote can be
  reached, or to ask the user, and never to number the record by looking at the tree. A record numbered by hand during an
  outage is reported as `id-unreserved` by the first `check` or `build` that can read the reservations (`TC-D116`).

#### The check for an id that `next-id` did not reserve

`check` and `build` report a record that was numbered by hand (`TC-D116`, `TC-Q5`). The check is on while
`[ids] enabled` is `true`, writes nothing, and `--strict` only decides the exit code, as for any finding.

- It looks at the ids that the checked-out design tree defines and the merge base of `HEAD` with the default branch does
  not: the `HEAD`, else the `main`, else the `master` of `[ids] remote`, then the local `main` and `master` when the
  repository has no such remote branch. Design files that are changed or new in the working tree count as added. An id
  that was already at the merge base is never looked at, so a repository that began before `next-id` reports nothing for
  its old records.
- An added id is reserved when `refs/<namespace>/<id>` exists, read with one `git ls-remote` of the namespace on
  `[ids] remote` (the local refs when there is no remote). The read is made only when the branch added an id. An added id
  with no reservation is `check[id-unreserved]`: it names the id, its file and line, and says to renumber it with the
  renumbering step of the `implement-worktrees` guide and to take the new number from `dq-design next-id <series>`. No
  command reserves an id afterwards, since another worktree may have taken the number.
- When the reservations cannot be read (no network, a remote that does not exist), or the merge base cannot be found (a
  shallow clone, no default branch), the run is not failed. It prints `notice[ids-unchecked]` with the reason, and reports
  no `id-unreserved` finding, so a run that could not check says so.
- With `[ids] enabled = false` nothing runs and nothing is printed. `disable_kinds = ["id-unreserved"]` turns the finding
  off alone (the read is then not made either). The finding is an ordinary one for `design-baseline.txt`.

### The `[ids]` table

The `[ids]` table has two keys for numbering (`prefix` and `project_prefix`, see "Id prefixes" above) and three for
reserving the number of a new record through a git ref (`TC-D112`, `P-C119`):

```toml
[ids]
enabled = true
remote = "origin"
namespace = "team/ids"  # the default is "dq-design" and "ids", joined by a slash
```

`enabled` (default `true`) switches the reservation off when `false`. `remote` is the git remote the reservations go to
(default `origin`). `namespace` is the part of the ref name between `refs/` and the id (the default is `dq-design` and
`ids`, joined by a slash); it must make a valid ref name, may not start with `heads/` or `tags/`, and must not be the
namespace of any other kind of ref that dq-design writes or lie inside one. A value that breaks one of these stops the run
with exit 2 and a message naming the key. The keys are checked even when `enabled` is `false`, and `--show-config` lists
them.

### Leaving the git age out of the overview

A `[status]` table has one key, `git_age`, a boolean that is `true` by default (`MC-D11`, `MC-I6`, `P-C84`):

```toml
[status]
git_age = false
```

With `true` the overview shows the "Last change" and "Oldest waiting" columns. With `false` the git calls that fill them
(`git log` per subsystem and `git blame` per file with a waiting item) are not made, and the columns are left out of
the HTML and the JSON. The key covers only those columns: the review flag of `ready` ("unchanged in git for N days") is
not switched by it. `--show-config` lists the key, and a value that is not a boolean stops the run with exit 2.

### The live status file

The commands that record work write `live-status.js` (`TC-D127`, `OV-D63`, `P-C130`): `start-work` (its ids), each implementation item
that is checked `done`, `end-work` and `end-work --abort` (the entries of the run that are not `done` become `ended` or
`aborted`), and the commands that reserve ids or take an item by hand. The file is
`window.DQ_LIVE = ` and a JSON object with `"format": 1`, `"updated"` and `"entries"`, an entry per item id with `state` (`reserved`,
`started`, `done`, `ended`, `aborted`), `holder`, `worktree`, `branch`, `target`, `since` and `updated`. It sits beside
`[output] html` in the main worktree (the first of `git worktree list`), whichever worktree runs the command, so the
overview page of the main worktree can show what runs in the others. There is no setting for the place.

One writer at a time: the command takes `live-status.lock` beside the file (retried for a few seconds, and broken when it
is about 10 seconds old), reads the file (one it cannot read counts as empty), applies its change, prunes, and writes the
file whole. The prune drops the entries whose worktree is gone, and the finished entries (`done`, `ended`, `aborted`)
whose branch is merged into the main worktree's branch (`git merge-base --is-ancestor`); an entry still running is never
dropped for a merge. The same prune drops a `reserved` entry whose id is defined in the design of its worktree or of the
main worktree (read from disk, so an uncommitted file counts; one parse of each design per write, however many ids a
write reserves, and nothing is dropped this way when a design cannot be parsed), a `reserved` entry older than
`stale_minutes` (the number stays reserved in git), and every entry of a holder and branch that has no `started` entry and
none newer than `stale_minutes`. A `started` entry is never dropped for these. `dq-design live refresh` does the prune alone, for changes made outside the commands (a worktree
removed or a branch merged by hand). A write that fails prints one note on stderr and never changes the exit status of
the command. There is no heartbeat: a run that crashed leaves its entries, and the page greys them by age.

```toml
[live]
enabled = true
stale_minutes = 60
```

`enabled` (`true` by default) switches the writing off when `false`; `stale_minutes` (default 60, at least 1) is the age
at which the overview page greys an entry. The file does not depend on `[status] git_age`. `--show-config` lists both keys, and a value of the wrong type stops the run with exit 2.

The overview page `design-overview.html` (not the deferred pages, the HTML copies, `STATUS.md`, the JSON or `build --site`) loads the
file with `<script src="live-status.js" onerror="">` from its own folder and draws it as an overlay (`OV-D63`,
`OV-I53`); it changes no status word and no count. With `[live] enabled` false the page has no tag and no script, and
without the file or scripts the page is as it was. The overlay shows:

- a strip above the table with one line per holder and branch (`OV-D66`), however many runs and worktrees it has had:
  `▶ in progress: <target> → <started ids> · N of M implementation items done · <holder> · <branch> · run <age> · last event <age> ago`.
  Only the started items are named (several targets with a started item are joined by `;`, and the target is shown once
  when it is the item); N and M count the implementation items that the targets shown spawned (`OV-D67`: for a change its `Spawned:`
  implementation items, for a goal those of all its changes, a dropped implementation item in neither number), N raised by an implementation item whose live entry
  says `done` and that the page does not yet show as done, and the live entries when the page has no such data for a
  target; the run age is since the oldest
  of their entries and the last event is the newest of the group; the worktree is in the tooltip only. An entry with no
  target is on no line, and a change or goal that is itself an entry joins the line of its items. A holder and branch with
  nothing started says `no implementation item in progress`, `ended` or `aborted` in place of `▶ in progress`, names its newest target,
  is faded, and is hidden once its last event is older than `stale_minutes`;
- every id in the strip is a link that copies the address of an existing link of the page to that id (plain text when
  the page has none), with the highlight of its state: a pastel green (about `#d8f3dc`, border `#74c69d`) for every
  started id, on the page and in the strip, and for the left border of the strip while an implementation item is in progress;
- one line `reserved: <ids>` of the reserved entries newer than `stale_minutes`, the newest 6 named and the rest as
  `+N items`, whose tooltip lists every id;
- an item id that has an entry, wherever it appears (highlighted when `started`, struck through when `done`, muted when
  `ended` or `aborted`), with a tooltip naming the worktree, the branch and the time;
- a progress mark ("1 of 2 in a worktree", counting the implementation items of the change or goal as the strip does) on a change or
  goal row whose implementation items run in a worktree, and a count badge ("2 in
  progress") on a subsystem row;
- a line "live data from N s ago · N implementation items in progress" (or "· nothing in progress"), absent when there is no file;
- an entry (and a strip line) whose `updated` is older than `stale_minutes` in grey, with "no news for N min".

The page reloads every 15 seconds (`OV-D19`) and the reload reads the file again. A page opened from `file:///` shows the
overlay because the file is a script, not fetched data. A malformed file draws nothing, and the text of an entry is put in
as text, never as markup.

### Committing before and after each implementation item

A `[work]` table has one key, `commit_per_implementation_item`, a boolean that is `false` by default (`TC-D106`, `P-C114`):

```toml
[work]
commit_per_implementation_item = true
```

With `true` an implement run (`dq-design skill --implement`, with or without worktrees) does not ask whether to commit:
`start-work` starts the run with the answer `yes`, and `dq-design start-work --commit no` still wins for that run. Before
the first implementation item and before each next one, the parent looks at `git status`. It commits a changed file with a message it
writes without asking only when the file is clearly related to the run, meaning it is under the design folder or is named
in the `Deliverables` or `Evidence` of the target or of its implementation items; any other changed file stops the run and the parent asks
you what to do with it. The parent commits each finished implementation item too. In a worktree run the child does all of this in its own
worktree, and the parent only commits the settled design before it makes the worktree. The setting allows this one pattern and no
other commit: the step of `decisions.md` that asks whether to commit an accepted change is unchanged. With `false` the
guides and the output of `start-work` and `end-work` say what they always did. `--show-config` lists the key, and a value
that is not a boolean stops the run with exit 2.

### The files that `consolidate` does not search

`[consolidate] ignore` is a list of glob patterns, relative to the project root with `/` as the separator, that is empty
by default (`TC-D132`). `*` and `?` stay inside a folder, `**` crosses folders, and a pattern that names a folder skips
everything under it:

```toml
[consolidate]
ignore = ["vendor", "scripts/legacy-*.sh"]
```

`dq-design consolidate --finalize` leaves these paths out of its list of the other files that name an old id. An entry that is
absolute, uses `\`, or leaves the project root with `..` stops the run with the usual configuration error, and
`--show-config` lists the key.

`[consolidate] history_files` is a list of the same kind of patterns, for the files that record what was true when they
were written, such as a changelog (`TC-D135`). `consolidate` neither edits nor lists them, in the design tree, the
sources and the other files. The default is `["CHANGELOG.md"]`, the file at the project root; a list that a project sets
replaces it, so name `CHANGELOG.md` again to keep it. `ignore` is separate: setting it leaves the default history file in
place. The entries are checked as those of `ignore` are, and `--show-config` lists the key.

`[consolidate] batch` is the number of outstanding items one run shows, 5 by default (`TC-D133`); `--limit N` and
`--all` win for one run. A value below 1, or one that is not a whole number, stops the run with the configuration error.

### An icon for the HTML pages

`[output] icon` is a path relative to the repository root (`OV-D58`, `P-C108`). Its default is `favicon.svg` in the docs
folder (here `{{setting.docs}}/favicon.svg`). The file is embedded as a `data:` URI in a `<link rel=icon>` in the head of the
overview page, the deferred pages and the HTML copies of the docs, so each page works on its own and `build --site` copies
no extra file. The types are `.svg`, `.png` and `.ico`, and the file may be at most 16 KB.

```toml
[output]
icon = "art/logo.png"
```

When the setting is not given and the default file is absent, the pages carry no icon and nothing is reported. An empty
value (`icon = ""`) turns the icon off even when the default file exists. A path that names a missing file, a file of
another type or a file above 16 KB stops the run with exit 2 and a message that names the file. The icon bytes are part
of what decides that an HTML copy is stale, so an edited, added or removed icon rewrites the copies. `init` writes no icon;
`--show-config` lists the key.

### Other projects and the local settings file

A project that cites another project's ids lists that project in `dq-design.toml` (`MC-D7`):

```toml
[projects.healthly]
url = "https://example.com/healthly"
path = "../healthly"
```

The name is lower-case letters and digits, and it is not the project's own name. `path` (a local checkout, relative to
the project root or absolute) and `url` are both optional strings. A path is a property of one machine, so put it in
`dq-design.local.toml` (`MC-D8`), which sits next to `dq-design.toml` (or next to the file `--config` names) and is
kept out of git. It is optional, may omit `schema`, and is laid over `dq-design.toml` before the settings are
validated: tables are merged key by key and the local value wins, while a scalar or a list replaces the whole value. It
may set any table the shared file may, with the same checks, and an error in it, or one that only its values cause, names it. `--show-config` marks every
value that came from it with `# from dq-design.local.toml`. A committed generated file (`STATUS.md`, the indexes and the
JSON) never shows a `[projects]` path; only the uncommitted HTML pages link into a checkout (`OV-D47`). A clean clone, such as CI, has no local file, so its result is the shared
one: a setting that only hides findings on one machine shows up there. If git tracks the local file, the finding
`local-config-tracked` is reported. `dq-design init` adds the file to `.gitignore` (one appended line, nothing else
changed) unless git already ignores it (`TC-D34`).

### Notification targets

A `[notify]` table lists the [Apprise](https://github.com/caronc/apprise) URLs that notifications go to (`MC-D10`,
`P-C51`):

```toml
[notify]
urls = ["discord://webhook_id/webhook_token"]
glyph = "🟦"
```

- The list is empty by default. Whoever's URLs are configured is the developer notified, so it usually sits in
  `dq-design.local.toml`; there is no registration step. A list in the local file replaces the one in `dq-design.toml`.
- Each entry has the form `<scheme>://...`, with no space at either end. A bad entry stops the run with exit 2; the
  message gives its file and position, never its value.
- The URLs hold tokens: `--show-config` prints each as `<scheme>://****`.
- A URL in the committed `dq-design.toml` (or the file `--config` names) is a finding of the kind
  `notify-url-committed`, one per URL, also when the local file replaces the list. Neither its message nor its baseline
  entry holds the URL. Move the URL to the local file, and replace the token if the file was pushed.
- `glyph` is the emoji that marks the project in the title line of a notification (`MC-D13`, `P-C110`). It is a string
  of at most eight characters with no whitespace and no control character, normally one emoji; an empty string turns
  the glyph off; any other value stops the run with exit 2. It names the project and holds no secret, so it may sit in
  `dq-design.toml` or in `dq-design.local.toml`.
- Without `glyph`, the glyph is one of nine squares (🟥 🟧 🟨 🟩 🟦 🟪 🟫 ⬛ ⬜) picked by the SHA-256 of the project
  name (`[project] name`, else the name of the root folder), so two checkouts of one project agree. Two projects can
  pick the same square; set `glyph` to tell them apart. `--show-config` prints the value in use and says whether it is
  set or the default.

### Sending a notification

```text
dq-design notify "comment" [--id P-C51] [--kind question]   send now
dq-design notify "comment" --delay 60 --key K  send in 60 s unless cancelled
dq-design notify --cancel K                    cancel
dq-design notify --skip-end                    skip the next end-of-turn hook notification
```

`notify` sends through Apprise, a required dependency that a plain install brings (`TR-D23`); the extra `notify` stays as
an empty alias. Nothing else imports it, and only when a message is sent.

- Every URL of `[notify] urls` gets the message, as markdown, whatever the service (`TC-D103`). A service that shows
  text only shows the markdown as written. The argument of `notify` is the *comment*; the word summary is the `Summary:`
  line of an implementation item. A message goes through a third-party service: keep the comment short, and put no code or file
  contents in it (`TC-D52`).
- The layout of a message, each part only when there is one:

  ```text
  # <project glyph> <project name>        the title: Matrix shows it as the heading
  ✅ Finished P-C12                       the lead line: event glyph, event word, id
  > the Desc: text of P-C12              the item text, as a quote
                                          (a blank line)
  The comment, as you wrote it.           the comment
  ```

  The title is the project name, preceded by the project glyph. The event glyph is `❓` for a question, `🔔` for a
  permission prompt, `✅` for the end of a turn and a finished run, and `🛑` for an aborted run; the event word
  (`Finished` or `Aborted`) comes only from `end-work`. A message with none of the three has no lead line. When the
  lead line would be only the event glyph (a `--kind` and a comment, with no id and no event word), the comment follows
  the glyph on that line, `✅ <comment>`, in place of the blank line (`TC-D104`).
- `--kind question|permission|finished|aborted` puts the glyph of that event on a message sent by hand; without it the
  message has no event glyph.
- `--id` names the goal, change or implementation item the message is about. It is looked up in the design, and the
  `Desc:` text of the item (its title when it has none) is the quote line. An id that is not found, or a design that
  cannot be read, gives the bare id and no quote line. The id and the item text are escaped for markdown; the comment is
  not, so markdown in it is rendered.
- With no URL configured the command says so and exits 0, so a script can always call it.
- It exits 1 when a message could not be sent: Apprise is not installed, or does not accept a URL, or a send failed.
  Each failed URL is named by its position in the list and its scheme, never in full, and the others are still tried.
  Nothing that Apprise itself logs or prints is shown. It exits 2 on a wrong command line or a bad settings file.
- `--delay SECONDS` (0 or more) goes with `--key KEY`. The command waits in its own process, so run it in the
  background, then sends (`TC-D53`). It reads the settings before it waits.
- `notify --cancel KEY` stops every send that is waiting under that key, and exits 0 also when there is none. A second
  delayed send under a key does not replace the first; to replace it, cancel first. A key belongs to one project root,
  so two projects, or two worktrees, do not cancel each other's sends: give `--cancel` from the same root.
- `notify --skip-end` suppresses the next end-of-turn agent hook notification for the project root (`TC-D58`), for when
  an agent ends its turn to wait for other agents rather than for you. It needs no settings or configured URLs, exits 0,
  and clears automatically once consumed by an end-of-turn event or on the next turn start (`UserPromptSubmit` in Claude
  Code, `session.execution.started` in OpenCode). Question and permission-prompt hooks are unaffected.
- A waiting send is an empty file in the folder `dq-design-notify` of the temporary directory; nothing is written in the
  project.

### Agent hooks

`dq-design init --agent-hooks` writes hooks that start and cancel a delayed send, so that you are notified when an agent
has waited 60 seconds for you (`TC-D54`, `TC-D55`). Only `init` installs them. They are project files, to commit, for
the agents named in `--install-for`:

| Agent | Files |
|---|---|
| Claude Code | `.claude/settings.json`, `.claude/hooks/dq_design_hook.py` |
| OpenCode | `.opencode/plugins/dq-design-notify.js`, `.opencode/hooks/dq_design_hook.py` |
| Antigravity | `.agents/hooks.json`, `.agents/hooks/dq_design_hook.py`, `.agents/dq_design_allow.json` |

What a file holds is kept. To `.claude/settings.json`, `init` adds its hook to each event that has none naming
`dq_design_hook.py`; to `.agents/hooks.json` it adds the entry `dq-design-notify` when there is none. A JSON file it
cannot add to is left as it is, and the lines to add are printed. Any other file that exists is kept. A second run
changes nothing. To get a newer release's version of a file, delete it (or its entry) and run `init` again.

| When | Claude Code | OpenCode | Antigravity |
|---|---|---|---|
| A question (send after 60 s) | `PreToolUse` of `AskUserQuestion` | `form.created` | `PreToolUse` of `ask_question` |
| A permission prompt (send after 60 s) | `PermissionRequest` | `permission.asked` | no event, so not covered |
| The end of a turn | `Notification` `idle_prompt`, sent at once | a finished or failed execution, send after 60 s | `Stop` with `fullyIdle`, send after 60 s |
| The answer or a new prompt (cancel) | `PostToolUse`, `PostToolUseFailure`, `UserPromptSubmit`, `Stop`, `SubagentStop` | `form.replied`, `form.cancelled`, `permission.replied`, a started execution | `PostToolUse`, `PreInvocation` |

- The message has the layout of `notify` above: the event glyph and the id (when the question names one) on the lead
  line, the item text of that id as a quote when the design has it, and as the comment a fixed line such as "Claude
  Code needs your permission". The waiting process looks the id up in the design, and sends the bare id when that
  fails. It never holds the question's text, code or file contents. For the end of a turn the id is the first one in the last paragraph of the reply that has a `?`; Antigravity
  gives no reply text, so there it has none.
- The end of a subagent's turn sends nothing. A question or a permission prompt inside a subagent does notify.
- Claude Code raises no event when you refuse a permission prompt or dismiss a question, and none for an approval until
  the tool ends. So its message for a question or a permission prompt is sent only if its `permission_prompt`
  notification, about 6 seconds into a prompt that is still open, has come (`TC-D57`): an answer within those seconds
  sends nothing. A later answer of one of these kinds can still send one message. Without that notification, nothing is
  sent.
- A hook does nothing without a URL in `[notify] urls` or without dq-design, prints nothing but the reply its agent
  requires, exits 0 and never changes what the agent is permitted to do: Antigravity's `PreToolUse` must answer, and
  answers `allow`, which leaves the call to the default permission policy.
- Claude Code's hooks run under `sh` (Git Bash on Windows; without Git Bash they do not work). Antigravity's run under
  `sh` or, on Windows, `cmd`. The hooks need `python` or `python3` on `PATH`; on a machine with only `python3`, the
  shell may note on stderr that `python` was not found.
- The written command is `python <dir>/hooks/dq_design_hook.py <agent> <event>` with the event as JSON on stdin
  (OpenCode's plugin calls it the same way). The script runs `dq-design agent-hook <agent> <event> <root>` with the
  project's `.venv`, the Python on `PATH` or the `dq-design` command, whichever has it. `agent-hook` is internal: use
  `notify` for your own messages.
- The hooks were confirmed on Windows with Claude Code 2.1.346, OpenCode 2.4.3 and Antigravity CLI 1.5.30. An
  interrupt sends nothing in any of them.

The implement workflow (`dq-design skill --implement`, with or without `--worktrees`) uses `notify` too (`TC-D56`).
Every question the agent asks you names its id. An agent with no hook starts a delayed send of 60 seconds before it
asks and cancels it on your answer. When a run finishes or stops, a notification is sent at once, with hooks or without.

## Listing records (`list`)

`dq-design list` prints one line per record, so that you see what a subsystem already settles without opening its
`design.md`. Run it before you write a decision, to find the one to modify or supersede (`TC-D119`). It is read-only and
reads the model, never the files.

- *Line:* `<id> (<status>) <title>`, the title of a decision, question or research topic without its bold markers and
  with its full stop (`MI-D54`, `TC-D121`). A record without a title prints the first sentence of the text, cut at 100
  characters with `...`, even when the `titles` check group is on. A superseded
  record's status reads `superseded by <id>`. The lines are sorted by id (decision 9 before decision 10), so the output diffs
  and its first column feeds `show <id>...`. An implementation item, a change and a goal print its title. `show` prints
  the title in the header after the id and as the whole of `--brief` for a titled record, and `ready` uses it as the
  summary of a question, a decision or a research topic. To write one, see "Writing a title" in `decisions.md`.
- *Filters:* `--kind decision|question|research|implementation|change|goal`, `--subsystem XX` (a prefix of the README; a change
  whose scope is a layer or the whole project belongs to the layer letter or to `project`, and so does a goal) and
  `--status <word>`. A superseded or dropped record is left out unless `--history` is given, or `--status` names
  `superseded` or `dropped`.
- *No filter:* with no `--kind` and no `--subsystem`, `list` prints the count of records per subsystem and kind and a
  hint; `--all` prints every record instead.
- *`--json`:* a flat list of `id`, `kind`, `subsystem`, `status` and `summary` for the records the filters select (`kind` is `implementation` for an implementation item)
  (every live record when none is given). It is not the item list of `ready --json`.

## Searching records (`search`)

`dq-design search <term>...` finds the live records whose text matches, so that you see whether the design already
settles a point before you write a decision (`TC-D120`). It is read-only and reads the model, never the files. Use it
in place of `grep`, `ls` or `cat` over the design: `show` reads an id, `list` a subsystem, `search` a topic or the
citers of an id.

- *Terms:* case-insensitive substrings (`supersed` finds `superseded`); `--word` makes them whole words. A quoted
  phrase is one term. Several terms mean any of them. There are no regular expressions.
- *Ids:* a term shaped like an id is a whole token (`TC-D10` never matches `TC-D100`). `search <id>` prints the record
  that defines it first, then every record that cites it.
- *Searched:* the bodies of decisions, questions, research topics, implementation items, changes and goals, and the rationale file of a
  decision (a hit there names the decision and the file). Research findings files only with `--findings`.
- *Filters:* `--kind decision|question|research|implementation|change|goal`, `--subsystem XX` and `--status <word>`;
  `--history` also searches superseded and dropped records.
- *Hit:* the id, the status word, the file and line range and the matching line cut at 100 characters, ranked by the
  number of terms matched, then by a match in the first line of the record, then by id. `--limit N` sets the number of
  hits (default 20); `--json` prints a flat list.

## Session state

`dq-design state <key> [<value>] [--delete] [--scope <name>] [--parent-session <id>]` remembers small pieces of state
for one agent session (`TC-D64`, `TC-D65`, `TC-D66`).

- With a value it sets the key, prints nothing and exits 0. Without one it prints the value and exits 0, or prints
  nothing and exits 1 when the key is missing or deleted. `--delete` deletes the key and exits 0; with a value too, it
  deletes only when the key currently equals the value, and otherwise does nothing and exits 1.
- A key matches `[a-z0-9._-]+` and a value is one line; anything else exits 2, as does a call with no session
  identifier (`CLAUDE_CODE_SESSION_ID`, `OPENCODE_SESSION_ID` or `ANTIGRAVITY_CONVERSATION_ID`). It never falls back to
  the working directory.
- State is stored in `<docs>/state/` (git-ignored by a `.gitignore` inside it), one file per agent and session id; every
  call removes the files last written more than 7 days ago.
- A subagent has its own layer on top of its parent's: a get reads its own layer first and then the parent's, a set
  writes only its own layer, and a delete hides the parent's value from that subagent without changing the parent.
  Antigravity finds the layers itself. In Claude Code and OpenCode the subagent adds `--scope <name>` to each `state`
  and `ready` call; in OpenCode it also adds `--parent-session <the parent's OPENCODE_SESSION_ID>`. `ready` takes the
  same two options, and with them `ready --ai` knows the caller is a subagent. Every other subcommand accepts the two
  options too and ignores them (no warning, no effect on its output or exit code), so a subagent that adds them to
  another command is not refused; only `state`, and `ready` for `--ai`, read them (`TC-D98`).
- `dq-design skill --implement` (with or without `--worktrees`) sets `implement=loaded` in the calling session, and only
  when the caller has a session. With `--worktrees` it also sets `implement-worktrees=loaded`; a plain run deletes that
  key. For Claude Code and OpenCode its output also tells the implementer to pass that option to each subagent; the
  output for Antigravity, an unknown agent and a caller that is not an agent does not.
- `ready --ai` reads that state. While the plain guide is in use (`implement=loaded`, no `implement-worktrees`), the
  caller is not a subagent (Claude Code or OpenCode) and `implementing-change` or `implementing-goal` names the
  `--target` being queried, with at least one of its implementation items ready, in progress or blocked, the instruction is `Start <id> in a
  subagent`. Without a session or readable state it is `Start <id>`.

## The project's release, the gate and the Migration Steps

A project records the release it was last migrated to in `.dq-design-state.toml` at its root, beside `dq-design.toml`
(`TC-D141`). The file holds `version` and, while a migration is in progress, `target` and `done`; it holds no dates, it
is committed, and only `dq-design init` writes it. A project with no such file is unversioned and reads as 0.3.9, the
oldest release in use.

Every command except `init`, `skill`, `notify`, `agent-hook`, `--version` and `--help` compares `version` with the running
release first, as numbers (`0.3.10` is after `0.3.9`), before it reads any setting (`TC-D143`). A project with no state
file or an older `version` is refused with "run `dq-design init`"; a project with a newer `version` is refused with the
minimum tool version; a `version` that is not a dotted release is refused the same way. The exit code is 3, a code of its
own (1 is a finding and 2 an error). `DQ_DESIGN_VERSION=<release>` makes the tool act as that release.

`dq-design init` on a project that has a design tree migrates it (`TC-D144`). A **Migration Step** is one unit of work that
a release asks of a project: an id, the release whose change it migrates, instructions for the AI, an optional check (what
is wrong, empty when clean) and an optional automatic fix (`TC-D145`). `init` runs, in order, the steps of the releases
after `version` that are still pending: an automatic fix is followed by its check, which must be clean, and a step that
cannot be fixed by the tool is printed as instructions with the lines it found. With every step clean it writes `version`
at the running release and exits 0, then runs `check`; otherwise it keeps `target` and `done` in the file, exits 1, and is
run again once the instructions are done. `init --done <step-id>` records a step that has no check. A syntax error in
`dq-design.toml` stops `init` with exit 2; an unknown key or an invalid value takes the default and is reported.

The steps, with the release of the change each one migrates (`TC-D146`):

| Step | Release | What it finds and does |
|---|---|---|
| `state-file` | every release | creates the state file of an unversioned project |
| `skill-stubs` | every release | refreshes the installed skill stubs whose version marker is missing or older (`TC-D13`) |
| `removed-settings` | 0.3.10 | a `[ids]` letter, a `[status.<kind>]` table or `[goals] word` (`TC-D81`): removed when equal to the old default, left for the AI when the project set its own words |
| `ci-workflow` | every release | a generated `design-site.yml` pinned to an older release (a pin goes stale with every release, `TC-D149`); regenerated |
| `agent-hooks` | 0.3.11 | hooks that lack `SubagentStart` or `PostToolUseShow`, or a launcher that differs from the bundled one; rewritten |
| `archive-superseded` | 0.3.12 | a superseded or replaced decision whose text is still in `design.md` (`decision-unarchived`); `dq-design archive`, after asking the user when the project baselined the finding |
| `tag-spellings` | 0.3.17 | an old spelling of a tag, a change, a goal or an implementation item; rewritten (the work of the old tag migration command, which is removed) |
| `renamed-finding-kinds` | 0.3.18 | an old finding kind name in `[checks] disable_kinds` or in the baseline file (`TC-D138`); rewritten |

`tag-spellings` keeps the rewrite of `TC-D89` (2) with the points and the `on` form of `TC-D139`. It refuses to write over
uncommitted changes to the files it would touch, so that the diff of the migration commit is the migration. The lines it
cannot rewrite (a bare change id in a tag, a detail on a word that takes none, a missing id, a lower-case or non-bold id)
are printed with file, line and reason, and the step stays pending until they are fixed by hand. The approval guard
accepts its rewrite of an approved decision's tag with no bypass variable (`CX-D60`); no step ever sets that variable, and
any other edit of an approved decision is left to the user. `dq-design migrate` is not a command any more.

The gate replaces the note that a skill stub is out of date: a project whose stubs are older is refused until `init`
refreshes them. The new finding kinds, the changes of the JSON output, the pages `build` rewrites and the new settings
that have defaults are not steps.

## The installed skill

`dq-design skill install-stub` and `dq-design init` install one skill, `dq-design`: a short `SKILL.md` that points an AI
agent at `dq-design skill`. An existing file is kept unless `install-stub --force` is given (the Migration Step
`skill-stubs` of `init` refreshes a stub whose version marker is older). The skill, its description
included, also names `skill --implement --worktrees`, so that asking for worktrees leads to those instructions. It says
the same under Orca and outside it (`TC-D41`).

Earlier releases also installed a `dq-design-orca` skill. A copy of it in the repository's `.agents/skills/`,
`.claude/skills/` or `skills/` that carries the dq-design version marker is reported on stderr, one line each, by every
`build`, `check`, `ready` and `skill` run, until the folder is deleted. It is not a finding, the exit status does not
change, the user's home folder is not looked at, and the tool deletes nothing. When an AI agent is the caller, the line
also tells it to delete the folder after asking you and getting your approval; `skill install-stub` does not say that
(`TC-D42`).

The stub names no setting. The guides and references print this project's settings through one strict renderer
(`TC-D79`); `--show-config` ends with the placeholders it reads, such as `{{{{setting.docs}}`. An unknown placeholder or
a stray `{{{{` is an error; `{{{{{{{{` writes a literal `{{{{`.

## Implementing with worktrees

`dq-design skill --implement` prints the run an AI agent follows to implement a change or a goal: it settles the design
with you first, asks once about committing (not at all if your prompt already says to commit), and gives the implementation items
one at a time to a subagent (every implementation item, however many remain; a change stays with the parent, which prints
`Implementing <change id>: <summary>` and `Handing off <implementation item id> to a subagent: <summary>` lines). The agent
runs `dq-design start-work <id>`, does what it prints and runs `dq-design start-work` again, then `dq-design end-work`:
the tool records the run, prints those lines and the subagent's task, checks each returned implementation item,
and at the end lists the commits and the changes recorded.
`dq-design skill --implement --worktrees` prints the variant that does the whole run in one git worktree (`TC-D125`).
Ask your agent to implement with worktrees. It differs as follows.

- The target may also be one or several implementation items, or the ready implementation items when you name none. One worktree and
  branch serve the whole set, named for the first id unless you name another; the agent asks you when it exists.
- A child, an agent of the same kind as the parent, runs `dq-design worktree-setup` in that worktree (see
  "Setting up a new worktree"), then `dq-design skill --implement`, and runs `start-work` and `end-work` itself.
- The parent settles the design with you, commits it, and starts the child with your answer about committing
  (`--commit yes` or `--commit no` on the child's first `start-work`). With `no` the child makes no commit between
  implementation items, one commit when the work is complete, and stops with its work staged at a gap.
- A child's questions are relayed to you.
- The parent merges only into a clean tree. It deletes the worktree and the branch (`git branch -d`) once the merge has
  no conflicts (or only in generated files, which it regenerates) and `build --strict` and the full build with tests
  are clean; otherwise it stops and keeps the worktree. A branch that took a number the parent's branch took first is
  renumbered, and the parent tells you at the end.

Under Orca (the `ORCA_*` environment variables are present) the text says how to do this with an Orca worker; otherwise
it uses `git worktree add` and a session you start by hand in the worktree.

## Setting up a new worktree

A git worktree holds only what git tracks. `dq-design worktree-setup`, run in a new worktree, copies into it from the
main checkout `dq-design.local.toml` and the files that `[worktree] copy` names (`TC-D50`, `MC-D9`):

```toml
[worktree]
copy = [".env", "certs/*.pem"]
```

- An entry is a file or a glob pattern, relative to the project root, with `/` as the separator. It may not be
  absolute or hold `..`. `**` matches any depth, and `*` does not match a name that starts with a dot. A folder is
  not an entry: write `folder/**`. The list is empty by default, and the local file needs no entry.
- The main checkout comes from `git worktree list`. `dq-design worktree-setup <path>` names another one.
- A file that exists in the worktree is kept. A file that git does not ignore is skipped, so that it cannot be
  committed by accident. An entry that matches no file is reported. None of these fails the command.
- The local file is copied as it is. A relative `[projects]` `path` in it is relative to the project root, so the
  command warns when it finds a folder from the main checkout but not from the worktree.
- `--child` is still accepted and does nothing beyond a plain `worktree-setup`, so a task text from an earlier release
  keeps working. A child is not muted: its end-of-turn notification is sent (`TC-D129`). A `mute-end-*` marker that an
  earlier release wrote is deleted by the end-of-turn check and not honoured.
- It exits 2 when it cannot run: in the main checkout itself, on settings it cannot use, or on a failed copy.

## Working rules for an implementer (human or agent)

1. Read the subsystem's Seams, then the decisions the next implementation item covers, and nothing else first.
2. Take the next implementation item whose Summary says `todo` (or `in progress` with nothing in `Blocked By`), and say which decisions
   it covers before changing code.
3. Write code, tests and docs together; cite the decision in the test name and in a comment.
4. Update the Summary line, the Evidence and the Coverage table in the same change, and clear the implementation item from the
   `Blocked By` (or `blocked; by`) of every record that waits on it, of any kind; when nothing is left, an implementation item becomes
   `todo`, a decision `proposed`, a question or research topic `todo` and a change `open`. Run `dq-design build --strict`, which regenerates the overview and checks.
5. If the design is silent or wrong, record a proposed decision or an open question in `design.md`, never both, as
   "The implementation file" says; block the implementation item and report it. Do not decide a design question inside code.
6. Propose a commit message and stop.
