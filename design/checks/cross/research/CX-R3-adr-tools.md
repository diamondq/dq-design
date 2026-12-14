# CX-R3 What dq-design can learn from adr-tools

Findings for `XX-Rn`, gathered on 2026-12-07 from the adr-tools repository (README, install and licence pages, the
shell commands in `src/`, the release and commit pages, and three test transcripts; sources at the end). Nothing here is
decided: each idea is only a candidate, and none has become a change.

Subsystem: `CX` (checks). The tool's whole content is the decision's status and the way a new decision replaces an old
one, and the part of dq-design that an adopted idea would change is the checks that keep the status tags, the
supersession links and the approval guard honest (`CX-D3`); the index it generates is a weaker, output-side overlap.

## What adr-tools is

The reference command-line tool for a log of Architecture Decision Records (ADRs), by Nat Pryce from 2016, and the
implementation that the Nygard format is usually associated with. `adr` is a small set of bash scripts (with `awk`,
`sed` and `grep`) installed by putting `src/` on `PATH`, by Homebrew or by asdf. There is no library, service, database
or network call, and nothing to build; adopting an idea from it into dq-design would cost no runtime dependency at all
(a new dependency there needs a decision anyway, `TR-D13`).

- **Licence.** GPL-3.0 for the tool (`LICENSE.txt`, `GPL.txt`; "Copyright (C) 2016 Nat Pryce"), and CC BY 4.0 for the
  content it writes into a project. dq-design is Apache 2.0, so only ideas can be taken, not code.
- **Maturity.** Latest release 3.0.0 (2018-07-25, "Search parent directories for the ADR directory", "Better layout of
  generated graph visualisations"). Last commit on `master` 2020-03-30, a README patch. 5.8k stars, 636 forks, 32 open
  issues and 38 open pull requests. The README still badges Travis CI: effectively dormant, and its format is the part
  that carried on through ports.
- **Ports.** adr.github.io lists rewrites in Go (`adr`), Python (`adr-tools-python`, `ADR-py`), C# (`adr-cli`,
  `dotnet-adr`), Rust (`adrs`), Java (`adr-j`), Node, PHP and PowerShell. None was read; the shell original is what
  this file describes, as `C18` asked.

## What it models

- **A record.** One ADR is one Markdown file, `<dir>/NNNN-<slug>.md`. The number is the highest existing one plus one,
  zero-padded to four digits (`0007`), and is never reassigned; the slug is the title, lower-cased and hyphenated. The
  file name is therefore the id, and `adr-list` is `find` plus a regex on `[0-9]+-*.md`.
- **The directory.** `doc/adr` under the repository root by default. `adr init DIR` creates another and writes the
  name into `.adr-dir`; `_adr_dir` walks up from the current directory looking for `.adr-dir` or `doc/adr`, so a
  command works from a subdirectory.
- **The text.** `template.md`: `# N. TITLE`, `Date: YYYY-MM-DD`, then `## Status`, `## Context`, `## Decision`,
  `## Consequences`, the four sections of Nygard's article. A project may replace the template with
  `<dir>/templates/template.md`.
- **Status.** Free text inside `## Status`. The template starts `Accepted`; nothing else is written by the tool. There
  is no status command and no vocabulary in the code: supersession removes the literal line `Accepted`
  (`_adr_remove_status`) and inserts a link. `Proposed` and `Deprecated` exist only as the article's convention.
- **Relations.** `adr link SOURCE LINK TARGET REVERSE-LINK` appends `LINK [title](file)` at the end of each record's
  Status section, one in each direction. `adr new -s N` (repeatable) is supersession: the new record gets
  `Supercedes [1. First Record](0001-first-record.md)`, the old one loses `Accepted` and gains
  `Superceded by [2. Second Record](0002-second-record.md)`. Both spellings of "supersede" are the tool's own.
- **Absent.** No approval and no approval date, no immutability beyond the convention "supersede, do not edit", no
  dependencies or blockers, no owners, no tickets, no work items, no traceability from code or tests, no check of any
  kind. The truth is the Markdown files in git; there is no index file, no lock and no database.
- **The index.** `adr generate toc` writes a Markdown list of the titles to stdout, and `adr generate graph` writes
  Graphviz edges taken from the Status sections. Both are generated when asked for, never stored, so the tool does not
  "maintain an index" in the sense `C18`'s summary suggests.

## How an agent uses it

- **Commands.** `init`, `new [-s N] [-l TARGET:LINK:REVERSE-LINK] TITLE`, `link`, `list`, `generate toc|graph`,
  `upgrade-repository`, `help`; no arguments prints help and exits 1.
- **Finding records.** `adr list` prints one path per line; `adr generate toc` prints titles as bullets, without
  statuses, so a reader who wants to know what is superseded opens the file. `adr help COMMAND` prints the `## usage:`
  comments at the top of that script, through `$ADR_PAGER`, `$PAGER` or `more`.
- **Recording one.** `adr new Title` writes the file, then runs `$VISUAL`, `$EDITOR` or `true` on it, and prints the
  path to stdout "so the command can be used in scripts". With neither variable set an agent is not blocked; on a
  developer's machine it opens an editor and waits. `adr new -s 9` does the old record's retag for you, which is the
  one place a normal command rewrites a record that already exists.
- **Finishing.** There is nothing to finish: a decision is a file, and a replacement is another file.
- **Cost per session.** One command or one file read; no JSON, no MCP schema, no server, no state beyond the files.
  `adr list | wc -l` is the nearest thing to a status report. The access model assumes a person at a shell, not an
  agent looking for ready work: nothing can be claimed, and two sessions that both run `new` at the same time pick the
  same number.

## What it checks, and how

Nothing. adr-tools is a writer, not a validator: no command reads the tree and reports a finding, and no exit code
distinguishes a sound log from a broken one (`adr list` exits 1 only when the directory does not exist).

- **Link integrity:** none. Links are ordinary Markdown written by the tool and never re-read as references; deleting a
  record leaves every `Superceded by` link pointing at nothing, silently.
- **Id uniqueness and gaps:** none. Numbers come from `max + 1`, so a gap is a normal state (a record deleted or a
  branch merged) and is never reported; a duplicate needs two branches to pick the same number.
- **Traceability from code and tests:** absent.
- **Immutability of accepted decisions:** a convention in the README and in Nygard's article, with no enforcement; the
  tool itself edits an old record's Status section whenever it supersedes it.
- **What is enforced** is only the tool's own behaviour, by its shell test suite (`tests/`, about thirty cases with
  their expected transcripts). A project's log has no test.

## Where it overlaps dq-design

| Concern | adr-tools | dq-design |
|---|---|---|
| Unit of record | one ADR file per decision, one flat log for the repository | a decision bullet in a subsystem's `design.md` (`MI-D2`) |
| Ids | four-digit number from the highest plus one, also the file name | subsystem prefix, kind letter and number, never reused, gap reported (`MI-D2`) |
| Status | free text in a `## Status` section, one word by convention | one italic tag with a fixed role per kind (`MI-D3`, `MC-D3`) |
| Replacement | `adr new -s N` retags the old record and links both ways | `*(superseded by XX-Dn)*` typed by hand; guard and cross-reference checks (`CX-D3`) |
| Other relations | arbitrary typed links, written in both directions | ids in prose and in tag clauses (`settles`, `Spawned:`), checked for agreement |
| Approval | absent | date in the tag, compared with git `HEAD` (`CX-D3`) |
| Blockers and work | absent | `Blocked By` on implementation items (`MI-D4`) |
| Index and view | `generate toc` (titles only), Graphviz `generate graph` | the HTML page, `STATUS.md` and JSON (`OV-D1`, `OV-D15`) |
| Validation | none | `check --strict` over link, id, traceability and approval kinds |
| Storage | Markdown in git | Markdown in git |

The difference that matters: adr-tools records *decisions and their succession*, and nothing else; dq-design records
decisions inside a design of questions, research, work and changes. The overlap is narrow and deep: both keep a
decision's status and its replacement in the text, and adr-tools is the older, settled answer to the part dq-design
does by hand.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A lineage page, generated from the tags.** adr-tools turns the records' own links into a table of contents and a
   graph (`_adr_generate_toc`, `_adr_generate_graph`) without any second source of truth. dq-design's pages count and
   list items, but no page shows a supersession chain or a `settles` pair: following `MI-D3` today means opening each
   `design.md` and reading the tag. A page listing every decision by subsystem with its status and its
   `Supersedes`/`Superseded by`/`Settles` neighbours would be read-only, so it needs no guard and cannot edit a
   decision. Mechanism: one more generated page beside the overview, the same shape as the deferred pages. Existing
   id: `OV-D1` (the three renderings) with `OV-D15` as the precedent; a new decision would add the page.
2. **A `supersede` command that writes both ends.** `adr new -s 12` is one command for what takes three edits in
   dq-design: write the new decision, retag the old one `superseded by`, and rebuild the overview. `check` reports a
   half-done job (`settled-*`, `cites-superseded`) only after it is committed. A `dq-design supersede XX-Dn "title"`
   would append the new bullet to the subsystem's `design.md` and change only the old decision's tag. It must obey the
   approval guard (`CX-D3`), which forbids editing an approved decision; whether retagging an approved decision as
   superseded counts as editing its text is a question to settle before such a command is written, and the command set
   itself is fixed (`TC-D59`). Mechanisms: the tag vocabulary (`MI-D3`) and the command list (`TC-D59`).
3. **`init` seeds a first decision that demonstrates the format.** `adr init` writes record 0001, "Record architecture
   decisions", whose body states the practice and links to Nygard's article; the log is self-documenting from the first
   commit, and the first file is a worked example of the template. dq-design's `init` writes a starter tree with an
   example change (`TC-D7`); an example approved decision, with the tag and a citation or two, would teach the shape the
   way the starter change teaches `Spawned:` and `Scope:`. Mechanism: the starter tree (`TC-D3`, `TC-D7`).
4. **A migration command over every record.** `adr upgrade-repository` rewrites the date line of every ADR to ISO 8601
   in place, one command for a format change across the log. dq-design has `MIGRATION.md` for a project that renumbered
   or moved ids, but no tool to rewrite even the mechanical part, and `MI-D5` fixes the grammar for now. Low fit: an
   automated rewrite of design files is close to what the approval guard exists to stop, so it would have to be limited
   to non-approved items.

## What does not fit

- **Status as free text in a section.** dq-design's checks need one tag with a fixed role per kind (`MI-D3`); a
  `## Status` paragraph is unreadable to a check without a vocabulary, and adr-tools itself can only search for the
  literal `Accepted`.
- **Arbitrary relation verbs.** `adr link 12 Amends 10 "Amended by"` lets a project invent a verb per link; in
  dq-design every relation the checks understand is defined once, and prose carries the nuance that a verb would lose.
- **Rewriting an existing accepted record as part of a normal command.** The supersede path edits both files; dq-design's
  approval guard (`CX-D3`) is right to refuse that for approved decisions, and an idea that depends on it is out.
- **A flat log for the whole repository.** adr-tools' one sequence of numbers carries no ownership or layer; dq-design's
  ids and README do (`MI-D1`, `MI-D2`), and the build order is derived from them.
- **The file name as the id.** `0007-invoke-adr-config-executable-to-get-configuration.md` is a slug that people rename;
  dq-design's ids live in the text and never change (`MI-D2`).
- **Opening an editor on create.** The right default for a person, a long wait for an agent; dq-design's files are
  written by the agent that just decided what to say.
- **Report plugins discovered by file name** (`_adr_generate_*`): dq-design's renderers are code, and the one-dependency
  rule (`TR-D13`) argues against a discovery mechanism with no user yet.
- **GPL-3.0 code.** Open questions aside, the licence rules out copying anything into an Apache 2.0 package; this file
  takes only the ideas.

## Not verified

- The 3.0.0 release page shows "25 Jul" without a year; the commit list dates the same commit (`b47d383`) 2018-07-25,
  which is the date used.
- No `adr status` command exists in the v3.0.0 source tree; some tutorials describe one, possibly a port or an older
  fork, and the tree was taken as authoritative.
- `adr new -s` passes the literal `Accepted` to `_adr_remove_status`, so a record in any other status would keep its
  word beside `Superceded by`; this is read from the code, not stated in a page, and no test covers it.
- `C18`'s summary says the tool "maintains an index"; the reading found no stored index, only `adr generate toc`, which
  prints one. The summary was treated as describing the ability, not a file.
- The Go, Python and .NET ports are named only by adr.github.io and one article; no repository for them was read, and
  `C18`'s three languages could not be matched one-to-one.
- Stars, forks, issue and PR counts are what the repository page showed on 2026-12-07; GitHub's API was rate-limited,
  so they were read from the page rather than the API.
- Of the test suite, the file names and three transcripts were read (`supercede-existing-adr`, `linking`,
  `generate-contents`); the rest were not.

## Sources

- https://github.com/npryce/adr-tools (README, `INSTALL.md`, `LICENSE.txt`, repository page), read 2026-12-07
- `src/`: `adr`, `adr-config`, `adr-init`, `adr-new`, `adr-link`, `adr-list`, `adr-generate`, `adr-help`,
  `adr-upgrade-repository`, `_adr_dir`, `_adr_file`, `_adr_add_link`, `_adr_remove_status`, `_adr_status`, `_adr_links`,
  `_adr_generate_toc`, `_adr_generate_graph`, `_adr_help`, `_adr_commands`, `template.md`, `init.md`
- https://github.com/npryce/adr-tools/releases, `/releases/tag/3.0.0`, `/tags` and `/commits/master`, read 2026-12-07
- https://github.com/npryce/adr-tools/tree/master/doc/adr and `/tree/master/tests`, read 2026-12-07
- `tests/supercede-existing-adr.expected`, `tests/linking.expected`, `tests/generate-contents.expected`
- https://adr.github.io/adr-tooling (the list of rewrites), read 2026-12-07
- https://www.code4it.dev/architecture-notes/architecture-decision-records (notes on the ports and their ages), read
  2026-12-07
