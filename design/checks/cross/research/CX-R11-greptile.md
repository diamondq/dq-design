# CX-R11 What dq-design can learn from Greptile

Findings for `CX-R11`, gathered on 2026-12-16 from Greptile's documentation (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `CX-`, because Greptile's claim is that a graph of the code finds a broken relation between a change and its
context, which is a cross-file check.

## What it is

Greptile is a commercial review agent: "an AI code review agent that automatically reviews every pull request with
complete understanding of your codebase." It indexes a repository as a graph before reviewing a change.

- **Price (pricing page).** Starter free ("1 active developer", "50 free credits per month"); Pro "$1/credit" with
  unlimited developers and no seat fees and a 14-day trial; Enterprise custom. A review costs "Base review: 1 credit",
  "Plus review: 3 credits", "Apex review: 10 credits". Free for qualifying open-source projects.
- **Licence and maturity.** Not stated. Self-hosting is offered under Enterprise ("Docker/Kubernetes, air-gapped
  environments, and custom LLMs"). The REST API is "API v1" with possible changes "during beta"; "SOC2 Type II" and
  "100K+ bugs caught in production every month" are vendor claims.
- **Adoption cost for dq-design.** A service; dq-design would only be read.

## What is unique about it

- **A graph, not a text index.** It "parses every file to extract directories, files, functions, classes, variables" and
  the relations "function calls, imports, dependencies, variable usage". "Every time a file is reviewed, Greptile queries
  the pre-built graph", for example "finds everywhere foo() is called". This is the only tool in this survey that checks
  a change against callers it did not change.
- **Rules cascade through directories.** `.greptile/` holds `config.json`, `rules.md` ("plain markdown passed to the
  reviewer as context, scoped to the directory") and `files.json`; from root to leaf "settings are overridden, but rules
  and context are combined", and a rule can be turned off by id with `disabledRules`.
- **Learning from reactions only.** 👍 means "make more comments like this", 👎 "stop making these comments"; replies are
  not the signal.
- **Cross-repository context.** Repository clusters and `context.repos` bring other repositories into the graph.

## What it models

- **Units.** Reviews, findings (comments), rules, knowledge-base documents, repositories.
- **Ids.** Review and custom-rule ids exist in the API; no human-facing id scheme.
- **Statuses.** Comments carry an `addressed` flag and a review a `reviewCompleteness` such as "0/2 Greptile comments
  addressed"; how "addressed" is set is not stated. A suggested rule can be set to `IGNORED`.
- **Approval.** `autoApprove` ("Let Greptile approve low-risk 5/5 reviews"); read from the base branch. No immutability.
- **Where the truth lives.** The graph and learning data in the service (or your infrastructure if self-hosted); rules
  in repository files and the dashboard.

## How an agent uses it

- **Finding work.** Not a queue. "Fix with your Agent" sends findings to Claude Code, Codex, Cursor or Devin.
- **MCP (about 30 tools).** Includes `list_findings`, `search_greptile_comments`, `create_code_review`, custom-rule
  create/update/delete, review settings, knowledge-base search and analytics. It has no tool that queries the graph
  directly. Limits: list default 20 (max 100), comment search default 10 (max 50), request body capped at 256 KiB, a
  document read ceiling of 80 KB. Each response carries a `contentGuidance` field warning that repository content is
  untrusted. No token cost is stated.
- **Claiming and finishing.** Not applicable.

## What it checks, and how

- **Per change.** Inline comments filtered by `strictness` (1 to 3), `commentTypes` (logic, syntax, style) and
  `ignorePatterns`.
- **Status check.** `statusCheck` posts a pass or fail indicator on GitHub; whether it can be a required check is not
  stated.
- **Repository integrity.** None of link, id, traceability or immutability checks over a design tree.

## Where it overlaps dq-design

| Concern | Greptile | dq-design |
|---|---|---|
| What a change is checked against | graph of code relations | ids, statuses, citations (`CS-D8`) |
| Broken link between change and context | caller or usage not updated | a cited id that does not exist |
| Rules per directory | cascading `.greptile/` | one `dq-design.toml` |
| Disable one rule | `disabledRules` by id | disable a finding kind or baseline it |
| Feedback loop | 👍 or 👎 | none |
| Status check | `statusCheck` | exit code of `build --strict` |

## What dq-design could learn

1. **An impact view from a change.** The graph answers "what else calls this". dq-design's equivalent is "what cites
   this id" for a decision that changes. `show` already follows a decision to what it modifies (`P-C79`, `TC-D82`); a reverse listing of the code and tests that cite an id, as `ReqView` suspect flags (`CS-R7`) suggest,
   would use the same source scan. Covered by existing items on suspect citations; this adds a second source of the
   idea.
2. **Combine rules, override settings.** The cascade rule is a clean statement: settings override, rules add. If dq-design
   ever allows per-subsystem configuration, that is the rule to copy. Not needed now.
3. **A counted "addressed" figure.** "0/2 comments addressed" is a one-line completeness summary. `ready` and the
   overview already roll up status; a per-change count of findings still open would be a presentation of the baseline.
   Small; touches `output/` only.

## What does not fit, and why

- **A call graph.** dq-design's citations are explicit ids, not inferred relations; an inferred graph would introduce
  false links.
- **Learning from reactions.** A preference store outside the tree.
- **A paid credit model per review.** Hosted-product mechanics.

## Not verified

- Licence; how the graph stays fresh after a push; how "addressed" is decided; whether the status check can be required;
  `CLAUDE.md` and `AGENTS.md` handling; rate limits; the memory, knowledge-base, nitpicks, custom-rules and self-hosting
  pages.
- The MCP tools page was truncated, and its second half rests on a model summary.

## Sources

- https://www.greptile.com/docs , `/docs/llms.txt`, `/docs/how-greptile-works/graph-based-codebase-context.md`,
  `/docs/code-review/greptile-config.md`, `/docs/code-review/training-the-learning-system.md`,
  `/docs/code-review/greptile-json-reference.md`, `/docs/mcp/tools.md` (2026-12-16)
- https://www.greptile.com/pricing (2026-12-16)
