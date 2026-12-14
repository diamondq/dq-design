# MI-R9 What dq-design can learn from git issue

Findings for `XX-Rn`, gathered on 2026-12-07 from the Allra-Fintech `git-issue` repository (README, `AGENTS.md`, the
command and package sources, releases and issue tracker; sources at the end). Nothing here is decided: each idea is
only a candidate, and none has become a change. It is an `MI-` item because the overlap is the implementation-item
half — one record per unit of work, an id, a status, and the command that finishes it — which is where C18 puts a task
tracker.

## What git issue is

`git issue` is the gloss C18 gave this tool; the product is **git-issue** by Allra-Fintech, installed as the command
`gi`. It describes itself as "a lightweight CLI tool for managing issues as Markdown files in your git repository,
giving AI agents and developers direct access to issue context without external integrations". Its README closes by
calling itself a complement to a full tracker: "consider using this as a synced cache for AI context rather than the
source of truth". It is deliberately tiny — nine commands, no server, no database, no network.

- **Written in and shipped as.** Go (Go 1.21 or later to build), a single static binary per platform, downloaded from
  the releases page or built with `go install github.com/Allra-Fintech/git-issue/cmd/gi@latest`. Four direct
  dependencies: Cobra, `yaml.v3`, `fatih/color`, `tablewriter`. Its own `CLAUDE.md` says Windows is not currently
  supported.
- **Licence.** MIT.
- **Maturity.** Eight releases, v1.0.0 on 2025-11-14 to v1.0.7 on 2026-02-06 (latest); 48 commits, 11 stars, 4 forks,
  0 open issues on the day read. One maintainer (`JonghunYu`) carries nearly all commits, with one outside
  contributor and some commits co-authored by Claude. There is a CI workflow and a lint configuration, and a
  `Goreleaser`-style asset set on each release.
- **What adopting it would cost dq-design.** A Go binary beside Python and a second tool to keep in step — a second
  ledger, which is the real cost, not a runtime dependency (`TR-D13`). No service, database, network call or build
  step: it reads files in the working tree. It also cannot run on Windows, where dq-design is developed.
- **Items.** One Markdown file per issue with YAML frontmatter and a body: `id`, `assignee`, `labels`, `created`,
  `updated`, then a `# Title` heading (the title lives in the heading, not the frontmatter) and free Markdown sections.
  `gi init` writes a `.issues/template.md` with Description, Requirements and Success Criteria, and `gi create` copies
  that body into the new issue.
- **Ids.** Zero-padded three-digit sequential numbers (`001`), taken from `.issues/.counter`, which holds the next
  number. Allocation loops forward while an id already exists in either folder, so a reset counter cannot reuse one.
  The number is in the file name with a slug from the title (`001-user-auth-bug.md`), which is how everything finds an
  issue: `FindIssueFile` matches the `001-` prefix in `open/` then `closed/`. There is no id in the file's contents
  beyond the frontmatter copy, and no gap or duplicate check.
- **Statuses.** Two, `open` and `closed`, and they are the directory: `.issues/open/` and `.issues/closed/`. Status is
  explicitly *not* a frontmatter field (the template and the docs both say so), so a file cannot be in a state
  different from the folder it sits in. Closing is `os.Rename` between the folders plus a new `updated` timestamp.
- **Dependencies and blockers.** Absent. An issue has no field for another issue, no link type, no readiness and no
  ordering. Two issues relate only by a person writing "#005" in the text.
- **Approval and immutability.** Absent. Nothing marks an issue as settled or protected; every file is editable in
  `$EDITOR` (`gi edit`) and the tool rewrites the frontmatter on every change.
- **Where the truth lives.** Markdown files in `.issues/` in the working tree, meant to be committed and reviewed in
  diffs. There is no ref, no index and no cache, so the history of an issue is the git history of its file.

- **How an agent uses it.** It reads the files directly. The README and the snippet `gi init` prints tell an agent to
  glob `.issues/open/001-*.md` (or `closed/`) for a referenced id, read the whole file, parse the frontmatter, and
  use `gi create` rather than writing a file by hand. Finding work is `gi list` (open by default, `--all` to include
  closed, filters for assignee, label and status) or `gi search <text>` over title and body; there is no `ready`,
  `next` or `blocked`, because there is nothing to be blocked by. Claiming is absent: an `assignee` string is set at
  creation (`gi create ... --assignee name`) or by editing the file, with no exclusion and no notion that someone
  holds the work. Recording what was found means editing the Markdown body. Finishing is `gi close <id>`, which
  refuses an issue that is already closed, moves the file, bumps `updated`, and with `--commit` runs `git add .issues`
  and `git commit -m "Close issue #001"`. Cost per session: one file read or one command. There is no MCP server, no
  `--json`, and no machine-readable output — every listing is a coloured table — so an agent either reads files or
  parses human text.
- **What it checks, and how.** None of the four: no link integrity, no id uniqueness beyond the allocator, no
  traceability from code or tests, no immutability. There is no `validate`, no hook, no CI step for the issues (the
  workflow builds and tests the Go code). The only enforcement is at write time in the command being run: `close`
  refuses an already-closed issue, `close`/`open` refuse an issue in the wrong folder, the parser refuses a file with
  no frontmatter or no `# ` title, and `ListIssues` **skips** a file it cannot parse — a malformed issue silently
  disappears from `list` and `search` instead of being reported. Everything else is convention, stated in the agent
  snippet ("Never create issue files directly") and not enforced anywhere.

## Where it overlaps dq-design

| Concern | git issue | dq-design |
|---|---|---|
| Unit of work | one Markdown file per issue, id in the file name | implementation item as a heading in the subsystem's `implementation.md` (`MI-D4`) |
| Why the work exists | the issue body only; no rationale record | the design: decisions, questions, changes (`MI-D6`) |
| Ids | zero-padded sequence from a `.counter` file, in the file name | subsystem prefix plus a sequential number in the heading, never reused (`MI-D2`) |
| Id gaps and duplicates | none checked; the allocator skips existing ids | reported as findings (`MI-D2`, `CX-D1`) |
| Statuses | `open`/`closed`, from the directory | fixed status roles mapped from a project's words (`MI-D3`, `MC-D3`) |
| Blockers | absent | `Depends on items` and a hand-kept `Blocked By` (`MI-D4`) |
| Ready work | absent; `gi list` is every open issue | a `grep` over `Summary:` lines (CLAUDE.md) |
| Claiming | free-text `assignee` at create; no claim, no exclusion | absent |
| Labels and ownership | `labels` list and `assignee` string in frontmatter | absent (subsystem and layer are the grouping) |
| Storage and review | Markdown in `.issues/`, reviewed in git diffs | Markdown under `design/`, reviewed in git diffs (`MI-D1`) |
| Locating one record | the id is in the path, so a glob finds it | the id is a heading or bullet in one file per subsystem (`MI-D1`, `MI-D2`) |
| Human approval | absent | approved status tags and the approval guard (`CX-D3`) |
| Traceability | absent | source scan, test-name rule, Coverage (`CS-D8`) |
| Checks | none; unparsable files skipped silently | finding kinds and `check --strict` (`CX-D1`, `CX-D2`) |
| Overview | `gi list`, a colour table; no summary page | `STATUS.md`, HTML page, JSON (`OV-D1`, `OV-D2`) |
| Changes | absent; a request is just an issue | change files (`MI-D6`) |
| Old work | every closed issue stays in `closed/`; no archive | statuses, `history/` (`MI-D1`) |

The difference that matters most: git issue tracks *work items and nothing else*, and only two states of them. It has
no rationale, no decision, no approval, no dependency and no check, so most of dq-design has no counterpart. What it
does have is a very small surface an agent can hold in one reading, and a finish command that cannot leave an item in
two states at once.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is. The honest summary: git issue is small enough that its
lessons are mostly about *one step* being one command.

1. **Finishing an item as one command that refuses a half-done state.** `gi close 001` loads the issue, refuses
   "already closed", moves it to the other folder, stamps `updated`, and optionally commits. In dq-design, finishing
   an item is the multi-file ritual CLAUDE.md describes: set the `Summary:` status to `done`, fill in Evidence, update
   the Coverage row, remove the id from every waiting item's `Blocked By` and flip those from `blocked` to `todo`.
   A `dq-design done XX-In` that does only the mechanical parts — after refusing while Evidence is empty, the same
   way `close` refuses a closed issue — would remove the step where a person forgets one of the five. It needs a new
   command (`TC-D59`), the existing item line and its fields (`MI-D4`, `MI-D5`), and the `blocked-by-finished` finding
   as the backstop (`CX-D1`). The `settle` idea in `research/MI-R3-backlog-md.md` (idea 1) is the same shape for questions;
   this one is for items.

2. **A "next free id" answer instead of an eyeballed number.** git issue never asks a person for a number: the
   allocator reads `.counter`, skips any id already present in either folder, and writes the next one. In dq-design an
   agent picks the next number per subsystem by reading the file, and two branches can pick the same one; only a
   duplicate is caught before the merge. A `dq-design next-id MI` could answer it in one call. The counter *file* is
   the part not to copy — it lives in the tree, so two branches that both create an item merge-conflict on it (the
   project's own history shows an id 018 being reworked, and a commit titled "remove atomic increment"), and every
   branch would bump it. Deriving the answer from the tree that `build` already parses avoids the file entirely. New
   command over the ids in `MI-D2`.

3. **A text search that respects the same filters as the listing.** `gi search <text>` matches title and body,
   case-insensitively, and takes `--status`, `--assignee` and `--label`. dq-design has no search at all: agents
   `grep` the docs tree, which matches a word anywhere in prose and cannot be limited to open items or one layer.
   A `dq-design find <text>` over the parsed tree — items, decisions, questions, research and changes, with the
   subsystem and status as filters — would answer "what already says this?" before an agent writes a new record. New
   command; it reads the model that `build` already produces and needs no field.

4. **`init` prints the agent snippet instead of only writing files.** `gi init` creates the folders and then prints a
   ready-to-paste block for `CLAUDE.md`/`AGENTS.md` — where issues live, the glob for an id, and "always use
   `gi create`, never write the file yourself". dq-design's `init` (`TC-D3`) writes a config and a starter tree and
   leaves the working rules to be copied by hand, so a project drifts from the release it pins. The lesson is only
   the *moment*: the first run is when a person is willing to paste something. It is the same idea as Backlog.md's
   generated instructions (`research/MI-R3-backlog-md.md`, idea 2), which goes further by versioning the snippet and checking
   it is current; if that is taken up, git issue adds nothing on top.

## What does not fit

- **Status as the directory.** Elegant and impossible to contradict, but dq-design's status words are roles read from
  a tag (`MI-D3`, `MC-D3`) and a record keeps its status when retired: a superseded decision, a dropped item and a
  done item all stay in the same file next to the live ones. Moving a file between folders would also rewrite the
  paths that `history/` and the HTML anchors depend on (`MI-D1`, `OV-D1`), and it would make the approval guard
  (`CX-D3`) see a delete and an add instead of a status change.
- **One file per item, with the id in the name.** It gives git issue the one thing dq-design lacks — an O(1) path from
  an id to its record — but `MI-D1` puts all of a subsystem's items in one `implementation.md`, and `MI-D5` fixes its
  sections and fields. Splitting the items into files would be a different model, not a setting.
- **A template file that defines a record's shape.** `.issues/template.md` is parsed at create time, so a repository
  can change what a new issue contains without changing the tool. That is the opposite of `MI-D5`, which keeps the
  item grammar hard-coded on purpose so every project's items can be checked the same way.
- **An `updated` timestamp written by the tool on every change.** dq-design writes dates only where a person decided
  something (an approval) and otherwise leaves history to git; `check` writes nothing (`TC-D2`), so a "last touched"
  field would only ever be stale or a second truth beside `git log`.
- **`--commit` on a status change.** git issue runs `git add .issues` and `git commit -m "Close issue #001"` for you.
  dq-design's rules keep commits with the person (signed, and often several sessions in flight), and `check` writes
  nothing (`TC-D2`).
- **A free-text assignee as the answer to parallel sessions.** `assignee` is a string set at creation with no claim
  and no exclusion, so it records ownership but does not prevent two sessions taking the same issue. That is below
  what Beads already offers (`MI-R1`, idea 4), and it is why the claiming row above stays empty on dq-design's side.
- **Skipping a record it cannot parse.** `ListIssues` drops a file with broken frontmatter from every listing, so the
  issue vanishes rather than failing loudly. dq-design's checks report instead of skipping (`CX-D1`); nothing to take.
- **No machine-readable output.** Every listing is a coloured table with no `--json`. dq-design already renders JSON
  (`OV-D2`); a command added for agents (ideas 1 to 3) must print JSON, not a table.

## Not verified

- Which product C18 meant. Three tools are called "git issue": this one, `steviee/git-issues` (the separate tool already
  researched, command `issues`), and a `git issue` command under `signadot/tony-format` that stores issues in git
  refs. C18's description — "small Go CLI", `.issues/open/` and `.issues/closed/` — matches only Allra-Fintech's, so
  that reading was used.
- The full command set. The README's table omits `view` and `completion`, which exist in the source and the release
  notes; the code was read for `init`, `create` (through the storage layer), `list`, `search` and `close` only.
- How `gi create` behaves on a title that slugs to nothing, or on a duplicate title. Neither is described and the
  command source was not read.
- Whether `.issues/` is meant to be committed in the tool's own repository. The README calls issues "version
  controlled" and `.gitignore` does not exclude `.issues`, but the repository's `CLAUDE.md` says the folder is "NOT in
  version control for this repo". The README and `.gitignore` reading was used; it does not change any idea here.
- Release dates. GitHub prints no year for dates in the current year; 2026-02-06 comes from the commits page, which
  does name the year. Star, fork, commit and open-issue counts are the repository page on 2026-12-07.
- The license file itself was not read; MIT comes from the repository's licence badge and the README's licence line.
- Whether a malformed issue is ever reported anywhere (a `doctor`, a lint target, a CI job). None was found in the
  pages read; the silent skip is what the code does.

## Sources

- https://github.com/Allra-Fintech/git-issue (README, licence badge, repository counts, file tree)
- `AGENTS.md` at the repository root (also served as `CLAUDE.md`: the issue format, the status-not-a-field note, the
  "not in version control" line, the Windows limitation)
- https://github.com/Allra-Fintech/git-issue/releases and `/commits/develop` (version history and dates, the 48 commits,
  the "remove atomic increment" and "close 018" commits)
- `pkg/issue.go` (the frontmatter fields: no status, no dependencies, no dates beyond `created`/`updated`)
- `pkg/storage.go` (`InitializeRepo` and the template body, `.counter`, `GetNextID` skipping existing ids, folder
  moves, `FindIssueFile` by id prefix, `ListIssues` skipping unparsable files)
- `pkg/parser.go` (frontmatter split, title from the first `# ` heading, slug generation, three-digit `FormatID`)
- `cmd/init.go` (what `init` creates, the agent snippet it prints), `cmd/list.go` and `cmd/search.go` (filters and the
  coloured table, no JSON), `cmd/close.go` (the move, the `--commit` behaviour), `cmd/root.go` (the `gi` command,
  `--version`)
- https://github.com/Allra-Fintech/git-issue/issues (0 open issues on 2026-12-07)
