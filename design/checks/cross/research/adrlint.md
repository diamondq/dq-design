# XX-Rn: what dq-design can learn from adrlint

Findings for this item, gathered on 2026-12-07 from adrlint's repository (README, CHANGELOG, LICENSE and issues page) and
its docs.rs crate page for release dates and metadata (sources at the end). Nothing here is decided: each idea is only a candidate, and none
has become a change. The item belongs to `CX-` (cross-file checks): the part of adrlint that would change dq-design is
the immutability guard and the rule/finding model, not its record format, and it has no overview to learn from.

## What adrlint is

adrlint (command `adrlint`) is a Rust linter and formatter for MADR records in a git repository, MIT licence
("Copyright 2026 Na'aman Hirschfeld"), at 0.5.4 (released 2026-12-01; the first release, 0.1.0, was 2026-10-29). It is
one self-contained binary with no service, database or runtime. Its pitch is that "an ADR is only useful if a reader can
trust it", which needs four things a generic Markdown linter does not check: the record follows MADR, the directory is a
log with unique and contiguous numbers, the prose is clean Markdown, and accepted decisions do not change. It belongs to
the polylint organisation and was at `Goldziher/adrlint` until 0.5.1 moved it to `polylint/adrlint`; the old URL serves
the same README.

- **Units.** One architecture decision record is one file, `NNNN-slug.md`, following MADR's sections. Absent: no work
  item, task, change, question, research topic, owner or queue. The only units are the record and the directory that
  holds a log of them.
- **Ids.** The number in the filename. A log may start at `0000` or `0001` (`[adr].start`); numbers are unique and
  contiguous, are never renumbered and are never reused; a withdrawn decision keeps its file, and a gap is "the signal
  that history was edited". `allow_gaps` exists for imported histories. `adrlint new` is the only writer that assigns a
  number and creates the file with `O_EXCL`, so two concurrent calls cannot claim it.
- **Statuses.** A `status` key in YAML front matter, and the block is required on line 1 of every numbered record
  (`ADR53`). The names in use are `proposed`, `accepted`, `rejected`, `withdrawn`, `superseded` (and `deprecated` when a
  project uses it); `[lock].statuses` defaults to `accepted` and `rejected`. There is no status tag in the prose.
- **Dependencies and blockers.** Absent. One record can name another in `superseded-by` front matter, or a status of
  `superseded by ADR-NNNN`, but that pointer is not checked against the record it names. There is no graph, no readiness,
  no claim and no finish.
- **Approval and immutability.** Two separate things: `status` in front matter, and an opt-in committed manifest,
  `adrlint.lock`. The manifest holds a BLAKE3 hash of a canonical serialization of each locked record, not its bytes:
  line endings, list markers, fence styles and paragraph reflow do not change it, while a changed word, heading, link
  target or code body does. `adrlint lint` verifies the entries that exist, `adrlint lock --check` fails when the
  manifest is out of date, and `adrlint unlock <path> --reason "<why>"` removes one entry, with the lock-file diff as the
  audit trail. Creating the manifest opts in: "No file, no enforcement." This detects a change; it does not prevent one.
- **What it checks.** Structural integrity of the MADR template (`MADR01`-`MADR08`: required sections, no empty section,
  a chosen option and a rationale, heading levels and section order); local link integrity (`MADR12`: relative paths
  exist, anchors match a heading, root-relative paths exist, absolute filesystem paths are refused); external links
  (`MADR11`, opt-in, needs network, off by default); YAML front matter (`MADR21`); list-marker style (`MADR31`); the log
  (`MADR41`-`MADR44`: start value, no gap, no foreign file, no duplicate number, `NNNN-brief-description.md` names); the
  lock (`ADR50`-`ADR53`); and rumdl's `MD###` Markdown rules. It never reads source code or tests, so traceability from
  code and tests is absent.
- **Storage.** Files in the repository: the ADR Markdown, a layered `.adrlint.toml` (a global file, then each ancestor
  inward, merged key by key) and `adrlint.lock`. No database, no SaaS and no git refs; history is git's.
- **Agents.** No agent-specific workflow: no ready list, no claim, no record-what-you-found, no close. An agent runs
  `lint` (text, `--json` or `--format github`), `format --check` or `lock --check`, and `new` to allocate a number. The
  cost per session is one command and a config file it rarely reads, not an MCP schema.
- **Repairs and configuration.** `lint --fix` and `format` apply a fixed, deterministic set of fixes. Every rule takes
  `off`, `warn` or `error` in `[rules]`, a key matches every code it prefixes, the longest key wins, and an unknown key
  is an error. Findings carry a code, severity, path, line and column, an end position and a `help` where known, and a
  `fixable` flag. Exit `0` is clean, `1` a finding, `2` "the run could not complete".
- **Maturity.** 0.5.4, 151 commits, 4 stars, 0 open issues and 2 open pull requests at the time of reading; pre-1.0 but
  the README says rule IDs and configuration keys are stable, and 1.0 is on the roadmap. The release cadence is fast
  (eleven releases in about five weeks).
- **Cost.** A single binary and one config file; no service or database, and the network is touched only when `MADR11`
  is enabled. Adopting the tool itself would add a Rust binary and a second config and manifest to a checks step;
  reimplementing an idea costs no dependency.

## Where it overlaps dq-design

| Concern | adrlint | dq-design |
|---|---|---|
| Unit of record | one MADR record per file, `NNNN-slug.md` | a decision is a tagged bullet in a subsystem's `design.md` (`MI-D1`, `MI-D3`) |
| Ids | the number in the filename, start 0 or 1, contiguous | `<prefix>-D<n>`, sequential, never reused (`MI-D2`) |
| Statuses | `status` in YAML front matter | status tag in italics after the id (`MI-D3`) |
| Approval and immutability | accepted and rejected records locked by a semantic hash in `adrlint.lock`; `lock --check` in CI | approval guard against git `HEAD` (`CX-D3`) |
| Supersession | `superseded by NNNN` status or `superseded-by` key; the old record is kept and re-locked | a superseding decision, and the old tag says `superseded by XX-Dn` (`MI-D3`) |
| Structural checks | `MADR01`-`MADR08` on the record's sections | fixed grammar, fields and `Summary:` line (`MI-D5`); finding kinds (`CX-D1`) |
| Id gaps and duplicates | `MADR41b`, `MADR43`, `MADR44` | `id-gap` and duplicate id (`MI-D2`) |
| Link integrity | local paths, anchors and root-relative paths; absolute paths refused | evidence paths are checked; a link written in a decision's prose is not |
| Machine-readable findings | text, JSON and GitHub annotations, with spans, `help` and `fixable` | finding kinds (`CX-D1`); the only JSON is the overview model (`OV-D2`) |
| Repairs | `lint --fix` and `format`, with a written set of safe fixes and refusals | `check` reports; nothing is fixed for you |
| Configuration | layered `.adrlint.toml`, per-rule `off`/`warn`/`error` | `dq-design.toml`, groups and `disable_kinds` (`CX-D1`, `CX-D2`) |

The difference that matters most: adrlint checks one record format and a log of them, and stops at the file; dq-design
checks a design made of decisions, questions, research, items and changes. adrlint has no work item, no code
traceability and no overview, so most of dq-design has no counterpart. The overlap that is deep is the treatment of an
approved decision as immutable, and that is where the strongest idea sits.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **Approval held by a committed hash manifest, not only by `HEAD`.** dq-design's guard compares the working tree with
   git `HEAD` (`CX-D3`), so it sees an edit before it is committed and nothing after it. adrlint keeps `adrlint.lock`, a
   committed manifest of a hash per locked record, and `lock --check` fails a run when a locked record no longer hashes
   to its entry. The hash is over a semantic serialization, so reflow, line endings, list markers and a formatter's
   changes do not trip it, while a changed word, heading or link target does; `unlock <path> --reason "<why>"` is the
   only release valve, and the lock diff is the audit trail. For dq-design the manifest would catch an edit committed
   with the bypass set, or made on a branch and merged, which the `HEAD` comparison cannot, and its semantic form would
   let a project reformat its docs without a guard finding. Mechanism: a manifest path setting and a finding kind for a
   mismatch (`CX-D1`), with `CX-D3` deciding how an entry is released. The manifest is a second copy of the truth and is
   only as good as its review, so it is a candidate for a decision, not a small edit.
2. **A next-id allocator that is the only writer of numbers.** `adrlint new` creates the next number with `O_EXCL`, so
   two concurrent calls cannot claim the same file, and the start value is a setting. dq-design numbers by hand; two
   branches can take the same number and the duplicate is found after the merge. A `dq-design new` (or `next-id`) that
   returns the next free id for a subsystem and, given a title, writes the heading and `Summary:` line would move the
   clash from merge time to creation. It costs no new parser: it reads the tree `build` already reads. Mechanism: a
   command and the numbering rules (`MI-D2`); a decision is needed. It also answers the concurrency point raised in
   `MI-R1` idea 4, which left sequential ids in place.
3. **`check --fix` with adrlint's write discipline.** adrlint's fix path is a compact spec for a safe repairer: plan
   every file before writing any, rewrite only numbered records, never rename or renumber, never touch decision text,
   refuse a fix that changes locked content unless `--force`, do not overwrite a file edited after planning, and report
   what was fixed and what was refused. dq-design has findings with exactly one right answer (a finished id in
   `Blocked By`, `blocked` with an empty list, a Coverage row out of step). Mechanism: a `check --fix` that writes only
   the mechanical kinds; the kinds are in `CX-D1` and `CX-D2`, the command is new. This is the candidate of `MI-R1`
   idea 2; what adrlint adds is the refusal and planning rules that keep it from touching an approved decision or a
   concurrent edit. A decision is needed.
4. **Findings as data with a stable shape.** adrlint's `--format json` gives every finding a `code`, `severity`,
   `message`, `path`, `line` and `column`, plus `end_line`, `end_column`, `help` and `fixable` where known, and a
   separate `--format github` turns the same finding into a diff annotation. dq-design's `check` writes prose and its
   only JSON is the overview model (`OV-D1`, `OV-D2`). A `check --json` with those fields would let an agent or an
   editor act on a finding without parsing a message, and `fixable` would pair with idea 3. Mechanism: a new renderer
   for `check`, beside the overview's JSON, following `OV-D2`'s format-number rule and built on the kinds of `CX-D1`. A
   decision is needed.
5. **Offline link checks inside the design docs.** adrlint checks that a local relative path exists, that an anchor
   matches a heading, that a root-relative path resolves, and refuses an absolute filesystem path; external links are
   opt-in and off by default, which agrees with `CX-D7`. dq-design checks evidence paths but not a path or link written
   in a decision's prose or a research file, so a moved file leaves a dead reference that no finding reports. A
   finding kind that scans the design docs for Markdown links and checks them offline would close that. Mechanism: a new
   finding kind in a group of `CX-D2` (the `layout` group or a new one). A decision is needed.
6. **A `warn` severity between on and off.** adrlint gives every rule `off`, `warn` or `error`, matches a config key by
   longest prefix so one entry covers a family (`MADR03` for `MADR03a` and `MADR03b`), and rejects an unknown key.
   dq-design's findings are on or off (`CX-D1`, `CX-D2`), and `--strict` decides what fails. A `warn` rank would let a
   project gate on errors while still seeing a new kind, and the prefix rule would shorten `disable_kinds` as kinds
   multiply. Mechanism: a severity field on the finding kind and a setting under `[checks]` (`CX-D1`, `CX-D2`), with
   `TR-D5` deciding that a new kind is off by default. This is already a candidate from the OpenSpec and git-issues
   research; adrlint adds the mechanics but no reason dq-design needs it yet, which keeps the fit lower.
7. **`new` writes the skeleton, not only the number.** `adrlint new "<title>"` creates the next file with a title and
   `status: proposed`, so the shape is right before anyone edits it, and `init` writes a starter record too. A
   `dq-design new decision "..."` could append a `*(proposed)*` bullet with the next id and the text. Mechanism: a
   command beside `init` (`TC-D3`) and the id rule (`MI-D2`). Low fit: the text of a decision is the work, and a
   skeleton adds little beyond idea 2.

## What does not fit

- **A file per decision, with the filename as the id.** dq-design keeps a subsystem's decisions as bullets in one
  `design.md` (`MI-D1`, `MI-D3`). `NNNN-slug.md`, `MADR44` naming, the non-ADR-file rule (`MADR42`) and per-file front
  matter would split a subsystem's decisions across files and lose the single-file review that keeps them together.
- **MADR's fixed section skeleton.** Context and Problem Statement, Considered Options, Decision Outcome, Consequences
  and Confirmation, with heading levels and order enforced (`MADR01`-`MADR08`), is a different record format. Adopting
  it would replace `MI-D3`'s tagged bullet with a document template, not add a check.
- **YAML front matter as the source of status.** A status tag in the bullet is read in the same diff as the decision
  (`MI-D3`); a second `status:` field would duplicate it and need a rule for which one wins.
- **The rumdl formatter and the Markdown style rules.** dq-design has one runtime dependency (`TR-D13`) and no
  formatter. Rewriting the prose to a style would fight the hand-wrapped bullets and the approval guard, and a
  formatter is a whole dependency for a job dq-design does not have.
- **Layered per-project configuration and ADR-log discovery.** A design is one tree per repository with one config
  (`MI-D1`); nested `.adrlint.toml` files and several lock manifests solve a monorepo of independent logs, which is not
  dq-design's shape.
- **External link checking over the network.** `MADR11` contacts every host an ADR links to; `CX-D7` says the checker
  never touches the network. Only the offline half of adrlint's link rules (idea 5) is compatible.
- **GitHub annotations as an output.** dq-design's outputs are local files and a plain `check`; a GitHub-specific
  renderer is a surface without a user who asked for it. The JSON half of idea 4 is portable; the annotation half is
  not.

## Not verified

- Two repositories named `adrlint` appear in search: `polylint/adrlint` (Rust, MADR, which matches C18's one-liner) and
  `GG-25/adrlint` (a JavaScript decision-graph linter that flags contradictions, expired reviews and orphaned
  supersedes). C18 describes the former; the latter was not read. The old path `Goldziher/adrlint` also serves the
  README, and the changelog says the repository moved to `polylint` in 0.5.1; that is the URL used, but no page states
  that `polylint/adrlint` is canonical beyond the move.
- Maturity numbers (0.5.4, 151 commits, 4 stars, 0 open issues, 2 open pull requests) are from pages read on
  2026-12-07. The repository page did not render a last-commit date, so "last activity" is the 0.5.4 release on
  2026-12-01, and the two open pull requests were not read.
- Only the README, CHANGELOG, LICENSE and the issues page were read; `docs/`, `src/` and the tests were not, and the
  tool was not run. Rule behaviour is as documented, not observed.
- The README says the MADR rules are "the rules from `adr/madrlint`, with stable IDs". `adr/madrlint` is a separate
  Java project and was not read, so where adrlint's rules diverge from it is not established.
- "The manifest is committed. It is reviewed like source" is the README's claim; nothing prevents a commit that changes
  a locked record and its `adrlint.lock` hash together. My reading is that the protection is the review of the diff,
  not a mechanism, and that the same is true of dq-design's guard once a change is committed.
- `allow_gaps` is described in the configuration comment as "only for imported histories"; the pages read do not say
  what it does to `MADR41b` beyond that name.
- The pages disagree in one small place: the changelog's 0.5.3 entry says it builds on upstream `rumdl` and the 0.5.4
  entry says it builds on the `polylint-rumdl` fork instead. This affects neither the rules nor the immutable-content
  idea, so both readings are left as stated.

## Sources

- https://github.com/polylint/adrlint (README, LICENSE, issues page; read 2026-12-07)
- https://github.com/polylint/adrlint/blob/main/CHANGELOG.md (read 2026-12-07)
- https://docs.rs/crate/adrlint/latest (version, release dates, dependencies; read 2026-12-07)
- https://github.com/adr/madrlint (named by the README as the source of the rules; not read)
- https://github.com/GG-25/adrlint (a different tool of the same name; search result only, not read)
