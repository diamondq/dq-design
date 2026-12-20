# P-C113 Look at the `start-work` status block hook in a terminal, the desktop app and an IDE

Summary: P-C113 Status: done Scope: TC Desc: `TC-R8` could observe the `systemMessage` of the `PostToolUse` hook of `TC-D102` only in headless mode, so one real `start-work` run has to be looked at in a terminal session, in the desktop app and in an IDE, and what shows (and how prominently) written down.

- *Created:* 2026-12-20
- *Spawned:* TC-R11
- *Outcome:* `TC-R11`: the status block shows in all three places. In a terminal session it is a notice under the tool result, labelled `PostToolUse:Bash says:`; the desktop app and the IDE show it too. `TC-D102` is enough and needs no change.

Raised by the user on 2026-12-20, while implementing `P-C106`. `TC-R8` found that a synchronous `PostToolUse` hook gives
a notice with the text of its `systemMessage` in headless mode, and that the documentation does not say how the text
shows in an interactive terminal, the desktop app or an IDE. `TC-I98` built the hook (`TC-D102`) without that check.

To do, by the user, once `init --agent-hooks` has been run in a project (this repository's `.claude/settings.json` has
only the async `PostToolUse` entry until then, and the launcher copy must be the new one): run `dq-design start-work`
in each of the three places and note whether the status block shows, where, and how prominently. If it does not show in
one of them, `TC-D102` is not enough there and a decision is needed.

## Questions to settle when accepted

1. *(done; by TC-D102)* Does the status block show to the user, and how prominently, in a terminal session, in the desktop app and in an IDE? This is a look by the user, not a choice.
