# P-C65 Drop the Reading list from implementation.md

Summary: P-C65 Status: done Scope: project Desc: remove the `Reading list` section of `implementation.md` and its checks (`reading-missing`, `reading-unknown`, `reading-superseded`), and point an implementer at the decisions the next item covers instead.

- *Created:* 2026-12-15
- *Spawned:* `MI-D30`, `CX-D25`, `MI-I14`, `CX-I19`
- *Outcome:* The Reading list is no longer part of `implementation.md` (`MI-D30`): the tool does not read it and the
  working rule is Seams, then the decisions the next item covers. `reading-missing`, `reading-unknown` and
  `reading-superseded` are removed, and the always-on `reading-list-unsupported` reports a leftover section and tells the
  AI to delete it (`CX-D25`). Every `implementation.md` here and in `examples/minimal` has lost the section.

The `Reading list` section of each `implementation.md` is meant to name "the decisions an implementer must read, in order,
and nothing else". In practice it does not narrow anything:

- `reading-missing` (`src/dq_design/checks/cross.py`) reports every decision an item covers that the list leaves out, so
  each new item has to add its decisions. The list is then always a superset of the Coverage table, which already names
  every live decision of the subsystem. In `design/tool/cli/implementation.md` it is `TC-D2` to `TC-D66` with a few gaps,
  plus `MC-D8` to `MC-D10` and `TR-D20`: "read everything".
- The "in order" part carries nothing: the entries are numeric ranges.
- A curated short list would give an implementer more, but dq-design is for an AI making progress under human
  supervision. A human will not keep a curated list up to date, and often cannot say what belongs on it.

What to change:

- Remove the `Reading list` section from the `implementation.md` format, and the three checks `reading-missing`,
  `reading-unknown` and `reading-superseded`. The tool never deletes the section itself.
- Add one check in their place, a new finding kind (for example `reading-list-unsupported`, added to `config.py`), that
  reports an error for every `implementation.md` that still has a `Reading list` section. Its message says the section is
  no longer supported and that the AI should remove it. A project that consumes dq-design then cleans itself up the first
  time it runs `build --strict` on the new release. The check stays; it is not a transition aid to be dropped later.
- The ids the lists name (such as `MC-D8` and `TR-D20`) are not moved anywhere. The list goes, and an id that no item
  covers is not carried over to Seams.
- Change the working rule from "read the subsystem's Reading list and Seams" to "read Seams, then the decisions the next
  item covers". This is in `src/dq_design/skill/guide.md`, `docs/conventions.md` and the bundled copy of it under
  `src/dq_design/skill/references/`.
- `MI-D5` (it names `Reading list` among the fixed section names) and `CX-D19` (it names `reading-missing`) are
  approved. They are not superseded, because most of what they say stands: the new decisions `MI-D30` and `CX-D25` each
  say they replace that one name, in the way `MI-D28` replaces part of `MI-D23`.
- Remove the section from every `implementation.md` in `design/`, from `examples/minimal`, and from the fixtures and
  tests in `tests/test_checks.py`. Remove the finding kinds from `src/dq_design/config.py`.
- `CHANGELOG.md` records the removal of the three finding kinds and the new one (`TR-D5`), and says that a project whose
  `implementation.md` files still carry the section gets the new error until it deletes them.
- In this repository the sections are removed by hand (they would otherwise fail `build --strict`).

## Questions to settle when accepted

None. Both questions raised on recording were answered by the user on 2026-12-15: the tool reports a leftover `Reading
list` section as an error that tells the AI to remove it (it neither ignores the section nor deletes it), and ids named
only in a Reading list are not moved anywhere. The answers are in the wording above.
