# P-C83 A blocked status for decisions, questions and research topics

Summary: P-C83 Status: done Scope: TC Desc: A proposed decision, an open question or a todo research topic can be tagged as blocked by other items of any kind, so `ready` stops offering it until its blockers are finished and offers the blocker instead.

- *Created:* 2026-12-16
- *Spawned:* MI-D35, CX-D29, OV-D49, MI-I19, CX-I23, OV-I39
- *Outcome:* Done 2026-12-17 under `MI-D35`, `CX-D29` and `OV-D49`. A decision, question, research topic or change can be tagged `blocked by` other items of any kind, and `ready` follows the blockers (`MI-I19`). `blocked-by-unknown`, `blocked-by-finished`, `blocked-by-deferred`, `blocked-by-cycle` and `blocked-by-self` check the tag, and `change-deferred-finished` is retired (`CX-I23`). The overview pages carry a blocked column per kind and name each blocked item's blockers (`OV-I39`).

Raised by the user on 2026-12-16, after an AI implementing `P-C81` followed `ready` to the research topic `TC-R6` and found
it could not be done: `TC-R6` profiles the tool "on a generated one of 1,000 items", and the generator is the
implementation item `TC-I72`. `ready` offered `TC-R6` because it offers every `todo` research topic, and `TC-I72` was
offered as well, so the agent had to work the order out for itself from prose. The real order is `TC-I72`, `TC-R6`,
`TC-I73` (which is `Blocked By: TC-R6`), `TC-I74`.

The gap. Only an implementation item can wait on something (`Blocked By`, a `blocked` status). A decision, a question or a
research topic has only `deferred until XX-Dn`, which means "chosen not to do now" and puts the item in the overview's
"later" column and out of the active counts, and the target it names is one id of a decision or research kind. Work that
is wanted, and merely cannot start yet, has no way to say so.

What the user decided on 2026-12-16 (to be recorded as decisions when the change is accepted):

- **It applies to decisions, questions and research topics**, not only research.
- **A blocker can be an item of any kind**: a decision, a question, a research topic, an implementation item (and a
  change, as `Builds On` and `Blocked By` already allow).
- **It is one more fixed status word**, in the tables of `config.py`. P-C78 (`TC-D81`) made the words constants and a
  project file that sets one stops the run, so there is no setting and no translation to add.

Proposed:

- **The tag.** `*(blocked by XX-In, XX-Rn)*` replaces the first state of each kind: `proposed` for a decision, `open`
  for a question, `todo` for a research topic. The ids are a comma-separated list, as in `settled by`. The role is
  `blocked`, the word in `STATUS_DEFAULTS` is `blocked by`, and there is one counter per kind (`d_blocked`, `q_blocked`,
  `r_blocked`). A decision that is `approved`, `deferred` or `superseded`, a question that is already `settled`, `folded`
  or `dropped`, and a research topic that is `done` cannot be blocked. A question that is `open proposed by` is not
  blocked either: the decision that would answer it is the thing waiting for approval, and that decision can be blocked.
- **It clears like an implementation item's `Blocked By`.** A blocker is finished by the same test `ready` already uses
  (`_is_id_finished` in `model/ready.py`): a decision approved or superseded, a question settled, folded or dropped, a
  research topic done, an implementation item done or dropped, a change done, rejected or folded. When every blocker is
  finished the person who finished the last one changes the tag back (`proposed`, `open`, `todo`), the same
  housekeeping the guide already asks for implementation items. Until then `ready` counts the item as ready and the
  check below reports the stale tag, as it does for a finished `Blocked By` entry.
- **`ready`.**
  - A blocked decision is not listed under "proposed decisions to approve", a blocked question not under "open questions
    to answer", and a blocked research topic is not "ready" (the rule that every `todo` research topic is ready then
    reads "every `todo` research topic").
  - `--blocked` lists them with each blocker's kind and live state, as it does for items, and `--next` and
    `--order` follow the blockers. In the `P-C81` case the first line of `--next` is `TC-I72`.
  - A blocked item is shown by `show` with `blocked by ...`, as an implementation item is.
- **Checks.** The new finding kinds join `config.py` (`CHECK_GROUPS`, or `OTHER_KINDS`) so the test that guards the list
  passes:
  - a blocker that does not exist, and a blocker that is already finished (the same two checks as an item's `Blocked By`
    entry);
  - a cycle of blockers, which now crosses kinds: an item blocked by an item blocked by the first is reported once, for
    the whole cycle, with the implementation items' `Blocked By` and `Implementation Item Dependencies` edges included;
  - an item that blocks itself.
  What is not checked: a research topic that is marked `done` while a blocker is unfinished. The tag is replaced by
  `done: <file>`, so the blocker list is gone, exactly as an implementation item's `Blocked By` empties when it is done;
  there is nothing left to compare.
- **Output.** The overview's counts, the HTML and Markdown pages, the JSON and `--show-config` carry the new counters.
  The detail rows of a blocked item name its blockers. The Spawned column of a change (`OV-D48`) already treats a blocked
  id as pending, because only a finished id is not-pending.
- **Text.** The status table, the "Querying ready work" section and the item types in `conventions.md`, the guide's item
  types and rules, `docs/conventions.md` and the model reference gain the word. A change of a tag word goes in
  `CHANGELOG.md` (`TR-D5`): a project that writes the new word is the only one affected, because the word was a parse
  error before.
- **The first use.** Once the change is implemented, `TC-R6` gets `*(blocked by TC-I72)*` and then the plain `todo`
  once `TC-I72` is done (it is done now, so `TC-R6` has no blocker left by then). That edit is not part of this change.
  It would be the only edit of `TC-R6`, and nothing in the tool needs it.

What is not in this change. Changes have `Spawned:` and a status, but no waiting state, and the user did not ask for
one. A goal's `Needs:` already orders its members. The blocker of an item is not copied into `Builds On` or the other way
round: `Builds On` still blocks nothing.

## Questions to settle when accepted

1. *(done; by MI-D35)* Is `deferred until XX-Dn` kept as it is, beside `blocked by`, or does `blocked by` replace it for decisions,
   questions and research topics? The proposal keeps both: a deferred item was chosen to be left alone (the "later" page,
   outside the active counts), a blocked item is wanted and waits on something. Replacing it would give one word for both
   and move every deferred item with a target into the active counts.
2. *(done; by OV-D49)* Does a blocked decision, question or research topic get its own column in the overview's heat map and counts, as the
   implementation items have `blocked`, or is it counted in the column it came from (`proposed`, `open`, `todo`) and
   marked in the detail row? The proposal gives each kind a "blocked" column, so a count of work that cannot start is
   visible, and it makes the "Implemented" percentage unaffected (it counts implementation items only).
3. *(done; by CX-D29)* Is a blocker that is a `deferred` item treated as unfinished, so the blocked item waits for it, or reported as a
   finding (`blocked-by-deferred`), since waiting for something chosen not to do now never ends? The proposal reports it,
   as `goal-needs-deferred` does for an active goal.
