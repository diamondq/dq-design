# MI-R43 What dq-design can learn from Cognition Devin

Findings for `MI-R43`, gathered on 2026-12-16 from the Devin documentation (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because Devin's useful surface is how a ticket becomes a unit of agent work and how its plan is
approved, which is what implementation items and `ready` do.

## What it is

Devin is Cognition's commercial autonomous software engineer. A session runs in its own isolated virtual machine on
Cognition's compute and normally ends in a pull request. The docs say Devin "can orchestrate managed sessions in
parallel, analyze past work, create skills, and keep your organization's knowledge base current".

- **Price (self-serve billing page).** Free; Pro "$20/month"; Max "$200/month"; Teams "$80/month". Usage is metered in
  ACUs. The page defers to a pricing page that was not read. The Jira integration needs an Enterprise plan.
- **Licence and maturity.** No licence page was read. Devin 2.0 was announced as "Generally available today starting at
  $20" (release notes, 2025-04-03). DeepWiki, the repository wiki, is "free for open-source repos".
- **Adoption cost for dq-design.** A service. dq-design would only be read by Devin (through `AGENTS.md` or a skill),
  never depend on it.

## What is unique about it

- **The session is the unit, and it is cloud-hosted.** Each Devin session runs "in its own isolated VM", and a parent
  session can delegate pieces to managed child sessions. None of the file-based tools reviewed so far gives an agent a
  whole machine per ticket.
- **Confidence-gated plan approval.** After it writes a plan, Devin reports a confidence colour: "When Devin doesn't
  have 🟢 confidence (i.e., 🟡 or 🔴), it will now wait for user approval before proceeding with its plan. If it's 🟢,
  it proceeds automatically" (release notes, 2025-05-15). Approval is asked for only when the agent is unsure, not at
  every plan.
- **It manages its own knowledge.** Devin writes and updates repository notes (DeepWiki, "Repo Knowledge") and proposes
  skill changes as pull requests after a test run. That is the nearest commercial analogue to "record what the agent
  found", but the store is the service, not the repository.
- **Ticket triggers fire only on a transition.** Linear and Jira automations fire "only when a ticket transitions from
  not matching to matching", so a ticket that keeps matching does not start a second session.

## What it models

- **Units.** A session (the unit of work), a plan inside it, a pull request. Skills (`SKILL.md`, replacing Playbooks,
  which new accounts no longer get from 2026-10-24) and Knowledge notes (deprecated, migrating to Skills) hold reusable
  steering.
- **Ids.** Session ids exist; no ticket-like id scheme of its own. The ticket keeps the Linear or Jira id.
- **Statuses and dependencies.** Session states are not described on the pages read. No blocker or dependency model.
- **Approval and immutability.** Approval is a runtime wait on a plan, not a recorded state on a document. No
  immutability of an approved record.
- **Where the truth lives.** The service. Files in the repository are inputs (`AGENTS.md`, skills under
  `.agents/skills/`, `.devin/wiki.json`), not the record of the work.

## How an agent uses it

- **Finding work.** Work arrives from a person or a trigger: assign Devin to a Linear ticket, add a `@skills:<name>`
  label, or @mention it; in Jira, assign the Rovo agent or a service user, or use a `devin` label. Each trigger "starts a
  regular Devin session".
- **Reading first.** It looks for `AGENTS.md` before coding and takes "up to 16 KiB (16,384 bytes) from the beginning
  of each AGENTS.md file". Knowledge auto-pulls `.rules`, `.mdc`, `.cursorrules`, `.windsurf`, `CLAUDE.md` and
  `AGENTS.md`, but "won't automatically pull in more general file types like `.md`".
- **Claiming.** A session is started per ticket event; collision between two sessions on one ticket is avoided by the
  transition-only trigger, not by a claim. No claim mechanism was described.
- **Recording and finishing.** Devin posts activity and a synced plan to Linear, and "When Devin creates a pull request,
  the PR URL is automatically added to the agent session"; in Jira the URL is added "as a remote link on the work item
  and posted as a comment".
- **Context cost.** The Devin MCP server (`https://mcp.devin.ai/mcp`) has about 20 tools in groups (wiki, sessions,
  playbook, knowledge, schedule, integrations, automation, org). No token figure is given.

## What it checks, and how

- **Its own output.** After a pull request it can enter a testing mode: it writes a test plan, runs it after CI is
  green, and records a video. Lint and test commands come from a skill, so the project decides what is checked.
- **Repository integrity.** No link integrity, id uniqueness, traceability or approved-record immutability checks.
  Devin Review was linked but not read.

## Where it overlaps dq-design

| Concern | Devin | dq-design |
|---|---|---|
| Unit of work | session started from a ticket | implementation item |
| Ready work | a person or trigger starts it | `ready` (`P-C19`) |
| Steering file read first | `AGENTS.md` (16 KiB), skills | `CLAUDE.md`, the `dq-design` skill |
| Plan before work | plan with confidence gate | change, `Intention` (`P-C20`) |
| Approval | runtime wait on a plan | `*(approved DATE)*` by the user (`CX-D3`) |
| Record of what was found | wiki and notes in the service | research findings files in git |
| Finish | pull request, URL posted to the ticket | `Summary:` status change |

## What dq-design could learn

1. **A size ceiling on the steering file.** Devin reads only the first 16 KiB of `AGENTS.md`; Copilot suggests about
   1,000 lines (`MI-R47`), Augment 24,576 characters for user guidelines (`MI-R45`). A finding that warns when a
   steering file (or the output of `dq-design skill`) passes a configured size would change `config.py` and a new
   finding kind; new, and it needs a question on what the limit should be.
2. **Approval only when the agent is unsure.** A confidence field on a proposed decision (the agent says how sure it is)
   could let `ready` show which proposals are routine. It would change the `*(proposed)*` tag and the `show` output;
   covered by `CX-D3`, which leaves approval to the user, so this is a presentation idea, not an approval change.
3. **A transition-only trigger.** "Fires only when a ticket moves from not matching to matching" is the shape a
   claim-by-git-ref (`P-C80`) could copy: start only on the edge, not on every state that matches.

## What does not fit, and why

- **Cloud VM per session and ACU billing.** A hosted product's mechanics.
- **Knowledge held in the service.** The opposite of keeping the record in the repository (`TR-D13` and the decisions
  that keep the tree in git).
- **A confidence gate as approval.** dq-design's approval is a decision by the user, recorded in the file (`CX-D3`).

## Not verified

- Licence, the pricing page, session states, how two sessions on one ticket are kept apart, and any branch scheme.
- A "wait for my approval" 30-second timeout appeared in a model summary of the release notes and was not confirmed on
  a page.
- The Knowledge, Skills, Automations, Devin Review, Devin CLI, API reference and Environment pages were linked but not
  read. The Devin MCP page gives no token cost.

## Sources

- https://docs.devin.ai/work-with-devin/advanced-capabilities.md , `/product-guides/creating-playbooks.md`,
  `/release-notes/2025.md` (2026-12-16)
- https://docs.devin.ai/integrations/linear.md , `/integrations/jira.md` (2026-12-16)
- https://docs.devin.ai/onboard-devin/agents-md.md , `/onboard-devin/knowledge-onboarding.md` (2026-12-16)
- https://docs.devin.ai/work-with-devin/devin-mcp.md , `/work-with-devin/testing-and-recordings.md`,
  `/work-with-devin/ask-devin.md`, `/get-started/first-run.md` (2026-12-16)
- https://docs.devin.ai/admin/billing/self-serve.md (2026-12-16)
