# P-C90 Tighten the syntax of the Summary line and the fields of a change and a goal

Summary: P-C90 Status: done Scope: MI Desc: The Summary line and the fields of a change and a goal are read loosely, so a malformed one is mostly accepted or silently dropped, and a change written `deferred until` is still read; give both one grammar module in the manner of `P-C86`, with closed `; ` clauses, closed fields, and a finding for a line that looks like one but is not.

- *Created:* 2026-12-17
- *Spawned:* MI-D43, CX-D33, OV-D55, MI-I23, CX-I28, OV-I45, TC-I92
- *Outcome:* Done on 2026-12-17 through MI-D43, CX-D33 and OV-D55 and the items MI-I23, CX-I28, OV-I45 and TC-I92. One
  pure module, `change_grammar.py`, reads the Summary line, the fields and the heading of a change and a goal, and the
  model reads only it. `check` reports `change-malformed` and `goal-malformed` (both in the ratchet) in place of
  `change-folded` and `change-deferred-finished`. The Changes group counts `superseded` (JSON `c_folded` became
  `c_superseded`, format 3). `migrate tags` rewrites `deferred until`, `blocked by` and `folded into` and lists the other
  rejected lines. The manual, the guide and `CHANGELOG.md` say what is closed.

This change began as the report that a change written `Status: deferred until <ids>` is still read, though `MI-D35` (2) no
longer accepts it. The user then widened it (2026-12-17) to the general tightening that `P-C86` did for the first line of
a decision, question and research topic, and asked that it follow the design of `P-C86`. The original report is its
first row below.

Found while implementing `MI-I19`. That item reads `Status: blocked by <ids>` of a change and makes `migrate tags` rewrite
`Status: deferred until <ids>` to it, and for a decision, a question and a research topic the grammar module rejects
`deferred until` and names `blocked; by`. A change has no tag grammar of its own, so the old spelling is accepted and
nothing tells its author to change it.

## What is enforced today

Probed on 2026-12-17 against the patterns of `src/dq_design/grammar.py` (`change_summary_re`, `goal_summary_re`, the
heading patterns) and `item_fields` in `model/impl.py`. Read from the tree: this repository's 92 changes, and healthly's 35
changes and 2 goals.

**The Summary line of a change** is `Summary: P-Cn Status: <word><detail> Scope: <x> Desc: <text>`. Accepted today:

- Any text after the status word: `Status: open whatever junk`, `open-ish` (the `\b` lets it through), `accepted by bob`.
- `Status: deferred until P-C3` and `Status: deferred; until P-C3`: the old spelling is read as the detail of `deferred`,
  and `change-deferred-finished` reads it as what the change waits on. Nothing reports it.
- `Status: blocked by` and `Status: folded into` with no ids at all (only `change-folded` looks at the second, and not at
  the first).
- An empty `Scope:` or an empty `Desc:`, and several spaces between the parts (`\s+`).
- `Status: blocked by <ids>`, which is not the spelling of an item (`blocked; by <ids>`, `MI-D35`).

Rejected today, but only as an unreadable Summary line: another order of the parts, and `Status: Open`.

**The Summary line of a goal** is `Summary: P-Gn Status: <word> Desc: <text>`. It is already strict about the status: a
detail after `planned` or `done` is unreadable. What is accepted is an empty `Desc:` and the spacing.

**The fields** (`- *Name:* text`, read by `item_fields`, change and goal alike):

- A line that is almost a field, such as `- *Created*:` or `* *Spawned:*`, is dropped without a word, and the result is a
  misleading "no Created".
- A field that is written twice is joined, so a second `Spawned:` adds to the first.
- A name that nothing reads is kept and ignored.
- `Spawned`, `Needs` and `Excludes` take any text, and every id found in it by a pattern counts, prose included.

**The heading** `# P-Cn Title` is accepted with no title and with several spaces.

**What the tree really contains.** It decides what can be required without rewriting records:

- Every one of the 92 changes here has the plain Summary line, with one of the words open, accepted, done, rejected or
  deferred (81 done, 4 open, 3 rejected, 3 accepted, 1 deferred). The deferred one is bare (`P-C6`). None is
  `deferred until`, `blocked by` or `folded into`.
- Every change here and in healthly has `Created` and `Spawned`; no file in either repository has a duplicated field.
- No `Spawned` field in either repository holds anything but ids, separated by `, ` and written plain or in backticks. The
  same is true of the `Needs` and `Excludes` of both healthly goals (`P-G1` has about 80 ids in `Excludes`).
- The two healthly goals have the Summary line `Summary: P-Gn Status: <done|planned> Desc: <text>`, and the fields
  `Created`, `Needs`, `Excludes` (on one), `Done when` and `Outcome` (on one: the done goal). `Done when` is numbered
  prose with `(3a)` in it and is meant to stay free. This repository has no goal files, so the goal grammar is tested by
  fixtures and by healthly.

## What the user decided (2026-12-17)

- It is one change for both the change and the goal.
- The fields are strict: closed names, no duplicate, ids only in `Spawned`, `Needs` and `Excludes`.
- A change that is replaced by another is `Status: superseded; by <change id>`; `folded into` goes, as `folded into` went
  for a question in `P-C86`.
- This change is `P-C90` itself, widened and renamed (the user approves the departure from the rule that an id keeps its
  meaning, and will commit it by hand).

## Proposed (to be recorded as decisions when the change is accepted)

- **One grammar module for the Summary line.** The model reads a change and a goal with one pure module, in the manner of
  `tag_grammar.py` (it imports nothing of the model, so `migrate tags` and the checks can use it). It returns the line
  read, a malformed line with every reason (each naming the rule and the fix), or nothing.
- **The line.** `Summary: <id> Status: <word>[; <clause>]* Scope: <scope> Desc: <text>` for a change, and
  `Summary: <id> Status: <word> Desc: <text>` for a goal: one space between the parts, a non-empty `Desc:`, the scope
  `project`, a layer letter or a subsystem prefix and never empty, the status word followed by `;` or the next part and
  never by `-` or a space and text. The parts are in this order only.
- **The words of a change** are `open`, `accepted`, `deferred`, `done`, `rejected`, `blocked` and `superseded`. `blocked`
  needs the clause `by <ids>` (ids of any kind) and `superseded` needs `by <change id>`, exactly one change. No other
  word takes a clause, and `deferred` is bare. So `Status: blocked; by XX-In, XX-Rn` and `Status: superseded; by P-C12`
  agree with the item spelling of `MI-D35` and `P-C86`. `Status: deferred until <ids>` and `Status: blocked by <ids>`
  (no `;`) and `Status: folded into <id>` are old spellings, rejected with the new one named.
- **The words of a goal** are `planned`, `active`, `done` and `dropped`, bare, as now.
- **The fields.** A field line is `- *Name:* text`, one space after the colon, once per file. The names of a change are
  `Created`, `Source`, `Spawned` and `Outcome`; the names of a goal are `Created`, `Needs`, `Excludes`, `Done when` and
  `Outcome`. A bullet that looks like a field but does not match, or a name outside the list, or a name twice, is a finding.
  `Spawned`, `Needs` and `Excludes` hold ids only, plain or in backticks, separated by `, ` or ` and `, or are empty; a
  range or prose is a finding, and the prose-reading of ids goes. `Created` is a date and `Source` is `<tracker>:<key>`
  or `none`, as now. `Desc`, `Done when`, `Outcome` and the body are free.
- **The heading.** `# <id> <title>`, one space each side of the id, a non-empty title.
- **A line that tries to be a Summary line.** A line that starts `Summary:` anywhere in the file and is not read, a heading
  that is not directly followed by it, or a Summary line in another case, is reported instead of the file being called
  unreadable.
- **Checks.** New finding kinds join `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry, or a test fails): `change-malformed`
  (the Summary line, a field or the heading of a change breaks the grammar; the message names the rule and the line) and
  `goal-malformed` (the same for a goal). They are in the ratchet, so a project that has such a file baselines them and is
  not stopped before it migrates. `change-deferred-finished` goes, since nothing can be written `deferred until` any more,
  and so does `change-folded` in favour of the `superseded` rules (a change superseded by nothing, by itself, or by
  something that is not a change). `MI-I19` as built reads `Status: blocked by <ids>`; the readers (`ready.py`, `show.py`,
  `build.py`, `claims.py`) read the new spelling.
- **The existing files.** This repository's changes need no edit apart from any written `deferred until` (none). healthly
  must be checked when it bumps its pin, and the change goes in `CHANGELOG.md` (`TR-D5`) with the new kinds, the removed
  kinds and the migration named.
- **The migration** is `migrate tags`, extended: `Status: deferred until <ids>` and `Status: blocked by <ids>` become
  `Status: blocked; by <ids>`, `Status: folded into <id>` becomes `Status: superseded; by <id>`, and the spacing becomes one
  space. Every other line the grammar rejects is listed with file, line and reason, for a person. It is a dry run unless
  `--write` is given, idempotent, and refuses to write over uncommitted changes to the files it would touch, as for items.
- **The overview.** The Changes group counts `superseded` where it counted `folded into`: the status word of its column
  follows `OV-D51`'s reasoning (the first letters of the columns differ), which is a question below.
- **Text.** `conventions.md`, `model-files.md` and the guide say what is closed; the tests add one case per row of the
  probe above and keep the clean cases (`ConfigTests`'s variant must still check clean).

What is not in this change: the text of `Desc:`, `Done when`, `Outcome` and the body; the checks of the file name, the year
folder and the source folder (`change-file-name`, `change-created`, `change-source`); the rules on what `Spawned` and
`Outcome` must hold (`change-nothing-spawned`, `change-outcome`); the tag of a question in a change's questions section,
which `MI-D40` already closed.

## Questions to settle when accepted

1. *(done; by MI-D43)* May a goal be `blocked; by`? I recommend no: a goal's `Needs:` already says what it waits on, and a blocked goal would
   be a second way to say it.
2. *(done; by MI-D43)* Should `Outcome:` be required on a `done`, `rejected`, `dropped` or `superseded` file and absent otherwise? `change-outcome`
   asks for it on `done` and `rejected` changes today, and nothing asks for it on a goal. I recommend requiring it on a
   finished goal as well (`done`, `dropped`) and leaving a planned or active one free to have it empty.
3. *(done; by MI-D43)* Is `Source: none` kept, or is the field absent on a local change? Both are read today; I recommend keeping both.
4. *(done; by MI-D43)* What does the overview call the column of `superseded` changes, now that `folded into` goes (the Changes columns come
   first and are wide)? I recommend `superseded`, as for questions.
