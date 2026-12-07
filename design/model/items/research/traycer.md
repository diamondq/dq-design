# XX-Rn: what dq-design can learn from Traycer

Findings for `XX-Rn`, gathered on 2026-12-07 from Traycer's site, its published documentation and its public repository
(sources at the end). Nothing here is decided: each idea is only a candidate, and none has become a change. It is an
`MI-` item because what Traycer does with the work itself — a spec first, then dependency-ordered tickets handed to
agents, then a check that the result matches the plan — is dq-design's implementation items, `Summary:` lines and done
conditions; its decision, approval-record and traceability sides are thinner than dq-design's.

## What Traycer is

Traycer calls itself "the Nerve Center for Agentic Coding": a desktop app for macOS, Windows and Linux that runs Claude
Code, Codex, Cursor, OpenCode, Kiro and the other supported agents side by side, each in its own git worktree, inside a
long-lived **Task**. The Task holds the agents, the files, the git diff and the **artifacts** — specs, tickets, stories
and reviews — that the agents write and read. The pitch is that a large piece of work is framed, planned and broken into
tickets *before* code is written, and each batch of finished work is reviewed against the plan before the next one
starts.

The reading covers two products. C18's brief describes the **Traycer IDE extension**, with `Plan`, `Phases`, `Review`
and `Epic` modes; that extension was retired on 2026-10-31 and the company now ships **Traycer Desktop**, which keeps the
same planning-and-tickets workflow as artifacts and built-in skills. Where the two differ, the Desktop pages were used
for the workflow and the extension pages for verification and phased planning.

- **Licence.** MIT. The repository `traycerai/traycer` carries an MIT licence, the README says "Licensed under the MIT
  License", and the changelog entry for v1.1.7 records "Traycer's public repository is now MIT-licensed". The app is
  free for individuals; a team tier and pay-as-you-go inference credits are sold around it.
- **Maturity.** A shipping commercial app rather than a library: 1.9k stars, 241 forks, 93 open issues, 80 open pull
  requests and 3,155 commits at the time of reading. The latest release read is `desktop-v1.5.4`, published 2026-11-13,
  and the changelog lists releases from `v1.0.0` (first public desktop release) upward. The retired extension had a
  longer history of its own.
- **Written in.** TypeScript and JavaScript in a Bun and Nx monorepo (`bun.lock`, `nx.json`, `package.json`, `eslint/`,
  `clients/`, `protocol/`), shipped as signed desktop builds plus a Node CLI on npm and Homebrew. The desktop shell
  framework was not checked.
- **What adopting it would cost dq-design.** Nothing embeddable. Traycer is an account, a background host process on
  every machine, a cloud sync service, an npm CLI and a data folder under `~/.traycer/`; taking any part of it means a
  network call and a service, which is outside the one-runtime-dependency rule (`TR-D13`) and the checker's no-network
  rule (`CX-D7`). What is worth taking is the shape of the documents and the workflow, not the stack.
- **Units and ids.** A Task (identified by `TRAYCER_EPIC_ID`), the agents inside it, and artifacts of seven kinds — spec,
  ticket, story, review, HTML, canvas or file — nested in a tree under a Task. A spec is a "mini-spec" for one aspect;
  a ticket is the unit of work, and a story groups the artifacts that serve one user journey. Ids are UUIDs for tasks,
  agents, comment threads and comments; an artifact is named by its title and addressed by its folder path, and a link
  to another artifact is a relative path. There is no short human id like `MI-D4`, and nothing cites a ticket from
  source code.
- **Statuses.** Tickets and stories have three: `Todo`, `In Progress`, `Done`, stored in an `index.md` frontmatter field
  as `0`, `1`, `2`. Specs and reviews have no status. There is no blocked, dropped or deferred state.
- **Dependencies and blockers.** Tickets are written "with their dependencies", and `traycer-execute` "orders them into
  batches by dependency" and starts one child agent per ticket. No dependency field is documented (the frontmatter table
  lists `title`, `kind`, `status`, `comments` only), there is no blocked status, and nothing documents a cycle check.
- **Approval and immutability.** Approval is conversational and not recorded: `traycer-ticket-breakdown` "revises the
  set until you approve it", and `traycer-autobuild` asks the user to approve a spec, a grading rubric and a way to
  verify before it starts. Review happens in anchored comment threads with an open/resolved state. Documents are
  deliberately "living documents": no artifact is frozen, and every edit is kept only as a version with its author, from
  which any earlier version can be restored.
- **Where the truth lives.** On the machine, not in the repository: artifacts sit in
  `~/.traycer/epics/<task-id>/artifacts/<artifact-folder>/index.md`, with `.comments/<thread-id>.md` beside them, and
  sync to the Task and to the cloud for collaborators and other devices. Worktrees live under `~/.traycer/worktrees/`.
  A host's copy is only current while the Task is open there. None of this is committed to the repository the code is
  in.
- **How an agent uses it.** It reads artifact files with ordinary file tools (`index.md` plus the hidden comment files),
  or calls the `traycer` CLI, which knows the Task and the calling agent from environment variables and offers `--json`
  on every command. It finds work by being handed a ticket — `traycer-execute` batches the tickets and creates a child
  agent per ticket — or by reading the artifacts tree. It records what it found by writing a new artifact (a folder with
  an `index.md` becomes one), by replying in chat, by messaging another agent, or by resolving a comment thread through
  `traycer comments set-status`; the narrow write surface is deliberate, and any edit to a comment file other than its
  `status:` line is undone. It finishes by setting the ticket to `Done`, either from the status pill or as `status: 2`
  in the file; `traycer-execute` marks the tickets that pass its review and raises a fix-up ticket for small problems.
  The cost per session is one skill invocation plus a few file reads; MCP is not needed.
- **Skills.** The workflow ships as folders with a `SKILL.md` (name, when to use, Markdown instructions), invoked with
  `$` or `/`: `traycer-epic-brief`, `traycer-core-flows`, `traycer-tech-plan`, `traycer-ticket-breakdown`,
  `traycer-execute`, `traycer-implement`, `traycer-review`, `traycer-artifact-critique`, `traycer-changeset-walkthrough`,
  `traycer-autobuild`, `traycer-debate`, `traycer-housekeeping`. The docs are explicit that these are advice, not a
  pipeline: Traycer "doesn't fail a turn when a skill is skipped", and picking the skill yourself is the reliable way to
  run it.

What it checks, and how:

| Check | Traycer |
|---|---|
| Link integrity | none: links between artifacts are relative paths, and no validator is documented; the one dangling case reported is a comment whose anchor text has gone ("Anchor missing"), which keeps the thread and its comments |
| Id uniqueness and gaps | none: ids are UUIDs, and an artifact is a title and a folder |
| Traceability from code and tests | none: a ticket body says "how to verify it", a review artifact cites passages, and `traycer-changeset-walkthrough` lists what still needs verifying, all written by a model; nothing scans source or test names |
| Immutability of accepted decisions | none: there are no decision records; version history preserves old text and can restore it, but nothing refuses an edit |
| Enforcement | model passes only — `traycer-review`, `traycer-artifact-critique`, verification comments graded Critical, Major, Minor or Outdated, with a "re-verify" pass against a "fresh verification"; the batch review inside `traycer-execute`; `traycer host doctor` for the install. No hook, CI step or schema validator for the documents |

## Where it overlaps dq-design

| Concern | Traycer | dq-design |
|---|---|---|
| Unit of work | a ticket artifact under a spec; a story groups related artifacts; all inside a Task | implementation item (`XX-In`) (`MI-D2`) |
| Why the work exists | spec artifacts (brief, core flows, tech plan) written per Task | decisions, questions and changes (`MI-D6`) |
| Ids | UUIDs; artifacts named by title and folder path | subsystem prefix + sequential number, never reused (`MI-D2`) |
| Statuses | Todo, In Progress, Done, stored as `0`, `1`, `2` | todo, blocked, in progress, done, dropped (`MI-D3`) |
| Blockers | ticket dependencies, ordered into batches when executed; no blocked state | `Blocked By`, kept by hand (`MI-D4`) |
| Ready work | `traycer-execute` batches unblocked tickets and starts one child agent per ticket | a `grep` over `Summary:` lines |
| Claiming | optional agent roles (`traycer agent role claim`); tickets assigned to people | |
| Done condition | what the ticket says and how to verify it; an autobuild rubric and evaluator | `Done when:` and `Evidence` (`MI-D5`) |
| Review of finished work | a review artifact and verification comments, by severity | the Coverage table, `Evidence`, and `check` (`MI-D5`) |
| Approval | conversational ("until you approve it"); open comment threads; no record | approved status tags and the approval guard (`CX-D3`) |
| Immutability | version history with authors and restore; every document stays editable | an approved decision may not change in place (`CX-D3`) |
| What needs a person | Home tab, notifications, open comment threads | "Decide next" rankings (`OV-D13`) |
| Storage | `~/.traycer/epics/<task-id>/artifacts/`, synced to the cloud | Markdown in the repository (`MI-D1`) |
| Traceability design to code | none | code and tests cite decision ids (`CS-D8`) |
| Checks | model passes; no validator | finding kinds, `check --strict`, the baseline (`CX-D1`, `CX-D2`) |
| Overview | Artifacts panel, boards, History | `STATUS.md`, the HTML page, JSON (`OV-D1`) |
| Old work | History, version history, Sweep and the housekeeping skill | `history/` folders, registered but not counted (`MI-D1`) |

The difference that matters most: Traycer plans *one Task at a time* and its artifacts live next to the machine that
wrote them, outside the repository; dq-design keeps one tree in the repository where decisions outlive the work that
follows them and code has to cite them. Traycer has no decision, no approval record, no immutability and no validator, so
most of `CX` and all of `CS` have no counterpart. The overlap is the plan, the tickets and the check against the plan —
and the review conversation around the documents.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A review comment that is a file, anchored to a passage.** Traycer copies each comment thread to
   `<artifact>/.comments/<thread-id>.md`: the quoted text, the author, every comment, and one `status:` line that is the
   only part an agent may write. A thread resolves when that line says so, and the app agrees; the anchor is checked, and
   a comment whose text has moved is marked "Anchor missing" rather than lost. In dq-design the same moment — the user
   reads a `*(proposed)*` decision and disagrees with one sentence — has no home: it becomes a chat message (lost at the
   end of the session) or a fabricated question (too heavy). A small file beside the design doc, a `status:` line, a
   finding when the quoted text no longer matches, and a check that an approval is refused while a thread on that
   decision is open, would give the review somewhere to live and would keep the work in the repository. It is a new
   convention and two new finding kinds (`CX-D1`), so it needs its own decision.
2. **A done condition that someone else can score.** Before an autobuild starts, Traycer has the agent write the spec, a
   grading rubric and the way the work will be verified, and the user approves all three; a builder agent and a separate
   evaluator agent then iterate until the rubric passes. dq-design's `Done when:` is a list of observable outcomes, but
   nothing stops the person or agent who wrote the item from being the one who declares it met, and `Evidence` is a list
   of paths. Requiring at least one criterion that a second party can score without reading the work — a command, a test
   name, a number — and an `Evidence` line naming who verified it, fits `check` (it can see a path and a test name
   already) and the existing field (`MI-D5`). A wording change in `docs/conventions.md` and a proposed decision would be
   enough; no new field.
3. **A review that is kept, with severities and an "outdated" state.** Traycer's verification writes comments graded
   Critical, Major, Minor or Outdated, and a "re-verify" pass follows only the old ones while a "fresh" pass starts
   clean. dq-design prints every finding on stderr, keeps the baseline (`CX-D2`), and `check` writes nothing (`TC-D2`), so
   a run leaves no record and nothing says which finding a person looked at and dismissed. A stored review — the findings
   of one run, each with a state — would answer "what did the last review say?" and would let a dismissed finding stay
   dismissed until its subject changes. It changes `TC-D2` and the finding model (`CX-D1`, `CX-D2`), so it is a larger
   candidate than its value suggests, and the model-driven part of Traycer's version does not fit (`CX-D7`).
4. **Many small named steps instead of one long rule page.** Traycer's workflow is a set of skills, each a folder with a
   `SKILL.md` that says what it does and when to use it, so an agent picks the right one from the description. dq-design
   gives the same rules as one long `docs/conventions.md` plus a CLAUDE.md that each project copies by hand. `init`
   (`TC-D3`) could write a handful of named procedures — take the next item, settle a question, record a change, close
   an item — with a one-line "use when" each, and the long page would remain the contract they cite. It fits the
   plain-text model, adds no runtime, and matches the generated-instructions idea already recorded from Beads (`MI-R1`).
5. **One line the agent owns.** Traycer makes the write surface narrow on purpose: an agent may change the `status:`
   line of a comment file and nothing else, and the app undoes the rest; a ticket's state is one pill. In dq-design an
   agent closing an item touches the `Summary:` line, `Evidence`, the Coverage row and its dependents' `Blocked By`, and
   the review of that diff is what catches a wrong edit. Naming the exact set of lines an agent may write when it closes
   an item, and reporting anything else, would make that diff shorter to review and would be the same instinct as the
   approval guard (`CX-D3`) applied to items. A smaller candidate than 1 to 4, and it needs care so it does not block a
   legitimate edit to `Known gaps`.
6. **Claiming, again.** Traycer's optional agent roles (`traycer agent role claim --role <role> --scope <scope>`) let
   agents in one Task see who owns what, alongside assigning tickets to people. That is the collision problem Beads'
   research already raised (`MI-R1`, idea 4), and Traycer adds only the observation that a role can be advisory and
   still useful; it raises no new mechanism for dq-design.

## What does not fit

- **The design outside the repository.** Traycer's artifacts live in `~/.traycer/epics/<task-id>/artifacts/` and sync to
  a cloud service; a host that has not opened the Task can hold a stale copy. dq-design's whole point is that the design
  is Markdown in git, reviewed in the same diffs as the code (`MI-D1`), and a data folder would hide it from review and
  make two machines disagree.
- **The app, the host, the account and the cloud.** A desktop app, a background service per machine, device-code
  sign-in and sync are a service and a network call, against `TR-D13` and `CX-D7`.
- **Model-driven checks as the enforcement.** Review, critique, verification and the autobuild evaluator are all language
  models. dq-design's value is that its checks are deterministic and offline (`CX-D1`, `CX-D2`); a model would make the
  same tree pass on one run and fail on the next.
- **Living documents with no frozen state.** Every Traycer artifact is editable, and history is kept so an edit can be
  undone. dq-design deliberately freezes an approved decision and adds a superseding one instead (`CX-D3`); version
  history answers "what did it say" but not "was this settled".
- **Numeric statuses and title-based ids.** `status: 2` is not readable in a diff and cannot be grepped for work, and an
  artifact renamed by dragging its row silently breaks every relative link to it. dq-design's `Summary:` line and
  permanent ids exist for the opposite reasons (`MI-D2`, `MI-D4`).
- **Six kinds of artifact, canvases, wireframes and HTML pages.** The value is in the documents and the workflow, not in
  the panels; dq-design's four kinds plus changes already say what each document is for (`MI-D2`), and its renderings
  are generated, not authored (`OV-D1`).
- **Worktrees, agent-to-agent messaging and the agent office.** Orchestration of running agents is outside a checker:
  dq-design reads the tree and reports, it does not run work.
- **Severity words on dq-design's findings.** Traycer needs four grades because a person triages its comments by hand.
  dq-design already separates a notice from a finding that fails `--strict`, and a further scale would add a vocabulary
  with nothing to act on it.

## Not verified

- Whether ticket dependencies are a documented field. The pages say tickets are written with dependencies and are
  ordered into batches, but the frontmatter table lists only `title`, `kind`, `status` and `comments`, and the syntax is
  not shown on any page read; the reading treats dependencies as present in behaviour and undocumented in form.
- Whether the ticket-breakdown "approval" is recorded anywhere. No approval field, tag or date is documented on an
  artifact; the reading treats approval as conversational.
- Whether everything the product ships is in the MIT repository: cloud sync, teams, sandbox and mobile are described on
  the site and in the docs, and no page says which of them is server-side and closed. The licence text itself was read
  only through the repository's licence summary, not line by line.
- The desktop framework and the exact implementation language split (the monorepo is TypeScript/JavaScript with Bun and
  Nx; the shell was not checked).
- Whether artifacts can ever be committed to the repository. The docs place them in the data folder and describe export
  as Markdown or PDF, not as a git-tracked mode.
- The dates behind the release history: the changelog lists a `v2.0.0` entry above the latest GitHub release read
  (`desktop-v1.5.4`, 2026-11-13), and which is newer, or whether 2.0 had shipped at the time of reading, was not
  established. The `v1.0.0` first-release entry carries no date in the page read.
- How much of the retired extension's behaviour survives in Desktop. The extension's `Phases`, `Verification` and `Epic`
  pages still describe categories, modes and handoffs that no Desktop page mentions; they are used here for the
  verification vocabulary and the phase idea, and may describe a product that is no longer sold.
- The star, fork, issue and pull-request counts are a snapshot of the repository at the time of reading.

## Sources

- https://traycer.ai/ (home page, pricing, FAQ; canonical URL, read 2026-12-07)
- https://docs.traycer.ai/ and https://docs.traycer.ai/llms.txt (the documentation index)
- https://docs.traycer.ai/guides/plan-a-feature.md, `/guides/review-agent-changes.md`
- https://docs.traycer.ai/concepts/artifact-workflow.md, `/concepts/agent-to-agent.md`
- https://docs.traycer.ai/panels/artifacts.md, `/panels/artifacts/editing.md`, `/panels/comments.md`
- https://docs.traycer.ai/cli/commands.md, `/settings/providers/skills.md`, `/changelog.md`
- https://docs.traycer.ai/extension/tasks/index.md, `/extension/tasks/phases.md`, `/extension/tasks/verification.md`,
  `/extension/tasks/epic.md` (the retired extension)
- https://github.com/traycerai/traycer (README, `LICENSE`, release and repository metadata)
- https://github.com/traycerai/traycer/releases/tag/desktop-v1.5.4
