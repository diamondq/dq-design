# MI-R28 What dq-design can learn from Linear

Findings for `MI-R28`, gathered on 2026-12-16 from Linear's documentation (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because Linear is a tracker whose agent model (delegation, sessions, activity) and pull request link
bear on how items are claimed and finished.

## What it is

Linear describes itself as "the product development system for teams and agents". It is a commercial SaaS with a free
plan and Business and Enterprise tiers.

- **Licence and price.** No page read says it is proprietary, and the pricing page was not read, so no amounts. A
  GraphQL schema and a TypeScript SDK are published on GitHub without a licence stated.
- **Maturity.** The Agent Plan API is "in a technology preview and may change". The agent MCP support changelog is dated
  2026-04-23.
- **Adoption cost for dq-design.** A service; only a sync would touch it.

## What is unique about it

- **An agent is a delegate, not an assignee.** "Assigning an issue to your app now sets it as the `delegate`, not the
  `assignee`": the person stays accountable and the agent is a contributor. Agents are not billable users.
- **Sessions with a derived state.** An `AgentSession` is pending, active, error, awaitingInput, complete or stale, with
  `stale` computed from the last activity; the agent must answer a webhook within 5 seconds and emit a first activity
  within 10, or it is marked unresponsive.
- **A typed activity stream with a rule about who speaks.** Five activity types (thought, elicitation, action, response,
  error), and "An agent cannot generate a `prompt` type activity". Plans are replaced in full on each update.
- **Opt-out words in the code link.** `skip` or `ignore` before an id stops a pull request from linking.

## What it models

- **Issues.** "The fundamental unit of work", belonging to a team and moving through that team's workflow of ordered
  statuses. The status categories were not on any page that was reachable.
- **Sub-issues.** An issue added under another makes it the parent; sub-issues inherit team, priority and project, not
  labels; team options can auto-close a parent or sub-issues. Nesting depth is not stated.
- **Projects, milestones, cycles, initiatives and documents.** Present; "agents cannot be added as project members or set
  as project leads".
- **Relations** (blocks, related, duplicate) were not described on the pages read; the GitHub page mentions "relates to"
  and that marking an issue duplicate closes linked pull requests.
- **Absent.** Decisions and approvals on issues. Pull request reviews sync with GitHub separately from issue state.

## How an agent uses it

- **Delegation, not assignment.** "Assigning an issue to your app now sets it as the `delegate`, not the `assignee`": the
  person stays the assignee and the agent is a contributor. Agents are not billable users.
- **Sessions.** An `AgentSession` is created when an agent is mentioned or delegated an issue; its states are pending,
  active, error, awaitingInput, complete and stale, derived from the last activity. The agent must respond to a webhook
  within 5 seconds and emit a first activity within 10 seconds, or the session is marked unresponsive.
- **Activity.** Five types: thought, elicitation, action, response and error. A prompt activity comes only from a user:
  "An agent cannot generate a `prompt` type activity". Plans are replaced in full on each update.
- **MCP.** `https://mcp.linear.app/mcp`, with a read-only variant, OAuth 2.1; it covers issues, projects and comments.
  Tool names and count were not listed, so the context cost is unknown.
- **Claims and collisions.** Not described.

## What it checks, and how

- **Pull request link.** The issue id in the branch name, or a magic word with the id in the title or description. Closing
  words: close, fix, resolve, complete, implement; non-closing: ref, refs, part of, contributes to, towards. `skip` or
  `ignore` before an id opts out. `{TEAM}-NEW` in a pull request creates an issue.
- **Status automation.** Per team: "In Progress" when a pull request opens, "Done" when it merges (and when a commit
  reaches the default branch). A ready-for-merge rule needs a review or checks; without branch protection, "a PR is
  considered always mergeable".
- **Rules on the issue.** Cancelling an issue closes open linked pull requests that close it; completing does not.
  Workflow transition rules were not found.
- **Agents.** "Agents act on your behalf, but never in the dark" is a stated principle; no enforcement is described.

## Where it overlaps dq-design

| Concern | Linear | dq-design |
|---|---|---|
| Unit of work | issue | implementation item |
| Ids | `TEAM-n` | prefix and number (`MI-D2`) |
| Hierarchy | parent and sub-issues with auto-close | an item belongs to a change or goal |
| Claim | delegate, plus assignee | `in progress` with no owner |
| Progress record | agent activities | `Known gaps`, `Evidence` |
| Code link | branch name and magic words, both ways | `Covers:` and code citing ids (`CS-D8`) |
| Status from code state | automatic on pull request open and merge | set by hand with the commit |

## What dq-design could learn

1. **A delegate distinct from an owner.** Linear keeps the person accountable and records the agent as a contributor.
   If dq-design ever adds an owner to the `Summary:` line (`MI-R1` idea 4, `MI-R11`), a second field for who is doing
   the work, not who answers for it, is the safer split. It would change the `Summary:` grammar (`MI-D5`); a question
   would be needed first.
2. **A session state derived from the last activity.** `stale` is computed, not set. That is the shape of the
   stale-`in progress` report already proposed from `MI-R14` and `MI-R23`; it needs a time source (the last commit
   touching the item, `last_change` in `git.py`), not a stored word.
3. **Opt-out words in a link.** `skip` and `ignore` before an id stop a pull request from linking. A citation with a
   marker for "mentions but does not implement" would help `CS-` checks with false positives. It would change the
   citation grammar; a question would be needed.

## What does not fit, and why

- **Automatic status from pull request state.** dq-design sets `done` with the evidence in the same commit; status that a
  webhook moves would split the truth between the tree and a service.
- **A response deadline for an agent session.** Specific to a hosted agent runtime.
- **Priorities, cycles and initiatives.** Not part of dq-design's order, which is dependency and design.

## Not verified

- Pricing amounts, whether it is proprietary, the status categories, relation types, MCP tool names and count, claim
  handling, and the importer and export pages.
- `docs/pull-request-reviews` and `docs/configuring-workflows` returned 404; `docs/reviews.md` was read in place of the
  first.

## Sources

- https://linear.app/agents.md, `/docs/assigning-issues.md`, `/docs/mcp.md`, `/docs/github.md`,
  `/docs/conceptual-model.md`, `/docs/parent-and-sub-issues.md`, `/docs/reviews.md`, `/llms.txt` (2026-12-16)
- https://linear.app/changelog/2026-04-23-linear-agent-mcp-support,
  https://linear.app/developers/agents and `/developers/agent-interaction` (2026-12-16)
