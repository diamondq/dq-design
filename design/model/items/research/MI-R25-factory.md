# MI-R25 What dq-design can learn from Factory

Findings for `MI-R25`, gathered on 2026-12-16 from Factory's documentation (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because Factory takes tickets to planned, validated work and pull requests, which is the
find-and-do-work half of dq-design.

## What it is

Factory (the vendor's sites now redirect from `factory.ai` to `factory.com`) sells Droid, a coding agent for the
terminal, the web, Linear and Jira.

- **Missions.** "Structured workflows for taking on large, multi-feature work with Droid", started with `/missions`. The
  docs now say "Factory Missions is being deprecated, and workstreams replace it." The launch post is dated 2026-02-26
  and reserved Missions for Enterprise and Max plans.
- **Workstreams.** Generally available on every plan: "a fleet of agents behind one goal", with an orchestrator, agents,
  machines, a shared folder, pull requests and tasks. A third-party article (2026-12-12) says a workstream is "a standing
  goal with an identity, an environment and memory".
- **Licence and price.** Proprietary in practice; the pages read do not say so, and no prices were on them.
- **Cost of adopting for dq-design.** A paid cloud or desktop product. dq-design would only interoperate (an
  `AGENTS.md` and the tree), never adopt it.

## What is unique about it

- **A readiness score for the repository itself.** Agent Readiness grades a repository (and each application in a
  monorepo) at five levels, and "To unlock a level, you must pass 80% of the criteria from the previous level"; `/readiness-fix`
  repairs what is missing. No other tool in this survey scores the repository before an agent works in it.
- **It retired its own one-shot plan.** Missions planned everything upfront and are "being deprecated, and workstreams
  replace it": a standing goal with an orchestrator, a fleet of agents and a shared folder.
- **A fresh worker per feature, with git as the hand-off.** "Each feature gets a fresh worker session with clean
  context", and validation workers run at the end of each milestone.
- **A planning gate that cannot edit.** In Spec Mode the agent must call `ExitSpecMode` to ask for approval and must not
  edit files while planning.

## What it models

- **A Mission.** "A set of features organized into milestones"; validation workers run at the end of each milestone.
  The docs estimate the number of runs as features plus twice the milestones. Ids, status words and the files a Mission
  writes in the repository are not stated; "Git is the source of truth".
- **A Workstream.** A goal that persists, tasks recorded by the orchestrator as deliverables, and a shared folder.
- **Specs.** Spec Mode can save a plan as Markdown in `.factory/docs`.
- **Absent or not stated.** Decisions, immutability, an approval record in the repository, and blockers between items.

## How an agent uses it

- **Finding work.** Tickets are assigned to a droid in Linear or Jira (Jira through Rovo Chat and the A2A protocol), or a
  mission is started with `droid exec --mission --auto high`. How the orchestrator picks the next feature is not stated,
  beyond that it can reorder features and create follow-up work to fix validation failures.
- **Claiming and isolation.** Not stated. "Each feature gets a fresh worker session with clean context"; handoffs are
  coordinated through git.
- **Approval.** "Once the plan is approved, Droid enters Mission Control." The Missions pages do not say how. Spec Mode
  has an explicit gate: Droid calls `ExitSpecMode` to ask for approval, and must not edit files while planning. The
  third-party article describes autonomy levels L1 to L4, where L1 pauses at spec, pull request and merge; the
  Workstreams docs read do not say this.
- **Context cost.** The docs give none; a Mission takes about 12 times the tokens of a normal session, at the median.
  The `AGENTS.md` guide advises one root file and nested files "only where a directory genuinely differs".

## What it checks, and how

- **Agent Readiness.** A score for a repository (and for each application in a monorepo) at five levels: Functional,
  Documented, Standardized, Optimized, Autonomous. "To unlock a level, you must pass 80% of the criteria from the
  previous level." Nine pillars: Style and Validation, Build System, Testing, Documentation, Development Environment,
  Debugging and Observability, Security, Task Discovery, Product and Experimentation. `/readiness-report` runs it and
  `/readiness-fix` repairs. Level 4 or above is recommended for Missions. The full criteria list was not on the pages.
- **Runtime safety.** Droid Shield scans for secrets and every command is classified by risk; autonomy is Off, Low,
  Medium or High; hooks and custom droids run inside Missions.
- **Not checked.** Nothing about links between records, id uniqueness, traceability or immutability.

## Where it overlaps dq-design

| Concern | Factory | dq-design |
|---|---|---|
| Unit of work | feature in a milestone; workstream task | implementation item (`MI-D6`) |
| Plan approval | plan approved, or `ExitSpecMode` | approved decisions and an accepted change (`CX-D3`) |
| Validation | validation workers per milestone | `build --strict` and the tests per item |
| Ready work | orchestrator decides | `ready` computed from items (`P-C19`) |
| Fresh context per unit | a new worker session per feature | a subagent per item, from `skill --implement` |
| Repository readiness | Agent Readiness levels | `init`, the baseline ratchet (`CR-`) |
| Agent instructions | `AGENTS.md` | the generated skill stub and `CLAUDE.md` |

## What dq-design could learn

1. **A readiness score for adopting a repository.** Agent Readiness is a fixed list of criteria in levels, each level
   unlocked at 80% of the one below. A `dq-design init --report` could list what a repository lacks to be driven by an
   agent (tests that run, a baseline, an `AGENTS.md`), by level. It would change `init` (`TC-D3`); a new question would be
   needed on whether it belongs in the tool.
2. **A planning gate that forbids edits.** Spec Mode lets the agent read but not edit until a person approves. The same
   shape exists in dq-design as "no code until nothing waits on the user" in `skill --implement`; a hook that enforces it
   (not only a rule that states it) is the new part. It would change the agent-hook set (`TC-` hooks); a change would be
   needed.
3. **A one-line cost estimate for a change.** "Runs ≈ features + 2 × milestones" is a crude but useful figure. `ready
   --target` could print the number of items and waves left. It would change the `ready` output (`P-C19`).

## What does not fit, and why

- **Autonomy levels.** Who may merge is the project's rule, and dq-design never merges.
- **Deprecated Missions.** Factory's own docs retire the one-shot plan-everything model; the article says it assumed full
  planning upfront. dq-design's changes and tree are the standing goal that replaced it, so there is nothing to copy.
- **A ticket-to-pull-request pipeline in a cloud.** It moves the truth into a service.

## Not verified

- Pricing and licence, mission ids and status words, files a Mission writes, claim and isolation mechanics, the full
  Agent Readiness criteria and the hooks page.
- The third-party article's autonomy levels do not appear in the docs read.
- The Linear and Jira integration pages were not fetched; those facts come from the `llms.txt` index.

## Sources

- https://docs.factory.com/missions/overview.md, `/features/missions/overview.md`, `/missions/planning.md`,
  `/workstreams/overview.md`, `/agent-readiness/overview.md`, `/autonomy-and-safety/specification-mode.md` (2026-12-16)
- https://factory.com/news/missions, https://factory.com/llms.txt, https://factory.com/articles/agents-md-guide.md
  (2026-12-16)
- https://www.startuphub.ai/ai-news/artificial-intelligence/2026/factory-is-replacing-missions-with-workstreams.md
  (2026-12-16, third party)
