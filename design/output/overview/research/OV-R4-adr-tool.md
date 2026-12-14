# OV-R4 What dq-design can learn from adr-tool

Findings for `XX-Rn`, gathered on 2026-12-07 from the npm page and registry entry of `adr-tool`, its GitHub repository
(README, About panel, file, commit and issue pages), its `package.json`, the TypeScript of its four commands, its two
templates and its `create` tests (sources at the end). Nothing here is decided: each idea is a candidate, and none has
become a change.

Subsystem: `OV` (overview). adr-tool has no checks of any kind, and what it does beyond writing one file is keep the
list of records in step with them, which is the overview's work (`OV-D1`); its ids and its one-shot `create` are the
smaller half.

## What adr-tool is

A small npm command that writes Architecture Decision Records in MADR form into `docs/adr/` and adds a line for each to
`docs/adr/README.md`. Its README calls it "easy CLI for ADR docs" and its repository "A simple CLI for Architectural
Decision Records"; its only npm keyword is `oclif`, the framework it is built on.

- **Canonical repository.** `github.com/keremciu/adr-tool`, named by the npm package's `repository` field, its
  Homepage and the "About" link of the repository. It is a different product from the shell `adr-tools`
  (`research/CX-R3-adr-tools.md`) and the Rust `adrs` (`research/CX-R5-adrs.md`): a TypeScript rewrite that borrows the idea and
  the MADR 3.0.0 template, with its own four commands. The npm name is `adr-tool`, singular.
- **Licence.** MIT, from `package.json` (`"license": "MIT"`); the author field is "Kerem Sevencan @keremciu". No
  `LICENSE` file was read.
- **Maturity.** 0.3.0, published 2022-05-31 and the last of fourteen versions, all published between 2021-04-14 and
  that date (ten of them on the first day). No commit since 2022-05-31, 32 commits in total, 21 stars, 2 forks and no
  open or closed issues. Pre-1.0 and dormant for four and a half years; the npm page rounds the last publish to "5
  years ago".
- **Written in.** TypeScript on `oclif`, run by Node (`"node": ">=14"`), with `inquirer` for its prompts. Seven runtime
  dependencies: `@oclif/command`, `@oclif/config`, `@oclif/errors`, `@oclif/plugin-help`, `inquirer`, `tslib` and
  `@types/inquirer` (types shipped as a runtime dependency). Its tests are mocha with `@oclif/test`, `memfs` and
  `rewiremock`, run by a GitHub workflow together with eslint.
- **What adopting it would cost dq-design.** Nothing to read; to run it, a Node toolchain and, through `npx`, a fetch
  from the npm registry on first use. No service, database or build step. dq-design takes one runtime dependency
  (`TR-D13`) and makes no network call (`CX-D7`), so only ideas can cross.

**What it models.** One unit: a decision, one Markdown file `docs/adr/NNNN-slug.md`, written from a template that
`init` copies into the project.

- **The text.** MADR 3.0.0: `# N - Title`, then `Status`, `Deciders`, `Date`, `Template used` and
  `Technical Story`, then the sections Context and Problem Statement, Decision Drivers, Considered Options, Decision
  Outcome (with positive and negative consequences), Pros and Cons of the Options and Links, optional ones marked
  `<!-- optional -->`. A project may edit its copy of `template.md`, but `create` substitutes by the template's exact
  placeholder strings, so editing one away loses that substitution.
- **Ids.** The number is the count of `.md` files in the folder, zero-padded to four digits (not the highest existing
  number plus one), then the title lower-cased and hyphenated; the file name is the id and the heading is `# N - Title`
  with the unpadded number.
- **Status.** One of `accepted`, `deprecated`, `superseded`, given by `--status` or chosen at a prompt. `proposed` and
  `rejected` were removed in 2021 (commit "remove proposed and rejected statuses"). Supersession is written
  `superseded by [<file>](<file>)` only in the interactive path, where the target is picked from the files present;
  passed as `--status=superseded` the record's status is the bare word with no target.
- **The index.** `docs/adr/README.md` is copied from the package's `toc.md` at `init` and holds one bullet per record
  between `<!-- toc -->` and `<!-- tocstop -->`: `* [ADR-0001](0001-slug.md) - Title - [accepted]`. `create` inserts
  that line; `toc` only copies the file and refuses when a README already exists, so nothing rebuilds the list.
- **Dates.** `new Date().toLocaleString()` is substituted into the template's `[YYYY-MM-DD when the decision was last
  updated]` placeholder, so the value is locale-dependent and not the ISO date the label asks for.
- **Absent.** No approval and no approver beyond the free-word `accepted` and the `Deciders` line, no immutability, no
  dependencies or blockers, no owners or claiming, no work items, questions or changes, no traceability from code or
  tests, no query and no check. The truth is the Markdown files in the project's git, plus the index file the tool
  edits.

**How an agent uses it.** `npx adr-tool init`, then `npx adr-tool create "Title" --status accepted --ticket "PROJ-1"`
(the title is the remaining arguments joined, so it needs no quoting). Two of the four prompts can be skipped by a
flag; the `Deciders` prompt cannot, so a run without a terminal waits there until it is answered. The output is one
line naming the file written. There is no `--json`, no MCP server, no stored state and nothing to find, claim or
finish: the tool writes a record and exits. Its access model assumes a person at a prompt, one record at a time.

**What it checks, and how.** Nothing. No command reads the tree and reports a finding, and no exit code tells a sound
log from a broken one; `init` and `toc` refuse when their target exists, which is the extent of it.

- **Link integrity:** none. The index links and the `superseded by` link are ordinary Markdown, written once and never
  re-read, so deleting a record leaves both dangling silently.
- **Id uniqueness and gaps:** none, and the numbering makes a collision likely: with the next number taken from the
  file count, a deleted or renamed record makes the next `create` reuse its number. Two records then share `ADR-n` in
  the log and differ only by the slug in the file name; an identical title would overwrite the earlier file.
- **Traceability from code and tests:** absent.
- **Immutability of accepted decisions:** absent; any record can be rewritten after the fact and nothing notices.
- **What is enforced** is only the tool's own behaviour, by its test suite: the `create` tests (three cases, on a
  `memfs` volume) check the two error paths, the file created and the index line with the next number. Nothing tests a
  deleted record, a missing `<!-- tocstop -->` marker or a status set later.

## Where it overlaps dq-design

| Concern | adr-tool | dq-design |
|---|---|---|
| Unit of record | one MADR 3.0.0 Markdown file per decision, in one flat `docs/adr/` | a decision bullet in a subsystem's `design.md` (`MI-D2`) |
| Ids | four-digit number from the file count plus a title slug, both in the file name | subsystem prefix, letter and number, never reused, a gap reported (`MI-D2`) |
| Status | one of accepted, deprecated, superseded, set when the file is written | one italic tag with a fixed role per kind (`MI-D3`, `MC-D3`) |
| Supersession | prompt picks an existing file and writes `superseded by [file](file)` into the new record; the old one is left alone | `*(superseded by XX-Dn)*` on the old decision, both ends checked (`MI-D3`, `CX-D1`) |
| Approval | absent: `accepted` is a word typed at creation, with no date or guard | dated approval, guarded against later edits (`CX-D3`) |
| Listing the records | a committed `docs/adr/README.md`, one line per record between `<!-- toc -->` markers, appended by `create` | `STATUS.md`, generated, never edited by hand, a stale one a finding (`OV-D1`) |
| Record template | MADR 3.0.0 copied into the project at `init`, read at run time | fixed grammar, no per-project decision template (`MI-D5`) |
| Scaffolding | `init` writes the folder, `template.md` and `README.md` | `init` writes a config and a starter tree (`TC-D3`, `TC-D7`) |
| Reason for the record | `--ticket` writes a free-text Technical Story line | a change as the inbound reason, with `Spawned:` (`MI-D6`, `MI-D10`) |
| Validation | none | findings with kinds, `check` (`CX-D1`) |
| Storage | Markdown in git | Markdown in git (`MI-D1`) |

The difference that matters: adr-tool is a writer of one kind of record and of a list beside it, and it never reads
either back. dq-design already reads the whole tree, so the overlap is thin and one-sided: what adr-tool does with a
file and a line, dq-design does from the model, and better, except where a file people also edit is concerned.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A generated block inside a hand-kept README, between markers.** adr-tool's index lives in the file readers open
   first, and its `<!-- toc -->` / `<!-- tocstop -->` pair lets a person write the prose around a list the tool keeps.
   Every file dq-design generates is generated whole (`STATUS.md`, the HTML copies), and the one hand-kept navigation
   file, the design README, is validated but never written (`MI-D5`, and the `folder-unlisted` and `layer-direction`
   findings). A marked block in that README holding the counts and links the overview already computes would put the
   state on the page a newcomer starts from, without a second file to find. Mechanism: another rendering of the model
   (`OV-D1`), with the rewrite-only-when-stale rule (`OV-D12`) unable to use its first-line stamp in a file people
   edit, so the markers would mark the block and the block would carry the stamp. Needs a decision.
2. **A `new` command that writes the record and its index line in one step.** `adr-tool create` is the whole of that
   tool: it appends the decision and the line that lists it, so neither can be forgotten. dq-design has no command that
   writes an item at all (`init` only seeds a tree, `TC-D3`, `TC-D7`); an agent adds a bullet by hand and runs
   `build --markdown` afterwards. The transferable part is the closed set of statuses on the create path: the tool can
   only write a status word it knows, where dq-design's tag is typed and a wrong word is a finding after the fact
   (`MI-D3`). Mechanism: the command list (`TC-D59`), the bullet and its tag (`MI-D3`), the numbering (`MI-D2`) and the
   rebuild (`OV-D1`). The awkward part is that a dq-design item is a bullet in an existing file whose section matters,
   so the command would also have to choose the section.
3. **A next-id query read from the tree.** adr-tool derives its number from the folder rather than from a counter, so
   neither a person nor an agent has to work out the next one. In dq-design an agent scans the subsystem's `design.md`
   for the highest number by hand, and two branches can take the same one, which only the `duplicate-id` finding
   catches after a merge. A `dq-design next XX-D` (or `--json` for an agent) over the parsed model would answer it.
   Mechanism: a command (`TC-D59`) and the numbering rule (`MI-D2`). The tool's own derivation is the caution: it counts
   the files, where dq-design's rule is the highest plus one, with the gap kept and reported rather than filled.

The rest of the tool is too thin to teach anything: its commands, its template and its tests are all in service of
writing one file and one line.

## What does not fit

- **Prompts as the way to fill a record.** The `Deciders` prompt has no flag, so the command cannot be run unattended;
  dq-design is written by the agent that has just decided what to say, and a prompt in a tool an agent runs is a hang.
- **A flat log in one folder for the whole repository.** `docs/adr/` has no layers, subsystems, questions, research or
  work items, so a decision has no home by subject; dq-design's ids and README carry that (`MI-D1`, `MI-D2`).
- **A status chosen only at creation, from a set with no proposed and no rejected.** dq-design records a decision
  before the user approves it and needs both roles (`MI-D3`, `MC-D3`); a log that only takes decided decisions is a
  different practice.
- **A hand-appended index line.** It is written once and never read back, so a record whose status changes later
  leaves the list wrong and `toc` will not rebuild it. dq-design generates its listing and reports a stale one
  (`OV-D1`).
- **A per-project record template the command parses.** dq-design fixes the grammar so the checks can read it
  (`MI-D5`); a template in the project's hands would put the shape beyond them.
- **Numbering from the count of files.** dq-design's highest-plus-one with a reported gap (`MI-D2`) is the safer rule,
  and here the count would quietly reuse a number.
- **A free-text ticket line on the record.** dq-design keeps the inbound reason on the change (`MI-D6`, `MI-D10`), and
  a ticket field on every decision would be a second place to maintain when `MI-Q1` and `MI-Q2` are settled.
- **MADR's long body.** A decision in dq-design is one bullet (`MI-D3`); the options and their pros and cons belong in
  the change or research file that produced the decision, not in it.
- **The npm/Node delivery and its dependencies.** `TR-D13` for the dependency and `CX-D7` for a tool that fetches
  itself through `npx`.
- **A date written by `toLocaleString()`.** Not machine-readable and not what the template's label asks for; dq-design
  parses and validates its approval date (`CX-D3`, `approved-date-invalid`).

## Not verified

- No `LICENSE` file was read; the licence is the npm registry's and `package.json`'s `"MIT"`, and the author comes
  from `package.json`.
- The npm page showed `1,874` weekly downloads on the day it was read; the registry carries no download figures.
- The issue page answered "No results matched your search" with both filters empty, which was read as no issues of
  either state; the count badges did not render, so a filtered-out issue cannot be ruled out.
- The npm page says "Published 5 years ago" while the registry dates 0.3.0 to 2022-05-31, about four and a half years
  before the reading; the registry's exact date was used.
- The numbering collision and the missing-marker path (`indexOf('<!-- tocstop -->')` returning `-1`, so the line goes
  in before the last line) are read from `src/commands/create.ts`, not exercised.
- The status a record gets from `--status=superseded` (the bare word, no link) is read from the code; no page
  describes a non-interactive way to supersede.
- `C18` describes the tool as setting a status when it creates a record and generating an index for the README. The
  reading agrees with the first half; the index half is `create` appending one line to a README seeded by `init` or
  `toc`, not a command that regenerates the list. The summary was treated as describing the ability, not a rebuild.
- The `toc` and `init` tests were not opened; only the `create` tests were read.
- The README's "More information on MADR" link and the repository's `adr.github.io` About link were not followed.
- Stars, forks and commit counts are what the repository pages showed on 2026-12-07.

## Sources

- https://www.npmjs.com/package/adr-tool (version, licence, last publish, weekly downloads, command help), read
  2026-12-07
- https://registry.npmjs.org/adr-tool (the fourteen versions and their publish times, `repository`, `license`), read
  2026-12-07
- https://github.com/keremciu/adr-tool (README, About panel, file list, commit list, issues page), read 2026-12-07
- Read raw from `main` on 2026-12-07: `package.json`, `src/commands/create.ts`, `src/commands/init.ts`,
  `src/commands/toc.ts`, `src/config.ts`, `src/texts.ts`, `templates/template.md`, `templates/toc.md`,
  `test/commands/create.test.ts`
