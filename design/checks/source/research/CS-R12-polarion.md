# CS-R12 What dq-design can learn from Siemens Polarion ALM

Findings for `CS-R12`, gathered on 2026-12-16 from Siemens marketing pages and a few documentation and blog results
(sources at the end), for `P-C20`. Nothing here is decided: each idea is only a candidate, and none has become a change.
The Polarion documentation site was not reachable from the product pages, so most technical points are "not stated";
the search-result statements below are marked [search].

Subsystem: `CS-`, because Polarion is sold on requirement-to-test traceability and baselines, which `CS-D8` covers.

## What it is

Polarion ALM is Siemens' application lifecycle management product, "the ALM standard for large-scale, compliance-heavy
product development", "100 percent browser-based". It is deployed on-premises or as a cloud edition, Polarion X.

- **Price.** No figure. Polarion X plans end in "Contact Sales".
- **Licence and maturity.** Commercial; no licence text read. Siemens publishes yearly releases (a 2612 release blog was
  linked and not read). "Over 200 extensions" are listed on an extensions catalogue.
- **Adoption cost for dq-design.** A service with its own repository. dq-design would read an export only.

## What is unique about it

- **The data is in a version-control repository.** "Everything is simply stored in version control repositories, so every
  modification produces a version history record", with Subversion and Git "out of the box" and Perforce or Plastic via
  add-ons. Among the commercial products in this pass, this is the only one whose record is in a version-control system,
  though not one the user edits as files.
- **LiveDocs.** Specification documents where "every single paragraph [is] uniquely identifiable and traceable", with
  derived and branched documents that take changes from a master "without copy/paste".
- **A time machine.** "Access our time machine to browse, search and report any historical state of your project."
- **Link roles with rules.** [search] An administrator defines which link roles are allowed between work item types, and
  "once linking rules are defined, Polarion will only suggest the allowed link types"; new rules "are not applied to
  existing links", and a pre-existing link that breaks a new rule "produce[s] no error".
- **A consistency check across linked items.** [search] A Polarion Copilot blog describes a check that traverses linked
  work items by role and depth and "detects any inconsistencies in their Descriptions, their Types, and their linked
  Work Items".

## What it models

- **Units.** Work items (requirements, test cases, change requests and others), documents (LiveDocs), baselines,
  reports. Ids: not stated; paragraphs in a LiveDoc are uniquely identifiable.
- **Links.** "Link them to their corresponding work items such as requirements, change requests, other test cases and
  more." Link role names are not stated on the pages read; [search] opposite-role links can only be created on a single
  work item, not by bulk edit or in the document editor.
- **Suspect links.** [search] A global "Auto Suspect" option sets the suspect attribute on all new work items, inherited
  by projects. How a suspect flag is set or cleared when a linked item changes was not found.
- **Baselines.** "Enable baselining and versioning"; [search] baseline creation and comparison reports are listed in the
  Enterprise and Polarion X tiers.
- **Approval.** "Invite and require stakeholders to electronically sign the specification documents as reviewed or
  approved before they can be released." Workflows "enforce how and when they move from state to state based on
  definable rules, with full audit trails, electronic signature and security".
- **Where the truth lives.** A version-control repository; whether a separate database is also used is not stated.

## How an agent uses it

- **Finding work, claiming, finishing.** Not described; a work item moves through a workflow by a person.
- **Interface.** "Java Open API and Web Services API"; the phrase "REST API" is not on the pages read. MCP and AI
  features: not stated. Connectors: Simulink, Azure DevOps, HP QC, Jira, custom.
- **Context cost.** Not stated.

## What it checks, and how

- **Enforces transitions.** Workflow rules gate state changes, for example "mark a story as done only if documentation
  task is performed, performance test assessment is attached". Whether a link-based validation blocks a transition: not
  stated.
- **Reports.** BIRT-based online reports and a WYSIWYG designer. Named trace matrix or coverage reports, and a report of
  untraced items: not stated. A query for unlinked work items exists [search, blog title].
- **Repository integrity.** Not described beyond the above.

## Where it overlaps dq-design

| Concern | Polarion | dq-design |
|---|---|---|
| Record in version control | SVN or Git repository behind a service | git files directly |
| Allowed links by type | link roles with rules | grammar and `Covers:` rules (`CS-D8`) |
| Rules not retroactive | new rules skip existing links | baseline ratchet tolerates known findings |
| Suspect flag | Auto Suspect, suspect attribute | candidate from `CS-R7` |
| Baseline | baseline and comparison report | git ref; `diff <ref>` candidate from `CX-R6` |
| Approval | electronic signature on documents | `*(approved DATE)*` (`CX-D3`) |
| Workflow gate | transition conditions | none; checks run after the fact |

## What dq-design could learn

1. **Say what happens to old links when a rule changes.** Polarion says new link rules do not apply to existing links and
   produce no error. dq-design's ratchet has the same effect for a new finding kind; the idea is to state in the
   changelog and `skill` that a new kind first appears as a baselined group. Covered by `CHANGELOG.md` (`TR-D5`).
2. **A stored comparison between two states.** The baseline comparison report is the product-level form of `diff <ref>`
   and `check --at <ref>` (`CX-R6`). Another source for that candidate.
3. **A query for items with no links.** Polarion publishes a recipe for work items without links. dq-design's `ready` and
   findings cover unlinked decisions only through citation checks; a `show --unlinked` listing could be added. New,
   small.

## What does not fit, and why

- **Electronic signatures.** dq-design leaves approval to the user, recorded in the file (`CX-D3`).
- **A browser editor for documents with per-paragraph ids.** dq-design ids are on headings and list items.
- **Per-tier feature matrices.** Commercial packaging.

## Not verified

- Licence; link role names; how suspect links are set and cleared; how baselines interact with suspects; whether a
  database sits beside the repository; named trace and coverage reports; REST API, MCP and AI features; the Polarion
  documentation site, which was not reachable from the pages read.
- The Siemens URLs on the product pages redirected; the page set read is marketing only. [search] statements come from
  result summaries of a Siemens documentation page and blogs and were not fetched in full.

## Sources

- https://www.siemens.com/en-us/products/polarion/ , `.../application-lifecycle-management-alm/`, `.../requirements/`,
  `.../polarion-x/`, `.../polarion-x/plans-pricing/` (2026-12-16)
- Search results (2026-12-16, not fetched in full): https://docs.plm.automation.siemens.com/content/polarion/20/help/en_US/user_and_administration_help/administrators_guide/configure_work_items/configure_work_item_linking.html ,
  https://blogs.sw.siemens.com/polarion/links-between-work-items-and-their-intended-meaning/ ,
  https://blogs.sw.siemens.com/polarion/polarion-alm-19-2-whats-new-and-noteworthy/
