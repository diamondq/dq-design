# XX-Rn: what dq-design can learn from AI Track Down

Findings for `XX-Rn`, gathered on 2026-12-07 from the AI Track Down schema repository, the CLI package's repository
and npm page, and the files those pages link to (sources at the end). Nothing here is decided: each idea is only a
candidate, and none has become a change. The subsystem is `MI`, because the tool is a work tracker — projects, epics,
issues and tasks with blockers — and the mechanism its ideas would change is the implementation item.

## What AI Track Down is

AI Track Down is a Markdown task tracker for AI-assisted development. Its pitch: task tools designed for people are
blind to token cost, fragment an agent's context between sessions, need APIs and databases, lock the project in, and are
opaque to agents. AI Track Down keeps every ticket as a GitHub-Flavored Markdown file with YAML frontmatter in the
repository, adds a generated `llms.txt` so that "AI agents understand your project instantly", and records estimated
and actual tokens per ticket.

Two artefacts share the name, and they are not the same thing:

- **The schema repository** (`bobmatnyc/ai-trackdown`, MIT, no code) is a template and documentation framework: the
  README says "Working CLI tools are being developed separately" and its own `llms.txt` calls it a "Documentation-only
  project". Eleven commits, the last on 2025-07-25, 10 stars, 2 forks, 0 open issues, no releases; the schema is at
  version 4.5.1.
- **The CLI** (`bobmatnyc/ai-trackdown-tools`, TypeScript, npm `@bobmatnyc/ai-trackdown-tools`, command `aitrackdown`,
  ISC on npm) is the implementation: 42 commits, last commit 2025-07-19, 2 stars, 0 open issues, 15 npm dependencies,
  version 1.4.0 published about a year before this reading, ~36 weekly downloads. The GitHub repository is archived,
  and the API reports no licence file.

The cost of adopting it is small: the framework is files to copy, and the CLI is a Node package with a derived index
file in the tree. Neither needs a service or a database. Copying the `llms.txt` idea into dq-design would cost no new
dependency, because it is generated text (`TR-D13`).

- **Items.** Six kinds, one Markdown file each: project (`PRJ-0001`), epic (`EP-0001`), issue (`ISS-0001`), task
  (`TSK-0001`), pull request (`PR-0001`) and comment (`ISS-0001-CMT-001`). The file name repeats the id and adds a
  kebab-case title (`EP-0001-user-authentication.md`). An epic is optional on an issue, and an issue on a task.
- **Ids.** `<type>-<four digits>`, zero-padded and sequential per type. There is no hash or random part, so the number
  is the identifier. How the CLI allocates the next number, and what two concurrent sessions do, was not established.
- **Fields.** Every ticket carries `title`, `description`, `state`, a deprecated `status`, `priority`
  (`low`/`medium`/`high`/`critical`), `assignee`, `created_date`, `updated_date`, `estimated_tokens`, `actual_tokens`,
  `ai_context`, `sync_status`, and `state_metadata` (`transitioned_at`, `transitioned_by`, `previous_state`,
  `automation_eligible`, `assignee_on_transition`, `notifications_sent`). Epics, issues and tasks add
  `completion_percentage`, `comment_count` and the parent and relationship ids.
- **States.** The schema replaces `status` with a unified `state` shared by every kind: `open`, `in_progress`,
  `blocked`, `planning`, `on_hold`, `ready_for_engineering`, `ready_for_qa`, `ready_for_deployment`, `done`,
  `won't_do`, `duplicate`, `obsolete`, plus PR-only states (`ready_for_review`, `in_review`, `review_approved`).
  The old words (`planning`, `active`, `blocked`, `done`, `draft`, `open`, `review`, `approved`, `merged`) are kept
  readable through an explicit migration map. The schema also writes down the allowed transitions and refuses the rest.
- **Dependencies.** Parent ids on the child (`project_id`, `epic_id`, `issue_id`) and arrays on both sides:
  `dependencies`, `blocked_by`, `blocks`, `related_issues`, `related_tasks`, `related_projects`. There are no typed
  links beyond "related", and no cycle rule was found.
- **Approval and immutability.** Absent. Nothing marks a ticket as settled and frozen; `state_metadata.previous_state`
  exists to roll a change back. Comments have `edited` and `edit_history`, an edit trail rather than a guard. The PR
  states (`review_approved`, `done`) are code review, not approval of a record.
- **Where the truth lives.** The Markdown files. `.ai-trackdown-index` is a derived cache for speed, `llms.txt` is
  generated from the tickets, and `sync_status` plus a `sync` command group and template files anticipate GitHub, Jira
  and Linear. No database and no service.
- **Absent.** Decisions, questions, research topics, changes, approval of a record, traceability from code or tests,
  a duplicate-id or id-gap check, and any computed notion of readiness.
- **How an agent uses it (`Q3`).** At the start of a session the framework's prompt tells the agent to read
  `AI-TRACKDOWN.md` (the dashboard), the README, `llms.txt` and then `docs/llms-full.txt`; `aitrackdown ai
  generate-llms-txt` writes that index from the tickets in standard, detailed or summary form, leaving completed work
  out by default. Work is found with `aitrackdown status`, `backlog`, `state list --state open`, `issue list` with
  filters, `--format json` and `--project-dir`. **Readiness is not computed**: `open` is defined as "ready to begin
  work, all prerequisites met", but a person or agent sets that state by hand; nothing derives it from `blocked_by`.
  Claiming is an `assignee` string set by `issue assign`, with no atomic claim, lease or collision check. Findings are
  recorded by editing the body, by `issue update --notes/--reason` (which appends timestamped text) or in comment
  files; finishing is `task complete`, `issue complete --auto-complete-tasks`, `epic complete` and the PR commands.
  The cost per session is one or two file reads or a CLI call; the pages read describe no MCP server.
- **What it checks (`Q4`).** The CLI has a `validateRelationships()` method that reports an issue referencing a missing
  epic and a task referencing a missing issue or epic, and a JSON Schema (`AI-TRACKDOWN.json`) exists for editors and
  tooling; per-command input validation covers priority, assignee and an id character set. No command in the files read
  calls the relationship validator, ids are not checked for duplicates or gaps, and code and tests are not traced to
  tickets. There is no hook, CI step or pre-commit check in the pages read; enforcement is the CLI's own parsing plus
  convention. `index-health --repair` repairs the derived cache, not the data.

## Where it overlaps dq-design

| Concern | AI Track Down | dq-design |
|---|---|---|
| Unit of work | project, epic, issue, task, PR, comment | implementation item, plus decisions, questions, research, changes (`MI-D2`) |
| Why the work exists | description and parent epic only | the design: decisions, questions, changes (`MI-D6`) |
| Hierarchy | project → epic → issue → task → PR; parent ids on the child | layers → subsystems → files; `Spawned:` on the change (`MI-D10`) |
| Ids | typed, zero-padded, sequential per type | subsystem prefix + sequential number (`MI-D2`) |
| Blockers | `blocked_by`/`blocks`/`dependencies` fields and a `blocked` state | `Depends on items` and a hand-kept `Blocked By` (`MI-D4`) |
| Ready work | `state list --state open` filters a state a person set | a `grep` over `Summary:` lines (CLAUDE.md) |
| Status words | one `state` list for all kinds, over a deprecated `status` with a mapping | per-kind tags with fixed roles (`MI-D3`, `MC-D3`) |
| Storage | Markdown + YAML frontmatter, derived index, generated `llms.txt` | Markdown in the repository, reviewed in diffs |
| Overview | `AI-TRACKDOWN.md` dashboard, `status`, `health`, generated `llms.txt` | `STATUS.md`, the HTML page, JSON (`OV-D1`) |
| Agent context | `llms.txt` generated from the tickets, read at session start | `CLAUDE.md` working rules and `STATUS.md` |
| Checks | JSON Schema and per-command input validation | `check` with finding kinds (`CX-D1`) |
| Traceability from code and tests | none | `CS-D8` |
| Repairs | `index-health --repair` for the cache | `check` reports; nothing is fixed for you |
| Old work | PR `archive` by age; an `archived` state | `history/` folders, registered but not counted (`MI-D1`) |
| Tracker sync | `sync` command group and GitHub/Jira/Linear templates | deferred questions `MI-Q1`, `MI-Q2`; `check` never uses the network (`CX-D7`) |

There is no approval row because the tool has no decision to approve. The difference that matters: AI Track Down tracks
work and trusts the files; dq-design tracks design and the work that follows from it, and checks one against the other.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A generated agent index as a fourth rendering.** An `llms.txt`-shaped file with the project, the layers and
   subsystems, the open work and the ids worth following, written from the model by `build` and pointing into the tree
   for depth. It is the one file a session reads first, so the full design does not have to be loaded. Mechanism: a
   fourth rendering and an `[output]` setting, changing `OV-D1` ("one model, three renderings") and `TC-D1` (no new
   command is needed; `build` already writes files). Like `STATUS.md`, it must contain nothing taken from git
   (`OV-D18`) and a stale copy can be a finding. One generator only: the checked-in `llms.txt` of AI Track Down says
   "Documentation-only project" and a 50,000-token budget while the CLI generates the same file from tickets, so the
   two disagree.
2. **A merge status for implementation items.** Questions can be `*(folded into XX-Qn)*` and a change can be "folded
   into another change" (`MI-D9`); an implementation item that turns out to be a duplicate can only be `dropped`,
   which loses where the work went. A `*(dropped: duplicate of XX-In)*` clause, or a `duplicate` status role, keeps the
   pointer, and a finding reports one that names a missing item. Mechanism: a status word on the `Summary:` line
   (`MI-D4`); a decision is needed because the status list is fixed there.
3. **A `Change:` back-reference on items, questions and research.** In AI Track Down the parent id sits on the child as
   well as in the parent's array. In dq-design `Spawned:` is one-way (`MI-D10`, which says no other kind needs a new
   field), so from an item you cannot see the request that caused it without searching. A single `Change: P-C18` field
   would make the tree navigable in both directions, at the cost of a second place to keep in step and a finding for a
   mismatch. Mechanism: a field; the idea needs a decision superseding `MI-D10`.
4. **An alias when a status word is renamed.** AI Track Down keeps the old `status` readable after the move to `state`,
   with an explicit map and a deprecation mark, instead of dropping it. dq-design already maps a project's words to
   fixed roles (`MC-D3`); an alias table would let an old word keep its role while a rename is finished, and a finding
   would name the word still in use. This matters for a project that renames `dropped` to `cancelled`, and for reading
   old commits and copied examples. Mechanism: `[status.<kind>]` plus a new finding kind (`deprecated-status-word`).
5. **A documented transition table per kind.** The schema writes the allowed state transitions down and refuses the
   rest; dq-design says which statuses exist (`MI-D4`, `MI-D3`) but not which may follow which. A short table in
   `docs/conventions.md`, and a check that compares the working tree with `HEAD` the way the approval guard does
   (`CX-D3`), would catch a `done` item that quietly became `todo`. Mechanism: a new finding kind
   (`status-regressed`); the risk is that a legitimate correction looks the same, so it would be off by default
   (`TR-D5`).

## What does not fit

- **Token tracking** (`estimated_tokens`, `actual_tokens`, budgets per ticket). dq-design checks a design, not the
  cost of producing it; these numbers would be kept by hand and go stale. The same reason rules out its dashboard's
  token section.
- **Appending timestamped notes and reasons to the ticket body as the audit trail.** Git history is dq-design's audit
  trail; a written timestamp duplicates it, grows the file an agent reads, and makes diffs noisy. Generated pages
  already hold nothing taken from git (`OV-D18`).
- **A derived index and its repair command.** `.ai-trackdown-index` exists because parsing the tree got slow at
  thousands of tickets. dq-design parses a few hundred small files on every run; a cache would add a failure mode
  without a saving.
- **Comments as files with their own ids and edit history.** Discussion belongs in the tracker or the pull request; the
  reason for a design choice belongs in the decision text.
- **The PR lifecycle and its commands.** dq-design stops at the work item; review and merge are the git host's job, and
  `check` stays offline (`CX-D7`).
- **Priorities, assignees and milestones.** Dependencies and the design already order the work (the same conclusion as
  `MI-R1`), and an `assignee` without an atomic claim is not a lock.
- **Parent completion cascades** (`issue complete --auto-complete-tasks`). Marking children done because the parent is
  done hides unfinished work; dq-design requires every item's own status.
- **Zero-padded, type-prefixed ids.** Dq-design ids are unpadded and carry the subsystem instead of the kind; padding
  would reformat every id, which `MI-D2` forbids.
- **A multi-project container with cross-project dependencies.** A design tree is one repository, and a portfolio of
  projects belongs to a tracker or to a workspace above dq-design.

## Not verified

- Which CLI matches which documentation: the npm page is v1.4.0, the CLI repository's README is headed v1.1.7 and
  mentions v1.3.0, and the framework README describes a CLI "being developed separately". The `VERSION` file and the
  `docs/*.md` pages other than `SCHEMA.md` and `AI-AGENT-PROMPT.md` were not read.
- Whether `validateRelationships()` is reachable from any command, and whether the schema's rule that a `blocked`
  state needs `blocked_by` is enforced in code. The method and the rule exist in the source read; no command in the
  files read calls the first.
- Whether an `llms.txt` is read automatically by any agent or only by convention, and whether the CLI ships an MCP
  server (the full file tree was not read).
- The sources disagree on the status vocabulary: `SCHEMA.md` uses `planning`/`active`/`completed`/`archived` as the
  legacy words plus the unified state list, while `src/utils/validation.ts` accepts only
  `todo`/`in-progress`/`done`/`blocked`, and `backlog` filters on `planning`/`active`/`completed`/`archived`. The
  state name `won't_do` also appears as `won_t_do` in the CLI's transition table. This file follows `SCHEMA.md`.
- The sources disagree on licence: MIT for the framework, ISC for the npm package, and no licence file reported for
  the CLI repository.
- The maturity figures (commits, stars, downloads, archive state) are as returned by the GitHub API and the npm page on
  2026-12-07; they say nothing about how many projects use the tool.
- The documentation site `ai-trackdown.github.io/ai-trackdown` returned 404, so only repository pages were read.
- C18 describes the tool as "Projects → Epics → Issues → Tasks"; the schema also has pull requests and comments, and
  the CLI allows an issue without an epic and a task without an issue.
- The claim that it is "designed to give AI agents low-token project scope and task state at session startup" is the
  README's, not something a benchmark or a user report confirms.

## Sources

- https://github.com/bobmatnyc/ai-trackdown — README, `SCHEMA.md`, `AI-AGENT-PROMPT.md`, `llms.txt`, repository metadata
  (read 2026-12-07)
- https://github.com/bobmatnyc/ai-trackdown-tools — README and source: `src/index.ts`, `src/commands/backlog.ts`,
  `state.ts`, `resolve.ts`, `health.ts`, `status.ts`, `ai/generate-llms-txt.ts`; `src/utils/relationship-manager.ts`,
  `validation.ts` (read 2026-12-07)
- https://www.npmjs.com/package/@bobmatnyc/ai-trackdown-tools — version, licence, dependencies, downloads (read
  2026-12-07)
- GitHub REST API for both repositories — commits, archive state, stars, open issues, licence (read 2026-12-07)
- `https://ai-trackdown.github.io/ai-trackdown/` — 404 on 2026-12-07
