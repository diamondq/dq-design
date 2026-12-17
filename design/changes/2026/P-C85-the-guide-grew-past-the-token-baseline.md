# P-C85 Two outputs are above the token baseline

Summary: P-C85 Status: rejected Scope: TC Desc: `skill` is 15 bytes and `skill --reference conventions.md` 2076 bytes above `design/token-baseline.json`, so `MeasureTests::test_tc_d75_the_snapshot_holds_the_size_of_each_output_on_the_fixture` fails until the growth is accepted or cut.

- *Created:* 2026-12-16
- *Spawned:*
- *Outcome:* The user said on 2026-12-16 that the token count may grow; the growth was accepted with `baseline update --allow-new`, in the commit of `TC-I73`.

Found while implementing `TC-I73` (`P-C81`). Two sizes are above the snapshot, and the snapshot only shrinks (`TC-D75`):
`baseline update` refuses a size above it without `--allow-new`, which an implementer never passes, so the user has to
choose.

- `skill` (the guide) is 8499 bytes and the snapshot holds 8484. The same 8499 comes from the source of `HEAD` without the
  `TC-I73` work: the commit that recorded `P-C83` corrected `src/dq_design/skill/guide.md` (text that still described
  status words as configurable) and made it 15 bytes longer without updating the snapshot.
- `skill --reference conventions.md` is 67476 bytes and the snapshot holds 65400. `TC-I73` added the section "Timing the
  tool" (about 2 KB), which its Deliverables ask for in `docs/conventions.md`, and that page is the rendering of the
  bundled reference (`TC-D79`), so the reference grows with it.

Options: cut the guide by 15 bytes and the new section (or other text of the reference) by what it added, or accept the
growth with `baseline update --allow-new` and say so in the commit.

## Questions to settle when accepted

None.
