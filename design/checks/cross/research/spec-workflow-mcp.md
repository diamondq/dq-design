# XX-Rn: what dq-design can learn from Spec Workflow MCP

Findings for `XX-Rn`, gathered on 2026-12-07 from the Spec Workflow MCP repository, its `docs/` pages, the source of
its tools and parsers, and both npm package pages (sources at the end). Nothing here is decided: each idea is only a
candidate, and none has become a change.

The item is `CX-`: the tool's distinctive mechanism is an approval gate that only a separate human interface can
satisfy, and the dq-design counterpart that its ideas would change is the approval guard (`CX-D3`), not the item
format or the tracker fields.

## What Spec Workflow MCP is

Spec Workflow MCP (npm `@pimzino/spec-workflow-mcp`, command `spec-workflow-mcp`) is a Model Context Protocol server
that gives an AI assistant a fixed spec workflow: a spec is a folder holding `requirements.md`, `design.md` and
`tasks.md`, the three are written and approved in that order, and implementation is a checklist in `tasks.md` watched
by a live dashboard. It is written in TypeScript and licensed GPL-3.0. The repository was created on 2025-08-07 and
has 4.3k stars, 359 forks and 425 commits; 10 issues and pull requests are open in the API count, the last push was
2026-07-03, and the latest release is 2.2.7 on 2026-05-04 per the changelog, with the README opening on a note that the
maintainer has "taken a small break". The npm package has 65 versions.

- **Cost to adopt.** A long-running Node service beside the agent: Fastify with WebSocket and a React dashboard,
  a single dashboard on `localhost:5000` shared by every project, 37 runtime dependencies (React, Mermaid, an MDX
  editor), and a `.spec-workflow/` folder of specs, approvals, archive, steering docs
  and templates in the repository. Global state (project registry, dashboard session, settings) sits outside the repo
  in `~/.spec-workflow-mcp`, overridable with `SPEC_WORKFLOW_HOME`. There is no database and no network call beyond
  localhost. The GPL-3.0 licence bars reusing its code in dq-design (Apache 2.0); only the ideas transfer.
- **Items and ids.** A *spec* is a kebab-case name with no numeric id, stored as `.spec-workflow/specs/<name>/`
  (`user-authentication`). It owns three documents and an implementation log. Project-level *steering* documents are
  `steering/product.md`, `tech.md` and `structure.md`, templates are `templates/` (overridable in `user-templates/`).
  A *task* is a checkbox line, `- [ ] 1.2.1 Desc`, with metadata `_Requirements: 2.2_`, `_Leverage: <files>_`,
  `_Blocked: reason_`, `Files:` (or `File:`) and a copy-paste `_Prompt: Role | Task | Restrictions | Success_`. An *approval* has
  an id like `approval_<epoch>_<random>` and a JSON record in `.spec-workflow/approvals/<categoryName>/<id>.json`.
  An *implementation log* is one Markdown file per task under the spec's `Implementation Logs/` folder.
- **Statuses.** A document exists or does not, and is unapproved or approved; a spec's phase is derived from file
  existence and task counts (`requirements-needed`, `design-needed`, `tasks-needed`, `implementing`,
  `ready-for-implementation`, `completed`). Tasks use four checkbox markers: `[ ]` pending, `[-]` in progress, `[x]`
  completed, and since 2.2.7 `[~]` blocked with an optional reason. Approvals are `pending`, `approved`, `rejected`
  or `needs-revision`. Nothing else has a status.
- **Dependencies and blockers.** There is no dependency model beyond ordering and hierarchy. A task points at a
  numbered requirement with `_Requirements: 2.2_`, a requirement is `### Requirement 2` with numbered acceptance
  criteria, and a blocked task carries free text. Readiness is not computed, cycles cannot occur because there is no
  graph, and there is no claim, assignee or lease: two sessions editing one `tasks.md` collide and git merges what it
  can.
- **Approval and immutability.** A person approves only in the dashboard or the VS Code extension; the tool response
  says "BLOCKING - Dashboard approval required", "VERBAL APPROVAL NOT ACCEPTED" and "Do not proceed on verbal
  confirmation", and the agent must poll `approvals` with `action: "status"` and then `delete` the record. Approval
  is not immutability: an approved file can be edited in place, the approval record is not tied to the file's content,
  and revision history keeps whole-file copies under `.spec-workflow/approvals/<category>/.snapshots/<file>/`, which
  are the only trace of the previous version. Nothing refuses the edit or compares the current file with the approved
  one.
- **Where the truth lives.** Markdown files and approval JSON under `.spec-workflow/` in the repository, watched by
  the service; the global registry outside the repo. Since 2.1.9, git worktrees share the main repository's
  `.spec-workflow/` by default (`--no-shared-worktree-specs` opts out) but each worktree registers as its own
  dashboard project.
- **Absent.** Decision records and questions; project-wide ids; cross-document link checking; any check that code or
  tests cite the spec; immutability of an approved document; a dependency graph; priorities; claims; a CI validator
  for the spec text itself (only the tasks and MDX validators run, and only when an approval is requested).

## Where it overlaps dq-design

| Concern | Spec Workflow MCP | dq-design |
|---|---|---|
| Unit of work | a spec (kebab name) split into three documents, then tasks | implementation items, decisions, questions, research, changes |
| Why the work exists | a requirements document and three steering documents; no decision record or question | design decisions and questions, and changes (`MI-D6`) |
| Ids | spec name plus numeric hierarchical task ids (`1.2.1`) | subsystem prefix plus a sequential number, never reused (`MI-D2`) |
| Statuses | checkbox states, approval states, derived spec phase | one status tag per kind (`MI-D3`, `MI-D9`) |
| Blockers | `[~]` plus free-text `_Blocked: reason_` | `Blocked By` ids on the Summary line (`MI-D4`) |
| Human approval | a pending/approved/needs-revision record, only ever set in the dashboard or extension | a dated approved tag and the approval guard (`CX-D3`) |
| Structural validation | `tasks.md` format checked when approval is requested; MDX compile check | `check` findings, severity and groups (`CX-D1`, `CX-D2`) |
| Traceability | `_Requirements:` and `Files:` metadata in tasks; never verified | `Covers`, the Coverage table, test names and comments (`CS-D8`) |
| Storage | Markdown plus approval JSON in `.spec-workflow/`; global registry outside the repo | one Markdown tree in `design/` (`MI-D1`) |
| Overview | live dashboard with kanban, progress, diffs and logs; VS Code extension | `STATUS.md`, the HTML page, JSON (`OV-D1`, `OV-D2`) |
| Work found while working | one implementation-log file per task; finished specs are archived | Evidence, Known gaps, and `Spawned:` on a change (`MI-D6`) |
| Agent instructions | two guide tools return the workflow text; templates on disk | `CLAUDE.md`, `docs/conventions.md`, `init` (`TC-D3`) |

The difference that matters most: Spec Workflow MCP moves a *feature* through a requirements-design-tasks pipeline,
and its gate is on documents. dq-design records the *design itself*, where decisions are approved once and never
edited. The overlap is the approval gate and the task half of the workflow; there is no decision model to compare.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **An approval that only a person at a separate interface can give.** The `approvals` tool never believes the
   conversation: it writes a `pending` record and the agent must poll `status`, while the dashboard or extension is
   the only place to click approve, and the text refuses "verbal" approval and cleanup of a pending request. dq-design's
   approval guard (`CX-D3`) compares the working tree with git `HEAD`, so it catches an edit after a commit but cannot
   tell a person's approval from an agent writing `*(approved 2026-12-07)*` itself. A separate approval surface - a
   local page or a command a person runs, whose result is committed as the approval record - would make the tag mean
   "a person clicked", the one property the guard cannot check today. Mechanism: the approval guard and the approval
   format (`CX-D3`, `MI-D3`); it needs a decision adding an approval artifact or a command, and an answer to what
   happens in a session with no browser.

2. **Refuse the gate while the document is malformed.** Before an approval record is created, the tool validates
   `tasks.md`: checkbox form, numeric id, underscore delimiters, the four prompt sections. Errors block the request
   with line numbers and a suggested fix, and an MDX compile error blocks any `.md`. dq-design's checks run in
   `check`, at commit or in CI, after the text is written. Making approval (or the step that flips `proposed` to
   `approved`) run the same checks first would fail where the fix is cheap and keep a finding from being committed.
   Mechanism: the checking command and the approval path (`CX-D1`, `CX-D3`); a precondition, or a new command that
   supersedes the fixed command list (`TC-D1`).

3. **A queue of what waits on the person.** The dashboard lists pending approvals and refuses to delete one, and the
   status response hands the agent the next step. dq-design has open questions, proposed decisions, `todo` research
   and deferred items waiting on the user, spread across files and shown only as counts in the overview. A "waiting on
   the user" list built from the model - proposed decisions, open questions, research not done, `deferred until`
   targets that are now finished - would answer "what needs me?" in one place without a new field. Mechanism: the
   overview (`OV-D1`), with an added key under the JSON format version (`OV-D2`).

4. **A blocker you can read, not just an id.** A blocked task carries its reason on the line and the kanban gives it a
   column and a filter. dq-design's `Blocked By` names ids and a bare subsystem prefix is the only escape for "no item
   yet", so the *why* sits in the named question, one hop away. A free-text reason after the ids would break the
   one-line regularity that `grep` and the Summary check rely on (`MI-D4`), so the better fit is display: the overview
   printing each blocked item with the title of what blocks it, and an unknown-prefix blocker with its subsystem name.
   Mechanism: `MI-D4` (unchanged format) and the rendering (`OV-D1`).

5. **Implementation logs as a knowledge base for later sessions.** After a task, `log-implementation` writes a
   Markdown file with the summary, files, line counts and structured artifacts (endpoints, components, functions,
   classes, integrations); the read-back tool was removed in 2.0.7 in favour of `grep`, because agents search files
   faster than they call a tool. dq-design's `Evidence:` lists paths, so a later agent knows which files changed but
   not what reusable pieces exist in them. A `Done when` or Evidence convention that names the reusable piece would be
   grep-able the same way, but dq-design's knowledge base is the design and a second per-item record risks saying the
   same thing twice. Mechanism: Evidence and the item fields (`MI-D4`, `MI-D5`); a new field, so a decision.

## What does not fit

- **The three-document pipeline as the unit.** dq-design's tree is by subsystem and kind, and one change can touch
  several subsystems; a per-feature `requirements.md`/`design.md`/`tasks.md` folder would duplicate `design.md` and
  `implementation.md` and split the record.
- **Numbered task ids local to a spec.** `1.2.1` is readable only next to its own file and not citeable from
  `Covers:`, `Blocked By:` or a test name; dq-design's project-wide ids are what those fields need (`MI-D2`).
- **Three steering documents with their own approval.** product, tech and structure repeat the README's layers and the
  subsystem designs and would put a second approval gate on ordinary design text (`MI-D1`, `MI-D3`).
- **Mutable approved text with snapshots as history.** A snapshot is a copy of the file, not a guard, and a later edit
  simply re-opens approval. dq-design's approved decisions are immutable and superseded instead (`CX-D3`), and git
  already holds the history without a second copy.
- **A long-running dashboard service.** Fastify, WebSocket, React, an MDX editor and Mermaid, on a port, for a page
  that only has to be read; dq-design renders static HTML with one runtime dependency (`TR-D13`, `OV-D1`).
- **A global registry outside the repository.** `~/.spec-workflow-mcp` keeps projects and sessions in a per-machine
  file; dq-design keeps everything in the one docs tree under review (`MI-D1`).
- **Specs shared across worktrees.** Sharing one `.spec-workflow` from the main repository assumes one plan for every
  branch; dq-design's docs follow the branch they are committed on, which is what lets an approved decision and its
  code land together.
- **Prose as the enforcement.** The workflow rules live in guide text ("follow this exactly", "NEVER accept verbal
  approval") and the server enforces only the approval record and the format validators. dq-design makes its rules
  findings (`CX-D1`, `CX-D2`).
- **GPL-3.0 source.** dq-design is Apache 2.0; nothing may be copied from it.

## Not verified

- The brief names npm `spec-workflow-mcp`, which is a *different* package: `spec-workflow-mcp` 1.0.8 is MIT, by
  kingkongshot (`github.com/kingkongshot/specs-workflow-mcp`), last published a year ago. The GPL-3.0 project
  described here is `@pimzino/spec-workflow-mcp`, whose pipeline matches the brief; the two are unrelated.
- The npm page for `@pimzino/spec-workflow-mcp` showed 2.2.5, "published 9 months ago", against 2.2.7 in
  `package.json` and the changelog (2026-05-04). This file uses the repository; the npm page may be cached.
- `docs/TOOLS-REFERENCE.md` documents about ten tools, including `create-spec-doc`, `spec-list`,
  `request-approval` and `get-spec-context`; `src/tools/index.ts` registers five (`spec-workflow-guide`,
  `steering-guide`, `spec-status`, `approvals`, `log-implementation`). The changelog's 1.0.0 entry says
  filesystem-bound tools were replaced by instructions, so the reference page is stale; the five-tool list is used
  here.
- The same page says steering documents need no approval, while the current `steering-guide` source and
  `docs/WORKFLOW.md` require approval for each; this file follows the source.
- The open-issue count: the API reports 10 (issues and pull requests together), the page shows 6 issues and 4 pull
  requests. Individual issues were not read.
- Whether `.spec-workflow/` is meant to be committed or ignored. The README shows it in the project structure and
  worktrees share it, but no `.gitignore` was read.
- Weekly downloads (877) and version dates are as displayed on 2026-12-07 and may be cached.
- The dashboard's scheduled jobs (`node-cron` and `automationJobs` in settings) were not documented on the pages read
  and are not described here.
- The `_Prompt` pipeline, custom templates and the VS Code extension were read only as summaries; the frontend source
  was not reviewed.
- Whether approval actually stops an agent that ignores the instructions: the server exposes no hook that refuses a
  file write, so in this reading the gate is a convention plus a record, not an enforcement.

## Sources

All read on 2026-12-07.

- https://github.com/Pimzino/spec-workflow-mcp — README, licence, stars, forks, commits, issues, project structure
- `docs/WORKFLOW.md`, `docs/TOOLS-REFERENCE.md`, `docs/USER-GUIDE.md`, `docs/CONFIGURATION.md`, `docs/INTERFACES.md`
- `package.json`, `CHANGELOG.md`
- `src/tools/index.ts`, `src/tools/approvals.ts`, `src/tools/log-implementation.ts`, `src/tools/spec-status.ts`,
  `src/tools/steering-guide.ts`
- `src/core/parser.ts`, `src/core/task-parser.ts`, `src/core/task-validator.ts`
- `src/dashboard/approval-storage.ts`
- `src/markdown/templates/requirements-template.md`, `src/markdown/templates/tasks-template.md`
- https://www.npmjs.com/package/@pimzino/spec-workflow-mcp
- https://www.npmjs.com/package/spec-workflow-mcp (the other package, for the name check)
- https://api.github.com/repos/Pimzino/spec-workflow-mcp
