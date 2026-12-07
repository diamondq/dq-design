# XX-Rn: what dq-design can learn from Superpowers

Findings for `XX-Rn`, gathered on 2026-12-07 from the Superpowers repository (README, eight of its `skills/` sources,
`hooks/`, `RELEASE-NOTES.md` and the GitHub API; the full list is under Sources). Nothing here is decided: each idea is
only a candidate, and none has become a change. The item belongs to `CX` (checks) because the part of Superpowers that
would change dq-design is the approval gate and the way a rule is made to bind an agent — a finding kind and the
approval guard (`CX-D3`) — not a tracker or a page.

## What Superpowers is

Superpowers calls itself "a complete software development methodology for your coding agents, built on top of a set of
composable skills". It is not a program that reads a repository: it is fifteen Markdown skill files and a little glue
(shell hooks, one Node entry point, a plugin manifest per harness) that a coding agent's harness loads. Its claim is
that an agent asked to build something should first draw the design out of the conversation, get it approved, then write
a plan, then execute the plan under test-first discipline — instead of starting to write code.

- **Licence.** MIT ("MIT License - see LICENSE file for details"; the GitHub API reports the same). Built by Jesse
  Vincent and Prime Radiant, with a commercial-support address in the README.
- **Maturity.** v7.0.2, released 2026-11-03 per `RELEASE-NOTES.md`; the repository was created 2025-10-09, so the
  method is about fourteen months old and on its seventh major version. 687 commits, 390 open issues (the API counts
  pull requests too), 334k stars and 29.9k forks as GitHub reports them. The release notes are long and per-release,
  including eval numbers for behaviour changes, which says the wording is tuned, not settled.
- **Written in.** Mostly Markdown; GitHub's language bar says Shell because of the hook and helper scripts. There is
  one `index.js` and a `package.json` for the OpenCode/Pi side, and a plugin manifest directory for each harness
  (`.claude-plugin`, `.codex-plugin`, `.cursor-plugin`, `.opencode`, and others).
- **Harnesses.** Claude Code, Antigravity, Codex (app and CLI), Cursor, Devin CLI, Factory Droid, Gemini CLI, GitHub
  Copilot CLI, Grok Build CLI, Kimi Code, OpenCode, Pi, Qwen Code, Hermes Agent and Muse, each installed from a
  marketplace or a plugin command.
- **What adopting it would cost dq-design.** Nothing embeddable, so no dependency (`TR-D13`): the skills are read by a
  harness, and the helpers are shell. Taking the method means installing a plugin per harness, trusting a SessionStart
  hook, and accepting a per-session context cost. The README's optional visual companion loads a logo from the vendor's
  site with the version in it, which is a network call a dq-design project would not make (`CX-D7`).

## What it models

Two committed documents and one scratch file. There is no item kind, no id and no status beyond a checkbox.

- **The design (called the spec).** `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md`, committed. It holds intent,
  goals, non-goals, anti-goals, constraints, the two or three approaches considered with what each trades off, which one
  the person picked and why, the calls the agent made, and what is left to the builder. Its filename is its only
  identity: no id, no status, no owner, no version.
- **The plan.** `docs/superpowers/plans/YYYY-MM-DD-<feature>.md`. A fixed header carries `Goal`, `Architecture`, `Tech
  Stack`, `Spec` (a path to the design doc), `Global Constraints` (the spec's binding values copied verbatim) and
  `Review Focus` (up to five inputs the spec implies and no test names). Tasks are `### Task N: <component>` headings
  with `**Files:**` (exact paths, some with line ranges) and `**Interfaces:**` (`Consumes` and `Produces`, with
  signatures). Steps are `- [ ]` checkboxes, each one action with a checkable result: write the failing test, run it and
  see it fail, write the minimal code, run it, commit. A step that runs a command carries the command and an
  `Expected:` line.
- **The task.** No id beyond `Task N` inside its plan. Since v6.4.2 it is "the smallest unit that carries its own test
  cycle and is worth a fresh reviewer's gate", not a duration. No owner, no priority, no label.
- **Statuses.** A checkbox, plus a ledger line. There is no status vocabulary: no blocked, no dropped, no deferred, no
  in-review. A task is done when its box is ticked and `task-done` writes `Task <N>: complete (commits <base7>..<head7>,
  tests: <command> → <result>)`.
- **Dependencies and blockers.** Order in the plan, made explicit by each task's `Consumes`/`Produces` blocks. There is
  no blocked state and no cycle check: the plan is walked top to bottom, and a conflict found in the pre-flight read is
  a ruling in the ledger, not a dependency edge.
- **Approval.** A conversational gate, `HARD-GATE` in `brainstorming`: "Nothing gets built until your human partner
  approves the design doc", where building includes scaffolding and installing dependencies but reading and exploring
  are fine. The design doc is then "written as approved", but no marker, date or signature is recorded in it. A plan
  gets a second review before execution.
- **Immutability.** Absent. The design doc and the plan are ordinary files an agent or a person edits in place; there is
  no supersession, no history inside the document, and no guard.
- **Where the truth lives.** The design doc and plan are Markdown in the repository, meant to be reviewed in diffs. The
  run's own state is a git-ignored ledger at `<repo>/.superpowers/sdd/<plan-basename>/progress.md`, deleted when the
  branch finishes; harness todos are described as "a live view" and the ledger as "the record". Git history is the
  durable trace of what happened, not the documents.

## How an agent uses it

- **Finding work.** It does not: the agent is handed a plan, and the ready task is the next empty box. There is no
  query, no filter and no `--json`. The cost is one plan read per session, and a per-task brief file extracted from it
  so the whole plan is never re-read.
- **Claiming.** None. Two sessions on the same plan resume the same ledger from its first line, and nothing stops them
  both working. A per-branch worktree keeps their file edits apart, not their tasks.
- **Recording what it found.** Ledger lines: `Task <N>: complete (...)`, `Ruling: <what you decided> — <why> — <what it
  costs if wrong>`, `Final: minor (deferred): ...`. Reviews arrive as files (task brief, report, review package), not as
  pasted text, explicitly to keep the controller's context small.
- **Finishing.** `task-done` runs the project's test command and writes the completion line only if it passes; the box
  is ticked; at the end the workspace directory is deleted and `finishing-a-development-branch` offers merge, pull
  request or keep.
- **Context cost per session.** The `using-superpowers` skill is injected whole by the SessionStart hook at startup,
  `/clear` and compaction; every later phase costs one skill file read (5–20 KB each, with a 20,000-byte ceiling after
  which Claude Code re-attaches a skill cut off, which is why the long parts live in `references/`). Their own release
  notes treat this cost as a design constraint.

## What it checks, and how

In a user's project, nothing. There is no id uniqueness, no gap check, no link integrity (a `Spec:` path that cannot be
reached gets a ledger note, not a failure), no traceability from code to design, and no immutability of an approved
document.

What it has instead is instruction, and one hook that does not decide anything:

- `HARD-GATE` in brainstorming, the `Iron Law` in test-driven-development (`NO PRODUCTION CODE WITHOUT A FAILING TEST
  FIRST`, with "Write code before the test? Delete it."), and the `Gate Function` in verification-before-completion
  ("If you haven't run the verification command in this message, you cannot claim it passes").
- `hooks/hooks.json` registers one `SessionStart` hook on `startup|clear|compact`; `hooks/session-start` reads the
  `using-superpowers` SKILL.md and emits it as `additionalContext`. It injects text; it cannot see a tool call, refuse
  one, or inspect the repository.
- The gates are enforced by the model following the text, which the project measures and tunes. v7.0.1's notes report
  that before the change an agent "skipped the doc without asking in 24 of 24 runs" and after it in "3 of 24"; v7.0.2
  reports that in blind-graded conversations "nothing got built before approval (4 times before)". Their own numbers
  say a text gate leaks.
- In its own repository there are shell tests: no `SKILL.md` may reach 20,000 bytes, skills may not name a helper by a
  relative path, the review helper refuses an empty or non-ancestor range, `task-brief` refuses an unclosed code fence,
  and test scenarios may not be installed next to a skill. These are house rules; a user of the plugin gets none of
  them.

## Where it overlaps dq-design

| Concern | Superpowers | dq-design |
|---|---|---|
| Unit of work | design doc, plan, and a task checkbox inside a plan | implementation item (`XX-In`) (`MI-D4`); also decisions, questions, research, changes |
| Why the work exists | the design doc (intent, goals, non-goals, approaches) and the plan's `Spec:` path | the design: decisions, questions, changes (`MI-D6`) |
| Decisions | recorded in the design doc as prose and as "my call", with no id, status or supersession | decisions with ids and statuses (`MI-D2`) |
| Changes | absent: no request or idea kind separate from a design | changes (`MI-D6`) |
| Ids | none beyond the date-and-topic filename and `Task N` inside one plan | subsystem prefix plus a number (`MI-D2`) |
| Statuses | a checkbox and a ledger line; no vocabulary | fixed status words per kind (`MI-D3`) |
| Dependencies and blockers | plan order plus `Consumes`/`Produces`; no blocked state | `Depends on items` and a hand-kept `Blocked By` (`MI-D4`) |
| Ready work | the next unchecked step in the plan; no query | a `grep` over `Summary:` lines (documented in CLAUDE.md) |
| Approval | `HARD-GATE` in the conversation before any code; nothing recorded in the file | dated approved tags and the approval guard (`CX-D3`) |
| Immutability | absent: the design doc and plan are edited in place | an approved decision may not be edited, removed or reopened (`CX-D3`) |
| Mid-work record | a git-ignored ledger with completion and `Ruling:` lines, deleted at the end | the item's `Summary:` and `Evidence:` (`MI-D4`, `MI-D5`); no record of the calls made while working |
| Evidence | the command and its `Expected:` output, run and read in the session | `Evidence:` paths, checked for existence (`MI-D5`); tests cite decision ids (`CS-D8`) |
| Traceability from code and tests | absent: neither names a design id | code and tests cite decision ids (`CS-D8`) |
| Overview | absent: no generated status page or status file | `STATUS.md`, HTML, JSON (`OV-D1`) |
| Enforcement | a SessionStart hook injects the rules; the gates themselves are instructions a model may ignore | `check` findings and the approval guard (`CX-D3`) |
| Storage | Markdown in the repository under `docs/superpowers/`, plus git-ignored scratch | Markdown in the repository, reviewed in diffs |

The difference that matters most: Superpowers tries to make an agent *behave* well while it writes code; dq-design
tries to make the *record* of what was decided impossible to contradict. Superpowers has no design tree, so half of
dq-design has no counterpart, and its approval is the one place where the two overlap directly.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **Check the approval gate when work starts, not only when it ends.** dq-design already fails an item that is `done`
   while its `Covers:` names a `*(proposed)*` decision (`done-covers-proposed`). Superpowers puts the gate at the entry
   to implementation and at the hand-off to the next phase: "After the design doc is approved, the next step is the
   plan: invoke superpowers:writing-plans and no other skill." The same gap exists here a phase earlier: an item can be
   `in progress` with `Covers:` naming a proposed decision, and `check` says nothing until the day it is marked done.
   Candidate: a finding for an `in progress` item whose `Covers:` or `Blocked By` names a proposed decision. Mechanism:
   a finding kind in the `check` groups (`CX-D1`, `CX-D2`), reading `MI-D4` statuses and the approval status `CX-D3`
   guards. It needs no new field; it needs the change or question "does an item in progress that cites a proposed
   decision fail `check --strict`?". Fits as it is because it widens a rule already implemented once.
2. **Write the rules that only prose can carry in the form that binds.** Some rules cannot be checked — never approve a
   decision on the user's behalf, never set `DQ_DESIGN_ALLOW_APPROVED_EDIT`, never renumber, never record a departure in
   `implementation.md`. Superpowers' technique is a table of the exact excuses with the rebuttal ("I'll test after" →
   tests written after pass immediately), a red-flag list, and "violating the letter is violating the spirit", each
   built from a recorded baseline where an agent broke the rule under pressure. dq-design states the same rules as
   ordinary sentences. Mechanism: the wording in `docs/conventions.md` (`MI-D5` fixes what it documents) and the
   generated starter instructions (`TC-D3`), written from the excuses agents actually use. Cheap: text only.
3. **Let the checkable/uncheckable line decide where a rule lives.** Superpowers' own skill-authoring guide says:
   "Don't create for ... Mechanical constraints (if it's enforceable with regex/validation, automate it—save
   documentation for judgment calls)". It is the thesis dq-design is built on, and a useful test for every new rule: a
   rule in CLAUDE.md that `check` could decide is a missing finding kind, and a `check` that guesses at judgement is
   misfiled. Mechanism: a sentence in `docs/conventions.md` beside the kind lists (`CX-D1`, `CX-D2`); new, because no
   decision says which side of the line a rule goes on. It also explains why the split is worth keeping rather than
   growing the prose.
4. **A record of the calls made inside an item.** The transferable part of the ledger is not the file (see below) but
   the line: `Ruling: <what you decided> — <why> — <what it costs if wrong>`, and the matching rule that "deviating
   from the plan without a ledgered ruling is a decision made in secret". dq-design's rule is to stop and add an open
   question when the design is unclear, so the ledger cannot be adopted whole; but a small call that changes no
   behaviour currently becomes a `*(proposed)*` decision with no record of what else was considered, or nothing at all.
   Mechanism: an optional field in `implementation.md` (`MI-D5` fixes the field names; `MI-D4` fixes the Summary line),
   new. The question to answer first is whether this belongs to the item or to the decision it later produces.
5. **Evidence as a command and its output.** A Superpowers step is verifiable because it names the command and the
   output that means it passed, and `verification-before-completion` refuses a claim without a fresh run ("previous run,
   'should pass'" is not sufficient). dq-design's `Evidence:` lists paths, and `check` confirms the path exists, not
   that anything ran. Mechanism: the `Evidence:` convention (`MI-D5`) and the source/evidence checks; `CS-D8` is the
   neighbouring rule for tests citing decisions. Candidate: require a done item's Evidence to name a command and the
   result, where the item's work is a command at all. It would make "done" costlier to fake without adding a field.
6. **Descriptions that say when to use a rule, never what it says.** Superpowers' skill frontmatter carries only
   triggering conditions, and the guide explains why: "an agent that reads a workflow summary follows it instead of
   reading the skill". The same failure is available in dq-design: a short bullet in a project's CLAUDE.md summarising
   conventions replaces the conventions for the agent that reads it. Mechanism: the generated snippet (`TC-D3`) and the
   shape of the working-rules text (`MI-D5`); the lesson is to point at the file and name the trigger, not to compress
   the rule. Low cost, and it argues against an over-summarised snippet.

## What does not fit

- **Deleting code written before its test.** Superpowers can demand it because it is in the loop while code is written.
  dq-design never sees a working tree's code being typed; `check` reads what is committed, and a rule that cannot be
  checked would be prose pretending to be enforcement.
- **A conversational approval as the gate.** dq-design refuses exactly this: approval is a dated tag in the file, and
  `CX-D3` guards it against git `HEAD`. "The user said yes in chat" is the state dq-design exists to make impossible,
  so the artifactless gate is not a candidate.
- **A SessionStart hook that injects the rules.** It needs a plugin per harness and a runtime that runs hooks;
  dq-design is a static checker with no daemon and no network (`CX-D7`). It also spends context every session on rules
  an agent may not need, where dq-design's files are read when they are needed.
- **The git-ignored ledger as the record.** `.superpowers/sdd/` is scratch: hidden from `git status`, deleted when the
  branch finishes, and destroyed by `git clean -fdx` (their notes say to recover from `git log`). dq-design's record is
  reviewed in diffs; the ruling *line* transfers, the location does not.
- **"Rulings, not stalls" as a general rule.** Superpowers tells the controller to decide conflicts and ambiguities and
  keep going, stopping only for destructive, security-sensitive or outward-facing actions. dq-design's rule is the
  opposite where the design is unclear: add an open question, block the item, stop. Only the record of a ruling
  transfers; the permission to decide does not.
- **Subagent dispatch, model tiers, fix-round caps, worktrees.** Harness and git practice, not design-tree practice.
- **Task right-sizing and step granularity.** dq-design's unit is the item; it deliberately has no tasks, and a plan
  with steps "one action with a checkable result" would duplicate `implementation.md`.
- **The visual companion and its telemetry.** A local web server and a vendor request; outside the one-dependency,
  no-network rules.

## Not verified

- Only `hooks/hooks.json` and `hooks/session-start` were read. The per-harness manifests (`.codex-plugin`,
  `.cursor-plugin`, `.opencode`, `.pi`, `.antigravity-plugin`) and their install scripts were not, so a blocking hook
  registered by one of them is not ruled out; nothing in the pages read suggests one exists.
- The v7.0.2 date (2026-11-03) comes from `RELEASE-NOTES.md`. The commits API returned 403, so the tag's own date was
  not read; the repository's `pushed_at` is 2026-11-28, which is a commit, not a release.
- The open-issue count disagrees between the repository page (217 issues, 173 pull requests) and the API
  (`open_issues_count: 390`). The API counts pull requests; the table above uses 390.
- Whether an approved design doc ever gets a written approval marker. The skill says to write it "as approved" and gives
  no format, so I read the approval as unrecorded.
- Whether `docs/superpowers/specs/` is committed in practice by users of other harnesses; the skill says "committed"
  for a software repository and nothing checks it.
- The star and fork counts are as GitHub reports them and were not corroborated anywhere else.
- C18 describes the tool as injecting "hard engineering gates". The reading found instruction-level gates and one
  advisory SessionStart hook, and the project's own release notes report the design gate being skipped in some eval
  runs (24 of 24 before v7.0.1, 3 of 24 after). Where a choice was needed I used the skill text and the project's own
  numbers, not the survey summary.
- The licence is confirmed by the API and the README's license line; `LICENSE` itself was not opened.
- The skills `systematic-debugging`, `dispatching-parallel-agents`, `requesting-code-review`,
  `receiving-code-review`, `using-git-worktrees` and `finishing-a-development-branch` were listed but not read, so the
  review and branch side is described from the README and release notes only.

## Sources

All read on 2026-12-07.

- https://github.com/obra/superpowers (README, repository page: licence, topics, issue counts)
- `skills/using-superpowers/SKILL.md`, `skills/brainstorming/SKILL.md`, `skills/writing-plans/SKILL.md`,
  `skills/executing-plans/SKILL.md`, `skills/subagent-driven-development/SKILL.md`,
  `skills/test-driven-development/SKILL.md`, `skills/verification-before-completion/SKILL.md`,
  `skills/writing-skills/SKILL.md` (all at `https://raw.githubusercontent.com/obra/superpowers/main/...`)
- `hooks/hooks.json`, `hooks/session-start`
- `RELEASE-NOTES.md` (v7.0.2 back to v6.0.0 as shown)
- `https://api.github.com/repos/obra/superpowers`; `/contents/skills`; `/contents/hooks`; `/tags`
