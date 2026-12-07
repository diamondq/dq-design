# XX-Rn: what dq-design can learn from ReqView

Findings for `XX-Rn`, gathered on 2026-12-07 from the ReqView website and documentation (sources at the end). Nothing
here is decided: each idea is only a candidate, and none has become a change. The item belongs to `CS` (checks)
because the strongest overlap is ReqView's typed traceability links, the validation that keeps them consistent, and the
suspect-link flags that notice when a linked requirement changes — the ground `CS-D8` sits on; approval and reporting
overlap `CX` and `OV` only at the edges.

## What ReqView is

ReqView is a commercial requirements-management tool "powered by Git" for hardware, software and systems engineers, built
around the V-model: capture stakeholder and system requirements (and risks and tests), link them through several levels,
review and approve changes, and export specifications and traceability reports for safety-critical and information-security
standards. The problem it claims to solve is a requirements document that lives outside the code and drifts from it,
plus the audit trail a regulated product needs; its pitch is that the data are human-readable JSON in a Git or SVN
repository, reviewed and versioned like source.

- **Licence.** Proprietary, sold as an annual subscription per user (PRO €440, TEAM €600, ENTERPRISE €1800 per floating
  client, minimum three). The EULA grants a non-exclusive licence to the binary and forbids reverse engineering,
  decompiling or "any attempt to discover the source code". A FREE plan is read-mostly and caps a project at one
  document, 150 objects and one custom attribute. Nothing here can be adopted as code, only as ideas.
- **Maturity.** ReqView 2.22.5 was the current release on 2026-11-05 (`/release-notes/latest`); the documentation is
  "updated for version 2.22.4". The company, Eccam s.r.o. (Prague), states "10+ years on the market", 26k+ users and
  150+ countries, which the copyright line (2013–2026) supports. There is a public roadmap board with Considered,
  Planned, In-progress and Done columns, but no public issue tracker, so open-issue counts cannot be read.
- **Written in.** Not established. The product ships as native Windows 11+, Ubuntu/Debian, and macOS 15+ ARM
  applications plus a web application (latest Chrome, Edge or Firefox); the EULA and release notes mention GTK-era
  libraries and GPU acceleration but no language or framework is named.
- **Adoption cost.** No database and no service: a project is a folder of JSON files (`project.json`, `documents/*.json`,
  `attachments/`, `config/*.json`) or a single `.reqw` file, and collaboration is a shared drive, Git or SVN. The cost
  is the opposite of dq-design's: a GUI desktop application, a per-seat subscription, and a command line that only
  exports, opens and validates, and that "needs a display driver to launch" (CI runs it under `xvfb`). Adopting it
  would add a service-shaped editor and a second vocabulary, against `TR-D13`'s one dependency; the ideas below are
  taken from the documentation, not the program.

## What it models

- **Projects and documents.** A project holds one or more *documents* (stakeholder requirements, SRS, tests, risks),
  each with a unique document ID (`SRS`, `TESTS`) that is also the prefix of its objects' IDs. Documents are grouped in
  the UI, and the project has an optional V-model *level* and *group* used by linked projects.
- **Objects, not kinds.** A document object is a node in a numbered section tree with a heading, an XHTML description,
  and a *discussion*. Its system attributes are `id`, `heading`, `text` and `deleted`; everything else is a custom
  attribute. A requirement, a test case and a risk are the same type of object in different documents — the distinction
  lives in the document and its attributes, not in the object.
- **Ids.** An object gets an automatically generated ID unique within its document, shown in the examples as
  `SRS-83`, `NEEDS-32`, `CRD1-2`; the exported data model also carries a globally unique `guid`. The ID is never edited:
  the FAQ cites ISO/IEC/IEEE 29148:2018 for "requirement IDs must stay unchanged during the whole requirement
  life-time". Moving or copying an object into another document gives it a new ID.
- **Attributes.** Custom attributes are defined per document, not per object kind, and shared by every object in it:
  `int`, `bool`, `string`, `date`, `real`, `enum` (single or multi) and `xhtml`, with `readOnly`, `external` ("managed by
  an external tool … not persisted") and `help` flags. `external` is how a Jira or Azure DevOps field is displayed
  without being round-tripped.
- **Statuses.** No built-in status and no status roles. A project defines an `enum` attribute (usually named `status`)
  with whatever values it wants; the documented example is Draft, Ready, Reviewed, Approved, Released. Approval is a
  value in that attribute plus a resolved discussion, not a guarded state.
- **Links.** Traceability links are directed and typed. A link type has an ID, a name, a source role and a target role
  (`satisfies` / "Satisfies" / "Is Satisfied By"), and optionally a list of *suspect attributes*. Links are stored in
  the document where the link starts, can cross documents, and can point at another linked project. Copying an object
  can duplicate its links or create a single *origin* link whose links are inherited.
- **Where the truth lives.** Files in the repository. `project.json` also holds traceability configuration, export
  configurations, linked-project connections and other metadata; each `documents/<DOCID>.json` holds one document.
  Internal change history is optional (`saveHistory`), stored inside the project data. No database, no git refs of its
  own, no SaaS (the web application is a client; licence activation and the integrations do call out).
- **Absent.** Work dependencies and blockers, a ready queue or claim, decisions and questions as record types,
  changes as objects, approval with a guard, immutability of any record, ID-gap reporting, and traceability from source
  code or tests. Risks and tests exist only as documents plus link types.

## How an agent uses it

- **Find work: absent.** Requirements have status and priority attributes, but there is no queue, no `ready` and no
  "next item"; the tool models specifications, not work. A person filters a table view (`Status: Ready`) in the GUI.
- **Claim it: a document lock, not an item claim.** "Start Editing Document" locks the document's JSON file in the Git
  repository for that editor and unlocks it on "Finish Editing Document"; on a shared drive the lock is a `.lock` file.
  The granularity is the document, so two editors work on different documents of one project, and an administrator can
  force-release a lock left by a broken machine. ReqView notes that the lock is "an internal Git mechanism, which is
  ignored by other Git clients" and advises not to edit the project with other tools at the same time.
- **Record what it found: discussion, history, suspect flags.** Comments in the *Discussion* pane are the only place
  for a note ("Solved by raising the pump limit", resolved or reopened). The object history and project history record
  who changed what, when. A suspect flag records that a linked object changed. All three are written through the GUI.
- **Finish an item: not modelled.** A requirement is set to `Approved` or `Released`, its comments resolved, and the
  change committed; there is no done/evidence/coverage notion on the object itself.
- **Context cost.** An agent can read `project.json` and one document JSON per document, and the JSON schemas are
  published, so the data are machine-readable in principle. The CLI (`reqview export|open|validate|importlicense`) can
  produce DOCX/XLSX/PDF/HTML/CSV reports and validate a project, but it has no command to create, edit or link an
  object, no JSON query output, no MCP server and no documented REST API; writing the files by hand is discouraged
  because of the locks and embedded history. Running any command also requires the application to be closed and a
  display to exist.

## What it checks, and how

- **Schema and data.** Every project file and folder is validated against published JSON Schemas on open ("Validate
  files when opening", on by default) and by `reqview validate -p <file|folder>`. After the schema, the application
  checks "uniqueness of IDs and correctness of links etc."; the documentation does not list the individual checks.
- **Link integrity.** The application-level check covers links, and the UI distinguishes a broken link from a link into
  a linked project that is not loaded ("Links to unloaded projects", "Links to unexplored projects"), which it shows as
  a warning instead of a missing link. After a document moves between projects, `Bulk Redirect Links` repoints the
  dangling links.
- **Id uniqueness and gaps.** Uniqueness is checked. Gaps are not mentioned; IDs are generated in sequence and deleted
  objects are kept with `deleted: true`, so a gap appears only after a purge.
- **Traceability from code and tests: absent.** The tool never scans source code; a test is a document object linked by
  a `verification` link, and "test status" is an attribute or an imported Jira/ADO field. Nothing checks that a test
  named after a requirement exists.
- **Immutability of accepted decisions: absent.** Nothing prevents editing an `Approved` requirement; the history pane
  and the audit trail record that it changed. The nearest guards are Git commit signatures and the ability to open a
  baseline (a Git tag) read-only.
- **Enforcement.** A validator at open time and a CLI command for CI, not a hook installed for you. CI has to wrap the
  command in `xvfb-run`, which is a real cost for a headless checker.

## Where it overlaps dq-design

| Concern | ReqView | dq-design |
|---|---|---|
| Unit of record | a document object (requirement, risk, test, section) in a document | decision, question, research topic, implementation item, change (`MI-D2`) |
| Why a record exists | not modelled; a satisfaction link is the only "derived from" | the design: decisions, questions, changes (`MI-D6`) |
| Ids | document ID + sequence (`SRS-83`) and a global `guid`; immutable, regenerated on move | subsystem prefix + sequence, never reused (`MI-D2`) |
| Status | a per-document `enum` attribute with project-chosen values | one status tag per kind, each word with a fixed role (`MI-D3`) |
| Dependencies and blockers | absent; links record traceability, not order | `Blocked By` and `Depends on items` (`MI-D4`) |
| Traceability | typed, directed links (`satisfies`, `verifies`, `mitigates`), RTM columns | `Coverage` and `Reading list`, code and tests citing ids (`CS-D8`) |
| Cross-project links | linked projects, full id `SYS1/SyRS-33`, unresolved links to unloaded projects | nothing; `P-C14` is open |
| Approval | a `status` value (`Approved`) plus resolved comments and history; no guard | dated approved tag and the approval guard (`CX-D3`) |
| Validation | JSON Schema plus "uniqueness of IDs and correctness of links" on open and in `validate` | finding kinds, `--strict`, a ratchet (`CX-D1`, `CX-D2`) |
| Storage | JSON files per document in git or SVN; optional internal history | Markdown files in git (`MI-D1`) |
| Reports | RTM table views, DOCX/XLSX/PDF/HTML/CSV, Handlebars templates, a dashboard | HTML, `STATUS.md` and JSON from one model (`OV-D1`) |
| History | object and project history stored with the data, plus git | git history; `STATUS.md` takes nothing from git (`OV-D18`) |
| Ready work | absent; an exclusive document lock, not a claim | a `grep` over `Summary:` lines (documented in CLAUDE.md) |

The difference that matters most: ReqView is a specification editor with a repository behind it; dq-design is a checker
of a design tree that people and agents write in place. ReqView has no decision, question, blocker, evidence or
approval guard, so most of dq-design has no counterpart, and its one deep idea — links that know when their target
changed — is the piece dq-design lacks.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **Suspect citations: notice when a decision an item was built on changes.** ReqView's link types declare which target
   attributes make a link suspect (`heading`, `text`, `deleted`, `attachments`, custom attribute IDs); changing one
   sets a flag on every incoming link, and the reader clears it once they have re-read the change ("Clear Suspect
   Flags", per link, per direction or for the whole project). In dq-design a done item's `Covers`, Coverage row and
   Evidence name decisions, but nothing notices when a cited *proposed* decision is rewritten; the approval guard only
   stops an approved one changing in place (`CX-D3`). The fit is a stamp written when an item is marked done — the ids
   plus text hashes of the decisions it cites — and a `stale-citation` finding when a hash no longer matches, cleared
   by re-stamping. ReqView's extra lesson is the configurable set of attributes that count as a change, and the bulk
   clear; dq-design's version should recompute from the stamp rather than persist a flag, so there is no state to
   drift. Mechanism: a new field on the implementation item (fixed field names, `MI-D5`) and a new finding kind
   (`CX-D1`), over the citations `CS-D8` already scans. This changes the design, so it needs a change or an open
   question first; `doorstop.md` proposes the same idea from review fingerprints.

2. **An impact view: what cites this decision, and where the design is thin.** ReqView shows incoming and outgoing
   links grouped by link type on every object and can build a multi-level traceability matrix in one row (needs →
   requirements → tests), a filtered "missing links" view, and an exported impact-analysis report. dq-design's scan
   already finds every file and line that cites an id but deliberately discards the location for the finding
   fingerprint (`CR-D2`). Two outputs over that data need no new check: a per-decision page listing every citing item,
   test name and change, and a matrix of decisions against items against tests. Mechanism: new pages built by `build`
   (`OV-D1`, `OV-D15`); the citation locations already exist in the model. A candidate, not a decision.

3. **Unresolved cross-project citations as a state of their own.** ReqView keeps a link that points into a linked
   project that is not loaded, shows "Links to unloaded projects" instead of pretending the link is missing, resolves
   it when the project is loaded, and offers `Bulk Redirect Links` after a document moves. dq-design today silently
   skips any id whose prefix is not one of the project's subsystems, and `P-C14` asks what should happen instead. Its
   second bullet — "what happens when the checkout is missing (no finding, or a notice)" — is answered by ReqView's
   design: a visible *unresolved* state, not silence and not a `dangling-ref`. The same warning applies to a project
   that was renamed or moved: repointing is a deliberate bulk operation, never guessed from the name. Mechanism:
   `P-C14`'s project-qualified id parsing plus a finding kind (`CX-D1`); only a local checkout can be verified, which
   keeps `CX-D7`'s no-network rule. This is a note to write when `P-C14` is taken up.

4. **A published schema for the machine-readable form.** ReqView publishes JSON Schemas for every release (for 2.22:
   common, config, document, project), validates its own files against them, and points other tools at them. dq-design
   has a versioned JSON output (`OV-D2`, `"format": 1`) but no schema, so every consumer reads the renderer's source
   to learn the shape. Publishing a schema file for that output, versioned with the format number and guarded by the
   same change rule, is additive: it changes no parsing and no finding. Mechanism: a new file written by the package,
   documented beside `--json`; `OV-D2`. Small, but it needs a decision on where the file lives and whether `build`
   writes it or `init` copies it.

5. **Attributes owned by another tool.** ReqView's `external` flag marks an attribute as "managed by an external tool
   … and should not be persisted in the project data", and `readOnly` marks one the user may not edit. That is exactly
   the question deferred in `MI-Q1` and `MI-Q2`: when a tracker is imported, which fields does the design own and which
   does the tracker own, and what happens to a value on the next sync. The fit is for later: a flag on a field (or on
   the imported block) saying "owned by the tracker, never round-tripped", so an import is an upsert that cannot
   silently overwrite a local edit. Mechanism: a field rule in whatever the tracker sync adds; `MI-Q1`, `MI-Q2`, and
   `MI-D5` for the grammar. Nothing to build now.

## What does not fit

- **The GUI as the only safe writer.** ReqView's repository is technically text, but the product expects to be the
  editor: documents are locked while editing with a mechanism "ignored by other Git clients", and the docs advise
  against editing with other tools at the same time. A project whose whole point is that an agent can open, edit and
  diff a Markdown file would be fighting the tool on every change.
- **A document-level claim.** The lock is the right answer for a human editor of a whole document and the wrong unit
  for dq-design, where an item is a heading or a bullet and two sessions work in one file. `MI-D4`'s per-item
  `in progress` and the beads idea of an owner are closer; copying ReqView's lock would import the very merge problem
  it exists to avoid.
- **Attributes defined per document.** Because every object in a document shares one attribute set, ReqView tells
  users to split requirements and tests into separate documents. dq-design deliberately mixes decisions, questions,
  items and coverage in one subsystem file (`MI-D5`, `MI-D1`); splitting by kind would break the reading list and the
  prose.
- **Status values without roles.** An `enum` catches a typo, but `Approved` means whatever the project decided it
  means, and nothing checks that a value is used correctly. dq-design's checks are built on the role of each status
  word (`MI-D3`, `CX-D8`), and mapping a project's word to a role is already supported.
- **IDs regenerated on a move.** Copying or moving an object to another document gives it a new ID, which breaks the
  citations a reader already has. dq-design's ids are stable and decoupled from position (`MI-D2`); this is one place
  where dq-design is the better model.
- **Stored audit history.** ReqView writes object and project history into the project data (optionally) and offers
  panes, comparisons and reports over it. Git already holds that history for dq-design, and embedding it would bloat
  every diff; `OV-D18` is right to keep git out of `STATUS.md`.
- **Section numbering, rich text, embedded tables and attachments.** Presentation and authoring features for a
  Word-like specification; dq-design's items are plain Markdown bullets and headings that `grep` finds.
- **Handlebars report and dashboard templates.** ReqView lets a project write widgets and exports in a template
  language. dq-design's three renderings are fixed on purpose (`OV-D1`) and one documented look is easier to trust than
  project-local report code; a project that needs another format can read the JSON (`OV-D2`).
- **Git tag baselines managed through the app.** ReqView's baseline is a Git tag created from its history dialog.
  dq-design's users already make tags; there is nothing here to copy, and the word "baseline" means the findings
  ratchet (`CR-D1`), a different thing.
- **Jira, Azure DevOps, Enterprise Architect, ReqIF and Google Drive integrations.** Network calls and a sync model,
  forbidden by `CX-D7` and deferred as tracker questions (`MI-Q1`, `MI-Q2`).

## Not verified

- What ReqView is written in, and any internal behaviour beyond the published documentation. The EULA forbids
  discovering the source, and no repository, changelog or public issue tracker was available; maturity was read from
  the download page and release notes only.
- The full list of checks behind "uniqueness of IDs and correctness of links etc.". The documentation does not
  enumerate them, and the JSON Schemas themselves were not downloaded (only linked).
- Whether `reqview validate` exits non-zero on a validation failure, and whether it needs the same display driver as
  the other commands. The CLI page describes the display requirement for the application generally, not per command,
  so this was not assumed.
- The exact object ID grammar. `SRS-83`, `NEEDS-32`, `CRD1-2` and the cross-project form `SYS1/SyRS-33` were read from
  examples; whether the separator, numbering and prefix rules are fixed by the schema was not established.
- Whether the JSON files diff cleanly in practice. They are described as human-readable, but no raw document file was
  read, and the optional embedded history suggests whole-file churn; the claim "git-friendly" was therefore treated as
  the vendor's, not verified.
- Whether internal history is stored per object inside `documents/*.json` or in a separate structure. Only the
  `saveHistory` property and the history features were read.
- The roadmap's contents: the board is an embedded Productboard that returned no cards in the text fetch, so planned
  features are unknown.
- One third-party comparison page states ReqView ships "no vendor tooling" for agents. The documentation read here
  found no MCP server or write API either, but absence in the pages read is not proof.
- Prices and the FREE plan limits are as published on 2026-12-07 and may change; the documentation pages lag the
  release by one patch (docs 2.22.4, release 2.22.5).

## Sources

- https://www.reqview.com/ (home page, 2026-12-07)
- https://www.reqview.com/doc/welcome/ (documentation index, 2026-12-07)
- https://www.reqview.com/pricing/ (plans, feature comparison, FAQ, 2026-12-07)
- https://www.reqview.com/download/ (2.22.5, platforms, 2026-12-07)
- https://www.reqview.com/release-notes/latest/ (2.22.0 to 2.22.5, 2026-12-07)
- https://www.reqview.com/eula/ (licence terms, 2026-12-07)
- https://www.reqview.com/doc/file-data-format/ (project folder layout, JSON schemas, validation, 2026-12-07)
- https://www.reqview.com/doc/requirements-project/ (documents, objects, storage, templates, 2026-12-07)
- https://www.reqview.com/doc/edit-document/ (creating, deleting, moving and copying objects, 2026-12-07)
- https://www.reqview.com/doc/custom-requirement-attributes/ (attribute types, flags, status example, 2026-12-07)
- https://www.reqview.com/doc/requirements-traceability-links/ (link types, RTM, cross-project links, 2026-12-07)
- https://www.reqview.com/doc/change-management/ (history, compare, approval workflow, suspect links, 2026-12-07)
- https://www.reqview.com/doc/git-collaboration/ (Git workflow, locks, history, baselines, 2026-12-07)
- https://www.reqview.com/doc/linked-projects/ (linked projects, levels, full IDs, bulk redirect, 2026-12-07)
- https://www.reqview.com/doc/dashboard/ (metrics and widgets, 2026-12-07)
- https://www.reqview.com/doc/command-line-interface/ (commands, CI, display driver, 2026-12-07)
- https://www.reqview.com/doc/faqs/ (web vs native, collaboration, IDs, locks, 2026-12-07)
- https://www.reqview.com/roadmap/ (board categories only; cards did not render, 2026-12-07)
