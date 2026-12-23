# P-C117 Decisions stay short and normative, and the share of dead text is measured

Summary: P-C117 Status: open Scope: project Desc: The guides tell the AI to keep a decision to the rule and put the why in the change or research file, a length warning flags a long decision body, and a ratcheted figure reports how much of the design text is superseded or dropped.

- *Created:* 2026-12-23
- *Spawned:*
- *Outcome:*

Raised by the user on 2026-12-23, with `P-C115` and `P-C116`, as the part that keeps dead text from building up again.

Two parts:

- **Short, normative decisions.** A decision holds the rule only. The reasons, the alternatives and the history belong in
  the change file or the research file, which stay as records. Then a superseded decision costs one line, and little is
  lost when its body is archived. The wording goes in the skill and in `docs/conventions.md`. The rule cannot be enforced
  in general, so a length warning (a finding, off by default, with a limit to be settled) flags a decision body that is
  much longer than the others.
- **Measure the dead text.** `build` reports the share of design lines that sit in superseded or dropped decisions (and,
  once `P-C115` is done, the size of the archive), and the figure is ratcheted in `design-baseline.txt` so that it can
  only fall once it has been brought down. Without a number, the cleanup never gets scheduled.

Things to watch:

- The length limit has to suit this repository and healthly, or be a setting.
- A ratchet on a share can fall because live text grew, not because the dead text shrank, so the figure should be lines of
  dead text as well as the share.
- The new finding kinds go in `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry) and in `CHANGELOG.md` (`TR-D5`).

## Questions to settle when accepted

1. What is the limit for the length warning (lines or words per decision body), and is it a setting in `dq-design.toml`?
2. Is the dead-text figure printed by `build`, by `ready`, or by a command of its own, and does the overview show it?
3. Is the ratchet on the number of dead lines, on the share, or on both?
4. Does the guide's wording apply to existing decisions (a project is asked to shorten them) or only to new ones?
