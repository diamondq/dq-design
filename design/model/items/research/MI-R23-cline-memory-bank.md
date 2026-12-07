# MI-R23 What dq-design can learn from Cline Memory Bank

Findings for `XX-Rn`, gathered on 2026-12-07 from Cline's documentation page for Memory Bank, its source file in the
`cline/cline` repository, and the Cline blog post that introduced it (sources at the end). Nothing here is decided: each
idea is only a candidate, and none has become a change. The item belongs to `MI` because what Memory Bank carries
between sessions is the state of the work — what is being done now, what is left, what was learned — which is what an
implementation item and its `Summary:` record; it has no ids, statuses or approval of its own to compare with the
decision subsystem.

## What Cline Memory Bank is

Memory Bank is not a product and not a feature of Cline. Cline's blog calls it "a community-created custom instruction
set", and the repository holds the documentation page (`docs/best-practices/memory-bank.mdx`) with no code behind it. A
project copies a block of instructions into `.clinerules/memory-bank.md` (or into its global Cline instructions); the
block tells the agent, in the first person, that its memory resets between sessions, that it MUST read all memory-bank
files at the start of every task, and that it creates them if they are missing. The value is the convention and the file
taxonomy, not the tool.

- **The files.** Six core files, in a hierarchy, all Markdown: `projectbrief.md` (scope, requirements, goals, the
  foundation of the others), `productContext.md` (why the project exists), `systemPatterns.md` (architecture, "key
  technical decisions", patterns, component relationships), `techContext.md` (stack, setup, constraints, dependencies),
  `activeContext.md` (current focus, recent changes, next steps, active decisions, learnings; "updates most frequently")
  and `progress.md` (what works, what is left, current status, known issues, "evolution of project decisions"). More
  files and folders may be added for feature docs, integration specs, API docs, test strategy and deployment.
- **What it models.** Nothing with structure. There are no ids, no status field, no owner, no dependency, no blocker, no
  priority and no link type; a decision is a sentence under a heading in `systemPatterns.md`, progress is prose in
  `progress.md`. The only order is the hierarchy: the brief is the parent of everything, product, system and tech
  contexts feed `activeContext`, which feeds `progress`.
- **Approval and immutability.** Absent. Nothing marks a decision as accepted, nothing stops an edit, and the nearest
  thing to a history is `progress.md`'s "evolution of project decisions", which the agent is asked to keep current.
- **Storage.** The project's own repository, in Markdown, reviewed in diffs like any other file. No database, service,
  network call or MCP server is involved.
- **Agents.** Three phrases, not commands: "initialize memory bank" (create the files), "update memory bank" (review and
  update ALL files) and "follow your custom instructions" (read the files and continue). The rules fire at the start of
  every task, after significant changes, and when the user asks for an update. Two sessions in one repository have no
  way to claim a file or know about each other; last writer wins.
- **What it checks.** Nothing. There is no validator, hook, CI step or linter; enforcement is the instruction text and
  the model's willingness to obey it. No id uniqueness, no link integrity, no traceability from code or tests, no
  approval guard.
- **Licence and maturity.** The repository is Apache-2.0 and belongs to Cline, so the convention inherits that licence;
  it has no version of its own. The idea was published on Cline's blog on 2025-02-06 by Nick Baumann as a community
  instruction set. The docs page was removed at some point and "added back" in commit `47f6d00` on 2026-05-18, so its
  standing as a current recommendation has wobbled. Cline itself is TypeScript, about 72k stars and 1.9k open issues,
  and the repository was pushed to on the day of reading.
- **Cost to adopt.** One rules file, six Markdown files, and the tokens to read them at the start of every task; no
  dependency (`TR-D13` is untouched), no build step, no network.
- **How it is set up.** Cline Rules are read from `.clinerules/` or `.cline/rules/` in the project (or a global folder);
  rules can be unconditional or conditional on the files being edited (`docs.cline.bot/customization/cline-rules`).

## Where it overlaps dq-design

| Concern | Cline Memory Bank | dq-design |
|---|---|---|
| What is recorded | six fixed files: brief, product, system, tech, active, progress | four kinds of item plus changes, each with a status (`MI-D2`) |
| Current focus | `activeContext.md`, hand-edited, updated most often | an item's `in progress` status and `Blocked By` (`MI-D4`); no "what I am doing now" field |
| Progress | `progress.md`: what works, what is left, known issues | `Summary`, `Evidence` and the Coverage table (`MI-D4`) |
| Decisions | prose under "key technical decisions" and "evolution of project decisions" | decisions with ids, statuses and a guard (`CX-D3`) |
| Ids | absent | subsystem prefix and sequential number (`MI-D2`) |
| Work found along the way | no place for it; the agent appends to `activeContext.md` | `Spawned:` on a change (`MI-D6`) |
| Storage and grammar | Markdown in the repository, no schema | Markdown in the repository, parsed by a fixed grammar (`MI-D5`) |
| Overview | absent; the hierarchy is the only index | `STATUS.md`, the HTML page and JSON from one model (`OV-D1`) |
| Checks | none; the instructions are the only enforcement | `check --strict`, the findings ratchet, the approval guard (`CX-D3`) |
| Code and tests citing the design | absent | ids cited in source and tests (`CS-D8`) |
| Session instructions | `.clinerules/memory-bank.md`, versioned with the project | `CLAUDE.md` and `docs/conventions.md`, copied by hand; `init` writes only a starter tree (`TC-D3`) |

The difference that matters most: Memory Bank is memory for the agent, not a record of the design. Everything in it is
true because the agent last wrote it that way, while dq-design's files are parsed and checked, and a person reviews them
in a diff. The overlap is the work-state half — what is happening, what is left, what was learned — plus the rules file
that makes an agent read the docs at all. There Memory Bank asks for less structure but expects the agent to do more by
hand.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A current-focus file that is not the generated overview.** `STATUS.md` is generated (`OV-D1`) and holds nothing
   taken from git (`OV-D18`), so it shows the whole tree rather than the one thread being pulled; a session that opens
   an unfamiliar worktree has to reconstruct what the last one was doing. Memory Bank's `activeContext.md` is the file
   read first and written last, and its docs say it changes more often than any other. The dq-design equivalent could be
   a short hand-written `design/ACTIVE.md` naming the item, the branch and the next step, with every id in it required
   to exist (the check `OV-D11` already makes for rendered copies) and a finding when it names an item that is `done`.
   A hand-written file that repeats item state can drift, and that finding is the price. Adding a page or a field needs
   a decision, under `OV` if it is a page and under `MI` if it is a field; either is a new mechanism today.
2. **A staleness finding for work left `in progress`.** Memory Bank's one real rule is "update `activeContext` after
   each session", prompted by prose only. dq-design's `check` covers consistency, not age: an item can say `in progress`
   for months. `git.py` already reads last-change and blame times for the approval guard, so a finding that reports an
   item marked `in progress` whose files have not changed in N days is cheap, and it would surface abandoned work when
   several sessions share a repository. It is a new finding kind, off by default and a minor release (`TR-D5`), recorded
   in `CHANGELOG.md`. It needs a decision on the threshold and on which files count.
3. **A written "stopping" step in the working rules.** `CLAUDE.md` says what to change when an item finishes; nothing
   says what to record when a session stops half-way — what was learned, what the next step is, what still blocks. That
   is the moment Memory Bank's "update memory bank (MUST review ALL files)" is for, minus the review-all part. A short
   paragraph in `docs/conventions.md`, or in the generated rules snippet (`TC-D3`), would cover it; if idea 1 is taken
   up, the same paragraph tells the session to update that file. Low risk, documentation only.
4. **Rules that activate by path.** Cline can apply a rule only when working with particular files (its "conditional
   rules"). dq-design's working rules are always on, so every session carries the full workflow even when it is editing
   code. dq-design does not ship rules — only the tree and a snippet — so this is a suggestion for that snippet: the
   design rules apply when `design/` is being edited. Fit is low because it depends on the host agent's rules feature,
   not on dq-design.

## What does not fit

- **The six-file taxonomy.** It is a generic project description (brief, product, tech, architecture, status) with no
  ids or statuses. Adopting it would duplicate `design/README.md`, the subsystem `design.md` files and `STATUS.md`, and
  leave two places to update for every change.
- **Prose decisions under "key technical decisions".** dq-design's decisions need ids so that code and tests can cite
  them and so that approval can be guarded (`CX-D3`); a paragraph a reader has to interpret does neither.
- **"Read ALL files at every task."** The per-subsystem Reading list (`MI-D5`) exists so an agent reads what its work
  needs. Reading the whole tree at every session is the context cost dq-design deliberately avoids, and it grows with
  the project, which is the opposite of what a short entry point should do.
- **Convention-only enforcement.** The docs page itself calls Memory Bank "a documentation methodology"; nothing checks
  that a file is current. dq-design's advantage is that its checks do not depend on the agent's discipline, and that is
  not worth trading for a lighter convention.
- **A memory that resets.** The first-person framing is a good prompt for writing self-contained notes, but dq-design's
  readers include a person reviewing a pull request; rules written only to the agent age badly.
- **Creating files when they are missing.** `init` already writes a tree (`TC-D3`). An agent told to create whatever is
  missing would as easily invent a second design folder as fill a gap.

## Not verified

- No release or version for Memory Bank, because it has none: the reading covered the docs page, its source file, the
  rules page and the blog post, not a changelog or an adoption survey.
- The page's standing: it was removed and re-added in May 2026 (commit `47f6d00`); whether the version now on the site
  is what projects actually use is unknown.
- The folder name. The docs page and the blog say `memory-bank/`; C18 and some community write-ups say `.memory-bank/`;
  the custom instructions never name a path at all. I used `memory-bank/` because the docs and the blog agree, and noted
  the difference rather than choosing a winner.
- The file list is not stable. Community variants use five files, hyphenated names (`project-brief.md`,
  `active-context.md`) and sometimes no `progress.md`; the six described above are the docs page's.
- Whether Cline enforces the rule text at all — whether a task can start without the files being read. The docs ask; no
  mechanism was found that makes it happen.
- The context cost of six files per task, and how the convention behaves in a repository with a long history. No
  measurement was found.
- The blog's date (2025-02-06) and author (Nick Baumann) come from the page itself; the docs page carries no author.
- The docs site is served from the repository's `docs/` folder (its configuration names that folder as the source), and
  the page and the `.mdx` matched on the day of reading, so the two do not disagree with each other. The disagreements
  are between those two and C18's `.memory-bank/` naming, and between them and the community variants.

## Sources

- https://docs.cline.bot/best-practices/memory-bank (read 2026-12-07)
- https://github.com/cline/cline, `docs/best-practices/memory-bank.mdx` and the same text on the docs site; repository
  metadata, file tree and commit history through the GitHub API (read 2026-12-07)
- https://cline.bot/blog/memory-bank-how-to-make-cline-an-ai-agent-that-never-forgets ("community-created custom
  instruction set", published 2025-02-06)
- https://docs.cline.bot/customization/cline-rules (rule locations, conditional rules)
- https://docs.cline.bot/features/auto-compact (the context-management backdrop the page refers to)
