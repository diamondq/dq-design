# MI-R2 What dq-design can learn from Task Master AI

Findings for `MI-R2`, gathered on 2026-12-07 from the Task Master AI repository and its documentation site (sources at
the end). Nothing here is decided: each idea is only a candidate, and none has become a change. It is an `MI-` item
because the overlap is implementation items and their blockers; the overview and checks overlaps are small.

## What Task Master AI is

Task Master AI (npm package `task-master-ai`, command `task-master`, written `tm` in its docs) describes itself as "a task
management system for AI-driven development, designed to work seamlessly with any AI chat". Its pitch is narrower than a
tracker's: a product requirements document (PRD) is parsed by a language model into dependency-ordered tasks and subtasks,
each with implementation details and a test strategy, and an agent is then handed the next task to do. It exists to stop
a coding agent from inventing its own plan; the package description says it "doesn't overwhelm and confuse Cursor".

- **Licence.** MIT with the Commons Clause (copyright 2025 Eyal Toledano, Ralph Khreish). The Commons Clause withdraws
  the right to sell the software or offer it as a hosted service, so GitHub reports it as "Other", not an OSI licence.
  Reading ideas from it is unaffected; copying code into an Apache 2.0 project (`TR-D3`) would need care.
- **Written in.** TypeScript in `packages/tm-core` and `apps/cli`, with older JavaScript modules still in
  `scripts/modules/` and `mcp-server/`; an npm-workspaces monorepo built with turbo and tsdown. Node >= 20.
- **Maturity.** Created 2025-03-04; 28.6k stars and 2.6k forks; latest release `task-master-ai@0.43.1` on 2026-03-31,
  and the newest commit on `main` in the listing read is 2026-04-23 (GitHub reported a push on 2026-12-02, presumably on
  another branch). It is pre-1.0. The repository page showed 163 open issues and 54 open pull requests. The changelog is
  long and release-heavy, mostly model-provider and IDE-integration work.
- **What adopting it would cost dq-design.** A Node toolchain and npm package (a second runtime beside Python), an MCP
  server process, a model-provider API key (or a Claude Code or Codex CLI) and therefore network calls, and either a
  local JSON store or the vendor's cloud (Hamster, Supabase-backed). Error and AI telemetry through Sentry is on by
  default (`anonymousTelemetry: true`, with a hard-coded DSN). None of that fits the one-runtime-dependency rule
  (`TR-D13`) or the checker's no-network rule (`CX-D7`); the parts worth taking are shapes of data and commands, not the
  stack.

## What it models

- **Units.** A *task* has an integer `id`, `title`, `description`, `status`, `priority`, `dependencies`, `details`,
  `testStrategy`, optional `subtasks`, `metadata`, `assignee`, timestamps, `effort` and complexity fields. A *subtask*
  has an `id` inside its parent and a `parentId`; subtask ids are dotted (`5.2`), up to three levels.
- **Tags.** A second axis above tasks: each *tag* is an isolated workstream with its own task list and its own id
  sequence starting at 1. `add-tag --from-branch` names a tag after the current git branch; `state.json` holds the
  current tag; most commands take `--tag`.
- **Ids.** Integers per tag, positional rather than permanent: `task-master move --from=5 --to=25` puts a task at a new
  number and creates a placeholder if the slot is empty. Format and uniqueness within a tag are validated.
- **Statuses.** `pending`, `in-progress`, `done`, `review`, `deferred`, `cancelled`, `blocked` (the task entity accepts
  seven; the published task-structure page lists six and omits `blocked`). Marking a parent `done` marks its subtasks
  `done`. A task cannot be completed while a subtask is open or while it is `blocked`, and a `done` task cannot be set
  back to `pending`. A dependency counts as satisfied when its target is `done` or `cancelled`.
- **Priorities.** `low`, `medium`, `high` in the docs, `critical` as well in the entity.
- **Dependencies.** A plain array of task ids, which the docs say may cross tags. Adding one is refused if the target
  does not exist or the link would make a cycle; `validate-dependencies` reports missing targets, self-dependencies and
  cycles, and `fix-dependencies` rewrites them.
- **Absent.** There is no unit for a decision, a rationale, a question, a change request or an approval. Nothing is
  immutable: titles, details and dependencies are rewritten on request, and only the done→pending transition is refused.
  There is no owner in the workflow sense: `assignee` exists as an optional field, but no command in the pages read sets
  it, and two sessions "claim" a task only by setting it `in-progress`. There is no link from code or tests back to a
  task; `testStrategy` is prose written by the model and checked by nobody.
- **Where the truth lives.** Solo mode writes `.taskmaster/tasks/tasks.json`, one generated file per task beside it,
  PRDs and saved research under `.taskmaster/docs/`, and `.taskmaster/state.json` plus `.taskmaster/config.json`.
  Whether that is committed is the user's choice; Task Master's own repository tracks a 1.5 MB `tasks.json`. Team mode
  moves the truth to Hamster's cloud database and syncs it in real time.

## How an agent uses it

- **Finding work.** `tm next` returns the highest-priority task whose dependencies are satisfied, with its details,
  its subtasks and the commands to start or finish it. `tm list --ready` and `--blocking` filter the list, `--all-tags`
  spans tags, and `tm clusters` groups tasks by topological level so parallel work is visible. Through MCP the same is
  `next_task` and `get_tasks`.
- **Claiming.** There is no claim command and no lease. An agent sets the task `in-progress` (`set_task_status` in MCP),
  and that is the whole protocol. Concurrent writes to `tasks.json` are made safe by a cross-process lock file with a
  10-second stale timeout and atomic temp-file-and-rename writes, added because several Claude Code windows lost
  updates; the lock protects the file, not the work.
- **Recording what it found.** `update-subtask` appends a timestamped note to a subtask instead of replacing its details;
  `update-task` replaces a task's details; `research --save-to=5.2` writes findings into a task or subtask; `metadata`
  holds arbitrary JSON that the AI schemas deliberately ignore, so it survives regeneration.
- **Finishing.** `set-status ... done` (MCP `set_task_status`); after that the report is the next `next`. There is no
  evidence field and no check that what `details` or `testStrategy` promised happened.
- **Context cost.** The MCP server loads 7 "core" tools at about 5,000 tokens, 15 "standard" tools at about 10,000, or
  all 36 at about 21,000, selected with `TASK_MASTER_TOOLS`; the README gives those numbers as the reason for the
  setting. CLI use costs one command's output instead of a schema, and `list --compact` and `--json` exist for scripting.

## What it checks, and how

- **Link integrity.** Yes, for task-to-task dependencies only: `validate-dependencies` finds missing targets,
  self-dependencies and cycles, `fix-dependencies` repairs them, and `add-dependency` refuses to write a cycle or a link
  to a missing task. Nothing checks a link between a task and any other document.
- **Id uniqueness and gaps.** Uniqueness within a tag is validated, and the id format is checked by a Zod schema. Gaps
  are not a finding: `move` creates placeholder tasks on purpose, so sparse numbering is normal.
- **Traceability from code and tests.** None. No source file is scanned, no test name is tied to a task, and the
  generated per-task files are an export that nothing proves is current ("regenerate after updates" is advice, not a
  check).
- **Immutability of accepted decisions.** None, because there are no accepted decisions. The only comparable rule is
  the refusal to move a `done` task back to `pending`.
- **How enforcement happens.** A validator the user or agent chooses to run (`validate-dependencies`), Zod schema
  validation of model output and of task entities at write time, and file locking. There is no git hook, no CI action
  and no command that fails on a broken task graph; nothing runs unless it is asked for.

## Where it overlaps dq-design

| Concern | Task Master AI | dq-design |
|---|---|---|
| Unit of work | task, with nested subtasks | implementation item (`MI-D4`); also decisions, questions, research, changes (`MI-D2`) |
| Ids | integer per tag, positional, can be moved | subsystem prefix + number, never renumbered or reused (`MI-D2`) |
| Statuses | seven, including `review` and `blocked` | todo, blocked, in progress, done, dropped (`MI-D4`) |
| Blockers | `dependencies` array, readiness computed | hand-kept `Blocked By`, plus permanent `Depends on items` (`MI-D4`) |
| Ready work | `next`, `list --ready`, `--blocking`, `--all-tags` | a `grep` over `Summary:` lines (documented in CLAUDE.md) |
| Parallel workstreams | tags, each with its own list and numbering | one tree; subsystems and folders already partition it (`MI-D1`) |
| Where work comes from | a PRD parsed by a model | the design: changes, decisions, questions (`MI-D6`) |
| Human approval | none | status tags and the approval guard (`CX-D3`) |
| Storage | `tasks.json` in the repo, or the vendor's cloud | Markdown in the repository, reviewed in diffs (`MI-D1`) |
| Verification | `testStrategy` prose per task | Coverage rows and test names (`CS-D8`) |
| Overview | `list`, `clusters` (table, tree, mermaid, JSON) | `STATUS.md`, the HTML page, JSON (`OV-D1`) |
| Change records | none | changes with `Spawned:` and `Outcome:` (`MI-D6`, `MI-D9`) |
| Research | `research` command: live web search, saved to a task | a research topic with a findings file (`MI-R1` as the pattern) |
| Two agents at once | file lock and atomic writes; `in-progress` is the claim | sequential ids; a duplicate id after a merge is a problem (`MI-D2`) |

The difference that matters most: Task Master AI produces *the plan for one feature* and drives an agent through it;
dq-design records *why the design is what it is* and checks that the work and the code agree with it. Task Master has
no decision, no approval and no code traceability, so most of dq-design has no counterpart. The overlap is the
implementation-item half, and there Task Master is further along at answering "what do I do next" in one call.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A ready/blocking query computed from the dependency graph.** Task Master answers "what can I start" with
   `next`, `list --ready`, `list --blocking` and `list --ready --blocking`, over the same data it stores, with `--json`
   and `--all-tags`. dq-design answers with a `grep` that every project copies. A `dq-design ready` (and `blocked`) that
   reads what `build` already parses would fit the plain-text model and could include open questions and research as
   well as items. It touches `MI-D4` (the `Summary:`/`Blocked By` model it reads) and the fixed command set in
   `TC-D59`, so it is a change, not a finding.
2. **Topological levels in the overview.** `tm clusters` groups tasks into levels that can run in parallel and prints a
   table, an ASCII tree, a mermaid diagram or JSON. dq-design already derives build order from `Depends on items` and
   already ranks blockers in the HTML page (`OV-D13`); showing the levels, and letting the page be exported as mermaid
   or JSON, would extend `OV-D1` without new data.
3. **An append-only work log on an item.** `update-subtask` appends a timestamped note rather than replacing the
   subtask's details, so an agent's findings accumulate where the next session reads them. In dq-design an item has
   `Evidence` only once it is done, and the field names are fixed (`MI-D5`), so findings made mid-item have nowhere to
   go except `design.md` or the commit. A "notes" field or a short append-only section would touch `MI-D5` and
   `MI-D4`; it is a change.
4. **Machine-readable findings.** Every Task Master command takes `--json`, and `clusters --json` is documented as the
   programmatic path. dq-design emits JSON only for the whole overview (`OV-D1`, `OV-D2`); `check` prints
   `check[kind]: message` lines. A `check --json` that serialised the kind and subjects it already computes (`CX-D1`,
   `CR-D2`) would let an agent fix findings without parsing prose, and would keep `TC-D2` true because it writes
   nothing.
5. **Refusing to reopen a finished item silently.** The task entity will not move `done` back to `pending`. dq-design
   guards approved *decisions* (`CX-D3`) but an item can go from `done` to `todo` with its Evidence intact and nothing
   said. A finding (or a required reason in `Evidence`) would touch `MI-D4` and the item status table in `MC-D3`.
6. **A status word for "waiting on a person".** Task Master has `review`, which means the work is finished but not
   accepted. dq-design's nearest equivalents are `blocked` naming an id and the deferred pages (`OV-D17`), neither of
   which reads as "a human must look at this". A `review`-like word would be a new role in `MC-D3` and a new status in
   `MI-D4`; low fit, because the user already reviews every change at commit time.
7. **A planning document that spawns items.** `parse-prd` turns one prose document into an ordered set of tasks, later
   grown by `expand` and re-scored by `analyze-complexity` (a 1–10 score, a recommended subtask count and a threshold
   for expanding). The *generation by a model* does not fit (see below), but the shape — one request document becoming
   many dependency-ordered items — is what a change already does (`MI-D6`, `MI-D10`). The only idea worth keeping is
   that the split is mechanical and repeatable rather than retyped. Low fit as a change; nothing to build now.

## What does not fit, and why

- **AI in the loop.** Parsing, expanding, re-scoring and researching are all model calls. dq-design's checks never touch
  the network (`CX-D7`), its one runtime dependency is a Markdown renderer (`TR-D13`), and only the user approves
  (`CX-D3`). A model that writes the plan would also put the plan's authorship outside the diff review that `MI-D1`
  relies on.
- **JSON as the source of truth.** dq-design's design is Markdown that people read and review in diffs (`MI-D1`); Task
  Master's own 1.5 MB `tasks.json` shows what a long-lived JSON store looks like in a repository, and team mode moves it
  out of the repository entirely.
- **Mutable positional ids.** `move` renumbers tasks and invents placeholders, which is the opposite of `MI-D2`
  ("never renumbered or reused"). The readability of dq-design's ids is worth more than the flexibility.
- **Tags as parallel task lists.** dq-design's subsystems already partition ids and files (`MI-D1`, `MI-D2`); a second
  numbering axis per branch would multiply id sequences and make `Blocked By` ambiguous.
- **Priorities (`low` to `critical`).** Ordering comes from dependencies and from the design, as the Beads reading
  concluded (`design/model/items/research/MI-R1-beads.md`); a priority field would duplicate what changes and decisions say.
- **The MCP server.** An extra Node process plus 5,000 to 21,000 tokens of tool schemas, for reads a shell command
  already answers. The Beads reading reached the same conclusion about CLI against MCP.
- **Cloud team mode and default telemetry.** A Supabase-backed service, OAuth login and a hard-coded Sentry DSN: a
  service, a network call and an account. dq-design makes no network calls (`CX-D7`).
- **`testStrategy` as prose.** It is a promise nobody checks. dq-design's Coverage table and decision-named tests
  (`CS-D8`) are the stronger mechanism and should not be replaced.

## Not verified

- Whether `assignee` is written anywhere: the field exists on the task entity, but no command or MCP tool in the pages
  read sets it, and the autopilot/`clusters start` path was not read in detail.
- Which store is authoritative for tags: the tags page says one file per tag (`tasks_<tag>.json`), the task-structure
  page says one JSON object keyed by tag. Both are published; the code paths behind them were not followed.
- The exact default for `TASK_MASTER_TOOLS`: the README says all 36 tools load by default, while `docs/configuration.md`
  and the MCP page say `core` (7) is the default.
- The list of statuses and priorities differs between the published task-structure page and the task entity (`blocked`,
  `critical`). The entity is likely newer; not confirmed.
- Whether the divide between `scripts/modules/` (JavaScript) and `packages/tm-core` (TypeScript) means some commands
  still run the older validation.
- How `validate-dependencies` treats a dependency that crosses tags; the docs say such dependencies are allowed, but the
  validation code read is the single-file manager.
- Counts of issues, stars and releases are as the repository page and API reported them on the date read, not averaged.
- npm's current `latest` was not queried; the version comes from `package.json` and the GitHub release for 0.43.1.

## Sources

- https://github.com/eyaltoledano/claude-task-master (README, repository page, file tree, GitHub API metadata)
- `package.json`, `LICENSE`, `CHANGELOG.md` at `main`
- `docs/`: `README.md`, `task-structure.md`, `command-reference.md`, `configuration.md`
- https://tryhamster.com/docs/taskmaster/ (its task-workflow pages) `task-workflow/dependencies`,
  `task-workflow/tags`, `capabilities/mcp`, `capabilities/cli-root-commands`, `capabilities/clusters`,
  `team/overview`
- Source read at `main`: `packages/tm-core/src/modules/tasks/entities/task.entity.ts`,
  `packages/tm-core/src/modules/tasks/validation/task-id.ts`, `scripts/modules/dependency-manager.js`,
  `scripts/modules/utils.js`, `apps/cli/src/commands/set-status.command.ts`
- Sample state: `.taskmaster/tasks/task_002_tm-start.txt`, `.taskmaster/state.json`, `.taskmaster/config.json`
  (Task Master's own repository)
- GitHub releases, tags and commits APIs for the repository, read on 2026-12-07
