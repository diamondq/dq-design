# P-C137 Consolidate leaves history files alone

Summary: P-C137 Status: done Scope: TC Desc: `consolidate` keeps listing the root `CHANGELOG.md` for a hand correction that would falsify its history, so the command never reaches exit code 0.

- *Created:* 2026-12-31
- *Spawned:* `TC-D135`, `TC-I136`
- *Outcome:* `consolidate` neither edits nor lists the files of the new setting `[consolidate] history_files` (`TC-D135`), whose default is the root `CHANGELOG.md`, in the design tree, the sources and the other files; a list a project sets replaces the default and `ignore` is unchanged. Item `TC-I136` is done. The ordinal-word rule of `TC-D130` (3) is kept as it was.

Raised by the user on 2026-12-31, in a review of the consolidation of a new decision (never committed) that superseded
`CX-D20`, `CX-D21` and `CX-D47`. One `CHANGELOG.md` entry covers the change (`TR-D5`).

## What the review found

1. **`CHANGELOG.md` is listed, and the command never reaches exit code 0.** The run ended with one outstanding item under
   "Other files that name CX-D20, CX-D21, CX-D47": `CHANGELOG.md` lines 203, 880 and 888. They are release notes of
   versions already shipped, so they must keep naming the decisions that were live then (the ids still resolve, as they
   link to the archived definitions). No rule skips the file: `TC-D132` (3) and `TC-D111` (2) skip the history,
   research and rationale folders, the change and goal files, `archive.md` and citations in a history sentence, and
   `[consolidate] ignore` is empty by default. The guide says to repeat the command "until the exit code is 0", so every
   project with a changelog needs the `ignore` workaround. The tool already treats the root `CHANGELOG.md` as special
   (its HTML copy: "only that name and place count").
2. **Considered and kept: an ordinal word holds a bare citation.** `# CX-D20: a second project, a copy of the fixture ...`
   in `tests/test_checks.py` was not repointed: `WEAK_SIGNAL` (`TC-D130` (3)) counts the words first to tenth, last and
   final as a sign of a clause reference when one is within 40 characters of the id in the same sentence, and "second"
   was 8 characters after it, so the AI replaced the id by hand. The user decided on 2026-12-31 to keep the rule as it
   is: the AI corrects such a false hold by hand.

## What the user wants

- The root `CHANGELOG.md` is a history file for `consolidate`: never edited and never listed, and a project may name
  other history files in a list (answered 2026-12-31).

## Notes for the questions below

- A modification of `TC-D132` (3). `other_files()` in `src/dq_design/consolidate.py` skips the files of the list;
  `_doc_files()` does not read the root `CHANGELOG.md` already. A test with a root `CHANGELOG.md` naming an old id (not
  edited, not listed, exit 0), a test for a second file in the list, and the existing case that a script or config
  naming an old id is still listed. The line in `consolidating.md` and in `conventions.md` ("Consolidating") changes too.

## Questions to settle when accepted

1. *(done; by `TC-D135`)* Is the root `CHANGELOG.md` the only history file, or may a project name others? (Answered
   2026-12-31: a configurable list, whose default is the root `CHANGELOG.md`.)
