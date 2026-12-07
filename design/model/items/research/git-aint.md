# XX-Rn: what dq-design can learn from git-aint

Findings for `XX-Rn`, gathered on 2026-12-07 by reading the crate pages, the archived repository page and a
project that uses the tool (sources at the end). Nothing here is decided: each idea is only a candidate, and
none has become a change.

This item belongs to `MI-` because git-aint is, first, a way to find and keep work: its units, readiness,
statuses and agent hand-over are what dq-design would borrow, and its checks and generated state exist to serve
that.

## What git-aint is

git-aint (command `git aint`) calls itself an "AI Native Tracker": a git extension that keeps user intent as
Markdown files on a branch of its own, so that a person and several agents read and edit the same truth. It is
Apache-2.0, written in Rust (edition 2024, about 15,000 lines), by Artem Yushkovskiy (`atemate`). The README
describes it as a reaction to Beads, which it calls "overly complicated ... a database, and all the information
hidden in JSONL files": git-aint's pitch is "pure text, pure git. No UI walls", "no database", and "the source
of truth is the filesystem and git, not the tool".

- **Maturity.** The crate was first published on 2026-03-04 and has had 13 releases; the last is 0.1.7 on
  2026-04-17, with 296 downloads in total and 26 recent ones. The README still says "Alpha (`v0.1.0`). The
  core is stable and battle-tested, but the CLI interface may change", and the roadmap lists a stable CLI, PR
  linking, a VS Code extension and roadmap visualisation.
- **Cost to adopt.** A Rust binary (`curl .../install.sh | sh` or cargo) and a one-line change to `AGENTS.md`;
  `git aint init` creates an orphan branch and a worktree. No service, no database, no network call at use
  time. For dq-design the binary would be a new dependency of a kind it has never had (`TR-D13` is about the
  Python package); the ideas below cost only code in dq-design.
- **The repository problem.** The canonical repository named by crates.io and lib.rs is
  `https://github.com/atemate/git-aint`, which returned 404 on 2026-12-07; see Not verified.

**What it models.**

- **The unit.** An *aint*, "a unit of intent — small or large": a bug fix is one file, a multi-PR feature is a
  directory. File-form is `aint.{slug}.{id}.md`; directory-form is `aint.{slug}.{id}/aint.md` plus supporting
  files and child aints. Both forms are one item; the directory form is how an item carries its own RFC, ADRs,
  scenarios and research notes.
- **Ids.** Random lowercase base-36, default 5 characters, generated and collision-checked against existing
  ids. The docs disagree on the range (3–8 in `concepts.md`, 5–10 in `file-structure.md`); the default is 5
  everywhere. Only aints have ids; supporting files have none.
- **Statuses.** Five: `open`, `working`, `pushed`, `merged`, `rejected`. Active statuses live in `active/`,
  closed ones in `archive/`, and `set --status` physically moves the file or directory. There are "no enforced
  transitions"; the documented lifecycle is a default, not a rule.
- **Composition and dependencies.** Parent/child is filesystem nesting; a parent with open children cannot be
  closed without `--force`. Ordering is the frontmatter `dependencies: [id, id]`, cross-directory, cycle-checked
  when a dependency is added. Being blocked is never stored: `get --deps clear` computes readiness from the
  dependencies' statuses.
- **Other fields.** `priority` 0–4 (4 is called backlog, but backlog is not a status), `assignee` (auto-set to
  the git user name when a status becomes `working`), free `tags` (`worktree:`, `branch:`, `pr:` have meaning),
  and `reason` for a status change. The body is free-form Markdown, with no required sections. An empty body is
  valid.
- **Where the truth lives.** In the Markdown files, in a git worktree `.aint/` on an orphan branch
  `aint-sync`, pushed to the remote and normally gitignored from the main branch. There is "no separate index":
  the directory an aint is in is its status, the filename its id. `auto_state.md` is generated, never edited.
- **Absent.** There is no decision record: `adr.*.md` files are free-format supporting files with no status and
  no approval. Nothing marks a record as accepted or immutable. There is no traceability from code or tests, no
  link check on supporting files, no notion of a sequential id or of a gap, and no validation hook or CI step.
- **Extras.** `init` writes managed `.gitignore`/`.gitattributes`, shell scripts for the compound aliases, a
  copy of the tool's docs, and patches agent instruction files. A custom `regenerate` merge driver keeps
  `auto_state.md` from conflicting.

**How an agent uses it.**

- **Finding work.** `git aint whats-next` is an alias for `get --status open --deps clear`; `get -o tree`
  shows parent/child, `get <id> -o detail` shows blockers and what an aint unblocks. Filters cover status,
  priority, tag, assignee, parent and dependency state, with `--limit`; every command has `-o json|yaml|table`
  and a `--format "{id} {title} ..."` template.
- **Claiming.** `git aint pickup <id>` creates a worktree `.worktrees/<id>.<slug>` and a branch, sets the status
  to `working` and records `worktree:` and `branch:` tags; `assignee` is filled from git config. The claim is
  the worktree: two sessions do not collide because they work in different checkouts, not because a lock is
  taken. There is no lease, heartbeat or first-wins write. `git aint status` lists working and pushed aints with
  their worktrees, branches and PRs.
- **Recording while working.** In the body of the aint, or in files next to `aint.md` in a directory-form item;
  no schema is imposed. `exec <id> -- <cmd>` runs a command in the item's worktree.
- **Finishing.** `set <id> --status merged` (or `rejected` with a `reason`) moves the file to `archive/`;
  `cleanup` removes stale worktrees, branches and tmux sessions.
- **Cost per session.** Two entry points: `AGENTS.md` points at `.aint/AGENTS.md`, which points at
  `auto_state.md`. In the project read (asya, 2026-04-24) that state file is 6.4 KB and starts
  `Working(10) Open(142) Closed(380)`, showing ten working aints with paths and children, then recently
  modified opens, then a count of hidden ones and five recent closures. A session that needs no detail reads
  one generated file; one that needs a task runs one command. No MCP server exists; the README says "No hooks,
  no magic".
- **The state file.** `auto_state.md` is regenerated on every sync and ranks aints by status weight
  (`working=100`, `pushed=80`, `open=10`), recency over the last commits and days, dependency and composition
  proximity to working aints, and priority, then gives full detail to working aints, a path to recently
  modified ones and one line to the rest, capped at 20 by default (`aint.state.*`).

**What it checks, and how.** `git aint doctor` is a validator run by hand, not a hook or a CI step. Its
default checks are structural:

| Area | What doctor checks |
|---|---|
| worktree | `.aint/` exists, is valid and is on `aint-sync`, and `.aint/` is clean |
| files | naming (`aint.{slug}.{id}.md`), legacy layouts, directory-form structure, status and location agree |
| frontmatter | parses YAML, required `title`/`status`/`priority`, valid status and priority range, descriptions |
| links | dependency ids resolve, parent references are not orphaned, no dependency cycles |
| ids | no duplicate ids, ids match the configured length |
| external | `pr:` tags match GitHub state, `worktree:` tags point at existing directories |

`--only`/`--skip` select checks and `--fix` repairs the safe ones; cleanup checks (stale worktrees, branches,
tmux sessions, archivable aints) run only when named. Some findings are marked BLOCKED and left to a person.
Write-time rules are narrower: a dependency that would make a cycle is refused, and a parent with open children
cannot close. Link integrity covers references to ids, not files; id uniqueness is checked, while an *id gap*
cannot exist because ids are random. Traceability from code and tests is absent. Immutability of an accepted
record is absent, because the model has no accepted records.

## Where it overlaps dq-design

| Concern | git-aint | dq-design |
|---|---|---|
| Unit of work | aint, file or directory, children nested | implementation item (`XX-In`); also decisions, questions, research, changes |
| Why the work exists | free-form body and supporting files, no decisions | the design: decisions, questions, changes (`MI-D6`) |
| Ids | random base-36, 5 by default, in the filename | subsystem prefix + sequential number, in the heading (`MI-D2`) |
| Statuses | 5 words, free transitions, location follows status | role-bound status words, checked (`MI-D3`, `MI-D4`) |
| Blockers | one `dependencies` list; readiness computed | `Depends on items` (permanent) and a hand-kept `Blocked By` (`MI-D4`) |
| Ready work | `whats-next`, `get --deps clear`, `--deps blocked` | a `grep` over `Summary:` lines (CLAUDE.md) |
| Where the truth lives | Markdown on an orphan `aint-sync` branch, worktree mount | Markdown in the repository, reviewed in diffs (`MI-D1`) |
| Closed work | moved to `archive/`, out of the default listing | done items stay in `implementation.md`; `history/` exists (`MI-D1`) |
| Human approval | absent; ADRs are free-format files | approved tags and the approval guard (`CX-D3`) |
| Checks | `doctor`: structure, links, cycles, duplicates, sync | `check`: cross-file, traceability, approval (`CX-D1`, `CX-D2`) |
| Traceability | none | code and tests cite decisions and items (`CS-D8`) |
| Overview | generated `auto_state.md`, scored, capped | one model, three renderings (`OV-D1`) |
| Agent entry | `init` patches `AGENTS.md`; rules installed with the version | `init` writes config and tree (`TC-D3`); rules copied by hand |
| Grouping | one epic directory holds its RFCs, ADRs and children | a subsystem folder holds design, implementation, research (`MI-D1`) |

The difference that matters most: git-aint tracks *intent to work* and lets every item own any document that
explains it. dq-design separates the record (decisions, questions, changes) from the work, and keeps one shape
per kind so the checks and the overview can read it.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A compact, scored digest for agents.** `auto_state.md` is the one file an agent reads at session start: a
   count line, full detail for what is being worked on, a line for what changed recently, and a cap that keeps
   it small. dq-design has three renderings of the whole model (`OV-D1`), none of them budgeted: `STATUS.md`
   grows with the design and the HTML page is for people. A `dq-design digest` (a new output, or a fourth
   rendering) that ranks by status, blocked-ness and recent change, then prints the top N ids with one line
   each, would answer "what is there to do" in one read. It fits the existing model, which already computes
   blockers and staleness, and needs a decision under `OV-D1` plus a way to decide what the ranking means.
2. **Stop storing the blocked state.** git-aint has one `dependencies` list and computes readiness; dq-design
   keeps `Depends on items` and a hand-kept `Blocked By`, whose disagreement is a finding
   (`blocked-by-finished`, `blocked-by-unknown`). It is the field that needs a `--fix` more than any other.
   Deriving `Blocked By` would remove a class of findings and the multi-file edit when an item finishes. It
   does not fit as-is: `Blocked By` also names questions, decisions and research topics the item waits on,
   which `Depends on items` cannot express, and that field is a permanent record of what the item is built on,
   not a readiness computation. The change is a decision under `MI-D4`, probably after a question.
3. **Install the rules with the release.** `git aint init` writes a copy of the tool's own docs into `.aint/docs/git-aint/`
   and patches the agent instruction file to point at them; the rules an agent reads are the ones of the
   installed version, refreshed on every init. dq-design's `init` writes a config and a starter tree (`TC-D3`),
   and each project then copies the working rules into its `CLAUDE.md` by hand, where they drift from the
   release it pins. A generated, managed block (versioned, replaced on init, marked as generated) is the same
   idea. `MI-R1` reached the same ground from Beads; git-aint adds that the reference docs travel with the
   tool, not with the project.
4. **The default listing is active work.** `git aint get` shows open/working/pushed only; 380 closed aints do
   not appear unless asked for. dq-design's implementation file keeps every done item inline and the overview
   counts them, so agents read past finished work. The closer fit is to move items to a subsystem's `history/`
   once done (`MI-D1` already registers those files), leaving a pointer, rather than to change the overview's
   counts. This is close to `MI-R1` idea 7; the worth here is the default, not a new command.
5. **An item can own its supporting documents.** Directory-form aints hold `rfc.md`, `adr.*.md`,
   `scenario.*.md` and `research.*.md` next to `aint.md`, with no ids and no schema, and `auto_state.md` lists
   them so an agent knows they exist. dq-design has `research/` files per subsystem and change files, but an
   implementation item's long reasoning has no home except its `Evidence` or free text elsewhere. A per-item
   folder would change the tree (`MI-D1`) and the fixed implementation file (`MI-D5`); worth it only if
   item-level notes are a recurring need. dq-design's answer today, a research file plus a citation, is
   cheaper.
6. **A claim that is a worktree and a branch, recorded as tags.** `pickup` makes "I am working on this" a
   branch and a worktree, then writes both into the item; `status` shows every in-progress item with its
   branch and PR. dq-design's `in progress` says nothing about where. `MI-R1` already raised claiming
   (assignee and lease); git-aint's version is cheaper: one optional `branch:` value and a listing that shows
   it, with no new state to keep in sync. The mechanism would be `MI-D4`'s Summary line.
7. **Readiness and validation command shapes.** `--only`/`--skip` on `doctor`, a `--format` template for
   scripts, and BLOCKED findings that say a person must act are small conveniences over `check`'s fixed
   groups (`CX-D2`). They are worth copying only when a project has many finding kinds; dq-design does not yet.
8. **`doctor --fix` for the one-right-fix findings.** Also raised as `MI-R1` idea 2; git-aint shows the same
   split dq-design would need: fix the mechanical findings (a finished id in `Blocked By`, a location that
   disagrees with a status) and leave cycles and anomalous worktrees to a person, labelled as such.

## What does not fit

- **A branch of its own for the tracking data.** The whole point of dq-design's design files is that they are
  in the code diff, reviewed with the change they justify and guarded against `HEAD` (`CX-D3`). Moving them to
  an orphan branch would hide them from review and from the approval guard, and the per-write pull/rebase/push
  would put git moves in the middle of an agent's edit. The isolation git-aint gains is real for a tracker;
  it is the opposite of what a design record wants.
- **One file or directory per item, with the id in the filename.** dq-design numbers by subsystem and keeps
  each kind in one file (`MI-D5`), which is what lets the overview, the rollups and the finding ratchet read
  one shape. Per-item files would trade readable diffs and compact files for discoverability.
- **Random base-36 ids.** They solve concurrent creation at the cost of ids people can say and remember; the
  duplicate-id finding already catches the clash after a merge (`MI-D2`).
- **Free transitions between statuses.** dq-design's words carry roles the checks depend on (`MI-D3`); "any
  status at any time" would make "settled", "approved" and "done" unverifiable.
- **Write commands that pull, commit and push.** dq-design writes pages, not records; commits belong to the
  user, are signed, and often cover more than the design edit.
- **A free-form body and no schema.** git-aint's freedom is the source of its flexibility and of its weak
  checks; dq-design's fixed sections (`MI-D5`) are what make it checkable.
- **Worktree, tmux and PR tags.** dq-design has no PR and no per-item worktree, and does not intend to gain
  either; `pr:` tags also duplicate state that can go stale.
- **Priorities, assignment and a backlog.** dq-design orders work by dependency and by the design; a `P0`–`P4`
  field would duplicate what changes and decisions already say. `MI-R1` reached the same conclusion.
- **No decision model.** Supporting ADRs with no status and no approval are exactly what dq-design exists to
  replace, not something to borrow.

## Not verified

- **The canonical repository.** crates.io and lib.rs both name `https://github.com/atemate/git-aint`, and the
  Wayback Machine has one capture of it from 2026-02-27 (public, Apache-2.0, 181 commits, 0 stars, 0 forks).
  On 2026-12-07 the URL returns 404 and a search of the owner's public repositories finds no `git-aint`, so the
  repository may have been deleted, renamed or made private. Every statement about the code and the CLI in this
  file therefore comes from the crate README on lib.rs/crates.io and from documentation installed by the tool
  into a project, not from the repository at its current state.
- **The docs read are a project's copy.** `.aint/docs/git-aint/` in `deliveryhero/asya`'s `aint-sync` branch is
  written by `git aint init` and refreshed on every init, so it should match the installed version, but the
  installed version there is not recorded; the state file in it is dated 2026-04-24, after the last crate
  release. Where the docs disagree (id length: 3–8 in `concepts.md`, 5–10 in `file-structure.md`, 5 in the
  README), the 5-character default is used, and the ranges are reported as they stand.
- **Open issues, stars and the exact last commit.** The repository could not be read, so the issue count and
  the last activity date are unknown; the last release (2026-04-17) is the only firm date.
- **Whether `doctor` checks links in supporting files.** `references` and `orphaned-refs` are described as
  dependency and parent references; a check on links from an `rfc.md` to a missing file was not found.
- **Whether two sessions can both claim one aint.** `pickup` writes a worktree and a branch and sets `working`,
  but no atomic compare-and-set or lease is described; the docs do not say what a second `pickup` does.
- **Absence of an MCP server and of hooks** is established from the pages read, which name neither; it is a
  "none found", not a statement by the project.
- **The `merge=regenerate` driver** is described in `init.md` as keeping the generated file from conflicting;
  it was not seen working, and no page says how it behaves across two machines.

## Sources

- `https://crates.io/api/v1/crates/git-aint` (metadata, versions, licence, line counts)
- `https://lib.rs/crates/git-aint` (README as published with 0.1.7)
- `https://web.archive.org/web/20260227011857/https://github.com/atemate/git-aint` (repository page before
  it became unavailable: file list, licence, commit count)
- `https://github.com/deliveryhero/asya/blob/main/AGENTS.md` (the `.aint/AGENTS.md` → `auto_state.md` chain)
- `https://github.com/deliveryhero/asya`, branch `aint-sync`: `AGENTS.md`, `auto_state.md`,
  `docs/git-aint/concepts.md`, `statuses.md`, `file-structure.md`, `workflows.md`, `troubleshooting.md`,
  `cli/init.md`, `cli/sync.md`, `cli/doctor.md`
