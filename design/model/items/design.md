# Items and ids

*Depends on:* `MC`.
*Used by:* `CX`, `CS`, `CR`, `OV`, `TC`.

What a design tree is made of: the folder layout, the five kinds of items, their ids and their status words. The
user-facing description is `docs/conventions.md` and `docs/readme-format.md`; this file records why it is so.

## Decisions

- **MI-D1** *(approved 2026-12-06)* A design is a tree of Markdown files under one docs folder. The README in that
  folder names the layers and, in each, the subsystems with their folders; a subsystem's folder holds `design.md` and
  optionally `implementation.md`, and files under a `history/` folder are registered but not counted.
- **MI-D2** *(approved 2026-12-06)* There are five kinds of item: decision, question, research topic, implementation
  item and change. A subsystem's item has the id `<prefix>-<letter><number>`; ids are numbered in order of creation and
  never renumbered or reused. A retired item gets a status, it is not deleted. A gap in the numbers is a finding and a
  duplicate id a problem.
- **MI-D3** *(approved 2026-12-06)* Every decision, question and research topic carries exactly one status tag in
  italics directly after its id. The status words differ per kind, so a word is never ambiguous, and each word plays a
  fixed role that the checks understand (`MC-D3`).
- **MI-D4** *(approved 2026-12-06)* An implementation item is a heading followed directly by exactly one single-line
  `Summary:` line (id, status, `Blocked By`, description), so that plain `grep` finds the work. Its statuses are todo,
  blocked, in progress, done and dropped.
- **MI-D5** *(approved 2026-12-06)* The section and field names of the implementation file (`Reading list`, `Coverage`,
  `Known gaps`, `Covers`, `Depends on items`, `Evidence`, `Manual:`, ...) and the README grammar are fixed and
  documented (`docs/conventions.md`, `docs/readme-format.md`), not configurable. Layer letters are one capital.
- **MI-D6** *(approved 2026-12-06)* A *change* is a request from outside the design that the design must answer: an idea
  someone records or, later, a tracker ticket. It is the reason for questions, decisions, research and implementation
  items; it replaces none of them. The kind is called change and its letter is `C`: not "proposal" (it clashes with the
  decision status proposed), not "issue" or "request" (`I` and `R` are taken). The word and the letter are settings.
- **MI-D7** *(approved 2026-12-06)* Changes are numbered once for the whole project, with a project prefix
  (`[ids] project_prefix`, default `P`) that no subsystem prefix can match. The scope of a change is a field (the
  project, a layer letter or a subsystem prefix), not part of the id, because a change's scope moves and its id must not.
- **MI-D8** *(approved 2026-12-06)* One file per change, all in one changes folder (`[changes] folder`, default
  `changes/` in the docs folder), because the numbering is project-wide; a `README.md` there is not a change. A file is
  shaped like an implementation item: a heading with the id, one Summary line with the scope, the fields `Spawned:` and
  `Outcome:`, then free text. One file each keeps a later tracker sync simple.
- **MI-D9** *(approved 2026-12-06)* The statuses of a change are open, accepted, deferred (optionally deferred until an
  item), done, rejected and folded into another change.
- **MI-D10** *(approved 2026-12-06)* The links between a change and what it led to live on the change (`Spawned:`), so
  no other kind of item needs a new field. A change file is a record: it may name an item that was superseded or closed
  since without a finding.
- **MI-D11** *(approved 2026-12-06)* The default docs folder is `design/`, so that a project's `docs/` stays free for
  its documentation. The generated Markdown overview and the baseline live in the docs folder unless `[output]` names
  them.
- **MI-D12** *(approved 2026-12-06)* The files skipped by default directly in the docs folder are `README.md`,
  `IMPLEMENTATION.md`, `MIGRATION.md` and `STATUS.md`: they belong to the design mechanism (working rules, a map of
  renamed ids, the generated overview), not to any one project.

## Questions

- **MI-Q1** *(deferred)* When tracker tickets are imported, is every ticket imported, or only labelled ones? Most
  tickets are bugs that need only an implementation item.
- **MI-Q2** *(deferred)* When tracker tickets are imported, do local ideas keep their own change numbers, or are they
  filed in the tracker first?

## Research

- **MI-R1** *(done: research/beads.md)* Beads (`bd`, Steve Yegge's issue tracker for coding agents, used by his Gas Town agent
  orchestrator) is an open source product that covers some of what dq-design does: work items with ids, statuses and
  dependencies, kept in the repository, and a query for the work that is ready. Find out what dq-design could borrow or
  learn from it: ideas in what it models (kinds of item, statuses, blockers, its storage and sync), in how agents find,
  claim and finish work with it, and in its commands and output, that would improve dq-design's own items, checks or
  overview.
- **MI-R2** *(done: research/task-master-ai.md)* Task Master AI (`task-master-ai`, `tm`) is a Node CLI and MCP server
  that parses a product requirements document into dependency-ordered tasks and subtasks in a JSON file under
  `.taskmaster/`, and hands an agent the next unblocked task. Find out what dq-design could learn from it: its tags and
  per-tag id sequences, its statuses and dependency validator and repair, its ready and blocking queries and cluster
  output, how it appends notes to a subtask, and where its AI-first, cloud-optional model does not fit dq-design's
  plain-text, no-network one.
