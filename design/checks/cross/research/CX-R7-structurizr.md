# CX-R7 What dq-design can learn from Structurizr

Findings for `CX-R7`, gathered on 2026-12-16 from Structurizr's documentation and repositories (sources at the end), for
`P-C20`. Nothing here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `CX-`, because what Structurizr offers dq-design is how decision records are read, statused and
cross-checked next to a model, which is the cross-file check side.

## What it is

Structurizr is a "models as code" tool for the C4 model, by Simon Brown, described in its docs as the reference
implementation of C4. The DSL describes one model and produces many diagrams.

- **Editions and licence.** "All Structurizr commands are free to use except for server, which requires a license when
  using it via our prebuilt binaries." On GitHub: the main repository is Apache-2.0 (Java, 613 stars, updated 2026-12-12,
  "Latest release: 2026.09.19" on the binaries page); the CLI is Apache-2.0 and `lite` and `onpremises` are MIT, all
  three marked "Public archive". The on-premises server is licensed per installation by unique users, monthly in GBP
  (1-20 users £300 up to 1001+ £2,400), billed annually, with a 14-day trial. The cloud service's terms were not on the
  pages read.
- **Cost of adopting for dq-design.** Java 21 (or Docker) and, for the server, a licence. dq-design would not adopt it;
  it would only read the same decision files.

## What is unique about it

- **Decisions are attached to a model scope.** `!adrs <path>` in the DSL attaches a directory of decisions to a
  workspace, a software system or a container, so a decision is read next to the part of the architecture it concerns.
- **It imports the existing formats.** Built-in importers for adr-tools (the default), MADR and Log4brains, and a custom
  importer can be a class or a JAR in a `plugins` folder.
- **Status drives appearance.** An element style with the tag `Decision:Status` colours a decision by status in the
  decision view.
- **The tool is open and the model is code.** The core, the CLI and `lite` are open source (the server needs a licence),
  and an open MCP server validates and exports the DSL.

## What it models

- **Decisions.** "Each ADR has an ID, title, date and status (e.g. 'Proposed', 'Accepted', 'Superseded', etc), along with
  unstructured content written using Markdown or AsciiDoc. ADRs can either be created manually, or imported from tools
  like adr-tools."
- **Attaching.** `!adrs <path> [type|fqn]` in the DSL attaches a directory of decisions to a workspace, a software system
  or a container. The path must be relative to the DSL file. Built-in importers: `adrtools` (the default), `madr` and
  `log4brains`; a custom importer can be a class on the classpath or a JAR in a `plugins` folder. "All Markdown files in
  this directory will be imported, alphabetically according to the filename."
- **Colour by status.** An element style with the tag `Decision:Status` (for example `Decision:Adopted`) styles that
  status in the decision view.
- **Where the truth lives.** Files on disk next to the DSL. Whether the imported decisions are stored in the workspace JSON
  was not stated; using `!adrs` makes the DSL non-"portable".
- **Absent or not stated.** How an id, a date, a status and a link are parsed; which statuses are recognised; how a
  superseded link works; any link from a decision to one model element. The only linkage is the scope (workspace, system,
  container).

## How an agent uses it

- **MCP.** A free, open source MCP server (stateless HTTP; a hosted copy at `mcp.structurizr.com/mcp`) with tools to
  validate DSL (returns "OK" if parseable), parse DSL to JSON, inspect DSL for violations and export a view to Mermaid,
  PlantUML or C4-PlantUML, plus optional server create, read, update and delete tools. None of them reads or writes
  decisions.
- **Claiming and finishing.** Not applicable: Structurizr has no work items.

## What it checks, and how

- **`validate`.** "Allows you to validate a JSON/DSL workspace", with one option, `-workspace`. The page lists no ADR
  checks.
- **Inspections.** An inspection page exists and the MCP tool returns violations; it was not read.
- **Decision graph.** The UI opens "a force-directed graph that shows the connections between decisions"; how connections
  are defined is not stated.

## Where it overlaps dq-design

| Concern | Structurizr | dq-design |
|---|---|---|
| Decision record | adr-tools, MADR or Log4brains file | an entry in `design.md` (`CX-D3`) |
| Id | from the importer | prefix and number (`MI-D2`) |
| Status | Proposed, Accepted, Superseded and others | status tags (`CX-D3`) |
| Superseded link | not stated | `superseded by` and `cites-superseded` (`CX-D24`) |
| Scope of a decision | workspace, system, container | layer and subsystem |
| Immutability | none stated | the approval guard (`CX-D3`) |
| Graph | force-directed decision view | the Mermaid diagrams of the overview (`OV-D1`) |

## What dq-design could learn

1. **Scope as a first-class attachment.** A decision belongs to a level (workspace, system, container). dq-design's
   decisions belong to a subsystem, but a decision that governs a layer or the whole project is only a convention. A
   stated scope word on a decision could let the overview group and check cross-cutting decisions. It would add a tag
   part or a field in `design.md` grammar (`MI-D5`); a question would be needed.
2. **Status words drive appearance, not logic.** Structurizr styles a decision by status through a tag name. The
   dq-design overview could expose the same: a status-to-colour map in `dq-design.toml` for the HTML. It would change the
   HTML renderer (`OV-D11`); low value.
3. **Pluggable importers for other record formats.** Importing adr-tools, MADR and Log4brains folders into the tree,
   once, would help projects that already have ADRs adopt dq-design. It fits `migrate.md` (`TC-`), not the checks; a
   change would be needed.

## What does not fit, and why

- **A model-first design, with decisions attached to a diagram element.** dq-design has no model of the system, only the
  design text.
- **The licensed server.** Not adoptable; and the archived repositories show the open pieces are frozen.
- **A decision's status as a style tag.** Structurizr has no guard, so status is only cosmetic.

## Not verified

- How the importers parse id, date, status and links, and which statuses are recognised (the Java source was not read).
- Whether decisions are stored in the workspace JSON, and the `!decisions` keyword, which one page mentions and the
  language reference does not define.
- The cloud service price and terms, and the licence of Lite as stated on the docs (GitHub says MIT).
- `docs.structurizr.com/ui/decisions/` returned 404; the server decisions page was read in its place. Part of the
  language reference was summarised by the fetch tool, and the `!adrs` section was in that part.

## Sources

- https://docs.structurizr.com/dsl/adrs, `/server/decisions`, `/local/decisions`, `/dsl/language`, `/validate`,
  `/ai/mcp`, `/server/pricing`, `/binaries`, and the docs home (2026-12-16)
- https://github.com/structurizr/ (2026-12-16)
