# MI-R19 What dq-design can learn from BMAD Method

Findings for `XX-Rn`, gathered on 2026-12-07 from the BMAD Method repository (README, `CHANGELOG.md`, `LICENSE`,
module layout), its v7 documentation site, and two shipped templates (`template-decision-record.md`,
`guidance-method.md`); the full list is under Sources. Nothing here is decided: each idea is only a candidate, and none
has become a change. The item belongs to `MI` (items and ids) because the ticket tree — work units, statuses,
dependencies and the "what's next" list — is the part its agents operate on every session, and the planning documents
are inputs it slices into those units.

## What BMAD Method is

BMAD Method (v7.2.1, released 2026-12-06) calls itself "the agile way" to do AI-driven development: skills and
role-named agents that carry an idea through Clarify, Plan, Build and verify, and Learn and adjust, keeping the
result in Markdown tickets. It is MIT-licensed ("Copyright (c) 2025 BMad Code, LLC"), with a trademark notice that
separates the code from the BMad name. The repository had 56.3k stars, 16 open issues and 4 open pull requests on the
date of reading, and releases frequently on `main`. It is written as Markdown skill prompts with TOML
configuration and Python helper scripts run through `uv`, plus a Node.js installer; there is no server and no
database. Adopting it would mean an `npx`/`uv` install and a per-project `_bmad/` tree in every repository, which is
the kind of build-step dependency `TR-D13` exists to refuse.

- **Items.** Four altitudes of *ticket* — program (optional), initiative, epic, story — where a story can also be a
  `spike` (research) or a `bug`. Each container is one Markdown file that is "the single source of truth at its level";
  stories are leaf files under their epic's `tickets/` folder, and a `backlog/` folder holds tickets with no epic.
- **Ids.** A permanent integer per folder, cited from outside as `<epic>.<entry>` (`2.1`); `next_id` in `tickets.toml`
  tracks the next unused number and ids are never reused. Requirements carry their own ids inside a ticket: `CAP-N`
  capabilities, `E0X-REQ-xx` / `REQ-NN` requirements, `INV-N` invariants, `OKR-N` key results.
- **Statuses.** planned (bare entry), draft and ready-for-dev (as Build plans), in-progress, blocked, in-review, built,
  done, dropped. `built` is "the final status any build writes"; only a person, or an orchestrator the user explicitly
  directs, sets `done`. Estimation is removed; a `risk` of low/medium/high is carried instead.
- **Dependencies.** `after` names a real prerequisite — a sibling id, `<epic>.<entry>` in another epic, or a whole
  epic — with a `needs` sentence. An `unknown` field is "an unresolved question that blocks the entry until answered
  and removed". Readiness is computed from these, not hand-written.
- **Ready work.** `tickets.py next` groups every open ticket into `ready_to_refine`, `ready_to_start`, `in_progress`
  and `blocked`; a story whose Refined Story file is missing or says `refined: false` is only ready to refine. A story
  at `built` already satisfies a downstream `after`.
- **Agents.** Skills are invoked in the coding tool's chat (`/bmad-build 2.3`, `/bmad-agent-po`); the `bmad` skill is
  the front door that says what to run next. `bmad-project-context` writes one verified block of repository rules
  between `<!-- bmad:context -->` markers in `AGENTS.md`. Context per session is a skill prompt plus the ticket, its
  plan, and any UX or architecture companions it cites — more than one grep, less than a re-read of the plan history.
- **Approval.** A Refined Story is `refined: true` only after the user approves it; the full build route stops at a
  plan checkpoint with "approve and continue", "approve and stop" or "review plan"; an organisation gets five written
  sign-off moments (PRFAQ verdict, PRD validation, shared architecture review, story breakdown, retrospective).
  Decisions have their own statuses (proposed, accepted, rejected, deprecated, superseded) and a changed decision is a
  new record that supersedes the old, which is "not rewritten beyond its status".
- **Checks.** `tickets.py status` reports container metadata, `drift`, `unpinned_after`, `undeclared_after`,
  `order_conflict`, unrefined epics and run folders not adopted into `sources:`/`companions:`; `tickets.py trace` audits
  declared requirements, invariants, OKRs and story `context:` paths against stories and plans; `spec_lint.py` gives
  advisory EARS and ASD-STE100 findings. All of it is a script the skills call and print as one JSON object. None of it
  is a hook or a CI step, and nothing scans source code.
- **Storage.** Markdown and `tickets.toml` under `_bmad-output/<active initiative>/`, in git; build plans stay local and
  are "never published to external trackers". A ticket can be published to GitHub Issues, Jira, Linear, Notion,
  Trello or Shortcut, with `mirror` writing tracker ids and board status back into the leaf file.
- **Absences.** No scan of code or tests for requirement ids; no validator for an accepted decision or a closed ticket;
  no atomic claim or lease — `mark --assignee` records an owner but two sessions can still start the same ticket; no
  priority field; no notion of a decision that outlives its initiative.

The difference that matters most: BMAD tracks the *making* of software and the documents that make a session
self-sufficient, and its tickets are per initiative and disposable when the initiative closes. dq-design tracks the
*design* that outlives the work and the work that follows from it, with a guard on anything already approved. BMAD is
further along at handing an agent one small, current ticket; dq-design is further along at refusing a change to a
settled answer and at proving that code cites it.

## Where it overlaps dq-design

| Concern | BMAD Method | dq-design |
|---|---|---|
| Unit of work | program, initiative, epic, story, spike, bug tickets; one Markdown file each | implementation item (`XX-In`); also decisions, questions, research, changes |
| Why the work exists | PRD, brief or intent linked as `sources:`; `CAP`/`REQ` requirements | the design: decisions, questions, changes (`MI-D6`) |
| Ids | integer per folder, cited as `2.1`; separate `CAP`, `REQ`, `INV`, `OKR` ids | subsystem prefix + sequential number (`MI-D2`) |
| Statuses | planned, ready-for-dev, in-progress, blocked, in-review, built, done, dropped | todo, blocked, in progress, done, dropped (`MI-D4`) |
| Blockers | `after` with a `needs` sentence; `unknown` blocks; readiness computed | `Depends on items` plus a hand-kept `Blocked By` (`MI-D4`) |
| Ready work | `tickets.py next`: ready-to-refine, ready-to-start, in progress, blocked | a `grep` over `Summary:` lines (CLAUDE.md) |
| Human approval of work | `refined: true`, a plan checkpoint, `built` ≠ `done`, five sign-offs | |
| Approved decisions | a status plus supersede-not-edit in the decision template; nothing enforces it | approved tags and the approval guard (`CX-D3`) |
| Trace from requirement to code | `covers`, `context:` paths and `trace`; no source scan | code and tests citing decisions (`CS-D8`) |
| Cross-file checks | `tickets.py status`: drift, ordering and dependency flags | `check --strict` (CX) |
| Changes | a change applied at the PRD, ids kept, stories re-sliced | a change file with `Spawned:` (`MI-D6`) |
| Storage | Markdown + TOML in `_bmad-output/`, in git; optional tracker projection | Markdown in the repository, reviewed in diffs |
| Overview | `tickets.py status` JSON and a board state | `STATUS.md`, the HTML page, JSON (`OV-D1`) |

dq-design has no counterpart to BMAD's approval of a *piece of work*: its approvals are per decision, and an item's
`done` sits in the same commit as the code and its Evidence. That empty cell is the one most worth thinking about; see
idea 2.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A decision says what it rejected, and how you would know it held.** BMAD's decision record has Context, Decision
   drivers, Options considered, Decision, Consequences, Confirmation and Links, and it stays one page. `Confirmation`
   names "the review, test, metric or date that shows whether it held", which is exactly what dq-design's
   approved-decision guard cannot supply: it can tell that a decision did not change, not whether it is still true. An
   optional `Rejected:` and `Confirmed by:` on a decision would give `CS-D8` something to look for in code and tests.
   It changes the decision format (`MI-D2`, `MI-D3`), so it needs a decision, and the one-page limit should come with
   it or decisions will turn into essays.
2. **`built` is not `done`.** A BMAD build stops at `built` and only a person, or an orchestrator the user explicitly
   directs, writes `done`. In dq-design the agent sets `done` in the same commit as the code (`MI-D4`), and `CX-D3`
   guards only approved decisions. A status word between in progress and done, or a finding for a `done` item whose
   Evidence was never confirmed, would give the same separation. It is a real design change: five status words are
   fixed and every project's grep patterns and overview depend on them.
3. **A second readiness stage: ready to refine before ready to start.** BMAD refuses to start a ticket whose Refined
   Story is missing, and lists it under `ready_to_refine` instead. dq-design has one `todo` and finds work by grep, so
   an item can be `todo` with no `Reading list` and no `Covers:`. A finding for that — `item-unrefined` — would fit the
   existing mechanism (`CX-D1`), change no status word (`MI-D4`), and give the "find work" grep a second list without
   a new command.
4. **The tracker is a projection; the repository is the truth.** BMAD keeps plans local and never publishes them,
   publishes ticket files only on request, writes tracker ids and board status back with `mirror`, and records issue
   numbers immediately so a rerun never files a duplicate. That is the shape the deferred tracker questions
   `MI-Q1`/`MI-Q2` will need: import a ticket as a change, keep the file authoritative, and never let dragging a card
   decide what gets built. Worth reading before either question is settled.
5. **A run's out-of-scope findings go to one file.** `bmad-build` appends pre-existing bugs and split-off goals to
   `deferred-work.md` instead of widening the change or inventing tickets mid-run. dq-design has nowhere for review
   leftovers except a new change (`MI-D6`), which is heavier. One ignored file per project, turned into changes later,
   would keep an item's Evidence clean; it would need a home and a rule (new).
6. **A generated block, not a generated file.** `bmad-project-context` writes one rule block between markers in
   `AGENTS.md`, verifies every path and command against the repository, keeps only rules that are expensive to
   rediscover or were learned from a real mistake, prunes when stale, and never touches anything outside the markers.
   `TC-D3`'s `init` writes a config and a starter tree, and each project still copies the working rules into its
   CLAUDE.md by hand (the gap `MI-R1` notes for Beads). The marker discipline is the part to borrow: a rewritten file
   would overwrite local rules, a delimited block does not.
7. **One coverage report across the chain.** `tickets.py trace` walks program → initiative → epic → story and reports
   declared ids with no plan or plan entries citing ids nothing declares. dq-design checks each edge (`Spawned:` on a
   change, `Covers:` on an item, citations in code) but has no view answering "which approved decision has no code
   citing it". The overview (`OV-D1`) lists blockers; a coverage page or check group would be new and is larger than
   the others. It also overlaps what `CS-D8` already scans, so it is worth doing only if the per-edge checks prove
   insufficient.
8. **An advisory clarity pass.** `spec_lint.py` flags passive `shall`, vague qualifiers and over-long sentences, and
   the docs call its output "an advisory nudge" that blocks nothing. dq-design's `check --strict` is all-or-nothing;
   a `[checks]` group that reports without failing (`CX-D2`) could carry a wording pass over decisions and questions.
   Low fit: dq-design's text is terse prose rather than contractual requirements, and ASD-STE100 was written for
   specifications, so the rule set would need rewriting before it said anything useful.

## What does not fit

- **The persona layer.** Mary, John, Sofia, Sally, Winston and Amelia, with a facilitation engine behind them, are a
  chat surface. dq-design has no prompts and no conversation; its layer and kind already tell a reader who a file is
  for. Adding roles would add a second vocabulary with no file to show for it.
- **Four altitudes and nested `tickets/` folders.** dq-design's structure is layer → subsystem → kind, a different
  axis from program → initiative → epic → story. A second hierarchy over the same work would multiply files per item
  and make every check walk two trees.
- **The full status vocabulary.** planned, draft, ready-for-dev, in-progress, in-review, built, done and dropped exist
  because a board, a plan file and a human gate each have their own state. `MI-D4` fixes five words so a plain grep
  works; only `built` versus `done` is worth taking (idea 2).
- **The runtime.** `npx`, `uv`, a per-project `_bmad/` tree, layered TOML configuration, render caches and Python
  scripts. dq-design is one dependency (`TR-D13`) and one command; this would make every project need Node and an AI
  coding tool before its design could be checked.
- **EARS "shall" requirements and ASD-STE100 as a model.** dq-design records decisions about behaviour, not
  contractual requirements for a supplier. Forcing `shall` and a 25-word cap onto a one-line decision would make the
  text worse, not clearer.
- **Portfolio fields: `risk`, `hitl`, `okrs`, `estimate`.** No portfolio, no board, no estimates in dq-design; the
  design already says why work exists and what waits on what.
- **Publishing to a tracker from the tool.** `CX-D7` says the checker never touches the network. Keep the separation
  (idea 4); do not take the client.

## Not verified

- **Enforcement.** The docs describe scripts the skills call and JSON they return; no hook, commit gate or CI job in a
  consuming project is described, and `spec_lint.py` is explicitly advisory. Whether `tickets.py status` ever fails a
  build was not established.
- **Id gaps and duplicates.** `tickets.toml` keeps `next_id` and the docs say ids are never reused; no finding for a gap
  or a duplicate appeared in the pages read.
- **Whether `_bmad-output/` is committed by default.** The v7 README says to back it up or commit it, and plans are
  called local; the generated `.gitignore` was not read.
- **Which BMAD the brief meant.** C18 summarises it as "passing formal design, architecture, and task documents between
  role-specific AI agents", which is the v6 shape; the current line is v7, rebuilt on the Agent Skills format with one
  `bmad` front door and agents as skills. This file describes v7.2.1 and uses the changelog only to explain that
  migration.
- **The v6 line.** Its feature set was read only through `CHANGELOG.md`, not the v6 documentation.
- **Templates other than the decision record.** The PRD, story and architecture templates were seen as names and
  descriptions on the templates page, not read.
- **Counts.** Stars, issues and commits are the GitHub page as it stood on 2026-12-07; the release date is from
  `CHANGELOG.md`. No page states the number of downstream users.

## Sources

All read on 2026-12-07.

- https://github.com/bmad-code-org/BMAD-METHOD — README, `LICENSE`, `CHANGELOG.md` (v7.2.1 and the v7.0.0 rebuild
  notes), repository layout
- https://docs.bmad-method.org/start/how-bmad-works/
- https://docs.bmad-method.org/reference/ticket-tree/
- https://docs.bmad-method.org/build/build-a-change/
- https://docs.bmad-method.org/plan/design-ux-and-architecture/
- https://docs.bmad-method.org/plan/plan-inside-an-organization/
- https://docs.bmad-method.org/reference/document-templates/
- https://docs.bmad-method.org/existing-codebases/set-and-maintain-project-context/
- `skills/method/bmod-method/doc-templates/template-decision-record.md` and `guidance-method.md`, read raw from the
  repository
