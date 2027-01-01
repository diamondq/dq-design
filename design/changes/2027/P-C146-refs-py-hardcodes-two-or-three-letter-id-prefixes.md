# P-C146 The common reader of references accepts only two or three letter subsystem prefixes

Summary: P-C146 Status: deferred Scope: project Desc: `refs.py` (`MI-D62`) hardcodes `[A-Z]{2,3}` for the prefix of a decision, question, research topic or implementation item id, so a project whose `[ids] prefix` allows a longer prefix has its references refused.

- *Created:* 2027-01-01
- *Spawned:*
- *Outcome:*

Observed on 2027-01-01 by the child of the `P-C139` run, which wrote `refs.py`. The user asked to record it and defer it.

## What was found

1. **`refs.py` fixes the prefix length.** `src/dq_design/refs.py` (lines 20 to 24) builds `ID`, `DEC`, `QUE`, `RES` and
   `ANY` from `[A-Z]{2,3}`, and the change and goal ids from the letter `P-`. A reference such as `LONG-D3 (2)` is not
   read as an id by `read_decision_refs()`, `read_any_refs()` or the tag reader that uses them.
2. **The configuration allows more.** `config.py` (line 259) has `[ids] prefix` with the default `[A-Z]{2,3}` and
   `project_prefix` with the default `P`. A project may set another pattern, so the checks that use the setting accept a
   longer prefix and the common reader does not.
3. **Other places repeat the same pattern.** `tag_grammar.py` (lines 125 and 266, the record heading) and the test-name
   pattern in `config.py` (line 49, `[a-z]{2,3}`) also hardcode two or three letters, so a fix that touches only
   `refs.py` leaves the record headings and the test names limited.
4. **A workaround exists.** `MI-I42` works around the limit for the projects that use other prefixes. No project of
   the five that use dq-design has a longer prefix, so nothing is broken today.

## What the user wants

The prefix of a subsystem may be any length that the `[ids] prefix` pattern allows, and the common reader, the tag
grammar and the record heading read it from the one setting instead of each repeating `{2,3}`.

## Why deferred

No project needs a longer prefix yet, and the fix touches the tag grammar, the reader of references, the record heading
and the test-name pattern together. The user put it off on 2027-01-01 until a project needs it.

## Questions to settle when accepted

1. Does `refs.py` build its patterns from the `Grammar` (`[ids] prefix`) or does the default become an open length such
   as `[A-Z]{2,}`, a change of the default that also changes what `id-unknown-prefix` accepts?
2. Does the `project_prefix` (`P`) also become a setting of the reader, and may it be longer than one letter?
3. Does the test-name pattern (`[a-z]{2,3}`) follow the same setting, and what happens to the existing test names?
