# P-C127 A new decision, question or research topic puts its text on the line after the title

Summary: P-C127 Status: done Scope: TC Desc: The guide and the references tell an agent to write a new decision, question or research topic with the title alone on the first line and the text from the next line, which `MI-D54` already allows (the bold title is followed by a space or the end of the line), so the rule reads apart from its title; nothing is required, and the existing records are not reformatted.

- *Created:* 2026-12-26
- *Spawned:* `MI-D55`, `OV-D61`, `TC-D122`, `MI-I33`, `OV-I51`, `TC-I123`
- *Outcome:* A new decision, question or research topic is written with its title alone on its line and the text from
  the next line (`MI-D55`, `MI-I33`): the guide, the references, the stub, the `init` template and the examples show
  it, and a one-line record still checks clean. The HTML copies break the line after a title (`OV-D61`, `OV-I51`) and
  `show` prints the text after the title (`TC-D122`, `TC-I123`). Existing records are not reformatted.

Asked for by the user while reviewing the titles of `P-C124`: the title is only the bold lead-in, and the user thinks a
record looks better when the text starts on the next line, so that the rule stands apart from its title, for example:

```text
- **XX-Dn** *(approved)* **Change checks on by default.**
  The group of change checks is on by default, an exception to the rule of the release: ...
```

It is a preference for how a new record is written, not a requirement.

## What exists

- `MI-D54` (1) says the title is followed by "a space or the end of the line", so both forms are valid and nothing in
  the model or the checks needs to change.
- The guide (`src/dq_design/skill/guide.md`), `references/decisions.md` ("Writing a title") and `conventions.md` show
  the title and the text on one line. The 511 existing records of this repository are written that way.

## Proposed solution

1. The guide and `references/decisions.md` ("Writing a title") say to write a new record with the title alone on its
   line and the text from the next line, indented as the continuation of the list item, and show one example.
2. `dq-design init` templates and `examples/` use the same form, so that a new project starts with it.
3. No check is added and no finding is raised for the one-line form. The existing records are not reformatted.
4. A test that the guide text carries the example, and a `CHANGELOG.md` entry.

## Questions to settle when accepted

1. *(done; by MI-D55)* Is this guidance only (as proposed), or does it need a decision of its own, such as a decision
   that modifies `MI-D54`? The tool behaves the same either way. Answer: a decision of its own, `MI-D55`.
2. *(done; by MI-D55)* Should an agent that edits an existing one-line record move its text to the next line, or leave
   the form as it is? Answer: leave it (`MI-D55` (3)).
3. *(done; by OV-D61)* Do the HTML, Markdown and `show` outputs keep printing the title and the text on one line, or
   break after the title? Answer: break after the title in the HTML copies (`OV-D61`) and in `show` (`TC-D122`).

## To record when accepted

- A decision (proposed) only if question 1 says so.
- An implementation item for the guide text, the `init` template and the examples, the test and a `CHANGELOG.md` entry.
