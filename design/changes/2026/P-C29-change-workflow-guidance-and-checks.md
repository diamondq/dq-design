# P-C29 Change workflow: skill triggering, guide text and settled-question checks

Summary: P-C29 Status: done Scope: project Desc: Make an agent load the dq-design skill whenever a design item is mentioned, teach the guide how to take on a change, and add checks that a done change spawned something and that its questions are settled.

- *Created:* 2026-12-09
- *Spawned:* `MI-D19`, `CX-D15`, `TC-D18`, `MI-I9`, `CX-I9`, `TC-I14`
- *Outcome:* Every change now has a questions section the model reads (`MI-D19`, `MI-I9`). `check --strict` reports a done change that spawned nothing and questions that are missing, untagged or tagged with the wrong id (`CX-D15`, `CX-I9`). The stub triggers on design ids and tells the agent to read the guide, which has a "Taking on a change" section (`TC-D18`, `TC-I14`).

Raised by the user on 2026-12-09, after `P-C28` was implemented without asking its open questions and without recording decisions or implementation items. The cause was that the agent read only the skill stub and never ran `dq-design skill`, and that the guide says nothing about how to take on a change.

## Problems observed

1. **The stub does not trigger.** Its frontmatter fires on design work in general, so a request such as "implement P-C28" did not make the agent load the skill.
2. **The guide has a gap.** It states that `Spawned:` names the items that answer a change and that a change is `done` only when everything it spawned is finished. It says nothing about the "Questions to settle when accepted" section, nothing about asking the user those questions before implementing, and nothing about what "implement change X" means (accept it, settle the questions, record decisions and items, implement them, then mark it done). The one text on direct requests (write the decision and item without a change) does not cover an existing change.
3. **Nothing checks it.** A change can be `done` with an empty `Spawned:`, and its questions are never tracked, so a change can be finished with its questions unanswered.

## Proposed direction

1. **Stub triggering.** Widen the stub's frontmatter description so it fires whenever the user mentions a change, decision, question, research or implementation id (such as `P-C28` or `OV-D27`), or asks to implement, accept or work on one. The stub body says to run `DQ_DESIGN skill` and read all of it first.
2. **Guide text.** Add a "Taking on a change" section to the skill guide: accept the change; put every open question of the change to the user and wait (never answer them or start coding first); record the decisions and implementation items and list them in `Spawned:`; implement; mark the change `done` last.
3. **Checks.**
   a. Extend `change-nothing-spawned` to `done` changes (today it covers only `accepted`).
   b. In a change's "Questions to settle when accepted" section, a question may carry a `*(settled by <id>)*` tag, with one or several ids. The list stays a plain numbered list, because a change can come from an outside source and its questions cannot be required to exist as separate `-Q` items. How strict the check is depends on the change's status:
      - `open`, `deferred`, `rejected`: no tag is required. A tag that is present is validated: every id must exist.
      - `accepted`: every question needs a tag, and each id must be a decision (proposed or approved), an implementation item (in any state), or a question (in any state).
      - `done`: every question needs a tag, and each id must be an approved decision, an implementation item that is done, or a question that is settled.
   c. The "Questions to settle when accepted" section is required in every change, whatever its status (standardised; the user decided this on 2026-12-09). When a change has no questions, the body is "None." The existing changes that lack the section (23 of 28 when this was written) are fixed up as part of rolling out the new version, not baselined.

## Questions to settle when accepted

1. *(settled by `CX-D15`)* How should a tag name an id that belongs to another status than the ones listed (for example a dropped item or a superseded decision)? Reject it, or accept it for `accepted` and reject it for `done`?
2. *(settled by `MI-D19`)* Should the tag go at the start of the question (`1. *(settled by XX-D1)* Which ...?`, like the tag on a decision or question) or at the end?
3. *(settled by `CX-D15`)* Do the new checks get new finding kinds (each needs a `config.py` entry, a test and a `CHANGELOG.md` note), or does the `done` rule only widen `change-nothing-spawned`?
4. *(settled by `TC-D18`)* Where does the stub change live: the tool generates the stub, so is this a change to the tool's source only, or does this repository's own `.agents/skills/dq-design/SKILL.md` need regenerating as well?
