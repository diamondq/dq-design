# CX-R8 What dq-design can learn from IcePanel

Findings for `CX-R8`, gathered on 2026-12-16 from IcePanel's documentation (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `CX-`, because what IcePanel offers is a decision record with a status that locks it, and links from a record
to other records, which is the approval and cross-reference side.

## What it is

IcePanel is a hosted tool for C4 architecture modelling and diagramming. Decision records are one of its features.

- **Licence.** None of the pages used the word "proprietary". They describe an app at `app.icepanel.io`, SOC 2, ISO 27001
  and GDPR badges, and terms of service. The MCP page footer says "MIT License", which is not clearly tied to the
  platform. The licence is not stated.
- **Price (USD, as stated).** Free $0 with 1 editor and up to 100 model objects; Growth $40 per editor a month; Scale $80
  per editor a month, both billed annually; Enterprise custom. Viewers are free. No monthly price was shown.
- **Maturity.** "Backed by Y Combinator"; a public changelog; the MCP page thanks beta testers. No version or founding
  date.
- **Adoption cost for dq-design.** A service. Decision records are not in the JSON export, so nothing can be read back
  into a repository.

## What is unique about it

- **A decision record that locks on approval.** Selecting "Approved" marks it "finalized", and editing is allowed only
  "as long as the record is in progress or rejected". It is the only commercial decision tool here that comes close to
  dq-design's approved-record rule.
- **Drafts as the change proposal for the whole model.** A draft is an isolated copy of changes to objects, connections,
  diagrams, tags and flows, with In-progress, Merged and Archived states; a merge lists the changes and who proposed
  them, and is blocked while conflicts remain.
- **Agent write access is off by default.** The MCP server reads and writes model objects and decision records, but write
  access needs an "OAuth write access" setting, and its example prompt is "Does this architecture reflect our decision
  records?".
- **Decisions and the C4 model in one hosted tool,** with no export that can be edited and imported back.

## What it models

- **A decision record.** Title, summary, status, related links and sections for context, decisions and other
  information. A date, an author or owner and an id were not stated.
- **Statuses.** Only "Approved" is named ("Select 'Approved' from the dropdown to mark this decision as finalized"); the
  page speaks of records "in progress or rejected" as editable. "These can be edited as long as the record is in progress
  or rejected", so an approved record seems locked, though the page does not say it outright.
- **Links.** For an in-progress record: an external URL, another decision record, a diagram or a draft. Links to model
  objects, flows or tags were not stated.
- **Drafts.** The model's own change proposal: a draft is an isolated copy of changes to objects, connections, diagrams,
  tags and flows, with states In-progress, Merged and Archived. Merging shows a list of changes and who proposed them,
  creates a new version of the model, and is blocked while conflicts remain. Who may merge and whether a draft can be
  rejected were not stated.
- **Versions.** Created for the whole landscape only, by an admin; the Free plan keeps up to 3; weekly automatic versions
  on Fridays. Whether decision records are in a version was not stated.
- **Where the truth lives.** The hosted app. There is a JSON and CSV export of the model and a YAML or JSON import, but
  "you are currently not able to export from IcePanel, modify the file and then import back".

## How an agent uses it

- **MCP** at `https://mcp.icepanel.io/mcp` on paid plans only, with OAuth. It can read and write model objects,
  connections, diagram contents, flows and decision records (ADRs); it has no draft, version or comment tools. Write
  access is off by default for existing organisations and enabled by an "OAuth write access" setting. The page's example
  prompt is "Does this architecture reflect our decision records?".
- **REST API and SDKs.** An API key created by an admin, with monthly limits by plan (Growth 10,000 reads and 1,000 writes;
  Free has none). Decision record endpoints were not on the pages read.
- **Docs for agents.** `llms.txt` and a `.md` form of each page.

## What it checks, and how

Little is stated. Draft merges are blocked on conflicts, roles are enforced by seat type (Admin, Editor, Viewer), and
plan limits apply to objects, flows, tag groups and records. No required fields, status transitions or uniqueness for a
decision record are described. The blog describes ADRs in general as "an immutable list of decisions over time" and gives
a status list (proposed, accepted, rejected, deprecated, superseded) that is not claimed for the product.

## Where it overlaps dq-design

| Concern | IcePanel | dq-design |
|---|---|---|
| Decision record | title, summary, status, sections | a `design.md` entry (`CX-D3`) |
| Approval | the status "Approved", locked after | `approved DATE` and the guard (`CX-D3`) |
| Links between records | related links, by hand | citations by id, `cites-superseded` (`CX-D24`) |
| Proposal of a change | a draft, merged after review | a `proposed` decision and a change (`MI-D6`) |
| History | landscape versions, 30 days of history logs | git |
| Agent access | MCP read and write of records | `show`, the files |

## What dq-design could learn

1. **A proposal that is a separate object from the thing it changes.** A draft isolates edits and lists "who proposed
   what" at merge. dq-design's `proposed` decision and `open` change do the same, and the merge list is what `build`'s
   `newly-approved` notices give whoever commits (`CX-D3`). The one gap is a single listing of proposals waiting on the
   user; `ready` shows it (`P-C19`).
2. **Write access off by default for an agent.** IcePanel keeps write tools disabled until an owner switches them on.
   dq-design's tool writes only on explicit commands, so the idea matters only if a write command with an MCP-like surface
   is ever added (`TC-`); a stated default in that decision would be the carry-over.
3. **Records limited to a small number per scope on the free plan** is only a pricing device; nothing to learn.

## What does not fit, and why

- **Status without a history.** An approved record is editable only by changing its status back; dq-design's guard keeps
  the text and the date and reports a reopening.
- **Hosted decisions with no export.** The opposite of files in git.
- **Per-editor pricing and plan-gated features.**

## Not verified

- Decision record ids, dates, owners, the full status list, who may approve, links to model objects, export and import of
  records, whether records are versioned, and the platform licence.
- The developer API reference and the agent skills, webhooks and audit log pages were not fetched.
- Pages disagree on the free plan's limits (flows per diagram against flows on the plan; decision records listed as three
  per landscape but missing from the Free bullet list).

## Sources

- https://docs.icepanel.io/core-features/decision-records, `/llms.txt`, `/integrations/mcp-server.md`,
  `/integrations/rest-api.md`, `/future-state-design/drafts.md`, `/future-state-design/versioning.md`,
  `/core-features/export.md`, `/core-features/model-imports.md`, `/collaboration/collaboration.md` (2026-12-16)
- https://icepanel.io/pricing and https://icepanel.io/blog/architecture-decision-records-adrs (2026-12-16; the blog is
  general ADR advice, not a product statement)
