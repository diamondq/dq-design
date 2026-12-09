# P-C21 Name and partition the change files

Summary: P-C21 Status: done Scope: project Desc: Change files are named `<id>-<slug>.md` under `changes/<year>[/<source>]/`, carry `Created:` and `Source:` fields, and are indexed by a generated `design/changes.md`.

- *Created:* 2026-12-07
- *Spawned:* `MI-D15`, `MI-D16`, `MI-I6`, `MI-I7`, `OV-D24`, `OV-I17`, `CX-D9`, `CX-I4`
- *Outcome:* All 22 change files moved to `design/changes/2026/<id>-<slug>.md` with a `Created:` date, and the changes
  folder is read to any depth. Three new kinds (`change-file-name`, `change-created`, `change-source`) check the name,
  the date and the tracker against the path, and each message names the `git mv` and the field to add.
  `build --markdown` writes `design/changes.md`, grouped by year then status, and a missing or stale one is
  `changes-stale`. `init`, the example tree and the docs use the new layout. The layout findings and the two research
  findings-file kinds now name the fix in the message (`CX-D9`, `CX-I4`).

Raised by the user on 2026-12-07. `design/changes/` is a flat list of `C<n>.md` files whose names say nothing about what
the change is, and the list grows without bound as changes accumulate. A repository with thousands of changes, many of
them imported tickets, becomes hard to browse. The folder is also managed differently from the rest of the design tree,
which gives each subsystem a home in a folder and a generated overview.

The scheme below was agreed with the user in the same conversation; the details it left open were settled when the
change was taken on (see the end).

## The agreed scheme

### File name

`<id>-<slug>.md`, for example `P-C12-plugin-support.md` or, for a smaller project, `AC-C12-plugin-support.md`.

- The leading id is the full change id, so the name still sorts and greps by id, and the file can be found from the id
  alone.
- The slug is lowercase ASCII, hyphen-separated, written once when the change is created and never renamed. It is a
  label, not the identity: a changed title keeps the old slug.
- The id in the name must equal the id in the `# <id> <title>` heading. A mismatch is a finding.

### Folder

`changes/<year>/<id>-<slug>.md`, with an optional `<source>` level: `changes/<year>/<source>/<id>-<slug>.md`.

- `<year>` is the year of the change's `Created:` date, `YYYY`. A change is filed in that year and never moves.
- `<source>` is the tracker a change was imported from, and is present only for imported changes (`jira`,
  `github`, ...). A change raised inside the project sits directly in the year folder.
- The path is fixed for the life of the change. Closing a change does not move it: the file is a record, and moving it
  would rewrite history and every link for no benefit.

### Fields

Two fields are added to the change record:

- `- *Created:* YYYY-MM-DD`: the date the change was raised or imported. It decides the year folder, and the two must
  agree.
- `- *Source:* <tracker>:<key>`: the external origin, for example `jira:APP-1234`. Absent, or `none`, for a change raised
  inside the project. When present, `<tracker>` must equal the optional `<source>` folder.

Both are ordinary `- *Name:* text` fields, parsed like `Spawned:` and `Outcome:`.

### Index

A generated `design/changes.md`, next to `design/STATUS.md`, replaces browsing the folder. It is written by the build,
never edited by hand, and lists every change grouped by year and then status, with the id, title, status, scope, created
date, source and spawned ids, each linking to its file.

`design/changes.md` is a build artifact like `STATUS.md`, so it joins the default names that the layout checks do not
read as design docs (`MI-D12`); a project that moves its docs folder moves it too.

## Why not the alternatives

- **Folders by status** (`open/`, `done/`): every transition moves the file. A change file is a record, so its path
  should be stable.
- **Folders by scope or layer** (`changes/project/`, `changes/m/`): the scope of a change can move (`MI-D7`), so the
  folder would either drift from the field or force a rename. Scope already belongs in the `Summary:` line and the
  generated views.
- **One file per scope, changes inside it** (the shape of `design.md`): it loses one-file-per-change, makes diffs and
  merge conflicts worse, and fights the reason for one file each, a later tracker sync.

## What this changes

- `MI-D8` (one flat changes folder) is superseded by a new approved decision. It is not edited in place.
- `docs/conventions.md`, "The tree" and "Changes", describes the new name, folders and fields.
- `change_files()` in `model/docs.py` walks `**/*.md` recursively instead of `*.md` in one folder, still skipping
  `README.md`. Duplicate ids across folders remain a problem, and `id-gap` still works from the parsed ids.
- The change checks gain the filename/id check and the `Created:`-folder check; the index joins the generated outputs.
- `init` writes its example change under the new layout (`cli.py` currently names `changes/C1.md`).
- The existing `C1.md`-`C20.md` are renamed and moved once, to `2026/<id>-<slug>.md` with a `Created:` date taken from
  the text or from git. This change file keeps the old `C21.md` name until the parser reads the new layout.
- Tests that build change fixtures and the `init` starter tree are updated, and a new finding kind is recorded in
  `CHANGELOG.md` (`TR-D5`).

## Settled by the user on 2026-12-07

- `Created:` is required on every change, not only on imported ones (`MI-D15`): a local idea has a date too, so the
  year folder always has a source. A change without it is `change-created` (`MI-D16`).
- A stale or missing `design/changes.md` is a finding like `status-stale`, `changes-stale` (`OV-D24`), not only a build
  step: `check --strict` then catches an index that was not regenerated.
- The index is one page, with no pagination by year (`OV-D24`). A project with thousands of changes reads the JSON,
  which already carries all of them; splitting the page by year is a later rendering choice, not something this change
  needs.

## Questions to settle when accepted

None.
