# P-C120 Consolidate leaves two kinds of citation that `build --strict` then flags as `cites-superseded`

Summary: P-C120 Status: done Scope: TC Desc: after `consolidate` on a throwaway clone, `build --strict` reports a `see` citation in a decision tag and a citation in archived text, both of which `TC-D110` tells the command to leave alone, so a consolidation does not end clean.

- *Created:* 2026-12-23
- *Spawned:* `TC-D111`, `CX-D40`, `CX-D41`, `TC-I108`, `CX-I32`, `CX-I33`, `TC-D113`, `CX-D42`, `CX-D43`, `TC-I112`, `CX-I34`, `CX-I35`, `TC-D114`, `CX-D44`, `TC-I113`, `CX-I36`
- *Outcome:* A consolidation ends clean. `consolidate` repoints a `see`, `modifies` or `modified by` citation in a tag, adds the matching `modified by` to the new decision, replaces the date of an existing `revised` clause, and leaves the change, goal and research findings files alone (`TC-D111`, `TC-D113`, `TC-D114`, `CX-D44`). `cites-superseded` ignores archived text and research findings files (`CX-D40`, `CX-D42`), `change-question-ref` follows a superseded decision to a live one in a done change (`CX-D43`), and a decision that heads more than one Coverage row is a new finding, `coverage-repeated` (`CX-D41`); the two `OV-D22` rows are merged.

Found by the user's test of `dq-design consolidate` on 2026-12-23. The real repository has no many-to-one `supersedes`
decision yet, so the test ran on a clone of it (a git clone in the session's scratchpad). In the clone, a new decision
(the next number after `TR-D23`, which exists only in the clone) *(approved; supersedes TR-D13, TR-D20, TR-D23)* stated
the two-dependency rule, the three old decisions were tagged `superseded` by it, `dq-design archive` ran, then
`dq-design consolidate` on the new decision. The command repointed 97
citations in 55 files, a second run changed nothing, and `build --strict` then reported two new findings
(`cites-superseded`, exit 1):

1. **A citation inside a decision tag.** `TC-D52` is tagged `*(approved; modifies TC-D59; see TR-D20 and MC-D10; ...)*`
   (`design/tool/cli/design.md`, line 397 in the clone). `repoint_line` skips everything inside the tag
   (`consolidate.py`), and `TC-D110` (2) says the command "leaves alone the tags". The `see` clause is not one of the
   clauses the tool reads for the chain (`supersedes`, `superseded by`, `modifies`, `modified by`), yet `cites-superseded`
   flags it. The command and the check disagree, and the user must fix the tag by hand, which for an approved decision
   needs the approval guard to accept the edit.
2. **A citation in archived text.** `archive.md` of `tool/release` holds the archived body of `TR-D23`, whose text says
   "`TR-D13`'s 'one runtime dependency' becomes two" (line 37 in the clone). `consolidate` skips every `archive.md`
   (`_doc_files`), and `check` flags the citation because `TR-D13` is now superseded. A citation in the archived body of
   a decision the same consolidation superseded is a statement about the old rule, so it may be right to leave, but then
   the check should excuse it, or the command should repoint it.

Related observations from the same run, not findings of the check:

- `TC-D110` does not say that `consolidate` also skips the change and goal files (the code does, and its docstring says
  they record history). A reader of the decision would expect a plain citation in a change file to be repointed.
- The command repoints the research files under `design/*/research/` as live design documents (about 50 files in the
  clone). They record past investigations, so they belong with the history folder and are left alone (the user's view,
  2026-12-23). The research topics listed in a `design.md` still get their citations repointed, since they are part of
  the live design text; only the findings files under `research/` are excluded.
- After the run, `implementation.md` rows for the three old decisions merge into rows headed by the new decision; the
  command reports them as "merge them by hand", and one row's text then says the new decision "modifies" an item, which was true of the
  decision it replaced.

A third part, decided by the user on 2026-12-23: **a decision has one Coverage row**. In the clone, the three old
decisions had one row each in the Coverage table of `design/tool/release/implementation.md`, and after `consolidate`
three rows are headed by the new decision, each with a different item (`consolidate` prints "Rows that now hold ... more
than once (merge them by hand)", but no check reports them, so the build passes with the repeats in place).

- **The layout.** One row per decision, with every implementing item listed in the row and every test prefix in its tests
  cell (option A), not one row per decision and item pair. `conventions.md` says "a row for every live decision ... the
  implementation item" and does not say this outright. In this repository 300 of the 301 decisions with a row already
  have exactly one, and 35 rows list several items (for example `MI-D37`). The one exception is `OV-D22`
  (`design/output/overview/implementation.md`, lines 832 and 833: `OV-I15` and `OV-I16`, the same test), a plain
  duplicate that merges into `OV-I15, OV-I16`.
- **A finding.** A decision that heads more than one Coverage row is a finding, blocking like the others, and its message
  says to merge the rows into one (the items joined, the tests cell holding every prefix) and to reread the note in the
  tests cell, which may describe a relationship that no longer holds (for example a "modifies" after a consolidation).
  The check cannot write the merged text, so the message tells the AI what to do. It is a new finding kind, so
  `config.py` gains it (`CHECK_GROUPS`), and `CHANGELOG.md` names it (`TR-D5`).
- **`consolidate`.** Its list of rows to merge by hand stays, and now points at the finding.
- **Existing rows.** `OV-D22` is merged before the finding is turned on, or it is the first thing the finding reports.
- **A decision.** `conventions.md` and a decision state the one-row rule (a new decision, which the user approves; it
  modifies or extends the rule that `MI-D5` fixes for the section names).

A fourth part, added on 2026-12-23 after the first implementation, from a second trial on a fresh clone of the project.
The new decision consolidated `TC-D27`, `TC-D28` and `TC-D33` (the agent instruction files chain; the restatement was
condensed for the test). `consolidate` repointed 63 citations in 8 files, and `build --strict` then reported 19
findings, of which these were not yet covered:

- **Relation clauses.** The tags of `TC-D7` and `TC-D32` still said `modified by TC-D33`, the tag of `TC-D21` still said
  `modified by TC-D28`, and `TC-D34` still said `modifies TC-D33`. `consolidate` leaves those clauses alone (`TC-D111`
  (1)), so `cites-superseded` flagged them, and the new decision's own `modifies TC-D7, TC-D21 and TC-D32` had no
  matching `modified by` (`modifies-mismatch`, three findings). The AI would hand-edit all of these.
- **Settled questions in change files.** Eight questions of `P-C35` and `P-C37` are tagged `done; by TC-D27`, `TC-D28`
  or `TC-D33`, now superseded, and `change-question-ref` rejected them (`CX-D15` rejects a superseded decision). The
  change files record history and `consolidate` skips them.
- **Research findings.** `design/model/items/research/MI-R1-beads.md` was flagged by `cites-superseded` for citing the
  three old decisions, and `consolidate` leaves research findings alone (`TC-D111` (2)).

What changes: `TC-D113` (`consolidate` repoints the `modifies` and `modified by` clauses of other decisions and adds the
missing `modified by`), `CX-D42` (`cites-superseded` skips research findings files, like archived text) and `CX-D43`
(`change-question-ref` accepts, in a `done` change, a superseded decision whose chain leads to a live one). The items are
`TC-I112`, `CX-I34` and `CX-I35`. The change is `accepted` again until they are done, and its `CHANGELOG.md` entry gains
the three points when it closes.

## Questions to settle when accepted

1. *(done; by `TC-D111`)* A `see` citation (or any other id) inside the tag of an approved decision that the consolidation
   superseded: should `consolidate` repoint it (and the approval guard accept that tag edit, as it does for a revised
   citation in the text), or should `cites-superseded` excuse it? (Answered 2026-12-23: `consolidate` repoints it.)
2. *(done; by `CX-D40`)* A citation in the archived body of a decision that the same consolidation superseded: should
   `consolidate` leave it and `cites-superseded` excuse text under `archive.md`, or should `consolidate` repoint it?
   (Answered 2026-12-23: `consolidate` leaves it and the check excuses it.)
3. *(done; by `TC-D111`)* Should `TC-D110` name the change and goal files and the research findings files
   (`research/*.md`) as left alone, like the history folder? (Answered 2026-12-23: yes, all three are left alone; the
   research topic lines in `design.md` are still repointed.)
4. *(done; by `CX-D41`)* One Coverage row per decision with several items in the row, or one row per decision and item?
   (Answered 2026-12-23: one row per decision, items listed in it, and a finding for a decision with more than one row.)
5. *(done; by `CX-D41`)* Does the new finding go on by default, in the group of the other coverage findings
   (`coverage-row`, `coverage-mismatch`, ...), and is the rule written as a decision of the `MI` subsystem or the `CX`
   checks? (Answered 2026-12-23: on by default, with the coverage kinds, and the rule is a decision of `CX`.)
6. *(done; by `TC-D113`)* A `modifies` or `modified by` clause in the tag of another decision that names a decision the
   consolidation superseded: should `consolidate` repoint it (and add the matching `modified by` to the decisions the new
   one modifies), or leave it to the AI? (Answered 2026-12-23: `consolidate` repoints it.)
7. *(done; by `CX-D43`)* A question of a `done` change tagged `done; by` a decision that is now superseded: should
   `consolidate` repoint the change file, or should `change-question-ref` follow the chain to the live decision?
   (Answered 2026-12-23: the check follows the chain, and the change file stays as written.)
8. *(done; by `CX-D42`)* Should `cites-superseded` skip the research findings files, which `consolidate` leaves alone?
   (Answered 2026-12-23: yes.)
9. *(done; by `TC-D114`)* After `consolidate` repoints a `modifies` clause of another decision to the new one, the new
   decision lacks the matching `modified by` and `modifies-mismatch` fires: should `consolidate` add it to the tag of the
   new decision? (Answered 2026-12-23: yes, a decision and an item in this change; found while implementing `TC-I112`.)
10. *(done; by `CX-D44`)* `CX-D24` says a second revision adds a second `revised <date>`, but the tag grammar allows each
    clause once, so a decision revised twice would have a malformed tag: should a second revision replace the date?
    (Answered 2026-12-23: yes, fixed inside this change as a decision and an item; found while implementing `TC-I112`.)
