# XX-Rn: what dq-design can learn from grite

Findings for `XX-Rn`, gathered on 2026-12-07 from grite's documentation site, repository documentation, README,
changelog, release and issue listings (sources at the end). Nothing here is decided: each idea is only a candidate, and
none has become a change. The item belongs to `MI` because grite is a task tracker and the parts of dq-design its ideas
would change are the implementation items and their workflow: how work is stored, found, claimed, ordered and handed
between sessions.

## What grite is

grite is a "repo-local, git-backed issue and task tracking system" for AI coding agents and humans, built by Neul Labs.
Its claim is that agents need persistent, shared memory and that ordinary trackers make that cost an API call, while
state files in the repository create merge conflicts. Its answer is to put the tracker in git refs: issues are an
append-only event log under `refs/grite/wal`, CBOR-encoded, content-addressed, optionally Ed25519-signed and merged by
CRDT rules, with a disposable local cache in `.git/grite/`.

- **Licence and language.** MIT, `Copyright` held by Neul Labs. Rust, a workspace of six crates (`libgrite-core`,
  `libgrite-git`, `libgrite-ipc`, `libgrite-cli`, `grite`, `grite-daemon`), MSRV 1.75.
- **Maturity.** Repository `neul-labs/grite`, created 2026-01-13, 126 commits, 25 stars, 5 forks, 8 open issues (which
  include open pull requests). The only release is v0.5.3 (2026-05-07); the changelog lists 0.1.0 to 0.5.1 and an
  Unreleased section. The GitHub API's last push date is 2026-07-02, but open pull requests are dated
  September and October 2026. It is a young, pre-1.0 project with one main contributor and a handful of outside pull
  requests.
- **Cost of adopting it.** No server, database or account; git 2.38+ is the only runtime requirement, plus the `grite`
  binary (prebuilt for the main platforms, or from Cargo, npm, pip, gem, Homebrew, Chocolatey) and an optional
  `grite-daemon` that auto-spawns and exits after five idle minutes. Sync is `git fetch`/`git push` of its refs. For
  dq-design the cost is a second external executable to install and version next to Python, plus either shelling out to
  it (the way `git.py` already shells out to git) or reading a CBOR event log itself. That is a new dependency in the
  sense of `TR-D13`, whose rule is one runtime dependency (`markdown-it-py`).

## What it models

- **Units.** An *issue* (title, body, labels, assignees, state), with *comments*, *links* (URL plus note),
  *attachments* (metadata and SHA-256 only), *dependencies*, and a *context* entry per file or project key. There is no
  issue type: epics and subtasks are labels (`--label epic`, `--label subtask`). Locks and memory issues are ordinary
  issues or refs, not new kinds.
- **Ids.** `IssueId` is 128 random bits shown as 32 lowercase hex characters (`0c3a` in the quickstart is an accepted
  short prefix). Actor ids are also random; event ids are the BLAKE2b-256 hash of the canonical CBOR event. Nothing is
  sequential, so there are no gaps and no numbering races, and no id says anything about what it names.
- **Statuses.** Only two are modelled: `open` and `closed` (`IssueState`). "Todo", "in progress" and "blocked" are
  labels by convention (`agent:todo`, `agent:in-progress`, `blocked`), and priority is a label (`priority:P0`). Nothing
  checks that an issue has a workflow label or that only one is present.
- **Dependencies.** Three typed edges: `blocks`, `depends_on` (both acyclic, rejected at command time if they would
  close a cycle) and `related_to` (symmetric, unconstrained). `issue dep topo --state open` prints a topological order;
  `dep list --reverse` shows what waits on an issue. Dependencies are an add/remove set, and a concurrently added
  conflicting edge is accepted by the merge and only "flagged by `grite doctor`".
- **Approval and immutability.** There is no notion of an approved decision, so none of approval. Immutability exists
  only at the event level: the log is append-only, each event is content-addressed, and each can be signed with a
  per-actor Ed25519 key. A repo setting chooses verification `off`, `warn` or `reject`. A change to an issue is a new
  event, never an edit.
- **Where the truth lives.** In git refs, not in the working tree: `refs/grite/wal` (the log), `refs/grite/snapshots/*`
  and `refs/grite/locks/*`. The sled database under `.git/grite/actors/<actor_id>/sled/` is a cache that can be deleted
  and rebuilt. The only tracked file written is `AGENTS.md`, on `init`. Exports go to `.grite/` and are never
  canonical.
- **Absent.** Decisions, questions, research topics, changes; an approval status or an approval guard; priorities as a
  field; issue types; a notion of work that is blocked but unclaimed; anything tying an item to the file or test that
  implements it.

## How an agent uses it

- **Finding work.** At session start: `grite sync --pull --json`, then
  `grite issue list --state open --label agent:todo --json`, then a second list for `priority:P0`. For order,
  `grite issue dep topo --state open --json`. "Select exactly one issue at a time" is the playbook's rule.
- **Claiming.** There is no atomic claim on the issue itself. The agent takes a lease lock on a resource
  (`grite lock acquire --resource "issue:<id>" --ttl 30m`, or `path:src/parser.rs`) and separately relabels the issue.
  The lock is a commit on `refs/grite/locks/<resource_hash>` carrying owner, nonce and expiry; `renew` extends it,
  `release` writes a tombstone (expiry 0), `gc` clears expired ones. The policy setting is `off`, `warn` (the default)
  or `require`: under `warn`, a conflicting lock is reported and the write proceeds anyway, and an optional `pre-push`
  hook can enforce the same rule at git level. The docs are explicit that locks are "for coordination, not
  enforcement".
- **Recording what was found.** `grite issue comment` with a checkpoint (what changed, why, tests run), and the playbook
  asks for a plan comment before coding (intended changes, tests, rollback). Learnings go into issues labelled
  `memory`, `memory:patterns` and so on; project facts go into `grite context set <key> <value>` or the tree-sitter
  file/symbol index.
- **Finishing.** Post verification notes, `issue close`, `lock release`, `sync --push`.
- **Cost per session.** A handful of CLI calls, each with `--json`, and no schema to load: there is no MCP server in
  anything read (only Trekker is listed as MCP in grite's own comparison). `grite init` appends a `## Grite` section to
  `AGENTS.md`, and the 0.5.0 release adds `grite install-skill` to install a Claude Code skill file per repository or
  globally.

## What it checks, and how

- **Link integrity.** Partial. Dependency commands reject a cycle in `blocks`/`depends_on` as the edge is added, and
  `dep list` cannot name a missing issue, but nothing validates a link as a whole; the docs admit that a concurrent
  edge can defeat the check and leave it to `doctor`.
- **Id uniqueness and gaps.** Not applicable, not checked: random ids make a gap meaningless and a collision
  negligible.
- **Traceability from code and tests.** Absent. The context store indexes symbols per file and can show "what functions
  reference X", but no item cites a file or test and nothing verifies that an item's work exists.
- **Immutability of accepted decisions.** Absent as a design concept. At the storage layer, the event log is
  tamper-evident by hash and optionally signed, which is a different guarantee: history cannot be rewritten, but
  nothing is "accepted" and so nothing is guarded.
- **Enforcement style.** At command time (cycle rejection), by a validator and repair command (`grite doctor`,
  `doctor --fix`: git repo, WAL ref readable, actor config, event hashes, rebuild threshold), and optionally by a
  `pre-push` hook for locks. There is no CI step and no policy that blocks on semantic problems.

## Where it overlaps dq-design

| Concern | grite | dq-design |
|---|---|---|
| Unit of work | issue, one kind; comments, links, attachments | implementation item (`XX-In`); also decisions, questions, research, changes (`MI-D2`) |
| Why the work exists | not modelled; labels and free text | the design: decisions, questions, changes (`MI-D6`) |
| Ids | 128-bit random hex, short prefixes, no order | subsystem prefix and sequential number (`MI-D2`) |
| Statuses | `open` / `closed` only; workflow labels by convention | fixed status words per kind, checked (`MI-D3`) |
| Blockers | `blocks` / `depends_on` / `related_to`, cycles rejected, topological order | `Depends on items` and a hand-kept `Blocked By` (`MI-D4`) |
| Ready work | `issue list --label agent:todo`, `dep topo --state open`, `--json` | a `grep` over `Summary:` lines, documented in CLAUDE.md |
| Claiming | TTL lease on a resource ref, policy `off`/`warn`/`require` | `in progress` says nothing about who |
| Where the truth lives | git refs (append-only CBOR log), sled cache | Markdown in the repository, reviewed in diffs (`MI-D1`) |
| Human approval | none | approved status tags and the approval guard (`CX-D3`) |
| Traceability | none | code and tests cite existing decisions (`CS-D8`) |
| Overview | `issue list`, `dep topo`, `export --format md\|json` | `STATUS.md`, HTML, JSON (`OV-D1`) |
| Repairs | `doctor --fix` | `check` reports; nothing is fixed for you |
| Old work | snapshots and `snapshot gc` (of events, not issues) | `history/` folders, registered but not counted (`MI-D1`) |
| Agent entry point | `init` writes `AGENTS.md`; `install-skill` | `init` writes a config and tree (`TC-D3`); rules copied by hand |

The difference that matters most: grite is built to make *concurrent writes* safe, dq-design to make *the design
readable and checked*. grite has no decision, no approval and no citation, so most of dq-design has no counterpart.
The overlap is the implementation-item half, and there grite has thought harder than dq-design about several agents
touching one repository at once.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A claim with an owner and an expiry, not just `in progress`.** Two sessions reading the same `implementation.md`
   can both set an item to `in progress`; nothing records who holds it or when the hold lapses. Grite's lease is the
   shape that fits: an optional owner and an expiry on the item, taken atomically, renewed while work continues and
   treated as free when it lapses. In dq-design that would extend the `Summary:` line or the item's fields (`MI-D4`),
   and it needs a decision because it adds a field and two findings (an expired claim, two claims on one item). Its
   weakness is the one `grite`'s own issue #27 reports: leases are only as good as the identity behind them, and
   dq-design has no actor identity either. Worth designing before adopting.
2. **Resource locks separate from the item, at the file or subsystem level.** dq-design's collisions are often not on
   an item but on the file: two agents editing the same `design.md` or `STATUS.md` on different branches. Grite's
   `path:` locks, with `repo:` for a whole-tree operation, name that directly. A `dq-design` lock would not need a
   ref or a daemon: a line in a tracked lock file, or a lock branch, with a TTL. This is a new command and a new
   record, so it needs a change or a question; it is also the idea most likely to be redundant with git itself, since
   a lock that is not pushed protects only one clone.
3. **`init` installs the agent instructions it expects.** `grite init` appends a `## Grite` section to `AGENTS.md` and
   0.5.0 adds `install-skill` for a per-repo or global agent skill. dq-design's `init` (`TC-D3`) writes a config and
   a starter tree, while each project copies the `grep` lines, the reading order and the status rules into its own
   `CLAUDE.md` by hand, and they drift as the release moves. A generated, versioned snippet or skill file written by
   `init` would keep a project in step with the rules of the dq-design it pins.
4. **A dependency-ordered list of work.** `grite issue dep topo --state open` answers "in what order" as well as "what
   next", from the same graph. dq-design has `Depends on items` as a permanent record and `Blocked By` for readiness
   (`MI-D4`), and its build order is computed internally, but an agent gets no ordered list. A `dq-design ready
   --order` (or `--json`) that reads what `build` already parses, orders by `Depends on items` and filters by
   subsystem, would be one command instead of several greps. It would also list an item as ready in the short window
   before `check` clears a stale `Blocked By`.
5. **Incremental output: "what changed since".** `grite export --since <ts|event_id>` emits only later changes. dq-design
   regenerates the whole overview each time (`OV-D1`); an agent that has already read `STATUS.md` gains little from
   the whole page again. A `--since` for the Markdown or JSON rendering, or a short "since" section on the page, would
   let a returning session read only the delta. It fits because the data is already in the model; the cost is deciding
   what "since" means when there is no event log (a commit, the last build, a date).
6. **`doctor --fix` for mechanical findings.** Grite separates checking (`doctor`) from repairing (`doctor --fix`,
   which also rebuilds a corrupt cache). dq-design's findings never repair themselves, although several have exactly
   one right fix: a finished id left in `Blocked By`, `blocked` with an empty list, a Coverage row out of step. A
   `check --fix` limited to those, and never touching an approved decision, would save the multi-file ritual. New
   command, so a change; `CX-D3` is the boundary it must not cross.
7. **A per-check policy of `off`, `warn` or `require`.** Grite's lock policy makes the same rule either advisory or
   blocking, per repository. dq-design already has the blocking switch (`check --strict`) and the findings ratchet, so
   the fit is modest: the useful version would be a per-group severity in config, for a project that wants one class of
   finding reported but not fatal. A setting, and it would interact with the baseline; low priority.
8. **The design principles as a written scope.** Grite's eight principles ("git is the source of truth", "no working
   tree pollution", "daemon optional", "deterministic merges") are short enough to judge a proposal against. dq-design
   has the same instinct spread across `TR-D13` (one dependency) and `MI-D5` (fixed grammar). One short statement of
   what dq-design will not become would help the same way, as beads' charter does.

## What does not fit

- **An event log in git refs as the source of truth.** dq-design's design is read and reviewed as text in a diff; a
  CBOR log in `refs/grite/wal` is invisible to review, needs a decoder and a cache, and moves every correction out of
  the file a person edits. It solves a concurrency problem dq-design has mostly chosen not to have.
- **CRDT merging of the design.** It is the right answer for independent event streams and the wrong one for a
  document several people edit line by line; git's own merge plus the checks is easier to reason about.
- **Random hash ids.** Grite's ids are unreadable by design and made usable with prefixes; dq-design's ids are meant to
  be said, cited and grepped (`MI-D2`). Gaps and duplicates are findings there, not impossible events.
- **Statuses kept in labels.** Grite models `open`/`closed` and leaves "todo", "in progress" and "blocked" to
  convention, so nothing can be checked. dq-design's fixed status words exist so the checks can read them (`MI-D3`).
- **The tree-sitter context store.** A symbol index over ten languages duplicates what an editor or language server
  already answers, and adds parsers as a dependency (`TR-D13`).
- **Comments as the audit trail.** Grite's checkpoints and handoff notes are useful to agents but duplicate what a
  commit message and the item's Evidence already record in dq-design.
- **Ed25519 signing and a daemon.** Signing answers a provenance question dq-design does not ask; a daemon exists to
  keep a cache warm, and dq-design is a short-lived command that exits.
- **Snapshots and rebuild.** Grite's caches are disposable and its snapshots exist for speed. dq-design's outputs are
  already generated; there is nothing to rebuild faster.

## Not verified

- **Dates disagree.** The changelog dates 0.1.0 to 2025-01-15 before the repository was created (2026-01-13), has
  0.3.0 in 2025-04-15, repeats the `0.5.1` heading, and ends at 0.5.1 while the only release is v0.5.3. I used v0.5.3
  as the current release and the GitHub API dates for creation and last push; I did not read any commit.
- **Last activity is unclear.** The API's `pushed_at` is 2026-07-02, the repository page did not show commit dates, and
  open pull requests are dated 2026-09-14 to 2026-10-01. Whether main has moved since July was not established.
- **The documentation and the issue tracker disagree on worktrees and identity.** The docs say each worktree may use
  its own actor and that issues are shared; open issue #27 (2026-09-03) measures that every linked worktree inherits
  one `default_actor`, that lock conflicts are therefore never detected, that a daemon read returned 20 of 32 comments,
  and that `rebuild` on a fresh clone returned 0 of 67 events while `doctor` reported all-green. Open issue #26
  (2026-08-03) reports the same empty-after-sync. I recorded the documented design in "What it models" and treat these
  as reported defects, not as the design. Both were unconfirmed by me.
- **Lock conflicts under `warn`.** The docs say `warn` is the default and the issue says the same; whether `require` is
  used by any real repository was not established.
- **Short id prefixes.** Only the 0.5.3 release note ("support short issue ID prefixes everywhere") and the quickstart
  example were read; how ambiguity between two prefixes is handled is not documented in what I read.
- **No MCP server.** None appears in the pages read, and grite's comparison table attributes MCP only to Trekker, so I
  record it as absent, but a server may exist outside the documentation I read.
- **Pages not read.** `docs/git-wal.md`, `docs/ipc.md`, `docs/operations.md`, `docs/cli-json.md`, `docs/export-format.md`,
  `docs/configuration.md`, `docs/actors.md`, `docs/architecture.md` and the `documentation/` folder. The arXiv preprint
  cited in issue #27 ("Before the Pull Request: Mining Multi-Agent Coordination", arXiv:2606.19616) was not read.

## Sources

- https://github.com/neul-labs/grite (README, repository metadata, licence, releases, issues), read 2026-12-07
- https://api.github.com/repos/neul-labs/grite, `/releases`, `/issues?state=all` (dates, counts, v0.5.3 notes,
  issues #26, #27, #28, #29, #30), read 2026-12-07
- `CHANGELOG.md`, `docs/comparison.md`, `docs/data-model.md`, `docs/cli.md`, `docs/locking.md`,
  `docs/agent-playbook.md` in the repository, read 2026-12-07
- https://grite.neullabs.com/ (home), `/features/`, `/how-it-works/`, `/quickstart/`, read 2026-12-07
- https://docs.neullabs.com/grite/ and its `/getting-started/`, `/getting-started/concepts/`, `/agents/`,
  `/use-cases/ai-agents/`, `/guides/syncing/` pages, read 2026-12-07
