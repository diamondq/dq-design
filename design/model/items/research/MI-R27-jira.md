# MI-R27 What dq-design can learn from Jira

Findings for `MI-R27`, gathered on 2026-12-16 from Atlassian's documentation (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because Jira is the tracker the deferred questions `MI-Q1` and `MI-Q2` (importing tracker tickets) are
about, and its agent surface is a work queue.

## What it is

Jira is Atlassian's commercial work tracker. Agents reach it through the Atlassian Rovo MCP server and the Atlassian CLI
(`acli`).

- **Rovo MCP server.** "A cloud-hosted Model Context Protocol server" (endpoint `https://mcp.atlassian.com/v2/mcp`), with
  OAuth 2.1 or an API token. Some tools are labelled Beta and "some tools consume Rovo credits"; the Jira CRUD tools are
  not labelled as consuming them. No general-availability date was found on the pages read.
- **`acli`.** The page now says the "Teamwork Graph CLI is now Atlassian's recommended CLI" and that Atlassian CLI
  "remains supported for now, but we plan to deprecate it". Atlassian Government Cloud is not supported.
- **Price and licence.** Not stated on the pages read (no free tier, no per-user figures).
- **Adoption cost for dq-design.** A service. dq-design would only read or write through a sync, never depend on it.

## What is unique about it

- **The largest tracker surface, with a two-tier tool list.** About 60 Jira tools are behind the server, but only 12
  primary tools are visible at connection; the rest are reached through `discover` and `execute*`, which keeps the
  schema small.
- **Plan first, apply on commit.** Some tools "return a plan and apply it only on an explicit commit" (a screen update,
  a hierarchy conversion).
- **Agents inside the workflow.** An agent can be mentioned in a comment, added to a workflow transition or to a board
  column, and works "private at first" until a person shares the output.
- **Workflows with rules per transition.** One tool can list "every status, every transition, and the rules that gate
  each one" (disabled by default).

## What it models

- **Work items.** Types (including sub-tasks), statuses, workflow transitions, fields (custom fields reached by a
  metadata tool), components, versions, sprints and boards. An id is "ID or key"; the `KEY-n` format is not stated on the
  pages read.
- **Links.** Link types can be listed and created (`listJiraIssueLinkTypes`, `createJiraIssueLink`); the names (blocks,
  relates, duplicates) were not on the pages read. Remote links point to a Confluence page or an external URL.
- **Workflows.** A tool can list "every status, every transition, and the rules that gate each one"; it is disabled by
  default.
- **Absent.** No decision object. Approvals exist for service requests (`decideJsmRequestApproval`) and Confluence pages,
  not for ordinary work items on the pages read.

## How an agent uses it

- **Finding work.** `searchJiraIssuesUsingJql` is the main tool; board and filter reads also exist.
- **Claiming.** No "assign to me" tool was found; assignee lookup tools exist and `editJiraIssue` sets only editable
  fields. In `acli`, `jira workitem assign` does it.
- **Recording and finishing.** `addOrEditJiraIssueComment`, `createJiraIssue`, `createJiraIssueLink`, worklogs;
  `transitionJiraIssue` finishes. `acli jira workitem` has `create`, `create-bulk`, `edit`, `transition`, `link`,
  `search`, `view`, `comment`, `clone` and others.
- **Agents inside Jira.** An agent can be mentioned in a comment, added to a workflow transition or to a board column; it
  works "private at first" and a person shares the output. Adding an agent to a transition needs the space admin role.
- **Context cost.** About 60 Jira tools in the server; 12 primary tools are visible at connection and the rest are
  reached through `discover` and `execute*`. That cuts the schema cost, at the price of an indirection.

## What it checks, and how

All tools "respect the authenticated user's existing permissions". Some tools preview before changing (a hierarchy
conversion shows its steps; a screen update returns a plan and applies it only on an explicit commit). Workflow
validators and conditions were not described on the pages read.

## Where it overlaps dq-design

| Concern | Jira | dq-design |
|---|---|---|
| Unit of work | work item | implementation item |
| Ids | key | prefix and number (`MI-D2`) |
| Blockers | link types, a "Blocked" flag | `Blocked By` and item dependencies (`MI-D4`) |
| Ready work | a JQL search | `ready` (`P-C19`) |
| Finish | a workflow transition | a `Summary:` status change |
| Why the work exists | description and links | decisions, questions, changes (`MI-D6`) |
| Tracker import | the subject of `MI-Q1` and `MI-Q2` | deferred |

## What dq-design could learn

1. **Read before write, as a default.** Tools that return a plan and apply it only on an explicit commit are the shape a
   `check --fix` should take (see `MI-R5`, `MI-R8`): show the edits, then apply. It would change a new `--fix` command.
2. **Two-tier tool exposure.** Twelve primary tools plus `discover` and `execute` keep the schema small. `dq-design`'s
   CLI already avoids the schema cost, which supports staying with a CLI (see `MI-R1`).
3. **What an import must carry.** For `MI-Q1` and `MI-Q2`: Jira has types, a hierarchy, links and workflows, so an import
   must choose which become implementation items, and a closed work item has no design. `MI-Q1`'s labelled-only answer is
   the safer one. No change is needed until the questions are taken up.

## What does not fit, and why

- **Workflow rules per status.** They gate transitions inside a service; dq-design checks the tree after the fact.
- **Credits and permissions per call.** A feature of a hosted product.
- **A decision or approval model.** None to borrow; an approval for a request is a different concept.

## Not verified

- Pricing, licence, id format, link-type names, MCP general availability, webhooks and rate limits.
- The tail of the supported-tools page (capacity) was truncated, and part of the agent-collaboration page rests on a
  model summary of its text, so the agent-in-a-transition statements are weaker.
- The `acli` flags were not on the pages read.

## Sources

- https://support.atlassian.com/atlassian-rovo-mcp-server/docs/supported-tools/ and
  https://developer.atlassian.com/cloud/rovo-mcp/ (2026-12-16)
- https://support.atlassian.com/jira-software-cloud/docs/collaborate-on-work-items-with-ai-agents/ (2026-12-16)
- https://developer.atlassian.com/cloud/acli/guides/introduction/, `/reference/commands/`,
  `/reference/commands/jira-workitem/` (2026-12-16)
