# MI-R31 What dq-design can learn from Azure DevOps Boards

Findings for `MI-R31`, gathered on 2026-12-16 from Microsoft's documentation (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because Boards is a tracker with typed links, process templates and rules on states, which bear on
blockers, statuses and the work item an agent reads.

## What it is

Azure Boards is the work-tracking part of Azure DevOps Services: work items, backlogs, boards and queries. A work item is
"a record in Azure Boards that represents a unit of work - a feature to build, a bug to fix, a task to complete, or an
issue or risk to track".

- **Price (Azure pricing page, estimates).** Basic: "First 5 users free, then $6 per user per month", including Boards;
  Basic + Test Plans "$52 per user per month". Stakeholders are free, with limits. Visual Studio subscribers and GitHub
  Enterprise Cloud users get access at no extra cost. An SLA of "at least 99.9% availability" applies to paid users.
- **Licence.** Not stated; the pages describe access tiers.
- **Adoption cost for dq-design.** A service. dq-design would only read it, for example through the MCP server.

## What is unique about it

- **Process inheritance.** Work item types depend on the process chosen when a project was created (Agile, Basic, Scrum or
  CMMI). System processes "are locked, and users can't change them"; an inherited process "inherit[s] definitions from the
  system process", and "changes you make to the inherited process automatically update all projects in the organization
  that use that process".
- **State categories over free state names.** Each state maps to Proposed, In Progress, Resolved, Completed or Removed, so
  tools work across custom workflows. Completed allows one state per work item type.
- **Typed link topologies.** Each link type carries a topology (tree, network or dependency) and a restriction: a work item
  has at most one parent and at most one duplicate, and "an error appears when you attempt to create circular
  relationships" for predecessor and successor.
- **Rules per field and per state change.** A custom rule can say "When a value is defined for Priority, make Risk a
  required field", run "when changing a workflow state", or make Title or State read-only for selected groups.
- **A requirement type per process.** The backlog item is a User Story, an Issue, a Product Backlog Item or a Requirement
  depending on the process, with a Tests / Tested By link to a Test Case.

## What it models

- **Units.** Epic, Feature, Requirement (User Story, Product Backlog Item, Issue or Requirement), Task, Bug, and test types
  (Test Case, Test Plan, Test Suite, shared steps and parameters).
- **Ids.** "Each work item receives a unique identifier within an organization or project collection." Only Title is
  required by default (255 characters or fewer).
- **States.** For an Agile User Story: New, Active, Resolved, Closed, Removed; one state at a time. At least two workflow
  states are needed, and inherited states cannot be renamed. Limits: 64 fields per type, 512 per process, 32 states per
  type.
- **Links.** Parent/Child, Predecessor/Successor, Tests/Tested By, Related, Affects/Affected By (CMMI only), Duplicate, and
  remote links across organisations, plus external links to builds, commits, branches and pull requests.
- **Approval and immutability.** Not described for work items.
- **Where the truth lives.** The work tracking data store, a service.

## How an agent uses it

- **MCP server.** Remote at `https://mcp.dev.azure.com/{organization}` with Microsoft Entra authentication, and a local
  server (Node.js 20+). Work item tools in the `wit` toolset: `wit_work_item` (get, batch, mine, revisions),
  `wit_query` and a WIQL tool (the WIQL tool is for "MCP Insiders" only), `wit_work_item_write` (create, update, add
  child), `wit_work_item_comment_write`, `wit_work_item_link_write` (link, unlink, link to pull request), and repository
  tools to create a branch and a pull request. Claude Code needs "a custom Microsoft Entra app registration".
- **Assigning.** "You can assign a work item to only one person at a time." No agent assignment mechanism was found.
- **Work item to code.** "Create a branch" from the work item links them; commit and pull request references link too.
- **Context cost.** Not stated.

## What it checks, and how

- **Rules** (above) and state transitions, with "forward and backward transitions between each state".
- **Pull request completion.** A "Complete linked work items after merging" option completes linked items; it is skipped
  when "Workflow rules prevent transition".
- **Required links on pull requests** (a branch policy that demands a linked work item): not stated on any page read.
- **Traceability reports:** the traceability page returned 404; not read.

## Where it overlaps dq-design

| Concern | Azure Boards | dq-design |
|---|---|---|
| Unit of work | work item | implementation item |
| Ids | org-wide integer | prefix and number (`MI-D2`) |
| Blockers | Predecessor and Successor, acyclic | `Blocked By`, item dependencies (`MI-D4`) |
| Requirement to test | Tests / Tested By link | `Covers:`, citations, test names (`CS-D8`) |
| States | per type, mapped to five categories | status words with default roles (`grammar.py`) |
| Rules on a transition | custom rules | none; checks run after the fact |
| Work to code | branch from the item, linked pull request | citations of ids in code |

## What dq-design could learn

1. **A circular-dependency check stated as an error at creation.** Predecessor/Successor rejects a cycle when the link is
   made. dq-design finds a dependency cycle in `cross.py`; the idea to take is only that the finding names the cycle's
   path. Check the existing message first.
2. **Status words mapped to a small fixed set of categories.** State categories let a tool work over any project's
   words. dq-design already does this with the default word of each status role (`tag_canon`, `item_canon` in
   `grammar.py`), so the evidence supports the existing design; no change.
3. **Limits stated as numbers.** Boards publishes its limits (64 fields, 32 states). A `--show-config` line for the limits
   dq-design itself enforces (if any) would help a project plan. Documentation only.
4. **Exactly one parent.** A tree link allows one parent. dq-design lets an item belong to one change or goal; the rule
   to keep is that an item with two parents is a finding. Check whether it is today.

## What does not fit, and why

- **Process inheritance across projects.** dq-design's configuration is per repository (`dq-design.toml`).
- **Rules that run on transition.** They gate inside a service; dq-design checks the tree afterwards.
- **Per-user pricing and access levels.**

## Not verified

- Licence, requirement-to-test traceability reports, field-rule documentation (404), `az boards` beyond one command,
  whether a branch policy can require a linked work item, whether the Copilot coding agent integration exists for Boards,
  and the context cost of the MCP tool schemas.
- Three of the requested pages returned 404; the work item template page was read at its current address.
- Prices are Microsoft's estimates on one page.

## Sources

- https://learn.microsoft.com/en-us/azure/devops/boards/work-items/about-work-items , `/boards/queries/link-type-reference`,
  `/boards/work-items/workflow-and-state-categories`, `/boards/backlogs/work-item-template`,
  `/boards/backlogs/connect-work-items-to-git-dev-ops`, `/boards/work-items/auto-complete-work-items-pull-requests`,
  `/organizations/settings/work/inheritance-process-model` (2026-12-16)
- https://learn.microsoft.com/en-us/azure/devops/mcp-server/mcp-server-overview , `/mcp-server/remote-mcp-server`
  (2026-12-16)
- https://azure.microsoft.com/en-us/pricing/details/devops/azure-devops-services/ (2026-12-16)
