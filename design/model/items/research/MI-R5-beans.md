# MI-R5 What dq-design can learn from beans

Findings for `XX-Rn`, gathered on 2026-12-07 from the beans repository and its documentation (sources at the end).
Nothing here is decided: each idea is only a candidate, and none has become a change.

It belongs to `MI` because every idea below would change the implementation-item side first, its `Summary:` line,
`Blocked By`, readiness and history, and the roadmap is a second view of that same work.

## What beans is

beans (command `beans`) is "a CLI-based, flat-file issue tracker for humans and robots", written in Go by Hendrik
Mans (`hmans`) under Apache 2.0. It is one static binary with no runtime dependency, at v0.4.2. The repository was
created on 2025-12-06 and has about 972 stars, 77 forks, 57 open issues and a last push on 2026-04-06. The README warns
that features and the data schema still change; the author's June 2026 post says the project is still active but that
"most of that Beans does could be replaced with a good skill and a generic tool that can manage Markdown files".
Adopting it would cost a Go binary on `PATH` (Homebrew or `go install`) plus a `.beans.yml` and a `.beans/` folder in
every project: no service, no database and no network call for the CLI. A local web server and an agent orchestrator
exist on `main` but the author is removing them, so they are not counted here.

**What it models.**

- **Items.** A bean is one Markdown file with YAML frontmatter, named `{id}--{slug}.md` under `.beans/`. The fields are
  `title`, `status`, `type`, `priority`, `tags`, `created_at`, `updated_at`, `order` (a fractional index for manual
  sorting), `parent`, `blocking` and `blocked_by`; the body is free Markdown. There is no estimate, no owner and no
  comment thread.
- **Types and hierarchy.** `milestone`, `epic`, `bug`, `feature`, `task`, hardcoded and not configurable. A bean has at
  most one parent and the type must fit: milestone > epic > feature > task or bug, validated when the link is written.
- **Ids.** A configurable prefix plus a random NanoID (alphabet `0-9a-z`, four characters by default), regenerated if
  it spells an offensive word. Ids are not sequential and carry no order, so there are no gaps to report and nothing to
  find as a duplicate except a filename clash.
- **Statuses and priority.** Five statuses, hardcoded: `draft`, `todo`, `in-progress`, `completed`, `scrapped`; the last
  two are the archive statuses. Priority is a separate optional field: `critical`, `high`, `normal`, `low`, `deferred`,
  so "deferred" is a priority here, not a state.
- **Blockers.** `blocking` and `blocked_by` are two ways to write one link, from either end, and the tool reads both.
  A blocker stops blocking when its own status is `completed` or `scrapped`. Blocking and a terminal status also flow
  down the parent chain: a bean under a blocked ancestor is blocked, and a bean under a completed or scrapped ancestor
  is treated as done without its status changing. A cycle in parent, blocking or blocked_by is refused when written.
- **Approval and immutability.** Absent. There is no approved state, no guard that compares a file with git `HEAD` and
  no history beyond git and `updated_at`; any bean can be edited at any time.
- **Storage.** The truth is the Markdown files and `.beans.yml` in the repository, meant to be committed. `beans
  archive` moves the completed and scrapped files into `.beans/archive/`, where they stay readable and are still
  returned by queries as "project memory", and updating one unarchives it. No database, no git ref, no SaaS. A
  full-text search index backs `--search`.

**How an agent uses it.**

- **Finding work.** `beans list --ready --json` returns what is not blocked, not `in-progress`, `completed`, `scrapped`
  or `draft`, and not under a terminal ancestor; `--is-blocked` lists the blocked ones. `beans query` runs GraphQL
  with filters and selects only the fields wanted, and `beans show` takes several ids at once.
- **Claiming.** Absent. There is no assignee or owner field and no claim command. Two sessions avoid overwriting each
  other with an etag: `beans show --etag-only`, then `beans update --if-match`, which fails on a conflict (an optional
  `beans.require_if_match` makes it mandatory). Nothing stops two sessions from *starting* the same bean.
- **Recording while working.** Append or replace in the body (`--body-append`, `--body-replace-old` with
  `--body-replace-new`, the text must match exactly once), tick checklist items (`- [ ]` to `- [x]`), all applied in one
  mutation under one etag. The generated rules ask for a `## Summary of Changes` section on completion and
  `## Reasons for Scrapping` on scrapping.
- **Finishing.** Set the status to `completed` or `scrapped`, then `beans archive` when someone asks. Nothing verifies
  that the work was done.
- **Context cost.** `beans prime` prints the usage rules: use beans instead of a todo list, the status, type and
  priority lists, the command examples and the GraphQL filters. The README wires it to a Claude Code `SessionStart` and
  `PreCompact` hook, or to an OpenCode plugin. The current template carries no bean state, so a session still runs
  `list --ready`; the cost per session is that prompt plus one command. Every command takes `--json`, and the CLI has
  no MCP server (a third-party VS Code extension adds MCP tools).

**What it checks.** `beans check` (with `--json` and `--fix`) validates the config (colors, default type, effort), then
link integrity: links to a missing bean, self-references, and cycles in parent, blocking and blocked_by. `--fix`
removes broken links and self-references and says that a cycle needs a person. It exits 1. It does not check id
uniqueness or gaps, does not trace code or tests to beans (the only link is the advice to put bean ids in commit
messages), and cannot check immutability because there is no approval. Enforcement is a command a person or an agent
runs; no hook was found that runs it.

## Where it overlaps dq-design

| Concern | beans | dq-design |
|---|---|---|
| Unit of work | a bean, one Markdown file with frontmatter | implementation item (`XX-In`), plus decisions, questions, research and changes |
| Ids | random NanoID with a configurable prefix, in the filename | subsystem prefix and sequential number (`MI-D2`) |
| Statuses | five fixed statuses, one axis for every bean | a status word per kind, each playing a fixed role (`MI-D3`, `MC-D3`) |
| Blockers | `blocking`/`blocked_by`, resolved by the blocker's status, inherited down the parent chain | `Depends on items` and a hand-kept `Blocked By` (`MI-D4`) |
| Ready work | `list --ready` and `--is-blocked`, `--json` | a `grep` over `Summary:` lines (documented in CLAUDE.md) |
| Hierarchy | one parent, type-constrained | layer and subsystem folders (`MI-D1`) |
| Storage | Markdown and frontmatter in git, committed with the code | Markdown in git, reviewed in diffs, fixed grammar (`MI-D5`) |
| Checks | `check`: broken links, self-links, cycles; `--fix` for the first two | `check --strict` findings (`CX-D1`, `CX-D2`) |
| Old work | `archive` into `.beans/archive/`, still queryable | `history/` registered but not counted (`MI-D1`) |
| Document | `roadmap`, Markdown or `--json` | `STATUS.md`, the HTML page, JSON (`OV-D1`) |
| Notes while working | body append and replace, checklists | Evidence, Deliverables, free text (`MI-D5`) |

The difference that matters most: beans tracks *work* for an agent; dq-design tracks a *design* and the work that
follows from it. beans has no decision, question, research topic, change or approval, so most of dq-design has no
counterpart and no approval row is invented here. The overlap is the implementation item, and there beans is further
ahead at letting a command read and write it.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **`check --fix` for the findings with exactly one right answer.** beans' `--fix` removes broken links and
   self-references and leaves cycles to a person, naming what it did. dq-design has the same set: a finished id in
   `Blocked By`, `blocked` with an empty list, a Coverage row out of step. Such an entry cannot reach a commit
   (`blocked-by-finished` fails `check --strict`), but clearing it is a hand edit of a Summary line, a Coverage table
   and sometimes the finished item's own line. A `--fix` that rewrote only those, never a decision, and reported what
   it left, would save the multi-file ritual in CLAUDE.md. It would change `TC-D2` (check writes nothing) and add a
   fixable flag to the kinds in `CX-D1` and `CX-D2`. This is the `doctor --fix` candidate of `MI-R1`, with a working
   example of how narrow the write can be kept.
2. **An `archive` command that moves finished items into `history/`.** dq-design already registers `history/` and stops
   counting it (`MI-D1`), but nothing ever moves an item there, so done items stay in the file agents read. beans shows
   the shape: one command, applied to the items whose status is terminal, keeping the id and the links, still readable
   and still queried, and reversible. A `dq-design archive` would change `TC-D59` (the command list) and use `MI-D1`;
   the ids stay resolvable because nothing is renumbered (`MI-D2`).
3. **A primer generated from the tool's own grammar.** `beans prime` prints the rules, statuses, types and command
   examples from the same source as the parser, so the instructions cannot drift from the release. In dq-design each
   project copies those rules into its CLAUDE.md by hand, and the `grep` recipes and status tables there can fall
   behind a release that adds a kind or a status word. A snippet generated by `init` and refreshed by `build`, from
   the fixed grammar (`MI-D5`) and the settings (`MC`), would keep a project in step with the release it pins. It
   would change `TC-D3`, and the rules themselves would stay hand-written. Unlike the `prime` candidate in `MI-R1`,
   this carries rules, not state.
4. **A roadmap for open work, separate from the counts.** `beans roadmap` groups milestone > epic > item, drops
   archived items unless `--include-done`, links each id to its file, and has `--json`. dq-design's `STATUS.md` counts
   by kind and lists changes; the HTML page ranks blockers, but nothing gives one ordered "what is next" per
   subsystem. A per-subsystem roadmap in the build order, filtered by blockers, would be one more page from data
   `build` already has. It would change `OV-D1` and extend `OV-D13`; the milestone and epic hierarchy itself does not
   come with it (see "What does not fit").
5. **Filters and `--json` on the query for ready work.** `beans list` filters by status, exclusion, type, priority, tag,
   parent and blocking, and every command takes `--json`, so an agent asks for the ids it needs rather than a file.
   dq-design's answer is the `grep` over `Summary:` lines in CLAUDE.md. A `ready` (and `blocked`) command with filters
   by subsystem and layer and `--json` would answer the same question in one call, as the `ready` candidate in
   `MI-R1` proposed. It would change `TC-D59`; if both items are taken up, they share one change.
6. **A rewrite that refuses an ambiguous edit.** `beans update --body-replace-old` errors when the text is absent or
   matches more than once, and the etag with `--if-match` fails a stale write instead of overwriting it. dq-design has
   no writer today, so this only matters once a `--fix` or an `archive` writes. It would then belong beside `TC-D2`,
   whose rule that `check` writes nothing is the reason the question has not come up.

## What does not fit

- **A single-parent type hierarchy (milestone > epic > feature > task).** dq-design's grouping is the layer and
  subsystem folder, described once in the README (`MI-D1`, `MI-D5`); a second hierarchy inside items would duplicate
  it, and `Spawned:` (`MI-D10`) already records where work came from.
- **Priorities.** dq-design orders work by blockers and by the design; `critical` to `deferred` would duplicate what a
  change or a decision already says, and `deferred` exists as a status role (`MI-D3`). Worth revisiting only with
  tracker sync.
- **Random hash ids.** They solve concurrent creation at the cost of ids people can say and remember; dq-design's
  sequential ids are what make `id-gap` and a duplicate meaningful (`MI-D2`), and two branches taking the same next
  number are caught after the merge.
- **Hardcoded statuses and types.** beans removed configurable statuses to keep its prompt simple. dq-design must let a
  project write its own words while the roles stay fixed (`MI-D3`, `MC-D3`).
- **Checklists as the definition of done.** beans treats `- [ ]` in the body as the progress record and asks the agent
  to tick them. In dq-design the item's status and Evidence are the record (`MI-D4`); done-ness must not depend on
  boxes nothing reads.
- **The TUI, the local web server and the in-repo agent orchestrator.** A second UI and a server are a service to run
  and a second source of writes. dq-design is one dependency and no network (`TR-D13`, `CX-D7`), and the beans author
  is now removing the orchestrator for making the tool too large a part of the work.

## Not verified

- The release and activity figures move: v0.4.2 is the latest release (2026-03-10), but `main` (last push 2026-04-06)
  carries an unreleased web UI and agent orchestration that the author's June 2026 post says he is pulling out. Which
  of those features ships, and in what form, was not established.
- beans has no documentation site in the pages read; the sources are the README and the source tree. The DeepWiki pages
  dated 2026-01-10 describe an older version: they give the default id length as six characters, while
  `pkg/config/config.go` and `.beans.yml` default to four. The source was used.
- The prompt template names `ready`, `next` and `start` commands; only `list --ready` is registered in
  `internal/commands/register.go`. Whether `next` and `start` exist in the web UI binary was not established, and
  `serve` and `tui` are now deprecated placeholders pointing at separate binaries.
- Whether `beans check` runs in CI: `.github/workflows/test.yml` was seen as a badge only, not read.
- Which engine backs full-text search, and where its index lives: a DeepWiki page names Bleve and `.beans/.index/`,
  while the repository's `.beans/.gitignore` names only `.worktrees/` and `.conversations/`.
- The VS Code extension at `selfagency/beans-vscode` is MIT and under a different owner from the Apache-2.0 CLI; whether
  it is official was not established.
- A bean body has no fixed sections. The example read (`beans-8olg`) uses `## Summary`, `## Requirements`, `## Notes`,
  but nothing enforces that shape and no claim is made about other beans.

## Sources

- https://github.com/hmans/beans (README, repository metadata, licence, command list)
- https://github.com/hmans/beans/releases/tag/v0.4.2 (release notes, 2026-03-10)
- `internal/commands/`: `register.go`, `list.go`, `create.go`, `update.go`, `check.go`, `archive.go`, `init.go`,
  `prime.go`, `prompt.tmpl`, `roadmap.go`, `roadmap.tmpl` (read at `main`, 2026-12-07)
- `pkg/bean/bean.go`, `pkg/bean/id.go`, `pkg/beancore/links.go`, `pkg/config/config.go`
- `.beans.yml`, `.beans/.gitignore`, `.beans/beans-8olg--add-unblocked-filter-to-find-actionable-beans.md`
- https://www.hmans.dev/blog/beans-update (2026-06-10)
- DeepWiki, `hmans/beans`: "Overview", "Key Features", "Getting Started", "Bean Structure", "Claude Code
  Integration", "Roadmap Generation" (dated 2026-01-10, read as search excerpts only)
- https://beans.self.agency/ and https://github.com/selfagency/beans-vscode (third-party VS Code extension)
