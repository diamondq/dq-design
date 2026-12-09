# P-C19 A ready-work query over the design

Summary: P-C19 Status: done Scope: project Desc: One read-only query answers what can be started now, what is blocked and why, and what waits on the user, from the model build already parses.

- *Created:* 2026-12-07
- *Spawned:* `MI-Q3`, `MI-Q4`, `MI-D17`, `MI-D18`, `MI-I8`, `CX-Q1`, `CX-D11`, `OV-Q1`, `OV-D29`, `OV-I21`, `TC-Q1`, `TC-Q2`, `TC-D10`, `TC-I6`
- *Outcome:* Implemented the read-only `dq-design ready` subcommand covering two-stage readiness (`ready to refine` vs `ready to start`), fail-closed blocked reasons (`--blocked`), waiting-on-a-person queue (`--waiting`), dependency waves (`--order`), subsystem tracks (`--tracks`), top item (`--next`), full derivation (`--explain`), sibling worktree markers (`--worktrees`), git delta (`--since`), filters and change progress (`--target`), and machine outputs (`--ids`, `--field`, `--limit`, versioned `--json`), with no new finding kind (`MI-D17`, `MI-D18`, `MI-I8`, `CX-D11`, `OV-D29`, `OV-I21`, `TC-D10`, `TC-I6`).

Raised by the user on 2026-12-07. The starting point is `bd ready` as recorded in `MI-R1` (idea 1), but the user asked for
the union of what every tool researched under `P-C18` offers for the same job: finding the work an agent can start, the
work that is blocked and why, and the work that waits on a person. This change is the umbrella; it decides nothing by
itself.

## The gap

`docs/conventions.md` tells an agent to find work with three `grep` recipes copied into each project's `CLAUDE.md`:

- ready: `grep -rnE "^Summary: .* Status: (todo|in progress) Blocked By: Desc: " design/`
- blocked: `grep -rn "^Summary: .* Status: blocked" design/`
- waiting on something: `grep -rn "Blocked By:.*\bCS-Q1\b" design/`

They are exact and cheap, and they are also the whole of dq-design's answer. They cannot resolve a blocker id to its
state or title, say why an item is not ready, order the work, filter by layer or subsystem, include questions and
research, or report what has changed since the last session. Every project copies them by hand, so they drift from the
release it pins (`TC-D3`). The `build` model already parses every status, `Blocked By` entry, `Depends on items` link,
`Covers:` line and change `Spawned:` id the query needs (`OV-D1`), and the JSON rendering already carries every item
(`OV-D2`). A query is therefore a read over existing data: it writes nothing (`TC-D2`) and needs no new field (`MI-D5`).

## What the research offers

All 40 items of `P-C18` were reviewed for this change. Fifteen have a ready, next or ordered-work feature; the rest
either filter a listing without computing readiness, or have no work to query at all. The union below is grouped by
feature, with the items that contribute to it.

| Union feature | Research items | What the best of them does |
|---|---|---|
| A ready, next or ordered work list | `MI-R1`, `MI-R2`, `MI-R3`, `MI-R4`, `MI-R5`, `MI-R8`, `MI-R10`, `MI-R11`, `MI-R12`, `MI-R13`, `MI-R14`, `MI-R18`, `MI-R19`, `MI-R21`, `MI-R22` | `bd ready`/`bd blocked`, `tm next`, `task list --ready`, `tk ready`, `whats-next`, `bodega ready`, `task list --unblocked`; a computed ready set, never a stored word |
| The reason it is not ready | `MI-R3`, `MI-R4`, `MI-R8`, `MI-R10`, `MI-R12`, `CX-R1` | Backlog.md's `readiness` object, `issues blocked <id>` with `← OPEN`, `tk blocked` with unresolved ids, `--explain` |
| Two stages: refine, then start | `MI-R19`, `MI-R21`, `CX-R2` | BMAD's `ready_to_refine` and `ready_to_start`, GSD's decision-coverage gate, an item in progress that cites a proposed decision |
| Order, waves and a score | `MI-R2`, `MI-R4`, `MI-R11`, `MI-R18`, `MI-R21`, `MI-R22` | `tm clusters` levels, `dep topo`, Kiro's waves, Traycer's batches, Taskmd's scored `next` with `--explain` |
| Filters and counts | `MI-R1`, `MI-R4`, `MI-R5`, `MI-R7`, `MI-R10`, `MI-R12`, `MI-R13`, `MI-R14`, `CX-R5`, `OV-R1`, `OV-R2`, `CS-R6` | filters by subsystem, kind, status and scope; adrscope's count beside each facet value |
| One line, JSON, field and limit | `MI-R2`, `MI-R7`, `MI-R8`, `MI-R10`, `MI-R11`, `MI-R12`, `MI-R13`, `MI-R16`, `CX-R4`, `OV-R1` | `issues next` as one line, `--format json`/`ids`, `--field`, `--limit`, `--raw`, `list --json` |
| What waits on the user | `MI-R1`, `MI-R19`, `MI-R21`, `CX-R1`, `CX-R2` | Beads' `human` gate, Spec Workflow MCP's approval queue, GSD's `next_action`, BMAD's refinement gate |
| Which checkout, divergence, staleness | `MI-R4`, `MI-R7`, `MI-R11`, `MI-R14`, `MI-R15`, `MI-R21`, `MI-R23` | a merged worktree view, a divergence marker, a stale `in progress` report, `export --since` |
| Progress of a change's spawned work | `MI-R16`, `MI-R7` | OpenSpec's `2/5 tasks`, tisket's `0/2 done` |
| The reverse list: what an id unblocks | `MI-R3`, `MI-R8`, `MI-R10`, `MI-R11`, `MI-R12`, `CX-R6`, `CS-R2`, `CS-R4` | dependents beside dependencies, `dep list --reverse`, a detail view, an impact analysis |

The negative evidence matters as much. `MI-R6`, `MI-R9`, `MI-R17`, `MI-R20`, `CX-R3`, `CS-R1`, `CS-R3`, `CS-R5`,
`CS-R7`, `OV-R3` and `OV-R4` have no readiness feature: several are record tools whose unit is not work, and two make
the point directly — AI Track Down defines `open` as "ready to begin, all prerequisites met" but lets a person set it,
and ReqView filters a table on a hand-set `Ready`. A word a person sets is not readiness. `MI-R7`, `MI-R15` and
`MI-R16` filter or derive progress but do not compute a ready set, and `MI-R9` shows the cost of a listing with no
`--json`: an agent has to parse a coloured table.

## The union

### 1. Readiness is computed from the live tree, never stored

An item is ready when its status is `todo` or `in progress` (the rule in `docs/conventions.md`) and every `Blocked By`
entry is finished. Finished means:

- an item is `done` or `dropped`;
- a question is `settled by`, `folded into` or `dropped`;
- a research topic is `done`;
- a decision is `approved` or `superseded by`;
- a bare subsystem prefix is not finished until an item of that subsystem exists and provides it.

An entry naming an unknown id blocks, and is reported; this is Backlog.md's fail-closed rule (`MI-R3`, idea 4). Bodega
instead ignores a missing dependency when it computes readiness (`MI-R13`), and that is the reading the query must not
take. An entry naming something already finished does not block; the item is ready, and the entry is reported as stale
so it is cleared. `check` remains the authority: `blocked-by-finished` and `blocked-by-unknown` still fail `--strict`
until the line is fixed, and the query does not hide that. The one semantic choice to confirm is whether a finished
entry should instead keep the item out of the ready list until it is cleared; see the questions at the end.

`Depends on items` is not read for readiness. It is the permanent record of what an item is built on (`MI-D4`), and
`depends-unfinished` already ties an unfinished dependency to `Blocked By`. It is read for the order, below.

### 2. Ready and blocked are two sides of one answer

The query has a ready list and a blocked list, as Beads (`MI-R1`), beans (`MI-R5`), git-issues (`MI-R8`), ticket
(`MI-R10`), git-aint (`MI-R12`), bodega (`MI-R13`) and aiboard (`MI-R14`) all do. The blocked list is the complement of
the ready list, not a separate report: every item that is not ready, with the entries that keep it out. A `--blocked`
flag (or a second command) prints it; the ready list is the default.

### 3. Every verdict carries its reason

A ready line says why it is ready (wave, score, what it unblocks). A blocked line says which entries block it, what
kind each is (item, question, research, decision, bare subsystem) and what its live state is, as `issues blocked <id>`
does with `← OPEN` (`MI-R8`, idea 7), `tk blocked` does with unresolved ids (`MI-R10`), and Backlog.md's `readiness`
object does with the blocking dependencies (`MI-R3`, idea 4). An unknown id and a bare prefix are named as such, not
silently counted as satisfied. `--explain` prints the full derivation: the status, every entry with its state, the
score components and the wave. This is the part a grep cannot do, and the part a person needs when an item sits
`blocked` for a week.

### 4. Two stages: ready to refine before ready to start

BMAD's `tickets.py next` separates `ready_to_refine` from `ready_to_start` (`MI-R19`, idea 3), and GSD blocks planning
until every decision is covered (`MI-R21`, idea 3). dq-design has one `todo`, so an item can be ready by blockers and
still have no `Reading list`, no `Covers:`, or a `Covers:` naming a proposed decision. The union:

- **ready to refine** — `todo`, no unfinished blocker, but the item's design preconditions are not met: no `Covers:`
  line, a covered decision still `*(proposed)*`, or a live decision in its subsystem with no Coverage row at all;
- **ready to start** — both the blockers and the design preconditions are met;
- **in progress** — the status word, with its age from git and any other branch that holds it;
- **blocked** — the complement, with reasons.

The preconditions are computed from fields that already exist (`Covers:`, the Coverage table, the status tags), so no
new field is needed. The exact test for refinement is part of question 3; the point is that readiness has two stages,
not one. Whether "ready to refine" is only a list in the query or also a finding (`item-unrefined`, as BMAD's research
suggests) is a question for when this is accepted; the finding is the cheaper half because the query could then read
the finding's verdict instead of duplicating the rule.

### 5. Order, not just a list

A list of ready items is not enough when several agents work at once. The union, in order of how much it earns its
place:

- **Dependency waves** from `Depends on items`: level 0 is the ready items, level 1 is what becomes ready when level 0
  finishes, and so on. Kiro runs a wave concurrently (`MI-R18`, idea 2), Task Master's `clusters` prints the levels
  (`MI-R2`, idea 2), grite's `dep topo` prints the order (`MI-R11`, idea 4), and Traycer batches unblocked tickets
  (`MI-R22`). dq-design already derives a build order for subsystems (`OV-D1`); this is the same idea one level down.
- **A score within a wave**: how many items the item transitively unblocks, and whether it sits on the longest blocking
  chain. Taskmd's `next` scores exactly these and prints the components with `--explain` (`MI-R4`, idea 3); dq-design
  already has the graph and the blocker rankings (`OV-D13`). No priority or effort field is needed — those were rejected
  by Beads, Task Master, beans, git-issue, ticket, git-aint, bodega, aiboard and Trackboi, and would duplicate what the
  design already says.
- **`--root <id>`**: narrow the list to the upstream dependencies and subtree of one item, change or decision, so the
  question "given this change, what is next toward it?" has an answer (Taskmd, `MI-R4`, idea 3).
- **`--next`**: one item, the highest-ranked ready one, as `tm next` (`MI-R2`) and `issues next` (`MI-R8`, idea 5) do.
  A session that only needs the next thing spends one line of context.
- **Grouping by subsystem**: two agents editing the same subsystem's `design.md` or `implementation.md` collide; two
  different subsystems do not. Taskmd's `tracks` assigns ready work to tracks by declared scope (`MI-R4`, idea 6); in
  dq-design the subsystem is already in the id, so a `--tracks` view can group the ready list by subsystem without a
  new field.

### 6. Filters and counts

Every tool with a ready query also filters it: Beads by priority, label, type and assignee (`MI-R1`); beans by status,
exclusion, type, priority, tag, parent and blocking (`MI-R5`, idea 5); bodega by its fields (`MI-R13`); aiboard by
status, sprint and assignee (`MI-R14`); git-aint by status, priority, tag, assignee, parent and dependency state
(`MI-R12`); Taskmd by root, quick wins and critical path (`MI-R4`); adrs by status and date (`CX-R5`, idea 5);
Log4brains by kind and status (`OV-R1`, idea 3); adrscope shows a count beside each facet value (`OV-R2`, idea 2).

For dq-design the useful axes are the ones the tree already has: layer, subsystem, kind, status, change scope, and a
root id. Priority, assignee, label and due date are not dq-design fields and are not added. The default output also
prints a count line (`ready: 12 — MI 4, CX 3, CS 2, OV 3`), because a reader wants the size of the answer before the
answer, and adrscope's facet counts show how cheap that is from data the model already holds.

### 7. One line, one answer, and machine output

- Default: one line per item — id, status, title, and the reason's short form (`wave 1, unblocks 3`). git-issues'
  `issues next` and git-aint's digest both make the one-line form the default (`MI-R8`, idea 5; `MI-R12`, idea 1).
- `--ids`: one id per line, for `xargs`-style use (git-issues' `--format ids`).
- `--json`: the model's existing key set (`OV-D2`) plus the query's derived fields (`ready`, `reason`, `wave`, `score`,
  `unblocks`), with the `format` version bumped if the shape changes. Beads, Task Master, beans, tisket, grite,
  git-aint, bodega, OpenSpec, adrlint and Log4brains all offer a JSON or raw form; the ones without it are the ones an
  agent cannot use (git issue, `MI-R9`).
- `--field <name>`: one value, for scripts (tisket's `--field`, `MI-R7`, idea 1).
- `--limit <n>`: git-aint's `--limit` and ticket's `tk closed --limit` show that a cap is part of the interface, not an
  afterthought (`MI-R12`; `MI-R10`, idea 3).
- **Version in output**: `ready` also includes the installed `dq-design` version in its output (for example in the
  header/count line and in `--json`), matching `TC-D9` (`P-C24`) so a shadowed install is immediately obvious.

No MCP server: Beads and Task Master give token figures for a CLI call against the MCP schema, the other readings
reach the same conclusion, and dq-design's one-runtime-dependency rule (`TR-D13`) and no-network rule (`CX-D7`) point
the same way. See "What does not fit".

### 8. What waits on the user

A ready list is only half of "what can I do next": some work cannot start until a person decides something. Beads makes
that a gate (`MI-R1`, idea 6); Spec Workflow MCP keeps a queue of pending approvals and refuses to delete one
(`CX-R1`, idea 3); GSD shows `next_action` and the decisions that block planning (`MI-R21`, ideas 3 and 5); BMAD's
`ready_to_refine` is a story waiting for a person to refine it (`MI-R19`, idea 3); Superpowers puts the gate at the
start of work (`CX-R2`, idea 1).

The union is a `waiting` view built from the model, with no new field:

- proposed decisions (`*(proposed)*`) that need approval;
- open questions (`*(open)*`, `*(open proposed by ...)*`) that need an answer;
- deferred decisions, questions, research and changes whose `deferred until` target has finished — the existing
  "decide it now" rule, surfaced before `check` reports it;
- items `in progress` whose `Covers:` names a proposed decision, or whose work has not changed in N days (the stale
  report of `MI-R14`, idea 2 and `MI-R23`, idea 2);
- accepted changes whose `Spawned:` work is all finished but which are not `done` yet, because `Outcome:` is a
  person's sentence (`MI-D9`).

Each line names the id and what is needed: "approve", "answer", "decide", "review". This is the list a person working
in several sessions needs, and the list an agent should read before asking for work it cannot start.

### 9. Which checkout was read, and what changed since

The model is read from one working tree, and an agent in a worktree can mistake one branch's design for the project's.
Trackboi names the project, worktree and board it read (`MI-R15`, idea 5); Taskmd merges sibling worktrees into an
effective status and never recommends an item already `in-progress` anywhere (`MI-R4`, idea 1); tisket marks a field
that differs between local and remote-tracking branches (`MI-R7`, idea 2). dq-design's design is one tree on the branch
(`MI-D1`) and the approval guard reads `HEAD` (`CX-D3`), so the query should *report*, never merge: a `--worktrees` mode
names the worktree and branch it read and marks an item that is `in progress` on another local worktree. It also gives
`--since <ref|date>` a delta of what changed, which grite's `export --since` shows is what a returning session actually
needs (`MI-R11`, idea 5); GSD's statusline makes the same point about one line of context (`MI-R21`, idea 5).

### 10. Progress of a change's spawned work

A change already names what answers it in `Spawned:` (`MI-D10`), and the model knows each id's state. OpenSpec computes
`2/5 tasks` and groups changes as Draft, Active and Completed (`MI-R16`, idea 3); tisket prints `0/2 done` for an epic's
children. A `--root <change>` (or a `--changes` view) can print the same count and the next ready id in the change, so
"what is left of P-C18?" is one call rather than a read of forty research items.

## The command surface

One new command with modes is the smallest surface, but the exact split is the first question below. The shape this
change proposes:

```
dq-design ready [--layer L] [--subsystem XX] [--kind item|research] [--status todo|in-progress]
                [--order] [--explain] [--root <id>] [--next] [--ids] [--json] [--field NAME] [--limit N]
                [--blocked] [--waiting] [--worktrees] [--since REF]
```

- `ready` is the default answer; `--blocked` prints the complement; `--waiting` prints the user queue; `--next` prints
  one item; `--order` prints the waves; `--explain` prints the derivation.
- If question 1 is answered with three commands, `blocked` and `waiting` take the same filters and flags instead of
  `--blocked` and `--waiting`; every tracker read gives the blocked list its own name.
- All of them write nothing (`TC-D2`), read only what `build` parses, and take `--root` like the rest of the tool
  (`TC-D4`).

## What it would change, and what it would spawn

- **`TC-D1`** fixes the command list; adding `ready`, `blocked` and `waiting` (or one command with modes) needs a
  decision that supersedes or extends it.
- **`MI-D4`** fixes the `Summary:` line and the readiness words; the query reads them unchanged. A decision is needed
  only if a finished blocker is to keep an item out of the ready list, or if `in progress` gains a staleness finding.
- **`MI-D3`** and **`MC-D3`** supply the question, research and decision statuses the query resolves; no new word is
  needed for the query itself.
- **`OV-D1`**, **`OV-D2`** and **`OV-D13`** supply the model, the JSON key set and the blocker rankings; `--json` must
  either reuse the key set or bump its `format`, and the wave and score data is the same data the rankings use.
- **`CX-D1`** and **`CX-D2`** are where a new `item-unrefined` or stale-`in progress` finding would go, off by default
  and in a minor release (`TR-D5`), with a `CHANGELOG.md` entry.
- **`MI-D5`** fixes the item fields; the query adds none. It reads `Covers:`, `Depends on items`, `Reading list`,
  `Evidence` and the Coverage table as they are.
- **`TC-D2`** stays true: the query writes nothing. A `--fix` for the stale entries it reports is a separate change
  (the `check --fix` candidate in `MI-R1`, `MI-R3`, `MI-R5`, `MI-R8`, `MI-R11`, `MI-R14`), not this one.

When accepted, this would spawn at least: a decision on the command surface (`TC-D1`), a decision on the readiness
semantics (`MI-D4`), an implementation item for the query and its output (`MI-`, `OV-`), an item for the two-stage
readiness finding (`CX-`), and an item for the waiting view (`CX-` or `OV-`). The exact ids are written then, not now.

## What does not fit

- **Priority, rank, effort, due date.** Order comes from dependencies, the design and what an item unblocks. Rejected
  by `MI-R1`, `MI-R2`, `MI-R5`, `MI-R9`, `MI-R10`, `MI-R12`, `MI-R13`, `MI-R14` and `MI-R15`; aiboard's `rank` and
  Trackboi's column order were rejected with them.
- **Assignee, claim, lease, lock.** Finding work and taking it are two operations. The claim is `MI-R1` idea 4,
  `MI-R4` idea 1, `MI-R11` ideas 1 and 2, `MI-R14` idea 3 and `MI-R15` idea 2; the query may *report* who holds an item
  on another branch, but it does not take it.
- **An MCP server.** A second process and a schema for reads a CLI already answers; rejected by `MI-R1`, `MI-R2`,
  `MI-R5`, `MI-R7`, `MI-R11` and `MI-R15`.
- **Checkboxes and task lists.** The item is the unit (`MI-D4`), not a plan of steps; `MI-R16`, `MI-R17` and `CX-R1`
  all use checkboxes because their unit is a feature, not a design item.
- **Hash, random or positional ids.** The query resolves ids; it does not allocate them. dq-design keeps sequential,
  never-reused ids (`MI-D2`), and `MI-R2`, `MI-R5`, `MI-R7`, `MI-R9`, `MI-R12`, `MI-R13` and `MI-R15` all confirm the
  trade.
- **A board, a web UI, a database, a branch of its own.** The design tree is the truth (`MI-D1`), and the query is a
  read over it. `MI-R1`, `MI-R3`, `MI-R5`, `MI-R11`, `MI-R12`, `MI-R13`, `MI-R14`, `MI-R15` and `CX-R1` each record the
  cost of the alternative.
- **A model in the query.** `/gsd-next` and Kiro's analysis infer from missing artifacts, and Task Master and Traycer
  use models; dq-design's checks are deterministic and offline (`CX-D7`). The query must give the same answer twice on
  the same tree.
- **A second ordering field or a template language.** A `--format` template (git-aint) and a `rank` integer (aiboard,
  Trackboi) are second grammars beside `--json` and `--ids`; dq-design's fixed fields (`MI-D5`) already say what the
  columns are.

## Questions for the user

1. **One command or three?** `ready` with `--blocked` and `--waiting`, or separate `ready`, `blocked` and `waiting`
   commands. The command list is fixed by `TC-D1`, so the answer decides the shape of the decision.
2. **Does a finished id in `Blocked By` block?** The proposal says no (the item is ready and the entry is reported as
   stale, which matches Beads, beans, ticket, git-aint and bodega), but `check --strict` still fails until it is cleared.
   The alternative is to fail closed and keep the item out of the ready list until the line is fixed.
3. **Is "ready to refine" a list, a finding, or both?** A list is a read over `Covers:` and the Coverage table; a finding
   (`item-unrefined`) is checkable by `--strict` and available to every reader, but adds a kind and a release.
4. **Does `ready` include research topics?** Beads and Task Master suggested including open questions and research; this
   change puts research in `ready` (it is work) and questions and decisions in `waiting` (they need a person). Confirm
   the split.
5. **Does `--json` reuse the overview's key set?** Reusing `OV-D2` keeps one shape for agents and avoids a `format` bump;
   a separate shape can carry `reason`, `wave` and `score` without changing the overview's contract.

## Questions to settle when accepted

None.
