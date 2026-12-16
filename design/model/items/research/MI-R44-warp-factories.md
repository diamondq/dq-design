# MI-R44 What dq-design can learn from Warp Factories

Findings for `MI-R44`, gathered on 2026-12-16 from Warp's documentation (sources at the end), for `P-C20`. Nothing here
is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because Factories turn an issue into work for a fleet of agents, which is the question `ready` and
`Blocked By` answer.

## What it is

Warp started as a terminal. In February 2026 it launched Oz, "the orchestration platform for cloud coding agents"; the
current docs call the product line Warp Factories and call the Oz CLI "a supported legacy interface" ("For new
multi-stage development workflows, use Warp Factories"). Agents run in "secure, sandboxed cloud environments powered by
Docker", on Warp-hosted compute or on your own infrastructure.

- **Price (pricing page).** Free "$0/month"; Build "$20/month"; Max "$200/month"; Business "$50/month" ("up to 25
  seats"); Enterprise custom. The page also shows a second set (Build $18, Max $180, Business $45) without saying which
  is annual. Cloud and managed-agent runs "can also include platform and compute costs". The table lists 100 concurrent
  cloud agents on each paid plan. Factory plans (Start and Scale) appear on the access page; their figures came only
  from a model summary and are not recorded here.
- **Licence.** Not stated for the platform. The factory definition format "implements the MIT-licensed Open Factory
  Spec", and workers are described as "open and pluggable".
- **Adoption cost for dq-design.** A service. A factory's definition is a repository of files, which dq-design could sit
  beside, not inside.

## What is unique about it

- **The factory is defined as code, in a repository.** The definition repo holds the factory's workers
  (`workers/<name>/worker.md`), triggers, gates, environments and scorers, and it is validated on pull requests by a
  check named `warp/factory-config`. Work items and runs are not in it: "Work items, runs, and metrics live in the web
  app, not in the definition". It is the only tool so far that keeps the process in git and the state in a service.
- **A staged lifecycle with default human gates.** Intake, Triage, Planning, Building, Reviewing, Human handoff,
  Complete or Cancelled. The default gates are "Approving the spec", "Answering questions" and "Merging", and "Whether
  and when it merges is your team's call".
- **Scorers and proposed self-improvement.** "Scorers classify completed runs against criteria you write", and every
  improvement "arrives as a pull request for your review".
- **Many intake channels for one work item.** Linear, Jira, GitHub label plus mention, GitLab merge-request comment,
  Slack, Teams, Azure DevOps, custom webhooks and an HTTP endpoint all create the same kind of work item, which "keeps
  its identity from intake to handoff".

## What it models

- **Units.** A work item (the request), runs (one agent execution), a foreman that coordinates, workers per role, gates.
- **Ids.** Run ids (`oz run get <RUN_ID>`) and a factory alias used in the `factory:<alias>` GitHub label. No work-item
  id format is given.
- **Statuses.** Lifecycle stages above; child run states `INPROGRESS`, `SUCCEEDED`, `FAILED`, `BLOCKED`, `ERROR`,
  `CANCELLED`. "Handoff alone doesn't complete it": the foreman completes it "after a merge notification or
  confirmation".
- **Dependencies.** "Parallel work across work items uses separate runs; within one work item, stage transitions and
  gates define what blocks the next stage." No dependency between work items was described.
- **Approval.** A gate waits for a person. Not a recorded, immutable record.
- **Where the truth lives.** Definition in git; work items, runs and metrics in the service; code on branches and pull
  requests in the code repositories.

## How an agent uses it

- **Finding work.** A trigger starts a run; nothing polls a queue. In Linear: "Tagging @warp on an issue or in a Linear
  comment starts an agent run" or assign the issue to it.
- **Reading first.** The worker's "role, execution settings, and shared instructions" from `worker.md`, setup commands
  that "run for each assignment ... before the agent starts", the issue or pull-request diff, and for children skills
  attached "from a repository in the environment". `AGENTS.md` (or `WARP.md`) is documented for interactive use; the
  pages do not say whether cloud agents read it.
- **Claiming and keeping agents apart.** Each run has its own sandbox; "Give agents sharing a host separate Git
  worktrees and branches; assigning different prompts does not isolate their files." The pages describe no claim or lock
  for a work item; the supervisor pattern says children "claim and complete each item" without saying how.
- **Identity.** `credentialStrategy` is `EXECUTOR` (default) or `CREATOR`; pull-request attribution "follows the run's
  execution identity, not necessarily the requester".
- **Finishing.** The Building stage "opens a pull request with test and visual evidence"; a summary and pull-request
  link are posted back to the issue.
- **Context cost.** Not stated. CLI commands include `oz agent run-cloud --environment <ID> --prompt`, `oz run get`,
  `oz run message send/list/watch`; the `--harness oz|claude|codex` flag lets the same run use Claude Code.

## What it checks, and how

- **Definition checks.** "Warp validates syntax, required fields, and resource access before applying a definition",
  as a pull-request check.
- **Review.** The Reviewing stage's "verdict is advisory". The overview says "a completed run alone doesn't prove the
  result is correct" and tells the user to define validation commands up front.
- **Repository integrity.** None of link integrity, id gaps, traceability or approved-record immutability.

## Where it overlaps dq-design

| Concern | Warp Factories | dq-design |
|---|---|---|
| Unit of work | work item, run | implementation item |
| Ids | run id, factory alias | prefix and number (`MI-D2`) |
| Blockers | stage gates, `BLOCKED` run state | `Blocked By` (`MI-D4`) |
| Ready work | a trigger | `ready` (`P-C19`) |
| Process definition | factory repo with `worker.md` | `dq-design.toml`, the skill |
| Approval | gate waits for a person | `*(approved DATE)*` (`CX-D3`) |
| Claim | none described | claim through a git ref (`P-C80`) |
| Finish | pull request and a merge notification | `Summary:` status change |

## What dq-design could learn

1. **A validated definition checked on a pull request.** `warp/factory-config` is a CI check that rejects a bad factory
   definition. `build --strict` already does this for the design tree; the idea is to name the CI step in the release
   or `init` output. Covered by the build and `init`; no new mechanism.
2. **Completion needs a confirmation, not only a handoff.** A work item is not complete when the agent hands off, only
   after a merge notification. The nearest dq-design mechanism is `done` on an implementation item: a finding when an
   item is marked `done` while its pull request or evidence path is missing. Covered partly by evidence path checks
   (`source.py`); a candidate for a question if a gap is seen.
3. **Gates as named, per-process settings.** The three default gates (spec, questions, merge) are a small list a project
   can extend. dq-design's approval is already fixed to decisions (`CX-D3`); a project-defined extra gate would be new
   and would need a question.

## What does not fit, and why

- **State in a web app.** Work items and runs are in the service; dq-design keeps them in files.
- **Cloud sandboxes, concurrency limits and per-run compute cost.** Hosted-product mechanics.
- **Scorers and self-improvement pull requests.** Aimed at tuning agents, not at checking a design tree.

## Not verified

- The Jira, GitHub, GitLab and Slack integration guides, factory workers and agents pages, factory API and MCP pages,
  the data-storage and billing pages and the multi-agent-runs page were not read.
- The pricing page was cut part-way; the Start and Scale factory prices rest on a model summary.
- The docs disagree in places: the GitHub trigger is `@warp` in factories and `@warp-agent` in the standalone
  integration. The factories reading was used.
- Whether cloud agents read `AGENTS.md`, and where run data lives when self-hosting, were not stated.

## Sources

- https://docs.warp.dev/agent-platform/cloud-agents/overview , `/platform/integrations/linear/`,
  `/factories/how-factories-work/`, `/factories/connect-your-factory/`, `/factories/factory-as-code/` (read to about
  40k of 86k characters), `/factories/environments/`, `/platform/orchestration/`, `/platform/access-and-identity/`,
  `/agents/cli/oz-cli/`, `/agents/capabilities/rules/` (2026-12-16)
- https://www.warp.dev/pricing , https://www.warp.dev/oz/self-hosting ,
  https://www.warp.dev/newsroom/2026/2/10/warp-launches-oz-the-orchestration-platform-for-cloud-coding-agents
  (2026-12-16)
