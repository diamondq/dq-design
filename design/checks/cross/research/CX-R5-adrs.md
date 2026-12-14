# CX-R5 What dq-design can learn from adrs

Findings for `XX-Rn`, gathered on 2026-12-07 from the `adrs` repository and its published book (sources at the end).
Nothing here is decided: each idea is only a candidate, and none has become a change. The item belongs to `CX`
(cross-file checks) because `adrs` is a decision-record tool whose strongest overlap is the record's ids, status words,
supersession links and `doctor` checks; its generated index, graph and book are output, the weaker half.

## What adrs is

`adrs` is a "command-line tool for creating and managing Architecture Decision Records", a Rust rewrite of the original
shell `adr-tools` and a drop-in replacement for the repositories that tool created. It keeps the numbered Markdown log
and adds MADR 4.0.0 records, a YAML-frontmatter "NextGen" mode, tags, full-text search, typed links, JSON-ADR import and
export, generated documentation, and an MCP server.

- **Canonical repository.** `joshrotenberg/adrs`, linked from the README and the docs site, and named on the author's
  profile as "a Rust rewrite of adr-tools". No other Rust `adrs` compatible with adr-tools was found.
- **Licence.** MIT OR Apache-2.0, with both licence files in the repository root.
- **Maturity.** v0.13.1, released 2026-12-04; 191 stars, 13 forks, 403 commits and 2 open issues when read. Prebuilt
  binaries for macOS (x86 and ARM), Linux (x86 and ARM) and Windows x64, plus Homebrew, Cargo and Docker.
- **Written in.** Rust, a Cargo workspace with the `adrs` binary and the `adrs-core` library.
- **What adopting it would cost dq-design.** Nothing to read; to depend on it, a second language toolchain (or a
  downloaded binary) in a Python package and an optional MCP server process. It needs no database, service or network
  call. dq-design's one-dependency rule (`TR-D13`) makes that a decision; borrowing the ideas does not.

## What it models

- **Unit of record.** One ADR per file, `NNNN-slug.md` under `doc/adr` (a `.adr-dir` file or `adrs.toml` can move it).
  Status, date, links, context, decision and consequences are sections of that file.
- **Ids.** A zero-padded sequential number (`0001`), repeated in the filename and as `# 1. Title`. `import --renumber`
  can renumber a repository, so the number identifies a position in the log rather than a record that outlives a merge.
- **Statuses.** `proposed`, `accepted`, `deprecated`, `superseded`, `rejected`, or any other string (`adrs status 4
  "on-hold"`). New records default to `proposed` (`default_status`). The word lives in the `## Status` section, or in
  `status:` frontmatter in NextGen mode.
- **Links.** Typed and bidirectional: Supersedes / Superseded by, Amends / Amended by, Extends / Extended by, Relates
  to, Depends on / Dependency of, or a custom pair. They are written into the status section of both records (or the
  `links:` array in frontmatter).
- **Approval.** Only the status word `accepted`. Any later status change is allowed, by anyone, with no date requirement
  and no check that the body stayed as it was.
- **Dependencies and blockers.** `Depends on` is a labelled link; it is not a readiness computation. There is no
  `blocked` status and no `ready` command.
- **Where the truth lives.** Markdown in the repository, reviewed in git diffs. The TOML file holds settings, and JSON is
  an export, not the source.
- **Absent.** Work items, questions, research topics, changes, owners or claims, blockers, status roles, a guard on
  accepted records, and any citation of a record from source code or tests.

## How an agent uses it

- **Finding work.** `adrs list -l --status proposed` or `adrs search <text>`; `--status`, `--since`, `--until`, `--tag`
  and `--decider` narrow the list. There is no readiness notion and no claim, so two sessions can edit one record.
- **Creating and recording.** `adrs new "Title"` opens `$EDITOR` (or writes without it for CI) with a template chosen by
  `--format` and `--variant`; `--supersedes` creates the new record and moves the old one to `superseded`. There is no
  comment, note or log field; findings go into the body sections.
- **Finishing.** `adrs status N accepted`, or `bulk_update_status` for several, through the MCP server.
- **Context per session.** One CLI call per question, with no primer and no per-session state; or the MCP server, which
  exposes 18 tools (included by default since v0.6.1, with an optional HTTP transport) and is the heavier path.

## What it checks, and how

`adrs doctor` runs mdbook-lint ADR rules per file and a collection pass over the repository. The documented checks are
file naming, duplicate numbers, numbering gaps, broken links, superseded records without a replacement, and parse
errors; the source adds asymmetric links (a warning), frontmatter links to missing records (an error), the title number
against the filename number, required sections for Nygard and MADR, date format, and placeholder text. Every issue has a
severity (info, warning, error) and a rule id.

- **Link integrity.** Yes: a link to a missing record, and a link whose target does not link back ("asymmetric-link").
- **Id uniqueness and gaps.** Yes: ADR011 for gaps, ADR012 for duplicates.
- **Traceability from code and tests.** Absent; nothing matches a record against a source comment or a test name.
- **Immutability of accepted decisions.** Absent: `status` moves a record back to `proposed` and `edit` rewrites the
  body, with no guard and no history beyond git.
- **Enforcement.** A command that exits 1 on errors (`--warnings-as-errors` extends that to warnings), a shipped
  pre-commit hook (`adrs-doctor`), and a documented CI step. The tool installs no hook itself; suppression is
  `[doctor].ignore` repository-wide, `[[doctor.ignore_path]]` for matching paths, or `--ignore` for one run.

## Where it overlaps dq-design

| Concern | adrs | dq-design |
|---|---|---|
| Unit of record | one numbered Markdown ADR per file | a decision bullet in a subsystem's `design.md` (`MI-D1`, `MI-D2`) |
| Ids | zero-padded sequential number, also the filename | subsystem prefix + sequential number (`MI-D2`) |
| Status words | proposed/accepted/deprecated/superseded/rejected, or any custom string | fixed words per kind, each playing a checked role (`MI-D3`) |
| Supersession | a typed link written into both records, status updated with it | `superseded by XX-Dn` in the tag; nothing checks the other direction |
| Related links | typed links both ways (Amends, Extends, Depends on) | free text in the design; `Depends on items` for items (`MI-D4`) |
| Approval | the word `accepted`; no guard, any later change allowed | approved tag plus the git-HEAD guard (`CX-D3`) |
| Numbering checks | `doctor` gaps and duplicates | `id-gap` and duplicate findings (`MI-D2`) |
| Link checks | broken and non-reciprocated links | cross-file checks with no reciprocal-link kind (`CX-D1`) |
| Immutability check | none | `CX-D3` |
| Code and test citations | absent | `CS-D8` |
| Overview | `generate toc`, `generate graph`, `generate book`, `list` | one model rendered as HTML, Markdown and JSON (`OV-D1`) |
| Finding suppression | per-rule, per-path glob, warnings as errors | the baseline only (`CR-D1`) |
| Search | full-text search and filters | none; agents `grep` |

The difference that matters most: `adrs` records decisions and keeps their links tidy, but it treats an accepted record
as ordinary text. dq-design treats the design as a checked model, so the overlap is the record-and-status half, and there
`adrs` has the better editing and linting tools while dq-design has the guard.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A reciprocal-link finding.** `adrs` refuses to let a link stand one way: `asymmetric-link` warns when A links to B
   and B has no link back, and `status N superseded --by M` writes both halves. dq-design already relies on paired
   references (`settles` / `settled by`, a change's `Spawned:`) but checks only some pairs; a decision can name a
   superseded id, or an item can appear in `Depends on items`, with nothing naming it back. A new cross-file kind
   (`unreciprocated-ref` or similar) would close that gap. It fits as a new finding kind under `CX-D1`, enabled through
   `CX-D2`, with a false-positive escape for the free-text references that have no field to point back from.
2. **Severity levels and scoped suppression.** `adrs doctor` grades each issue, fails only on errors unless asked
   otherwise, and lets one rule be muted for one path via a glob while a warning says when an ignore can never fire.
   dq-design has one ratchet (`CR-D1`) and two switches (`CX-D2`): a finding is either baselined or it fails. A severity
   on each finding kind, a per-path ignore, and a report of ignores that matched nothing would let a project adopt a
   noisy rule without baselining findings it does not care about. The mechanism is the finding model and the config,
   which are `new`; the baseline (`CR-D1`) stays the tool for a whole project's existing debt.
3. **A `settle` command that writes both sides.** `adrs status N superseded --by M` and `adrs link` edit both records
   in one call, which is the ritual dq-design asks for by hand: a decision in `design.md`, the question's tag, and the
   matching text. A `dq-design settle <Qn> <Dn>` could rewrite the two files and leave the approval to the user, so
   `CX-D3` still catches an edit after an approved tag. It is a new command (`TC-D59`), and the transaction is two file
   writes, so a failure in the second leaves a half edit the next `check` reports; that is no worse than today's manual
   edit.
4. **A `search` command.** `adrs search` covers titles and bodies, case-insensitively by default, with `--status` and
   `--title` filters and match snippets in the MCP version. dq-design's agents grep the tree with patterns copied into
   each project. A `dq-design search` over the parsed model could return each hit with its owning subsystem and status,
   and the same matching could serve the "what cites this id" question. It is a new command (`TC-D59`) that reads what
   `build` already parses.
5. **Filters on the listing.** `adrs list -l --status proposed --since ... --decider ...` answers "what is still open"
   in one call. dq-design's equivalent is the `grep` lines in CLAUDE.md, repeated per project and limited to one
   status. A `--status`/`--layer` option on a listing command (or on `build --only`) would save the copying, and could
   include open questions and research, which `adrs list` has no counterpart for. The mechanism is command options
   (`TC-D59`).
6. **A pre-commit hook, shipped.** `adrs` ships `.pre-commit-hooks.yaml`, so `adrs-doctor` runs on changed Markdown
   before a commit, and documents the CI step as the fallback. dq-design documents `check --strict` and leaves the
   wiring to each project. Shipping a hook (and a `pre-commit` snippet from `init`) would put the guard in the path of
   a commit without a new check. The mechanism is packaging and integration, `new` under `TR`; it changes no rule.
7. **A generated block inside a hand-written file.** `adrs generate toc` writes a table of contents to stdout, with
   intro and outro files, so a README can keep its prose and get its list rewritten. dq-design writes `STATUS.md` whole
   (`OV-D1`); the transferable part is a marker-bounded block (start/end comments) that the build rewrites in place,
   which would let a subsystem README carry its own item list without becoming generated output. The mechanism is the
   overview renderer (`OV-D1`, extended) and a new convention for the markers.
8. **Cross-cutting tags.** NextGen `tags:` give a second axis (`security`, `api`) that `list --tag` filters on, outside
   the folder hierarchy. dq-design has layers, subsystems and a change's `Scope:` but no label for "all the
   authentication decisions". A `tags:` field on decisions would need a grammar and a check that a tag is a word, and
   would touch the item model (`MI-D2`); `new`.
9. **Who decided.** MADR's `decision-makers`, `consulted` and `informed` name the people behind a decision. dq-design's
   approval tag carries a date but no names. Recording them is cheap in the file and costly in process (a name that
   goes stale, a privacy question), so it is low fit; a `decided by:` field would be `new` under `MI`.
10. **JSON-ADR as an interchange format.** `adrs export json` / `import json --renumber` move records between
    repositories, and `--base-url` adds a `source_uri` for federation. dq-design's JSON is a rendering of the model
    (`OV-D1`), not an import format. A cross-project exchange would need ids that mean the same thing in two
    repositories, which `MI-D2` deliberately does not provide yet; `new`.

## What does not fit

- **One file per decision, named by a number.** dq-design reads a subsystem's decisions, questions and research in
  order from one `design.md` (`MI-D1`); splitting them into numbered files would break that reading and the overview's
  grouping. `adrs` needs the file because its unit is the record; dq-design's unit is the subsystem.
- **Free-form status words.** `adrs` accepts `on-hold`; dq-design's words play fixed roles the checks understand
  (`MI-D3`, and the `[status.<kind>]` map of `MC-D3`). A custom word would escape every check silently.
- **Mutable accepted records.** The absence of a guard is the one thing not to copy: `adrs` lets an accepted decision be
  edited or moved back to `proposed`, which is exactly what `CX-D3` exists to prevent.
- **Renumbering.** `import --renumber` shows the number is positional. dq-design never renumbers or reuses an id
  (`MI-D2`), because older text must keep resolving.
- **A separate database or service.** `adrs` has none either, so there is nothing to learn here; both keep the truth in
  Markdown.
- **An MCP server as a core surface.** Its 18 tools each carry a schema, and dq-design's questions are answered by one
  CLI call or one file read. A server is a poor default for a tool that is a plain CLI and one dependency (`TR-D13`).
- **mdbook and Graphviz output.** They are a second and third renderer over the same records; dq-design already renders
  HTML, Markdown and JSON from one model (`OV-D1`), and the graph would add a dependency for little the overview does
  not show.

## Not verified

- The documented doctor checks are six; `lint.rs` runs 17 mdbook-lint rules plus its own repository checks (broken
  frontmatter links, asymmetric links), and the texts of ADR004 to ADR008 and ADR014 to ADR017 were not read. No
  immutable-accepted-content rule is documented or named, but a rule inside the upstream ruleset cannot be fully ruled
  out.
- Whether `status` refuses any transition (accepted back to proposed, for example). The status page says any custom
  value is allowed and does not state a restriction.
- The JSON-ADR schema and what federation does when two repositories reuse a number; only the export page and the README
  were read.
- The GitHub page and the docs sometimes differ on flags: `--ng` appears as a global option in the README and as a
  per-command option in the book pages. The book was followed.
- The claim that the tool is the Rust rewrite of `adr-tools` comes from the author's profile and the README's
  compatibility statement, not from a formal statement of succession.
- The star, fork, commit and open-issue counts are a snapshot of 2026-12-07 and will drift. A search snippet showed
  crates.io at 0.2.0 while the releases page shows v0.13.1; the releases page was used and the crates.io page itself was
  not read.

## Sources

- https://github.com/joshrotenberg/adrs (README, file listing, `LICENSE-MIT`, `LICENSE-APACHE-2.0`)
- https://github.com/joshrotenberg/adrs/releases (v0.13.1, 2026-12-04, and the release list)
- https://github.com/joshrotenberg (the profile line naming `adrs` a rewrite of adr-tools)
- https://joshrotenberg.com/adrs/ (Introduction) and the book: `installation`, `configuration`, `formats`,
  `compatibility`, `templates`, `mcp`
- `book/src/commands/`: `init`, `new`, `edit`, `list`, `search`, `status`, `link`, `export`, `import`, `generate`,
  `doctor`, `config`
- `crates/adrs-core/src/lint.rs` (the rule list and severity handling)
