# MI-R4 What dq-design can learn from Taskmd

Findings for `XX-Rn`, gathered on 2026-12-07 from the taskmd documentation site, its GitHub repository, release notes and
API metadata (sources at the end). Nothing here is decided: each idea is only a candidate, and none has become a change.
It is an `MI-` item because the overlap is implementation items — ids, statuses, blockers, ready work and claims — and
every idea below would change that half of the mechanism; the checks and output overlaps are small.

## What Taskmd is

Taskmd (command `taskmd`, repository `driangle/taskmd`) is "markdown-based task management designed for both humans and
AI coding assistants": every unit of work is a `.md` file with YAML frontmatter under `tasks/` next to the code, managed
by a CLI, a local web dashboard, a set of Claude Code skills and an MCP server. Its premise is that an agent cannot click
through Jira but can read and write a file, so the file is the integration layer and no service sits in between. A task
is meant to fit one agent session, with an Objective, a checklist and Acceptance Criteria in its body. C18 describes it
as "no server or MCP"; neither is required to read or write the queue, but the project ships both as optional surfaces,
so the file format is the contract and the surfaces are extras.

- **What it is, licence, maturity, cost.** MIT (`LICENSE`, "MIT License"). Go for the CLI and the `sdk/go` library;
  TypeScript and Svelte, in a pnpm workspace, for the embedded dashboard. Repository created 2026-02-08; 79 stars, 18
  forks, 749 commits on `main`, 4 open issues and 2 open pull requests when read; the newest release is v0.8.1 on
  2026-11-04, and `main` was last pushed 2026-11-05. Pre-1.0, with a published task spec v1.2, an operations spec v1.0,
  a conformance suite and a Go SDK. Nothing it does needs a network or a database. Adopting it as a tool would cost a
  second runtime — a Go binary installed by brew, npm-free `go install`, Docker or a release archive — and a second spec
  to keep in step with the design; borrowing the shapes below costs neither, and needs no new dependency (`TR-D13`).

- **What it models.** A *task* is one file: `id` and `title` required; `status`, `priority` (`low`–`critical`), `effort`
  (`small`–`large`, or a project's own ordered list), `type`, `dependencies`, `tags`, `group` (the subdirectory),
  `owner`, `phase`, `touches` (declared code scopes), `context` (explicit file paths), `parent`, `created_at`,
  `completed_at` and `cancelled_at` (set automatically), `verify`, `pr` and `external_id`, all optional. Ids are unique
  across the project and can be sequential (zero-padded, the default), prefixed, random or ULID; the parser also derives
  them from the filename. The six statuses are `pending`, `in-progress`, `in-review`, `completed`, `blocked` and
  `cancelled`. Dependencies are a plain array of ids: a task is actionable only when each target is `completed`, and
  `cancelled` does not satisfy one. `parent` is organisational only — no blocking, no status cascade — and cycles are
  refused. There are no typed links and no separate blocker object; `blocked` is just a status, and the filter
  `blocked=any` merely means "has dependencies". There is no notion of a decision, of approval, of immutability or of an
  accepted record: any field of any task can be edited at any time, and history is whatever git keeps. The truth is the
  Markdown tree under `tasks/` (or `task-dir` in `.taskmd.yaml`), plus an optional `archive/`; no database, no refs, no
  SaaS. When GitHub or Jira sync is configured, it writes `external_id` back into the file, so the file stays the truth.

- **How an agent uses it.** *Find*: `taskmd next` returns at most five actionable tasks (status `pending` or
  `in-progress`, every dependency `completed`, no unresolved child) ranked by priority, critical-path depth, how many
  tasks they transitively unblock, and effort; `--explain` prints each component's points and the total, and the JSON
  carries the same breakdown always. `--root <id>` narrows the candidates to one task's upstream dependencies and
  subtree, `--quick-wins` and `--critical` narrow further, and a configured phase list is ordered strictly. *Claim*:
  `taskmd set <id> --status in-progress`, with `owner` as optional free text. In a repository with several git
  worktrees that is a real claim: read commands merge sibling worktrees into one view of "effective status", `next`
  never recommends a task already `in-progress` anywhere, and `set` refuses to write a task that exists only in a
  sibling. In one checkout it is last-write-wins; there is no lease, no TTL and no atomic compare-and-swap. *Record*:
  body checkboxes, `set` for any field, optionally `worklog <id> --add` (opt-in, refused unless `worklogs: true`), and
  `verify <id>` to run the task's own checks. *Finish*: `verify` first, then `set <id> --done`, which stamps
  `completed_at`; in `workflow: pr-review` mode the agent stops at `in-review` with `--add-pr` and completion waits for
  the merge. `commit-msg` turns a completed task into a conventional commit subject. *Context cost*: one CLI call or one
  file read per operation. The MCP server exposes 9 tools (list, get, status, next, search, context, set, validate,
  graph), the Claude Code plugin 13 slash commands, and `get-task-status`, `snapshot --core` and
  `status --statusline` exist precisely to return less. The docs quote no token figures for the MCP schemas or the
  skills.

- **What it checks, and how.** `taskmd validate` is the whole checker: required `id` and `title`, valid enum values
  (unknown `type` is a warning, the rest errors), duplicate ids, dependencies that point at no task, circular
  dependencies, a missing or self-referential `parent`, parent cycles, plus strict-mode warnings for missing status,
  priority, effort, group, tags or body, and a separate validation of `.taskmd.yaml` (unknown keys, scopes without
  paths, unknown `touches` values, bad `id` config). Exit codes are 0 valid, 1 errors, 2 strict-mode warnings only; the
  documented CI use is `taskmd validate tasks/ --strict` as a step, not a git hook (the repository's own `.githooks`
  are for its contributors, not a product feature). `deduplicate` repairs clashing ids: the oldest by `created_at`
  keeps its id, newer ones are reassigned, and files and cross-references are rewritten, with prompts for ambiguous
  references. What it does **not** enforce: no gap check on sequential ids, no link integrity outside the dependency
  and parent fields, no traceability from source code or tests (the `verify` commands prove a task is done, they never
  cite an id), and no immutability of anything — a `completed` task can be edited or reopened without complaint.

## Where it overlaps dq-design

| Concern | Taskmd | dq-design |
|---|---|---|
| Unit of work | one Markdown file with YAML frontmatter | an implementation item, a heading in `implementation.md` (`MI-D1`, `MI-D4`) |
| Why the work exists | not modelled; free text and `external_id` to an outside tracker | decisions, questions and changes (`MI-D6`) |
| Ids | strategy is a setting (sequential, prefixed, random, ULID); unique; derivable from the filename | subsystem prefix and number, never renumbered or reused (`MI-D2`) |
| Statuses | `pending`, `in-progress`, `in-review`, `completed`, `blocked`, `cancelled` | `todo`, `blocked`, `in progress`, `done`, `dropped` (`MI-D4`) |
| Dependencies and blockers | `dependencies:` array; readiness derived from it; `parent` groups without blocking | `Depends on items` (permanent) and `Blocked By` (current), both written by hand (`MI-D4`) |
| Ready work | `next`, scored with `--explain` and scoped with `--root` | a `grep` over `Summary:` lines, documented in CLAUDE.md |
| Parallel sessions | `in-progress` in a worktree claims repo-wide; merged reads; `tracks` splits by `touches` | nothing beyond the status word; a duplicate id is only caught after a merge (`MI-D2`) |
| Checks | `validate` over fields, ids and the dependency graph, as a CI step | `check --strict` over links, ids, approval and output (`CX`, `CS`, `OV`) |
| Old work | `archive/`, skipped by every read but still read to resolve ids | `history/` folders, registered but not counted (`MI-D1`) |
| Overview | web dashboard (table, board, graph, stats, feed, validate), plus `board`, `graph`, `report` | `STATUS.md`, the HTML page and JSON (`OV-D1`) |
| History of one item | `feed` reads git log for status or any other field's transitions | none; git log is not read |
| Code and tests citing an id | none; `verify` runs commands, it does not cite | decisions cited in code and tests (`CS-D8`) |
| Agent setup | `init` writes `CLAUDE.md`/`AGENTS.md` for Claude, Codex or Gemini | `init` writes a config and a starter tree only (`TC-D3`) |

There is no approval row: taskmd has no decisions, so there is nothing to approve. The difference that matters most is
the same as with Beads: taskmd tracks *work*, dq-design tracks *design and the work that follows from it*. But taskmd
is the closest of the trackers read so far to dq-design's shape — one Markdown file per unit, ids people say out loud, a
plain array of blockers, no server — and its answers on parallel sessions, verification and id repair are more concrete
than Beads' because they need no new storage.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A claim that is the status word, read across worktrees.** dq-design's `in progress` says nothing about which session
   holds the item, and two sessions in two worktrees will both take it: each branch has its own copy of
   `implementation.md`, so the divergence is invisible until merge. Taskmd solves this without a new field — marking the
   task `in-progress` on a branch *is* the claim, and read commands merge sibling worktrees into an effective status with
   the worktree and branch named, rank ready work against that merged view, and refuse writes to a copy another worktree
   owns. The mechanism it would change is the `in progress` status and what `build` reads (`MI-D4`); the worktree overlay
   is new. It is a smaller change than Beads' owner-plus-lease, needs no new vocabulary, and fits the fact that dq-design
   users already work in worktrees.

2. **`verify`: machine-runnable Evidence.** An item's `Evidence:` is prose today, and the checker only tests that paths
   named there exist. Taskmd gives a task a typed `verify` list — `bash` with `run` and `dir`, and `assert` whose text
   the agent must judge — and `taskmd verify <id>` runs the shell checks with a timeout, fails fast or `--all`, and
   returns 0 or 1. An item would then carry the command that proves it is done, a `check` could require one before
   `done`, and the agent would no longer invent its own acceptance test. The mechanism is a field in the item (the
   section and field names are fixed by `MI-D5`, so this is a decision, not a setting) plus a command and a finding;
   both are new. The `assert` type is the interesting half: it makes the un-automatable part of acceptance explicit
   rather than pretending the shell proves everything.

3. **A scored `next`, with the reasons printed.** Same ground as Beads' `ready`, so the ordering this time rests on what
   taskmd adds: a score, a `--explain` breakdown whose points sum to the total, and `--root <id>` to ask "given this
   change, what is next toward it?". dq-design has no priority or effort, so the only derivable parts are how many items
   a thing transitively unblocks and whether it sits on the longest blocking chain — which is exactly the signal the
   `Blocked By` graph already holds. The mechanism is a new command, and the JSON key set of `OV-D2` if a `--json` is
   added. New.

4. **Repair duplicate ids, not only report them.** `MI-D2` makes a duplicate a problem, and a merge of two branches is
   how one appears; today the fix is a manual renumber across files. Taskmd's `deduplicate` is the missing half: the
   oldest task keeps its id, the newer ones are reassigned, files are renamed and referring text is updated, with
   `--dry-run` and a prompt where a reference is ambiguous. Applied to dq-design it would reassign only ids that were
   never on the other side of a merge, so it does not break "never renumber" (`MI-D2`) — the rule is about published
   ids, and a clash is by definition not published yet. The mechanism is a `check --fix`-style command; `MI-D2` covers
   the rule, the repair is new.

5. **An `archive` command, with archived ids still resolving.** `MI-D1` already registers a `history/` folder that is not
   counted, but moving a finished item there is a manual cut-and-paste. Taskmd has `archive --all-completed | --id |
   --dry-run`, keeps `archive/` out of every read, and — the part worth copying — still reads archived files when
   resolving dependencies and checking ids, and reserves their ids so `next-id` cannot hand one out again. For dq-design
   that means `history/` entries keep satisfying `Blocked By` and `Depends on items` references after the move. The
   mechanism is a command plus a rule about what counts as a link target; `MI-D1` is the existing id.

6. **`tracks`: split ready work by declared scope.** Taskmd's `touches` field names the code areas a task changes, and
   `tracks` assigns tasks that share a scope to different tracks so two can run at once without merge conflicts. In
   dq-design the conflict unit is not code but the design files: two sessions editing the same subsystem's
   `implementation.md` or `design.md` collide, while two different subsystems do not. A `tracks`-style command over
   ready items, grouped by subsystem, would tell a fleet of agents which items can run together — without a new field,
   since the subsystem is already in the id (`MI-D1`, `MI-D2`). New command.

7. **A timeline, from git.** The overview shows the state now; nothing shows that an item went `todo` → `blocked` →
   `todo` last week, or which commit did it. `taskmd feed` reads `git log` for creation, modification and renames,
   prints the abbreviated hash and author per line, and `feed <id> --field status` gives one item's transitions. A
   history section or page on the overview (`OV-D1`) is the mechanism; it reads git the way the approval guard already
   does (`CX-D3`), so no new stored data. New rendering.

8. **Cheaper payloads.** Three small answers to context cost: `snapshot --core` (id, title, dependencies only),
   `get-task-status` (frontmatter without the body), and `status --statusline` (one line naming the current item) for a
   shell prompt. dq-design's JSON is one fixed shape (`OV-D2`, with `"format": 1`); a `--core` level would be an added
   key set, and a one-line "what is in progress here" a new command. Small and independently useful.

9. **`external_id` on the item, for the deferred sync.** When `MI-Q1`/`MI-Q2` are taken up, taskmd's shape is a single
   `external_id` written by the sync engine into the task itself, plus `sync --conflict skip|remote|local`. It keeps the
   file as the only truth and needs no side table, which is the answer dq-design's one-file-per-change rule (`MI-D15`)
   would want. The mechanism is a field (`MI-D5` is the fixed list) or a change; no id yet beyond the two questions.

10. **Never lose a file silently.** Two small disciplines: a file whose frontmatter contains `id`, `status`, `priority`
    or `dependencies` at the start of a line but does not parse is reported as a broken task, while foreign Markdown is
    skipped quietly; and `add --group` refuses to write into a directory the scanner cannot see, naming why. dq-design's
    parser quietly skips what it does not recognise (`MI-D12` lists the skipped files), so a malformed `### example-XX-I7` is
    invisible. A finding for an id-shaped heading that failed to parse would close that hole. New finding kind.

## What does not fit

- **Deriving `Blocked By` from `Depends on items`.** Taskmd computes readiness from the array and has no other record;
  dq-design keeps the two apart on purpose, and the check that they agree is what catches a stale entry. Deriving one
  from the other would delete the cross-check.
- **Priority and effort as fields.** A `P0`–`P3` or a size would duplicate what changes and decisions already say about
  order, as Beads' note said. Taskmd's configurable effort vocabulary is a good pattern for a value list — the project's
  list replaces the default entirely and its order drives comparison, sorting and scoring — but it is worth copying only
  if a field ever needs an enum, not as a new field.
- **Phases, and a strict roadmap order.** dq-design's layers and subsystems are not stages, and taskmd's own guide warns
  that overloading a phase list makes the order meaningless; `next.unphased` and `--strict-phases` are the complexity
  that follows from making an order do two jobs.
- **One file per item.** Splitting items into a file each would trade one reviewable diff per subsystem for hundreds of
  file renames, and the `implementation.md` shape is fixed (`MI-D5`).
- **`in-review` and the `pr-review` workflow.** `done` plus git already says a change is merged; a status that mirrors a
  pull request duplicates state that can go stale, and dq-design has no PR to look at.
- **The dashboard and the MCP server as shipped.** A local server with an unauthenticated write API is a process and an
  attack surface dq-design's static HTML does not have, and every additional tool schema is a second description of the
  grammar to keep in step (`MI-D5`) on a package that allows one dependency (`TR-D13`).
- **A free-text `owner` with no check.** Taskmd validates nothing about `owner`; an unvalidated field would be a comment,
  not a claim. The claim that fits is the status across worktrees, in idea 1.

## Not verified

- **Which "taskmd" C18 meant.** At least three projects are close to the name: `driangle/taskmd` (Go, YAML frontmatter,
  `tasks/`), `scottopell/taskmd` with its PyPI package `taskmd` (metadata in the filename,
  `DDNNN-pX-status--slug.md`, statuses `ready`/`in-progress`/`blocked`/`done`/`wont-do`/`brainstorming`), and
  `tasksmd/tasks.md` (a different product: one `TASKS.md` file, checkboxes, `**ID**:` lines). The `driangle` project is
  the one C18 describes — YAML frontmatter for status, priority and dependencies, one Markdown file per item — and all
  findings above are from it. The other two were read only far enough to rule them out.
- **Whether two agents in the same checkout are protected.** The docs promise collision-freedom only across worktrees;
  nothing states what happens when two sessions write `in-progress` to the same file in one checkout. The reading above
  assumes last-write-wins, but no page says so.
- **Token cost.** No page gives a figure for the MCP tool schemas or the plugin commands, so the claim that the CLI is
  cheaper is inference from the docs' own advice ("no MCP servers" needed), not a measurement like Beads' comparison.
- **How the overlay is implemented.** Statements about merged reads, effective status and the write guard come from the
  CLI, MCP and release notes; the Go source was not read, so the details of how sibling worktrees are discovered are
  unknown.
- **Where the pages disagree.** The FAQ and the core-concepts page list five statuses and omit `in-review`, which the
  specification, the CLI guide and the MCP tools all accept; the specification was used. The FAQ also says a task should
  be "completable in hours to a few days" while the spec's effort table caps `small` at two hours and `medium` at eight;
  no mismatch was resolved beyond quoting both.
- **Open counts.** The repository page shows 4 issues and 2 pull requests while the API's `open_issues_count` is 6, which
  counts pull requests as issues; the two are consistent but neither number is "open issues" alone.

## Sources

- https://driangle.github.io/taskmd/reference/specification.html (task spec v1.2, 2026-02-15)
- https://driangle.github.io/taskmd/reference/taskmd_operations.html (operations spec v1.0, 2026-02-28)
- https://driangle.github.io/taskmd/getting-started/concepts.html
- https://driangle.github.io/taskmd/guide/why.html
- https://driangle.github.io/taskmd/guide/cli.html
- https://driangle.github.io/taskmd/guide/mcp.html
- https://driangle.github.io/taskmd/guide/claude-code-plugin.html
- https://driangle.github.io/taskmd/faq.html
- https://github.com/driangle/taskmd (README, licence, repository metadata)
- https://github.com/driangle/taskmd/releases (release notes v0.4.0 to v0.8.1)
- https://api.github.com/repos/driangle/taskmd (stars, forks, counts, created and pushed dates)
- https://github.com/scottopell/taskmd and https://pypi.org/project/taskmd (name collision, ruled out)
- https://github.com/tasksmd/tasks.md (name collision, ruled out)

All pages read on 2026-12-07.
