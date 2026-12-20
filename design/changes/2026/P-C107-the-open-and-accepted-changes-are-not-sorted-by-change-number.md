# P-C107 The list of open and accepted changes is not sorted by change number

Summary: P-C107 Status: done Scope: OV Desc: the "Changes: open and accepted" list of `design-overview.html` (and of `STATUS.md`) follows the order of the file names, so `P-C107` comes before `P-C20`; sort it by the number in the change id, ascending.

- *Created:* 2026-12-20
- *Spawned:* `OV-D56`, `OV-I46`
- *Outcome:* the open and accepted changes list of `design-overview.html` and `STATUS.md` is sorted by the number of the change id, ascending (`OV-D56`, `OV-I46`); the model, the JSON and the changes index keep their order.

Raised by the user on 2026-12-20: in `design-overview.html`, under "Changes: open and accepted", `P-C20` is listed after
`P-C106`. This change is the record only: no decision is written and nothing is implemented.

What the code does today:

- `parse_changes` and `changes_folder` in `src/dq_design/model/docs.py` collect the change files with
  `sorted(glob.glob(...))`, a sort of the path strings. The model's `changes` list keeps that order.
- `html.py` (`live = [c for c in model["changes"] if c["status"] in LIVE_CHANGE]`) and `markdown.py` (the same line)
  filter that list and print it as it is, so both pages show the string order: `P-C100`, `P-C101`, ..., `P-C107`,
  `P-C20`, `P-C21`, ...
- The year folders (`changes/2026/`) also come into the string order of the path, so once a second year exists the list
  runs by year first, and only then by name.

The change is to sort by the numeric part of the id, so `P-C20` comes before `P-C100`. The number alone is not enough
for a key: the id is `<project prefix>-C<number>`, and the prefix is a setting, so the key is the number read from the
id, with the prefix as a tie-break only.

## Questions to settle when accepted

1. *(done; by OV-D56)* Which direction? Ascending (oldest first, `P-C20` before `P-C107`) is what the request says, and I recommend it. Newest
   first would put the newest ideas at the top, which suits a long list.
2. *(done; by OV-D56)* Where does the sort go? Option (a): sort the `changes` list once in the model, so every output (HTML, `STATUS.md`,
   the JSON of `OV-D2`, the changes index of `OV-D24`, the `ready` views) shows one order; the JSON order would change
   for a reader of it. Option (b): sort only in the two renderers of this list, leaving the JSON and the rest alone. I
   recommend (b): the request is about the overview list, and a changed JSON order needs its own decision (`OV-D2`).
3. *(done; by OV-D56)* Does the same apply to the other lists of changes? The changes index `design/changes.md` (`OV-D24`) lists the open
   changes in an order that is not plain string order (it showed `P-C101` to `P-C104` ahead of the done rows), so check
   what rule it follows before deciding; the deferred page `design-overview-deferred-changes.html` (`OV-D15`) is another
   candidate. I recommend the overview list and `STATUS.md` now, and the others only if they show the same fault.
4. *(done; by OV-I46)* Should the sort also be natural for the other ids shown (questions, decisions, research and items sorted by
   `D9` before `D10`, by the number)? A search found no sort of those in the renderers, so I take them to follow the order of
   the files, which is already numeric; this is a check for the implementation, not a decision.

## To record when accepted

- A decision (proposed; adds to `OV-D3` or `OV-D26`, whichever owns the list) for the order of the list and the key (the
  number of the id, ascending), including the year folders.
- An implementation item for the sort key in `html.py` and `markdown.py` (or in the model, per question 2), with a test
  that builds a fixture with `P-C20` and `P-C107` and asserts their order in both outputs, and a `CHANGELOG.md` entry
  (the generated order changes).
