# P-C22 Name research findings after their item

Summary: P-C22 Status: done Scope: MI Desc: A research findings file is named `<id>-<slug>.md`, its heading names the same id, and the `done: research/` path must match.

- *Created:* 2026-12-07
- *Spawned:* `MI-D13`, `MI-D14`, `MI-I5`
- *Outcome:* All 40 findings files are named `<id>-<slug>.md` and headed after their topic, every `done:` path is
  updated, and the tool reports a missing or misnamed file (`MI-D13`, `MI-D14`, `MI-I5`).

Raised by the user on 2026-12-07, following P-C21. A change file is to carry its id and a slug in its name (`P-C21`); a
research findings file still carried only a slug (`research/beads.md`), so from `MI-R1` alone there was no way to find
the file without reading the `done:` path in `design.md`. Naming it after its item makes the same id-to-file lookup
work for both kinds.

## The rule

A file that holds exactly one item is named `<id>-<slug>.md`; a file that holds many items is named by subject. A change
and a research findings file are the two one-item files, so both take the id-and-slug name. A research file becomes
`research/<id>-<slug>.md`, for example `research/MI-R16-openspec.md`. In the register the only part that changes is the
tag: `*(done: research/MI-R16-openspec.md)*`.

The location does not change: the file stays in the subsystem's `research/` folder, which already bounds it, so none of
the year or source partitioning of P-C21 applies. Only the filename and the `done:` path change. The leading id is the
full id, not the short `R16`, so the name is still unambiguous if the file is copied out of its folder.

## The reciprocal check

The tool did not read filenames, and a `done: research/<file>.md` path was only text, so nothing noticed a file that
was missing or misnamed. The check is:

- the path named in a `done:` research tag exists;
- the file name starts with that research item's id;
- the file's heading names the same id.

The last rule exposes an existing problem. Of the 40 research files, 38 still had the template heading
`# XX-Rn: what dq-design can learn from ...`, not their real id; only the files of `MI-R1` and `MI-R2` named the item.
`check --strict` stayed clean because `XX` is not a prefix of any subsystem, so the tool treated the heading as ordinary
text. The same pass corrects those headings.

## What this changes

- `docs/conventions.md`, the research tag example and the "Status tags" table, describes the name and the reciprocal rule.
- `model/items/design.md` gains a decision for the one-item naming rule, shared with P-C21, or one for research that
  cites it.
- The change checks (or a new finding kind) gain the existence and filename/heading agreement checks; `CHANGELOG.md`
  records the kind (`TR-D5`).
- The 40 existing files are renamed once with `git mv`, their `done:` paths updated, and the 38 placeholder headings
  corrected.

## Settled by the user on 2026-12-07

- The heading becomes `# <id> <title>` like a change, and drops the colon: all 40 are reheaded.
- The filename uses the full id (`MI-R16-openspec.md`), as proposed above.
- The reciprocal check is two new finding kinds, `research-file-missing` and `research-file-name`, both on by default;
  a topic that is not `done` needs no path or file.
- The one-item naming rule is a general decision (`MI-D13`), which `P-C21` will cite or extend when it is implemented;
  C22's own record stays a change file named `C22.md`.

## Questions to settle when accepted

None.
