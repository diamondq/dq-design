# P-C92 The `AI Guidance` line of `ready` skips an item held by someone else, as `--next` does

Summary: P-C92 Status: done Scope: TC Desc: `ready --ai` without `--next` can say `Start <id>` for an item that another holder has claimed, because `TC-D84` (5) makes only `--next` skip held items; the guidance line should skip them too.

- *Created:* 2026-12-17
- *Spawned:* `TC-D93`, `TC-I83`
- *Outcome:* `TC-D93` (approved) amends `TC-D84` (5); `TC-I83` makes `ready --ai` skip an item held by someone else in the `AI Guidance` line and print the skipped note.

Found while implementing `TC-I71` (claims read by `ready`), and raised by the implementer as an observation. `ready --next`
skips an item held by someone else and adds a note, and its `AI Guidance` line follows the filtered list. The combined
`ready --ai` (no `--next`) still builds its `Start <id>` line from the unfiltered list, so it can send an agent to an item
that another session or machine has already claimed, which is the collision `P-C80` set out to prevent. `TC-D84` (5) says
only `--next` skips held items, so this needs a decision that amends it.

The user decided on 2026-12-17 that `ready --ai` should skip held items too. The proposal: the `AI Guidance` line never
names an item held by someone else (an item held by the caller's own name is still named), the note "skipped, held by
someone else: ..." is printed as `--next` prints it, and the listed items keep their `held by` marks. A decision
amending `TC-D84` (5), a change to `model/ready.py` and `output/ready.py`, tests, and a `CHANGELOG.md` entry
(`TR-D5`, the output of `ready` changes).

## Questions to settle when accepted

None.
