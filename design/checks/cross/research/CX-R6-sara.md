# CX-R6 What dq-design can learn from SARA

Findings for `XX-Rn`, gathered on 2026-12-07 from SARA's repository, the pages its author published, and the
crates.io/docs.rs listings (sources at the end). Nothing here is decided: each idea is only a candidate, and none has
become a change.

The item belongs to `CX` (cross-file checks). SARA's only overlap with dq-design's enforcing machinery is graph
integrity over Markdown documents (broken references, duplicate ids, cycles, orphans), the same cross-file surface as
`CX`; it has no source or test traceability at all, so a `CS-` id would put it in a subsystem it never touches.

## What SARA is

SARA (Solution Architecture Requirement for Alignment) is a Rust CLI that reads requirements and architecture documents
from one or more git repositories and builds a knowledge graph from their YAML frontmatter, so that links, coverage and
changes can be queried and validated. It is by Christophe Le Douarec (`cledouarec`), Apache-2.0, at 0.12.5 released on
2026-12-03, first on crates.io on 2026-01-16, 237 commits, 143 stars, 9 forks and 3 open issues (all feature requests:
a pre-commit hook, ReqIF import/export, rendered output). Its pitch is that "requirements are too important to be
trapped in a proprietary system": no database, server or subscription, plain Markdown in git, and a hierarchy aimed at
systems engineering with separate hardware and software branches.

- **What it costs to adopt.** A Rust binary (`cargo install sara-cli`, or Nix), plus OpenSSL through `git2` if built
  from source. Configuration is one `sara.toml` (`[repositories] paths`, `[validation] strict_mode`, `[output]`,
  `[templates] paths`, `model_schema`); `SARA_CONFIG` picks the file and `NO_COLOR` turns off colour. There is no
  service, database or network call: the MCP server speaks over standard input and output. Running it beside dq-design
  would not work, because dq-design's items are bullets inside `design.md` and SARA needs one frontmatter per item.
- **Items and ids.** One item is one Markdown file: `id`, `type`, `name`, an optional `description`, typed fields and
  relation lists in YAML frontmatter, with a free-form Markdown body SARA does not parse for structure. The ten built-in
  types form a hierarchy (Solution, Use Case, Scenario, System Requirement, System Architecture, Hardware Requirement,
  Software Requirement, HW/SW Detailed Design, Architecture Decision Record); a YAML model schema can replace or extend
  them at runtime. Each type declares a `prefix` and an `id_format` template (`{prefix}-{seq:03}`, `{year}`, `{date}`,
  `{uuid4}`, `{uuid7}`); `sara init` suggests the next number by scanning the repositories, refuses an id another item
  already holds, and `sara check` warns when an id does not match its type's format. No project-wide sequence and no
  gap rule.
- **Statuses and approval.** Only the Architecture Decision Record has a status: a required enum field with `proposed`,
  `accepted`, `deprecated` and `superseded`, plus a required `deciders` list and a `supersedes` link. Nothing else has
  a status. There is no approval or immutability: `sara edit` rewrites the name, fields and relations of any item,
  accepted ADRs included, and nothing compares the working tree with history.
- **Links.** Six pairs of typed relations with inverses: `refines`/`is_refined_by`, `derives_from`/`derives`,
  `satisfies`/`is_satisfied_by`, `justifies`/`justified_by`, and the peer relations `depends_on`/`is_required_by` and
  `supersedes`/`superseded_by`. One direction is declared and the inverse is inferred; the type's `allowed_targets`
  make the validity matrix, so a Scenario cannot `derives_from` a Solution. Peer `depends_on` is documented as an
  informative prerequisite and has no scheduling meaning.
- **Storage.** The working tree is the truth; `check --at REF` and `diff` read committed states out of git objects. No
  database, no refs store, no export file.
- **Agents.** Everything is a CLI call, most with `--format json`; `sara mcp` adds eight MCP tools
  (`sara_search_items`, `sara_get_item`, `sara_trace_item`, `sara_analyze_impact`, `sara_validate`,
  `sara_describe_model`, `sara_create_item`, `sara_update_item`). Read tools never write; write tools validate every
  input and only write Markdown inside the configured repositories; files are re-read on every request, the model
  schema once at startup. There is no work item, no ready query, no claim and no finish: an agent uses SARA as a
  reference library, not as a tracker.
- **Checks.** `sara check [--at REF] [--strict] [--format json] [-o FILE]` runs eight rules and exits 1 on any error, 0
  otherwise. Errors: broken references, duplicate identifiers, circular references (Tarjan components over primary
  relations, including `depends_on` and `supersedes`), invalid relationships for the item types, and metadata
  (required fields non-empty; a `specification` must contain an RFC2119 keyword such as MUST or SHALL). Warnings:
  redundant relationships (both sides declare the same link), orphan items (no upstream parent; the hierarchy root is
  exempt) and ids that do not match their type's `id_format`. Strict mode promotes every warning to an error and also
  fails when a configured path was skipped during the scan. Enforcement is a CLI or CI step; there is no hook yet and
  no baseline, so strict is all or nothing.
- **Reports.** `sara report coverage` gives a percentage per type and lists the incomplete items;
  `sara report matrix` gives the cross-reference table; both in text, JSON, CSV and HTML. `sara query ID` walks
  upstream or downstream with `--depth` and `--type`, and prints a text tree or a Mermaid flowchart; `sara diff REF1
  REF2` compares the graphs at two git references and reports added, removed and modified items with field-level
  changes, plus added and removed relationships, with `--stat` and JSON.

## Where it overlaps dq-design

| Concern | SARA | dq-design |
|---|---|---|
| What a design is | one item per Markdown file, YAML frontmatter, free body | one docs tree, items are bullet lines (`MI-D1`) |
| Kinds of item | ten document types, data-driven | five kinds, fixed (`MI-D2`) |
| Ids | type prefix, `id_format` template, `init` continues the sequence | subsystem prefix and number (`MI-D2`) |
| Statuses | only ADRs, a four-value field | a tag per decision, question and research (`MI-D3`) |
| Approval | none; an accepted ADR is editable in place | approval guard comparing with git `HEAD` (`CX-D3`) |
| Links between items | six typed pairs, inverse inferred, one side declared | both sides written (`settles`/`settled by`), change `Spawned:` (`MI-D10`) |
| Blockers | peer `depends_on`, informative only | `Depends on items` and `Blocked By` (`MI-D4`) |
| Ready work | absent | a `grep` over Summary lines (no decision) |
| Broken references | `check`: errors, with the file named | `dangling-ref`, `cites-superseded`, `reading-unknown` (no decision) |
| Cycles | `check`: all primary relations | `depends-cycle`, item dependencies only (no decision) |
| Orphans | `check`: no upstream parent, warning | closest is `coverage-missing`, a decision absent from a Coverage table (no decision) |
| Id gaps | not checked | `id-gap` (`MI-D2`) |
| Code and test traceability | absent | `CS-D8` |
| Overview and reports | coverage, matrix, query, Mermaid | one model, three renderings (`OV-D1`) |
| Change review | `diff` between git references | approval guard only (`CX-D3`); no diff |
| Storage | Markdown in git | Markdown in git (`MI-D1`) |
| Agent interface | CLI and an MCP server | CLI only, never the network (`CX-D7`) |
| Several repositories | one graph over several paths | one docs folder, one README (`MC-D5`) |

The difference that matters most: SARA models *documents and their links*; dq-design models *decisions and the work
that follows from them*. SARA has no work item, no approval and no code reference, so most of dq-design has no
counterpart. The overlap is the enforcement half: both refuse a broken reference, a duplicate id and a cycle, and SARA
adds an orphan rule dq-design does not have.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A `diff` command over git references.** Mechanism: the command set (`TC-D59`), the JSON shape (`OV-D2`), and the
   git reads the approval guard already does (`CX-D3`). SARA rebuilds both graphs out of the commits and reports what
   was added, removed and modified, field by field, with added and removed links and a `--stat` summary. A
   `dq-design diff <ref> [<ref>]` would answer "what does this branch change in the design" before a merge: a new
   decision, a question settled, an item withdrawn, a blocker rewired, a change accepted — as ids, not as a Markdown
   diff that buries an approval among reflowed prose. It needs no new dependency, since the approval guard already reads
   decisions from `HEAD`. Candidate: a new command and a change or question on its scope (items only or changes too,
   body text or not, and whether a modified approved decision is shown as a finding).
2. **`check --at <ref>`.** Mechanism: `check` and the command set (`TC-D59`), reusing the git helper behind the guard
   (`CX-D3`). SARA validates the committed state, so CI checks the commit rather than whatever the working tree holds
   at that moment. dq-design's `check` reads the working tree, while its guard already parses `HEAD`; a `--at` option
   would let a session check a branch's design without checking it out, and tighten the "clean before commit" rule to
   the thing that is actually committed. Candidate: a new option; the cost is that the check then needs the whole tree
   from a ref, not only the decisions, and the paths and evidence must resolve against that tree.
3. **An edit command that rewrites one `Summary:` line.** Mechanism: the Summary line grammar (`MI-D4`) and the command
   set (`TC-D59`). SARA's `sara edit <ID>` changes only the frontmatter entries whose value changes, re-parses the
   patched file before writing, refuses to write when the patch would break it, and reports links that survive because
   the other file declares them. dq-design's line carries five fields and is edited by hand, which is where
   `blocked-by-finished`, `blocked-by-unknown` and stale statuses come from; a `dq-design rm-status` or
   `dq-design set example-XX-I3 done --blocked-by ""` that rewrites that one line and nothing else would remove a class of
   findings and the multi-file ritual CLAUDE.md describes. Candidate: a new command; `MI-D4` defines the line it edits.
4. **A matrix rendering of the model.** Mechanism: the overview's renderings (`OV-D1`) and its JSON (`OV-D2`). SARA's
   coverage report is a percentage per type with the incomplete items listed, and its matrix is a cross-reference table
   with text, JSON, CSV and HTML output. dq-design has the data — decisions, Coverage rows, Evidence, tests — but
   renders counts and detail pages, while the Coverage table that holds the traceability is hand-kept (`MI-D5`). A
   matrix or CSV view of decision to item to test would give an audit read of the same model without adding a source of
   truth. Candidate: a fourth rendering, or a `build` option.
5. **A generated layer diagram for the README.** Mechanism: the README grammar (`MI-D5`) and the overview build
   (`OV-D1`). SARA prints a traversal as Mermaid (`sara query --format mermaid`), with the types as classes. dq-design's
   layer diagram is written by hand and `layer-direction` reports a `Depends on` edge the diagram lacks, so the two are
   kept in step by a finding. Writing the Mermaid block from the same model the overview uses would remove that
   finding's cause. Candidate: a `build` option that rewrites one fenced block, with the README grammar unchanged.
6. **One side of a settled pair.** Mechanism: the status tags (`MI-D3`) and the `settled-*` findings. SARA infers the
   inverse of every link and warns when both sides declare it (`redundant`); dq-design requires both tags to agree and
   checks it. Deriving `settled by` from `settles` (or the reverse) would remove one hand-kept side and four findings.
   It changes what a reader sees next to a question, so it is a question on `MI-D3` first, and its fit is low because
   the second tag is also the pointer a reader follows.

## What does not fit

- **One item per file with YAML frontmatter.** dq-design's decisions are bullets in `design.md`, several per file, and
  the status sits in the line a person reads (`MI-D1`, `MI-D3`). One file per decision would make the design a folder
  of stubs and lose the property that a decision is one reviewable line.
- **A data-driven model schema.** SARA's schema language declares item types, typed fields, enum values, relation pairs,
  allowed targets and id formats, and a custom schema *replaces* the built-in model. dq-design's grammar is fixed on
  purpose (`MI-D5`) with status words as the only configurable vocabulary (`MC-D3`); a schema file would make every
  check depend on something that can itself be wrong, and it would cost a new dependency (`TR-D13`).
- **Statuses only on decisions of one type.** SARA's status is an ADR field and nothing guards it; dq-design's guard
  needs a status on every decision (`CX-D3`). There is nothing here to adopt.
- **Enforcing RFC2119 wording.** SARA fails `check` when a `specification` lacks MUST/SHALL/SHOULD. dq-design's
  decisions are prose for people and an approved one is guarded verbatim (`CX-D3`); a wording rule would duplicate a
  style guide and reject text that is deliberately not a requirement.
- **`depends_on` as an informative link.** dq-design's `Blocked By` drives readiness and produces findings (`MI-D4`);
  copying the "documented but not enforced" half would remove the point of the field.
- **Aggregating several repositories into one graph.** SARA merges paths, other git repositories included, because its
  users split hardware and software specs across teams. dq-design's design is one tree with one README, one overview and
  one project-wide change numbering (`MI-D1`, `MI-D7`, `MC-D5`); a second root would break the rollup and make the
  overview's rows ambiguous.
- **An MCP server.** It is a new process and a new protocol surface to keep in step with the grammar. dq-design's files
  are already readable by any agent and its checks make no network calls (`CX-D7`); the server would add a dependency
  (`TR-D13`) to serve a model `build` already renders.
- **`check --format json -o FILE`, and a JSON report that includes every item.** dq-design's `check` writes nothing
  (`TC-D2`) and speaks through its exit code (`TC-D5`); the state SARA serialises is what `build` already writes.
- **Strict mode without a baseline.** Promoting every warning to an error is what the ratchet replaced in dq-design
  (`CR-D1`): a project adopting the tool would fail on every orphan it already had. The ratchet and `disable_kinds`
  already cover the two needs strict has.
- **Id templates, `{uuid4}` and `init`'s sequence scan.** Readable sequential ids are a dq-design decision (`MI-D2`);
  the branch race is caught by the duplicate-id check after a merge, and hash or UUID ids were already weighed in the
  Beads research (`MI-R1`).

## Not verified

- Nothing was installed or run. Behaviour comes from the source at `main` (0.12.5) and the README; the output shapes
  come from the formatting code, not from seeing a command print.
- The tutorial says peer `depends_on` is "purely informative" and not validated, while the README says a cycle across
  peer relations is reported like any other. I used the rule's source: cycles are found over all primary relations and
  `depends_on` is in that set, but `depends_on` has no scheduling or readiness meaning.
- Whether the orphan rule exempts anything beyond the hierarchy root: the rule's comment says Solutions may be roots, and
  the test covers only that case. An ADR that justifies nothing may or may not be reported; not tested.
- The exact wording and count of the findings, and whether `sara check` exits non-zero for warnings under `--strict`
  only: read from `report.is_valid()` and the strict promotion in `validator.rs`, not observed.
- Coverage-report semantics: what "complete traceability" requires per type was read from the struct and the tutorial's
  description ("a requirement with no downstream item"), not from the report code.
- Usage figures (stars, forks, issues) are the GitHub page on 2026-12-07 and move; that version 0.12.5 is the latest
  comes from the tags page, docs.rs agreeing. The crates.io creation and update dates were seen only in a search
  snapshot, not on a fetched page.
- The author's name comes from the blog's pages, not from a page that states repository ownership; the account is
  `cledouarec`.
- The MCP server's context cost: only the README's claim that it "keeps its context small"; no token figures were read,
  and no comparison with the CLI exists (unlike Beads, which gives one).
- The definitions of the eight validation rules are the rule files'; `duplicates` and `broken_refs` were read only
  through the validator's registration and the tests.

## Sources

- https://github.com/cledouarec/sara (README, command table, model schema, MCP tools, licence)
- https://github.com/cledouarec/sara/tags and https://github.com/cledouarec/sara/issues (versions, activity)
- `sara-core/src/validation/`: `validator.rs`, `rule.rs`, `rules/{broken_refs,cycles,duplicates,id_format,metadata,orphans,redundant,relationships}.rs`
- `sara-core/src/service/{diff,edit}.rs`, `sara-core/src/graph/diff.rs`, `sara-core/src/schema/builtin.rs`
- `sara-cli/src/commands/{check,diff}.rs`
- https://docs.rs/sara-core/latest/ (`DiffOptions`, `CoverageReport`, `KnowledgeGraph`, module list)
- https://embedded-leadership.com/posts/sara-getting-started/ (2026-04-11)
- https://embedded-leadership.com/projects/sara/
