# Consolidating decisions: the procedure

Only the user starts a consolidation: run nothing here unless the user asked for it in this turn (`TC-D148`). It
collapses a base decision and the decisions that modify it into one new decision (`TC-D134`, `P-C136`). A decision that
merely takes the place of others is written with `replaces` and needs none of this. A consolidation may take in
decisions that are `replaced` (`MI-D66`), and it may be a group: a head with parts, each part saying `part of` the head
(`MI-D67`). The guide covers what no tool can check. `dq-design consolidate` takes one of three calls, in this order
(`TC-D152`), and each call ends by saying what to run next:

1. `dq-design consolidate --plan <id>...` finds the set of decisions that go together.
2. `dq-design consolidate --check-map <new id>...` checks the clause map of the new decision.
3. `dq-design consolidate --finalize <new id>...` repoints the citations it can prove, and lists the rest.

`consolidate <id>` on its own no longer exists: it prints the usage and exits 2. Each call is computed from the
repository, stores nothing and can be repeated.

## Call 1: plan

Run `dq-design consolidate --plan <id>...` with the ids the user named. It writes nothing. It prints the whole set that
must go together: the decisions linked by `modifies`, `modified by`, `replaces`, `replaced by` and `part of`, up to the
base and down to every other modifier (a decision of a group brings in the whole group), with each decision's id,
title, status and number of points. A decision of the set that is already `superseded` is left out; a `proposed` member
is named, and it is settled first. A decision that a new decision's `supersedes` clause already names is reported with
that new id.

**Show the user the set and wait for the answer.** They may name more starting ids, but never narrow the set: the
`supersedes` clause names every decision of it, and `--finalize` refuses a clause that lacks a decision linked by
`modifies` or `modified by` to one it names (`TC-D158`). Write nothing before they answer.

## Write the new decision and its map

1. **Write the new decision** as `proposed`, with one `supersedes` clause naming the set, and every part of the old
   decisions that still holds, under a new id, numbered as the guide says. With a group, write the head and each part
   (`part of` the head). The tool cannot check that nothing is lost.
2. **Write the clause map** in `## Clause map` of `rationale/<new id>.md` (the tag carries `rationale`): one row for
   each point of each old decision, `- <old id> (<n>) -> <new id> (<m>), <new id> (<k>)` or `- <old id> (<n>) ->
   dropped: <reason>`. A decision with no numbered points has one row, `- <old id> -> ...`. In a group each part lists
   only the rows that go to its own points, and a drop is listed once across the group.

## Call 2: check the map

Run `dq-design consolidate --check-map <new id>...` (the head and every part) until it exits 0. It works on a `proposed`
or an `approved` decision and edits nothing. It prints what is wrong and what to write: a point with no row, a target
that is no point of the new decision, a drop with no reason, a point both carried and dropped. It does not check that a
reason is true or that a carried point carries the meaning.

Then the user reviews the new decision and the map together, and samples the drops. **Only when the user approves**,
tag the new decision `*(approved; supersedes XX-D2, XX-D3)*` and each old decision `*(superseded; by XX-D4)*`. Search
who depends on the old decisions: `dq-design search <old id>` for each, and a topic search (`dq-design search
<word>...`, `--history` included) for decisions that depend on one without citing it. A decision whose own rule would
change is superseded too, and the decisions citing it are reviewed the same way (`dq-design skill --reference
decisions.md`, "Superseding a decision"). Then run `dq-design archive` in the same step: it moves the bodies of the
superseded decisions into `archive.md`.

## Call 3: finalize

Run `dq-design consolidate --finalize <new id>...`. It refuses a decision that is not `approved`, a head with no
`supersedes` clause, a map that fails `--check-map`, a group that lacks a part, ids of two groups, and a clause that
lacks a decision linked by `modifies` or `modified by` to one it names (it names the missing decision, `TC-D158`).
Otherwise it repoints each bare citation of an old id in the design files and the sources to the new id, and a citation
with a point to the new point or points of its map row (`TC-D155`); it marks an approved decision it edits `revised`,
and leaves the history sentences, the clauses that name the old ids on purpose, the `modifies` and `modified by`
entries of the decisions of the set (they go away with it), the change, goal and research findings files and the archive
alone. A bare `Covers:` entry and the Coverage row of an old decision that has a dropped point, and a bare citation of a
decision whose map row is `dropped`, are not rewritten (`TC-D158`). What each rewrite and each exception is, is in `conventions.md` (`dq-design skill --reference conventions.md`,
the entry "Consolidating").

It prints each edit, then the outstanding work in batches (5 by default; `--limit N` or `--all` shows more, and
`[consolidate] batch` sets the default). The outstanding work is computed from the repository, so a second run prints
the same lists and no edits. The exit code is 0 when nothing is outstanding, 1 while items remain and 2 on an error.

## The lists of the report, and what to do for each

- **Held citations.** A citation the tool could not prove: a point that no map row gives, or a bare id that may be a
  clause reference. Read the old text (`dq-design show <old id> --history`) and the new one, find the point that carries
  what the comment relies on, and correct the citation; when the new decision has no points, cite the decision alone.
  An entry with points in `modifies`, `modified by`, `see`, `Covers:` or `Builds On:` (`CX-D20 (2)`, `CX-D20 on (2)`) is
  held the same way; correct it to the new id and its points; where that makes the field name the new id twice,
  `check` reports `implementation-malformed`, so name it once with the points joined. `modified by` on a base gains `on
  (points)` when the `modifies` entry had points (`TC-D139`).
- **A citation of a dropped decision.** A bare citation of a decision whose row is `<old id> -> dropped: <reason>` is
  not rewritten. It is a block with the reason from the map: correct the citation, or put it to the user
  (`TC-D158`).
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
- **Implementation items that rest on a dropped point.** An implementation item whose `Covers:` names a point the map
  dropped, or names the old decision whole while it has a dropped point (`TC-D156`). The tool changes none of it. Decide
  for each: correct the `Covers:` to the point that now carries the work, or set the implementation item `dropped` or
  `superseded` (`MI-D68`, with its `Superseded By` field). It is listed no more once you do either.
- **Coverage rows of a dropped point.** Each Coverage row of an old decision that has a dropped point, with its
  implementation items and test prefixes. Correct or remove the row.
- **Tests of a dropped point.** The tests with the old prefix of such a decision are not renamed (`TC-D110`). Rename
  each to the new decision, or delete it when the dropped point was all it tested.

## What a comment says

In a file that is not a design file (source, tests, scripts, config) a citation or comment gets the new id and nothing
else. Do not write "replaced by", "supersedes", "formerly" or the old id: git and the design hold the history.

## Reading by hand

- Read each outstanding citation. Apply no one rule to the whole list, even when many look alike.
- Work from the batches of `consolidate --finalize`, not from `build --strict`: the command shows the same items in an
  order and batch size that you can finish.
- Check that a repointed comment still says what the new decision supports. A citation the command repointed by the map
  is right only if the map row is right; a bare id is right only if the new decision carries the point the comment
  relied on.
- When no point of the new decision carries what a comment relied on, leave the comment and list it, with file and
  line, for the user to decide. Do not delete it, reword it to fit or invent a point.

## The finish

1. Correct the shown items and run `dq-design consolidate --finalize <new id>...` again, until the exit code is 0.
2. Run `dq-design build --strict` and fix what it reports.
3. Leave the diff for the user to review. Never commit it, and set no approval-guard bypass variable.
4. Tell the user which comments you left for them, with file and line.
