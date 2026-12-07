# MI-R14 What dq-design can learn from sprint.md

Findings for `XX-Rn`, gathered on 2026-12-07 from the aiboard repository and its Glama listing (sources at the end);
nothing here is decided, and each idea is only a candidate. The item belongs to `MI` (implementation items) because the
overlap is a task tracker's work items, readiness and claiming, and those ideas would change the `Summary:` line and
`Blocked By` field (`MI-D4`). C18 names the tool "sprint.md"; no repository, package or site of that name could be found,
and the description matches **aiboard** (`flashist/aiboard`), whose sprint record is a file called `sprint.md`; the
findings below are aiboard's, and the name is recorded under Not verified.

## What sprint.md is

**What it is.** aiboard describes itself as "A Jira/Trello-style issue tracker where the filesystem is the database.
Built for AI agents, readable by humans", with "no server state, no database". It is Python (`>= 3.9`) with no
dependencies, MIT licence ("Copyright (c) 2026 Mark Dolbyrev"), version `0.1.0` in `pyproject.toml` and
`aiboard/__init__.py`, and the classifier `Development Status :: 4 - Beta`. The repository was last updated on
20 October 2026 and had no stars when its page was read; Glama scored its maintenance as "Activity: Slowing" on
2026-10-25. Adopting it costs no service, database, build step or network call: it is a CLI (`pipx install
git+https://github.com/flashist/aiboard.git`) with an optional local web board on `127.0.0.1:8484` and an optional MCP
server. For dq-design the ideas cost nothing and touch no dependency (`TR-D13`); adopting the tool itself would add a
second tracker next to the design's items.

**What it models.** The units are tasks and sprints, each a folder. A task is `tasks/<status>/T-001-<slug>/` holding
`brief.md` (a small YAML front-matter subset plus a free Markdown body), `worklog.md` (append-only entries of ISO
timestamp, author and text) and, if anyone discusses it, `comments.md`. The status is the parent folder —
`backlog`, `in-progress`, `done`, `cancelled` — and is never a field; aliases such as `todo`, `wip` and `closed` are
accepted. Ids are sequential (`T-001`), allocated as the highest existing number plus one across every status folder,
and lookup forgives `T-1`, `1` or the folder name. Fields are `id`, `title`, `sprint`, `priority`
(`low`/`medium`/`high`/`critical`), `rank`, `assignee`, `labels`, `blocked_by`, `created` and `updated`. A sprint is
`sprints/<status>/S-001-<slug>/sprint.md`, with goal, dates and a `tasks:` list in front matter and a generated
`## Tasks` checklist in the body. The only link is `blocked_by`: a task is blocked while any named id is still in
`backlog` or `in-progress`. Approval and immutability are absent: nothing is approved, nothing is frozen, and the only
guard is that starting a blocked task refuses without `--force`. The truth lives in the folders, found by walking up to
`aiboard.json`; there is no git ref, database or hosted service.

**How an agent uses it.** It finds ready work with `aiboard task list --unblocked` (or MCP `list_tasks` with
`unblocked: true`), in `rank` order, filtered by status, sprint or assignee, with `--json`. It claims atomically with
`aiboard task start T-001 --as claude`, which moves the folder and sets the assignee in one step and fails if someone
else holds the task; every write takes an advisory lock on `.aiboard.lock`, so two agents cannot take the same id or
interleave a folder move with a sprint rewrite. It records what it found with `task log` (worklog) and `task comment`
(conversation for humans), and agents are told to read the comments on their task before finishing. It finishes with
`task change-status T-001 done --note ...`, which moves the folder and appends the worklog; a task in progress with no
entry for longer than `stale_after_hours` (default 24) is reported as stale. The per-session context cost is one command
with `--json`, or the MCP surface of 20 tools; `aiboard agents-md` inserts a marked, idempotent block into `AGENTS.md`
and `CLAUDE.md`, and `aiboard info` names the board the CLI resolved.

**What it checks, and how.** `aiboard check` is the only enforcement. It reports missing blockers, dependency cycles, a
sprint checklist out of step with the folders and stale tasks, and exits 1; `--fix` repairs stale sprint checklists.
There is no hook and no CI step in the repository, and the README presents `check` as a report that agents are told to
run. Id uniqueness is protected at write time (highest plus one under the lock), not checked after the fact.
Traceability from code or tests is absent, and so is any immutability of accepted decisions.

## Where it overlaps dq-design

| Concern | sprint.md | dq-design |
|---|---|---|
| Unit of work | task folder; sprint folder | implementation item `XX-In`; also decisions, questions, research, changes |
| Ids | `T-001`, next highest + 1 across folders | subsystem prefix + sequential number (`MI-D2`) |
| Status | the parent folder; no field to drift | a status word in the single `Summary:` line (`MI-D4`) |
| Blockers and readiness | `blocked_by`, readiness computed | `Depends on items` and a hand-kept `Blocked By` (`MI-D4`) |
| Ready work | `task list --unblocked`, in `rank` order | a `grep` over `Summary:` lines (documented in CLAUDE.md) |
| Claiming | atomic `task start --as`, advisory lock | absent |
| Working notes | `worklog.md` and `comments.md` per task | `Evidence` and the item text; no per-item log |
| Storage | Markdown folders in the repository | Markdown files in the repository, reviewed in diffs (`MI-D1`) |
| Human approval | absent | approved status tags and the approval guard (`CX-D3`) |
| Design rationale | absent | decisions, questions and changes (`MI-D6`) |
| Overview | terminal/web kanban, `info` | `STATUS.md`, HTML, JSON (`OV-D1`) |
| Repairs | `check --fix` | `check` reports; nothing is fixed for you |

The difference that matters most: aiboard makes the status a *place*, dq-design makes it a *word in a line shared with
the rest of the design*. aiboard is further along at the agent loop (claim, work, finish, stale); dq-design is further
along at why the work exists and at guarding what was settled.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **`check --fix` for mechanical findings.** aiboard's `--fix` repairs exactly one thing, the stale sprint checklist,
   and refuses the rest. dq-design has findings with one right answer: a finished id still in `Blocked By`, `blocked`
   with an empty list, a Coverage row out of step. A `check --fix` that rewrites only those, and never an approved
   decision, would save agents the multi-file ritual CLAUDE.md describes. Mechanism: the `check` command; no decision
   covers a fix mode, so this is **new**.
2. **Staleness as a finding.** aiboard turns "an agent died holding this" into a reported state with a configurable
   cut-off. dq-design's `in progress` says nothing about age: an item can sit there for months and no check notices.
   Mechanism: a finding kind plus the `in progress` word (`MI-D4`); the finding kind is **new**. It needs a date, and
   items carry none, so the age would have to come from git history (dq-design already has git helpers).
3. **An atomic claim for parallel sessions.** aiboard's `task start --as` with a lock is the clean answer to two agent
   sessions taking the same work. In dq-design the closest fit is an optional owner on the `Summary:` line, set by a
   command and cleared when the item finishes, plus a finding when a claimed item's branch is gone. Mechanism: the
   `Summary:` line and its fixed fields (`MI-D4`); it is a design change, and `MI-R1` (Beads) raised the same gap, so
   the change should settle the owner format once for both.
4. **`init` writes the agent rules, not each project by hand.** aiboard's `agents-md` inserts a marked block that a
   re-run refreshes, so the instructions stay in step with the tool version. dq-design's `init` (`TC-D3`) writes a
   config and a starter tree, while every project copies the working rules into its CLAUDE.md by hand. A generated,
   versioned snippet would keep projects in step with the release they pin.
5. **`info`: say which root and config won.** aiboard walks up to `aiboard.json` and `aiboard info` shows the resolved
   board, because resolving from the wrong directory is a real failure. dq-design's `--root` defaults to the git top
   level, which is usually right but silent when it is not. Mechanism: a small `info` command printing the root, the
   config file and the docs folder; **new**.

## What does not fit

- **Folder as the status.** It is the cleanest thing aiboard does and the wrong thing here. dq-design keeps a
  subsystem's decisions, questions, research and items in one `design.md` / `implementation.md` pair (`MI-D1`), read
  and reviewed as diffs (`MI-D5`); one folder per item would scatter the design, break the file grammar and make the
  status unreadable in the diff. The status word in `Summary:` (`MI-D4`) is deliberate.
- **Sprints as a second unit of work.** dq-design orders by dependency and by the design, not by a time box
  (`MI-D4`); a sprint folder would add cadence that no check or report consumes (`OV-D1` renders statuses, not
  iterations).
- **A `rank` integer for the queue.** File order and `Blocked By` already say what is next; a second ordering field
  would disagree with them.
- **Priority, labels and assignee as first-class item fields.** Priorities duplicate what changes and decisions say,
  and the tracker sync is still deferred (`MI-Q1`, `MI-Q2`); only the owner has a use, and that is idea 3 above.
- **A local web server.** dq-design makes no network calls; the static HTML overview is enough (`OV-D1`).
- **A comments file.** Review in dq-design happens in the pull request diff, where the reviewer already is, not in a
  file only the agent reads.

## Not verified

- **The identity.** No repository, PyPI/npm/crates.io package or product page named "sprint.md" could be found, and
  `sprint.md` serves an empty parking page over HTTP. Its C18 description matches aiboard, including the `sprint.md`
  file inside a sprint folder; that reading was used. If C18 meant a different tool, this item should be redone.
- **The GitHub sync.** C18 says the tool "can sync to GitHub"; aiboard's README, command table and `AGENTS.md` show no
  such sync. It is recorded as absent, and the disagreement stands unresolved.
- **Release and activity.** No GitHub release or tag list was read; the version is from `pyproject.toml` and
  `__init__.py`, and the last-updated date and star count come from the repository page, not a release feed.
- **`check`'s full finding list.** Only the command table and the README paragraphs on blockers, cycles, sprint drift
  and stale tasks were read, not the source; whether it reports duplicate ids is not established.
- **Field validation.** Whether `check` validates every front-matter field, and the exact YAML subset accepted, were not
  established.
- **Sprint membership.** Whether a task may belong to more than one sprint, and how the two sides are reconciled after
  a hand edit, was not established beyond the `check` note that a mismatch is reported.

## Sources

- https://github.com/flashist/aiboard — `LICENSE`, `pyproject.toml`, `aiboard/__init__.py`, `AGENTS.md`, repository
  page; read 2026-12-07.
- https://glama.ai/mcp/servers/flashist/aiboard — README text, command table, 20 MCP tools, maintenance score dated
  2026-10-25; read 2026-12-07.
- http://sprint.md — checked 2026-12-07; an empty page, no product.
