# CX-R10 What dq-design can learn from CodeRabbit

Findings for `CX-R10`, gathered on 2026-12-16 from CodeRabbit's documentation (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `CX-`, because the interesting part is how a reviewer is told what to check and how its findings are tracked,
which is a cross-file check.

## What it is

CodeRabbit is a commercial review product that now describes itself as a "trust layer": "Review, prioritize, understand,
test, and secure agent-generated changes across pull requests, your IDE, CLI, and team chat." It has Review, Triage,
Explain, Verify, Secure, a cloud Coding Agent, a CLI, IDE extensions and an MCP server.

- **Price (pricing page).** Billed per review in "Carrots" ("1 Carrot = $1"): Essentials "1 Carrot / review" (25 files,
  3 pre-merge checks); Advanced "3 Carrots / review" (50 files, 5 checks); Enterprise by contact. Older seat prices
  remain mentioned ("$30 per developer per month"). A 14-day Advanced trial; free reviews for public repositories;
  limited free CLI reviews.
- **Licence and maturity.** Not stated on the pages read. One claim, "catches 70% more bugs that span files", is sourced
  to the vendor's "internal evaluations, December 2026".
- **Adoption cost for dq-design.** A service that reads the repository. The only file it asks for is `.coderabbit.yaml`.

## What is unique about it

- **Review checks written in plain English.** A custom check is a name (up to 50 characters) and instructions (up to
  10,000 characters), run "in a secure, read-only sandbox", with mode `off`, `warning` ("Display warnings but don't block
  merges") or `error`. Up to 20 on higher plans.
- **A check that publishes as a CI check run.** In V3 a Markdown file under `.coderabbit/pre-merge-checks/` becomes a
  GitHub Check Run (`failure` in error mode, `neutral` in warning mode). "Publishing a Check Run does not make it a
  required check."
- **Learnings from conversation.** Replying to a comment, or `@coderabbitai add a learning using
  docs/coding-standards.md`, records a preference. Approval can be required with `approval_delay` of 0 to 30 days. The
  docs keep learnings apart from configuration: "use configuration for documented standards and learnings for
  preferences that come up during review".
- **It reads every assistant's rule file.** `**/AGENTS.md`, `**/CLAUDE.md`, `**/.cursorrules`,
  `.github/copilot-instructions.md`, `**/GEMINI.md`, `**/.windsurfrules`, `**/REVIEW.md`, `.claude/rules/**/*.md` and
  agent skills, each applying "to the directory it lives in and all of its subdirectories".
- **An agent-mode review stream.** `coderabbit review --agent` writes one JSON object per line (`review_context`,
  `status`, `heartbeat`, `finding`, `complete`, `error`) with a `severity` and `codegenInstructions` for an agent to act
  on, and `--gate <severity>` exits `0`, `1` or `2`.

## What it models

- **Units.** Findings and a walkthrough on a pull request; pre-merge checks; learnings.
- **Ids and dependencies.** Not described.
- **Statuses.** Check modes above; finding severities `critical`, `major`, `minor`, `trivial`, `info`, `none`.
- **Approval.** `@coderabbitai approve`, and automatic approvals paired with `error` checks. No immutable record.
- **Where the truth lives.** Configuration: the repository file, central configuration, repository web settings or
  organisation defaults, "the first of these that exists", with no merging "unless inheritance is on". Learnings and
  reviews: the service.

## How an agent uses it

- **Finding work.** None; it reviews. The CLI returns findings to an agent in the stream above; "For finding events use
  `codegenInstructions` for agent fix logic and fall back to `comment`".
- **Context cost.** Not stated; a CLI review should be given "at least 15 minutes or run ... in the background". The MCP
  server (request and read reviews of open pull requests) is on every plan except self-hosted GitHub Enterprise Server.
- **Claiming.** Not applicable.

## What it checks, and how

- **Built-in pre-merge checks.** Pull-request title, description, and "Issue Assessment" ("Verify PRs address linked
  issues without containing out-of-scope changes").
- **Enforcement.** An `error` check blocks a merge only "when paired with Automatic Approvals"; the status check named
  `CodeRabbit` blocks only if `reviews.fail_commit_status: true` (default false), and "No setting guarantees that
  CodeRabbit reviews every pull request before it merges". Skipped and rate-limited reviews count as passing.
- **Overrides.** Per pull request, with an "Ignore" checkbox or `@coderabbitai ignore pre-merge checks`.
- **Configuration validation.** JSON schemas (`schema.v2.json`, `schema.v3.json`) give editor validation.
- **Repository integrity.** None of link, id, traceability or immutability checks.

## Where it overlaps dq-design

| Concern | CodeRabbit | dq-design |
|---|---|---|
| What is checked | built-in and custom pre-merge checks | `build --strict` finding kinds |
| Custom check | natural-language instructions | none; a check is code |
| Severity of a check | `off`, `warning`, `error` | disable a group in `dq-design.toml` |
| Findings out to an agent | NDJSON stream, `--gate` exit code | `--json`, exit code of `build --strict` |
| Suppress for one change | Ignore checkbox | `baseline update` (shrinks only) |
| Steering files read | many assistants' files | `CLAUDE.md`, the skill |
| Config validated | published JSON schema | `--show-config`, config tests |

## What dq-design could learn

1. **A three-level mode per check.** `off`, `warning` and `error` is a small, familiar scale; dq-design has enable or
   disable per group (`CHECK_GROUPS`). A `warning` mode that prints a finding but does not fail `--strict` would change
   `config.py` and `cli.py`. New; compare with the ratchet, which already tolerates known findings.
2. **A published JSON schema for `dq-design.toml`.** CodeRabbit ships `schema.v3.json` so editors validate the file.
   dq-design validates in code (`config.py`) and has `--show-config`; a schema export would change `config.py` and add a
   `config --schema` output. New.
3. **A gate threshold on an agent run.** `--gate <severity>` with three exit codes (passed, incomplete, blocked) separates
   "could not finish" from "found a problem". `build --strict` has one failing exit; a distinct code for "tool error"
   against "findings" would change `cli.py`. Check against the current exit codes before proposing.
4. **Tell the user that no setting guarantees a review.** CodeRabbit says plainly what its check cannot guarantee.
   dq-design's skill could state that `build --strict` only checks what is committed. Documentation only.

## What does not fit, and why

- **Natural-language checks.** The result varies run to run; dq-design's findings are deterministic by design.
- **Learnings from chat replies.** A preference store outside the design tree, applied without a decision.
- **Per-review Carrot billing.** Hosted-product mechanics.

## Not verified

- Licence; the configuration reference, review-style, review-instructions, approval and validate-and-test pages; the
  headless CLI and MCP pages; the plans page with free-tier limits.
- The exact key names for review profile and tone were not confirmed.
- No page says a reply alone suppresses a finding.

## Sources

- https://docs.coderabbit.ai , `/llms.txt`, `/configuration/index.md`, `/knowledge-base/learnings.md`,
  `/knowledge-base/code-guidelines.md`, `/pr-reviews/pre-merge-checks.md`, `/pr-reviews/status-check.md`,
  `/guides/commands.md`, `/cli/agent-mode.md` (2026-12-16)
- https://www.coderabbit.ai/pricing (2026-12-16)
