# TC-R11 Does the `start-work` status block show to the user in a terminal, the desktop app and an IDE

Findings for `TC-R11`, observed on 2026-12-20 for `P-C113` and `TC-D102`. Subsystem: `TC` (command line). The user
looked; the agent ran the commands.

## Summary

- **Terminal session: the block shows.** It appears as a separate notice under the tool result, labelled
  `PostToolUse:Bash says:` and followed by the two lines of the block (`Handing off CS-R14 to a subagent:` and the
  summary). It is not a banner, but it is plain to see and apart from the raw tool output.
- **Desktop app: the block shows** ("seems fine", the user's words). How it is drawn was not recorded.
- **IDE: the block shows** ("is fine", the user's words). Which IDE and how it is drawn was not recorded.
- So `TC-D102` is enough in all three places, and no further decision is needed.

## Method

- `init --agent-hooks` was run in this repository, which added the synchronous `PostToolUseShow` group for `Bash` and
  `PowerShell`, and a fresh session was started.
- `dq-design start-work P-C20 --commit no --restart` was run, as a run that ends with a hand-off line. Its output has
  the fenced `text` block that the hook looks for. P-C113 itself was no use for this: an item that is not accepted
  prints no hand-off line and so no block, and the hook correctly shows nothing then.
- The run was cleared afterwards with `dq-design end-work --abort`; no item was started.
