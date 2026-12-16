# MI-R1 What dq-design can learn from Beads

Findings for `MI-R1`, gathered on 2026-12-06 from the Beads repository's documentation (sources at the end). Nothing
here is decided: each idea is only a candidate. The text below describes dq-design as it was on that date; the section
"What dq-design has taken up since" (added 2026-12-16) says which ideas have since become changes and decisions.

## What Beads is

Beads (command `bd`) is a "distributed graph issue tracker for AI agents, powered by Dolt", written in Go, MIT licence
("Copyright (c) 2025 Beads Contributors"), at 1.x. Its pitch is to give coding agents "persistent, structured memory"
instead of "messy markdown plans"; its own agent snippet says "Do not use markdown TODO lists for task tracking". Gas
Town, the orchestrator, is a layer above it: Beads' charter keeps orchestration concepts (schedulers, swarms, workflow
engines) out of its core.

- **Items.** Issues with a type (`task`, `bug`, `feature`, `epic`, `chore`, `gate`, `message`, custom types), a
  status (`open`, `in_progress`, `closed`, `deferred`, ...), priority `P0` to `P4`, labels, an assignee and free JSON
  `metadata`. The full field and status lists are not in the pages read.
- **Ids.** A project prefix and a short hash (`bd-a1b2`), from title, time and a random salt, whose length grows with the
  number of issues (4 to 8 characters) to keep the collision chance low. Children are `bd-a1b2.1`, up to three levels.
  A counter mode (`bd-1`, `bd-2`) exists but is not the default.
- **Dependencies.** Typed links. Blocking: `blocks`, `parent-child`, `conditional-blocks` (B runs only if A fails),
  `waits-for` (B waits for all of A's children). Not blocking: `related`, `tracks`, `discovered-from`, `caused-by`,
  `validates`, `supersedes`. Cycles are refused when written.
- **Ready work.** `bd ready` lists issues whose blocking dependencies are all closed, with filters (priority, label,
  type, assignee). `bd blocked` lists the rest.
- **Storage.** A Dolt database in `.beads/` is the source of truth; history is pushed to `refs/dolt/data` on the git
  remote. Dolt merges cell by cell. `issues.jsonl` is only an export for viewers and migration.
- **Agents.** `bd update <id> --claim` sets assignee and `in_progress` atomically, "the first claim wins"; claims can
  carry a lease (`--ttl`, `bd heartbeat`) that `bd reclaim` takes back from a dead worker. `bd create ...
  --deps discovered-from:<id>` records work found along the way. `bd prime` prints the workflow context and stored
  memories for an agent at the start of a session; `bd setup claude|codex|...` installs hooks and `bd init` writes
  `AGENTS.md`. Every command has `--json`. An MCP server exists, but the docs recommend the CLI when a shell is there
  (a couple of thousand tokens against tens of thousands for the MCP schemas).
- **Gates.** An issue that stands for a wait: `human` (closed only by `bd gate resolve`), `timer`, `gh:pr`, `gh:run`,
  another bead. `bd gate check` closes the ones that resolved. They exist because "issue state is decoupled from code
  state": a closed issue does not mean the code is merged.
- **Old work.** `bd admin compact` summarises old closed issues ("memory decay", to save context); `bd gc` and
  `bd prune` delete closed ones past an age, keeping those still referenced.
- **Templates.** Formulas (TOML) compile to protos and are poured into molecules: an epic whose steps flow through
  `bd ready`. Wisps are ephemeral molecules kept out of sync.
- **Other.** `bd doctor --fix` repairs mechanical problems. Two-way sync with GitHub Issues, Jira, Linear, GitLab, Azure
  DevOps, Notion. Anonymous usage metrics are on by default (`bd metrics off`, `DO_NOT_TRACK=1`).

## Where it overlaps dq-design

| Concern | Beads | dq-design |
|---|---|---|
| Unit of work | issue, typed | implementation item (`XX-In`); also decisions, questions, research, changes |
| Why the work exists | not modelled beyond the description and links | the design: decisions, questions, changes (`MI-D6`) |
| Ids | prefix + adaptive hash, hierarchical | subsystem prefix + sequential number (`MI-D2`) |
| Blockers | typed dependency links, readiness computed | `Depends on items` and a hand-kept `Blocked By` (`MI-D4`) |
| Ready work | `bd ready`, `bd blocked`, `--json` | a `grep` over `Summary:` lines (documented in CLAUDE.md) |
| Storage | Dolt database, JSONL export | Markdown in the repository, reviewed in diffs |
| Human approval | `human` gate | approved status tags and the approval guard (`CX`) |
| Overview | `bd graph` (text, dot, html, mermaid), `bd list` | `STATUS.md`, the HTML overview, JSON (`OV`) |
| Repairs | `bd doctor --fix` | `check` reports; nothing is fixed for you |
| Old work | compaction, gc, prune | `history/` folders, registered but not counted (`MI-D1`) |

The difference that matters most: Beads tracks *work*; dq-design tracks *design and the work that follows from it*.
Beads has no notion of a decision, its approval, or code citing it, so most of dq-design has no counterpart. The
overlap is the implementation-item half, and there Beads is further along at serving agents.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A `ready` command instead of a grep.** Agents in dq-design projects find work with the `grep` lines in CLAUDE.md.
   A `dq-design ready` (and `blocked`), with `--json` and filters by subsystem or layer, would give the same answer in
   one call, without each project copying the regexes, and could include questions and research that are open, not
   just items. It fits the plain-text model: it only reads what `build` already parses. Reading live statuses, it
   would also list an item as ready while its `Blocked By` still names finished work, the short window before `check`
   runs.
2. **`doctor --fix` for mechanical findings.** In Beads readiness follows from the links; in dq-design `Blocked By` is
   kept by hand. A stale entry cannot reach a commit (`blocked-by-finished` fails `check --strict`), but clearing it is
   still a manual edit. Some findings have exactly one right fix: a finished id in `Blocked By`, `blocked` with an empty
   list, a Coverage row out of step. A `check --fix` that rewrites only those, and never touches an approved decision,
   would save agents the multi-file ritual that CLAUDE.md describes.
3. **A session primer.** `bd prime` prints, in a few thousand tokens, what an agent needs at the start of a session.
   dq-design agents read CLAUDE.md, `docs/conventions.md`, `STATUS.md` and the subsystem files. A `dq-design prime`
   (the rules in short, the ready work, the open questions waiting on the user) could replace much of that reading. The
   Beads docs' token comparison of CLI against MCP supports staying with a CLI here too.
4. **Claiming, for parallel sessions.** `in progress` in dq-design says nothing about who. When several agent sessions
   work in one repository, two can take the same item. Beads' atomic claim with an assignee and a lease answers this;
   in dq-design the closest fit would be an optional owner (a session or branch name) on the Summary line, and a
   finding when an item is `in progress` on a branch that no longer exists. Ids raise the same problem: two branches
   can both take the next number of a subsystem. Beads uses hash ids for it; dq-design's readable sequential ids are
   worth keeping, and the duplicate-id problem already catches the clash after a merge.
5. **Provenance links: `discovered-from`, `caused-by`.** Work found while doing another item has no home in dq-design
   except free text. A non-blocking "found while" link would let the overview show where unplanned work came from, the
   way `Spawned:` does for changes.
6. **Gates and "closed is not merged".** Beads separates issue state from code state and makes the wait an item. In
   dq-design an item's `done` and its Evidence sit in the same commit as the code, so the gap is smaller, but the idea
   of a *named wait* fits deferred items: `*(deferred until XX-Dn)*` is a bead gate in all but name; a timer or a
   human gate ("waits on the user") could be worth a status word, and a list of everything waiting on the user would
   help someone who works in several sessions.
7. **Compaction of finished work.** Done items stay in `implementation.md` forever and agents read past them. Beads
   summarises and prunes old closed issues. dq-design could move done items older than a cut-off into the subsystem's
   `history/` (already registered and not counted), leaving a one-line pointer, so the files agents read stay short.
8. **`init` writes the agent instructions.** `bd init` and `bd setup` write `AGENTS.md` and hooks. dq-design's `init`
   (`TC-D3`) writes a config and a starter tree, but each project copies the working rules into its CLAUDE.md by hand.
   A generated, versioned snippet would keep projects in step with the rules of the release they pin.
9. **The charter's fences.** Beads' charter prefers metadata to new fields, a flag to a new command, a plugin to core,
    and says the boundaries are "fences, not bounce messages". dq-design has the same instinct (one dependency,
    `TR-D13`; fixed grammar, `MI-D5`); writing it down as a short scope statement would help judge changes.
10. **Tracker sync.** Beads syncs both ways with GitHub Issues, Jira, Linear and others. That is the ground of the
    deferred questions `MI-Q1` and `MI-Q2`; when they are taken up, Beads' rule that the same id is the same issue,
    and that an import is an upsert that cannot see deletions, is a lesson worth reading first.
11. **Templates for repeated work.** Formulas and molecules turn a recurring procedure (a release, an adoption
    checklist) into a dependency-ordered set of items. Low fit now: dq-design has few repeated procedures. Their
    note that agents read "numbered steps" as a sequence when nothing says so is a fair warning for dq-design's docs.

## What dq-design has taken up since

Added 2026-12-16. The "Where it overlaps" table and the list above still describe dq-design on 2026-12-06. Only the
ideas that have a change or decision are listed; ideas 2, 3, 5, 6, 7 and 9 to 11 have none (idea 2 and idea 3's
session primer are still in `design/research_ideas.md` and the `P-C20` survey).

- **Idea 1, `ready` instead of a grep: done.** `P-C19` added the read-only `dq-design ready` with two-stage readiness,
  `--blocked`, `--waiting`, `--order`, `--tracks`, `--next`, `--explain`, `--worktrees`, `--since`, `--target`, and the
  machine outputs `--ids`, `--field`, `--limit` and `--json` (`MI-D17`, `MI-D18`, `CX-D11`, `OV-D29`, `TC-D10`;
  items `MI-I8`, `OV-I21`, `TC-I6`). It was refined by `P-C25` (a combined default view with open changes, and `--ai`
  guidance: `TC-D16`, `OV-D30`), `P-C27` (bounded output with `--all` and `--limit`: `OV-D32` to `OV-D34`) and `P-C58`
  (omitting the subcommand runs `ready`: `TC-D59`). `ready --next --ai` is the command agents are told to run
  (`TC-D78`), and `show <id>` reads one item (`P-C73`: `TC-D77`).
- **Idea 4, claiming: partly done, and a claim recorded as a change.**
  - *Done:* `ready --worktrees` marks an item `in progress` on a sibling local worktree, so a session sees that
    another session has it (`MI-D18`, `MI-I8`). It reads local worktrees only, and it reports, never takes.
  - *Rejected for the files:* `P-C19` ("What does not fit") rejected an assignee, claim or lease field in the item
    files, since a field is visible to others only after a merge.
  - *Recorded, not implemented:* `P-C80` (open) takes the atomic part of Beads' claim through a git ref instead:
    `claim <id>` pushes `refs/<namespace>/<id>`, the remote refuses a second claim, `release <id>` deletes it, and
    `ready` marks a held item and `--next` skips it (`TC-D84`; items `TC-I69` to `TC-I71`). The age of a claim is the
    lease, and a holder who claims again renews it; there is no heartbeat or `reclaim`, and `release --force` takes a
    stale one. A `[claims]` table holds a switch (`enabled`, default on), the remote, the namespace (default
    `dq-design/claims`) and the stale age (default 2 days). The `implement` guides tell an agent to claim a change,
    research topic or implementation item before starting and to release it when done. The ids problem named in the
    idea is unchanged: ids stay sequential and the renumbering after a merge is `TC-I39`.
- **Idea 8, `init` writes the agent instructions: done, and more.** `init` writes the `dq-design` section of the
  agent instruction file, as one real file and links to it: `AGENTS.md`, `CLAUDE.md` and `GEMINI.md` (`P-C35`:
  `TC-D27`, `TC-D28`), and skips what the project already has (`P-C37`: `TC-D33`). It also writes a plain git
  pre-commit hook that runs `check --strict` with `init --hooks` (`P-C34`: `TC-D29`), and the agent hooks of Claude
  Code, OpenCode and Antigravity with `init --agent-hooks` (`P-C51`: `TC-D54`, `TC-D55`). Those hooks start and cancel
  the delayed notification to the user, not a session primer as `bd setup` does. `init` stores its answers in an
  `[init]` table and asks only the questions with no answer (`P-C38`: `TC-D32`).

## What does not fit

- **A database as the source of truth.** dq-design's design lives in Markdown that people read and review in diffs;
  Beads gave up JSONL-in-git for Dolt to get merges and concurrency. dq-design does not need that, and a database would
  cost readability and add a dependency.
- **Hash ids.** They solve concurrent creation at the cost of ids people can say and remember; see 4.
- **Priorities and types for items.** dq-design orders work by dependency and by the design; a `P0` to `P4` field
  would duplicate what changes and decisions already say. Worth revisiting only with tracker sync.
- **Usage metrics on by default.** dq-design makes no network calls; it should stay that way.

## Not verified

- The full issue field, status and type lists; the per-command reference pages were not read.
- The pages disagree in places (the link type names in the README and the dependency page; the default id length).
- That Beads is Steve Yegge's comes from the repository path, not from a page that says so.

## Sources

- https://github.com/steveyegge/beads (README, `AGENTS.md`, `LICENSE`)
- `docs/core-concepts/`: `dependencies.md`, `sync-concepts.md`, `hash-ids.md`, `adaptive-ids.md`, `metadata.md`
- `docs/architecture/dolt.md`, `docs/reference/faq.md`, `docs/cli-reference/index.md`
- `docs/workflows/`: `molecules.md`, `formulas.md`, `gates.md`; `docs/multi-agent/coordination.md`
- `engdocs/PROJECT_CHARTER.md`
