# OV-R1 What dq-design can learn from Log4brains

Findings for `XX-Rn`, gathered on 2026-12-07 from Log4brains' README, the ADRs it publishes about itself, the
TypeScript of its core and command-line packages, and its npm metadata (sources at the end). Nothing here is decided:
each idea is only a candidate, and none has become a change.

Subsystem: `OV` (overview). Log4brains is a decision-record tool, but what dq-design has not got and it has is the
reading side: a record that can be searched, opened one page at a time and read out of order, which is what the ideas
below would add to the overview (`OV-D1`) rather than to a check.

## What Log4brains is

Log4brains calls itself "a docs-as-code knowledge base for your development and infrastructure projects": decisions
are written as Markdown files in the repository, next to the code, and published as a static website. It is Apache 2.0
("Copyright (c) 2020 Thomas Vaillant"), written in TypeScript on Node, and runs as a Next.js application (React and
Material-UI) from a lerna monorepo of six packages: `cli`, `cli-common`, `core`, `global-cli`, `init` and `web`. Its
own ADRs are published with it, at `https://thomvaill.github.io/log4brains/adr/`.

- **Release and activity.** The npm package `log4brains` is at 1.1.0, published on 2024-12-17, and the last commit on
  `develop` is from the same day. The repository page showed 149 commits, 1.6k stars, 112 forks, 46 open issues and 11
  open pull requests, and no archive banner. So it is popular and has not moved for two years; 1.1.0 was mostly work to
  run on Node 18, 20 and 22.
- **Cost of adopting it.** A Node LTS release and a global `npm install`, or the Docker image; a build step
  (`log4brains build` writes `.log4brains/out`) whose output is published to GitHub/GitLab Pages or S3; and a second
  config file, `.log4brains.yml`. There is no service, database or network call once the package is installed.
  For dq-design that is a Node toolchain beside a Python package, which the one-dependency rule of `TR-D13` exists to
  avoid; taking the ideas below costs nothing.

### What it models

- **The record.** One Markdown file per decision in the ADR folder (`docs/adr` by default, set by
  `project.adrFolder`), with a `template.md`, an `index.md` (the knowledge base's hand-written home page) and a
  `README.md` beside it. The body follows MADR by default: Context and Problem Statement, Decision Drivers,
  Considered Options, Decision Outcome, Pros and Cons, Links.
- **Ids.** There is no number. The id is the file name without its extension, a slug built as `YYYYMMDD-title-slug`,
  optionally prefixed by a package name (`core/20201016-use-the-adr-slug-as-its-unique-id`). A record is cited by a
  Markdown link to its file, not by an id. Its own ADR of 2020-09-26 chose a number, and the one of 2020-10-16
  replaced it with the slug because two branches adding an ADR collided on the next number; both records are in its own
  log, one carrying the other's supersession.
- **Metadata.** A bullet list directly under the H1, read as `Key: value` up to the first `##`: `Status`, `Deciders`,
  `Date`, `Tags`, plus an optional `Technical Story` paragraph. `Date` is "when the decision was last updated" in the
  template and is parsed in `YYYY-MM-DD` or `DD/MM/YYYY` only (two formats hard-coded in `Adr.ts`).
- **Statuses.** Six words: `draft`, `proposed`, `rejected`, `accepted`, `deprecated` and `superseded`, the last
  written `superseded by [slug](file.md)` so the successor is in the status itself. A record with no `Status` line is
  treated as **accepted**, and one with a word outside the six is treated as **draft**: neither is reported.
- **Approval and immutability.** Approval is the `accepted` word; there is no separate approval date and no guard.
  "An ADR is immutable: only its status can change" is stated in prose on the knowledge base's home page and repeated
  in the README, and nothing checks it. Superseding is the one edit the tool helps with: the core's `supersedeAdr`
  rewrites the old record's status to point at the new one and adds a `Supersedes` line to the new one's `## Links`,
  and `adr new` offers it as a question once the title is known.
- **Dependencies and blockers.** Absent. The only relations are the free-text lines of `## Links` (`Supersedes`,
  `Refined by`, `Amended by`, a URL), each a label and a link taken as written.
- **Where the truth lives.** Markdown files in git, one per record, and `.log4brains.yml`. Git supplies the creation
  date and last-edit author and, when a record has no `Date`, its place in the order; the published site is generated
  output. A record's sort key is its `Date`, else the git creation date, else the file creation date, else the slug.
- **Grouping.** `project.packages` gives each package its own ADR folder, so "global" decisions sit at the root and
  "package-specific" ones in the package. There is no other grouping, and no kind for a question, a work item, a
  change or a research topic: the unit is always a decision.

### How an agent uses it

There is no agent story: no MCP server, no JSON output, no `AGENTS.md`, no ready work, no claim, no finish. An agent
writes a file, or runs one command, and reads files.

- **Creating.** `log4brains adr new "Title"` copies the template to the next free slug and (with `--quiet` off) asks
  for the title, asks whether the record supersedes an existing accepted one and, when it does, marks both, then
  offers to open the new file in the user's editor or beside a live preview. `--from <file>` seeds the record from an
  existing document, `--package` picks a package folder, and `--quiet` prints only the new slug and exits, the
  closest the CLI comes to machine-readable output (with `adr list --raw`). `log4brains init` writes the config, the
  folders, the template and a first ADR.
- **Finding.** `log4brains adr list` prints all records as a table, `--statuses accepted,proposed` filters them and
  `--raw` prints plain lines. Otherwise an agent lists the folder and reads a file.
- **Recording and finishing.** Edit the Markdown; change the `Status` line to finish. Nothing else is written.
- **Context cost.** One file per record keeps a read small, which is the model's real advantage over a growing
  subsystem file. There is no index to load instead, and the search page is built for a person in a browser.

### What it checks, and how

Almost nothing, and never as a finding.

- **Link integrity:** absent. A `## Links` entry is resolved to another record when the page renders, but no command
  reports a link that resolves to nothing; there is no `validate` or lint command in the CLI.
- **Id uniqueness and gaps:** absent by construction. The file name is the id, so the filesystem refuses a duplicate
  and there are no numbers to leave a gap in.
- **Traceability from code and tests:** absent. "`@adr` annotation to include code references in ADRs" is on the
  README's "coming soon" list, not in the code.
- **Immutability of accepted decisions:** convention only. Nothing compares the working tree with git, there is no
  hook, and the build does not fail if an accepted record's text changed.
- **What the build does enforce:** that the config parses and that the corpus renders. A status word outside the six
  does not fail it; it silently becomes `draft`, as a missing one silently becomes `accepted`. The repository's own
  CI (`.github/workflows`: lint, build, unit and end-to-end tests) checks the tool's TypeScript, not the record
  folder, so no pipeline inspects an ADR.

## Where it overlaps dq-design

| Concern | Log4brains | dq-design |
|---|---|---|
| Unit of record | one Markdown file per decision, the file name is the id | a decision bullet in `design.md`, id `XX-Dn` (`MI-D2`) |
| Status vocabulary | six words, one `- Status:` bullet | exactly one tag per kind (`MI-D3`) |
| Approval | the `accepted` word and a `Date:` | `*(approved DATE)*` and the guard against git `HEAD` (`CX-D3`) |
| Supersession | old record's status becomes "superseded by <link>", new one lists "Supersedes" | `*(superseded by XX-Dn)*`, written by hand at both ends (`MI-D3`) |
| Where the truth lives | Markdown in git, one file each; dates from git log | Markdown in git, per subsystem; nothing from git in `STATUS.md` (`OV-D18`) |
| Reference from prose | Markdown link to a file | the id, checked (`dangling-ref`) |
| Code and tests citing decisions | absent (an `@adr` annotation is only planned) | test names and comments (`CS-D8`) |
| Published view | Next.js static site, one page per record with its status in a header | one HTML page, `STATUS.md`, JSON (`OV-D1`) |
| Search | full text, a lunr index built at build time | none |
| Order | by `Date:` then git date, so a timeline | by layer and subsystem (`OV-D1`) |
| "Later" items | none; a status word is the only grouping | deferred pages (`OV-D15`, `OV-D17`) |
| Grouping | global and per-package ADR folders | layers and subsystems (`MI-D1`) |
| Work items and blockers | absent | items, `Blocked By`, changes (`MI-D4`, `MI-D6`) |
| Config | `.log4brains.yml` | `dq-design.toml` (`MC-D1`) |

The difference that matters most: Log4brains records decisions and publishes them; it does not model work, approval
as an act, or code that points back. Its records are also deliberately structure-free ("no enforced markdown
structure: you are free to write however you want"), which is why nothing can be checked in them. dq-design's
strengths are the parts a check can read; what it lacks is the part a reader browses.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **Creating an item as a command, not as an edit.** Log4brains' `adr new` picks the next free slug, copies the
   template, asks only for the title (`--from <file>` to seed it) and opens the file. In dq-design an agent writes the
   bullet by hand: the next number of the subsystem (`MI-D2`), the right tag word for the kind (`MI-D3`), and for an
   item the exact `Summary:` line (`MI-D4`), then adds the id to the change's `Spawned:` (`MI-D10`). Those are the
   findings `id-gap`, the duplicate check, `item-summary` and a wrong status word, all caused by the writing rather
   than by the design. A `dq-design new decision|question|research|item --subsystem XX --title "..."` that appends
   the bullet or heading with the next number and the tag the kind demands would remove that class of error, and give
   one place where two branches creating the same number can be noticed. As `adr new` does, it could ask the one
   question the file cannot answer ("does this supersede a decision?", "which change spawned it?") and write both ends
   in the same step. It fits because it only writes what `build` already parses; it needs a decision, because the
   command list is fixed (`TC-D59`).

2. **A `rejected` word for a decision, kept as a record.** Log4brains' status list keeps a decision that was turned
   down (`rejected`) as a record with its reasons, and a `draft` for one not yet put forward. dq-design's decision
   words are `proposed`, `approved`, `deferred` and `superseded`: a decision the user considered and refused can only
   sit `*(proposed)*` for ever, which is untrue, or be dropped and lost, since there is no dropped decision word. A
   fifth role (`rejected`, kept, counted as retired, citable so an older text still resolves) would close that gap.
   It changes the status words (`MI-D3`) and their configurable map (`MC-D3`), and needs a decision the user approves.

3. **`list` filtered by kind and status.** `adr list --statuses accepted,proposed --raw` is the smallest useful query
   over the corpus: a projection of what is already parsed, no readiness and no blockers. dq-design's agents use the
   `grep` lines in CLAUDE.md, and the overview's JSON already carries every item (`OV-D2`). A read-only
   `dq-design list --kind decision --status proposed --subsystem PC` with a `--json` pass-through would fit without
   touching a document; it is a smaller version of the `ready` command that `MI-R1` proposes, and would need the same
   decision to extend the command list (`TC-D59`).

4. **Search over the published records, indexed at build time.** Every page Log4brains writes is searchable, in the
   preview and in the published copy, because the build serialises a lunr index into the site: no server, no query
   API, and its own ADR lists the criteria it chose on (works in both modes, stemming, results while typing, low
   client CPU). dq-design publishes a table and a rendered copy of every document (`OV-D1`, `OV-D11`) but nothing to
   search them; an index covering the rendered copies would let a reader find "every decision that mentions ports"
   across a project whose text is by design spread over many files. The tension is that dq-design's page is built to
   work with no scripts at all (`OV-D19`, `OV-D20`), so a search box would be an enhancement that must not remove the
   plain page. It is the largest idea here: a new output asset, a new setting, and a decision about a script in the
   page that `OV-D19` deliberately avoided.

5. **The record's status beside its text.** Log4brains strips the metadata block out of the rendered body
   (`Adr.getEnhancedMdx` removes the title and the `Status`, `Date`, `Tags` and `Deciders` bullets), so the status and
   dates stand beside the text instead of inside it. dq-design's copies are rendered Markdown with an anchor per id
   (`OV-D11`, `OV-D22`) and no header at all; the id, its status and, for a decision, its approval date at the top of a
   copy would help a reader who arrives on one page at little cost. It changes only the renderer, and needs a decision
   about what that header shows.

## What does not fit

- **A slug as the id, with no number.** It removes the merge conflict, at the price of an id that changes when a
  title does and that people cannot say; dq-design's ids are cited in prose, in test names and in code comments
  (`MI-D2`, `CS-D8`), and a title edit must not rename them. The collision Log4brains avoids is caught after a merge
  by dq-design's duplicate-id problem, which is the right place for it.
- **Free-form bodies.** "No enforced markdown structure" is a feature there because nothing is checked; in dq-design
  the grammar is what the checks read (`MI-D5`), and a record whose shape is free cannot be validated.
- **Silent defaults for a missing or unknown status.** Missing means `accepted` and unknown means `draft`, with no
  message. `MI-D3` requires exactly one tag and a known word for exactly this reason: the default is the finding dq-design
  wants to see, not something to guess around.
- **Dates taken from git, and the full history they need.** Log4brains orders by the `Date:` field, else the git
  creation date, and its CI examples therefore check out with `fetch-depth: 0`. dq-design's `STATUS.md` holds nothing
  from git (`OV-D18`) so that it can be regenerated anywhere, and a shallow CI clone would reorder records silently.
- **A Next.js site and a hot-reload preview server.** A Node toolchain, an npm install and a socket.io watcher to
  serve a local preview; the tool's own cost is the argument for dq-design keeping its one Python dependency
  (`TR-D13`) and writing files that a browser opens.
- **One file per record.** Three hundred files under `docs/adr` is a folder no reader can scan and no agent can read
  in a few reads; dq-design's per-subsystem files keep a decision next to the ones it argues with (`MI-D1`), and the
  problem of long files is the separate one of moving finished work to `history/`, already raised in `MI-R1`.
- **Package-scoped ADR folders.** A second way to say where a record applies, beside the layer and subsystem that
  already place it (`MI-D1`).
- **The badge.** Log4brains generates a `badge.svg` with the record count for a README. The same numbers are already
  in the table, `STATUS.md` and the JSON (`OV-D1`), and a badge would be a second place to look stale.

## Not verified

- Where superseding is exposed to a person: it is a question inside `adr new` (skipped by `--quiet`) and a method on
  the core API, not a command of its own; the web UI, which may also offer it on a record page, was not read.
- How a `## Links` entry that resolves to nothing is rendered. `MarkdownAdrLinkResolver` may return `undefined`; what
  the page shows in that case was not read. The finding is the absence of any report, which the CLI's command list
  and the source both support.
- Whether the build fails on an unreadable corpus. `AdrStatus.createFromName` throws on an unknown word, but
  `Adr.status` catches it and returns `draft`, so the reading is that it does not; the rendering path was not run.
- Node support is stated three ways: the README on `develop` says "active or maintenance LTS version", the root
  `package.json` says `>=12`, and the `core` and `web` packages say `>=10.23` and `>=18`. The reading used the
  README's wording and the `web` package's `>=18`.
- The search page and the timeline were not opened; "searchable" and "Timeline menu" come from the README's feature
  list, and lunr 2.3.9 is a dependency of the `web` package whose use is the subject of its own ADR of 2020-11-03.
- How a record page lays out its metadata (a header, a sidebar, a badge) was not read; the core only establishes that
  the block is cut from the body before the page gets it.
- `draft` appears in the template and as the fallback for an unknown word; no command was found that sets it, so
  whether it is reachable by choice or only by accident is unestablished.
- Stars, forks, commit, issue and pull-request counts are as the repository page displayed them on 2026-12-07.

## Sources

- https://github.com/thomvaill/log4brains (README on `develop`, repository page, licence)
- `packages/core/src/adr/domain/`: `Adr.ts`, `AdrStatus.ts`, `AdrSlug.ts`, `MarkdownBody.ts`, `AdrRelation.ts`
- `packages/core/src/infrastructure/api/Log4brains.ts`; `packages/core/src/adr/application/command-handlers/SupersedeAdrCommandHandler.ts`
- `packages/cli/src/cli.ts`; `packages/cli/src/commands/NewCommand.ts`, `ListCommand.ts`; `packages/global-cli/src/cli.ts`;
  `packages/web/cli/cli.ts`; `packages/cli/package.json`, `packages/core/package.json`, `packages/web/package.json`
- `.github/workflows/pull-request-checks.yml`, `reusable-quality-checks.yml`
- `docs/adr/`: `template.md`, `index.md`, `20200926-use-the-adr-number-as-its-unique-id.md`,
  `20201016-use-the-adr-slug-as-its-unique-id.md`, `20201103-use-lunr-for-search.md`, `20241217-switch-back-to-github-flow.md`
- `CHANGELOG.md`; `packages/init/assets/template.md`; `.log4brains.yml`
- https://registry.npmjs.org/log4brains (published versions and dates)
- https://github.com/thomvaill/log4brains/commits/develop.atom (last commit date)
