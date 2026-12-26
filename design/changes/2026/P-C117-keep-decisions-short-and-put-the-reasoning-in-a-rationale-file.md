# P-C117 Decisions stay short and normative, and the reasoning goes in a rationale file

Summary: P-C117 Status: done Scope: project Desc: The guides tell the AI to keep a decision to the rule and put the why in an optional rationale file beside its subsystem's design.md, and a length warning flags a long decision body.

- *Created:* 2026-12-23
- *Spawned:* MI-D52, MI-D53, CX-D48, CX-D49, CX-D50, CX-D51, TC-D117, TC-D118, MI-I30, CX-I40, TC-I117
- *Outcome:* Done 2026-12-26. A decision may carry a `rationale` tag clause and an optional `rationale/<id>.md` file; `show` prints a root-relative pointer and the file with `--rationale`. New findings: `rationale-orphan`, `rationale-missing`, `decision-too-long` (`[checks] decision_max_chars`, default 1400, held by the baseline; 55 existing decisions baselined) and `decision-multiple-lists`. Guides carry a short core, the references the detail.

Raised by the user on 2026-12-23, with `P-C115` and `P-C116`, as the part that keeps dead text from building up again.
On 2026-12-26 the user added the rationale file and dropped the measure of dead text (see below).

Two parts:

- **Short, normative decisions.** A decision holds the rule only. The reasons, the alternatives and the history belong in
  the decision's rationale file (below), the change file or the research file, which stay as records. Then a superseded
  decision costs one line, and little is lost when its body is archived. The wording goes in the skill and in
  `docs/conventions.md`. The rule cannot be enforced in general, so a length finding (on by default, held by the baseline
  ratchet, with a limit in characters as a setting) flags a decision body that is much longer than the others, and its message names the rationale
  file as the place for the reasoning.
- **A rationale file for a decision.** A decision does not need a change, so the reasoning behind it needs a home of its
  own. A decision may have one rationale file, `<docs>/<layer>/<subsystem>/rationale/<decision id>.md`, holding the
  alternatives considered, the trade-offs and why this rule was chosen. It is not an item type: it has no id series, no
  status and no row in the overview, and it is keyed by the id of the decision it explains. It is not research: research
  records what is true outside the project, a rationale records why the project chose a rule, and a rationale may cite
  research topics. It is non-normative (the decision is the rule). `show` prints the decision and one pointer line to the
  file, and prints the file only when asked (a flag to be named); the guide tells the AI not to open it otherwise.

What the user settled on 2026-12-26:

- The name is `rationale`, not `evidence` (evidence suggests facts, which is what research holds).
- One optional file per decision; a decision needs none. The file is named by the id alone (`rationale/<decision id>.md`,
  no slug): it is read through its decision, never by itself as a change is.
- The approval guard does not apply to a rationale file: the decision is the rule, and the file stays editable.
- Checks apply: a rationale file whose name is not the id of an existing decision (an orphan or a malformed name), and a
  decision that points at a rationale file that does not exist. The new kinds go in `config.py` and `CHANGELOG.md`.
- Archiving a superseded decision does not move its rationale file; it stays where it is as a record.
- No migration command for now: existing long decisions are trimmed by hand (a command that splits them can be a later
  change).
- A decision with several points writes them as a Markdown numbered list, one per line, so that the numbers stay the
  references but the points are not run together in one line (`MI-D52` (7)). No migration of existing decisions.
- A decision has at most one numbered list (none is fine), and a check enforces it, so that a citation's number names one
  point and a consolidation renumbers one list (`CX-D50`).
- No separate change for this: it is part of `P-C117`.
- The measure of dead text (a reported share of superseded text, ratcheted in `design-baseline.txt`) is dropped. `P-C115`
  already keeps superseded bodies out of `design.md` and out of what an agent reads, and in healthly and medialy almost no
  decision is superseded; the size of those repositories comes from long live decisions, which the two parts above
  address. If dead text builds up later, a count can be added then.

Things to watch:

- The length limit has to suit this repository and healthly, or be a setting.
- A rationale file must be registered like `archive.md` and the research findings files (read by the model and the HTML
  copies, not counted as an item), and a rationale file must not be reported as an unknown file.
- A superseded decision's rationale file is not read by default and not moved.
- The new finding kinds go in `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry) and in `CHANGELOG.md` (`TR-D5`).

## Questions to settle when accepted

1. *(done; by CX-D49)* What is the limit for the length warning (lines or words per decision body), and is it a setting in `dq-design.toml`? (Answered 2026-12-26: a setting, first 12 lines; changed the same day to `[checks] decision_max_chars`, default 1400, because a line count misses a decision written as one long line, as in medialy. The finding is on by default and held by the baseline ratchet, so a project baselines its long decisions once and a new long decision fails.)
2. *(done; by TC-D118)* Does the guide's wording apply to existing decisions (a project is asked to shorten them) or only to new ones? (Answered 2026-12-26: the guide also asks a project to shorten existing long decisions, in place and approved ones too: the AI rewrites the text and the user commits with the approval bypass variable set. A supersession would add a decision and make the file bigger.)
3. *(done; by TC-D117)* Which flag makes `show` print the rationale file (a flag of its own, or part of `--history`)? (Answered 2026-12-26: a flag of its own, `--rationale`.)
4. *(done; by CX-D49)* Does the length warning fire only on a decision with no rationale file, or on every long decision? (Answered 2026-12-26: every long decision.)
5. *(done; by MI-D52)* Is the rationale folder per subsystem (beside `research/`), and is its name a setting or fixed (`TC-D81`)? (Answered 2026-12-26: per subsystem, fixed name.)
6. *(done; by MI-D52)* How does a decision point at its rationale file, so that a missing file can be reported? (Answered 2026-12-26: a `rationale` clause in the decision's tag; the tag-only edit on an approved decision is proposed in `MI-D53`.)
