# Consolidating decisions: the procedure

Only the user starts a consolidation: run nothing here unless the user asked for it in this turn (`TC-D148`). It
collapses a base decision and the decisions that modify it into one new decision (`TC-D134`, `P-C136`). A decision that
merely takes the place of others is written with `replaces` and needs none of this. It covers what no tool can check. The command `dq-design consolidate` repoints
the citations it can prove, and leaves the rest to you, listed in a report.

## Before the command

1. **Write the new decision** with every part that still holds of the old ones, under a new id, numbered as the guide says.
   Show the user the text: the tool cannot check that nothing is lost.
2. **Get the user's approval.** Only then tag the new decision `*(approved; supersedes XX-D2, XX-D3)*` and give each old
   decision `*(superseded; by XX-D4)*`.
3. **Search who depends on the old decisions.** Run `dq-design search <old id>` for each, and a topic search
   (`dq-design search <word>...`, `--history` included) for decisions that depend on one without citing it. A decision
   whose own rule would change is superseded too, and the decisions citing it are reviewed the same way (see
   `dq-design skill --reference decisions.md`, "Superseding a decision").
4. **Run `dq-design archive`** in the same step: it moves the bodies of the superseded decisions into `archive.md`.

## The command

Run `dq-design consolidate <new id>`. It repoints each bare citation of an old id in the design files and the sources
to the new id, marks an approved decision it edits `revised`, and leaves the history sentences, the clauses that name
the old ids on purpose, the change, goal and research findings files and the archive alone. What each rewrite and
each exception is, is in `conventions.md` (`dq-design skill --reference conventions.md`, the entry "Consolidating").

It prints each edit, then the outstanding work in batches (5 items by default; `--limit N` or `--all` shows more, and
`[consolidate] batch` sets the default). The outstanding work is computed from the repository, so a second run prints
the same lists and no edits. The exit code is 0 when nothing is outstanding, 1 while items remain and 2 on an error.

## The lists of the report, and what to do for each

- **Clause numbers to review.** A citation that kept a clause number (`TC-D33 (2)`), where the new decision numbers its
  clauses differently. The report shows the new decision's points. Read the old text (`dq-design show <old id>
  --history`) and the new one, find the point that carries what the comment relies on, and correct the number; when the
  new decision has no points, cite the decision alone. An entry with points in `modifies`, `modified by`, `see`,
  `Covers:` or `Builds On:` (`CX-D20 (2)`, `CX-D20 on (2)`) is held the same way, as written, because no rule maps an old
  point to a new one; `cites-superseded` keeps reporting it. Correct it to the new id and its points; where that makes
  the field name the new id twice, `check` reports `implementation-malformed`, so name it once with the points joined.
  `modified by` on a base gains `on (points)` when the `modifies` entry had points (`TC-D139`).
- **Possible clause reference.** A citation held only because it may be a clause reference. If the comment relies on
  part of the old decision, correct the number; otherwise replace the old id with the new one.
- **Other files that name an old id.** Text files that no scan reads (a script, a config, a workflow). The command
  never edits them. Open each line and correct it by hand. A file that records history, such as the root `CHANGELOG.md`,
  is never listed: `[consolidate] history_files` names those files (`TC-D135`), and `[consolidate] ignore` leaves out
  any other path.
- **Rows that hold the new id more than once.** Merge the rows of a coverage table (the implementation items
  joined by `, `, each test prefix once); then reread the note of the merged row and the implementation item's
  `Done when` and `Deliverables`. The command merges a `Covers:` or `Builds On:` field that names the new id more than
  once (`TC-D140`) and prints each merge as file, line, the field as it was and as it is; reread the `Done when` and
  `Deliverables` of that implementation item too, which may describe the old split.
- **Test names not renamed.** A test function whose new name already exists in the same file is left. Merge the two
  or rename one by hand.

## What a comment says

In a file that is not a design file (source, tests, scripts, config) a citation or comment gets the new id and nothing
else. Do not write "replaced by", "supersedes", "formerly" or the old id: git and the design hold the history.

## Reading by hand

- Read each outstanding citation. Apply no one rule to the whole list, even when many look alike.
- Work from the batches of `consolidate`, not from `build --strict`: the command shows the same items in an order and
  batch size that you can finish.
- Check that a repointed comment still says what the new decision supports. A bare id the command repointed is right
  only if the new decision carries the point the comment relied on.
- When no point of the new decision carries what a comment relied on, leave the comment and list it, with file and
  line, for the user to decide. Do not delete it, reword it to fit or invent a point.

## The finish

1. Correct the shown items and run `dq-design consolidate <new id>` again, until the exit code is 0.
2. Run `dq-design build --strict` and fix what it reports.
3. Leave the diff for the user to review. Never commit it, and set no approval-guard bypass variable.
4. Tell the user which comments you left for them, with file and line.
