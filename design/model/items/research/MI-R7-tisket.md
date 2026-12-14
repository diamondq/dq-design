# MI-R7 What dq-design can learn from tisket

Findings for `XX-Rn`, gathered on 2026-12-07 from the tisket repository's README and bundled documentation (sources at
the end). Nothing here is decided: each idea is only a candidate, and none has become a change. It is an `MI-` item
because the overlap is implementation items and their blockers; tisket has no unit for a decision, an approval or a
research topic, so the overview and check overlaps are small.

## What tisket is

Tisket describes itself as "a plaintext, git-tracked issue tracker". Its claim is that issue data should not live on
another company's server: "The issues and the code are in the same tree. One branch holds both the fix and the issue
state change." It needs no account, API token or webhook, works offline, and an agent works with issues as ordinary file
reads and writes rather than API calls.

- **Licence.** MIT, "Copyright (c) 2026 Cody Hanson"; Cargo.toml declares `license = "MIT"` and GitHub reports an MIT
  licence, so nothing blocks taking the ideas (copying code into an Apache 2.0 project, `TR-D3`, would still need care).
- **Written in.** Rust, edition 2024, Rust 1.88 or newer. The dependencies that matter are `clap` (command line),
  `rmcp` 3 with `tokio` and `axum` (the MCP server), `gix` (git branch reading), `mdstore-core` (the frontmatter store)
  and `ratatui` (an optional terminal UI).
- **Maturity.** The repository was created 2026-05-04; the last push is 2026-12-02, with 171 commits, 2 stars, 0 forks,
  3 open issues and 3 open pull requests. The current version is 0.2.6, so pre-1.0, by a single author. It dogfoods
  itself: its own repository carries `.tisket/default/` with open and closed issues.
- **Distribution.** Precompiled archives for macOS and Linux, a Homebrew tap, crates.io, PyPI (for `uv tool install`),
  an npm wrapper and a `.deb`. The README says there is no Windows build.
- **What adopting it would cost dq-design.** A second runtime and a second item directory beside the design tree: no
  service, no database and no network except `tisket store sync`. Adopting tisket as the place work lives would duplicate
  the implementation-item half of the design and add nothing for decisions, approvals or traceability. Reading its ideas
  costs nothing.

### What it models

- **Units.** An *issue* is one Markdown file. A *project* is a subdirectory of `.tisket/` that holds a `project.yml`; a
  repository starts with a `default` project. An *epic* is not a type: it is an ordinary issue with `children`.
- **Ids.** The filename stem is the id: a random 4-character `[a-z0-9]` prefix, a hyphen, and a slug made from the title
  (`ab12-fix-the-widget.md`). The prefix is checked against every existing prefix in the repository. A slug must be
  unique across all projects, and the prefix does not rescue a duplicate. Every command accepts the full id, the
  4-character prefix or the slug, and an ambiguous match is an error.
- **Fields.** `title`, `status`, `priority` (the convention is 1 urgent to 4 low), `assignee`, `due_date`, `labels`,
  `depends_on`, `children`, `created`, `updated`, and a free `tags` mapping. A frontmatter key tisket does not model is
  kept when the file is edited.
- **Statuses.** `discovery`, `todo`, `in_progress`, `blocked`, `paused`, and the terminal `done` and `cancelled`;
  `backlog` is read as `todo`. `blocked` means an external dependency has stopped the work, `paused` means someone
  suspended it on purpose.
- **Open and closed.** The directory records it: closing moves the file to `<project>/.closed/`. The status field is
  independent, and tisket does not check that a closed issue has a terminal status or an open one an active status.
  `issue close` accepts any status, defaults to `done`, and `issue edit` refuses a closed issue until it is reopened.
- **Dependencies.** `depends_on` lists issues that must close first. `children` is containment (the epic list), may
  cross trackers as `alias:id` when `stores.yml` declares the alias, and is explicitly not blocking. There are no other
  link types, no priorities of links and no computed readiness.
- **Approval and immutability.** Absent. There is no approval, no record of who decided anything, and no guarded text;
  every field is rewritten by `issue edit`. The only refusals are editing a closed issue and a second `tisket init`.
- **Where the truth lives.** Files in the repository at `.tisket/<project>/<id>.md`, with closed issues under
  `.closed/`; `tisket.yml` sets the directory, `stores.yml` declares other trackers, and `~/.config/tisket/config.yml`
  holds a fallback root. Git operations do the syncing. There is no database and no SaaS.
- **Absent.** No unit for a decision, a question, a change, a research topic, an approval or a rationale; no owner in a
  workflow sense beyond the free `assignee`; no evidence field; no link from code or tests back to an issue.

### How an agent uses it

- **Finding work.** `tisket issue list` lists open issues with filters for project, status, assignee and label, plus
  repeatable `--where namespace:value` selectors over labels, status, project or a tag, and `--format json`. `search`
  matches a regular expression against frontmatter fields only, never the body, and reports which fields matched. There
  is no `ready` command and no topological order: the documentation says "tisket does not enforce readiness or exclusive
  ownership", and the harness must check dependencies, ownership and whether a block or pause has cleared.
- **Claiming.** There is no claim command, no lease and no lock. An agent sets `assignee` and/or the status
  `in_progress`; the documentation's pickup recipe is to check the status, check `depends_on` by hand, set
  `in_progress`, commit that on the main branch, then create a worktree.
- **Recording what it found.** A `## Scratch Notes` section at the end of the file, below the body, with
  `scratch append`, `read`, `write` and `clear`. The body is what the work is; the notes are the progress of the work,
  and appending never changes the body.
- **Finishing.** `issue close` moves the file into `.closed/` and sets a status; `reopen` moves it back.
- **Context cost.** One command's output for a CLI read; the read-only MCP server offers four tools
  (`tisket_list_issues`, `tisket_read_issue`, `tisket_rollup`, `tisket_check`) and adds only `tisket_append_scratch` with
  `--access read-write`. `--format json` and `--field <field>` serve scripts, `tisket docs` prints bundled pages, and
  `tisket prime` prints a short "what tisket is and how to use it" primer whose output depends only on the binary
  version and needs no tracker.

### What it checks, and how

`tisket check` exits non-zero for: a `depends_on` or `children` entry that names another tracker where no issue exists;
a declared tracker that is unavailable; a cycle in an epic's children; a file that cannot be read; and, in a
`shared: true` tracker, a clone that cannot reach a dependency. It explicitly does **not** report a missing issue id in
the same tracker, and there is no check that the status and the open/closed directory agree. Id uniqueness is enforced
only when an issue is created (a duplicate slug is refused); the random prefixes make numbering gaps meaningless.
Nothing checks links from code or tests, and nothing guards accepted text from change. Enforcement is a command the user
or agent chooses to run: `tisket hooks setup` exists in the CLI but is "not yet implemented", and the repository's own
CI workflows read (verify and gate) run fmt, clippy, tests, missouri and gaff, with no `tisket check` step.

## Where it overlaps dq-design

| Concern | tisket | dq-design |
|---|---|---|
| Unit of work | issue file in `.tisket/`; an epic is an issue with `children` | implementation item (`XX-In`); also decisions, questions, research and changes (`MI-D2`) |
| Why the work exists | not modelled beyond the body | the design: changes, decisions and questions (`MI-D6`) |
| Ids | random 4-character prefix + title slug, resolved by full id, prefix or slug | subsystem prefix + sequential number, never renumbered or reused (`MI-D2`) |
| Statuses | seven fixed words; open/closed held by the directory, not the status | todo, blocked, in progress, done, dropped; `done` is one field (`MI-D4`) |
| Blockers | `depends_on` list, not enforced or resolved | hand-kept `Blocked By` with `Depends on items` as the permanent record (`MI-D4`) |
| Ready work | status and `--where` filters; readiness is the harness's job | a `grep` over `Summary:` lines (documented in CLAUDE.md) |
| Containment | `children` with a "0/2 done" rollup, may cross trackers | a change's `Spawned:` (`MI-D10`); subsystem folders (`MI-D1`) |
| Storage | Markdown with YAML frontmatter in the repository | Markdown in the repository, reviewed in diffs (`MI-D1`) |
| Work in progress | `## Scratch Notes`, appended without touching the body | `Evidence` once done; field names fixed (`MI-D5`) |
| State across branches | divergence marker and per-branch field list | nothing; the approval guard compares only with HEAD (`CX-D3`) |
| Checks | `tisket check`: cross-tracker links, child cycles, unreadable files | cross-file checks and id gaps (`CX-D1`), findings ratchet (`CR-D2`) |
| Traceability from code | none | decision ids in source and tests (`CS-D8`) |
| Overview | `issue list`, `issue show`, per-epic child rollup | `STATUS.md`, HTML and JSON (`OV-D1`) |
| Changes | none | changes with `Spawned:` and `Outcome:` (`MI-D6`, `MI-D9`) |

The difference that matters most: tisket tracks *the work and its local state*; dq-design tracks *why the work exists*
and checks that work and code agree with it. Because tisket has no decision, it has no approval row here at all.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **One-call lookup of an id's file and a single field.** `tisket issue path <ID>` prints the file path "for use in a
   script", and `issue show <ID> --field status` prints one value with no formatting. A dq-design agent currently greps
   for an id to find the file and parses prose to learn a status. `dq-design show example-XX-D5 --field status` and a path
   lookup would read what `build` already parses and write nothing (`TC-D2`). It changes the fixed command set
   (`TC-D59`), so it is a change, but a small one and the best fit here.
2. **Divergence between branches, marked where the item is shown.** Tisket reads the same issue file from local and
   remote-tracking branches, compares `title`, `status`, `priority`, `assignee`, `due_date`, `labels` and `depends_on`
   field by field, adds a `*` after the status in the list, and names the differing branches and fields in `show`. It is
   read-only and "only reads and never blocks". dq-design has the identical hazard: an item can be `in progress` on two
   branches, and two branches can both take the next number of a subsystem. The approval guard only compares with HEAD
   (`CX-D3`), so the other branch is invisible. A new finding kind (registered in `CX-D1`) or a line on the item page
   (`OV-D1`) would close the gap; the mechanism to copy is the limited field comparison, not a full text diff.
3. **A done count for a change's spawned work.** `issue show` on an epic prints each child's status and `0/2 done`.
   dq-design already lists a change's `Spawned:` ids and already knows each one's state (`MI-D10`); the count is
   display only and would extend the change pages in the overview (`OV-D1`). No new data, no new check, so it fits
   without a design change beyond the page.
4. **A notes section on an item, appended without rewriting the body.** `## Scratch Notes` is separate from the issue
   description and has append, read and clear operations, and the MCP server's single write permission is to append
   there. In dq-design an item has `Evidence` only when it is done and its field names are fixed (`MI-D5`), so findings
   made mid-item go into `design.md` or the commit. A short append-only notes section would touch `MI-D4` and `MI-D5`;
   it is a change. (The Beads and Task Master readings reached the same idea from `bd` memories and `update-subtask`.)
5. **A commitment-free session primer.** `tisket prime` prints what the tool is and how to use it; its output depends
   only on the binary version, it works outside a tracker, and "policy about when to use tisket belongs to the caller".
   A `prime` shaped that way would give each project the working rules of the release it pins, instead of copying them
   into `CLAUDE.md` by hand. It touches the command set (`TC-D59`) and what `init` emits (`TC-D3`); the version-only
   property is what makes it safe to cache.
6. **Declared prefixes for ids that belong to another project.** Tisket only treats the text before the first colon as a
   tracker alias when `stores.yml` declares it, so an ordinary `x: y` keeps its old meaning, and `check` then verifies
   the aliased link. dq-design silently skips a foreign prefix: the README says healthly's ids are skipped because
   their prefixes are not in the tables. That makes a citation to another project's decision unverifiable. A list of
   declared external prefixes in `dq-design.toml`, checked like any other link (a new setting and a finding kind under
   `CX-D1`), would turn a silent skip into a checked reference. This is related to the deferred tracker questions
   `MI-Q1` and `MI-Q2`, but it is not an import.
7. **A status word for work suspended on purpose.** Tisket separates `blocked` (an external dependency) from `paused`
   (a deliberate stop) and lets a harness treat both as candidates to inspect. dq-design's `blocked` always names an id
   in `Blocked By` (`MI-D4`), and a deliberately parked item has to be `dropped` or left `in progress`. A `paused`-like
   role would be a status word in `MC-D3` and a row in the item status table (`MI-D4`). Low fit: `blocked` with a
   reason in the text already covers most of it, and a new word invites agents to park work silently.

## What does not fit

- **Random prefix-plus-slug ids.** `ab12-fix-the-widget` exists to survive two sessions creating issues at once; it is
  unsayable compared with `MI-D4` and fights `MI-D2` ("never renumbered or reused"). dq-design's readable sequential
  ids are worth more, and a duplicate after a merge is already a problem.
- **Open/closed state kept by the directory.** Two sources for "is it done", with no check that the `.closed/` location
  and the `status` field agree. dq-design's `done` is one field (`MI-D4`), and `history/` is for superseded documents,
  not for finished work (`MI-D1`).
- **The MCP server.** `rmcp` plus `tokio` and `axum` is a long-running process and three more dependencies for reads a
  shell command answers (`TR-D13`). Its read-only-by-default rule is a sound principle if a server is ever built, but
  the server itself is not needed.
- **The terminal UI.** dq-design's reading surface is the HTML and Markdown overview (`OV-D1`); a TUI is a second
  renderer to keep in step.
- **Priorities, assignees and due dates.** Ordering comes from dependencies and from the design; a priority field was
  rejected in the Beads and Task Master readings. `assignee` without a claim, a lease or a check is decoration.
- **The `discovery` status.** An implementation item exists once the work is known; uncertainty belongs to questions and
  changes (`MI-D6`), not to a parked item.
- **Composed trackers and `store sync`.** A second tracker tree, a network fetch in the only network command, and an
  alias registry are for issues spread across repositories; dq-design's design tree is one tree and its checker never
  touches the network (`CX-D7`). Idea 6 takes the alias *rule* without taking the composition.
- **`issue search` as a regex over frontmatter.** Plain `grep` already answers it, and dq-design is not a search tool.
- **Epics as a second hierarchy.** Subsystem folders and a change's `Spawned:` already group work; a parent issue would
  duplicate the change and make `Blocked By` ambiguous.

## Not verified

- Whether `tisket check` reports a cycle in `depends_on` as well as in `children`; the pages read name only the children
  cycles, and the code was not read.
- Whether `issue create -d` refuses a dependency id that does not exist in the same tracker; only `check`'s scope is
  documented, and it excludes same-tracker ids.
- Whether `issue edit --title` renames the file and therefore changes the id. The id is the filename stem and the edit is
  documented as changing only the fields given, but no page says so directly.
- The exact text and length of `tisket prime`; the CLI reference says only that it depends on the binary version, and
  the source was not read.
- The PyPI and npm packages: the repository has `pyproject.toml` and `npm/`, and the install table calls them
  `uv tool install` and `npm install -g`; whether each ships or fetches the Rust binary was not read in full.
- Maturity counts (2 stars, 3 open issues, 171 commits, last push 2026-12-02) are as GitHub reported them on
  2026-12-07.
- The search-result pages that first identified the project (mcpmarket, unyly, agentery, docs.rs) were used only to find
  the repository, not for detail; a `tisket-writing` skill found in the results belongs to a different repository
  (`codelikecody`) and was not read.
- How the divergence marker behaves when an issue is open on one branch and closed on another: the documentation says
  the marker does not flag it, and the case was not tried.

## Sources

- https://github.com/cjohnhanson/tisket (README, repository page, topics, stars and issue counts) and the GitHub API
  metadata for the repository, read on 2026-12-07
- `docs/what-is-tisket.md`, `docs/file-format.md`, `docs/cli-reference.md`, `docs/workflow.md`,
  `docs/how-to-organize-dependencies-and-epics.md`, `docs/how-to-reconcile-worktree-state.md` at `main`, read on
  2026-12-07
- `Cargo.toml`, `LICENSE`, `.github/workflows/verify.yml`, `.github/workflows/gate.yml` at `main`
- Sample issues `.tisket/default/q7dm-issue-show-lists-origin-head-when-it-resolves-to-head.md` and
  `.tisket/default/niro-tisket-confinement-follow-ups-the-round-two-review-named.md` (tisket's own tracker)
- https://docs.rs/tisket/latest/tisket (crate page, version 0.2.6), read on 2026-12-07
