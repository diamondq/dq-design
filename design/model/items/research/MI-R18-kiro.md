# MI-R18 What dq-design can learn from Kiro

Findings for `XX-Rn`, gathered on 2026-12-07 from Kiro's published documentation and site (sources at the end). Kiro is
proprietary and closed source, so this reads its docs, not its code. Nothing here is decided: each idea is only a
candidate, and none has become a change. It is an `MI-` item because the overlap is implementation items, their
blockers and the plan an agent works through; the design-decision, approval and traceability overlaps are smaller.

## What Kiro is

Kiro is AWS's agentic development environment: an IDE (a VS Code-derived desktop app), a CLI, a web app, a mobile app
and "Crew" for long-running agents, all built on one agent harness. Its pitch is spec-driven development: an idea is
turned into `requirements.md` (or `bugfix.md`), then `design.md`, then `tasks.md`, one Markdown document per step in
`.kiro/specs/<name>/`, with a human review between steps and an agent that executes the tasks.

- **Licence.** Proprietary. The licence page states ©2026 Amazon.com, Inc., with the IDE and CLI licensed as "AWS
  Content" under the AWS Customer Agreement or another AWS agreement and the AWS IP License. No source is published.
  The `kirodotdev` GitHub organisation hosts sample and tooling repositories (Kiro Crew releases, a reviewer GitHub
  Action), not the product.
- **Maturity.** A shipping commercial product, not a 1.0 library: IDE 1.6.42 and CLI 3.8.2 were released on
  2026-12-04 and 2026-12-03, the changelog has entries most days, and the specs page is dated 2026-11-15. Several
  features are labelled public preview (the Kiro reviewer, Amazon Ergo). The earliest spec write-up read is from
  2025-07-17, so the workflow is about eighteen months old. Open-issue counts were not read.
- **Written in.** Not published. The licence page says the IDE is built on Chromium and the CLI's frontend on Bun; the
  docs also mention VS Code extension compatibility and Open VSX, which fits a VS Code fork. Nothing in the pages read
  says what the agent or the spec tooling is implemented in.
- **What adopting it would cost dq-design.** Nothing embeddable: Kiro is an application plus a paid account and a
  model service, so taking any part of it means network calls, a subscription and a `.kiro/` directory. That is
  outside the one-runtime-dependency rule (`TR-D13`) and the checker's no-network rule (`CX-D7`). What is worth
  taking is the shape of the documents and the workflow, not the stack.

## What it models

- **Spec.** A folder per feature, `.kiro/specs/<kebab-name>/`, holding `requirements.md`, `design.md` and `tasks.md`;
  a bugfix spec puts `bugfix.md` in place of `requirements.md`. The folder name is the only id, and it is not
  referenced from anywhere else. The docs recommend many small specs rather than one for the whole codebase, and
  suggest sharing them across repositories with git submodules or package references.
- **Requirements.** Numbered "Requirement 1" sections, each with a user story and acceptance criteria numbered `1.1`,
  `1.2`, in EARS form (`WHEN ... THE SYSTEM SHALL ...`). A bugfix adds "Unchanged Behavior" criteria (`THE SYSTEM SHALL
  CONTINUE TO ...`). A requirement has no status, id outside its number, owner or approval marker.
- **Design.** A per-feature technical document: architecture, data flow, interfaces, data models, error handling and
  testing strategy, with sequence diagrams. It is not a decision record: there is no rationale log, no status, no
  supersession, no approval and no link to the requirements it answers.
- **Tasks.** `tasks.md` opens with `# Implementation Plan` and is a checklist: `- [ ] 1. <title>` with indented step
  bullets and a closing `_Requirements: 1.1, 1.2_` line, then `- [ ] 2. ...`, sub-tasks numbered `1.1`, and so on. A
  task is done when its box is ticked; the UI shows "In Progress" and "Done" as it runs. Tasks are generated with
  "optional vs required" marking, and "Run all" skips the optional ones.
- **Dependencies and blockers.** No stored dependency field is documented. Kiro "analyzes your task list, figures out
  which tasks depend on each other", groups independent tasks into waves and runs each wave concurrently; the Crew Task
  Runner page says tasks "can declare dependencies" but does not show the syntax. There is no blocked status: a task
  waits by being later in the list.
- **Approval.** A review gate between phases: requirements are reviewed and confirmed before design is generated, and
  design before tasks. Quick Spec removes the gates and asks clarifying questions up front instead. A Task Runner step
  can carry `force_approval: true`, which pauses even an autonomous run until a person presses Approve. None of this is
  recorded in the files: after the gate, a document is simply editable, and nothing says it was approved.
- **Immutability.** Absent. Any spec file can be edited at any time, "Sync Files" regenerates tasks to match changed
  requirements, and completed tasks can be re-marked by the model.
- **Where the truth lives.** The spec files are Markdown in the repository, meant to be version-controlled with the
  code. Steering rules live in `.kiro/steering/` (workspace or `~/.kiro/`), hooks in `.kiro/hooks/`, and memory in
  `~/.kiro/memories/` per user and per machine, off by default and optionally synced to the account (AWS KMS, US and
  EU regions). So the plan is in git; the agent's learned context is not.

## How an agent uses it

- **Finding work.** `/spec` lists specs and switches to spec mode; `/spec view <name> tasks` opens the plan; the
  `#spec:<name>` context provider pulls all three files into the chat, and `#spec:<name> implement task 2.3` is the
  documented way to hand a task over. "Run all Tasks" builds the wave graph; `/spec run <name>` does the same from the
  CLI. The Crew Task Runner accepts any Markdown spec, decomposes it, runs one step per fresh session, tests, reviews
  the diff, commits, and retries up to three times before re-planning.
- **Claiming.** Absent. There is no assignee, claim or lease on a spec or a task, so two sessions can run the same task;
  Task Runner limits itself to three concurrent runs and gives each its own worktree and `kirocrew/task/` branch, and
  Web and Mobile sessions open a pull request, but that is collision management by branch, not by claim.
- **Recording what it found.** "Sync Files" compares the codebase with the plan and marks tasks already done, and the
  inline review gates let the user comment on exact passages. The agent records findings in chat and, in Crew, in
  memory and a `TASK_PROGRESS.md` next to the spec; nothing in the spec files is appended by the agent except task
  ticks.
- **Finishing.** Ticking the box, or a per-step `git add -A && git commit` in Task Runner, with an independent reviewer
  session reading `git diff HEAD~1` and reverting the commit if it fails. `force_approval` steps wait for a person.
- **Cost in context per session.** A slash command and one or three file reads (the `#spec` provider adds all three);
  no MCP schema is needed. Always-included steering files and recalled memories add to the baseline of every session.

## What it checks, and how

| Check | Kiro |
|---|---|
| Link integrity | none: a task's `_Requirements:_` line, or a `#spec` reference, is not validated by anything; a missing requirement is noticed only by the model |
| Id uniqueness and gaps | none: requirement and task numbers are positional and regenerated, and a spec is identified by its folder name |
| Traceability from code and tests | partial and model-mediated: tasks cite requirements, and property-based tests are generated from requirements and keep a link back to requirement and task; nothing scans source or test names for a requirement id |
| Immutability of accepted decisions | absent, because there are no decision records; specs are freely edited and regenerated |
| Enforcement | the phase review gates (a UI step), an optional "Analyze Requirements" pass (a model, minutes per run), optional Pre/Post Task Execution and PreToolUse hooks, property-based tests the agent runs, and the reviewer on diffs with `REVIEW_RULES.yaml`; a headless CLI exists for CI, but no spec validator is documented |

"Analyze Requirements" is the nearest thing to a check: it reasons across the whole requirement set for contradictions,
ambiguities, conflicting constraints, unstated assumptions and missing edge cases, then streams clarifying questions
with suggested fixes, and rewrites `requirements.md` as each is answered. It is a language-model pass, not a
deterministic rule, and it applies only to feature specs.

## Where it overlaps dq-design

| Concern | Kiro | dq-design |
|---|---|---|
| Unit of work | a numbered task in `tasks.md`, with a checkbox | implementation item (`XX-In`) (`MI-D2`, `MI-D4`) |
| Why the work exists | `requirements.md` acceptance criteria and `design.md`, per feature | decisions, questions and changes (`MI-D6`), project-wide |
| Ids | spec folder name; requirement `1.1`; task `2.3`, positional | subsystem prefix + sequential number, never reused (`MI-D2`) |
| Statuses | unchecked, in progress, done; no blocked or dropped | todo, blocked, in progress, done, dropped (`MI-D4`) |
| Blockers | inferred from the task list; waves computed at run time | `Blocked By` kept by hand (`MI-D4`) |
| Ready and parallel work | dependency graph, concurrent waves, "Run all" | a `grep` over `Summary:` lines; ranked blockers (`OV-D13`) |
| Approval gates | a review between phases; `force_approval` on a step | approved status tags and the approval guard (`CX-D3`) |
| Immutability | none | an approved decision may not change in place (`CX-D3`) |
| Design-to-code trace | `_Requirements: 1.1` on a task; property tests derived from requirements | code and tests cite decision ids (`CS-D8`) |
| Storage | Markdown in the repository; memory and settings outside it | Markdown in the repository (`MI-D1`) |
| Checks and reports | no validator; model analyses and a diff reviewer | finding kinds, `check --strict`, a baseline (`CX-D1`, `CX-D2`) |
| Overview | spec list and task progress in the app | `STATUS.md`, HTML and JSON (`OV-D1`) |
| Old work | none: finished specs stay as they are | `history/` folders, registered but not counted (`MI-D1`) |

The difference that matters most: Kiro plans *one feature at a time*, from a requirements document, and the plan dies
with the feature. dq-design keeps one tree for the whole project, where decisions outlive the work that follows them
and later work has to cite them. Kiro has no decision, no approval record, no immutability and no validator, so most of
`CX` and `CS` has no counterpart; the overlap is the item-and-blocker half, and Kiro's trace line and wave scheduler are
further along there.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A reverse trace: what each item implements.** Kiro closes every task with `_Requirements: 1.1, 1.2_`, so the
   question "which work answers this requirement?" is answered from the item, not by searching a table. dq-design has
   only the forward direction in the Coverage table (`MI-D5`), so a decision's items are found by reading a table that
   is maintained by hand, and nothing reports a decision no item implements. A `Covers:` field next to `Summary:` on
   the item, and a finding when an approved decision has no item that names it, would make the direction explicit. It
   changes the implementation file's fixed fields (`MI-D5`), and would need a new finding kind (`CX-D1`, `CX-D2`) and
   probably a `*(proposed)*` decision. A candidate, not a decision.
2. **Ready work as waves, not just a list.** Kiro turns the dependency graph into waves and runs each wave concurrently.
   dq-design agents list ready items with a `grep`; a `dq-design ready` that printed the same list as levels (items
   whose blockers are all done, then those unblocked by them) would let several sessions take a wave without two
   people picking the same item first. It is a pure read over what `build` already parses, so it fits the plain-text
   model, and it extends the `ready` candidate already recorded from Beads (`MI-R1`) rather than replacing it. The
   mechanism is a command (`TC-D59`) and the HTML blocker rankings (`OV-D13`).
3. **An analysis pass that asks questions.** Before design, Kiro can run a deep analysis that produces clarifying
   questions, one at a time, each naming the requirements involved and suggesting fixes; the user answers in place.
   dq-design has mechanical cross-file checks and a question vocabulary, but no pass that says "this part of the design
   is ambiguous or contradictory, ask". The model-driven part does not fit (`CX-D7`, and `TR-D13` keeps the dependency
   list short), but the *shape* does: a check group that reports places where two decisions, or a decision and a
   question, answer the same thing differently, and points at the question to add (`CX-D1`, `CX-D2`, and the status
   words of `MI-D3`). Candidate only; it needs its own question.
4. **"Shall continue to" for a superseded decision.** A bugfix spec records unchanged behaviour as explicitly as the
   fix, and the tests are generated to hold both. dq-design's supersession rule (`CX-D3`) is structural: the old
   decision stays, the new one replaces it, and nothing asks the new one what it must preserve. Requiring a superseding
   decision to name the behaviour it keeps (a sentence, plus a finding when it names none) would catch a silently
   narrowed decision. The mechanism is a new finding kind (`CX-D1`), and the wording would belong in
   `docs/conventions.md`; a candidate, and one that needs care so it does not turn into a box-ticking sentence.
5. **Hooks at item boundaries, generated by `init`.** Kiro runs Pre/Post Task Execution hooks, and its Task Runner
   reviews the actual `git diff` rather than the agent's report, reverting when the diff fails. In dq-design an agent
   runs `check --strict` when it remembers to, usually at the end; a hook snippet written by `init` (`TC-D3`) that
   runs `check --strict` when an item is marked done, or at commit, would make that automatic. It adds no runtime to
   the checker, only text that `init` writes, and the Beads research already proposes the same generated-instructions
   idea (`MI-R1`); the specific addition here is the item boundary rather than the session start.
6. **A gate you can turn off per change, and see that you did.** Kiro offers Quick Spec, which skips the phase gates
   for a well-understood feature, and records the choice only in the documents it produced. dq-design's approval guard
   has one global switch (`[checks] approval_guard = false`) and one bypass variable for the person committing
   (`CX-D3`), not a per-change choice. A `gate: none` scope or field on a change file (`MI-D15`, `MI-D9`), visible in
   the overview, would let routine work skip a ceremony that risky work keeps. Weak fit: it weakens the one rule dq-design
   cares most about, so it is recorded for a future decision, not recommended.

## What does not fit

- **A per-feature plan with no project-wide tree.** Kiro's spec is the unit of truth and dies with the feature;
  dq-design's point is one tree in which decisions outlive their items and changes link across subsystems (`MI-D1`,
  `MI-D6`). A spec per feature would duplicate that and lose the cross-feature checks.
- **Positional numbers for requirements and tasks.** `1.1` and `2.3` are regenerated when the plan changes; dq-design
  ids are permanent and are cited from code and tests (`MI-D2`, `CS-D8`). Sub-numbering decision clauses would gain
  nothing that a stable id does not already give, and would churn citations.
- **Model-generated design, tasks and tests.** Kiro writes the plan and property-based tests with a model, which is
  the opposite of dq-design's rule that the design is written and approved by a person and that `check` makes no
  network call (`CX-D7`).
- **Memory outside the repository.** `~/.kiro/memories` is per user, default off, and optionally synced to an AWS
  service. dq-design's design is in git and identical for everyone; a learned, per-user layer would make two sessions
  see different rules.
- **Steering inclusion modes** (`always`, `fileMatch`, `manual`, `auto`). Useful in an agent harness that loads rules
  into a context window on every turn; dq-design has no such loader, and its reading list already scopes what an
  implementer reads (`MI-D5`).
- **The editor, the review UI and the phase picker.** They belong to an IDE. dq-design is a checker and a set of
  renderings (`OV-D1`); nothing in its model needs a UI gate, and an approval that is not written down is not one.
- **Requirement-first versus design-first workflows.** Both are orders in which a model may generate the same three
  documents. dq-design lets a change start from a decision, a question or a research topic and does not prescribe an
  order; fixing one would be a rule with no check behind it.

## Not verified

- The exact `tasks.md` grammar. The shape above comes from Kiro's own first-project and spec pages, a dev.to post by
  the Kiro organisation, and the task examples, but no page gives a formal schema. The marker for an optional task is
  not shown on any page read (the docs only say optional tasks exist and can be marked), and the syntax for a declared
  dependency in a spec is likewise not shown.
- Whether anything validates a spec at all. No page documents a spec linter, a spec schema, or a CI check for spec
  documents; the reading used "none" where the pages are silent, which may understate a feature that exists but is not
  documented.
- The licence terms in full: the page states AWS Content and the agreements, but the AWS IP License itself was not
  read, and nothing establishes whether the `.kiro/` file formats are covered by any promise.
- The implementation language and internal architecture; open-issue counts and the age of the project beyond the
  earliest page read.
- Whether memory is ever written into a repository, and whether a cloud session's spec files are committed to the
  branch or only kept in the sandbox; the docs say specs are version-controlled and opened as pull requests, but the
  pages read do not spell out the commit.
- The pages disagree in one place: the specs page says tasks are updated "as in-progress or completed", while the
  best-practices page describes tasks as only complete or not; the reading used the checkbox as the state and the
  in-progress label as a UI state.

## Sources

- https://kiro.dev/docs/specs/ (also `/docs/specs.md`), read 2026-12-07
- https://kiro.dev/docs/specs/feature-specs/ and `/docs/specs/feature-specs/requirements-first/`
- https://kiro.dev/docs/specs/quick-spec/, `/docs/specs/bugfix-specs/`, `/docs/specs/analyze-requirements/`
- https://kiro.dev/docs/specs/correctness/, `/docs/specs/plan/`, `/docs/specs/best-practices/`
- https://kiro.dev/docs/steering/, `/docs/hooks/`, `/docs/hooks/types/`, `/docs/memory/`
- https://kiro.dev/docs/reference/slash-commands/, `/docs/cli/headless/`
- https://kiro.dev/docs/crew/features/task-runner/, `/docs/getting-started/first-project/`
- https://kiro.dev/license/, https://kiro.dev/changelog/ (IDE 1.6.42, CLI 3.8.2)
- https://dev.to/kirodotdev/digital-blueprinting-with-kiros-spec-driven-development-2fde (2025-07-17; the `tasks.md`
  example)
