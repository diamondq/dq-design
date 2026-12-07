# MI-R15 What dq-design can learn from Trackboi

Findings for `XX-Rn`, gathered on 2026-12-07 from the trackboi repository's README, docs, source, its own
`.trackboi` store and its release metadata, plus the author's DEV post (sources at the end). Nothing here is decided:
each idea is only a candidate, and none has become a change. It is an `MI-` item because the overlap is
implementation items — a board of cards with ids, columns, owners, subtasks and comments, which is the half of
dq-design that `MI-` covers; trackboi's track decisions are a second, smaller overlap, and its checks are almost absent.

## What Trackboi is

trackboi (command `trackboi`, repository `bumpcore/trackboi`) is a "zero bullshit. 100% local kanban for you and your
agents": a desktop kanban app built with Electron, Vue and Bun, with an MCP server over the same core, that keeps
boards, cards, tracks and handoff notes in git-friendly files inside the repository. It was written by Abdulkadir
Cemiloglu, whose DEV post says he first kept tracking instructions in `AGENTS.md` and "it was hard to actually see what
was going on at any given time". C18 describes it as "one file per task in the repo"; in the code a card is a directory
under `.trackboi/cards/` holding an `index.md` (frontmatter plus a Markdown body) and, optionally, a `comments/`
folder with one file per comment.

- **What it is, licence, maturity, cost.** MIT (`LICENSE`, "Copyright (c) 2026 BumpCore"). TypeScript for the core,
  CLI and MCP server; Vue for the UI; Electron and electron-builder for the desktop packages. Created 2026-04-16, a
  1.9 MB repository with 2 stars and 0 forks when read; six releases, v0.1.0 to v0.3.1, all published on 2026-05-05
  and 2026-05-06; last push 2026-05-08; no open issues, one open pull request (a board filtering and table search
  feature). Pre-1.0,
  and the release notes say the builds are unsigned. Nothing it does needs a network, a database or a SaaS: storage
  is the repo, app settings are `~/.trackboi/config.json`. Adopting it would cost a desktop application per OS plus a
  Node/Bun runtime for the CLI and an MCP server process per session; borrowing a shape below can cost neither, and
  adds no dependency (`TR-D13`). It uses its own `.trackboi` store for its backlog, so its cards are readable evidence
  of the workflow.

- **What it models.** Five nested things: *workspace* (a registered repo), *worktree* (a discovered checkout with its
  own store), *project* (per-worktree identity and settings), *board* (per project, with columns and custom fields) and
  *card* (a task on a board). A *track* is project-wide: a work container for an ongoing stream, with a one-line
  summary (the body of `index.md`), a longer `brief.md`, a `decisions.md`, a `references.md` and free-form Markdown
  files under `files/`. A card has an `id`, `boardId`, `title`, a Markdown `description`, `parentId` (a subtask, with
  no blocking and no status cascade), an optional `trackId`, `column`, `rank`, `labels`, a free-text `assignee`, board
  `fieldValues`, comments, and `createdAt`/`updatedAt`/`createdBy`/`updatedBy`. Status is the column a card sits in:
  there is no separate status field and no fixed vocabulary (the code's default board is `todo`/`doing`/`done`, the
  repo's own board is `backlog`/`todo`/`doing`/`done`, the skill's example names include `review`). There are no
  dependencies, no blockers, no priorities, no due dates and no readiness; `parentId` groups without gating. Ids are
  a readable slug plus a random 7-character base36 suffix (`card-validate-card-column-ids-before-mutations-02ymaeu`),
  generated without a counter so two writers cannot collide; agents, comments and people use `prefix_<ULID>`. Decisions
  live in `decisions.md` as `## [proposed|accepted|rejected] Title` headings, with no stored id: the parser derives one
  from the position and the slug, and an unknown status reads as `accepted`. References are lines of
  `- [kind] label: value` with `kind` one of card, path, branch, worktree or url. There is no approval and no
  immutability: any card, track or decision can be edited, reopened or deleted at any time, and `accepted` is only a
  word. The truth is the `.trackboi` tree in that worktree (or a legacy `.etc/.trackboi` or `.etc/trackboi`); each
  worktree resolves its own store and the app switches context rather than merging sibling worktrees. `scope` still
  exists in the model and in the files, but the MCP surface hides it and the runtime forces
  `{kind: "project", ref: "global"}`; the repo has a backlog card to remove it entirely.

- **How an agent uses it.** *Install*: `trackboi install --all` writes `.mcp.json`, a skill under
  `.agents/skills/trackboi/` and a `<trackboi>...</trackboi>` block in `AGENTS.md`, reports what it installed (`+`) and
  skipped (`= already configured`), and replaces only its own delimited block; `--force` is needed only to replace an
  unparsable config. *Orient*: `orient_agent` returns, in one call, the guide, the MCP session's context, projects,
  worktrees, board shape, columns, custom fields, tracks, the active board's cards, registered agents and state-dependent
  `nextSteps` (no agent set, or what to call next). *Find*: `list_cards` filters by board, column, track, assignee,
  label, text or parent; nothing computes readiness, and there is no ordering beyond `rank` within a column. *Claim*:
  nothing — `assignee` is free text, the last write wins, and `updatedBy` records who wrote last. Mutations require a
  registered agent id, so the claim is an attribution rather than a lock. *Record*: `add_card_comment` (a Markdown file
  per comment under the card), `add_track_decision`, `add_track_reference`, `write_track_file`. *Finish*: `move_card`
  to a done column, then a final comment; the skill prescribes what it should say ("what changed, what was verified,
  and residual risk"). *Context cost*: one MCP call per action, but the client loads 57 tool schemas, and
  `orient_agent` returns every track and every card on the active board, so its payload grows with the project. No page
  gives a token figure.

- **What it checks, and how.** There is no validator over the store. Reads are deliberately lenient: a missing field
  gets a default, an unknown decision status becomes `accepted`, and a half-readable card still loads; a write then
  emits only the known frontmatter keys, so unknown keys are dropped. The only enforcement is at mutation time, in the
  core actions and MCP handlers: unknown card, track, person or decision id; empty titles; track file names must stay
  inside `files/` and end in `.md`; a board with cards, and the last column, cannot be deleted; every mutating tool
  refuses without an agent id. `columnSchema` is `z.string().min(1)`, so `create_card` and `move_card` accept any
  column value: a card moved into a stray lane disappears from the board UI, and a backlog card documents that bug and
  asks for validation against the board's column ids. Nothing checks a `trackId` or `parentId` that points at nothing,
  duplicate ids (the random suffix makes them unlikely), gaps (there are no counters), code and tests citing a card, or
  the immutability of an accepted decision. CI (`bun run check`, `bun test`, UI tests) guards the product's own source,
  not the stored cards.

## Where it overlaps dq-design

| Concern | Trackboi | dq-design |
|---|---|---|
| Unit of work | a card on a board, one directory with `index.md` and comments | an implementation item, a heading in `implementation.md` (`MI-D1`, `MI-D4`) |
| Why the work exists | a track holds intent, a brief and decisions; a card may link to one | decisions, questions and changes (`MI-D6`) |
| Ids | readable slug plus a random suffix, generated without counters | subsystem prefix and number, never renumbered or reused (`MI-D2`) |
| Statuses | the column the card is in; the board defines the words | `todo`, `blocked`, `in progress`, `done`, `dropped` (`MI-D4`) |
| Dependencies and blockers | none; `parentId` groups subtasks without gating | `Depends on items` (permanent) and `Blocked By` (current), both written by hand (`MI-D4`) |
| Ready work | `list_cards` filters; no readiness, no ordering beyond `rank` | a `grep` over `Summary:` lines, documented in CLAUDE.md |
| Parallel sessions | one store per worktree, switched rather than merged; attribution by agent id; no claim | nothing beyond the status word; a duplicate id is only caught after a merge (`MI-D2`) |
| Where truth lives | `.trackboi` in the worktree, plus `~/.trackboi/config.json` | Markdown in the repository, reviewed in diffs |
| Decisions | track decisions, `proposed`/`accepted`/`rejected`, no ids | decisions with ids, status tags and supersession (`MI-D2`, `MI-D3`) |
| Human approval | absent; an accepted decision can be edited or deleted | approved status tags and the approval guard (`CX-D3`) |
| Checks | guards at mutation time only; no validator, no link checks | `check --strict` over links, ids, approval and output (`CX`, `CS`, `OV`) |
| Code and tests citing an id | none | decisions cited in code and tests (`CS-D8`) |
| Overview | desktop board and command centre; nothing generated, no export | `STATUS.md`, the HTML page and JSON (`OV-D1`) |
| Old work | delete; an archive is a backlog card, not a feature | `history/` folders, registered but not counted (`MI-D1`) |
| Handoff notes | append-only comments, one file each, with author and time | none; `Evidence:` is a report, not a log (`CS-D5`) |
| Agent setup | `install` writes `.mcp.json`, a skill and a managed `AGENTS.md` block | `init` writes a config and a starter tree only (`TC-D3`) |

There is no traceability row: trackboi has no notion of code or tests citing a card, so the dq-design side (`CS-D8`)
has no counterpart. The difference that matters most is the usual one: trackboi tracks *work and the context around
it*; dq-design tracks *design and the work that follows from it*. Trackboi is the first tracker read with a real
decision object, which is why the comparison reaches past implementation items at all — and that object has no ids, no
approval and no guard.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **`init` writes a delimited, replaceable agent-rules block.** This is trackboi's most finished idea. `trackboi
   install` adds a `<trackboi>...</trackboi>` block to `AGENTS.md` (and a skill file and `.mcp.json`), rewrites only
   its own block so the surrounding project instructions survive, recognises a previous unwrapped copy and wraps it,
   prints each file as installed or already configured, and refuses to touch a file it cannot parse without `--force`.
   dq-design's `init` (`TC-D3`) writes a config and a starter tree, and each project then copies the working rules into
   its CLAUDE.md by hand, at whatever version it copied. A generated block would carry the rules of the release the
   project pins, and a second `init` would update them without a diff fight. The mechanism is `init` and the snippet it
   writes; `TC-D3` is the existing id. It would need a decision on the block's markers and on whether a skill file is
   written too, and it is the one idea here that changes no stored format.

2. **An explicit agent identity stamped on every write.** A trackboi card records `createdBy` and `updatedBy` with a
   registered agent id that is not the git author — `register_agent` mints it, `set_active_agent` selects it, mutating
   tools refuse without one, and each MCP session keeps its own active project, worktree and board in the settings. In
   dq-design an item's `in progress` says nothing about which session holds it, and a design edit's only author is the
   shared git identity; two sessions in two worktrees are indistinguishable after a merge. The mechanism is a field on
   the item or the change: the field list is fixed by `MI-D5`, so this is a decision, and the `Summary` line it would
   sit near is `MI-D4`. New field. It is deliberately weaker than Beads' claim and lease (`MI-R1`): it records who,
   without preventing anyone, which is the part that fits a repository where git already decides the merge.

3. **A `rejected` status for a decision that was considered and refused.** trackboi's track decisions have three states,
   `proposed`, `accepted` and `rejected`, and the last one is first-class: the record shows that a choice was weighed
   and turned down. dq-design has proposed, approved, deferred and superseded (`MI-D3`, `MC-D3`), so a refusal can only
   be written as prose inside an approved decision, where nothing can count it, list it or stop it being re-raised. A
   rejected role would need a word map entry (`MC-D3`), a place in the overview (`OV-D1`) and a decision on whether the
   rejected text is guarded like an approved one. The mechanism is the status tag vocabulary; `MI-D3` and `MC-D3` are
   the existing ids. It is a candidate for a question, not a decision.

4. **Append-only handoff notes on a change.** Every trackboi card comment is its own Markdown file with an author and a
   time, appended and never edited in place, and the skill tells an agent to put what changed, what was verified and
   the residual risk in the last one. dq-design's change has an `Intention:` and an `Outcome:` and nothing in between:
   while several sessions work a change, the only shared log is git. A handoff section, one entry per session with a
   date and an author, would give that middle. The mechanism is the change file's sections (`MI-D6`, one file per change
   in `MI-D15`); a new section is a decision because the file shape is fixed. It leans on idea 2 to be worth anything:
   without an agent identity an entry's author is the shared git identity again.

5. **Name the checkout the tool read.** trackboi discovers every git worktree, gives each its own store and its own
   active context, and `orient_agent` reports the agent's project, worktree and board beside the desktop's, so a
   mismatch is visible. dq-design reads whichever tree it is run in and reports nothing about it; an agent in a
   worktree can mistake one branch's design for the project's. `STATUS.md` is forbidden from holding anything from git
   (`OV-D18`), but the HTML page and a command's output are not, and the approval guard already reads git (`CX-D3`).
   The mechanism is the JSON key set (`OV-D2`) and a line on the page (`OV-D1`), or a new command; new. The idea is
   only to *say* which worktree and branch were read, never to merge sibling trees.

## What does not fit

- **Kanban columns as the status model.** dq-design's statuses are roles with meanings the checker uses (`blocked`
   requires an entry, `done` requires evidence); a board's columns are display order and would let a project rename
   `done` into a lane nothing checks. The project's words are already free through `MC-D3`; the roles are not.
- **An MCP server as the interface.** trackboi has no work CLI at all (`trackboi install` and `trackboi mcp` are the
   only commands), so every agent action is one of 57 tool schemas loaded into the client, and the skill must tell
   agents never to edit the files. dq-design's interface is a CLI over files, and a server would be a second surface to
   keep in step, a process per session, and a dependency beyond `TR-D13`; the checker writes nothing (`TC-D2`), so
   most of those tools would have no work to do, and `CX-D7` keeps the checker off the network.
- **One directory per card, frontmatter plus body.** It produces a readable git diff per card, and hundreds of small
   files for a project; dq-design's items are headings in one reviewable file and the shape is fixed (`MI-D5`).
- **Custom fields per board.** Five types, values stored per card, the schema in the board file. dq-design's fields are
   fixed (`MI-D5`) on purpose: a per-project schema would put the grammar into every config and every check.
- **One store per worktree, switched and never merged.** It stops two branches colliding on a card id, at the price of
   hiding the other branch entirely. dq-design's design is one tree that merges, and that is what makes a decision
   written on a branch reviewable on another (`CX-D3` compares with git). The useful part is idea 5, not the store.
- **Lenient reads that default a missing field.** A missing `column` becomes `todo`, a missing decision status becomes
   `accepted`. For a design checker that is the opposite of the job: an untagged status, a missing `Summary` or a
   malformed heading is a finding (`MI-D3`, `MI-D4`), not something to paper over (`MI-D12` lists what was skipped).
- **Random hash suffixes for published ids.** The readable part of trackboi's id is the title slug, which makes sense
   for a folder browsed in a diff; the random part solves concurrent creation, which dq-design's sequential ids (`MI-D2`)
   answer with a duplicate-id finding after the merge. A slug per item would also mean renaming files whenever a title
   changes.
- **Typed references with a kind.** trackboi's `- [kind] label: value` lines are a good shape for an untyped link, but
   dq-design's links are already typed by the field they sit in (`Spawned:`, `Blocked By`, `Depends on items`), and its
   checker resolves ids while trackboi validates nothing. There is no gap to fill.
- **The board, the rank strings and the command centre.** Fractional ranks and drag-and-drop order are for a UI that
   reorders cards; dq-design's order is document order and its page works without scripts.
- **Archive, search and table views.** A backlog card asks for archiving and another for table search (the open pull
   request); neither ships, so there is nothing to copy. `MI-D1`'s `history/` folders remain the better answer for a
   design.

## Not verified

- **C18's "one file per task".** A card is one directory with one file today (`index.md`, plus comment files when
  there are any); the description is close enough that this is the project meant, but it is not literally one file.
- **The date of the DEV post.** The page shows "Posted on May 10" with no year; the repository timeline (created
  April 2026, released May 2026) makes 2026 the only plausible reading, and it was used.
- **The tool count.** 57 is a count of `registerTool` calls in the four registration files as read (20 project, 14
  board, 8 card, 15 track); `helpers.ts` registers none, and no other registration path was found, but a plugins or
  build step was not searched for.
- **Token cost.** No page gives a figure, and there is no measurement of an `orient_agent` payload; the statement that
  it grows with the project's tracks and cards is read from the code, not observed.
- **The history of the worktree merge.** `runtimeAggregation.ts` says sibling worktrees are no longer merged into one
  snapshot, and `ProductSnapshot` still carries `conflicted` and `variants` fields that the current code fills with a
  single variant and `false`. How a merge was once displayed is unknown; the current reading (switch, do not merge) is
  from the code and `src/README.md`.
- **Sources that disagree.** `docs/product-shape.md` describes branch-scoped cards and per-branch memory and
  decisions, and `docs/implementation-plan.md` says "keep JSON for now, revisit markdown/frontmatter"; both carry a
  historical note, and the code and release 0.2.2 notes were used instead (cards and tracks are Markdown, `scope` is
  hidden from the API but still written). The skill prose and `Card` type list `scope` as if current; the runtime is
  the tie-breaker.
- **What a hand-edited store does.** `decisions.md` ids are derived from heading order and slug, so reordering or
  inserting a decision gives it a new id, and an unknown status silently reads as `accepted`; the practical effect on
  an agent's `update_track_decision` was not tested, only read.
- **Open counts.** GitHub reports one open issue, which is the open pull request; issue count alone is zero. Fork and
  star counts were read on 2026-12-07 and will drift.
- **Whether the desktop app's watcher and an agent's MCP session can disagree.** Each writes through the same core
  actions, but the caches (snapshot and worktree) are invalidated per path and no page describes a concurrent edit from
  both sides.

## Sources

- https://github.com/bumpcore/trackboi (README, `LICENSE`, `AGENTS.md`, `.mcp.json`)
- `docs/usage-guide.md`, `docs/product-shape.md`, `docs/implementation-plan.md`
- `src/README.md`; `src/core/`: `types.ts`, `id.ts`, `storage.ts`, `cards.ts`, `tracks.ts`, `frontmatter.ts`,
  `runtime.ts`; `src/core/services/`: `runtimeAggregation.ts`, `runtimeWorktrees.ts`
- `src/cli/`: `main.ts`, `install.ts`, `mcp.ts`; `src/cli/mcp/`: `projectTools.ts`, `cardTools.ts`, `trackTools.ts`,
  `helpers.ts`
- `.agents/skills/trackboi/SKILL.md`; `.trackboi/project.json`; `.trackboi/boards/default.json`; sample cards in
  `.trackboi/cards/` (including `card-validate-card-column-ids-before-mutations-02ymaeu`,
  `card-remove-type-prefixes-from-generated-ids-1yz32nh`, `card-improve-agent-orientation-and-worktree-detection-0h8vtrh`,
  and the comments under `card-example-mcp-card-movement-test-0qr3d50`)
- `.github/workflows/ci.yml`
- https://api.github.com/repos/bumpcore/trackboi (stars, forks, dates, licence, default branch)
- https://api.github.com/repos/bumpcore/trackboi/releases (v0.1.0 to v0.3.1, release notes)
- https://dev.to/megasteve/trackboi-made-a-markdown-powered-kanban-for-ai-agents-38o

All pages read on 2026-12-07.
