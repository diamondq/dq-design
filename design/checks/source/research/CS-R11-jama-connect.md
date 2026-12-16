# CS-R11 What dq-design can learn from Jama Connect

Findings for `CS-R11`, gathered on 2026-12-16 from Jama Software's public pages (sources at the end), for `P-C20`.
Nothing here is decided: each idea is only a candidate, and none has become a change. The help site returned an empty
page, so several mechanics rest on a model summary of the vendor's guide pages and are marked [summary].

Subsystem: `CS-`, because Jama sells requirement-to-test traceability, which is what `CS-D8` covers.

## What it is

Jama Connect is a commercial requirements and engineering-management platform, presented as the "Jama Connect®
Intelligent Engineering Management Platform", for regulated and systems products. It is cloud or on-premises.

- **Price.** Quote only; "Request Pricing". Four user types (Creator, Stakeholder, Reviewer, Test Runner) under "One
  Simple Licensing Model", with "No charge for reviewers", "No charge for hosting" and "No charge for file storage". No
  per-seat figure.
- **Licence and maturity.** Commercial subscription. Vendor claims: SOC 2 Type II, "Projects scale to 10 million items
  and instances to 100 million items".
- **Adoption cost for dq-design.** A service with its own database. dq-design would read an export, never depend on it.

## What is unique about it

- **A traceability model that is declared first.** The Traceability Information Model "defin[es] the expected item types
  and relationships on a project to enable the measurement of traceability and the auto-detection of risk". [summary]
  Administrators declare which artifact types exist and the relationship rules, drawn as solid (coverage required) or
  dashed (optional) lines. "The TIM defines what should be linked, while the RTM shows what is currently linked" is the
  vendor's contrast between an active model and a passive matrix [summary].
- **Coverage is a count against a rule.** [summary] "counting links against required rules yields a coverage figure".
- **Reviewers are a free, first-class role.** Formal reviews and digital sign-off are done by a user type that costs
  nothing.
- **An agent surface over the graph.** The home page claims "Engineers and AI engineering agents iterate in a shared
  context via MCP" over a "semantic product graph". No tool list is given.

## What it models

- **Units.** Items of configurable types (requirements, risks, tests and so on) in a project; relationships between
  them; baselines; reviews. Item types and id format are not stated on the pages read.
- **Dependencies.** Upstream and downstream relationships, used "to assess change impact, test coverage gaps, and
  development lifecycle coverage".
- **Statuses.** Not stated.
- **Suspect links.** [summary] "A test case becomes suspect when at least one of its linked functional requirements
  changes", and the flag asks the owner to assess the impact before clearing it. The verbatim pages do not use the term.
- **Baselines and versions.** "Create baselines to document the project state at specific milestones"; "Compare
  requirement versions side by side". Freezing mechanics not stated.
- **Approval and immutability.** Reviewers "participate in formal reviews and approvals" and "digitally sign off";
  [summary] approval records carry history and timestamps. Whether an approved item becomes immutable is not stated.
- **Where the truth lives.** Not stated; a hosted or on-premises database.

## How an agent uses it

- **Finding work, claiming.** Not described; Jama is not a work queue. A Jira integration (and Azure DevOps) "keeps
  requirements linked to development work"; direction and fields are not stated.
- **Interface.** An "Open REST API" for "reporting, data & trace synchronization, and test results import"; developer
  docs at `dev.jamasoftware.com/api/` were not fetched. The MCP claim above has no detail.
- **Source code.** The integrations page says to "extend Live Traceability down to source code with no changes required
  to software developers' tools".
- **Context cost.** Not stated.

## What it checks, and how

- **Reports gaps.** [summary] "Coverage gap detection shows the requirements that still lack verification", and orphaned
  design elements with no upstream requirement are named. The features page lists "Identify coverage gaps and
  ambiguities earlier".
- **Flags, not blocks.** [summary] the model "enforces that rule through relationship status indicators". Whether a save
  or an approval is blocked is not stated.
- **Wording quality.** Jama Connect Advisor checks requirement language "per INCOSE and EARS standards".
- **Compliance reporting.** "Demonstrate to auditors the connections between regulations, requirements, and tests";
  formats not stated.

## Where it overlaps dq-design

| Concern | Jama Connect | dq-design |
|---|---|---|
| Expected links, declared | TIM (item types and relationship rules) | grammar and `Covers:` rules (`CS-D8`) |
| Coverage figure | links counted against the rule | coverage table per implementation item |
| Change marks dependents | suspect link | suspect citations, a candidate from `CS-R7` |
| Baseline | named baseline | git commit or tag |
| Approval | reviewer sign-off with history | `*(approved DATE)*`, approval guard (`CX-D3`) |
| Untraced items | requirements without verification | decisions with no citing code or test |
| Wording checks | Advisor, INCOSE and EARS | none |

## What dq-design could learn

1. **State the expected links as a model, not only as checks.** The TIM is a declared graph of what should be linked. A
   dq-design page that prints, for each decision kind, which links are required and which are optional (and what is
   missing) would be an overview view. It would change `output/` and the `traceability` documentation; the checks
   already exist in `cross.py`. New as a view; no new check.
2. **A single coverage figure per rule.** "Links counted against required rules yields a coverage figure" suggests one
   number per kind of link (decisions with at least one citing test, for instance). Covered by the coverage rollups in
   `model/build.py`; a candidate only if the overview lacks that figure.
3. **Mark the dependents when an approved record is revised.** The suspect flag on a test when a requirement changes is
   the same idea as `ReqView`'s suspect citations (`CS-R7`) and the revision rule in `decisions.md`. Another source for
   that candidate; nothing new.

## What does not fit, and why

- **A hosted database as the record.** The opposite of files in git (`TR-D13` and the decisions that keep the tree in git).
- **Free reviewer seats, licence tiers, SOC 2 and scale claims.** Product and commercial mechanics.
- **Requirement-wording checks (INCOSE, EARS).** dq-design checks structure and links, not prose quality.

## Not verified

- Item types, id format, status model, the mechanics of suspect links and baselines, whether approval freezes an item,
  where the data lives, any MCP tool list, Jira sync direction, report formats and the help site, which returned empty.
- Every [summary] statement. Pricing beyond "request pricing". The Live Traceability page was cut at about 40k characters.

## Sources

- https://www.jamasoftware.com/platform/jama-connect/ , `/platform/pricing/`, `/platform/jama-connect/features/`,
  `/platform/jama-connect/integrations/` (2026-12-16)
- https://www.jamasoftware.com/requirements-management-guide/requirements-traceability/ , `.../traceability-information-model/`,
  `.../what-is-traceability-13/` (first 40k characters verbatim, rest summarised) (2026-12-16)
- https://help.jamasoftware.com/ (returned no content)
