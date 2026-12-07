# XX-Rn: what dq-design can learn from Backlog.md

Findings for `XX-Rn`, gathered on 2026-12-07 from the Backlog.md repository, its shipped CLI reference and agent
guides, and secondary reviews (sources at the end). Nothing here is decided: each idea is only a candidate, and
none has become a change. It is an `MI-` item because the overlap is implementation items and the work around them —
ready work, blockers, the record an agent reads and writes, and the instructions it is given — which is where C18 puts
a task tracker.

## What Backlog.md is

Backlog.md (npm package `backlog.md`, command `backlog`) calls itself a "Markdown-native Task Manager & Kanban
visualizer for any Git repository". Its pitch is not tracking but reviewing: agents write more code than a person can
read, so the task file becomes the thing a human reads before the work, while it happens, and after it, at three
checkpoints — review the spec, review the plan, review the code — with one task per context window and per pull
request. It dogfoods: its own backlog is a folder of `BACK-*` task files in the repository.

- **Items.** A *task* is one Markdown file with YAML frontmatter and fixed sections: Description, Acceptance
  Criteria, Definition of Done, Implementation Plan, Implementation Notes, Comments, Final Summary. The file read had
  `id`, `title`, `status`, `assignee`, `created_date`, `updated_date`, `labels`, `dependencies` and `ordinal`; the
  reference also names `priority`, `milestone`, `parent_task_id`, `due_date`, `reporter`, `project`, `references`,
  `documentation`, `modified_files`, `type`. There are also *drafts* (a task not yet on the board), *documents* and,
  since v1.56.0 on 2026-11-21, *decisions* (`backlog/decisions/`, Context / Decision / Consequences / Alternatives,
  statuses `proposed`, `accepted`, `rejected`, `superseded`, and a `superseded_by` link).
- **Written in and shipped as.** TypeScript run on Bun, published to npm with per-platform native binaries
  (darwin, linux and windows, arm64 and x64), a Homebrew formula and a Nix flake. The command is `backlog`; the
  canonical surface is the CLI, with a terminal TUI, a local web UI, MCP as a "legacy, optional adapter", and a
  read-only static export of the board.
- **Licence.** MIT (`"license": "MIT"` in `package.json`, and the repository's licence badge).
- **Maturity.** Version 1.57.4, released 2026-11-22; 1,573 commits; 7.6k stars and 515 forks; 96 open issues and 25
  open pull requests on the day read. It is pre-2.0 and moves fast: four releases landed on 2026-11-21, and v1.54.0
  was a breaking release that removed `task complete` in favour of Done plus archive. A secondary review puts the
  npm downloads at about 164,000 a month and calls the bus factor small.
- **What adopting it would cost dq-design.** A second runtime (Node or Bun) beside Python and an npm install, on top
  of the one runtime dependency `TR-D13` allows. It is local-first — "no server, no account, no telemetry" — so no
  service, database or network call, and it works without git at all (`backlog init --no-git`). The real cost is a
  second ledger: tasks would live beside the design and cite it by free text, and nothing would keep the two in step.

## Where it overlaps dq-design

| Concern | Backlog.md | dq-design |
|---|---|---|
| Unit of work | task file, frontmatter plus seven fixed sections; subtasks by `parent_task_id` | implementation item (`XX-In`) (`MI-D4`) |
| Why the work exists | the Description, which the shipped guide insists must carry "why the task exists"; decisions are separate records | the design: decisions, questions, changes (`MI-D6`) |
| Ids | configurable prefix plus a number (`BACK-1`, `TASK-1`), zero-padding optional; a title edit renames the file, the id stays | subsystem prefix plus a sequential number, never reused (`MI-D2`) |
| Statuses | free board columns, configured in order (`To Do`, `In Progress`, `Done` by default) | fixed roles mapped from a project's words (`MI-D3`, `MC-D3`) |
| Blockers | a `dependencies` list; the graph is derived, transitive and shown in both directions | `Blocked By`, kept by hand (`MI-D4`) |
| Ready work | `task list --ready`, a derived `isReady`, and a `readiness` reason | a `grep` over `Summary:` lines (CLAUDE.md) |
| Questions | numbered `ask`/`answer` inside a task, listed by `--needs-feedback` | questions are items of their own (`MI-D2`, `MC-D3`) |
| Decisions | records in `backlog/decisions/`, four sections, status words, supersession link, archivable | bullets in `design.md` with a status tag (`MI-D3`) |
| Human approval | three review checkpoints in the guidance; no guard on a record once written | approved tags and the approval guard (`CX-D3`) |
| Traceability | `modified_files` on the task and `search --modified-file`; nothing in the source cites a task | source scan, test-name rule, Coverage (`CS-D8`) |
| Checks | write-time validation, and `backlog doctor` (duplicate ids, self-dependencies and cycles, malformed records) | finding kinds and `check --strict` (`CX-D1`, `CX-D2`) |
| Agent instructions | per-phase guides shipped in the tool, `instructions`, `agents --update-instructions` | CLAUDE.md recipes, `init` (`TC-D3`) |
| Overview | terminal board, local web UI, static export, JSON with `schemaVersion` | `STATUS.md`, HTML page, JSON with `format` (`OV-D1`, `OV-D2`) |
| Changes | none; a request is filed as a task or a draft | change files (`MI-D6`) |
| Old work | archive (read-only, id kept), restore, then a two-step delete | statuses, `history/` (`MI-D1`) |

The difference that matters most: Backlog.md tracks *work and the review of it*; dq-design tracks *the design and the
work that follows from it*. Backlog.md has no unit for a rationale that outlives a task, no question that is not
attached to one, and no link from a source file back to a record. Its decisions feature is two weeks old and has no
guard. The overlap is the implementation-item half, and there it is further along at the parts an agent does by hand
in dq-design: finding ready work, recording progress, and settling a question.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **Settling a question could write both sides.** Backlog.md has `task ask` and `task answer` (a numbered question
   inside a task, answered in place) and `task promote-answer`, which turns an answer into a *proposed decision*
   whose text is the answer, with the task and the decision each naming the other. In dq-design, settling a question
   is the multi-file ritual CLAUDE.md describes: write the decision with `settles XX-Qn`, retag the question
   `settled by XX-Dn`, remove the id from every waiting item's `Blocked By`, update the Coverage row, then run
   `check`. One command — `dq-design settle XX-Qn` — writing the decision from the answer and doing the rest of that
   edit would remove the step where a person forgets one of the five. It needs a new command (`TC-D1`), the tag
   pair (`MI-D3` and its words, `MC-D3`), and a finding kind of its own if the command can be half-done (`CX-D1`) —
   though the existing `settled-*` checks already catch a pair that disagrees. Its "proposed" outcome is the right
   one for dq-design too: the command would write a `*(proposed)*` decision, and only the user's approval promotes it.

2. **The working rules as phase guides the tool serves, with the version visible.** Backlog.md ships short guides in
   its own source (`task-creation`, `task-execution`, `task-finalization`, `overview`), fetched with
   `backlog instructions <name>` at the moment an agent needs one, and `backlog agents --update-instructions`
   refreshes the nudge it wrote into CLAUDE.md and AGENTS.md. Each phase says what belongs in it — the plan is added
   when work starts, never at creation — and one guide warns that a section replacement it cannot bound is refused
   rather than guessed. dq-design's equivalent rules live in one long CLAUDE.md that every project copies by hand
   (`TC-D3` writes a config and a starter tree, not the rules), so a project can fall behind the release it pins.
   A `dq-design instructions` output, generated from the release and split by phase, plus a finding that the copied
   snippet names an older version, would keep projects in step. New command under `TC-D1`, change to `TC-D3`; the
   stale-snippet check is new.

3. **A blocker list in both directions.** Task detail shows a `Dependency Graph`: `Depends on` (transitive, with
   direct and total counts) and `Dependents` — what this task blocks — with cycles and already-shown nodes marked and
   unresolved ids never counted as satisfied. dq-design computes `Depends on items` into the blocker rankings on the
   overview (`OV-D13`), but nothing shows what an item *blocks*: before changing a decision, a person cannot see the
   items that wait on it without grepping. The reverse list is derived, so it needs no field; it fits beside the
   blocker rankings on the HTML page and `STATUS.md` (`OV-D1`), computed from `Depends on items` (`MI-D5`).

4. **"Ready" with the reason it is not.** Backlog.md's `isReady` is derived at read time and never stored — true only
   for a task in the first configured status whose dependencies all resolve to completed ones — and the
   `readiness` object beside it names the blocking dependencies and any dependency id that nothing claims, both
   failing closed. Beads already put a `ready` command on the table (`MI-R1`, idea 1); the part worth taking on top
   of that is the explanation and the refusal to guess: a `dq-design ready` that prints why an item is not ready, and
   treats an unknown id in `Blocked By` as blocking rather than satisfied, while the `dangling-ref` finding is the
   thing that reports it. New command (`TC-D1`) over the existing `Summary:` line (`MI-D4`).

5. **A reverse index from a source file to the items that name it.** A task can carry `modified_files`, and
   `backlog search --modified-file src/api.ts` finds every task that touched a path. That is the one piece of
   traceability it has, and it points the other way from dq-design's: dq-design requires the source to cite the
   design (`CS-D8`), so a person editing an unrelated file is told what it cites, not which design work touched it.
   An item's `Deliverables` and `Evidence` already name its code and tests (`CS-D5`), so `dq-design touched <path>`
   would be a read over what `build` parses — no new field, and no requirement on the source. New command.

6. **Ids claimed on another branch, before the merge.** Backlog.md's ids are sequential and collide across clones and
   worktrees; it checks active branches (`checkActiveBranches`, `activeBranchDays`) and treats one id with two
   records as ambiguous rather than picking one, with `backlog doctor` reporting the branch and path. dq-design has
   the same collision — two branches can both take the next number of a subsystem — and only finds it after a merge,
   as a duplicate. A check that lists a new id also claimed on another branch (the git helpers in `git.py` already
   read history) would catch it earlier. New finding kind or command; note that the feature is also one of the most
   criticised parts of Backlog.md (see Not verified), so it would need to be off unless asked for (`TR-D5`).

7. **Repairs that preview, and refuse to guess.** `backlog doctor` reports and `doctor --fix` repairs exactly one
   thing mechanically — a duplicate task id, by giving one file a new id — after showing a preview and asking for
   confirmation (`--yes` for pipelines), and it deliberately leaves every ambiguous cross-reference for a person,
   listing the file and line. Beads already suggested a `check --fix` for mechanical findings (`MI-R1`, idea 2); the
   part Backlog.md adds is the boundary: a preview first, only findings with one right answer, nothing that needs
   judgement touched, and a report of what was left. New command or `check --fix`; it would only ever rewrite a
   `Blocked By` entry, a `blocked` with an empty list, or a Coverage row, and never an approved decision (`CX-D3`).

## What does not fit

- **Acceptance criteria and Definition of Done checklists.** A second checklist per item with per-line checkboxes
  would make an item two records of truth — a status and a progress bar — where `MI-D4` has one status and `MI-D5`
  fixes the fields. The test that proves the work is the evidence dq-design asks for (`CS-D7`, `CS-D8`), not a box an
  agent ticks. It also goes wrong in the tool itself: an open issue asks `doctor` to notice tasks whose criteria are
  all checked but whose status is not Done, which is what a checklist invites.
- **Decision records with Context / Decision / Consequences / Alternatives.** A dq-design decision is one designed
  line with its reason in the prose around it (`MI-D3`, `docs/conventions.md`); a template would make every decision
  a document, and the approval guard (`CX-D3`) compares a decision's text against git `HEAD`, which says little about
  a file that was rewritten.
- **A board, a web UI and a static export.** dq-design's statuses are not a workflow to drag cards through
  (`MI-D4`), and its output is generated files: `STATUS.md`, the HTML page, JSON (`OV-D1`). Serving a UI, or
  publishing a snapshot, adds a surface with nothing to enforce. The overview already lists and links what the board
  would show.
- **Milestones.** Grouping work by target date duplicates what the layer, the subsystem and the change's scope say,
  and releases are a `TR` concern recorded in `CHANGELOG.md` (`TR-D5`).
- **Deleting a record and reusing its id.** `backlog task delete` releases the number once no branch holds it, and
  numbers left behind are not checked. dq-design never reuses an id (`MI-D2`) and reports a gap, so that a retired
  item's id still resolves in old text; this would undo it.
- **Callbacks and automatic commits.** `onStatusChange` runs a shell command (`$TASK_ID`, `$NEW_STATUS`) when a
  status changes, and `autoCommit` commits every task edit (with `bypassGitHooks` to skip the hooks). dq-design's
  `check` writes nothing (`TC-D2`) and the rules say agents never commit; a tool that starts a process or commits is
  an orchestrator, and the git integration is deferred for that reason (`TR-D7`).
- **Drafts, and a workspace over several checkouts.** A draft is a task not yet on the board, promoted later; the
  change file is already dq-design's record of an idea before it is an item (`MI-D6`). A workspace lists several
  repositories' backlogs; dq-design has one docs folder per project (`MC-D5`) and `--root` (`TC-D4`).

## Not verified

- Whether writing a dependency cycle is *refused*, or only reported. The reference says dependency existence is
  validated when written; `doctor`'s help text calls self-dependencies and cycles "diagnostic only", while two tasks
  in the backlog ("Reject self-referential task dependencies", "Close residual self-dependency gaps") suggest a
  write-time rule exists. Neither reading changes anything here: idea 6 does not depend on it.
- The complete task frontmatter field list. It is assembled from the shipped reference and one real task file; the
  advanced-task fields (`type`, `reporter`, `due_date`, `milestone`, `project`) were not seen in a file.
- The MCP tool list. The agent guide says MCP has no decision tools; the schema was not read.
- Whether a task's `references` or `documentation` entry that no longer exists is ever reported. `doctor`'s help lists
  no such check, but the help schema is not the whole program.
- Whether any CI job or git hook ships for `doctor`. None is described in the pages read; the manifest puts
  validation in the commands.
- Counts. The repository page on 2026-12-07 showed 7.6k stars, 515 forks, 96 open issues and 25 open PRs; the
  secondary review on 2026-12-04 counted 157 issues and PRs together and 7,024 stars on 2026-10-14. The repository
  page's numbers were used, with the day named, and the download figure comes from the review alone.
- Release dates. GitHub prints no year for the recent releases; the repository's own files carry 2026 timestamps, so
  2026-11-22 is read as the release date of v1.57.4.
- Where C18 and the repository disagree, the repository was used. C18 says tasks live in `.backlog/` and that setup is
  "via an MCP server or instruction files"; the default folder is `backlog/` (`.backlog/` and a custom path are
  options), and the manifesto makes CLI instructions canonical and MCP "legacy, optional". C18's three "spec, plan,
  code review" checkpoints match the README.
- The cross-branch behaviour. The tool's docs and one review describe it as checking active branches for accuracy; a
  second review reports it causing conflicts on ordinary branch work and recommends turning it off, and notes that
  the upstream project declined collision-free ids. Idea 6 therefore keeps the idea, not the default.

## Sources

- https://github.com/MrLesk/Backlog.md (README, `package.json`, `MANIFESTO.md`, repository counts, releases page)
- https://raw.githubusercontent.com/MrLesk/Backlog.md/main/CLI-INSTRUCTIONS.md (the CLI reference)
- https://raw.githubusercontent.com/MrLesk/Backlog.md/main/ADVANCED-CONFIG.md (settings, `onStatusChange`, statuses,
  `checkActiveBranches`)
- `src/guidelines/agent-guidelines.md`, `src/guidelines/cli-instructions/task-execution.md` (task format, workflow,
  `ask`/`answer`/`promote-answer`, decision rules)
- `backlog/tasks/back-676 - Make agent task descriptions carry the why.md` (a real task file)
- `backlog/decisions/decision-1 - Use-Tailwind-CSS-v4-for-web-UI-development.md`, `backlog/decisions/readme.md`
- The `doctor` help schema and its repair code in `src/cli.ts`, and issue #914 (open: a doctor check for all criteria
  checked but status not Done), both reached by a web search over the repository on 2026-12-07
- https://tomrochette.com/agents/task-management/backlog-md/ (secondary review, last updated 2026-12-04)
- https://rob-knight.com/articles/setting-up-backlog-md-for-agents/ (secondary, retired setup notes; read only as the
  search-result extract on 2026-12-07, not in full)
