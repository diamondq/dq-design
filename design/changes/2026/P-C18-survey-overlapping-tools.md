# P-C18 Survey overlapping tools and create research items

Summary: P-C18 Status: done Scope: project Desc: Work through tools that overlap with dq-design, creating research items to compare their approaches and identify ideas worth adopting.

- *Created:* 2026-12-07
- *Spawned:* `MI-R1`, `MI-R2`, `MI-R3`, `MI-R4`, `MI-R5`, `MI-R6`, `MI-R7`, `MI-R8`, `MI-R9`, `MI-R10`, `MI-R11`, `MI-R12`, `MI-R13`, `MI-R14`, `MI-R15`, `MI-R16`, `MI-R17`, `MI-R18`, `MI-R19`, `MI-R20`, `MI-R21`, `MI-R22`, `MI-R23`, `CX-R1`, `CX-R2`, `CX-R3`, `CX-R4`, `CX-R5`, `CX-R6`, `CS-R1`, `CS-R2`, `CS-R3`, `CS-R4`, `CS-R5`, `CS-R6`, `CS-R7`, `OV-R1`, `OV-R2`, `OV-R3`, `OV-R4`
- *Outcome:* All 40 research items are finished, each with a findings file that answers the nine questions in the same
  order: `MI-R1`–`MI-R23`, `CX-R1`–`CX-R6`, `CS-R1`–`CS-R7` and `OV-R1`–`OV-R4`. The candidates they raise are left
  for a later change, as the Intention says.

Recorded on 2026-12-07 from web-search surveys across two sessions. None of the tools found covers all of dq-design
(combining design decisions, statuses, approval guards, work items, cross-file checks, changes, and code/tests citing
the design), so each group overlaps with a different slice. Entries below are based on search-result summaries only;
repositories and maturity have not been verified yet.

Intention: an AI works through these later (not right away), inspecting each tool in depth and creating one research
item per tool (`-R<n>`), each answering the questions below and writing its findings in a file shaped like
`design/model/items/research/MI-R1-beads.md`, then recording those ids in `Spawned:` once this change is accepted. A tool
that spans several concerns still gets one item, not one per concern.

The item belongs to the subsystem of the concern the tool overlaps most strongly: the subsystem whose commands, fields
or checks its ideas would change. A task tracker is `MI-`, a decision-record tool `CX-` or `OV-`, a traceability tool
`CS-`. When two are equally strong, take the first in the order of the work — find work, record it, check it, show it.
State the choice and the reason in one line at the top of the findings file.

The pass creates research items only. An idea that would change the design is a candidate in the findings, naming the
mechanism it would change and the change or question it would need; that change or question is not written in the same
pass, because the survey is not where the user decides. It is written when the idea is taken up.

## What each research item must answer

The questions are about the tool, not about dq-design: an item that only restates dq-design's side has not done the
research. Where a tool is too small to answer one, keep the heading and say so in a line rather than dropping it, and
keep this order in every file so the findings can be compared.

1. **What it is.** The problem it claims to solve, licence, maturity (release, last activity, open issues), what it is
   written in, and what adopting it would cost dq-design: a service, a database, a build step, a network call or a new
   dependency (`TR-D13`).
2. **What it models.** The units of work and their ids, the statuses, dependencies and blockers, how approval or
   immutability is expressed, and where the truth lives (files in the repository, git refs, a database, a SaaS). Say
   which of these is absent, not only which is present.
3. **How an agent uses it.** How it finds ready work, claims it so two sessions do not collide, records what it found
   while working, and finishes an item, and what that costs in context per session (one command, a file read, an MCP
   schema).
4. **What it checks, and how.** Which of link integrity, id uniqueness and gaps, traceability from code and tests, and
   immutability of accepted decisions it enforces, and whether enforcement is a hook, a CI step, a validator or only
   a convention.
5. **Where it overlaps dq-design.** A concern table like the one in `research/MI-R1-beads.md`: one row per concern both
   have, naming the dq-design side by id where a decision covers it (`MI-D4` for blockers, `MI-D2` for ids, `CX-D3` for
   approval, `CS-D8` for traceability, `OV-D1` for the overview), and leaving the cell empty where none does. A tool
   with no counterpart to decisions gets no approval row invented for it.
6. **What dq-design could learn.** Ordered by how well each idea fits dq-design as it is, each naming the mechanism it
   would change — a setting, a finding kind, a command, a field, a status word or a page — and the existing id that
   covers that mechanism, or "new" where it would add one. An idea that changes the design is a candidate here, not a
   decision: it names the change or question it would need, and that file is written when the idea is taken up (see
   the Intention).
7. **What does not fit, and why.** Recorded so the same idea is not raised again.
8. **Not verified.** What the reading did not establish, and any place the sources disagree with each other or with the
   repository, saying which reading was used where a choice had to be made.
9. **Sources.** The pages read, with the date, as in `research/MI-R1-beads.md`.

## Trackers that keep items in the repository for AI agents

Closest to dq-design's implementation items and `Summary:`/`Blocked By` workflow.

- **Beads (`bd`)** *(already researched as `MI-R1`)*: Git-backed, dependency-aware graph issue tracker by Steve Yegge
  stored as git-tracked JSONL with a local SQLite cache. Agents query unblocked work (`bd ready`), claim tasks, and
  track blockers across sessions.
- **Backlog.md**: Each task is a Markdown file in `.backlog/` in the repo, with a CLI, terminal kanban board, and local
  web UI. Sets up Claude Code, Codex, and others via an MCP server or instruction files (`CLAUDE.md`, `AGENTS.md`)
  around spec, plan, and code review checkpoints.
- **Task Master AI (`claude-task-master`)** *(researched as `MI-R2`)*: Node CLI/MCP tool that parses a product
  requirements document into dependency-ordered tasks with complexity analysis and hands the agent the next unblocked
  task, in a JSON store or the vendor's cloud. MIT with the Commons Clause, so not an OSI licence.
- **Taskmd**: Local, Git-native task system where each work item is a plain Markdown file with YAML frontmatter for
  status, priority, and dependencies, editable directly by agents with no server or MCP.
- **beans**: Flat-file, CLI-driven issue tracker storing Markdown files with frontmatter in the repo for humans and
  agents, which also generates a Markdown roadmap.
- **AI Track Down (`ai-trackdown`)**: GitHub Flavored Markdown hierarchy (Projects -> Epics -> Issues -> Tasks) with
  `llms.txt` support designed to give AI agents low-token project scope and task state at session startup.
- **tisket**: Issues are Markdown files with YAML frontmatter in a `.tisket/` folder. Agents can edit them as files or
  reach them through MCP.
- **git-issues**: One Markdown file per issue under `.issues/`, with commands for an agent to pick, claim, and close
  work.
- **git issue**: Small Go CLI that keeps issues as Markdown in `.issues/open/` and `.issues/closed/`.
- **ticket**: Tickets as Markdown files with YAML frontmatter in `.tickets/`, built so agents can search them without
  loading a large JSONL dump into context.
- **grite**: Keeps its task state in git refs rather than in files; aimed at several agents and people working on the
  same codebase.
- **git-aint**: Markdown issues with frontmatter, synced through a branch of their own ("no databases, no SaaS, just
  files and git").
- **bodega**: Tracker that keeps tickets on a branch of their own, inspired by Beads and `ticket`.
- **sprint.md**: A task's folder is its status, and it can sync to GitHub.
- **Trackboi**: Markdown kanban board for coding agents, one file per task in the repo.

## Spec-driven development, planning, approval gates, and agent memory

Closest to dq-design's changes, design decisions, approval guards, and AI-steering workflow.

- **OpenSpec**: Current specs live in `openspec/specs/` and proposed changes in `openspec/changes/`. Each change holds a
  proposal, delta-based spec edits (`ADDED`, `MODIFIED`, `REMOVED`), and tasks, merged back and archived when finished,
  with `list`, `show`, and `validate` commands.
- **GitHub Spec Kit**: Open-source Python CLI toolkit with a gated `specify -> plan -> tasks -> implement` loop where
  each phase is a Markdown file; works with more than 30 AI agents.
- **Kiro (AWS)**: Agentic IDE with a `requirements.md`, `design.md`, and `tasks.md` workflow, one Markdown document per
  step.
- **BMAD Method (`BMAD-METHOD`)**: Open-source multi-agent framework and Markdown artifact methodology that passes
  formal design, architecture, and task documents between role-specific AI agents.
- **Tessl**: Spec-driven development tool named alongside OpenSpec, Spec Kit, Kiro, and BMAD Method (not yet examined).
- **Zenflow**: Spec-driven development tool named alongside OpenSpec, Spec Kit, Kiro, and BMAD Method (not yet
  examined).
- **Spec Workflow MCP**: MCP server enforcing a `.spec-workflow` pipeline (requirements -> design -> tasks ->
  implementation) with explicit user approval gates and a real-time dashboard.
- **GSD (Get Shit Done)**: Open-source meta-prompting and spec-driven CLI workflow (popularized with Claude Code) that
  locks down requirements in an interactive discussion phase and executes each phased task in a fresh context window to
  avoid context rot.
- **Superpowers (`obra/superpowers`)**: Open-source skills framework of Markdown instructions and hooks for coding
  agents that injects hard engineering gates, such as requiring an approved design spec before writing code and
  enforcing TDD and systematic planning.
- **Traycer**: Desktop planning and orchestration layer for AI coding agents (Claude Code, Cursor, Codex) that forces
  upfront PRDs and phased mini-specs before handing off implementation and verifying output against the spec.
- **Cline Memory Bank**: Structured Markdown directory convention (`.memory-bank/` with `projectbrief.md`,
  `systemPatterns.md`, `activeContext.md`, `progress.md`, etc.) paired with agent rules requiring the agent to read and
  update project decisions and progress across sessions.

## Architecture decision records

Closest to dq-design's decisions, statuses, immutability checks, and HTML overview.

- **adr-tools**: The original shell CLI (with Go, Python, and .NET ports) for a numbered log of Markdown decision
  records in git; when a new record supersedes an old one, it updates the old one's status and maintains an index.
- **Log4brains**: Decision records written as Markdown files in the repo with statuses (`proposed`, `accepted`,
  `deprecated`, `superseded`), published as a searchable static site and timeline.
- **adrlint**: Rust CLI linter for MADR-formatted decision records in git that checks structural rules, sequential
  numbering gaps/duplicates, and immutability of accepted decisions.
- **adrscope**: Rust CLI and GitHub Action that validates Markdown ADRs and compiles them into a self-contained HTML
  viewer with faceted search and relationship graphs.
- **adr-viewer**: Python CLI that reads a directory of Markdown ADRs and renders them into a single self-contained HTML
  overview page with parsed relationship links.
- **adrs**: Rust CLI compatible with `adr-tools`, with commands to list, search, link records, and change their status.
- **adr-tool**: npm CLI that sets a status when it creates a record and generates an index for the README.

## Requirements-as-code and traceability kept in the repository

Closest to dq-design's checks that code and tests cite existing decisions, and its HTML/Markdown reports.

- **StrictDoc**: Apache 2.0 Python CLI and web tool that keeps requirements in plain-text `.sdoc` (or Markdown) files in
  git, validates links, traces requirement IDs to source code and tests, and builds HTML/PDF traceability matrices.
- **Doorstop**: Git-native Python CLI that keeps requirements next to code in version control as one YAML file per
  requirement, validates link integrity and baselines, and publishes HTML/Markdown reports.
- **OpenFastTrace (OFT)**: Language-agnostic CLI and build-tool plugin that parses requirement IDs from Markdown or text
  docs, matches them against fulfillment tags in source code comments, and generates HTML traceability reports.
- **Mantra**: Rust CLI tool for traceability between requirements, source code comments, and tests in git repositories,
  tracking verification states and outputting coverage reports for CI.
- **Sphinx-Needs**: Sphinx extension that adds structured requirement, spec, decision, and test objects with unique IDs
  to reStructuredText or MyST Markdown docs, with companion extensions (e.g. `sphinx-codelinks`) for source traceability
  and traceability matrices.
- **SARA**: Rust CLI that models requirements and architecture docs as a knowledge graph using Markdown files with YAML
  frontmatter in git, validating broken links, cycles, and orphans and computing semantic diffs across branches.
- **ReqView**: Desktop/web requirements management tool that stores structured requirements, risks, and test cases as
  git-friendly text files with traceability matrices and cross-project linking.

## Questions to settle when accepted

None.
