# CX-R24 What dq-design can learn from OpsLevel

Findings for `CX-R24`, gathered on 2026-12-16 from OpsLevel's documentation (sources at the end), for `P-C20`. Nothing here
is decided: each idea is only a candidate, and none has become a change.

Subsystem: `CX-`, because OpsLevel's checks are standards written as rules and rolled into levels, the commercial analogue
of `check --strict`, and its MCP server is an agent-facing read of them.

## What it is

OpsLevel is a commercial internal developer portal: "One place to understand your software, hold it to a high standard, and
get work done, whether people or agents are doing it." It has a component catalogue, checks and rubrics, scorecards,
campaigns and an MCP server.

- **Price.** No figure. Two tiers, Standard (up to 50 users) and Enterprise (unlimited users, on-premises and single tenancy),
  both "Get pricing"; "priced based on the number of developers using the portal". The "reported median about $28,800" in
  `P-C20` was not on the pages read. No self-serve trial; a call comes first.
- **Licence and deployment.** Licence not stated. SaaS, with self-hosted documentation and an Enterprise on-premises option.
  "SOC2 Type 2 certified."
- **Adoption cost for dq-design.** A service. dq-design would not call it.

## What is unique about it

- **A rubric of categories (rows) and levels (columns).** "Once a service passes all the checks in a level, it will move on to
  the next level." A service must "pass all checks in that level and all levels below".
- **Campaigns.** A dated drive to bring components to passing a set of checks: states DRAFT, SCHEDULED, IN PROGRESS, DELAYED
  and ENDED, "never move into the ENDED state automatically", a campaign cannot be scheduled "without any checks defined", and on
  ending the checks can be copied "to become part of the organization's Component Maturity rubric ... automatically enforced".
- **A custom check that accepts any JSON.** A custom event check takes an arbitrary payload (up to 4 MiB), finds the service
  with a jq expression, decides pass or fail with another, and writes a Markdown and Liquid result message.
- **A check on a file in the service's repository.** Repo file checks read a file and test it with `equals`, `contains` or a
  jq predicate over JSON and YAML (for example `.spec.replicas % 2 == 1 and .spec.replicas > 2`).
- **A check burn-up chart.** "The top line represents how many services had the check applied against them ..., whereas the
  bottom line represents how many services were passing that check."

## What it models

- **Units.** Components (with type, owner, lifecycle, tier, tags, repositories, dependencies, alert sources and properties),
  checks, categories, levels, filters, campaigns, scorecards per team.
- **Ids.** Not described on the pages read.
- **Statuses.** A check is Enabled, Disabled or "Enable Later" with a date; a service has a level.
- **Approval and immutability.** Not described. `opslevel.yml` locks name, description, owner, tier, system, lifecycle stage,
  language and framework in the UI and API when a file manages them.
- **Where the truth lives.** The service. The component definition can live in `opslevel.yml` in the repository, "OpsLevel will
  automatically synchronize these files whenever they change". Checks are set in the UI, the API, the CLI, Terraform, or an
  exported YAML for custom event checks; whether checks sync from git as `opslevel.yml` does is not stated.

## How an agent uses it

- **MCP.** `https://app.opslevel.com/mcp` over OAuth, read-only: Actions, Checks, Components, Documentation, Domains, Filters,
  Infrastructure, Repositories, Systems, Teams and Users. No tool names were listed, and whether it returns the failing checks
  of one service is not stated. The page's example prompt: "What checks do I need to pass to achieve Gold in "Security"?". A
  legacy stdio server uses an API token.
- **CLI.** `opslevel get/list/create/update/delete/export/import/run/graphql`, `-o json`, `opslevel create deploy`; "currently in
  beta".
- **Context cost.** Not stated.

## What it checks, and how

- **Check types.** Repo file, repo grep, repo search, package version, branch protection, tag defined, has API docs, relationship,
  custom event, manual (by description), and a generic check with a jq success condition.
- **Enforcement.** Reporting, a maturity report and campaign reminders, which are sent by hand ("Send Reminder" to Slack or
  email). No page read says a check blocks a deploy or pull request; the branch protection check only reports that protection
  exists.

## Where it overlaps dq-design

| Concern | OpsLevel | dq-design |
|---|---|---|
| A standard as a rule | check with a predicate | a finding kind (`config.py`) |
| Rules by level | rubric, cumulative | check groups |
| Show who is not yet passing | check report, burn-up chart | findings list, baseline |
| A drive to fix a set | campaign with dates | a change with items (`P-C20`) |
| Definition in git | `opslevel.yml` for components | the design tree and `dq-design.toml` |
| Agent read | read-only MCP | `ready --ai`, `show`, `--json` |

## What dq-design could learn

1. **A campaign is a change with a target date and a checkable end.** A campaign needs checks defined before it can be
   scheduled, and ending it turns its checks into a standing rule. That is the shape of a dq-design change whose items end
   by adding a finding kind or tightening the baseline. A `Target:` or deadline on a change is not in the grammar; a
   candidate for a question, not a decision.
2. **Burn-up of adoption.** One line for how many places a check applies and another for how many pass. For dq-design the
   same idea is findings by kind over time (see `CX-R23`). Same candidate; one output change.
3. **A check on a file's content with an expression.** Repo file checks use `equals`, `contains` and jq. dq-design checks that
   a design file has the required fields in code; user-supplied expressions would be a second mechanism. Only worth noting as
   the limit of a configurable check.
4. **An export of a check as YAML.** Exporting and importing a check definition means a check can be shared as a file.
   dq-design's equivalent is the `dq-design.toml` section; nothing new.

## What does not fit, and why

- **A catalogue of components.** dq-design models a design, not running services.
- **Manual reminders to owners.** Hosted-product outreach.
- **Per-developer pricing.**

## Not verified

- Licence, price figures, the "reported median" in `P-C20`, id format, whether checks can be kept in git and synced, the MCP tool
  list and whether it returns failing checks of one service, notifications, the GraphQL API, and the pages for rubrics, scorecards
  and filters.
- The comparison page against Cortex was not fetched; a comparison with a plain linter is the file's own inference from the check
  types, not a claim on the pages.

## Sources

- https://docs.opslevel.com/ , `/docs/getting-started-with-checks.md`, `/docs/categories-and-levels.md`, `/docs/opslevel-yml.md`,
  `/docs/mcp.md`, `/docs/cli.md`, `/docs/lifecycle-of-a-campaign.md`, `/docs/repo-file-checks.md`,
  `/docs/custom-event-checks.md`, `/docs/maturity-report.md`, `/docs/terraform.md`, `/docs/check-reports.md` (2026-12-16)
- https://www.opslevel.com/pricing (2026-12-16)
