# P-C93 Tighten the syntax of the Summary line and the fields of an implementation item

Summary: P-C93 Status: done Scope: MI Desc: The heading, the Summary line and the fields of an implementation item are read loosely, so a malformed one is partly accepted, partly dropped and partly misread as prose; give them one grammar module in the manner of `P-C86` and `P-C90`, with closed fields, ids-only lists and a finding for a line that looks like one but is not.

- *Created:* 2026-12-17
- *Spawned:* MI-D44, CX-D34, MI-I24, MI-I25
- *Outcome:* Done on 2026-12-17 through MI-D44, CX-D34 and the items MI-I24 and MI-I25. One pure module, `item_grammar.py`, reads the heading, the Summary line and the fields of an implementation item, and the model reads only it. `check` reports `item-malformed` (in the ratchet) in place of the model warnings for an unreadable Summary line and for `Blocked By` on the wrong status. `migrate tags` rewrites a trailing period, `none` and `nothing` in an ids list and the spacing of a Summary line, and lists the other rejected lines. The manual, the guide and `CHANGELOG.md` say what is closed.

Raised by the user on 2026-12-17, who asked, while `P-C90` was being widened to the Summary line and fields of a change and
a goal, for the same treatment of an implementation item. This change is the record only: no decision is written and
nothing is implemented. It should follow the design of `P-C86` (the first line of a decision, a question and a research
topic) and `P-C90` (a change and a goal), and where the three overlap it should reuse their module and their words.

## What is enforced today

Read from the code on 2026-12-17: `summary_re` in `src/dq_design/grammar.py`, `parse_impl`, `classify_impl` and `item_fields`
in `src/dq_design/model/impl.py`. Probed on the tree: this repository's 8 implementation files (204 items) and healthly's
25 (314 items). No probe has been run against the fixture of `tests/test_checks.py`, so the cases below are to be added to
it as the probe was for `P-C86`.

**The heading** is `### <id> <title>`. The id is read with a `\b` after it and the title is optional and free.

**The Summary line** is `Summary: <id> Status: <word> Blocked By: <ids> Desc: <text>`, one per item, directly under the
heading (`item-summary`). What the pattern accepts:

- Any run of spaces between the parts (`\s+`), and a `Blocked By:` field that is free text up to `Desc:`.
- An empty `Desc:`.
- A `Summary:` line anywhere in the file, under a heading or not: a copy of one in prose defines the item a second time.
- The status words are `todo`, `blocked`, `in progress`, `done` and `dropped`, with `Blocked By` empty unless the word is
  `blocked` (a `blocked` item with nothing in `Blocked By`, and the reverse, are each reported once the line is read).
- `Blocked By` is read by splitting on commas, so two ids joined by ` and ` are one id that does not exist; bare subsystem prefixes
  are allowed when the subsystem has no item yet.

An unreadable Summary line is a problem and the item is then not counted, but the message says only that it is unreadable.

**The fields** (`- *Name:* text`, read by `item_fields`, the reader also used for changes and goals):

- A line that is almost a field (`- *Covers*:`, `* *Covers:*`, a name with a digit or a hyphen) is dropped without a word,
  and the item then lacks the field.
- A field written twice is joined, so a second `Covers:` adds to the first.
- A name nothing reads is kept silently.
- `Covers`, `Implementation Item Dependencies` and `Builds On` take any text, and only the ids found in it by a pattern
  count: `Covers` keeps decision ids only, `Implementation Item Dependencies` implementation item ids only, `Builds On`
  every id. A word such as `nothing` or `none` where the ids should be is read as an empty list.
- `Evidence` has its spaces, backticks and periods stripped before it is read, and `Manual:` is found by a pattern in the
  whole body, field or not.

**What the tree really contains.** It decides what can be required without rewriting records:

- All 204 Summary lines here and all 314 in healthly have the plain shape, with a status word of todo, blocked, done or
  dropped (none is `in progress`), and none has an empty `Desc:`. Every heading has an id and a title.
- This repository uses the fields `Covers`, `Deliverables`, `Done when`, `Implementation Item Dependencies` (202 of 204),
  `Evidence` (195, the done ones) and `Known gaps` (5). Healthly adds `Builds On` (7), and also `Dropped` (1) and `Seam
  change` (2), which nothing reads.
- The `Implementation Item Dependencies` of 17 items here say `nothing` or `none` in place of ids. In healthly all 314
  end the list with a period (a list of ids, then `.`).
- **Prose in `Covers`.** In healthly, 312 of 314 items follow the decision id with a parenthetical statement of what the
  item takes from the decision (a decision id in backticks, then a sentence in parentheses such as "a plan is a program, arguments, optional stdin and a description…"). The
  parser keeps the ids and ignores the rest. Here, 1 item says `none`.
- No file here has a duplicated field.

## Proposed (to be recorded as decisions when the change is accepted)

- **One grammar module for the heading, the Summary line and the fields of an implementation item**, pure like
  `tag_grammar.py` and the module of `P-C90`: it returns the line read, a malformed line with every reason (naming the rule
  and the fix), or nothing. The Summary line has the shape `Summary: <id> Status: <word> Blocked By: <ids> Desc: <text>`,
  with one space between the parts, a non-empty `Desc:`, and `Blocked By` an ids list (`, ` or ` and `, or bare subsystem
  prefixes) that is empty unless the status is `blocked`.
- **The words** stay `todo`, `blocked`, `in progress`, `done` and `dropped` (`TC-D81`). They are bare words, as in the
  first line of a decision, so `in progress` is the one word with a space, and `blocked-ish` or `done by bob` are not words.
- **The fields.** A field line is `- *Name:* text`, once per item, and the names are closed: `Covers`, `Deliverables`,
  `Done when`, `Implementation Item Dependencies`, `Builds On`, `Evidence`, `Known gaps` and `Manual`. A bullet that looks
  like a field and does not match, an unknown name and a repeated name are findings. `Implementation Item Dependencies` and
  `Builds On` hold ids only, plain or in backticks, separated by `, ` or ` and `, or are empty; `Covers` holds decision ids
  and whatever is decided in question 1. `Done when`, `Deliverables` and `Known gaps` keep their free text and their nested
  bullets; the paths in `Deliverables` and `Evidence` are checked as they are now.
- **A line that tries to be a Summary line.** A line that starts with `Summary:` (in any case) and is not read, a Summary
  line outside the item it names, or a second one, is reported with the rule instead of the file only being called
  unreadable.
- **Checks.** A finding kind joins `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry, or the test that guards the list
  fails), with a name like `item-malformed`, in the ratchet so that a consumer baselines it and is not stopped before it
  migrates. The existing kinds that now overlap (`item-summary`, the unreadable-line problem) are kept or folded into it,
  and a change of a finding kind or subject goes in `CHANGELOG.md` (`TR-D5`).
- **The migration** is `migrate tags`, extended: a trailing period, `nothing` or `none` in a list, and the spacing of a
  Summary line are mechanical; the rest is listed with file, line and reason, as for items. It is a dry run unless
  `--write` is given, idempotent, and refuses to write over uncommitted changes to the files it would touch.
- **Text and tests.** `conventions.md`, `model-files.md` and the guide say what is closed; the tests add one case per row of
  the probe above and keep the clean cases (`ConfigTests`'s variant must still check clean). healthly is checked when it
  bumps its pin.

What is not in this change: the text of `Desc:`, `Done when`, `Deliverables` and `Known gaps`; the `Coverage` table and the
`*Status:*` line of the file header, which are read by their own checks (`header-status`, `coverage-missing`) and could
have a change of their own; the `[tracked: …]` markers in `Known gaps`; and the rules on which decisions an item may cover.

## Questions to settle when accepted

1. *(done; by MI-D44)* What may follow the ids in `Covers`? Healthly's 312 parentheticals say what the item takes from the decision, and a
   rule of ids only would mean rewriting nearly every item there. I recommend allowing an optional parenthetical after each
   id, `` `XX-Dn` (text) ``, with the text free but balanced, and nothing else; and keeping ids only for the other two lists.
2. *(done; by MI-D44)* Does an implementation item's `blocked` word take the clause form of the other kinds (`Status: blocked; by <ids>`, with
   `Blocked By:` dropped) or keep its column? The Summary line is a different shape from a tag, `Blocked By` is read in many
   places (`ready`, `show`, the blocker checks) and every one of the 518 items would change. I recommend keeping the
   column, and saying so in the decision, so that the one spelling that differs from `P-C86` and `P-C90` is deliberate.
3. *(done; by MI-D44)* Are the unknown fields of healthly (`Dropped`, `Seam change`) an error, or does the project list its own extra names in
   `dq-design.toml`? A setting is a new surface (`TC-D81` fixed the words for this reason), so I recommend an error, with
   the migration listing them for a person.
4. *(done; by MI-D44)* Is a trailing period, or `nothing` and `none`, in an ids list migrated by the tool or reported? I recommend migrated,
   since the meaning is clear and healthly alone has 314 periods.
5. *(done; by MI-D44)* Is `in progress` kept? No item in either repository uses it, but it is a word of the grammar, and removing it would be a
   separate decision from this tightening. I recommend keeping it.
