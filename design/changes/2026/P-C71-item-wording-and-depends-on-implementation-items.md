# P-C71 Say "implementation item" where only implementation items are meant, and rename `Depends on items`

Summary: P-C71 Status: done Scope: project Desc: keep "item" as the generic word for every kind (decision, question, research topic, implementation item, change, goal), make every sentence that means only implementation items say so, and rename the field `Depends on items` to `Implementation Item Dependencies`.

- *Created:* 2026-12-15
- *Spawned:* `MI-D32`, `MI-D33`, `CX-D27`, `MI-I16`, `MI-I17`, `CX-I21`
- *Outcome:* The field is `Implementation Item Dependencies` (`MI-D32`) in the parser, the checks, the docs, the guide,
  the example, the tests and every `implementation.md` here, and the always-on `depends-on-items-renamed` reports the old
  name and tells the AI to rename it (`CX-D27`). "Item" stays the generic word; the guide, `docs/conventions.md`,
  `docs/model-files.md`, the help texts and the messages of the checks that mean only implementation items now say so
  (`MI-D33`). Approved decisions and the change and research files were not reworded.

Found in another session that used dq-design. The agent read "items" in `Depends on items` as implementation items only,
while the user meant the generic word. Both senses are in the design today:

- Generic: `MI-D2` ("five kinds of item"), `MI-D10` ("no other kind of item"), `MI-D21` ("a sixth kind of item, the goal").
- Implementation items only: `MI-D4`, the section and field names of `implementation.md`, "Work items" in
  `src/dq_design/skill/guide.md`, and the field `Depends on items`, which keeps only implementation item ids
  (`docs/model-files.md`, `MI-D18`, `MI-D23`).
- `guide.md` mixes the two: line 3 lists "decisions, questions, research topics, implementation items", while the
  `Spawned:` step says "the decision, item or question that settles it", where "item" means implementation item.

The tool's behaviour is right: `Depends on items` is a permanent record of the implementation items an implementation
item is built on, used for ordering and goal membership, and it is not read for readiness (`MI-D18`). The wording is the
problem, so the change fixes the wording and the field name, not the behaviour.

What to change:

- Keep "item" as the generic word for every kind. Wherever a sentence means only implementation items, it says
  "implementation item". Where a kind is meant, it says which: decision, research topic, question, change, goal. A list
  of kinds ends with "design, research and implementation items" where that reads naturally (`MI-D33`).
- Review the wording in `design/**/design.md` (approved decisions are not edited: a decision whose wording is unclear is
  answered with a new decision that replaces or modifies it, as the guide says), `src/dq_design/skill/guide.md`,
  `src/dq_design/skill/references/`, `docs/`, the `--help` texts, the generated overview texts and the messages of the
  checks.
- Rename the field `Depends on items` to `Implementation Item Dependencies` (`MI-D32`). The rename covers
  `src/dq_design/checks/cross.py`, `model/` (`build.py`, `ready.py`, `goals.py`), `output/markdown.py`, the docs and
  bundled references, `examples/minimal`, the fixtures in `tests/test_checks.py` and every `implementation.md` in
  `design/`.
- Add a check that reports every `implementation.md` still using the old field name as an error, a new finding kind
  (`depends-on-items-renamed`) added to `config.py`, whose message gives the new name and tells the AI to rename it
  (`CX-D27`). A project that consumes dq-design then fixes itself on the first `build --strict` of the new release, in
  the way `reading-list-unsupported` does (`P-C65`). The check stays; it is not a transition aid to be dropped later.
- `MI-D5` fixes the field names and `MI-D18`, `MI-D20` and `MI-D23` name the old one. They are approved and are not
  superseded: `MI-D32` says it replaces that one name, as `MI-D30` and `CX-D25` do for `Reading list`.
- `CHANGELOG.md` records the rename and the new finding kind (`TR-D5`).

Not part of this change: a field that takes the ids of every kind, for an item that builds on a decision or another
kind of item without covering it. That is `P-C72`.

## Questions to settle when accepted

1. *(settled by MI-D32)* What is the new name of the field? (Answered 2026-12-15: `Implementation Item Dependencies`.)
2. *(settled by MI-D32)* Should the field also accept the other ids that `Blocked By` accepts? (Answered 2026-12-15: no,
   it is renamed to say implementation items only; the other kinds get a field of their own, `P-C72`.)
3. *(settled by MI-D33)* Does `Spawned:` keep its name? (Answered 2026-12-15: yes.)
