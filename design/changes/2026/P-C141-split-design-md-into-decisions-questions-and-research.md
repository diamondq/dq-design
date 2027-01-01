# P-C141 Split design.md into decisions.md, questions.md and research.md

Summary: P-C141 Status: open Scope: project Desc: each subsystem folder holds questions, research topics and decisions all in one `design.md`; split them into `questions.md`, `research.md` and `decisions.md` (the renamed `design.md`), and migrate an existing project automatically.

- *Created:* 2026-12-31
- *Spawned:*
- *Outcome:*

Raised by the user on 2026-12-31. Today `<docs>/<layer>/<subsystem>/design.md` holds three kinds of record: decisions
(`-D<n>`), questions (`-Q<n>`) and research topics (`-R<n>`). The file is long, mixes settled rules with open work, and
its name says nothing about what is in it.

## What the user wants

- **Split by kind.** Questions move to `questions.md` and research topics to `research.md`, in the same folder.
- **Rename.** `design.md` becomes `decisions.md` and holds only decisions (the archive stub of a superseded decision
  stays there, with `archive.md` beside it).
- **Automatic migration.** An existing project moves to the new layout with a command, not by hand: the tool reads the
  old layout, writes the new one, and keeps every id, tag and text unchanged.

## Notes for the questions below

- **What reads `design.md` today.** The name and the mixed content are assumed by the parser (`model/docs.py`), the
  cross-file checks (`checks/cross.py`, for example `item-line-malformed` and the archive checks), the approval guard
  (`checks/approval.py`), `archive`, `consolidate`, `show`, `list`, `search`, the HTML copies (`OV-D11`), the bundled
  skill text and references, and many decisions that name `design.md` (`MI-D1`, `MI-D48`, `CX-D35`, `CX-D36`,
  `TC-D33`, `TC-D83`, `TC-D107`, `TC-D108` and others). Whether each is changed by a modifying decision or a
  supersession is decided when the change is accepted.
- **The approval guard.** Moving an approved decision to a renamed file is an edit of approved text. The guard
  compares against git HEAD by file and id, so a rename with identical text must be allowed the way the `archive`
  move is (`TC-D108`: the guard allows it because the text is identical). A tool that moves text must not need the
  bypass variable, which is the user's alone.
- **History and blame.** A `git mv` of `design.md` to `decisions.md` keeps the history of the decisions; the new
  `questions.md` and `research.md` have none. `last_change` and `blame_times` (`git.py`) should keep working for moved
  records.
- **Migration, in the style of `migrate tags` (`TC-D89`).** A command (for example `dq-design migrate layout`) that is
  a dry run printing each move, applies with `--write`, is idempotent, and refuses to `--write` over uncommitted
  changes to the files it touches, so the diff of the migration commit is the migration. It needs no bypass variable
  (`CX-D31`). It prints `nothing to migrate` on a project already split.
- **Detecting an old layout.** A project with a `design.md` that holds `-Q` or `-R` records, or any `design.md` at
  all, is on the old layout. The tool could keep reading the old layout for one or more releases (with a finding that
  tells the project to migrate) or stop at once; a finding kind added for it goes in `config.py` and `CHANGELOG.md`
  (`TR-D5`).
- **Running automatically.** "Automatic" could mean only that one command does the whole move, or that `build` and
  `ready` run it themselves when they find the old layout. Since it writes design files, which `build` does not do
  beyond generated pages (`TC-D89`), the first reading is assumed until the user says otherwise.
- **Cross-references inside the moved text.** Relative links from a research topic to `research/<id>-<slug>.md` (`MI-D14`)
  and links between the files stay valid only if the paths are rewritten; the HTML copies and the `design.md`
  mentions in prose of projects' own docs are not rewritten by a mechanical move.
- **Empty files.** A subsystem with no question or no research topic gets no `questions.md` or `research.md`, or gets
  an empty one; the parser and `init` (`TC-D33`) must agree.
- **The README grammar and the manual.** `readme-format.md`, `model-files.md`, `conventions.md`, `migrate.md`, the
  guide and the `CLAUDE.md` of consumers name `design.md`; they change with it. `migrate.md` gains the way for a
  consumer (upgrade, run the command, read the diff, run with `--write`, run `build --strict`, commit).
- **Projects that use dq-design must keep working with every release** (this repository's `CLAUDE.md`), so the
  change goes in `CHANGELOG.md` and the tests run the migration on the fixture repository (`build_base`) and on the
  variant with non-default settings (`build_variant`).

## Questions to settle when accepted

1. Is the file name `decisions.md` fixed, like the other file names (`TC-D81`), or a setting? (Fixed is the assumption.)
2. Does a subsystem with no questions or research topics get no file or an empty one?
3. Which records go to `questions.md` and which to `research.md`: a question that a research topic answers stays in
   `questions.md`, and a research topic with its findings file stays in `research.md`, with the findings in
   `research/` as now. Is that right?
4. Does the tool read the old layout for a transition period (with a finding that asks the project to migrate), or
   does it stop at once with a message that names the command?
5. Is the migration one command (`migrate layout`, dry run, then `--write`) that the user runs, or does `build` run it
   itself when it finds the old layout?
6. Are the decisions that name `design.md` superseded or modified, or is the text left alone with a note? The approved
   ones need the user's approval to change (the approval guard).
7. Does the migration also move a subsystem's `archive.md` and `rationale/` folder, or do they stay as they are?
   (They stay as they are in the assumption, since they already sit beside the decisions.)
8. Are the record ids kept in order in each new file, and does the move keep each record's text byte for byte?
   (Yes is the assumption.)
