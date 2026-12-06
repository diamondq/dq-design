# Cross-file checks

*Depends on:* `MI`, `MC`.
*Used by:* `CR`, `OV`, `TC`.

The checks that read the whole design tree together (`src/dq_design/impl_checks.py`, `run`). The finding kinds and
what each one means are in `docs/conventions.md`.

## Decisions

- **CX-D1** *(approved 2026-12-06)* Every finding has a kind, and every kind is known to the configuration: either in
  a switchable group (`[checks]`) or in the list of other kinds. A test fails when a kind is emitted that the
  configuration does not know, so a new check cannot be added without a way to turn it off.
- **CX-D2** *(approved 2026-12-06)* Groups of kinds are switched in `[checks]` (approval_guard, manual, source,
  known_gaps, layout, changes, no_code_reason), and single kinds with `disable_kinds`.
- **CX-D3** *(approved 2026-12-06)* The approval guard compares the approved decisions of the working tree with git
  `HEAD`: an approved decision may not be edited, removed, reopened, or approved without a valid date. The person who
  really means it commits with the environment variable named by `[approval] bypass_env` set to `1` (default
  `DQ_DESIGN_ALLOW_APPROVED_EDIT`); automation and agents never set it. A guard finding is never written to the baseline.
- **CX-D4** *(approved 2026-12-06)* The manual checks are an optional group. The manual folder, the keyword of the
  `<!-- covers: ... -->` block and the stub marker are settings; their behaviour is the one healthly specified in its
  PS-D21 and PS-D27, now described project-neutrally in `docs/conventions.md`.
- **CX-D5** *(approved 2026-12-06)* Checks of changes: a done change whose spawned items are not all finished; an
  accepted change that spawned nothing; a change deferred until something already finished; a done or rejected change
  with no outcome; an unknown scope; a change folded into something that is not another change; a bad heading or
  Summary line. An unknown spawned id is an ordinary `dangling-ref`, and change ids take part in `id-gap`.
- **CX-D6** *(approved 2026-12-06)* The group of change checks is on by default, an exception to `TR-D5`: it can only
  fire on files in the changes folder, which no project had before changes existed.
- **CX-D7** *(approved 2026-12-06)* The checker never touches the network. Anything that talks to a tracker is a
  separate command.
- **CX-D8** *(approved 2026-12-06)* A check compares the default word of a status role, never a project's own word
  (`MC-D3`).
