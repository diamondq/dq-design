# Ratchet

*Depends on:* `CX`, `CS`.
*Used by:* `OV`, `TC`.

The baseline file and the rule that findings only go down (`src/dq_design/build_overview.py`: `fingerprint`,
`subjects`, `partition`, the baseline read and write).

## Decisions

- **CR-D1** *(approved)* **Baseline of adopted findings.** The baseline lists the findings that existed when a project adopted the tool.
  `--strict` fails on a finding not in it and on an entry no longer found. The file only shrinks: adding to it needs
  `--allow-new`, which an automated implementer never passes.
- **CR-D2** *(approved)* **Finding identity by kind and subjects.** A finding is identified by its kind and its *subjects* (item ids, decision-named
  test functions, file paths without `:line`), computed from the message, so a reworded message or a moved line does
  not make a baselined finding look new. The 71 places that emit findings were not touched to get this.
- **CR-D3** *(approved)* **Every finding names a subject.** Every finding names at least one subject (a kind that names only bare prefixes gets
  an extra pattern); a test fails for any finding of the test cases that names none.
- **CR-D4** *(approved)* **Baseline format 2 header.** The baseline file starts with `# dq-design baseline format: 2`. A file without the
  line is format 1 and is still matched the old way, with a notice when it has entries; `baseline update` rewrites it as
  format 2. A newer format than the tool reads is refused with exit 2.
- **CR-D5** *(approved; settles P-C34 question 5)* **Baseline growth notice.** Extends `CR-D1`: `check` and `build` print a
  baseline-growth notice. (1) The baseline file in the working tree is compared with the same file at git `HEAD`, as
  the approval guard compares the design docs. (2) Each line the working-tree file has and `HEAD` does not is listed
  after a one-line heading that says the baseline grew by that many entries, and the notice is printed before the
  `Next:` line of `TC-D22`. (3) The notice is not a finding: it never changes the findings, the exit status or the
  JSON, and it does not need `--allow-new` or an entry in the baseline. (4) Nothing is printed when the file is
  unchanged, shrank, is not in a git repository, has no `HEAD`, or is new in the repository (the first commit holds
  the whole baseline). (5) The notice exists so that a hook (`TC-D29`) or CI log shows when a commit weakens the gate,
  without the hook carrying that logic itself.

## Questions

- **CR-Q1** *(deferred)* **Structured key for each finding.** Should every emit site carry a structured key, so a finding's identity is exact? Today the free
  text is not part of it: two `gap-untracked` findings of one item are told apart only by count, and `id-gap` is just
  the prefix and letter. It touches all 71 emit sites; do it if the looseness bites.
