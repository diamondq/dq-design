# MI-R29 What dq-design can learn from GitHub Issues and Projects

Findings for `MI-R29`, gathered on 2026-12-16 from GitHub's documentation (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because Issues and Projects are the tracker beside the repository, and the Copilot coding agent is the
commercial neighbour of "take an item to a branch and a pull request".

## What it is

GitHub Issues track work, and Projects give "an adaptable table, board, and roadmap" over issues and pull requests. The
Copilot coding agent (now documented under "Copilot in the cloud") can be given an issue.

- **Price and licence.** Not on the pages read; they point to billing pages. Cloud and Actions compute "draw on the same
  monthly GitHub account allowance, separate from AI credits".
- **Maturity.** Issue statuses are "in public preview and subject to change".
- **Adoption cost for dq-design.** None to read through `gh`; a sync would depend on the network and a token.

## What is unique about it

- **The tracker sits beside the code, and the link runs both ways.** A closing keyword in a pull request description
  links it and, on merge, closes the issue; the keyword counts only if the pull request targets the default branch, and the
  limits are 10 issues per pull request and 10 pull requests per issue.
- **Dependencies readable without a service client.** `gh issue view N --json blockedBy,blocking` returns blockers, and
  `gh issue create --blocked-by N` writes them, so an agent needs only the CLI.
- **Status moves with the pull request, but never closes.** A linked draft pull request moves the issue to In progress, a
  ready one to In review; automatic changes never close or reopen an issue.
- **A human gate the agent cannot press.** Workflows the agent triggers wait for "Approve and run workflows".

## What it models

- **Ids.** `#n`, or `OWNER/REPOSITORY#n` across repositories.
- **States and statuses.** Open or closed; statuses map onto categories: Backlog, Todo, In progress, In review (open or
  started) and Done, Not planned, Duplicate (closed). Choosing a closed status closes the issue. "You can change the
  status of an issue, but you can't remove it." Duplicate requires naming the duplicated issue.
- **Dependencies.** "Mark as blocked by" and "Mark as blocking"; a blocked issue shows an icon. The CLI has `gh issue
  create --blocked-by N --blocking M`, `gh issue edit N --add-blocked-by ...` and `gh issue view N --json
  blockedBy,blocking`. Only the icon is described; no enforcement.
- **Projects.** Custom fields (date, number, single select, text, iteration), up to 50 per project; table, board and
  roadmap views; built-in workflows, a GraphQL API and Actions.
- **Absent on the pages read.** Decisions and approval. Issue types, sub-issues and labels were not covered (labels only
  as built-in metadata).

## How an agent uses it

- **Starting the agent.** Assigning Copilot to an issue moves a No-status, Backlog or Todo issue to In progress. Other entry
  points are the Agents tab, the CLI, the REST API, the GitHub MCP server and IDEs. Some entry points open a pull request
  automatically; in others the agent is asked to.
- **The loop.** The agent works in a branch, opens a draft pull request and requests review. The branch name was not on
  the pages read. Comments added to the issue after assignment are not seen; new information goes on the pull request.
  Workflows triggered by the agent do not run until a person clicks "Approve and run workflows".
- **Limits.** One branch at a time and one pull request per task; it cannot work on a pull request it did not create;
  a session lasts at most 59 minutes in Actions-based mode; it works only in repositories hosted on GitHub.
- **Instructions.** `.github/copilot-instructions.md`, path-specific `.github/instructions/NAME.instructions.md` with an
  `applyTo` glob (and `excludeAgent`), and any number of `AGENTS.md` files, the nearest taking precedence. A single
  `CLAUDE.md` or `GEMINI.md` at the root is accepted too.
- **Collision handling** and the MCP server's tool count and context cost: not stated.

## What it checks, and how

- **Link in both directions.** The words close, closes, closed, fix, fixes, fixed, resolve, resolves, resolved in a pull
  request description link it; merging closes the issue. The pull request must target the default branch, "or these
  keywords are ignored". The keywords in a commit message close the issue but the pull request is not listed as linked.
  Up to 10 issues per pull request and 10 pull requests per issue. A keyword link can be removed only by editing the
  description. Manual links use the Development section.
- **Automatic status.** A linked draft pull request moves the issue to In progress, a ready-for-review one to In review;
  automatic changes never close or reopen an issue, except that In review goes back to In progress.
- **Protection.** A ruleset or branch protection rule "can prevent Copilot from creating or updating pull requests", and
  an administrator can configure a bypass. Required checks, required reviews and CODEOWNERS were not covered.

## Where it overlaps dq-design

| Concern | GitHub | dq-design |
|---|---|---|
| Unit of work | issue | implementation item |
| Ids | `#n`, repository-wide | prefix and number (`MI-D2`) |
| Blockers | blocked by and blocking, an icon | `Blocked By` and dependencies (`MI-D4`) |
| Work to code | closing keywords, both ways | `Covers:` and citations (`CS-D8`) |
| Agent entry | assign an issue | `ready --next` and a prompt |
| Instruction files | `AGENTS.md`, `copilot-instructions.md` | the skill stub, `CLAUDE.md` |
| Overview | Projects views | `STATUS.md`, HTML (`OV-D1`) |

## What dq-design could learn

1. **A numeric ceiling on links.** The limit of 10 issues per pull request and 10 pull requests per issue is a stated
   bound that keeps a link readable. A `Covers:` list or a citation count above a configured number could be a finding.
   It would change a check in `CS-` and a setting; a question would be needed on whether any limit helps.
2. **Closing words that only count in the right place.** A keyword is ignored unless the pull request targets the
   default branch. The analogue is that an id counts as a citation only in the places the grammar names (a comment, a test
   name); dq-design already limits this, so the lesson is to say so in the docs.
3. **A human gate that the agent cannot press.** Agent-triggered workflows wait for "Approve and run workflows". It is
   the same shape as dq-design's rule that only the user approves (`CX-D3`), and it confirms keeping that rule at the
   hook level, not in prose.
4. **Blocked-by through `gh`.** For the deferred sync (`MI-Q1`, `MI-Q2`), `gh issue view --json blockedBy,blocking` gives
   a no-code read path, so a one-way import would not need an HTTP client or a new dependency (`TR-D13`).

## What does not fit, and why

- **Automatic status from pull request state.** The same objection as for Linear: the commit that carries the code also
  carries the status.
- **Assignment as the trigger.** An assignee on an issue says who, not what the design requires.
- **An icon without enforcement.** dq-design's `blocked-by-finished` and readiness rules do more.

## Not verified

- Price tiers, whether Issues and Projects are proprietary, issue types, sub-issues, the `copilot/` branch name, required
  checks and CODEOWNERS, and the MCP tool count.
- The create-a-pr page was an index of entry points, not a how-to, so the pull request flow is partly from the custom
  instructions page.

## Sources

- https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/create-a-pr (2026-12-16)
- https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-coding-agent (2026-12-16)
- https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses,
  `.../using-issues/linking-a-pull-request-to-an-issue`, `.../using-issues/creating-issue-dependencies` (2026-12-16)
- https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects
  (2026-12-16)
- https://docs.github.com/en/copilot/customizing-copilot/adding-repository-custom-instructions-for-github-copilot
  (2026-12-16)
