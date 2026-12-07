# MI-R17 What dq-design can learn from GitHub Spec Kit

Findings for `XX-Rn`, gathered on 2026-12-07 from the Spec Kit repository and its documentation site (sources at the
end). Nothing here is decided: each idea is only a candidate, and none has become a change. The item belongs to `MI`
(items and changes) because what Spec Kit does differently is a pipeline of work artifacts — a specification, a plan
and a task list with gates between them — which in dq-design is the change (`MI-D6`), the design decisions and the
implementation items; its approval machinery is instruction rather than a guard, so `CX` is the weaker match.

## What GitHub Spec Kit is

Spec Kit (command `specify`) is GitHub's open-source toolkit for "spec-driven development": it gives a coding agent a
fixed sequence of prompts whose outputs are Markdown artifacts, so that a written specification, not a chat prompt, is
what the code is measured against. Its thesis is stated bluntly in `spec-driven.md`: "specifications don't serve code —
code serves specifications"; the current site softens it to "structured processes that keep intent and evidence ahead of
implementation".

- **Licence and language.** MIT, "Copyright GitHub, Inc.". Python 3.11+, installed with `uv tool install specify-cli`;
  the project's own helper scripts ship in three languages (bash, PowerShell, Python) chosen at `init` with
  `--script`.
- **Maturity.** At v1.4.8, released 2026-12-04; repository created 2025-08-21, last pushed 2026-12-07, about 154k stars
  and 277 open issues. The site claims 320+ contributors. It grows fast: the documentation read describes version 1.x
  with extensions, presets, workflows and bundles, which the earlier three-command description in `spec-driven.md` does
  not mention.
- **Processes.** Spec-driven development is in core; bug fixing and idea assessment are bundled, opt-in extensions. The
  three are "independent entry points, not mandatory phases".
- **The loop.** A constitution once (`/speckit.constitution`), then per feature: `specify` → `clarify` → `plan` →
  `checklist` → `tasks` → `analyze` → `implement` → `converge`. The artifact per phase is a Markdown file in a feature
  directory: `spec.md`, `plan.md` (with `research.md`, `data-model.md`, `contracts/`, `quickstart.md` beside it),
  `tasks.md`, and `checklists/`. The docs say the commands "are designed to run in order, but only `/speckit.specify`
  is strictly required before `/speckit.plan`"; clarify, checklist and analyze are optional quality gates.
- **Ids.** A feature is a directory `specs/NNN-slug`, prefixed with the next three-digit number found by scanning
  existing directories (a timestamp mode exists). Inside it, ids are per artifact: user stories `US1` with acceptance
  scenarios `US1/AC2`, requirements `FR-001`, success criteria `SC-001`, tasks `T001`. `converge` may never reuse or
  renumber an existing `T` id, but the numbers restart in every feature, so `T001` exists in each one; there is no
  project-wide id and no notion of a gap.
- **Statuses.** A spec carries `**Status**: Draft`. Tasks are `- [ ]` and become `- [X]` when `/speckit.implement` runs
  them. Checklist items are `- [ ]` or `- [x]`. There is no accepted, approved, rejected or deferred state for a
  specification or a task, and no status word carrying a reason.
- **Dependencies.** The `tasks-template.md` orders phases — Setup, Foundational ("BLOCKS all user stories"), one phase
  per user story in priority order (P1 first, marked MVP), Polish — marks tasks `[P]` when they touch different files,
  and has a hand-written "Dependencies & Execution Order" section. Nothing is machine-readable: no blocker field, no
  cycle check, no readiness query.
- **Approval and immutability.** Absent as a mechanism. The constitution has a `Version | Ratified | Last Amended`
  header and a Governance section whose example requires "documentation, approval by project maintainers" for an
  amendment, all in prose. `/speckit.analyze` treats a conflict with the constitution as CRITICAL and says that if "a
  principle itself needs to change, that must occur in a separate, explicit constitution update". Checklists are
  reviewer-owned: `/speckit.implement` counts unchecked boxes and asks before proceeding, but "must not change checklist
  markers". No tool verifies any of it.
- **Where the truth lives.** Files in the repository: `.specify/` (templates, scripts, `memory/constitution.md`,
  per-agent command files, `init-options.json`, the gitignored `feature.json` pointer) and `specs/`. The retention of
  `specs/` is a choice the tool deliberately leaves open: four models are named (flow-back, flow-forward, living spec,
  constitution-only), and Spec Kit's own repository illustrates the last one — it tracks `.specify/memory/constitution.md`
  and gitignores `specs/`.
- **How an agent uses it.** The phases are agent skills, not CLI subcommands: the agent runs `/speckit.specify` (or
  `/speckit-*`, `$speckit-*`, `/skill:speckit-*`, depending on the agent) and the command file in `.specify/` tells it
  what to read, write and ask. The CLI itself only initialises and manages components: `specify init`, `check`,
  `version`, `mcp`, and the integration/extension/preset/workflow/bundle management commands. 43 integration options
  (41 coding agents plus `generic` and `none`) are shipped; switching agent changes the command files, not the process.
  There is no claim step, no assignee and no per-task command: work is picked by reading `tasks.md`, and the "current
  feature" is a mutable pointer in `.specify/feature.json`, with `SPECIFY_FEATURE_NO_PERSIST` offered because concurrent
  agents otherwise overwrite each other's pointer.
- **Context cost.** The command files themselves are long, and are read per command rather than per session. Inside
  them the rules push the other way: "progressive disclosure", "load only the minimal necessary context", a
  50-finding cap on analysis output, and stable ids so a rerun is comparable. An experimental stdio MCP server exposes
  only read-only version and artifact-inventory tools.
- **What it checks, and how.** `specify check` checks whether the agent CLIs are installed, not the artifacts. The
  helper scripts do deterministic work — `check-prerequisites` verifies that `spec.md`, `tasks.md` and the rest exist
  before a phase runs, and `create-new-feature` picks the next feature number. Everything else is a prompt:
  `/speckit.analyze` is read-only and semantic, reporting duplications, ambiguities, underspecification, constitution
  conflicts and coverage gaps (a requirement with no task, a task with no requirement) with severity CRITICAL, HIGH,
  MEDIUM or LOW; `/speckit.converge` re-assesses the code against the artifacts and is append-only, its one possible
  write being a new Convergence section in `tasks.md`, with gap types `missing`, `partial`, `contradicts` and
  `unrequested`. So link integrity, id uniqueness and gaps, traceability from code and tests by id, and immutability of
  accepted text are all absent; a community extension such as Quality Gates, DocGuard or Architecture Guard adds policy
  checks at the agent, git or CI boundary, and none of them is core.

## Where it overlaps dq-design

| Concern | GitHub Spec Kit | dq-design |
|---|---|---|
| Intake of an idea | a prompt becomes `spec.md`, with an optional assessment pass before it | a change (`MI-D6`) that names what it spawned |
| Unit of work | a feature directory: spec, plan and task list | an implementation item (`XX-In`), plus the design it cites |
| Ids | per feature: `NNN`, `FR-###`, `SC-###`, `T###`, `US1` | subsystem prefix + kind letter + number, project-wide (`MI-D2`) |
| Status of work | `[ ]`/`[X]` checkbox, spec `**Status**: Draft` | one-line `Summary:` with status and blockers (`MI-D4`) |
| Dependencies | phase order, `[P]` markers, a prose section | `Depends on items` and `Blocked By` (`MI-D4`) |
| Human approval | reviewer-owned checklist `[x]`; a prose amendment process | approved tags and the approval guard (`CX-D3`) |
| Consistency checking | `/speckit.analyze`: an agent, read-only, semantic | `check --strict`: deterministic, measured against a baseline |
| Code and design | `/speckit.converge` judges behaviour against the artifacts | test names and comments cite decisions (`CS-D8`) |
| Storage | `.specify/` and `specs/` in the repository, retention left open | Markdown tree reviewed in diffs (`MI-D1`) |
| Old work | four named retention models, nothing enforced | `history/`, registered and not counted (`MI-D1`) |
| Agent instructions | per-agent command files written by `init` | `CLAUDE.md` rules, `init` (`TC-D3`) |
| Overview | absent | `STATUS.md`, HTML, JSON (`OV-D1`) |

The difference that matters most: Spec Kit carries *one feature at a time* from an idea to code, and forgets it
afterwards if the team chooses; dq-design carries the *whole design* and every decision in it, and checks the tree for
consistency. Spec Kit's analysis is a capable agent reading three files; dq-design's is a program any agent can rerun
with the same answer. Neither has the other's half.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **State the retention model.** Spec Kit names four models for what survives delivery (flow-back, flow-forward, living
   spec, constitution-only), gives each its risk — "silent divergence" for flow-back, "duplicate or fragmented context"
   for flow-forward — and says the choice is "a team convention, not a CLI setting". dq-design is flow-back in effect:
   `implementation.md` and `design.md` are edited in place, superseded documents go to `history/` (`MI-D1`), and a
   retired item keeps a status instead of being deleted (`MI-D2`). It never says so, nor when a `done` item leaves
   `implementation.md`, which is why "move finished items to history" keeps being raised (the final idea in
   `research/MI-R1-beads.md`). Mechanism: a section in `docs/conventions.md` and the `history/` folder; a decision (new)
   naming dq-design's model and what may be discarded.
2. **A gate a person signs, separate from work done.** The sharpest rule in Spec Kit is that `[x]` on a checklist means
   a reviewer judged the *requirements* complete, "not that implementation is complete", that implementation may read
   the markers but never set them, and that it must stop and ask when any box is unchecked. dq-design has no artefact a
   person signs; its gates are ids in `Blocked By` and in question statuses, which an agent can satisfy by editing an
   id. A signed gate on a change before it is `accepted`, or on an item before `in progress`, would record who looked
   and when. Mechanism: a new finding kind and a field or status word on the change or item (`MI-D4`, `MI-D6`); a
   decision and probably a question (new), because a fourth field on the Summary line is a real cost.
3. **Ask fewer, better questions.** Spec Kit caps ambiguity markers at three per spec and clarification questions at
   five per pass, and says to prioritise "scope > security/privacy > user experience > technical details" while making
   informed guesses for everything else. dq-design's rule is the opposite in spirit — add a question, block the item
   and stop — which is right when the design is wrong but invites a scatter of small questions. A cap and an ordering
   for the questions an implementer raises would keep them few and consequential. Mechanism: "Working rules for an
   implementer" in `docs/conventions.md`; no decision covers that wording — new.
4. **Coverage as a number in the overview.** `/speckit.analyze` reports a coverage percentage and the count of tasks
   with no requirement and requirements with no task. dq-design's Coverage table already finds both mechanically
   (`coverage-missing`, `coverage-mismatch`) but the overview does not summarise it; a per-subsystem count of live
   decisions not yet implemented would make the "what is left" question answerable without reading the table.
   Mechanism: the overview page (`OV-D1`); a decision (new) that extends it.
5. **"Completion claims are not evidence."** `/speckit.converge` re-checks every task "regardless of checkbox state",
   because a ticked box is a claim. dq-design trusts the `done` status and checks only what is cheap — the evidence
   paths exist (`evidence-missing-path`), the named test exists (`coverage-tests`). Writing the doctrine into the
   working rules, so that an agent reaching a `done` item re-reads its Evidence before building on it, costs nothing
   and matches the spirit of `CS-D8`. Mechanism: "Working rules for an implementer" in `docs/conventions.md`; new, as
   wording only.
6. **An evidence step before a change is accepted.** The assessment extension runs intake → research → define → shape →
   decide and ends in `go`, `needs-clarification` or `kill`, with the handoff summary passed to the specification. In
   dq-design a change goes from `open` to `accepted` (`MI-D6`, `MI-D9`) on the strength of its text alone. A line in
   `Outcome:` or in the change's free text saying what evidence decided it would make `rejected` as useful a record as
   `done`. Mechanism: the change file's free text (`MI-D6`); a conventions line (new). Low fit: changes in dq-design
   are often the user's own decisions, and do not need an assessment.

## What does not fit

- **One constitution amended wholesale.** Version, ratification date, a last-amended date and an amendment process in
  prose are a coarser version of what dq-design already has: each decision approved with a date, superseded rather than
  edited, and guarded against the working tree (`CX-D3`). Moving to a single document would lose per-decision history
  and the guard. The nine articles are GitHub's opinions about libraries, CLIs and tests, which dq-design should not
  impose on the projects that use it.
- **The feature directory as the unit, with `specs/` discardable.** A feature is short-lived by design, and Spec Kit's
  own repository deletes its trail. dq-design's design is the long-lived artifact (`MI-D1`); fragmenting it into
  per-feature directories would make a decision's history a search across `specs/`.
- **Templates and prompts as the enforcement mechanism.** "Template-driven quality" constrains a model by structure,
  which is real, but dq-design's promise is a deterministic `check`. Moving a rule into a command file would make it
  unverified; the templates are worth reading, not adopting.
- **Presets, extensions, bundles and catalogs.** A package manager, a network install and a trust decision about
  community code. dq-design allows one runtime dependency (`TR-D13`) and makes no network calls (`CX-D7`); its
  configuration is a file (`MC`).
- **The checkbox as a work item's status.** `[ ]`/`[X]` cannot say `blocked`, `dropped` or why, and a grep for
  readiness is weaker than the `Summary:` line (`MI-D4`). Checklist boxes for *review* are a different thing (idea 2).
- **Warning about code that no requirement asked for.** `/speckit.converge` reports `unrequested` code. dq-design does
  not require every file to cite a decision and would produce noise if it did; the reverse check — a cited id that
  does not exist — is the one worth having (`CS-D8`).
- **A current-feature pointer.** `.specify/feature.json` is machine-local, rewritten on every switch, and comes with an
  environment variable whose only purpose is to stop concurrent agents clobbering it. dq-design avoids the problem by
  having no pointer, and should not acquire one.
- **Severity CRITICAL/HIGH/MEDIUM/LOW.** Four grades for a finding would sit above the problem/finding/notice split and
  the ratchet, which already draw the only line that changes behaviour: what may be baselined and what may not.

## Not verified

- The command reference was read, not the CLI source, so "no deterministic artefact validator" is inferred from the
  documented command set (init, check, version, mcp, and component management) and from `analyze` and `converge`
  describing themselves as prompts. A hidden subcommand is possible.
- The `spec.md` `**Status**: Draft` line was seen in the template and no page promotes it; the clarify, checklist and
  plan command files were not read in full, so a later status word cannot be ruled out.
- The nine constitution articles and the "Phase -1 gates" belong to `spec-driven.md`; the current
  `constitution-template.md` is generic placeholders and the plan template has a "Constitution Check" section, not
  Phase -1. The current templates and reference were used where they disagree.
- `spec-driven.md` puts specs in `specs/[branch-name]/`; the current docs make the directory `NNN-slug` and independent
  of the branch name. The current reading was used.
- The brief's "specify -> plan -> tasks -> implement" is now longer (constitution, clarify, checklist, analyze,
  converge), and the gates other than "specify before plan" are described as optional; "each phase is a Markdown file"
  holds for the phase artifacts, while the phase *commands* are also Markdown prompt files.
- The brief's "more than 30 AI agents" is now 43 integration options, 41 of them coding agents.
- Star, fork, issue and contributor counts are as returned by the GitHub API on 2026-12-07 and move daily.
- Whether the retention models were ever the default in an earlier release; the page read presents all four as
  undefaulted.

## Sources

All read on 2026-12-07.

- https://github.com/github/spec-kit (README, `LICENSE`, repository metadata and releases through the GitHub API)
- `spec-driven.md` (the methodology, the nine articles, the three-command description)
- https://github.github.io/spec-kit/ (landing page: processes, integrations, extensions, presets)
- https://github.github.io/spec-kit/overview/core.html (the `specify` CLI: init, check, version, mcp, environment
  variables)
- https://github.github.io/spec-kit/reference/agentic-sdd.html (the command overview and each phase's purpose)
- https://github.github.io/spec-kit/how-to/evolving-specs.html and `how-to/persisting-specs.html` (revision and the four
  retention models)
- `templates/commands/`: `specify.md`, `analyze.md`, `implement.md`, `converge.md`
- `templates/spec-template.md`, `templates/plan-template.md`, `templates/tasks-template.md`,
  `templates/constitution-template.md`
