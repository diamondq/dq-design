# P-C118 Code edits must wait for an approved decision, and a hook enforces it

Summary: P-C118 Status: open Scope: project Desc: An agent wrote code, tests and a manual page for a decision that was still `proposed`; a hook that reads the text of an edit for ids of decisions that are not approved, and a claim that refuses an item whose decisions are not approved, would stop it before the first edit.

- *Created:* 2026-12-23
- *Spawned:*
- *Outcome:*

Raised by the user on 2026-12-23, after an agent (Claude Code, working in the `medialy` repository) carried out a job whose
decision the user had not approved.

## What happened

The user and the agent found that a rerun of a book in `medialy` failed, and that the cause was a rule of the command
line (the `medialy` decision on where a profile run starts: a run without `--resume` starts on the head, so it sees the
layers of later steps). The agent proposed
a fix that changes that rule, and asked "Should I draft the change that way?". The user answered "Yes".

The agent then did all of this in one turn, without stopping:

1. Wrote a new decision in the `cli` subsystem of `medialy` and tagged it `proposed`, with a `modifies` clause. This was
   correct.
2. Wrote the implementation item for it as `Status: todo` with the decision in `Blocked By`. This breaks the item grammar (`Blocked By`
   is empty for `todo`, and the status of an item that waits is `blocked`), which shows that the agent knew the decision
   stood in the way and wrote the blocker down as a note.
3. Edited the Java source of the command, added four tests named after the decision (the `<prefix>_d<n>_*` convention), changed the manual and
   ran the build.
4. Never ran `build --strict`.

Only when the user asked why was the stop made. The user would have approved the decision. The fault is the order, and a
correct result does not excuse it: the guide says "Never invent design decisions in code", "never mark an implementation
item `done` while a proposed decision stands behind it" and "only the user approves", and every one of them was known to
the agent and was in its context.

## Why the agent went on

- "Draft" and "implement" were not told apart. A "yes" to "should I draft the change that way" was read as approval of
  the direction, then of the decision's text, then of the whole job.
- The agent wrote the blocker (the new decision in `Blocked By`) and then did not act on it. To the agent, the guide's rules were
  text to follow, and nothing in the tool made it stop.
- The fix was small and clear, so every later step felt like a continuation of the first.

An agent will make this mistake again, since it was careless and not ignorant. The guide cannot fix a failure of care
by saying more. What fixes it is that the tool refuses.

## What should change

Two deterministic gates. Neither depends on the agent reading, remembering or agreeing with a rule.

### 1. A hook that blocks an edit that cites a decision that is not approved

`dq-design` already installs agent hooks (`TC-D55`, `TC-D102`), so it has the means of putting one in the project. Add a
`PreToolUse` hook for Claude Code (and the matching hooks of the other agents in `--install-for`, where they have a
pre-edit event) with these parts:

- A subcommand (a name such as `dq-design guard-edit`, to be settled) that the hook calls with the tool input. It reads
  the path and the new text of an `Edit`, a `Write` or a `NotebookEdit`.
- For a path under a source root (`[source] roots`, `CS-D1`) it finds every id the new text cites, with the same reading
  of ids as the source traceability check (`CS-D10`), and the test names of the convention (a test name such as `xx_d38_*` names `example-XX-D38`).
- When a cited id is a decision, a question or a research topic whose status is not `approved` (or `done`, for a question
  or a research topic), the command exits with the code that makes the agent's tool call fail, and prints one line: the
  id, its status, and "ask the user to approve it; the agent never approves a decision".
- A path under the design folder, the manual, or any file outside the source roots passes. Writing a `proposed` decision
  is the correct next step, so the guard must never get in its way.
- An id that is not in the design at all passes, since `CS-D1` and the traceability check already report it. A flag
  allows an id that the user names (an escape that is the user's, not the agent's: for example the user runs
  `! dq-design allow-edit <id>`).

In the case above, the first edit of `Cli.java` carried a comment that cited the proposed decision, so the hook would have refused it
before anything was written.

The limit: the hook sees only what the edit cites. Code that cites no id passes. Part 2 closes most of that gap.

### 2. A claim that refuses an item whose decisions are not approved, and an edit that needs a claim

`claim <id>` exists (`P-C80`). Make it a gate:

- `claim` refuses an item that is `blocked`, or that has a non-empty `Blocked By`, or whose `Covers` names a decision that
  is not `approved`, and prints which one. The agent has to ask the user, and the refusal says so.
- `start-work` (`P-C96`) already starts the cycle for an item; it uses the same test, so an agent cannot enter the
  implement cycle on an item that cannot be claimed.
- The hook of part 1 gains a mode, off by default and on by a setting, in which an edit under a source root is refused
  unless the session holds a claim on some item (the claim of `P-C80` is the record). An edit of the design, the manual
  and the files outside the source roots is still allowed.
- The refusal of an edit without a claim names the command: "claim the item you are implementing with
  `dq-design claim <id>`". In the case above the claim of the new item would have failed, because its decision was `proposed`, and the
  agent would have had no way in.

This puts the rule "work only from a ready item" into the tool, and covers the edit that cites no id.

### The same need, on the other side

Part 1 stops the agent from acting on a decision that nobody approved. The mirror case is the agent approving a decision
itself, since `*(approved)*` is plain text. The approval guard (`approval.py`) compares with git HEAD and protects an
approved decision from editing, but it does not show that the user approved one. A command of the user's that writes the
approval (a note in a ledger, or a signed line) is a separate idea, and a separate change if the user wants it. It is
named here so that it is not lost.

## Things to watch

- A hook that refuses too much is switched off, and then it protects nothing. The first version should refuse only the
  clear case (a cited id that is not approved) and give a message that says what to do.
- The hook runs on every edit, so it must be fast: it should read the design through the cache that `ready` uses, not
  parse the whole tree each time.
- A decision that is `proposed` for a good reason while the code already exists (an old repository, a `modifies`
  decision approved after the fact) needs the user's `allow-edit`, not a loosened rule.
- Other agents (Codex, Gemini, `AGENTS.md`, `GEMINI.md`) may have no pre-edit hook. For them the same check can run in
  the pre-commit hook (`TC-D29`) as a finding, which catches the commit but not the edit, and the docs should say so.
- The new finding kind or setting goes in `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry) and in `CHANGELOG.md`
  (`TR-D5`), and the guide and the skill should say in one line that the tool enforces this, so the agent knows why it
  was refused.
- A related check at `build --strict`: a source file or a test that cites a decision that is not approved, and an
  implementation item that is `todo` with a non-empty `Blocked By`. It would not stop an edit, but it would have made
  the agent's own verification step fail.

## Questions to settle when accepted

1. Is the hook part of `init --agent-hooks` for every project, or only when `[guard] edits` is set, and is it on by
   default for a new project?
2. Does the claim requirement for an edit (part 2) belong in the first version, or only the refusal of `claim`?
3. What is the name of the subcommand, and where does a user's `allow-edit` live: in a git-ignored local file, in a git
   ref as the claims do (`P-C80`), or in `dq-design.local.toml`?
4. Which statuses count as allowed: `approved` only, or also `done` (a question or a research topic) and `superseded`
   for an old decision whose test names remain?
5. Should the check of a cited id that is not approved also be a finding of `check` and `build --strict`, with its own
   place in the baseline, or only a refusal of the hook?
6. Does the hook of the other agents wait for the pre-commit finding when they have no pre-edit event, or is it left out?
