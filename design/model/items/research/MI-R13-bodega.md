# MI-R13 What dq-design can learn from bodega

Findings for `XX-Rn`, gathered on 2026-12-07 from the bodega repository's README, its agent guide (`AGENTS.md`) and
its source (sources at the end). The item belongs to `MI` (Items and ids): the ideas that fit change how work is
found, claimed and written down, while bodega has no counterpart to decisions, approval or citations. Nothing here is
decided: each idea is only a candidate, and none has become a change.

## What bodega is

Bodega (command `bodega`) calls itself "Git-native issue tracking for developers and AI agents", written in Python
3.11+, MIT licence ("Copyright (c) 2026 Brett Jia"), at 0.14.0. Its README says it is inspired by beads and `ticket` and
"combines both the simplicity of a Markdown-based, file-first ticket management architecture with the flexibility of
git tracking in a dedicated branch". It is a small, single-maintainer project: the repository was created on
2026-01-28, it has 168 commits, its latest release is `v0.14.0` on 2026-08-12 (the last push is the same day), 2 stars,
0 forks and 0 open issues. No page read shows another user.

- **Cost.** A Python package (Click, PyYAML, python-frontmatter, filelock, zeromcp) or a per-platform binary from its
  releases, also on a Homebrew tap. There is no service, database or network call in the CLI, and no telemetry was
  found. Taking only the ticket model or the branch workflow would need no new dq-design runtime dependency, since
  dq-design already runs the git binary; taking the MCP server would add `zeromcp` (`TR-D13`).
- **Items and ids.** A ticket is a Markdown file with YAML frontmatter: `id`, `title`, `type` (bug, feature, task,
  epic, chore), `status` (open, in-progress, closed), `priority` 0-4, `assignee`, `tags`, `deps`, `links`, `parent`,
  `external_ref`, `created` and `updated`, with free body sections `## Description`, `## Design`,
  `## Acceptance Criteria` and `## Notes`. Ids are `{prefix}-{6 hex}` from `uuid4` (`bg-a1b2c3`), the prefix set in
  config (or derived from the project folder, optionally per subdirectory); a partial id resolves when unique and
  errors when ambiguous. There is no numbering, no hierarchy beyond `parent`, and no gap or reuse rule.
- **Dependencies and readiness.** `deps` is a list of blockers ("BLOCKER blocks ID"), direct only; `links` is a
  symmetric relation. A self-dependency and an edge that would close a cycle are refused when written, and `cycle`
  reports any cycle that exists. Readiness is computed, not stored: a ticket is blocked while any dependency is not
  closed. A dependency that does not exist is only warned about at create and is then ignored by readiness.
- **Approval and immutability.** Absent. There is no accepted record, no approval state and no guard: any ticket can
  be edited, closed and reopened, including a closed one.
- **Where the truth lives.** Markdown files under `.bodega/`, in one of three modes: the current branch (the default),
  a dedicated `bodega` branch checked out in a git worktree at `.bodega/worktree/` (`init --branch`), or a personal
  offline store at `~/.bodega/<project>/` outside git. In branch mode `sync` merges main and the ticket branch in both
  directions, and `push` syncs the branch with the remote; both auto-commit pending ticket changes and resolve
  conflicts with a configured strategy (`theirs`, `ours`, `manual`; the default lets the local side win). The
  repository's own `.bodega/config.yaml` uses `git.branch: bodega`.
- **Agents find, claim, record and finish.** Find: `bodega ready` (sorted by priority, then creation), `blocked`,
  `list` with filters, `query` as JSON. By the code, `ready` lists every non-closed ticket with no open blocker, so
  in-progress tickets appear too, although its help says "open tickets". Claim: `start <id>` sets in-progress and, if
  unset, the assignee from git `user.name`; `--assignee` overrides. It is not a compare-and-swap, and there is no
  lease, heartbeat or reclaim: two sessions can start the same ticket and the later write wins. A per-file `filelock`
  (5 s timeout) protects a write, not a claim. Record: `note` appends `- <YYYY-MM-DD HH:MM>: text` under `## Notes`,
  and `edit` changes fields or opens `$EDITOR`. Finish: `close` sets closed; `gc --age` later deletes old closed
  tickets. Per session the cost is one CLI, a table row per ticket, and a summary object per ticket from `query`;
  `show` and `query --id` return the full text, and `howto` prints a one-screen cheat sheet. An optional MCP server
  (`bodega mcp stdio`) exposes about eight tools. `AGENTS.md` tells an agent to run `bodega howto`, and the
  repository's own `CLAUDE.md` is the single line `@AGENTS.md`.
- **What it checks, and how.** Cycles: refused by `dep`, reported by `cycle`; self-dependency refused. Link
  integrity: nothing validates `deps` or `links` after they are written; a missing dependency is skipped by readiness,
  and `link`/`unlink` edit both tickets with no later symmetry check. Id uniqueness: `create` refuses an existing
  file; there is no gap, numbering or cross-branch check. Traceability from code or tests: absent. Immutability of a
  closed ticket: absent. Every check happens in the command that writes; there is no hook, CI step, validator or
  `check` command. `dep`'s help says a dependent "cannot be completed until BLOCKER is closed", but `close` never
  consults the graph, so even that is advisory.

## Where it overlaps dq-design

| Concern | bodega | dq-design |
|---|---|---|
| Unit of work | ticket, five types, free body sections | implementation item; also decisions, questions, research and changes (`MI-D2`) |
| Why the work exists | title, description, design and acceptance text; no record of a decision | the design: decisions, questions and changes (`MI-D6`) |
| Ids | config prefix + random 6 hex, partial matching; optional prefix per subdirectory | subsystem prefix + sequential number, never renumbered or reused (`MI-D2`) |
| Statuses | open, in-progress, closed; blocked is derived, not stored | todo, blocked, in progress, done, dropped in the fixed `Summary:` line (`MI-D4`) |
| Blockers | direct `deps`, readiness computed; a cycle is refused at write and reported | `Depends on items` (permanent) and hand-kept `Blocked By` (`MI-D4`), with `depends-cycle` and `blocked-by-*` findings |
| Ready work | `ready` and `blocked`, priority sort, JSON through `query` | a `grep` over `Summary:` lines (documented in CLAUDE.md) |
| Parallel sessions | `start` sets in-progress and an assignee; no lease or first-claim rule | the status word only; a duplicate id is caught after a merge (`MI-D2`) |
| Findings while working | `note` appends under `## Notes`; `edit` changes any field | `Evidence` only when done; field names fixed (`MI-D5`) |
| Storage | Markdown + YAML frontmatter on the current branch, a `bodega` worktree, or `~/.bodega` offline | Markdown in the repository, reviewed in diffs (`MI-D1`) |
| State across branches | one store per checkout; `sync` and `push` merge with a strategy | docs on every branch; the approval guard reads the working tree against `HEAD` (`CX-D3`) |
| Overview | `list`, `tree`, `closed`, `query` JSON; no page | `STATUS.md`, the HTML page, JSON (`OV-D1`) |
| Code and tests citing an id | absent | source scan, test-name rule, Coverage (`CS-D8`) |
| Changes | absent | change files with `Spawned:` and `Outcome:` (`MI-D6`) |
| Old work | `gc` deletes closed tickets past an age | `history/` folders, registered but not counted (`MI-D1`) |

The difference that matters most: bodega tracks *work*; dq-design tracks *design and the work that follows from it*.
Bodega has no notion of a decision, its approval, or code citing it, so most of dq-design has no counterpart. On
storage the two are opposites: bodega moves the work off the code branch so a ticket edit does not collide with code;
dq-design keeps the design beside the code so one diff shows both.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A list that stays a list, and one command that shows one item.** Bodega's 0.14.0 release cut bulk listings, in
   the CLI and in MCP, to compact summaries and kept the full text for a single-id lookup; `show --json` and
   `show --raw` fetch one ticket. A dq-design agent today reads a whole subsystem file or the overview to answer "what
   is this item, what blocks it, what cites it". A `dq-design show <id>` that prints one item's record — text, status,
   blockers, Coverage, citations — and a JSON output that keeps long text out of lists would cut what an agent reads
   per item. Mechanism: a new command in the fixed set (`TC-D59`), reading the existing model (`OV-D1`) and adding the
   summary/detail distinction to the JSON (`OV-D2`). It fits because it only reads what `build` already parses and
   stores nothing new.
2. **`howto`: the tool prints the working rules.** `bodega howto` is one static screen of commands and a four-step
   workflow; `AGENTS.md` tells the agent to run it, and the repository's `CLAUDE.md` is a one-line include. dq-design's
   projects copy the `grep` lines, the finish ritual and the field rules into `CLAUDE.md` by hand, and that copy drifts
   from the release they pin. A `dq-design howto` (the rules in short, the ready-work `grep`, the paths to read) would
   keep every project in step; `init` (`TC-D3`) could emit the one-line include instead of a copy. Mechanism: a new
   command (`TC-D59`) over the conventions, and what `init` writes (`TC-D3`). No network (`CX-D7`) and no new file.
   Beads' `prime` adds live state; bodega's `howto` prints rules only, which is the smaller first step.
3. **An `External:` line on a change.** A bodega ticket carries `external_ref` (a URL or issue number) while keeping
   its own id. dq-design's change is "an idea someone records or, later, a tracker ticket" (`MI-D6`), and `MI-Q1` and
   `MI-Q2` are the deferred questions about import. A change file that names its tracker ticket in an `External:` line
   would keep the C-number as the stable local id and leave the tracker as the outside record, with no new kind and no
   import yet. Mechanism: the change file's fields (`MI-D15`, `MI-D6`), a new field. Low cost, and it answers part of
   `MI-Q1` when that is taken up.
4. **An import that is a dry run with an id map.** Bodega's only importer reads Beads' `issues.jsonl`: it maps
   statuses, types and dependency types, warns on a bad line and continues, prints what it would create under
   `--dry-run`, and can keep ids with `--preserve-ids`. When dq-design takes up `MI-Q1`/`MI-Q2`, that shape — one-way,
   an explicit mapping, a dry run, and an old-to-new id map built before anything is written — is the safe first step;
   a two-way sync can wait. Mechanism: a new command (`TC-D59`) that writes change records (`MI-D6`); it stays outside
   `check` (`CX-D7`).
5. **A place for findings made mid-item.** `bodega note` appends a timestamped line under `## Notes` and leaves the
   status alone; it is where an agent records what it found while working. In dq-design an item's `Evidence` exists
   only when it is done and the field names are fixed (`MI-D5`), so a mid-item finding goes into `design.md` or the
   commit. A `Notes:` field, or a `## Notes` section for an item, would give it a home; it would be append-only and
   never a decision. Mechanism: the fixed field list (`MI-D5`), a new field, raised as a change.
6. **A `gc` that moves old done items to `history/`, with a dry run.** Bodega's `gc --age 30d` deletes closed tickets
   after showing what it would delete, and `--dry-run` on a destructive command is the part worth copying. dq-design
   keeps done items forever and agents read past them; moving those older than a cut-off into the subsystem's
   registered `history/` (`MI-D1`), leaving a one-line pointer, would shorten the files agents read. Mechanism: a new
   command (`TC-D59`) over `history/` (`MI-D1`). Low fit: the design is a record, so the move needs a rule that the
   moved ids still resolve.

## What does not fit

- **A branch of its own as the home of the design.** Bodega's identity is that tickets live off the code branch,
   optionally in a worktree, and come back through `sync`. dq-design's design must be in the same diff as the code and
   tests that cite it (`CS-D8`), and the approval guard reads the working tree against `HEAD` (`CX-D3`); a separate
   branch hides the change from review, needs a second copy and a merge, and makes "approved" depend on which branch is
   checked out.
- **Auto-commit and a default "local wins" merge.** Bodega can commit every ticket write (`git.auto_commit`), and
   `sync`/`push` always commit pending ticket changes before merging, resolving conflicts with `theirs`/`ours` by
   default. A design merge resolved that way could replace an approved decision silently; dq-design requires a visible
   edit, and its only bypass is the deliberate environment variable (`CX-D3`).
- **Priorities, types, assignee, parent and symmetric links.** The design already says what the work is and why
   (`MI-D6`), the subsystem already says where it belongs (`MI-D2`), and a link is kept on one side (`MI-D10`).
   Bodega's `link` writes both tickets and `unlink` has to remove both; two copies can drift, and nothing checks them.
- **Random hash ids.** Bodega avoids collisions across branches by generating `bg-1a2b3c`. dq-design's readable,
   sequential, never-reused ids are the point (`MI-D2`), and a duplicate after a merge is already a problem. The trade
   is real, but dq-design has made the other choice.
- **An MCP server, a database or an offline store.** `bodega mcp` adds `zeromcp`; dq-design allows one runtime
   dependency (`TR-D13`) and no network (`CX-D7`), and its store is the repository. Bodega's offline mode moves tickets
   to `~/.bodega`, outside the design and outside review.
- **A status derived from blockers instead of a stored one.** Bodega never stores `blocked`; dq-design stores it and
   checks it (`MI-D4`, `blocked-by-*`). Replacing the status with a computed one would remove the words the design and
   `STATUS.md` count, so the smaller idea — showing readiness next to the status — is not worth a change either.

## Not verified

- C18 calls bodega "a tracker that keeps tickets on a branch of their own". In the code that is opt-in: `init` stores
  tickets on the current branch unless `--branch` is given. The repository's own config sets `git.branch: bodega`. The
  description was read as "the dedicated branch is its distinguishing feature, not its default".
- The `ready` help says "open tickets", but `get_ready_tickets` filters out only `closed`, so in-progress tickets are
  listed too. The code was used.
- `dep`'s help says a dependent "cannot be completed until BLOCKER is closed", but `close_ticket` never consults the
  dependency graph. Cycle refusal on `dep` is enforced; closing with open blockers is not. The code was used.
- What a `sync` leaves on the main branch was not run. The `sync` command says ticket files appear there as
  uncommitted changes and the merge reports them; whether they are then committed, and what a second sync does, was not
  established.
- How the release binaries are built (`build.yml` was not read); the README names per-platform artifacts and a
  Homebrew tap, and the 0.14.0 release has six assets.
- Adoption beyond the repository metadata (2 stars, 0 forks, 0 open issues, one author). Zero open issues may mean few
  users rather than no bugs.
- The MCP schema size and its per-session token cost. The 0.14.0 note says bulk output was trimmed to summaries, but
  no measurement is in the pages read.
- Whether `filelock` prevents two checkouts of the same branch from colliding; it is a local file lock, and no
  concurrent run was made.
- The import mapping and `--preserve-ids` edge cases (an id that fails the id pattern, an id that already exists) were
  read, not run.
- A web search for "bodega" also finds Bodega One (`bodegaone.ai`), an agent IDE with its own `bodega` CLI. The
  repository used here is `bjia56/bodega`, whose README names beads and `ticket`; the two products were not compared.
- The release dates and activity come from the GitHub API on 2026-12-07; "last activity" is the last push
  (2026-08-12), not the last commit read.

## Sources

- https://github.com/bjia56/bodega (README, `AGENTS.md`, `CLAUDE.md`, `LICENSE`, `pyproject.toml`), 2026-12-07
- `src/bodega/`: `models/ticket.py`, `storage.py`, `worktree.py`, `config.py`, `operations.py`, `graph.py`,
  `mcp_server.py`, `output.py`, `utils.py`
- `src/bodega/commands/`: `create.py`, `lifecycle.py`, `list_cmd.py`, `deps.py`, `view.py`, `init.py`, `sync.py`,
  `push.py`, `gc.py`, `import_cmd.py`, `mcp.py`, `howto.py`
- GitHub API: repository metadata and releases (`v0.14.0`, 2026-08-12), 2026-12-07
