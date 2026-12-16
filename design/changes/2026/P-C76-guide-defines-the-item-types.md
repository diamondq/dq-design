# P-C76 The guide defines the item types

Summary: P-C76 Status: done Scope: TC Desc: The guide an AI agent loads says what each item type is, where it starts and who may move it on, so that an agent that reads only the skill and the guide picks the right type.

- *Created:* 2026-12-16
- *Spawned:* `TC-D80`, `TC-I66`
- *Outcome:* `dq-design skill` has an "Item types" list for the six types (`TC-D80`, `TC-I66`). The guide grew from
  7604 to 8484 bytes (about 304 tokens), which the user approved on 2026-12-16.

Raised by the user on 2026-12-16: an agent that only runs the `dq-design` skill and its guide does not learn that a goal
is an item type of its own. The guide and the stub mention goals only in passing (`--target`, `show`, "implement a change
or a goal"). The definition, the file location, the statuses and the rule that only a person marks a goal `done` are in
the "Goals" section of `conventions.md`, which an agent reads only if it follows the pointer.

The other types are uneven. The guide gives decisions, questions, research topics and implementation items an id form
and rules, but not what each is or when to choose it over a neighbour (question, research topic or proposed decision;
goal or change). The definitions exist in `conventions.md` ("Items and ids", "Changes", "Goals") and `decisions.md`
("A change records an idea"); the guide does not carry them.

Proposed: a short "Item types" list in `src/dq_design/skill/guide.md`, one line per type (decision, question, research
topic, implementation item, change, goal), taken from the text in `conventions.md` and `decisions.md` so that the
definitions do not drift. Each line says what the type is, where it lives, what status it starts in, and who may move it
on where that is not the agent (only the user approves a decision, only the user marks a goal `done`). It does not list
every status: the full lists are in `conventions.md`, the words are configurable per project, and the checks reject a
wrong one. The starting statuses are `*(proposed)*` (decision), `*(open)*` (question), `*(todo)*` (research topic),
`todo` (implementation item), `open` (change) and `planned` (goal; confirmed by the user on 2026-12-16). The list
replaces the repeated id letters in the "IDs are permanent" rule. The added size is measured with `measure --compare`
and held by the token baseline (`TC-D75`).

## Questions to settle when accepted

1. *(settled by TC-D80)* Is the list of item types in the guide (about 20 lines) worth its tokens, or should it be
   shorter, or in `SKILL.md` instead?
2. *(settled by TC-D80)* Do the lines show the starting status and who may move it on, as proposed, or all statuses, or
   none?
3. *(settled by TC-D80)* How does a research topic differ from a question in one clause (proposed: fact-finding, not a
   choice)?
4. *(settled by TC-D80)* Do the guide's other copies (`.agents/skills/`, `.claude/skills/`, `skills/dq-design/`) come
   from `guide.md` and the stub by a command, or are they edited by hand?
