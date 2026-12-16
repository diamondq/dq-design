# MI-R30 What dq-design can learn from GitLab Premium and Ultimate

Findings for `MI-R30`, gathered on 2026-12-16 from GitLab's documentation (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because what GitLab offers is a tracker whose requirements and compliance frameworks link to merge
requests, which bears on work items, blockers and how an agent reads them.

## What it is

GitLab is a commercial DevSecOps platform, which its own pricing page describes as one that "combines the ability to
develop, secure, and operate software in a single application". Premium and Ultimate are the paid tiers of the same
product.

- **Price (pricing page).** Free "$ 0 per user/month"; Premium "$ 29 per user/month, billed annually"; Ultimate "Get custom
  pricing".
- **Tier gating, by page.** Requirements: Ultimate. Compliance frameworks and the compliance center: Premium and Ultimate;
  framework requirements and controls and enforced compliance pipelines: Ultimate. Linked items: all tiers, but
  blocks and is-blocked-by need Premium. Required merge request approvals: Premium and Ultimate. The MCP server: all tiers.
  Test cases: Ultimate.
- **Licence.** Not stated on any page read. The pricing FAQ says an unrenewed Enterprise Edition "will not be functional
  anymore" and that you can "downgrade to GitLab Community Edition, which is free to use". The community edition's licence
  was not verified.
- **Adoption cost for dq-design.** A service, or a self-managed server. dq-design would only read it.

## What is unique about it

- **One application for the whole path.** Planning, merge requests, pipelines, security and compliance are in one
  product with one permission model, and the MCP tools "reuse REST/GraphQL permissions". No other tracker in this survey
  puts the pipeline and the requirement in the same data store.
- **A requirement is satisfied by a CI job.** A job with `artifacts:reports:requirements` writes `passed` or `failed` per
  requirement IID (or `"*":"passed"` for all), and the requirement is then marked Satisfied. A manual job can be
  "blocking (`allow_failure: false`)".
- **Compliance as labelled controls.** A compliance framework "is a label to identify that your project has certain
  compliance requirements", made of requirements, each "made up of one or more controls" (at most five), with about 20
  templates (SOC 2, ISO 27001:2022, NIST 800-53 Rev 5, PCI DSS v4.0.1, FedRAMP and others). Controls are "checks against
  the configuration or behavior of projects".
- **A read-only switch on the agent surface.** The MCP server accepts a header, `X-Gitlab-Mcp-Server-Read-Only: true`, and
  toolset headers (`work_items`, `merge_requests`, `ci` and others) that limit which tools exist.

## What it models

- **Units.** Requirements (in migration to work items), test cases, work items, merge requests, compliance frameworks,
  requirements and controls.
- **Ids.** Per-project IIDs, shown as `REQ-1` in the CI example; across projects `project#44`, `group/project#44`.
- **Statuses.** A requirement is Open or Archived and Satisfied, failed or missing. Satisfaction is set by a checkbox or a
  CI job.
- **Dependencies.** Linked items are bi-directional: "Relates to", "Blocks", "Is blocked by", across projects and groups.
  "Warnings appear when closing items that have open blockers." Link types specific to requirements: not stated.
- **Approval.** Merge request approvals, plus approval policies on Ultimate. No immutability of an approved item.
- **Where the truth lives.** The service. Requirements are per project; frameworks live on the top-level group.

## How an agent uses it

- **MCP server** at `https://<host>/api/v4/mcp`, OAuth token with the `mcp` scope or a fine-grained personal access token.
  Eleven toolsets, `work_items` among the defaults, and a read-only mode. "You're responsible for guarding against
  prompt injection when you use these tools." The tool list and its token cost were not read.
- **Issues to merge requests.** The Duo Developer Flow is listed as "Convert issues into merge requests"; the server
  instructions "tell your AI tool to propose a matching GitLab Duo flow, and to confirm with you before it starts one".
- **Claiming and finishing.** Not described. `glab` was not covered.

## What it checks, and how

- **Approvals.** Free: optional and "don't prevent merging". Premium and Ultimate: "Required approvals enforce code reviews
  by specified users. Without these approvals, merging is not possible." A merge is also blocked by conflicts, open threads
  and a failed pipeline.
- **Compliance controls.** Reported per project. Whether a failing control blocks a merge is not stated on the pages read.
  External controls report `pending`, `pass`, `fail` or `not_applicable`.
- **Repository integrity.** No link integrity, id uniqueness or immutability of approved records of a design tree.

## Where it overlaps dq-design

| Concern | GitLab | dq-design |
|---|---|---|
| Unit of work | work item | implementation item |
| Ids | IID per project | prefix and number (`MI-D2`) |
| Blockers | Blocks and Is blocked by, with a close warning | `Blocked By` (`MI-D4`) |
| Requirement satisfied | CI report, or a checkbox | evidence and tests per item (`CS-D8`) |
| Compliance as controls | framework, requirements, controls | `build --strict` finding kinds |
| Approval | required merge request approvals | `*(approved DATE)*` by the user (`CX-D3`) |
| Read-only agent mode | header on the MCP server | `ready` and `show` write nothing |

## What dq-design could learn

1. **A result file that satisfies a requirement.** The `requirements` CI report is a small JSON map of id to
   `passed` or `failed`. dq-design could accept the same shape as test evidence for a decision (alongside the JUnit
   ingestion already noted in `CS-R6`), so a CI job rather than a person records that a decision is satisfied. It would
   change the coverage rollups; a candidate for that change, not a new one.
2. **A close-time warning on open blockers.** GitLab warns when an item with open blockers is closed. The dq-design
   analogue is a finding when an item is marked `done` while something in its `Blocked By` is unfinished; the
   `blocked-by-finished` rule (noted in `MI-R29`) already covers the reverse. Check whether the forward case is covered
   before proposing it.
3. **Toolsets as a way to shrink the agent's surface.** Headers choose which tool groups an agent sees. dq-design's
   command set is small; the idea matters only if an MCP surface is ever added (`TC-`).
4. **A read-only mode stated as a switch.** Same note as `MI-R28` and `CX-R8` (agent write access off by default).

## What does not fit, and why

- **Everything in one application.** dq-design is the design layer beside whatever tracker a project already uses.
- **Compliance templates for SOC 2, ISO 27001 and others.** Regulated-product content, not a design tree.
- **Per-tier feature gating.** Commercial packaging.

## Not verified

- The licence of the community and enterprise editions, the full MCP tool list and token cost, `glab`, test-case linking,
  requirement-specific link types, whether a failed control blocks a merge, and where per-control results are stored.
- The compliance frameworks page and the MCP server page were read to about 40k characters verbatim; the rest is a model
  summary, and the facts that depend on that part (external control timing, four vulnerability tools) are not repeated
  above except the `pending` states.
- The related-issues page has moved; its target page was read instead.

## Sources

- https://docs.gitlab.com/ee/user/project/requirements/ , `/ee/user/compliance/compliance_center/`,
  `/ee/user/compliance/compliance_frameworks/`, `/user/work_items/linked_items/`, `/user/project/merge_requests/approvals/`,
  `/ci/yaml/artifacts_reports/` (2026-12-16)
- https://docs.gitlab.com/ee/user/gitlab_duo/model_context_protocol/ , `/user/model_context_protocol/mcp_server/`,
  `/user/duo_agent_platform/` (2026-12-16)
- https://about.gitlab.com/pricing/ (2026-12-16)
