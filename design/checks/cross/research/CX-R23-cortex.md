# CX-R23 What dq-design can learn from Cortex

Findings for `CX-R23`, gathered on 2026-12-16 from Cortex's documentation (sources at the end), for `P-C20`. Nothing here
is decided: each idea is only a candidate, and none has become a change.

Subsystem: `CX-`, because Cortex's scorecards are standards written as rules and tracked over time, the nearest
commercial analogue to `check --strict` and its findings ratchet.

## What it is

Cortex describes itself as "the EngOps Platform that keeps your entire engineering organization moving as one": "Catalog your
services, set engineering standards, and automate the work that connects them." It is a commercial service catalogue with
scorecards, initiatives, engineering-intelligence dashboards, workflows and an MCP server.

- **Price.** "Custom pricing"; the FAQ says "a per-seat model with pricing that scales based on org size". The "reported median
  about $75,000 a year" in `P-C20` was not on the pages read.
- **Licence and deployment.** Licence not stated. SaaS in US and EU regions, and a self-managed option configured through "your
  Helm chart values". SOC 2 Type 2 and ISO/IEC 27001:2022 are claimed.
- **Adoption cost for dq-design.** A service. dq-design would not call it.

## What is unique about it

- **A query language for rules.** Cortex Query Language is "data source, function, quantifier", with examples such as
  `dependencies.in().length` and `jira.numOfIssues()`, combinable with `AND`; it queries integrations "without having to move
  it, transform it, or wait for batch jobs".
- **Levels that gate and points that do not.** Rules group into ordered levels (Bronze, Silver, Gold): "An entity reaches a
  level only after passing every rule in it and below". Every rule also has a weight, and a rule with no level is "scored on
  points alone and do[es] not gate progress".
- **Scorecards as code, and then not editable in the UI.** Each scorecard is its own YAML file under `.cortex/scorecards`,
  preferably in its own repository, and "with GitOps on, you can't edit Scorecards in the Cortex UI".
- **A deadline layer on top of the rule.** Initiatives "set a clear goal ..., attach a deadline, assign owners, and Cortex will
  automatically notify users and track progress"; reminders go out 7 days and 1 day before the due date, and a Draft
  initiative sends nothing.
- **A failure message that links to a workflow.** A rule's failure message can link a Workflow with the entity preselected.

## What it models

- **Units.** Entities in a catalogue, scorecards, rules, levels, initiatives, workflows.
- **Ids.** An entity tag and a scorecard tag; a rule has an `identifier`. The entity descriptor's file name (`cortex.yaml`) was
  not stated on the pages read.
- **Statuses.** An entity's level and score. Evaluation runs are Queued, In progress, Done, Failed, Timed out or Cancelled.
- **Dependencies.** Entity dependencies appear in CQL (`dependencies.in()`).
- **Approval, immutability.** Not described. Rule exemptions exist (page not read).
- **Where the truth lives.** The catalogue and scores in the service; scorecard definitions in the UI, the API or YAML in git.

## How an agent uses it

- **MCP.** The Cortex MCP server (`github.com/cortexapps/cortex-mcp`) takes natural-language questions across "catalog,
  Scorecards, metrics, and Initiatives" and can "create and update entities, Scorecards, Initiatives, Workflows ... then run
  Workflows and check the status of each run". Only one tool name (`query_docs`) is given; the rest and the setup page were not
  read.
- **REST API.** Bearer token from the Settings page; "1000 per minute per client"; a per-entity re-evaluation endpoint.
- **CLI.** Not stated. **Context cost.** Not stated.

## What it checks, and how

- **Evaluation** "every four (4) hours" by default, or on demand with a permission. A score history graph per entity
  ("Progress") and "Trends and changes" for the last month by default; retention not stated. "Notify when scores drop" is an
  option.
- **Enforcement.** Notifications, reminders and homepage action items. No page read says a scorecard can block a deploy or a
  pull request.

## Where it overlaps dq-design

| Concern | Cortex | dq-design |
|---|---|---|
| A standard written as a rule | CQL expression with weight and level | a finding kind in `config.py` |
| Rules grouped | levels, cumulative | check groups (`CHECK_GROUPS`) |
| Score over time | per-entity progress graph | baseline shrinks only (`design-baseline.txt`) |
| Rules as code in git | `.cortex/scorecards/*.yaml` | `dq-design.toml` |
| A goal with a deadline | initiative | a change or goal (`P-C20`, goals) |
| Notify on a drop | score-drop notification | CI failure of `build --strict` |

## What dq-design could learn

1. **Rules that gate and rules that only score.** Cortex lets some rules block a level and others only add points.
   dq-design's kinds either fail `--strict` or are disabled; a "report only" mode for a kind is the same split. It matches
   the warning mode noted in `CX-R10`; one candidate for both.
2. **A recorded history of the finding count.** Cortex keeps a progress graph. The baseline file shrinks, but nothing
   records how many findings there were last week. A line in `STATUS.md` or the JSON of findings over recent commits
   (from `git log` on the baseline) would show the ratchet working. Would change `output/`; the data is already in git.
3. **A failure message that names the next action.** A rule's message can link to a workflow. A dq-design finding could
   name the command that fixes it (`baseline update`, `show <id>`). Wording in the finding messages; no new mechanism.
4. **Scorecards in their own repository.** Keeping standards separate from the catalogue is the shape for sharing one rule
   set across repositories; dq-design's equivalent (a shared `dq-design.toml`) is not designed and would need a question.

## What does not fit, and why

- **A weighted numeric score.** Same objection as `CS-R10`: a score would hide the kinds, which are the useful part.
- **A UI that is locked when GitOps is on.** dq-design has no UI.
- **A query language for rules.** dq-design's checks are code; a language would add a second way to write a check.

## Not verified

- Licence, price figures, the self-hosted answer in the FAQ, score retention, the MCP tool names, any CLI, rule exemptions,
  GitOps details, and whether a scorecard can block a deploy. The "reported median" price in `P-C20` is not confirmed.
- Pages were read as model-extracted summaries, so quotes are near-verbatim.
- The docs' front matter carried an instruction block for automated clients; it was ignored.

## Sources

- https://docs.cortex.io/ , `/standardize/scorecards`, `/standardize/cql`, `/standardize/scorecards/scorecards-as-code`,
  `/standardize/scorecards/evaluate`, `/standardize/scorecards/create`, `/improve/initiatives`, `/improve/eng-intelligence`,
  `/api.md`, `/get-started/cortex-ai-assistant/mcp` (2026-12-16)
- https://www.cortex.io/pricing (2026-12-16)
