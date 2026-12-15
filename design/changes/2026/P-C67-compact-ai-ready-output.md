# P-C67 Compact `ready --ai` output with one instruction

Summary: P-C67 Status: done Scope: OV Desc: `ready --ai` prints the header, one `AI Guidance:` line with a single instruction and one id, and a flat list of items, without the subsystems block, the follow-up hint, the section headings or the wave number.

- *Created:* 2026-12-15
- *Spawned:* `OV-D44`, `OV-I32`
- *Outcome:* The text of `ready --ai` is the header, one `AI Guidance:` instruction naming at most one id (waiting on a
  person first), and a flat list of `- ` lines with no headings, subsystems, follow-up hint or wave (`OV-D44`,
  `OV-I32`). The text without `--ai` and `--ai --json` are unchanged.

Seen in `ready --ai --target P-C66`. The output of `--ai` is read by an agent that runs `ready` again after every
item, and a lot of it costs tokens without helping the agent act:

```text
dq-design 0.3.8 · ready: 1, blocked: 2, waiting: 0, open changes: 0
target P-C66 (accepted): 3/6 done, next: MI-I15
AI guidance [ready-to-start]: 1 item(s) are ready to start (2 blocked, 0 waiting on a person, 0 open change(s)).
  next: Start MI-I15 (highest-ranked ready-to-start item).
  next: Answer from this output; run `--explain`, `--blocked`, `--waiting` or `--target <id>` only if the user asks to drill into an item or bucket.

Ready (1):
  MI-I15  [ready to start]  Read modifies and modified by in a decision's tag  (wave 0, unblocks 2)

Blocked (2):
  CX-I20  [blocked]  Guard and check the modifies tags  (blocked by: MI-I15 [item: todo])
  OV-I31  [blocked]  Show modifies and modified by in the copies  (blocked by: MI-I15 [item: todo])

Subsystems (3):
  MI-  93% done, 1 open items, 0 open questions, 0 proposed decisions
  ...
```

What to change, in the text output of `ready --ai` only (`--ai --json` and the output without `--ai` are unchanged, and
the `ai` key of the JSON stays as it is):

- Drop the `Subsystems` block.
- Drop the step "Answer from this output; run `--explain`, `--blocked`, `--waiting` or `--target <id>` only if the user
  asks to drill into an item or bucket". It is almost never followed up, and costs tokens every time.
- Drop the section headings (`Ready (1):`, `Blocked (2):`, ...) and the blank lines between sections. Each item is one
  line starting with `- `, and its `[stage]` tag already says which bucket it is in. The order stays: ready, in
  progress, blocked, waiting, then open changes. The `... N more` marker of a truncated section stays, in the same
  compact form.
- Drop the wave number from each item (`wave 0` is always 0 for a ready item, and the agent re-runs `ready` after each
  item). `unblocks N` stays.
- In a target view, the target line loses `, next: <id>`: it reads `target P-C66 (accepted): 3/6 done`.
- Replace the `AI guidance [state]: <summary>` line and every `next:` line with one line, `AI Guidance: <instruction>`,
  holding a single instruction that names at most one id. The instruction is the first of these that applies:
  1. Something is waiting on a person: "Ask the user to approve / answer / close ..." (the actions that apply, as
     `build_ai_guidance()` words them today, with no id).
  2. There are open changes: "Present the open changes, and accept one".
  3. An item is in progress: "Finish `<id>`" (the highest-ranked in-progress item).
  4. An item is ready to start: "Start `<id>`" (the highest-ranked ready-to-start item).
  5. An item is ready to refine: "Refine `<id>` ..." (the highest-ranked one).
  6. Only blocked items remain: "Nothing is ready. Resolve the blocker of `<id>`" (the blocker that unblocks the most).
  7. Nothing is left: "This target is done. Ask the user what to do next".

  The waiting instruction comes first even when items are ready to start: the user's part is done as early as possible,
  so the user can go away while the rest is built. The list below the line still shows the ready items.

  The instruction that depends on a target (a target view) looks only at the items of that target.

Expected output for the example above:

```text
dq-design 0.3.8 · ready: 1, blocked: 2, waiting: 0, open changes: 0
target P-C66 (accepted): 3/6 done
AI Guidance: Start MI-I15
- MI-I15  [ready to start]  Read modifies and modified by in a decision's tag  (unblocks 2)
- CX-I20  [blocked]  Guard and check the modifies tags  (blocked by: MI-I15 [item: todo])
- OV-I31  [blocked]  Show modifies and modified by in the copies  (blocked by: MI-I15 [item: todo])
```

Decisions: a new decision in the overview subsystem that refines `OV-D30`, `OV-D31` and `OV-D37` with `modifies` tags
(`P-C66`), not a supersession, because most of what they say stands. Also change:

- `build_ai_guidance()` and `_ai_lines()` in `src/dq_design/output/ready.py`, and the text renderer behind `--ai`.
- The `ready --ai` descriptions in `src/dq_design/skill/guide.md`, `docs/conventions.md` and the bundled copy under
  `src/dq_design/skill/references/`.
- The tests that assert on the old `--ai` text in `tests/test_checks.py`.
- `CHANGELOG.md` (the text output of `ready --ai` changes).

## Questions to settle when accepted

None. The three questions raised on recording were answered by the user on 2026-12-15: a ready-to-refine item and a
blocked-only queue get their own instruction (steps 5 and 6 above); the waiting instruction comes first even when items
are ready to start, so the user can finish their part and go away; and the guidance says nothing more about open
changes. The answers are in the wording above.
