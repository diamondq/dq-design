# Ratchet

*Depends on:* `CX`, `CS`.
*Used by:* `OV`, `TC`.

The baseline file and the rule that findings only go down (`src/dq_design/build_overview.py`: `fingerprint`,
`subjects`, `partition`, the baseline read and write).

## Decisions

- **CR-D1** *(approved 2026-12-06)* The baseline lists the findings that existed when a project adopted the tool.
  `--strict` fails on a finding not in it and on an entry no longer found. The file only shrinks: adding to it needs
  `--allow-new`, which an automated implementer never passes.
- **CR-D2** *(approved 2026-12-06)* A finding is identified by its kind and its *subjects* (item ids, decision-named
  test functions, file paths without `:line`), computed from the message, so a reworded message or a moved line does
  not make a baselined finding look new. The 71 places that emit findings were not touched to get this.
- **CR-D3** *(approved 2026-12-06)* Every finding names at least one subject (a kind that names only bare prefixes gets
  an extra pattern); a test fails for any finding of the test cases that names none.
- **CR-D4** *(approved 2026-12-06)* The baseline file starts with `# dq-design baseline format: 2`. A file without the
  line is format 1 and is still matched the old way, with a notice when it has entries; `baseline update` rewrites it as
  format 2. A newer format than the tool reads is refused with exit 2.

## Questions

- **CR-Q1** *(deferred)* Should every emit site carry a structured key, so a finding's identity is exact? Today the free
  text is not part of it: two `gap-untracked` findings of one item are told apart only by count, and `id-gap` is just
  the prefix and letter. It touches all 71 emit sites; do it if the looseness bites.
