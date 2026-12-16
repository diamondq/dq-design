# CS-R10 What dq-design can learn from CodeScene

Findings for `CS-R10`, gathered on 2026-12-16 from CodeScene's documentation and repository (sources at the end), for
`P-C20`. Nothing here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `CS-`, because CodeScene is a gate on code that must not get worse, with a machine-readable target for an
agent; that is the checks-on-code side, and its closest counterpart is the findings ratchet (`CR-`).

## What it is

CodeScene (CodeScene AB) is a commercial "behavioral code analysis platform" with a Code Health score, a CLI (`cs`), pull
request integrations and an MCP server for agents. The MCP repository has been renamed from `codescene-mcp-server` to
`codehealth-mcp` (release 1.5.21 on 13 November is "Rename to CodeHealth MCP").

- **Licence.** The MCP server "includes both open-source and closed-source software components"; the open parts are
  Apache-2.0, the closed parts have a limited licence in object code form, and the LICENSE does not say which is which.
- **Price.** Standard €18 and Pro €27 per active author a month (an active author committed in the last three months),
  billed yearly; Enterprise custom; free for open-source projects. The MCP price differs between pages: "€86 billed
  yearly" with a 14-day trial on the product page, "€8 or $9 per month" with a 30-day trial in its FAQ.
- **Maturity.** About 94 stars and 1,272 commits; MCP tags 1.5.18 (6 November) to 1.5.27 (16 December). The Docker
  distribution is being retired, with no images after 2026-12-31.
- **Adoption cost for dq-design.** A subscription and a binary; not adoptable, and a different domain (code quality, not
  design).

## What is unique about it

- **A gate on the change, not on the score.** The pull request check is a delta against the target branch, so the baseline
  is the branch and no baseline file is stored: "No matter what baseline we start from, we never want our code to become
  harder to read".
- **A deterministic score computed locally.** Code Health runs from 10 (optimal) to 1 across "25+ factors", on the user's
  machine, with function-level detail from a separate feature.
- **Gates as code with first-match-wins.** `.codescene/custom-quality-gates.json` is tried in order, and "if none matches
  all gates are disabled".
- **Agent instructions with a number and a loop.** The repository's `AGENTS.md` gives a target, a step size ("3-5 small,
  reviewable steps") and a re-run after each step, and says not to mark changes ready "unless risks are explicitly
  accepted".

## What it models

- **Code Health.** A score from 10 (optimal) down to 1, per file, "an aggregated metric built on 25+ factors" (the
  terminology page says 25-30 depending on language). The product page bands it: 9 and above is healthy, 9.5 "AI-ready",
  4 to 8.9 problematic, 1 to 3.9 unhealthy. Smells named include complex method, large method, deep nesting, bumpy road,
  low cohesion and brain or god functions. The page calls it a deterministic score computed on the user's machine; the
  algorithm is not described. Function-level analysis is done by a separate feature (X-Ray).
- **Gates.** Chosen by a quality profile (The Bare Minimum, Clean Code Collective, Pay down tech debt, Customizable
  Safeguards) with boolean keys such as `hotspot_decline`, `critical_health_rules`, `new_code_health` and
  `codeowners_for_critical_code`. Configured as code in `.codescene/custom-quality-gates.json`; the first matching rule
  wins, and if none matches all gates are disabled. Rule weights and thresholds sit in `.codescene/code-health-rules.json`.
- **Targets.** 10.0 in the agent instructions; 9.5 "ideally 10" on the product page. A business-case tool uses 5.15
  (industry average), 9.1 (top 5%) or 10.0.
- **Absent.** Decisions, ids, work items, and a stored baseline file.

## How an agent uses it

- **MCP tools.** 27 in the tools list (Code Health analysis 5, rules configuration 4, tech debt and insights 6, usage 1,
  server management 11); 7 need CodeScene Core in the cloud or on premises. Prompts: login, logout,
  `review_code_health`, `plan_code_health_refactoring`. Install by `npx`, Homebrew, a Windows installer, a binary, Docker
  or a Claude Code plugin (`claude mcp add codescene -- cs-mcp`). Token cost of the schemas is not stated.
- **What the agent is told.** The repository's `AGENTS.md`: "Code Health is authoritative", target 10.0, run a
  pre-commit safeguard before each commit and a change-set analysis before opening a pull request; on a regression run a
  review, refactor in "3-5 small, reviewable steps" and re-run after each; "do not mark changes as ready unless risks are
  explicitly accepted".
- **Where it runs.** "All analysis ... is performed on your machine, against your local repository"; only hotspots and
  goals are fetched by REST from the user's account, and the server checks GitHub for new releases unless
  `CS_DISABLE_VERSION_CHECK` is set.

## What it checks, and how

- **Delta, not absolute.** The pull request check is a delta analysis against the target branch, run by webhook for
  GitHub, Bitbucket, GitLab, Azure and Gerrit. "Checks will fail for any file where the code health declines" is the
  stated behaviour of the profile that forbids decline.
- **Pre-commit.** The CLI hook runs `cs delta --git-hook --staged` and "blocks commits which would lower Code Health or
  introduce new unhealthy code". `cs delta --output-format json` reports new issues only.
- **Ratchet.** "No matter what baseline we start from, we never want our code to become harder to read" is the stated
  principle; no stored baseline file is documented, so the baseline is the target branch.
- **Not stated.** Numeric thresholds, `cs delta` exit codes, a CI example and the gate verdict schema.

## Where it overlaps dq-design

| Concern | CodeScene | dq-design |
|---|---|---|
| Must not get worse | delta against the branch | the findings ratchet against `design-baseline.txt` (`CR-`) |
| Gate before commit | `cs delta` pre-commit hook | `build --strict`, hooks (`TC-`) |
| Gate in review | pull request webhook | CI |
| Gate rules as data | `.codescene/*.json` | `dq-design.toml` (`MC-`) |
| Instructions to the agent | `AGENTS.md` with a target and a loop | the skill, `CLAUDE.md` |
| Machine-readable result | JSON from `cs delta` | `--json` on `ready` and `build` (`OV-D1`) |
| Local analysis | on the user's machine | the same |

## What dq-design could learn

1. **A baseline that is the branch, not a file.** CodeScene compares against the target branch and needs no stored
   file; dq-design stores `design-baseline.txt`. A `check --against <ref>` that reports only the findings new since a
   git ref would give a ratchet with no file to merge. It is the `check --at <ref>` idea in `CX-R6`; it would be a
   candidate for that change.
2. **A staged-files hook.** `cs delta --staged` runs on what is about to be committed. A `dq-design check --staged` that
   checks only the design files in the index would make a fast pre-commit hook. It would add an option to `check`
   (`TC-`); a change would be needed.
3. **A loop in the agent instructions with a number to reach.** The `AGENTS.md` gives a measurable target, a step size
   ("3-5 small, reviewable steps") and a re-run after each step. dq-design's `skill --implement` has the loop and no
   number; the number it could give is zero new findings, which it already says.
4. **First match wins, and no match means off.** Gate rules are tried in order and nothing matching disables all gates;
   a stated rule like this is easy to reason about. It applies if dq-design ever adds path-scoped suppression (`MI-R8`'s
   severity idea).

## What does not fit, and why

- **A numeric score for design.** A design tree has no sound scale like Code Health; a score would hide the finding
  kinds, which are the useful part.
- **Hotspots and organisational factors from git history.** Different domain.
- **A subscription, cloud-side targets and closed components.**

## Not verified

- The scoring algorithm, numeric gate thresholds, the exit codes of `cs delta`, the open and closed split of the MCP
  server, the MCP schema token cost, and the CLI's own licence and price.
- Pages disagree on the target (10.0 against 9.5), the MCP price and trial length, and some tool names (`AGENTS.md` against
  `tools.md`); the tools list was used for names, and the product page for bands.
- `docs/guides/delta/quality-gates.html` returned 404; the pull request integration guide was used for the gates.

## Sources

- https://codescene.io/docs/developer-tools/mcp/codescene-mcp-server.html and https://codescene.com/product/mcp-server
  (2026-12-16)
- https://github.com/codescene-oss/codehealth-mcp (README, `docs/tools.md`, `AGENTS.md`, LICENSE, releases), read
  2026-12-16
- https://codescene.io/docs/cli/index.html, `/cli/command-reference.html`,
  `/guides/pr-integration/integrate-into-ci-cd.html`, `/terminology/codescene-terminology.html` (2026-12-16)
- https://codescene.com/pricing (2026-12-16)
