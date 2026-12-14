# CS-R4 What dq-design can learn from OpenFastTrace

Findings gathered on 2026-12-07 from the OpenFastTrace repository, user guide and specification (sources at the end);
the id is the writer's to assign. Nothing here is decided: each idea is only a candidate, and none has become a
change. This belongs to `CS` (source traceability), because what OpenFastTrace overlaps most is the path from an id in
a design document to the code and tests that cite it, so its ideas would change the source scan, the Coverage table
and the traceability report rather than the work-item model.

## What OpenFastTrace is

OpenFastTrace (OFT, command `oft`) is a "requirement management and tracing suite" written in Java. It checks "whether
you actually implemented everything you planned to in your specifications" and helps remove parts that became
obsolete. The claim is deliberately narrow: the authors say existing tools are "mostly optimized for producing proof
that you worked according to process", and set out speed, automation, usefulness and platform independence as the
goals instead, so that tracing runs from a script or a build and costs little time.

- **Licence.** GPL-3.0 (`LICENSE.txt`, shown as "GPL-3.0 license" on the repository). Its agent skills live in a
  separate repository under MIT, explicitly because the GPL would otherwise reach the skill files.
- **Maturity.** 4.12.1 was released on 2026-11-27, after 4.12.0, 4.11.0 and 4.10.0 in the preceding ten weeks. The
  project turned ten on GitHub in 4.5.0 and its lifecycle table starts at 0.x in 2017. The repository had 224 stars,
  45 forks, 27 open issues and one open pull request on the day it was read. A 5.0 line is planned for 2027-10-01;
  4.x is supported until then. It is actively developed, not archived.
- **What it needs.** Java 17 or later; the earlier 3.x line needed 11 and 2.x needed 8. It is shipped as a JAR, a
  Debian package, a Homebrew formula, a JBang app, Maven and Gradle plugins, and native executables for Linux, macOS
  and Windows. The build is a Maven multi-module reactor: api, core, one module per importer, exporter and reporter,
  and `product` for the CLI.
- **Cost to dq-design.** Adopting it whole would mean a Java runtime, a second build step and a GPL-3.0 tool next to an
  Apache-2.0 package (`TR-D3`), so no code could be taken over; a second runtime dependency also goes against
  `TR-D13`. At trace time it needs no service, database or network call. The ideas below cost nothing but design work.
- **Agents.** The repository carries an `AGENTS.md` for contributors and points at a separate MIT skills repository
  (a tracing skill, a spec-driven-development skill and a reverse-specs skill), so the project has thought about agents
  as readers of its output.

## What it models

- **Unit of work.** A *specification item*: an id, an optional title, status, description, rationale, comment,
  `Covers:`, `Depends:`, `Needs:` and `Tags:`. Items are written in Markdown or RST documents (a heading may serve as
  the title), or imported from a coverage tag in a source comment.
- **Ids.** `artifact-type~name~revision`, for example `dsn~validate-authentication-request~1`, with `#` allowed in
  place of the second `~` so that Markdown does not render the id as strikethrough. The artifact type is a free string
  of ASCII letters; the established names are `feat`, `req`, `arch`, `dsn`, `impl`, `utest`, `itest`, `stest`, `uman`
  and `oman`, but a project may add its own. The name is Unicode letters, digits, `_`, `-` and `.`; the revision is a
  number from zero. Ids are names, not sequence numbers.
- **Revision as history.** The revision is the only versioning mechanism: raising it "voids all existing links to this
  item so that authors linking to the item know they have to check for changes". A link to a lower revision is
  *outdated*, a link to a higher one *predated*, and both are defects. There is no stored copy of the old wording.
- **Statuses.** `draft`, `proposed`, `approved` and `rejected`, optional per item, written on one line (`Status:
  draft`) before the description. The status filters imports and exempts `rejected` items from defect counting. It
  carries no date, no transition and no protection.
- **Links.** `Covers:` names the ids an item covers, `Needs:` names the artifact types that must cover it, and
  `Depends:` names ids it depends on (the writing guide says this has no effect on the plain or HTML report today).
  Coverage tags in source point the other way: `[impl->dsn~x~1]` imports an implementation item that covers the design
  item, with a name generated from the file when the tag gives none.
- **Where the truth lives.** Files in the repository: specification documents, source comments, `.feature` scenarios
  and, for legacy compatibility, ReqM2 XML. No database, no service, no git refs.
- **Absent.** No work items, assignees, claims, leases, ready-work query, blockers or priorities. No change or request
  object; a change is a revision bump. No approval guard, no history of an item, no baseline or suppression list. No
  numbering, so no gaps. No separation between a requirement and a design decision: both are items whose kind lives in
  the artifact type.

## How an agent uses it

- **Finding work.** There is no ready list. An agent runs the trace and reads what is not covered: `oft trace -v
  direct_failures` lists the items with defects they own, `-v failures` lists all defective items. A negative result
  is a non-zero exit, so a build step fails on it. Finding the next task and finding a coverage gap are the same act.
- **Claiming.** Absent. Two agents editing the same specification documents collide only at merge time, like any two
  branches.
- **Recording what it found.** An agent adds a coverage tag where the code is, or a specification item where the
  requirement is. There is no journal and no "found while working" link.
- **Finishing.** The item's `Needs:` list is satisfied by providers and its incoming links become "covered shallow";
  when every provider is itself covered, the item is "covered deeply". The trace turns from `not ok` to `ok`.
- **Cost per session.** One command and the part of the report it reads; `-v quiet` prints nothing and leaves only the
  exit code, `-v summary` the counts. There is no MCP schema to load. In its own repository the agents read
  `AGENTS.md` and run `mvn verify`, which includes a self-trace script.
- **Machine-readable output.** Reports are plain text or a single-file HTML page; a SpecObject-derived XML report
  (`aspec`) exists, and a JSON report and exchange format are planned for 5.0.

## What it checks, and how

- **Link integrity, both ways.** Outgoing links are `Covers`, `outdated`, `predated`, `ambiguous`, `unwanted` or
  `orphaned`; incoming links are `covered shallow`, `covered unwanted`, `covered predated` or `covered outdated`. All
  but the first of each list are defects. A link to an id that does not exist is *orphaned* and fails the trace, not
  only a warning.
- **Id uniqueness.** Enforced: two items with the same id make both "ambiguous", and the report says so.
- **Gaps.** Not applicable: ids are names, not numbers, so there is no sequence with a hole in it. The counterpart is
  an item whose `Needs:` artifact type has no provider: *undercovered*.
- **Traceability from code and tests.** The main feature. The tag importer recognises coverage tags in dozens of
  extensions (programming languages, configuration, markup, PlantUML and more), the Markdown and RST importers accept a
  tag in a standalone single-line comment, and the Gherkin importer turns tagged scenarios into items. A test is
  covered simply by carrying a tag.
- **Coverage completeness.** `Needs:` is per item, and *deep coverage* walks the chain recursively. Direct defects (the
  item itself) are distinguished from transitive defects (a provider further down is broken).
- **Link cycles.** Detected and reported.
- **Immutability of accepted decisions.** Absent. `approved` protects nothing and nothing compares the working tree
  with git. The revision number is the closest thing: it marks old coverage as stale instead of preventing an edit.
- **How it is enforced.** The exit status and the build plugins: Maven or Gradle runs the trace during `verify`, and
  CI fails. There is no git hook and no validator run by hand. Import filters (`-w` wanted statuses, `-a` wanted
  artifact types, `-t` wanted tags, `-i` ignored artifact types) support "partial tracing", so one team can check its
  slice without the missing lower levels being reported as defects.

## Where it overlaps dq-design

| Concern | OpenFastTrace | dq-design |
|---|---|---|
| Unit of work | specification item, with title, description, rationale | decision, question, research, implementation item, change (`MI-D2`) |
| Why the work exists | rationale and comment fields; no change object | changes and `Spawned:` (`MI-D6`) |
| Ids | artifact type + name + revision; names, not numbers | subsystem prefix + kind letter + sequence (`MI-D2`) |
| Changing an item | raise the revision; old links become "outdated" | supersede it and keep the old text (`CX-D3`) |
| Status words | `draft`, `proposed`, `approved`, `rejected`, optional | fixed roles per kind, approval carries a date (`MI-D3`) |
| Human approval | none enforced; `approved` is a label used for filtering | approval guard against git HEAD (`CX-D3`) |
| Dependencies | `Depends:`, documented as having no effect on reports | `Depends on items`, kept as history (`MI-D4`) |
| Blockers and ready work | absent | `Blocked By`, found with a `grep` (`MI-D4`) |
| Traceability from code | coverage tags in comments, dozens of file types | id in a comment and a test named after it (`CS-D1`, `CS-D8`) |
| Traceability from docs | comment tags in Markdown and RST, Gherkin, the `uman` type | manual page `<!-- covers: -->` (`CX-D4`) |
| Coverage completeness | `Needs:` per item and deep coverage | one Coverage row per decision (`MI-D5`) |
| Link integrity | six outgoing and four incoming link statuses; a broken link is a defect | `dangling-ref`, `cites-superseded` (`CX`) |
| Cycles | link cycles detected | `depends-cycle`, `layer-direction` |
| Report | plain text or single-file HTML, summary with direct and transitive counts | HTML, Markdown, JSON (`OV-D1`) |
| Existing findings | no baseline: every defect counts | baseline ratchet (`CR-D1`) |
| Network | none at trace time | none (`CX-D7`) |

The difference that matters: OFT traces *requirements to whatever covers them* and calls the result pass or fail.
dq-design tracks *decisions with an approval history* and the work that answers them, of which code coverage is one
check. OFT is further along at showing, per item, exactly which coverage is missing and why; dq-design is further
along at saying what an item means and whether it may change.

## What dq-design could learn

Roughly in order of how well each idea fits dq-design as it is.

1. **Declare what must cover a decision, per decision.** OFT's `Needs:` sits on each item and is enforced: an item
   that asks for `impl, utest` and has only one of them is undercovered. dq-design's Coverage table is per decision
   too, but a row may say `none` with a reason and the item is accepted, so "this decision is implemented but has no
   test" passes unless the author chose to write a test prefix. A declared "needs" value (code and test, or manual
   only, or none) checked against the row would turn an author's assumption into a finding. Mechanism: the Coverage
   table and its findings; the fixed section grammar is `MI-D5`, so this is a new optional field or column and a new
   finding kind, defined by a new decision that changes `MI-D5`.
2. **Treat a manual page as one more lane of the trace.** OFT has no special manual check: `uman` and `oman` are
   artifact types like any other, so one report says whether an item is covered in design, code, test and manual.
   dq-design keeps the manual page in a separate check group with its own keyword (`CX-D4`), and the overview (`OV-D1`)
   cannot show at a glance that a decision is implemented and tested but has no manual page. Adding a manual column to
   the Coverage table (or the overview) would put the three lanes side by side. Mechanism: `CX-D4` and the Coverage
   table; the column is new.
3. **A revision number that makes old coverage stale instead of silent.** In dq-design an id is permanent: code cites
   `example-PC-D5` forever, and if the decision's meaning changes while it is still proposed, the citation stays valid and
   looks up to date. OFT answers this by raising a revision, which turns every existing link into an "outdated" defect
   that someone must look at. dq-design's approval guard covers only approved decisions and the supersede mechanism
   keeps the old text, both of which dq-design wants to keep; a revision would sit beside them, marking citations of a
   revised item rather than replacing the history. Mechanism: the id shape and the citation rule (`MI-D2`, `CS-D8`)
   plus a new finding kind; this is a new decision, because it changes the id grammar.
4. **A partial check, so one session can check its slice.** OFT's import filters (`-a`, `-i`, `-w`, `-t`) let a team
   trace only the artifact types it owns, which is how the tool is used "layer by layer according to team roles". A
   dq-design session that touches one subsystem currently runs the whole tree; a `check --scope <subsystem|layer>`
   (with the cross-file checks that reach outside reported as notices) would let it see its own result first.
   Mechanism: the `check` command and its exit codes (`TC-D59`, `TC-D5`); a new option and probably a new finding
   severity.
5. **Point from an id to its definition, not only its name.** OFT's `--show-origin` and verbosity levels print
   `<absolute path>:<line>` for an item, "recognized by most IDEs and automatically turned into a link". dq-design's
   findings already name a file, and `OV-D1` renders the overview, but an id there is text with no line behind it. The
   HTML page could carry the definition's line for each id. Mechanism: the HTML rendering in `OV-D1`; no decision
   changes, only the page.
6. **Report a defect as direct or inherited.** OFT separates "this item is missing coverage" from "one of its
   providers is missing coverage", so a reader looks at the root cause. dq-design's blockers already force a chain to
   be resolved before an item can be `done` (`MI-D4`), so a transitive coverage defect is mostly impossible by
   construction; the idea fits only as a reporting distinction in the overview (`OV-D1`), for a subsystem whose items
   are done but whose decisions are not, which is worth less than it first looks.
7. **A way to keep examples out of the parse.** `<!-- oft:off -->` and `<!-- oft:on -->` exclude a block of Markdown
   from import, so a document can show ids as examples without them counting. dq-design's own examples sit in `docs/`
   and `examples/`, outside the docs tree, so the need is small; it would matter for a research or design file that
   quotes item syntax. Mechanism: the item reader and the files it skips (`MI-D1`); a small new convention, no
   decision unless it becomes a marker the parser honours.

## What does not fit

- **Copying code.** GPL-3.0 against the Apache-2.0 package (`TR-D3`); nothing here can be lifted, only the ideas.
- **A Java toolchain beside the Python one.** A JAR or Maven/Gradle plugin is a second runtime and build step, which
  is the kind of cost `TR-D13` exists to keep down.
- **A chain of artifact types (`feat -> req -> arch -> dsn -> impl/utest/itest`).** dq-design has one kind of decision
  and no requirement/design split; introducing an artifact-type axis would duplicate the layer and subsystem
  structure and make every reference name a type.
- **An open status vocabulary.** OFT's experience is that statuses work as import filters and as an exemption
  (`rejected`), with no dates and no protection. dq-design's fixed roles and approval dates (`MI-D3`, `MC-D3`) are
  doing a different job and should stay.
- **Revision instead of supersede.** Replacing the old text and bumping a number would lose the wording that
  `CX-D3`'s guard and the `cites-superseded` checks depend on. If a revision is taken up, it must be an addition
  (see idea 3), never a replacement.
- **`Depends:` with no effect on the report.** Per the writing guide it only reaches the SpecObject export; that is
  a field with no check behind it, the opposite of `MI-D4`.
- **Tags, per-directory short-tag configuration and the SpecObject/ReqM2 import.** Legacy from Elektrobit's ReqM2,
  and the project's own lifecycle page schedules the last two for removal in 5.0.
- **The plugin architecture.** Importers, exporters and reporters load from JARs with a class loader per plugin. That
  is the right answer for a Java tool with many format vendors and the wrong one for a package with one dependency.
- **Gherkin scenarios as specification items.** dq-design tests cite ids in their names (`CS-D8`) and their bodies
  stay code; making scenario steps the description of an item would put prose in two places.
- **"Every defect is absolute".** OFT has no baseline, because it is usually adopted at the start of a project. An
  adopted tree needs the ratchet (`CR-D1`); this is a difference to keep, not a gap to close.

## Not verified

- That `Status:` has no effect beyond import filtering and the `rejected` exemption. No page read shows a check on
  `approved`, and none mentions history; I read it as a label. If a guard exists, it is not documented where I looked.
- The exit codes disagree between pages. `design.md` says `0` for a successful trace and `1` for a negative result;
  `usage.txt` says `0` success, `1` OFT error and `2` command-line error. Both agree that a negative trace is
  non-zero. I used the `usage.txt` wording for the command-line distinction and the `design.md` wording for "negative
  result".
- The XML/`aspec` report format: only its existence and the planned JSON replacement were read, not
  `xml_tracing_report.md` or the schema.
- The 5.0 removals (SpecObject, short tags) are planned for a release dated 2027-10-01, not shipped.
- Star, fork, issue and pull-request counts are a snapshot of 2026-12-07 and change; "actively developed" rests on the
  release dates read that day.
- The skills repository was read through its README only; the skill texts were not read, so how an agent is told to
  run and interpret a trace is inferred from the main `AGENTS.md` and the user guide.
- Whether OFT can run fully offline was not tested. The tool itself appears to make no network call, but JBang and
  Maven fetch the JAR on first use.
- The exact number of supported file extensions ("dozens") is my summary of a long list, not a count in the
  documentation.
- C18 calls the source markers "fulfillment tags"; OFT's own term is "coverage tags". The pages read use only the
  latter, and this file uses "coverage".

## Sources

- https://github.com/itsallcode/openfasttrace (README, `LICENSE.txt`, repository header, release list)
- https://github.com/itsallcode/openfasttrace/releases (4.12.1, 4.12.0, 4.11.0, 4.10.0, 4.9.0 to 4.4.0)
- `README.md`, `AGENTS.md`, `core/src/main/resources/usage.txt`
- `doc/terminology.md`
- `doc/user_guide/user_guide.md`, `introduction/concepts_and_terms.md`, `reference/oft_command_line.md`,
  `reference/input_format_support.md`, `reference/report_summary.md`, `use_cases/use_cases.md`,
  `use_cases/writing_a_specification.md`, `use_cases/understanding_and_fixing_broken_requirement_branches.md`
- `doc/spec/system_requirements.md`, `doc/spec/design.md`
- `doc/user_guide/product_lifecycle/product_lifecycle.md`
- https://github.com/itsallcode/openfasttrace-ai-skills (README)
