# MI-R20 What dq-design can learn from Zenflow

Findings for this item, gathered on 2026-12-07 from Zenflow's product pages, its documentation at `docs.zencoder.ai`
and the Zencoder GitHub organisation (sources at the end). Nothing here is decided: each idea is only a candidate, and
none has become a change.

The item is `MI-`: the part of Zenflow that would change dq-design is its task lifecycle — the states a task moves
through, the steps it is broken into, and the gate between finished work and accepted work — which sits where dq-design
keeps implementation items and their statuses (`MI-D4`), not where it keeps decisions or the checks.

## What Zenflow is

Zenflow is a commercial desktop application by Zencoder (For Good AI Inc.) that orchestrates AI coding agents. Its own
summary: "an orchestration platform for AI-first engineering that replaces ad-hoc prompting with Spec-Driven
Development workflows". A person describes a task, picks a workflow, and one or more agents — Zencoder's, or Claude
Code, Codex or Gemini through an "agent preset" — do the work in an isolated git worktree, with a verification script
run after every turn and a human review before the branch is merged. "Zenflow Work", the same application's other mode,
does the same for non-code tasks in a plain folder.

- **Maturity and licence.** Proprietary and closed source: the application is a download, the site is "© 2026 For Good
  AI Inc. All rights reserved", and the Zencoder GitHub organisation has twenty repositories, none of them the
  application. It is actively developed — the changelog runs to August 2026 and its April 2026 entry announces
  Zenflow 2.0. What it is written in is not documented.
- **Cost to adopt.** An account, a seat and credits (Free is bring-your-own-key only; Pro is $45 a month for 30,000
  credits, and premium models cost a multiple), a desktop app on the developer's machine, and network calls to
  Zencoder unless the project brings its own keys. A repository gains a `.zenflow/` folder with `settings.json` and
  optional `workflows/*.md`. Nothing in the model needs the service, but the model is not separable from the app.
- **Units.** Organization → Repositories → Tasks → Subtasks/Chats. A task has a mode (Code or Work), a workflow, a
  branch and a worktree at `.zenflow/worktrees/{task_id}`, a state, ordered steps in a To-do panel, and artifacts the
  workflow writes: `workflow.md`, `plan.md`, and `spec.md`, `requirements.md`, `investigation.md` or `solution.md`
  depending on the workflow.
- **Ids.** A task has an opaque id, used in its worktree path and its branch name (`test-task-c95a`). Requirements,
  steps and artifacts have no ids: they are headings and checkboxes in Markdown (`### [ ] Step: Name`).
- **Statuses.** A task is To Do, In Progress, In Review, Done or Cancelled. A step is a checkbox. Nothing else carries
  a status: a spec is not draft or approved, and a requirement is not open or settled.
- **Dependencies and blockers.** Absent between tasks. Inside a task the steps run in order, and `plan.md` is an
  "ordered, dependent" list in prose; nothing computes a ready set or refuses a cycle.
- **Approval.** A gate in the workflow, not a state in a file. "Spec First" and "Requirements First" make the agent
  write the spec, stop and wait for approval before code; "Stop after completion" on a step and switching off
  "Auto-start" create the same pause; In Review is the state before a human merges. The approval leaves no mark in the
  artifact, carries no date, and nothing guards the spec from being edited afterwards.
- **Storage.** `.zenflow/settings.json` (setup, verification and dev-server scripts, files to copy into each worktree,
  always-included rule files) and `.zenflow/workflows/*.md` are in the repository and meant to be committed. The
  workflow artifacts are written into the task's worktree, at the path `{@artifacts_path}` resolves to; the task list,
  states, chats and checkpoints live in the application.
- **Agents.** A person creates the task, from the app, from an imported GitHub, Jira or Linear issue, or from an
  automation on a schedule or a webhook. The app hands each step to an agent preset in the worktree, with `@` file
  references, images, a terminal and a built-in browser. Subagents are MCP tool calls with their own context, model and
  tools; a step can "start new chat" to keep the context small. A built-in MCP server (February 2026) lets an agent
  create and manage tasks and projects from outside, so an agent can file work as well as do it. There is no ready
  query and no claim: two tasks cannot collide because each has its own worktree, and two people on one task each work
  in their own copy. What a session costs in context is the task's own spec and plan, the always-included rule files,
  the skills whose description matches, and whatever the agent searches.
- **Checks.** The repository declares a verification script in `.zenflow/settings.json`; the app runs it after every
  agent turn and shows pass or fail. A review step runs a second agent, on a different model, over the diff against the
  spec, with an optional rubric that scores delivery and engineering 0–3 and calls a patch merge-ready at 2 or better.
  There is no validator for the documents: nothing checks that a requirement is referred to, that an id is unique, or
  that a plan step is finished, and no check stops a spec being edited after approval. Enforcement is the application
  and the human review gate, not a git hook or a CI step — though a project can put anything it likes in its
  verification script.

## Where it overlaps dq-design

| Concern | Zenflow | dq-design |
|---|---|---|
| Unit of work | task (Code or Work), made of ordered steps | implementation item (`XX-In`); also changes (`MI-D6`) |
| Process | a named workflow per task: Auto, Fix a Bug, Spec First, Requirements First, Multi-model, Custom | one process for every item, in `CLAUDE.md` and `docs/conventions.md` |
| Documents a task produces | `requirements.md`, `spec.md`, `plan.md`, `investigation.md`, `solution.md` in the task's worktree | decisions, questions, research, items and changes in the repository (`MI-D2`) |
| Ids | task id in a branch and worktree path; none for requirements or steps | subsystem prefix + sequential number, never reused (`MI-D2`) |
| Statuses | task state To Do → In Progress → In Review → Done/Cancelled; step checkboxes | one status tag per decision, question and research topic (`MI-D3`); `Summary:` status on items (`MI-D4`) |
| Dependencies and blockers | none between tasks; steps run in order | `Depends on items` and a hand-kept `Blocked By` (`MI-D4`) |
| Questions raised during the work | the agent pauses and asks in chat; no record afterwards | a question id with a status, cited by the item (`MI-D2`, `MI-D3`) |
| Human approval | spec approval before code, review checkpoints, In Review, the merge; none of it recorded in the artifact | approved tag with a date, guarded against `HEAD` (`CX-D3`) |
| What verifies the work | the repository's verification script (exit code) after every turn, plus an AI reviewer against the spec | test names and source comments cite decision ids (`CS-D8`) |
| Checks | verification script and review rubric; no document validator | `check` with finding kinds and groups (`CX-D1`, `CX-D2`) |
| Enforcement level | the application runs it; a human merges | `--strict` against the baseline (`CR-D1`) |
| Storage | `.zenflow/` in the repository, artifacts in the worktree, state in the app | Markdown in `design/`, reviewed in diffs (`MI-D1`) |
| Parallel work | one worktree and branch per task; no claiming needed | branches; `Blocked By` kept by hand; no owner or claim |
| Recurring work | automations on a schedule, a webhook, a PR event or a tracker update open tasks | none; a change is written or imported by hand (`MI-Q1`, `MI-Q2`, deferred) |
| Agent context | always-included rule files, skills, subagents, a fresh chat per step | `CLAUDE.md`, the Reading list and Seams, the design tree read on demand (`TC-D3`) |
| Overview | kanban board of tasks and states, dashboards | `STATUS.md`, the HTML page, JSON (`OV-D1`) |
| Old work | archive a task: it stays referable and its worktree is freed | `history/` folders and superseded tags (`MI-D1`) |

The difference that matters most: Zenflow coordinates *execution* — who does which step, in which checkout, with which
model, and whether a script passed. dq-design records *design and the work that follows from it*, so the decisions,
their approval and the code that cites them have no counterpart in Zenflow at all. Where they do meet is the shape of a
unit of work and its states, and there Zenflow separates "finished" from "accepted" and dq-design does not.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **An `in review` state for implementation items.** An item is `in progress` while an agent works and `done` once the
   code, tests and evidence are in the same commit; the working rules end with "propose a commit message and stop",
   which is a state with no word. Zenflow keeps In Review between In Progress and Done, and only Done follows a merge.
   Mechanism: one more status word in `MI-D4`, with what the `header-status` agreement and the checks keyed on `done`
   (`item-evidence`, `done-covers-proposed`, `done-open-question`, `coverage-tests`) require of the new state, and the
   overview counts (`OV-D1`). It needs a decision that supersedes `MI-D4`, and a question first: is Evidence required
   at `in review` or only at `done`? Small, and it names the state the workflow already creates.

2. **Record the reviewer, not only the tests.** Zenflow runs a second agent on a different model against the spec and
   keeps `review.md` in the task. dq-design trusts a `Coverage` row and the test names (`CS-D8`) and never asks whether
   the code does what the decision says. An item could name who reviewed the change against its `Covers:` and where the
   review is written, and `check` could require a `done` item to have one and verify that the note exists the way an
   Evidence path is verified (`CS-D5`); the review itself stays outside `check`, which is deterministic and offline
   (`CX-D7`). Mechanism: a field or an Evidence bullet (`MI-D5`), a finding kind (`CX-D1`) and a switch (`CX-D2`).
   Needs a question: a field or a bullet, every item or only those covering an approved decision, and whether a person
   counts as a reviewer.

3. **Install the gate; do not describe it.** Zenflow's verification command lives in a committed settings file and the
   application runs it after every turn, so the agent cannot forget. dq-design's `check --strict` is remembered from
   `CLAUDE.md`; the pre-commit framework route was dropped (`TR-D19`), and `init` writes only a config and a tree
   (`TC-D3`). `init` could write the hook, or a marked block in the agent instructions that runs the check, and `check`
   could report a block whose stamp is older than the release the way `status-stale` reports the overview. Mechanism:
   `TC-D29` and `TC-D3`, plus one finding kind if staleness is checked (`CX-D1`, `TR-D5`). Zenflow's "Always Included
   Rules" — a short list of the files every task's agent is given — is the same block's content.

4. **A committed template for a recurring procedure.** Zenflow lets a team commit `.zenflow/workflows/<name>.md`: a
   Markdown file of `### [ ] Step:` headings with instructions and an optional agent per step, which appears in the
   picker. dq-design's repeated procedures — a survey pass like C18's nine questions, a release, adopting the tool —
   are prose in `CLAUDE.md` and the change files. A committed template that expands into the ids it asks for would
   start a survey or a release the same way each time. Mechanism: a new folder or a template kind, `MI-D6`/`MI-D15` for
   the change shape, and `TC-D3` for what `init` writes. Low fit: dq-design has few repeated procedures, and a template
   language is a second grammar to keep (`MI-D5`).

5. **Read the tracker intake with `MI-Q1` and `MI-Q2` in hand.** Zenflow opens tasks from Jira, Linear and GitHub
   issues, and from a schedule or a webhook, and its documented "bug triage creates fix tasks" automation is the
   workflow dq-design has deferred as `MI-Q1` and `MI-Q2`. The lesson is that intake is a *trigger* over a tracker,
   separate from the record, and that an import is never a two-way merge. Mechanism: those two questions, and `CX-D7`
   (the checker stays offline; an importer would be a separate step, not a check). Not for now.

## What does not fit

- **A service and an account as the place the work happens.** dq-design is an offline checker over files (`CX-D7`)
  with one dependency (`TR-D13`); Zenflow is a desktop app with seats, credits and network calls. The model cannot be
  taken without the product.
- **A design that lives only in the task.** Zenflow's `requirements.md`, `spec.md` and `plan.md` belong to one task and
  are archived with its worktree. dq-design's decisions outlive the work and are what the work cites (`MI-D1`); a
  per-task spec would be a second design beside `design.md`.
- **Branches and worktrees as the answer to two sessions.** Zenflow avoids claims by giving every task its own
  checkout. dq-design's design is one tree on the branch and the merge is the reconciliation point; a claim or lease
  is the closer idea, and dq-design has neither.
- **Steps as checkboxes inside a plan.** A dq-design item is one unit with `Deliverables` and `Done when`; a second
  level of checkboxes would duplicate items and the Coverage table (`MI-D4`, `MI-D5`).
- **A workflow picker per item.** Choosing "Auto" for some items and "Requirements First" for others would make the
  rules depend on the task. dq-design has one process on purpose, and a change that needs more or less ceremony says
  so by what it spawns (`MI-D6`).
- **An LLM reviewer inside `check`.** The reviewer is non-deterministic and needs a model; `check` must give the same
  answer twice on the same tree (`CX-D7`). It can be a recorded step beside the checks, not a finding kind.
- **A changed-file check against a task's diff.** Zenflow ties a task to a branch, so its reviewer sees exactly that
  diff. dq-design has no notion of which commits belong to an item, and a changed-file finding would need one; it
  would also fire on lockfiles, formatting and generated files. Recorded so it is not raised again.
- **Cron, webhook and event automations.** They need a background service; dq-design's commands are fixed (`TC-D59`)
  and it runs when a person or an agent runs it.
- **Blast mode and competing attempts.** Running several agents on the same task and picking the best is throughput
  work; in a design tree it would collide on ids and leave the reader with competing texts.
- **Credits and telemetry.** dq-design makes no network calls; it should stay that way.

## Not verified

- The licence in detail and what the desktop application embeds. Only the site's copyright line, the existence of a
  separate "Terms – Zenflow" page (not read) and the absence of an application repository were checked.
- What Zenflow is written in, and its exact version. The changelog's newest entry is August 2026 and April 2026
  announces Zenflow 2.0; one page image carries "Zenflow Code 4.0", but no page states a current release number.
- Whether `requirements.md`, `spec.md` and `plan.md` are committed to the task branch or kept only in the worktree. The
  custom-workflow page says `{@artifacts_path}` resolves to `.zenflow/worktrees/{task_id}`, and the task page calls
  them artifacts in the worktree; neither says they are committed.
- Whether the approval of a spec is recorded anywhere — a checkbox, a task state, a field — or only exists as the
  app's pause. No page describes a stored approval, and no spec is described as "approved".
- What "spec validation", named among the verifier's jobs in Requirements First, actually checks.
- Whether a failed verification is fed back to the agent or only shown to the person: the concepts page says failures
  are "fed back to the agent for self-correction", the repository-configuration page says passing them to the agent is
  planned and "currently, you review errors and provide guidance". This file follows the repository-configuration page.
- The built-in MCP server's tools and permissions, known only from one changelog line (February 2026).
- Whether "Subagents" run inside Zenflow tasks or only in the IDE agents and ZenCLI; the page describes ZenCLI and IDE
  features, and Zenflow lists presets per step separately.
- C18 calls Zenflow a "spec-driven development tool named alongside OpenSpec, Spec Kit, Kiro and BMAD Method". It is a
  commercial orchestration application whose spec-driven workflow is one of six; this file describes the application,
  since the SDD part alone is a workflow definition, not a tool.

## Sources

- https://zencoder.ai/zenflow — Zenflow Code product page, features, FAQ, "Zenflow 4.0" page images
- https://zencoder.ai/lp/zenflow-vs-cursor — positioning against Cursor; the FAQ's definition of the product
- https://docs.zencoder.ai/zenflow/overview.md — what Zenflow Code is and the SDD flow
- https://docs.zencoder.ai/zenflow/task-types.md — the six Code workflows and when to use each
- https://docs.zencoder.ai/zenflow/workflows/spec-first.md and `.../requirements-first.md` — spec approval, artifacts,
  review checkpoints
- https://docs.zencoder.ai/zenflow/workflows/custom.md — `.zenflow/workflows/*.md`, step headings, per-step agents
- https://docs.zencoder.ai/zenflow/projects-and-tasks.md — `.zenflow/settings.json`, verification script, task states,
  task artifacts, worktrees
- https://docs.zencoder.ai/zenflow/tracking-changes.md — checkpoints, rollback, cherry-pick, verification results
- https://docs.zencoder.ai/zenflow/multi-agent-orchestration.md and `.../orchestration/review-rubric.md` — per-step
  models, cross-model review, the 0–3 rubric
- https://docs.zencoder.ai/zenflow/subagents.md — subagents as MCP calls with isolated context
- https://docs.zencoder.ai/zenflow/scheduled-automation.md — workspace and in-task automations, triggers
- https://docs.zencoder.ai/get-started/zenflow-concepts.md — repositories, tasks, workflows, worktrees, agents
- https://docs.zencoder.ai/user-guides/guides/spec-driven-development.md — the four stages and three artifacts
- https://docs.zencoder.ai/zenflow-changelog/home.md — April 2026 (Zenflow 2.0), February 2026 (built-in MCP server),
  March 2026 (agents ask questions mid-task), August 2026 (latest)
- https://docs.zencoder.ai/faq/pricing.md — plans, credits, BYOK
- https://github.com/zencoderai — twenty public repositories, none the Zenflow application
