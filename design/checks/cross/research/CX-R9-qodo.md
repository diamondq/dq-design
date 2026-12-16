# CX-R9 What dq-design can learn from Qodo

Findings for `CX-R9`, gathered on 2026-12-16 from Qodo's documentation (sources at the end), for `P-C20`. Nothing here is
decided: each idea is only a candidate, and none has become a change.

Subsystem: `CX-`, because Qodo's useful idea is checking a change against the repository's own rules, which is a
cross-file check.

## What it is

Qodo is a commercial "AI codebase quality and governance platform"; the current product is Qodo Review (v2). The docs list
Qodo Merge, PR-Agent and Qodo Gen only as "Historical names". It reviews in pull requests, a CLI and (through an MCP
server) from a coding agent. It supports GitHub, GitLab, Bitbucket, Azure DevOps and Gerrit, with multi-tenant,
single-tenant and on-premises deployment. The IDE plugin was retired on 2026-11-01.

- **Price (pricing page).** 14-day free trial; Pro team "$30 /mo" with about 19 reviews' worth of credits ("2,000
  credits", "$.015 per credit, pooled across the team"); Enterprise custom. "We don't offer a permanent free tier." A
  review costs "About $1.55 on average, with no per-seat pricing". Qualified open-source projects can apply for free
  access.
- **Licence and maturity.** Not stated in the pages read, and whether PR-Agent is still maintained as open source is not
  stated. No release or activity figures.
- **Adoption cost for dq-design.** A service. dq-design would not call it; Qodo would read dq-design's files.

## What is unique about it

- **It imports rules from the files other tools already use.** The default rule sources are `AGENTS.md`, `CLAUDE.md`,
  `GEMINI.md`, `best_practices.md`, `RULE.md`, `.cursorrules`, `copilot-instructions.md` and
  `pr_compliance_checklist.yaml`, "wherever those files appear in the repository", plus any folder an admin lists.
- **Rules are mined from review history.** "Rule Miner" discovers "recurring review patterns in pull request history and
  generate[s] rules", and "Suggested rules" are a queue to review. Newly extracted rules "are active by default and don't
  require approval".
- **Workflows decide on structured findings.** An approval workflow can use finding count, severity, categories, finding
  type, "Rule status: Complies with or Violates" and merge risk (Low, Medium, High) to auto-approve as `qodo-bot` or add a
  label; "Approval guards override workflows".
- **A resolved-finding lifecycle.** Each finding becomes ✓ Resolved, ✗ Dismissed or ⊖ Outdated as commits arrive.

## What it models

- **Units.** Findings (rule violations, requirement gaps, other categories), rules ("Review Standards"), workflows.
- **Ids and dependencies.** Not described.
- **Statuses.** Finding states above; severities `action_required`, `remediation_recommended`, `informational`.
- **Approval and immutability.** Approval is a workflow outcome on a pull request, not a state on a document. Rules have
  no immutability.
- **Where the truth lives.** Rule files in the repository (default branch by default); portal settings and the
  `.pr_agent.toml` settings file in the repository root, a wiki page or a settings repository, where "A repository's local
  configuration always overrides both". The docs recommend the portal for settings.

## How an agent uses it

- **Finding work.** Not a work queue. The agentic toolbox is "a CLI-powered quality counterpart for coding agents", with
  skills named Reviewer, Review Resolver, Manage Standards, Get Rules, Codebase Wisdom and Agent Session Review, and a
  local review over MCP that can "link them to a pull request".
- **Context cost.** Not stated.
- **Claiming and finishing.** Not applicable; findings are resolved by later commits.

## What it checks, and how

- **Against the repository's own rules.** Findings include "Rule violations" and "Requirement gaps"; a compliance
  category exists. Ticket checks against Jira, Linear or GitHub issues are linked but not read.
- **Enforcement.** The pages never say a finding fails CI or blocks a merge. Workflows can approve or label; "A merge bot
  can monitor the label" outside Qodo. Workflows are Beta and need a portal admin.
- **Repository integrity.** No link, id, traceability or immutability checks.

## Where it overlaps dq-design

| Concern | Qodo | dq-design |
|---|---|---|
| Rules the change is checked against | imported rule files, portal rules | decisions, `build --strict` kinds |
| Where rules live | files plus portal | files only |
| Finding lifecycle | resolved, dismissed, outdated | findings ratchet (`design-baseline.txt`) |
| Severity | three levels | one level per kind (`config.py`) |
| Block or approve | workflow, label | CI exit code of `build --strict` |
| Rules from history | Rule Miner | none |

## What dq-design could learn

1. **A third state for a finding.** Qodo's ✗ Dismissed ("no longer needs action") and ⊖ Outdated sit beside Resolved.
   dq-design's baseline only shrinks, so a finding is either present, baselined or gone. A recorded reason for a
   baselined finding, or an "outdated" note when its subject was removed, would change `baseline.py` and the baseline
   file. New; it needs a question because the baseline file's format is fixed.
2. **Severity as a column.** `action_required`, `remediation_recommended`, `informational` map to dq-design's finding
   kinds. A per-kind severity setting in `dq-design.toml` (`config.py`'s `CHECK_GROUPS`) would let a project demote a
   kind without disabling it. New.
3. **Mine rules from what reviewers keep saying.** Rule Miner suggests rules from accepted review comments. The
   dq-design analogue is suggesting a *proposed* decision from the same finding recurring in the baseline history. A
   candidate for a research item, not an idea to build.
4. **Read the files other tools already read.** Qodo's list shows which steering names are common; dq-design's skill stub
   lives under `.agents/skills` and `.claude/skills`. Nothing to change; confirms the layout.

## What does not fit, and why

- **Rules active without approval.** Auto-activated mined rules are the opposite of `CX-D3` (only the user approves).
- **A portal that overrides files, or files that override the portal.** dq-design keeps configuration in one file.
- **Credits and per-review pricing.** Hosted-product mechanics.

## Not verified

- Licence, whether PR-Agent is maintained, the open-source programme page, the CLI and MCP parameters, the ticketing
  integration, the dismiss page, the changelog, and any context cost.
- How suggested rules are approved in detail. The "32.7K" figure on the pricing page is unexplained and is not used.

## Sources

- https://docs.qodo.ai/ , `/llms.txt`, `/core-concepts/qodo-platform-overview`,
  `/governance/rule-enforcement/configure-rule-import-sources-and-instructions`, `/configuration/configuration-file`,
  `/code-review/track-resolved-findings`, `/governance/set-up-approval-workflows` (2026-12-16)
- https://www.qodo.ai/pricing/ (2026-12-16)
