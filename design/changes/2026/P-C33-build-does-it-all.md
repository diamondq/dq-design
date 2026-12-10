# P-C33 One command to refresh and verify: `build --strict`

Summary: P-C33 Status: done Scope: TC Desc: Make `build` always write the Markdown pages, run the checks and print the `Next:` line, so an AI runs one `build --strict` instead of `build --markdown` then `check --strict`, and deprecate `--markdown`.

- *Created:* 2026-12-09
- *Spawned:* `TC-D24`, `TC-I20`
- *Outcome:* `build` always writes the Markdown, runs the checks, takes `--target` and ends with the `Next:` line; `--markdown` is deprecated; the skill guide, migration reference, `dq-design-orca` skill, README and stale messages name `build --strict` (`TC-D24`, `TC-I20`).

Raised by the user on 2026-12-09. The skills, the README and the stale-finding messages all tell an AI to run `build --markdown` and then `check --strict`. The two steps depend on each other (`check` reports `status-stale` and `changes-stale` when the Markdown was not regenerated first), and forgetting the first gives a confusing failure.

`build` already runs the same checks as `check` and already accepts `--strict`, so the change is smaller than a new flag: the Markdown becomes part of every `build`, `build` ends with the `Next:` line, and the guidance names only `build --strict`. `check` stays read-only (`TC-D2`) for hooks and CI.

## Questions to settle when accepted

1. *(settled by TC-D24)* Does `build` print the `Next:` line? (Answered: yes, as `check` does.)
2. *(settled by TC-D24)* How is `--markdown` retired? (Answered: still accepted, does nothing, prints a one-line deprecation notice on stderr, removed in a later release.)
3. *(settled by TC-D24)* Is there a way to turn the Markdown off? (Answered: no, the aim is to simplify.)
4. *(settled by TC-D24)* Does `check` change? (Answered: no, it stays read-only and still reports stale Markdown.)
