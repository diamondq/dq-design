# MI-R21 What dq-design can learn from GSD

Findings for `XX-Rn`, gathered on 2026-12-07 from the GSD Core repository, its documentation and its release pages
(sources at the end). Nothing here is decided: each idea is only a candidate, and none has become a change. It is an
`MI-` item because GSD's centre is a unit of work with a status, dependencies, an execution record and a stated next
step — the implementation-item side — and most of its ideas that could fit dq-design would change that model and the
working rules around it; its decision record is real but thinner, and its approval is not guarded by anything the
pages read describe.

## What GSD is

GSD Core calls itself "a light-weight meta-prompting, context engineering, and spec-driven development system" for
Claude Code, OpenCode, Codex, Copilot, Cursor and a dozen other agent runtimes. The problem it names is *context rot*:
output quality falls as an agent fills its context window, and early constraints get diluted by later chatter. Its
answer is structural: a thin main session runs a five-step loop per phase (discuss, plan, execute, verify, ship), and
the heavy work — research, planning, code writing, verification — happens in fresh-context subagents, each given only
the files its step needs. The name is blunt; the mechanism is a disciplined file protocol around an agent.

- **Licence, maturity, language.** MIT (`LICENSE`, `package.json`). The repository is `open-gsd/gsd-core`; its
  predecessor, `gsd-build/get-shit-done`, is archived and its README is now a one-line redirect to the new home. The
  active repository has about 12.1k stars, 878 forks, 417 open issues, 79 open pull requests and nearly 7,000 commits
  on its default branch, `next`. The latest release is v1.24.0 (29 November 2026), installed as
  `@opengsd/gsd-core`; the project moves fast and its docs describe features newer than that release. The code is
  JavaScript and TypeScript on Node >= 24 (a compiler, a CLI and an installer); the commands, workflows and agent
  roles themselves are Markdown prompt files. Its declared runtime dependencies are
  `@anthropic-ai/claude-agent-sdk` and `ws`.
- **What adopting it would cost.** An npm install into the agent's own config directory (global or one project), Node
  24, hooks registered in the agent harness, and a `.planning/` directory in the repository. No service, database or
  network call of its own is required; the research step may use search APIs when keys are present. For dq-design the
  cost is the wrong shape: it would add a Node runtime and an agent-orchestration dependency where `TR-D13` allows one
  Python dependency, and it would make the checker run agents, which it deliberately does not do.
- **Units and ids.** A milestone (a version) holds phases; a phase (`NN`, optionally prefixed by a project code) holds
  plans; a plan (`NN-PP`) holds two or three tasks. Beside that hierarchy sit requirements with `REQ-XX` ids,
  implementation decisions with `D-NN` ids in a per-phase `CONTEXT.md`, captured todos, seeds, threads, quick tasks,
  UAT gaps and verification gaps. Ids are positional or sequential, not global: `D-01` in Phase 3 is unrelated to
  `D-01` in Phase 7, and the docs say so explicitly. The only stronger form is a project-code and phase-id convention
  that can be opted into. There is no gap or duplicate check for decision or requirement numbers in the pages read.
- **Statuses.** A decision carries no lifecycle status; it is a locked `D-NN` bullet. A decision may be tagged
  `[informational]`, `[folded]` or `[deferred]`, which only exempts it from the coverage gates. A plan has no running
  status either — it exists, it has a `SUMMARY.md` or it does not — except `status: superseded`, which removes an
  abandoned plan from the count. The moving statuses are project-level: `STATE.md` records the loop position
  (`discussing`, `planning`, `executing`, `verifying`, `paused`, `completed`), verification records
  `passed | gaps_found | human_needed`, and requirements are marked complete as phases execute. Unknowns are not a
  stated item kind: they go into `Claude's Discretion`, `## Open Questions` in research, or an execution checkpoint.
- **Dependencies and blockers.** Plans declare `depends_on` (plan ids) and a pre-computed `wave`; plans in one wave
  are assumed independent and run in parallel, and a plan that depends on another waits. The plan checker rejects
  cycles, references to missing plans, and a wave number inconsistent with the dependencies. Phases have a suggested
  `Depends on` field in the roadmap, which a command can infer from file and data overlap. `STATE.md` also keeps a
  free-text `Blockers/Concerns` list with an add and a resolve command, and `deferred-items.md` logs defects a phase
  chose not to fix. There are no typed links (`blocks`, `waits-for`) and no gate objects.
- **Approval and immutability.** The discuss step captures implementation decisions before planning; downstream agents
  treat `CONTEXT.md` as a "sealed source of truth" and the docs say it is "never edited by hand during normal
  operation". The new-project flow requires the user to approve the roadmap. Execution stops at `checkpoint:decision`,
  `checkpoint:human-verify` and `checkpoint:human-action` tasks. Beyond that, approval is a convention and a
  checkpoint, not a record: there is no approved tag, no date, no supersede chain, no environment-variable bypass and
  no git-based guard against editing a locked decision. A decision can be quietly rewritten in place, and the pages
  read describe nothing that would notice.
- **Where the truth lives.** `.planning/` in the repository, as Markdown and JSON: `PROJECT.md`, `ROADMAP.md`,
  `REQUIREMENTS.md`, `STATE.md`, `config.json`, `research/`, and one directory per phase holding `CONTEXT.md`,
  `RESEARCH.md`, `PLAN.md`, `SUMMARY.md`, `VERIFICATION.md` and `UAT.md`. Planning files are committed by default
  (`planning.commit_docs`), so they are read and reviewed in diffs; a project can choose to keep them local. State also
  survives in git worktrees and per-session handoff files.
- **How an agent uses it.** To find work, the agent runs `/gsd-next` (or `progress --next`), which reads `STATE.md`,
  `ROADMAP.md` and the phase directories and infers the next command from which artifact is missing — no CONTEXT means
  discuss, no PLAN means plan, no SUMMARY means execute. The statusline shows the same position in one line. There is
  no ready-work query with filters and no claim: the orchestrator spawns one executor per plan, writes `STATE.md`
  behind an exclusive lockfile so parallel executors cannot lose each other's writes, and keeps independent lines of
  work in separate *workstreams* (a `.planning/workstreams/<name>/` subtree). Two sessions can each hold a handoff;
  resume claims a role handoff by atomic rename, so one session cannot consume another's. No page read describes a
  claim on a phase or plan, so two independent sessions planning the same phase are not visibly prevented. While
  working, the executor writes a `SUMMARY.md` per plan and records gaps in `WINDOWS.md`; it finishes with an atomic
  commit per task and a `STATE.md` update. The context cost
  is one command that returns a compact JSON payload, then the specific plan and a few project files — the design
  point is that the main session stays lean. A `DECISIONS-INDEX.md` gives a bounded rolling summary of prior-phase
  decisions instead of re-reading several `CONTEXT.md` files, and a reference tells agents to read only frontmatter at
  200k while allowing full bodies on 1M models.
- **What it checks, and how.** Link integrity for prose references, and an id-uniqueness or gap check for decisions and
  requirements, are absent from the pages read. What exists is a set of workflow gates and validators:
  `verify plan-structure` parses plan frontmatter and required task tags; the plan-checker agent reviews plans against
  twelve dimensions; a blocking requirements gate refuses to plan a phase whose `REQ-XX` ids are not in some plan; a
  blocking decision gate refuses to plan while a `D-NN` is addressed by no plan, with a matching non-blocking check
  after execution that looks for the decision in summaries, changed files and commit subjects; Nyquist validation maps
  requirements to tests. `/gsd-health` checks required files, orphaned plans without summaries, phase numbering and
  roadmap sync, and can repair some of it; `state validate` and `state sync` compare and rebuild `STATE.md` from disk.
  The broken-windows ledger collects stubs, TODOs, skipped tests, unrun verifies and unmet truths across phases, and an
  opt-in ship gate blocks while any entry is open; entries can be `waived` only with a recorded reason. Enforcement is
  therefore mostly an agent-run workflow gate plus a CLI validator, with hooks for unrelated guards (secrets, reads,
  context) and no CI step over `.planning/` described.

## Where it overlaps dq-design

| Concern | GSD | dq-design |
|---|---|---|
| Unit of work | milestone → phase → plan → task; also requirements, quick tasks, todos, seeds | implementation item (`XX-In`); also decisions, questions, research, changes |
| Why the work exists | roadmap goal, `REQ-XX` ids, locked `D-NN` decisions | the design: decisions, questions, changes (`MI-D6`) |
| Ids | positional `NN`, `NN-PP`; `REQ-XX`; phase-scoped `D-NN` | subsystem prefix + sequential number, never reused (`MI-D2`) |
| Statuses | loop position in `STATE.md`; plan only `superseded`; decision none | one tag per decision, question and research; item status in `Summary:` (`MI-D3`, `MI-D4`) |
| Blockers | plan `depends_on` and `wave`; free-text `STATE.md` blockers | `Depends on items` and a hand-kept `Blocked By` (`MI-D4`) |
| Ready work | `/gsd-next` and `progress` infer the next step from missing files | a `grep` over `Summary:` lines (documented in CLAUDE.md) |
| Approval and superseding | roadmap approval, execution checkpoints; decisions sealed by convention | approved tags and the approval guard (`CX-D3`); superseded decisions kept (`MI-D3`) |
| Traceability | decision → plan (blocking), decision → shipped artifact (non-blocking), requirement → test | test names and code comments name the decision (`CS-D8`) |
| Context per session | fresh subagent per plan, compact init JSON, byte budgets, decisions index | Reading list and Seams; `history/` for old items (`MI-D1`) |
| Gaps | one `WINDOWS.md` ledger, waive reason, ship gate | `Known gaps` per item (`MI-D5`) |
| Storage | `.planning/` Markdown and JSON, committed by default | Markdown in the repository, reviewed in diffs (`MI-D1`) |
| Overview | statusline, `/gsd-progress`, `planning inspect` | `STATUS.md`, the HTML overview, JSON (`OV-D1`) |
| Repairs | `/gsd-health --repair`, `state sync` | `check` reports; nothing is fixed for you (`TC-D2`) |

The difference that matters most: GSD automates *the journey from a decision to shipped code* — discussion, planning,
parallel execution, verification — and keeps the records that let that journey survive context resets. dq-design
records the design and the work that follows, then checks the records. GSD's records are working memory for agents;
dq-design's are the reviewed contract. That is why the overlap is the item side, and why GSD's most transferable
ideas are about what agents read and what must be covered, not about how work is executed.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A context budget on the files agents must read, enforced by a finding and a ratchet.** GSD is unusually explicit
   that reading cost is a quality problem: workflow files have byte ceilings enforced by a test, `STATE.md` has a
   100-line target with a diagnostic when it is three times over, and a reference tells agents to read frontmatter
   only unless the model has a 1M window. The ratchet is tighten-only — a ceiling may only fall. dq-design's
   `implementation.md` grows forever and every agent that follows the Reading list pays for finished items. A
   `check` finding for a subsystem file over a configurable size (a setting, `MC-D1`), with the baseline's
   only-shrinks rule as the ratchet (`CR-D1`), would fit the existing model exactly: it needs no new truth, only a
   count of what is already parsed. It is a candidate for a new finding kind (`CX-D1`) and a new decision; `TR-D5`
   says such a check arrives off by default.
2. **One open-gaps page, generated from `Known gaps`.** GSD rolls stubs, TODO markers, skipped tests and unmet truths
   into a single `WINDOWS.md` with three states — open, waived with a reason, fixed — and shows the open count in
   progress and at ship. dq-design already has the data, and the discipline: every gap ends in `[tracked: XX-In]` or
   `[accepted: reason]` (`MI-D5`). What is missing is the cross-project view. A generated "Open gaps" page next to the
   deferred pages (`OV-D1`, `OV-D15`), grouped by subsystem and showing accepted reasons, would answer "what is this
   project knowingly carrying?" without a second file to keep in step. Do not copy `WINDOWS.md` itself: a ledger file
   would duplicate what the items already say, and dq-design's rule is one truth in the reviewed files.
3. **A decision-coverage gate at the start of work, not only a finding.** GSD blocks the end of planning until every
   trackable `D-NN` appears in some plan, then re-checks after execution in a non-blocking pass; the asymmetry is
   deliberate, because at verify time the work is done. dq-design's Coverage table already records decision → item →
   test (`MI-D5`) and `coverage-missing` reports a live decision with no row, but an agent can still start and finish
   the item it invented. The candidate is to make that finding govern readiness: an item is not ready while a live
   decision in its subsystem has no coverage row at all — not even `none` — and the overview shows the count. The fit is
   good because the data and the finding already exist; the change is in what counts as ready (`MI-D4`) and would
   need a new decision. It also suggests the reverse direction GSD does not have: an item that `Covers:` a decision
   should not be `done` while that decision is still `proposed` — which dq-design already checks as
   `done-covers-proposed`.
4. **Keep the discussion, not only the decision.** GSD's discuss step writes two files: `CONTEXT.md` with the locked
   `D-NN` decisions, and `DISCUSSION-LOG.md` with the areas discussed, the options presented, what was chosen, what
   was deferred and what was left to Claude's discretion. dq-design's decision bullet records the settled text and
   its date; the alternatives that lost, and the reason, survive only if someone writes them into the sentence. This
   fits a change file (`MI-D6`, `MI-D15`) better than a decision: an `Options considered:` block in a change, or a
   short `Considered:` tail on a decision, would make a later "why not X?" answerable without reopening the decision.
   It is a candidate only; it adds text to files agents read, which idea 1 argues against, so it should be limited to
   decisions where a one-way door was chosen.
5. **A per-subsystem "next" line in the overview.** GSD's `/gsd-next` is not a query with filters; it infers the next
   step from which artifact is missing and shows it in the statusline, and `STATE.md` carries `next_action` and
   `next_phases`. dq-design's equivalent is the `grep` in CLAUDE.md, which each project copies and which does not say
   *why* an item is next. Since the model already knows statuses, blockers and approved decisions, the overview could
   carry one line per subsystem: the next ready item, the next blocked item and what blocks it, and the open questions
   waiting on the user. That is a rendering of `OV-D1`, not a new command, and it would make the HTML page useful at
   the start of a session as well as at review time. It overlaps the `ready` command proposed from Beads (`MI-R1`);
   the difference here is that GSD's contribution is the *inference and the one-line status*, not a new query surface.
6. **Say when verification cannot decide, instead of letting it pass.** GSD's verifier returns
   `passed | gaps_found | human_needed`, and a non-inferable truth it cannot evidence is reported
   `unverified — held-out test recommended` rather than a silent pass; it also generates fix plans from gaps. dq-design
   already refuses a `done` item with empty Evidence (`MI-D4`, and `evidence-missing-path` for a named file), which is
   the same instinct at a smaller scale. A candidate is a third Evidence state for "checked by a person, not by a
   test" — the Manual page is the natural place (`CX-D4`) — so an item that only a human can verify does not look
   like one a test proved. Lower fit: dq-design's Evidence is prose, and inventing a status word for it would change
   the fixed field names (`MI-D5`).

## What does not fit

- **Fresh-context subagents, waves, model profiles and multi-runtime installs.** GSD's central mechanism is an
  orchestrator spawning agents. dq-design does not run agents at all; it reads and checks files. Adopting any of this
  would add a Node runtime, an agent SDK and network calls, against `TR-D13` and `CX-D7`.
- **`STATE.md` as a second status file.** A living position file updated after every action duplicates the item
  `Summary:` lines and the approved tags, and two answers to "where are we?" will drift. The existing `build` already
  derives the position, and `TC-D2` keeps `check` read-only.
- **Phase-scoped decision ids.** `D-01` in one phase and `D-01` in another are different decisions by design. dq-design
  ids are permanent, global to their subsystem and checked for gaps and duplicates (`MI-D2`); adopting phase scoping
  would lose the property that a citation still means one thing years later.
- **A separate requirements document with `REQ-XX` ids.** `REQUIREMENTS.md` is a second numbered list beside the
  decisions, and the two are kept in step by coverage gates. dq-design's decisions and changes are already the
  requirements; a third list would need its own approval and traceability rules (`MI-D6`).
- **"Absent = enabled" defaults.** GSD turns a feature on when its config key is missing. dq-design's new checks are
  off by default and arrive in a minor release (`TR-D5`), and a project with no config runs on documented defaults
  (`MC-D2`); silently changing what fails a build is the opposite of the ratchet's promise.
- **Interactive approval and `--auto`.** GSD's approvals are checkpoints in a live session, and its autonomous mode
  can decide reversible questions itself. dq-design's approval is a written, dated tag guarded against edits
  (`CX-D3`), and an agent must never set the bypass. A checkpoint that exists only in a session leaves no reviewed
  record.
- **Renumbering and milestone archives.** GSD's phase remove renumbers later phases and milestone close archives
  phase directories. dq-design never renumbers or reuses an id (`MI-D2`), and finished work stays in place or moves to
  `history/` (`MI-D1`); a second archive layer would only add places to look.
- **A web dashboard, statusline, MCP server and capability registry.** These are how GSD reaches many runtimes and
  teams. dq-design has no runtime to integrate with, no network (`CX-D7`), and its overview is a static page (`OV-D1`).

## Not verified

- **Which repository is canonical.** `gsd-build/get-shit-done` is archived and its README now says "GSD Has Moved" to
  `open-gsd/gsd-core`; that is the repository read here, because its description matches C18's. Other projects carry
  the same name: `gsd-build/gsd-2`, a `Kilo-Org/get-shit-done` mirror, and several forks (`LoganDark/get-shit-done`,
  `anwarchk/get-shit-done-ai`) whose docs appear in search results. They were not treated as authoritative, and this
  file does not describe `gsd-2`.
- **Which version the docs describe.** The latest release is v1.24.0 (29 November 2026) and `package.json` says
  1.24.0, but the docs on the `next` branch describe features labelled v1.40 through v1.43. The reading therefore
  mixes a released tool with unreleased documentation; some mechanisms may not exist in the release a user would
  install. The release page's own v1.24.0 notes are consistent with the docs read, which is why they were used.
- **Enforcement that may exist only in code.** The statement that decisions are sealed and that no approval guard
  exists comes from the documentation, not from reading the hook and workflow source. A commit hook, an installer
  hook or a workflow step not described in the pages read could compare a `CONTEXT.md` with git. Likewise, whether a
  duplicate `D-NN` within one phase, a missing `canonical_refs` path, or a `REQ-XX` cited nowhere is caught by
  `gsd-health` was not established; the health page this reading looked for (`docs/reference/health-rules.md`) does
  not exist, so the health claims rest on the feature summary.
- **Where the pages disagree.** `docs/FEATURES.md` describes the plan checker as eight dimensions, while
  `docs/reference/plan-md.md` lists twelve (adding scope reduction, tier compliance, cross-plan contracts, CLAUDE.md
  compliance, research resolution and pattern compliance). The fuller twelve were used. The docs also disagree on the
  number of commands and skills (72 and 86 appear), which does not affect any finding here.
- **The discussion record's status.** `/gsd-discuss-phase` documents `DISCUSSION-LOG.md` as produced, but whether it
  is mandatory or can be skipped in `--auto` mode was not established. The decision ids are documented as phase-scoped;
  whether the gates' soft phrase matching really catches a paraphrase was not tested.

## Sources

- https://github.com/open-gsd/gsd-core — README, repository metadata, issues and pull requests, 2026-12-07
- https://github.com/open-gsd/gsd-core/releases — v1.24.0 release notes, 2026-12-07
- https://github.com/gsd-build/get-shit-done — archived repository, "GSD Has Moved" README, 2026-12-07
- `package.json`, `docs/ARCHITECTURE.md`, `docs/COMMANDS.md`, `docs/CONFIGURATION.md`, `docs/FEATURES.md`
- `docs/reference/planning-artifacts.md`, `docs/reference/state-md.md`, `docs/reference/context-md.md`,
  `docs/reference/plan-md.md`, `docs/reference/check-decision-coverage-plan.md`,
  `docs/reference/check-gate-modules.md`
- `docs/explanation/the-phase-loop.md`, `docs/explanation/decision-coverage-gates.md`
- `docs/how-to/work-in-parallel-with-workstreams.md`
- `README.md` (repository landing page) and the release page's `v1.22.0`–`v1.24.0` notes
