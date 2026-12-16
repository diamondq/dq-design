# MI-R47 What dq-design can learn from GitHub Copilot

Findings for `MI-R47`, gathered on 2026-12-16 from GitHub's documentation (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change. It covers Copilot's instructions, Spaces,
custom agents and hooks; the coding agent's issue-to-pull-request flow is in `MI-R29`.

Subsystem: `MI-`, because what is studied is steering an agent, which is the job of the files an agent reads before it
works.

## What it is

GitHub Copilot is GitHub's commercial coding assistant: chat, completion, a cloud agent, code review and a growing
customisation set (instructions, prompt files, custom agents, subagents, skills, hooks, MCP).

- **Price (plans page, verbatim table).** Free; Student free; Pro "$10 USD per month"; Pro+ "$39 USD per month"; Max "$100
  USD per month"; Business "$19 USD per granted seat per month"; Enterprise "$39 USD per granted seat per month".
  Allowances are in "GitHub AI Credits". Annual prices and the cloud-agent and code-review inclusions per plan were in
  the unread part of a 216k-character page and are not recorded.
- **Licence.** No page read states one.
- **Adoption cost for dq-design.** None to be read by it: Copilot reads `AGENTS.md` and `CLAUDE.md`, which dq-design
  already uses.

## What is unique about it

- **The widest range of steering surfaces.** Repository-wide, path-specific, agent instruction files, custom agent
  profiles, skills, hooks, prompt files, personal and organisation instructions, with different support per surface.
  No other tool in this survey has so many layers.
- **Path-specific instructions by glob.** `.github/instructions/**/*.instructions.md` with an `applyTo` frontmatter glob
  (comma-separated patterns), so a rule applies only to matching files.
- **Custom agents versioned by commit.** A profile is `.github/agents/<name>.agent.md`; "Custom agent versioning is based
  on Git commit SHAs for the agent profile file", and the agent runs "the latest version of the agent profile for that
  repository and branch". Names dedupe across levels, and "the lowest level configuration takes precedence", so a
  repository agent overrides an organisation agent, which overrides an enterprise agent.
- **Hooks that can deny a tool.** `.github/hooks/*.json` with `preToolUse` can "approve or deny tool executions".
- **Code review reads the head branch.** Review instructions are read "from the head branch (the branch with your
  changes), not the base branch".

## What it models

- **Units.** Instruction files, agent profiles, skills, prompt files, hooks, Spaces. No work-item, decision or approval
  model of its own; the issue and pull request are GitHub's.
- **Ids and statuses.** None of its own.
- **Copilot Spaces.** A space "can include repositories, code, pull requests, issues, free-text content like transcripts
  or notes, images, and file uploads". Org spaces are shared at "admin, editor, viewer" level; personal spaces can be
  public, shared or private; "Viewers can only see sources that they have access to". Sources from GitHub "are
  automatically updated as they change". Whether a space is stored in a repository: not stated. An IDE can read a space
  through the GitHub MCP server.
- **Where the truth lives.** Instruction files in the repository; personal, organisation and Space content in the
  service.

## How an agent uses it

- **Reading first.** The cloud agent uses "any custom instructions that have been configured for the target
  repository". An assigned issue sends "the issue title, description, any comments that currently exist, and any
  additional instructions"; later comments are not seen.
- **Precedence.** On GitHub.com chat: personal, then repository (path-specific, repository-wide, agent instructions),
  then organisation. In most other clients the files are combined "without defining a general precedence order", and a
  doc warns Copilot's choice between conflicting instructions is non-deterministic. `AGENTS.md`: "the nearest ... will
  take precedence".
- **Claiming.** Not stated for parallel cloud sessions; the CLI `/fleet` orchestrator gives each subagent "its own
  context window".
- **Finishing.** The agent opens a pull request and "request[s] a review from you". Actions workflows "will not run
  automatically when Copilot pushes changes"; a person presses "Approve and run workflows". Copilot "only responds to
  comments from people who have write access".
- **Context cost.** Instructions "are sent with every chat message", so they must be "short, self-contained
  statements"; a review file should stay under "about 1,000 lines"; a custom agent prompt is capped at 30,000
  characters; up to 50 MCP servers. Copilot uses configured MCP tools "autonomously and does not ask for approval".

## What it checks, and how

- **Code review.** Reads the instruction files above and `REVIEW.md` (named only in the support table). It cannot be told
  to block a merge until its comments are addressed: that request is listed as unsupported.
- **Tool restrictions.** Review accepts only MCP tools declaring `annotations.readOnlyHint: true`.
- **Repository integrity.** No link, id, traceability or immutability checks.

## Where it overlaps dq-design

| Concern | Copilot | dq-design |
|---|---|---|
| Steering file | `copilot-instructions.md`, `AGENTS.md`, `CLAUDE.md` | `CLAUDE.md`, the skill |
| Scoped rules | `*.instructions.md` with `applyTo` | none; the skill is one document |
| Reusable procedures | prompt files, skills, custom agents | the `dq-design` skill and its references |
| Exclude from a surface | `excludeAgent: code-review` or `cloud-agent` | none |
| Review criteria | instruction files, `REVIEW.md` | `build --strict` findings |
| Approval of agent actions | `preToolUse` hook, PR approval | approval guard against git HEAD (`CX-D3`) |

## What dq-design could learn

1. **Scoped steering by path or subsystem.** `applyTo` globs let a rule load only where it applies. dq-design's skill is
   loaded whole; a way to load the part for one subsystem (`dq-design skill --subsystem CS`) would change the `skill`
   command and its references. New; it fits the "read as little as possible" goal and would need a question.
2. **A version pinned to a commit.** Custom agents are "versioned by Git commit SHAs". A `ready --ai` or `skill` output
   that prints the tree's commit would let a session record which design it worked from. Small; touches `git.py` and the
   `skill` output.
3. **A named list of what a steering file may not do.** The unsupported-requests list (no blocking, no format changes) is
   an honest limit statement. dq-design's skill could list what a session must not do in one place. Already largely in
   "Rules that must never be broken".

## What does not fit, and why

- **Credits, plans and per-surface support tables.** Hosted-product mechanics.
- **Hooks that approve or deny tools.** The harness enforces permissions; dq-design checks the tree afterwards.
- **Spaces as shared context.** A service store, against files in the repository.

## Not verified

- Licence, annual and per-plan inclusions, how two parallel cloud sessions are kept apart, branch naming, the session-log
  page ("Managing agent sessions"), and the "About Copilot cloud agent" page, which no page linked.
- Where a Space is stored, and whether the cloud agent reads one: only "attach ... Space" in the request dialog is
  stated.
- Instruction counts: no limit found. Review findings tracking or suppression: not covered by a page read.
- The `REVIEW.md` file is named in one table and described nowhere.

## Sources

- https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions , `/copilot/reference/custom-instructions-support`,
  `/copilot/how-tos/configure-custom-instructions/add-repository-instructions`, `/copilot/reference/customization-cheat-sheet`
  (2026-12-16)
- https://docs.github.com/en/copilot/concepts/customizations/custom-agents , `/copilot/reference/custom-agents-configuration`,
  `/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/create-custom-agents`,
  `/copilot/concepts/agents/hooks`, `/copilot/concepts/customizations/mcp` (2026-12-16)
- https://docs.github.com/en/copilot/concepts/context/spaces , `/copilot/tutorials/customize-code-review`,
  `/copilot/how-tos/use-copilot-agents/cloud-agent/start-copilot-sessions`, `/copilot/get-started/plans` (first 40k
  characters) (2026-12-16)
