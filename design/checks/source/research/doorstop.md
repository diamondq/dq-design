# XX-Rn: what dq-design can learn from Doorstop

Findings for `XX-Rn`, gathered on 2026-12-07 from the Doorstop repository (README, `pyproject.toml`, changelog, CLI and
server source) and its Read the Docs pages for the item, document and tree reference, creation, validation, publishing,
reordering and interchange, the scripting API, the web server and the desktop client (sources at the end). Nothing here
is decided: each idea is only a candidate, and none has become a change. The item belongs to `CS` (checks) because the
strongest overlap is Doorstop's validation of links and of the files its items point at, which is the ground `CS-D8`
sits on; its publishing overlaps `OV` only at the edges.

## What Doorstop is

Doorstop is a requirements-management tool in the specification sense, not the tracker sense: "requirements management
using version control", where each linkable item (a requirement, a test case) is a file in the repository, the items in
a folder form a document, and documents form a tree. It claims to solve the problem of a requirements document that
lives outside the code and drifts from it: the text is reviewed in the same diffs as the code, and links between items
are validated on every run.

- **Licence.** LGPLv3 (`LICENSE`, `pyproject.toml`, README). That is weaker than dq-design's Apache 2.0 for anyone who
  wanted to embed the code, but only the ideas are being taken.
- **Written in.** Python 3.10+, managed with Poetry, on PyPI as `Doorstop`. Three console scripts: `doorstop`,
  `doorstop-gui` (an experimental Tk desktop client) and `doorstop-server` (a Bottle web server).
- **Maturity.** Release v3.2 in July 2026; the classifier is "Production/Stable" and the changelog reaches back to
  0.0.1 in 2013. The `develop` branch had commits in December 2026, so it is active; the repository page showed 39 open
  issues, 22 open pull requests, 710 stars and 176 forks on the day of reading. The reference paper is Browning and
  Adams, "Doorstop: Text-Based Requirements Management Using Version Control", JSEA 2014.
- **Adoption cost.** A pure Python CLI, so no service, database or build step is needed for the core; the server and the
  GUI are optional. It does bring ten runtime dependencies (`pyyaml`, `markdown`, `bottle`, `requests`,
  `python-frontmatter`, `python-markdown-math`, `plantuml-markdown`, `six`, `openpyxl`, `verchew`), and `bottle` only
  for the server it may never run. Adopting the tool would also put a second vocabulary (documents, requirements,
  levels) beside dq-design's, and ten dependencies against `TR-D13`'s one. The ideas below are therefore taken
  separately from the package.

## What it models

- **Documents are folders.** Each folder holds a `.doorstop.yml` with `settings` (`prefix`, `digits`, `sep`, `parent`,
  `itemformat`), `attributes` (`defaults`, `reviewed`, `publish`) and `extensions` (`item_sha_required`,
  `item_validator`). Child documents name a parent prefix; the relation forms a tree, and only one root document is
  allowed per version-controlled directory.
- **Items are files.** One file per item, YAML by default or Markdown with YAML frontmatter (`itemformat: markdown`).
  The UID is the file name without the extension: the document prefix, an optional separator (`-`, `_`, `.`), and a
  number of `digits` (default 3), assigned by `doorstop add`; a name can be given instead (`REQ-FOOBAR`).
- **Fields.** `active`, `derived`, `normative`, `level`, `header`, `text` (Markdown), `links`, `ref` (deprecated) or
  `references`, `reviewed`, plus any number of extended attributes. `level` is presentation order; a non-normative item
  whose level ends in `.0` becomes a heading.
- **Statuses: absent.** There is no todo/in-progress/done and no workflow. `active: false` hides an item from
  validation and publishing; it is an on/off switch, not a status, and nothing records why an item was deactivated.
- **Dependencies and blockers: absent.** `links` are parent links for traceability, within a strict document hierarchy,
  not work dependencies. Self-links and cycles are refused when created and reported as warnings if they reach the
  files anyway. Nothing says that one item must finish before another.
- **Approval and immutability: absent as such.** No approver, no date, no approval state. The closest thing is
  `reviewed`, a fingerprint over the UID, `text`, `ref` and the linked UIDs (SHA256, URL-safe Base64, extended
  attributes optional), stamped by `doorstop review`; an edit afterwards is an "unreviewed change" warning. A link also
  stores the parent's fingerprint when it was reviewed; if the parent changes, the validator reports a "suspect link"
  until `doorstop clear`. Neither stops an edit: they notice it, per item, with no record of who or when.
- **Where the truth lives.** Files in the repository, one per item, plus one configuration file per document. No
  database, no git refs of its own, no SaaS. History is the VCS's, and a release is a git tag, not a modelled object.
- **Baselines: absent.** The C18 entry says it validates "link integrity and baselines"; no page read describes a
  baseline command, field or object (see Not verified).
- **Reports.** `doorstop publish` writes text, Markdown, HTML or LaTeX for one document or the whole tree, with an
  index, a traceability matrix (`--full-traceability` adds links that skip or cross the tree) and child links. A
  document may hold a `template/` folder (a named CSS or LaTeX template) and an `assets/` folder that publishing copies
  into the output.

## How an agent uses it

- **Find work: absent.** Doorstop models requirements, not work, so there is no `ready`, no queue and no notion of the
  next thing. An agent is told a UID or a document prefix and runs `doorstop edit REQ1`, or reads one YAML file, or
  calls `doorstop publish` / the server's JSON views (`/documents/<prefix>/items/<uid>`, `?json` on `/traceability`).
- **Claim it: absent.** No assignee, owner or lease, so two sessions can read and edit the same item. The one collision
  it addresses is numbering: `doorstop add --server HOST` asks `doorstop-server`, whose `POST
  /documents/<prefix>/numbers` hands out the next number from an in-memory counter; `--force` works without it. That
  keeps two people from creating `REQ042` twice, nothing more.
- **Record what it found: nowhere.** There is no comment, note or discovery link, though an extended attribute can
  carry any key. Nothing in the tool reads such a key; it is for the REST interface or a script.
- **Finish an item: not modelled.** `doorstop review` stamps an item as reviewed, and `doorstop` validates and exits
  non-zero. A commit is the only finish.
- **Context cost.** One CLI with per-command help; one file read per item; no MCP schema. To understand the model an
  agent reads the item, document and tree reference pages, or infers it from `.doorstop.yml` and one item file.

## What it checks, and how

- **Link integrity.** ERROR: a parent link to an inactive item, a link to an invalid or unknown UID, an external
  reference that cannot be found. WARNING: a suspect link (the parent's fingerprint changed), a cycle, a self-link, a
  link to a non-normative item, a child link to an inactive item, a normative non-derived child item with no links, a
  non-normative item with links, a parent item that no child document links to. INFO: a skipped `level`, no initial
  review, a UID whose prefix is not the document's, a link whose prefix is not the parent document's.
- **Id uniqueness and gaps.** Uniqueness follows from the file name, so a duplicate cannot be written; the document
  prefix is the document's key. There is no numbering gap to report (the next number is assigned), only gaps and
  duplicates in `level`, which are INFO and WARNING and which `doorstop reorder --auto` repairs.
- **Traceability from code and tests.** One-way only: an item's `ref`/`references` names a file (or a keyword in one)
  under the project root, and a missing file is an ERROR. `extensions: item_sha_required` lets a review store a SHA256
  of each referenced file, and the docs' `item_validator` example reports a stale hash. Nothing scans source code for
  requirement ids; code does not cite requirements, requirements cite files.
- **Immutability of accepted decisions.** Absent, because there are no decisions; a reviewed item can be edited at
  will and only the warning changes.
- **Enforcement.** A validator run: `doorstop` exits non-zero on errors, with `--warn-all`, `--error-all`, `--skip` and
  an individual `--no-*` toggle per check. A pre-commit hook definition ships in `.pre-commit-hooks.yaml`
  (`check-doorstop-errors`, and a script that fails on unreviewed items), and CI can run the same command. It is a
  validator, not a hook installed for you and not a convention.

## Where it overlaps dq-design

| Concern | Doorstop | dq-design |
|---|---|---|
| Unit of record | an item (requirement, test case) in a document | decision, question, research topic, implementation item, change (`MI-D2`) |
| Ids | document prefix + separator + auto-assigned digits; the UID is the file name | subsystem prefix + number, in creation order, never reused (`MI-D2`) |
| Status | none; `active: false` only hides an item | one status tag per kind with fixed roles (`MI-D3`) |
| Blockers | absent | `Blocked By` on the `Summary:` line (`MI-D4`) |
| Storage | one YAML or Markdown file per item in git, `.doorstop.yml` per document | Markdown files in git, one per subsystem (`MI-D1`) |
| Structure | a tree of documents with one root and parent links | layers and subsystems named in the README (`MI-D1`) |
| Traceability | parent links, a matrix, `ref`/`references` from item to file | ids in prose, `Coverage` and `Reading list`, code and tests citing ids (`CS-D8`) |
| Review and approval | `reviewed` fingerprint, `doorstop review`/`clear`; no person, no date | dated approved tag and the approval guard (`CX-D3`) |
| Evidence files | `ref`/`references`, optional SHA256, a missing file is an error | backticked paths in Evidence and Deliverables are checked (`CS-D5`) |
| Checks | white-box INFO/WARNING/ERROR list, exit code, pre-commit hook | finding groups and kinds, `--strict`, a ratchet (`CX-D1`, `CX-D2`) |
| Reports | text, Markdown, HTML, LaTeX, traceability matrix, templates | HTML, `STATUS.md` and JSON from one model (`OV-D1`) |
| Custom fields | arbitrary extended attributes, selectable for publishing | fixed grammar and fields (`MI-D5`) |
| Work and state | absent | items with statuses and blockers (`MI-D4`) |

The difference that matters most: Doorstop traces *requirements* down a document tree; dq-design tracks *design and the
work that follows from it*. Doorstop has no decision, status, blocker or approval, so most of dq-design has no
counterpart. The overlap is item identity, link validation, review stamps and reports, and there Doorstop is the more
polished tool on exactly two points: it notices when a linked item changes, and it can render one model many ways.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **Suspect citations: notice when a decision an item was built on changes.** Each Doorstop link stores the parent's
   fingerprint when the link was reviewed, so editing the parent turns every child link "suspect" until someone clears
   it. In dq-design a done item's Evidence, Reading list and Coverage name decisions, but nothing notices when one of
   those decisions is later edited; the approval guard stops an *approved* decision changing in place (`CX-D3`), and a
   *proposed* one that a done item cites can be rewritten freely. The fit is a per-item stamp, written when an item is
   marked done: the ids and text hashes of the decisions it cites. A finding (`stale-citation`) fires when a cited
   decision's text no longer matches, and a clear command re-stamps it, the way `doorstop clear` does. Mechanism: a field
   on the implementation item plus a finding kind; `MI-D5` (fixed fields) and `CS-D8`. This changes the design, so it
   needs a change or an open question before any code.
2. **A project extension point for checks.** Doorstop lets a project drop a Python file next to a document
   (`extensions.item_validator`, an `item_validator(item)` function) or pass `document_hook`/`item_hook` to
   `validate()`, yielding Info/Warning/Error that join the normal run and its exit code. dq-design's checks all live in
   the package, so a project-specific rule (healthly's, or a client's) means patching dq-design or checking outside it.
   The fit is a `[checks.plugins]` list naming a module that yields findings, with `CX-D1`'s rule still enforced: every
   kind it can emit must be known to the config and switchable. Mechanism: a config section plus kind registration;
   `CX-D1`, `CX-D2`, and `TR-D13` for the dependency question. It changes the design (third-party code, ratchet
   fingerprints), so it needs a decision.
3. **A theme and assets for the HTML output.** `doorstop publish` renders one model as text, Markdown, HTML or LaTeX,
   and a document may carry a `template/` folder (a named CSS or LaTeX template) and an `assets/` folder that is copied
   with the output. dq-design's page is one built-in look and the copies are rewritten when stale (`OV-D12`). A project
   could put `theme/` (CSS, a logo, a title) beside `dq-design.toml`, copied into the output, without changing the
   model or the columns. Mechanism: a config setting and the HTML renderer; `OV-D1` and `OV-D11`. Additive and low
   risk; only the setting's name and scope need a decision.
4. **An outline file for moving items, keeping ids.** Doorstop separates the UID from `level`, has `doorstop reorder
   --auto` to close level gaps, and `--manual` to edit a temporary `index.yml` that it then applies, including adding
   and deleting items. dq-design ids are already decoupled from position (`MI-D2`), but moving an item between
   subsystems or reordering a long `implementation.md` is a hand edit of headings and a multi-file change. An
   `index.yml`-like intermediate that an agent rewrites, applied by a `dq-design move`, would make a bulk move one
   reviewed diff. Mechanism: a new command and a temporary file; `MI-D2` and `MI-D5`. A weaker fit: moves are rare, and
   the multi-file edit is not the slow part of the work.
5. **Export and import as one story.** Doorstop exports a document or the whole tree to YAML, CSV, TSV or XLSX and
   imports the same back, with `-m/--map` for attribute names. dq-design has JSON for reading (`OV-D1`, versioned by
   `OV-D2`) but nothing that reads it back. The lesson is not the spreadsheet; it is that a format meant for exchange
   needs a stated identity and merge rule (which item is which, what an import does over an existing item), and Doorstop
   has had to fix exactly that. Mechanism: an import command beside the JSON output; `OV-D2`, `MI-Q1`, `MI-Q2`. It
   matters only when a tracker sync is taken up, so it is a note for then, not an idea now.

## What does not fit

- **Arbitrary extended attributes.** Doorstop's main flexibility is that any key-value can sit in an item and be
  selected for publishing. dq-design's grammar and field names are fixed on purpose (`MI-D5`); unknown fields would
  weaken the checks and the ratchet, and a fact worth keeping belongs in an item's text.
- **Named UIDs, configurable digits and separators.** Doorstop can say `REQ-FOOBAR`. dq-design ids are numbers in
  creation order with gaps as findings (`MI-D2`); names would collide with the `XX-Dn` shape and the citation regexes
  in code and tests.
- **`active: true/false` as the only state.** A boolean cannot say proposed, approved, deferred or superseded, which
  is what `MI-D3` needs. Doorstop can afford it because it tracks specifications, not their fate.
- **The strict document tree.** One root, every item in one document, parent links mandatory for a normative
  non-derived item: that is how a requirements specification is laid out. dq-design's design is free to cite across
  layers and subsystems, and a document field would have no reader.
- **A review stamp without a person or a date.** `reviewed` says "the text has not changed since review", not "this
  person approved it on this day". dq-design's approval is a dated tag with a guard (`CX-D3`); a bare fingerprint would
  lose both facts.
- **A server, a GUI and a REST API.** dq-design is a batch CLI; the server exists in Doorstop to reserve numbers and to
  browse, neither of which dq-design needs, and `CX-D7` keeps the checker off the network. The `doorstop-server` JSON
  endpoints are an interface dq-design already has in `--json` output, with no button to press.
- **Baselines.** Doorstop has none; a release is a git tag. dq-design's baseline is a findings ratchet, a different
  thing, so there is nothing here to copy and the C18 summary should not be read as a feature list.

## Not verified

- C18's "validates link integrity and baselines" is the only place a baseline appears. No page read has a baseline
  command, field or object. The reading used here is that baselines are absent and the phrase was a summary error,
  possibly for `reviewed` fingerprints or a git tag. An older branch was not checked.
- Whether a project's CI actually runs `doorstop` was not read; only `.pre-commit-hooks.yaml` ships a hook definition,
  and no workflow file was opened.
- The merge rule of `doorstop import` over existing items (update or skip, which attributes) was not found in a page;
  the changelog mentions import fixes but describes no rule.
- Counts and activity (39 issues, 22 pull requests, 710 stars, 176 forks, last commit 2026-12-02) are as the repository
  page showed on 2026-12-07.
- The creation page does not mention the `--count`, `--noreorder` and `--edit` options that `doorstop/cli/main.py`
  defines, and the changelog's "unreleased" section describes behaviour the released pages do not. Structure was read
  from the reference pages and the command list from the parser.
- Some commands may stage files in git: the changelog mentions batching `git add`. Whether `doorstop add`, `review` or
  `clear` do so in the released version was not established, and nothing was run.
- The Python API and hook details (`tree.validate()`, the `DoorstopInfo`/`Warning`/`Error` classes, the SHA256
  reference extension) were read in the scripting and item pages only; none was exercised.

## Sources

- https://github.com/doorstop-dev/doorstop (README, `LICENSE`, `pyproject.toml`, `.pre-commit-hooks.yaml`, releases,
  commit list), 2026-12-07
- https://raw.githubusercontent.com/doorstop-dev/doorstop/develop/CHANGELOG.md
- `doorstop/cli/main.py`, `doorstop/server/main.py` (command list, UID reservation, JSON views)
- https://doorstop.readthedocs.io/en/latest/ (index), `reference/item`, `reference/document`, `reference/tree`,
  `cli/creation`, `cli/validation`, `cli/publishing`, `cli/reordering`, `cli/interchange`, `api/scripting`, `web`,
  `gui/overview`, `getting-started/quickstart`, `getting-started/setup`
