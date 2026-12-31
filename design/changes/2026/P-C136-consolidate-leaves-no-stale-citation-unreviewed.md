# P-C136 Consolidate leaves no stale citation unreviewed: clause numbers, files outside the scanned sources, a repeatable report, and a guide to read first

Summary: P-C136 Status: done Scope: TC Desc: after `consolidate`, a citation with a clause number can point at the wrong clause and no check notices, an id in a file that `consolidate` and `check` do not scan stays stale, a second run prints less than the first, and no guide tells the AI what to read before it runs the command.

- *Created:* 2026-12-31
- *Spawned:* `TC-D130`, `TC-D131`, `TC-D132`, `TC-D133`, `TC-D134`, `CX-D56`, `TC-I131`, `TC-I132`, `TC-I133`, `TC-I134`, `TC-I135`, `CX-I46`
- *Outcome:* `consolidate` now repoints bare ids only and holds back citations with a clause number (TC-D130), prints grouped blocks with the old clause and the new points (TC-D131), lists other files that name an old id with a `[consolidate] ignore` setting (TC-D132), computes a repeatable batched report with exit codes 0, 1 and 2 (TC-D133), and has a guide read first, `skill --consolidate` (TC-D134). The approval guard accepts the correction of a held citation (CX-D56). Items TC-I131 to TC-I135 and CX-I46 are done.

Raised by the user on 2026-12-31, after a review of what `consolidate` does to source code. AI agents often write decision
ids into code comments, so the citations that a consolidation leaves behind matter as much as the ones in the design tree.
The user's view: a wrong comment is worse than no comment.

## What the review found

1. **Clause numbers can end up wrong.** `consolidate` repoints `TC-D33 (2)` to `TC-D110 (2)`, in the design files and in
   the sources. The new decision numbers its clauses differently, so `(2)` can name the wrong clause. The report lists
   these under "Clause numbers to review" (`TC-D115`), but nothing makes the AI act on the list, and no check verifies a
   clause number, so a wrong one passes `build --strict` for good.
2. **Files outside the scanned set are not looked at.** `consolidate` and `check` read only the folders in
   `[source] roots`, minus `skip_dirs`, and only files whose extension has a language adapter (Rust, Python, Java, WIT).
   An id in a shell script, a YAML or TOML file, a Kotlin or TypeScript file, a root `README.md` or a folder outside the
   roots is neither repointed nor reported (`consolidate.py` `_source_files`, `checks/source.py` `scan_source`).
3. **A second run prints less than the first.** The command makes no second change (`TC-D110`), but the second run finds
   no old id left, so the "Clause numbers to review" list is empty, and the AI that runs it again (after a context
   reset, say) sees no sign that anything still needs a check. Only the repeated-rows list survives, because it is
   computed from the new id.
4. **No guide to read before the command.** `decisions.md` has one long paragraph on `consolidate`, and `conventions.md`
   has another. The steps before it (write the new text, tag the old decisions, `archive`) and after it (read the
   report, check the numbers, `build --strict`) are spread over three places, and nothing says what the AI must verify
   by reading, which the tool cannot do (whether the new decision still says what the comment relies on).

## What the user wants

- **(a) Clause numbers are never rewritten by the tool.** Which old clause becomes which new clause is a question of
  meaning that no deterministic rule can answer. A bare id is repointed, since the `supersedes` clause says which
  decision replaced it. A citation that carries a clause number is left exactly as written, so it still names the
  superseded decision, `source-superseded-ref` and `cites-superseded` keep reporting it, and the AI must read the
  archived old clause and the new decision and correct the citation. The report lists each one, with the old clause text
  to read.
- **(b) A repository-wide search of ids.** `consolidate` also searches every file of the repository that it has not
  already read (tracked, or untracked and not ignored), and lists each file that names an old id, with the lines, so that
  the AI can check them all. The list is a report: the command does not edit those files.
- **(c) The command is idempotent in its output too.** Run again with nothing changed in between, it prints the same
  findings as the first run.
- **(d) A guide the AI reads first.** A flag or a reference document that the AI loads before it runs the command, with
  the whole procedure: before, the command, the report, and the checks by hand.

## Notes for the questions below

- For (a), leaving the citation as written needs no marker and no new check kind: the old id is the state, and the
  existing checks keep reporting it. This also gives (c) for the numbers. It replaces the first idea, a marker such as
  `TC-D110 (?2)`, which would have needed the approval guard to learn a marker form and to accept its later resolution.
  Whether the guard accepts the AI's edit of an approved decision that changes `TC-D33 (2)` to `TC-D110 (3)` is not
  yet checked (`CX-D24`, `CX-D39`, `CX-D44`).
- The risk of (a) is in deciding what is bare. The test today is a regex for `(2)` right after the id. A form it does not
  recognise (`TC-D33(2)`, `TC-D33 clause 2`, `TC-D33 §2`, `TC-D33 item 2`, "the second rule of TC-D33") would be
  repointed as bare, which is the wrong comment this change exists to prevent. The rule has to be conservative, and the
  decision has to say that it is a heuristic that cannot catch every phrasing.
- A run such as `TC-D33, TC-D34 (2)` repoints the bare id and keeps the numbered one (`TC-D110, TC-D34 (2)`); today the
  whole run collapses to one id.
- For each held citation the report can print the old clause, the number as written and the numbered points of the new
  decision, side by side. That is extraction, not mapping. A decision written in the older run-in style
  (`(1) ... (2) ...`) extracts badly, and the report must not read a failed extraction as "nothing to check" (see the
  wording in question 9).
- For (b), the search is of the repository, so it can use `git ls-files` as `repo_files` does (`checks/source.py`), minus
  the files that `consolidate` read or deliberately skips (the history folder, archive, change and goal files, research
  findings and rationale files), and minus binary files.
- For (c), the report would have to be rebuilt from the state of the repository, not from the edits of this run: the
  old ids still cited, the numbers still marked, the rows still repeated. The old ids come from the `supersedes` clause,
  which is still there on a second run.
- For (d), `dq-design skill --reference consolidating.md` fits the existing way of loading a reference; a flag such as
  `dq-design consolidate --guide` would print the same text and so be found from `--help`. The guide text lives once.

## Questions to settle when accepted

1. *(done; by `TC-D130`)* Clause numbers: a marker, dropping the number, or
   a check on the named clause? (Answered 2026-12-31: none of them. The tool never rewrites a citation that carries a
   clause number; it repoints a bare id only, and the old id left in place is reported by the existing checks until the
   AI corrects it.)
2. *(done; by `TC-D132`)* Where does the repository-wide search report a
   hit: only in the output of `consolidate`, or also as a finding of `check`? (Answered 2026-12-31: only in the output
   of `consolidate`. No new finding kind, so a stale id in a script or README is found only when a consolidation is run
   and its list is read, and a project that never runs `consolidate` has no check for those files. The list is computed
   from the state of the repository, so a rerun prints it again, question 7.) Note: the baseline does not let the AI
   acknowledge a hit, since the guide forbids it `baseline update --allow-new`; the AI resolves a hit in a non-design
   file by repointing the id (never by adding a history sentence, question 16), and question 15 asks about a file that
   must keep the id.
3. *(done; by `TC-D132`)* Which files does the repository-wide search
   read: every text file that git lists (tracked, or untracked and not ignored), or only the extensions of a configured
   list (`[source] extra_extensions`)? (Answered 2026-12-31: every text file that git lists, binary files skipped by a
   NUL byte and a size cap, and only the old ids of the `supersedes` clause searched for, not unknown ids, which would
   list examples and other projects' ids: the point is to find what nobody listed. It is one pass over the files, and
   it skips the files that the source scan and the design scan of `consolidate` already read.)
4. *(done; by `TC-D132`)* Does a hit in a file that `consolidate` skips on
   purpose (history, archive, change, goal, research findings, rationale) stay out of the list? (Answered 2026-12-31:
   yes, as the command's own rules say.)
5. *(done; by `TC-D132`)* Is a hit inside a replacement sentence
   ("replaces TC-D33") listed or left out? (Answered 2026-12-31: left out, as the other checks do. A mention that
   already is a history sentence is not touched and not listed.)
6. *(done; by `TC-D134`)* The guide for (d): a reference document loaded
   with `skill --reference`, a flag, or both? (Answered 2026-12-31: one text, a new reference `consolidating.md` (added
   to `REFERENCES` in `skill/__init__.py` and to the list in the skill stub `SKILL.md`), loaded with
   `skill --reference consolidating.md`, and `skill --consolidate`, which prints the same file as `--implement` prints
   its workflow. No `consolidate --guide` flag. Pointers to it: a line in `guide.md` for "before superseding or
   consolidating a decision", the first sentence of "Superseding a decision" in `decisions.md`, and the first and last
   lines of the output of `consolidate`. The long paragraph on `consolidate` in `decisions.md` becomes a pointer, and
   `conventions.md` keeps the contract of what the command does and does not touch, so there is one procedure text and
   one contract text.) The guide holds: (1) before the command, write and get approved the new decision with every part
   that still holds, tag the old ones, search for the citers by id and by topic, run `archive`; (2) the command, and
   what to do for each outstanding list (a held clause-number citation, a file naming an old id, repeated coverage rows,
   a collided test name, and that "cannot extract" never means that the citation is fine); (3) the rule for comments in
   non-design files (question 16); (4) the check by reading that no tool does, that each repointed comment still says
   something the new decision supports; (5) rerun until the exit code is 0, run `build --strict`, leave the diff for
   the user and do not commit.
7. *(done; by `TC-D133`)* Does (c) apply to everything the command prints,
   or only to the lists that need an action? (Answered 2026-12-31: the outstanding-work lists are the same on every run
   while nothing changes. They are computed from the state of the repository, not from the edits of the run. The list of
   changes made says what was done, and a rerun did nothing, so it is empty.)
8. *(done; by `TC-D130`)* How does the command decide that a citation
   carries a clause number and is therefore held back? (Answered 2026-12-31: patterns plus weak signals, leaning towards
   holding, because a wrong hold costs the AI a glance and a wrong repoint leaves a wrong comment.) A citation is held
   back when: (1) the number follows the id, with or without a space, as `TC-D33 (2)`, `TC-D33(2)`, `TC-D33 (1), (2)`,
   `TC-D33 (1) to (3)`, `TC-D33 (1) and (2)`; (2) the number precedes the id, as in `(2) of TC-D78`, `parts (2) and (4)
   of TC-D75`, `steps (1) to (3) of TC-D87`, `rule 4 of MI-D43`, `conditions (1) to (4) and (6) of OV-D45`,
   `instruction (4) of OV-D44`: a number or numbers, optionally after a noun (clause, part, step, rule, point,
   instruction, condition, item, section), then `of` or `in`, then the id, and when several ids follow
   (`of TC-D33 and TC-D34`) every id of the run is held, since the number may belong to either; (3) a weak signal: one of
   those nouns, a `§` sign or an ordinal word (first to tenth, last, final) stands within a short distance of the id in
   the same sentence. A citation held by a weak signal is labelled "possible clause reference" in the report. The
   forms of (2) occur in this repository (about a dozen in `design/` and `src/`), which the current regex, which reads
   only after the id, does not see, so each would be repointed today; the tests use those real lines, and the
   decision states that this is a heuristic and that a phrasing it does not recognise is repointed.
9. *(done; by `TC-D131`)* What does the report print for each held
   citation? (Answered 2026-12-31: grouped, with the old clause and the new points printed once per group.) A block per
   old id and number: the old clause text taken from the archived decision (or from `design.md` when it is not
   archived), the numbered points of the new decision, and, under "Cited at", each file and line with the comment line
   itself. Texts are cut at about 160 characters and the cut is shown as `...`. Code extracts a clause from the run-in
   markers `(1) ... (2) ...` read in sequence (a `(n)` right after an id is a citation, not a point) and from an
   indented `1.` list. When it cannot, the block says in capitals that code cannot extract the clause, that this is no
   sign that the citation is correct, and tells the AI to read `show <old id> --history` and `show <new id>`, find the
   point that now carries the meaning and correct the number; the same text applies when the old clause is found and the
   new decision has no numbered points, and then the AI decides whether the comment cites the decision alone. A weak
   signal (question 8) is a block headed "possible clause reference", which says to correct it if the comment relies on
   part of the old decision and otherwise to replace the id. The header says how many citations and groups there are,
   and a rerun prints the same blocks until the citations are corrected (question 7). The wording also goes in the
   guide of question 6.
10. *(done; by `TC-D130`)* A run that mixes bare and numbered ids
    (`TC-D33, TC-D34 (2)`) repoints the bare id and keeps the numbered one. Is that the rule, with a test? (Answered
    2026-12-31: yes, with a test.)
11. *(done; by `CX-D56`)* The approval guard and the AI's later edit of an
    approved decision that changes a held citation (`TC-D33 (2)` to `TC-D110 (3)`): does the guard accept it as a
    revision (`CX-D44`), or does it need a new rule? (Checked 2026-12-31 by reading `approval.py`, not by running it: the
    guard refuses the edit. For a decision citing an id that a live approved decision supersedes, `_is_revision` requires
    the new text to equal `_repointed(h.text)` (`approval.py:192-194`, `CX-D39` (1)), so `TC-D110 (3)` is
    `approved-text-changed`. It stays refused once `repoint_line` leaves numbered citations alone, because the
    repointed HEAD text then still reads `TC-D33 (2)`. The guard needs a new rule.) The recommendation for the rule, a
    decision that modifies `CX-D39`: when the text at HEAD cites a consolidated old id followed by a clause number, the
    guard accepts the new text if it equals the HEAD text after each such citation (the old id or the new id, with or
    without a number) is masked to one placeholder, and the rest of the text is word for word. That is independent of
    the order of the fix and of `consolidate`. A number changed after an id that already carried one at HEAD is the
    one thing it lets through, which is what the AI is meant to edit. `repoint_line` and `_repointed` share the code,
    so the decision and the tests change both together (`approval.py:132`).
12. *(done; by `CX-D56`)* (Answered 2026-12-31: option (a), the guard
    accepts an equal `revised` date when the edit is a fix of a held citation, which loosens `CX-D44` for that one case.
    The decision modifies `CX-D44` together with the masking rule of question 11.) The same-day trap. `_revised_date` (`approval.py:61`) refuses a revision whose `revised` date is not later
    than the one at HEAD (`CX-D44`), and `consolidate` stamps `revised <today>` on each approved decision it edits. When
    the `consolidate` diff is committed (the project has `[work] commit_per_implementation_item` on, and the user may
    commit before the AI has fixed the held citations) and the AI then fixes the held citations on the same day, the
    date is equal and the guard refuses the fix. Options: (a) the guard accepts an equal date when the edit is a fix of a
    held citation, which loosens `CX-D44` for that one case (the leaning); (b) `consolidate` does not stamp the date on
    a decision that still has a held citation, so the date is written by the fix; (c) the guide says not to commit
    between the two steps, which a rule of the guide cannot enforce.
13. *(done; by `TC-D133`)* What does `consolidate` exit with when edits were
    applied but items still need review? (Answered 2026-12-31: 0 when nothing is outstanding, 1 when items remain, 2 on
    an error, as `check` does. The last line says that the edits were applied and how many items need review before
    `build --strict` passes, so that exit 1 is not read as a failed command. The tests that assert 0 change, and
    `CHANGELOG.md` names the exit code, `TR-D5`.)
14. *(done; by `TC-D133`)* (Answered 2026-12-31: yes, as recommended.) The
    order of the output. `_source_files` sorts file names but not the directories of the walk, so the order
    follows the filesystem. The recommendation: every outstanding-work list is sorted by relative path (with `/`), then
    line, then id, by plain string comparison so that a case-insensitive filesystem does not change it, and the edit log
    is sorted the same way. "The same output" then means the same bytes for the same tree, on Windows and on Linux.
15. *(done; by `TC-D132`)* (Answered 2026-12-31: yes, a setting in
    `dq-design.toml`, such as `[consolidate] ignore = [...]`, a list of paths the search skips; `config.py` gains it,
    with validation and the `--show-config` dump, and `CHANGELOG.md` names it, `TR-D5`.) A file that must keep an old id (this repository's `CHANGELOG.md`, a vendored or generated file) would be
    listed on every run. Does the search skip a list of paths set in `dq-design.toml` (a new setting, such as
    `[consolidate] ignore = [...]`), or is such a file listed every time and the AI told in the guide to disregard it?
    The recommendation is the setting, so that the list stays short enough to be read. A mention that already is a
    history sentence is left out (question 5), but the AI does not write one to resolve a hit (question 16).
16. *(done; by `TC-D134`)* When the AI corrects an id in a comment of a
    non-design file (source, tests, scripts, configuration, a README), what does it write? (Answered 2026-12-31: the
    replacement of the id and nothing else. It does not add "supersedes `<id>`", "replaced by `<id>`" or any other
    history to the comment: that is noise, and whoever wants the history reads git or the relationships among the
    design items. The guide of question 6 says so, and the correction of a held citation (question 9) is the new id, and
    a new clause number where the citation had one, with no added text. It follows that the AI never resolves a hit by
    turning the mention into a history sentence in a non-design file: it repoints it, or, when the file must keep the old
    id, the path goes in the ignore list of question 15.)
17. *(done; by `TC-D134`)* When none of the new decision's points carries
    what a code comment relied on, because the rule was dropped, what does the AI do with that comment? (Answered
    2026-12-31: it leaves the comment as it is, does not guess, and lists each such comment (file and line) in its
    summary to the user, who decides whether to rewrite or delete it. The held citation stays in the report, so the
    build keeps failing until it is resolved. The guide of question 6 says so.)
18. *(done; by `TC-D133`)* How much of the outstanding work does one run
    print? (Answered 2026-12-31: a subset. An AI handles about 5 to 10 things at once and the rest of a list of hundreds
    only costs tokens, so the report shows one batch of the outstanding work, says clearly and unmissably that it is
    only a subset and how much is not shown, and tells the AI to resolve the shown items and run `consolidate` again to
    get the next set. The edits themselves are not batched: the first run repoints every bare id, and only the report
    is limited. A rerun computes the same batch from the same state (question 7), and the next batch appears when the
    shown items are resolved. The guide of question 6 says that a consolidation is finished only when the exit code is
    0, whatever the first batch looked like, and that the AI reads each citation and does not apply one rule to the
    whole list.)
19. *(done; by `TC-D133`)* The details of the batch of question 18.
    (Answered 2026-12-31: yes to all of the details below, except that the default is 5 items, not 10. The 10 places
    shown for one group or file stay 10.) The details: (a) the unit is
    one item: a group of held
    citations (old id and number, question 9), a file that names an old id, a repeated coverage row or `Covers:` field,
    or a collided test name; (b) the default is 5 items, set by `--limit N` of `consolidate` (as `search` and `ready`
    have), `--all` prints everything for a person, and a project may set the default in `dq-design.toml`; (c) the
    batch is filled in a fixed order of the lists, held citations first (they need the most thought), then files, then
    coverage rows, then collided names, each list in the order of question 14; (d) a group or a file with many places
    shows at most 10 of them and says how many more there are, which appear when it is shown again; (e) the first
    line and the last line both say "SHOWING 5 OF 143 OUTSTANDING ITEMS; 138 NOT SHOWN" with the count of each list,
    and the last line says to correct these items and run `dq-design consolidate <id>` again, and that the
    consolidation is not finished while the exit code is 1; (f) the repeated-rows list and the collided-names list, which
    are short, count as items like the others. Note: `build --strict` itself prints every finding of `source-superseded-ref`
    and `cites-superseded` (this change adds no cap to `check`), so the guide tells the AI to work from the batches of
    `consolidate`, not from the output of `build --strict`.
