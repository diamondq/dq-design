# dq-design: AI Usage Guide

`dq-design` manages a project's design tree: decisions, questions, research topics, implementation items, and changes, with generated overviews (HTML, Markdown, JSON) and cross-file consistency checks.

## Starting point

Start at `<docs>/README.md`, which names the layers and subsystems (each with its id prefix and folder) that the overview, id prefixes and checks are built on (`dq-design skill --reference readme-format.md` has the grammar), and run `dq-design ready --next --ai` for what is next.
- Files under `[layout] history_dir` (`history/`) are registered but not counted, and a reference to an id found only there is reported.
- A superseded decision's body may sit in `archive.md` next to its `design.md`, with a one-line stub (`Archived: see archive.md.`) left in `design.md`. The stub is the decision; read it through `show` and `ready`, which print a superseded decision as its first line only (`--history` prints the whole text), and do not open `archive.md` unless the user asks. When you supersede a decision, run `dq-design archive` in the same step (it moves the body and leaves the stub), and leave the diff for the user to review before any commit. Before you supersede or consolidate decisions (a new decision whose tag says `supersedes`), run `dq-design skill --consolidate` and follow it: it holds the whole procedure, including `dq-design consolidate <new id>`.
- A project may record its own rules, such as which installation to run, in its own `CLAUDE.md`.

## Item types

Three names: an **item** is any record (a decision, question, research topic, implementation item, change or goal); a **design record item** is a decision, question or research topic; an **implementation item** is a unit of work in an `implementation.md`.

Pick the type by what you have. Each starts in the status shown (the words are fixed; `conventions.md` lists the others of each kind, and the checks reject a wrong one). The first line of a decision, question or research topic is exactly `- **XX-Dn** *(word; clause)* text`: one word, then clauses after `; ` (`done; by XX-Dn`, `blocked; by XX-In`), and nothing else in the tag. A line that breaks it is `tag-malformed` or `design-record-malformed`.
- **Decision** (`-D<n>`): something settled about behaviour. In `<docs>/<layer>/<subsystem>/design.md`. Starts `*(proposed)*`; only the user approves it. It holds the rule and may wrap over several lines; several points are one numbered list; the reasons go in `rationale/<id>.md`, which you do not open unless asked. Details in `decisions.md`. Start the text of a decision, question or research topic with a title: a few words that name the rule, in bold, ending in a full stop inside the bold, 80 characters at most, alone on the first line, then the text from the next line, indented two spaces (`**One instance.**`, then `  The service refuses to start twice.`); `list`, `show` and `ready` print it.
- **Question** (`-Q<n>`): a choice not yet made, with no answer you can recommend. In `design.md`. Starts `*(todo)*`; a question is done by a decision the user approves (`*(done; by XX-Dn)*`).
- **Research topic** (`-R<n>`): fact-finding, not a choice. In `design.md`, with the findings in `research/<id>-<slug>.md`. Starts `*(todo)*`.
- **Implementation item** (`-I<n>`): a unit of work, a `###` heading in `<docs>/<layer>/<subsystem>/implementation.md`. Starts `todo`.
- **Change** (`P-C12`): an idea or request recorded for later or still to be worked out, one file in `<docs>/<changes>/<year>/<id>-<slug>.md` (indexed by the generated `<docs>/changes.md`). Starts `open`; it is accepted when the user asks you to take it on.
- **Goal** (`P-G1`): an outcome to finish, which names only its end points. One file in `<docs>/<goals>/<id>-<slug>.md`. Starts `planned`; only the user marks it `done`.

A decision, question or research topic that waits on other items (of any kind) takes the word `blocked` in place of its first state: `*(blocked; by XX-In, XX-Rn)*`; a change is `Status: blocked; by XX-In` (its Summary line, fields and heading are closed too; `folded into` is `superseded; by P-Cn`, and `dq-design migrate tags` rewrites the old spellings). `ready` follows the blockers. When the last one is finished, change the tag back to `proposed` (a decision), `todo` (a question or research topic) or `open` (a change). A record the user put off on purpose is `*(deferred)*`, or `*(deferred; until XX-Qn)*` (a change `Status: deferred; until P-Cn`) to name what brings it back: it does not wait, so write `blocked; by` for one that waits and `deferred; until` for one put off, and `ready` lists a deferred record whose named records are no longer deferred under `revisit`. A change does not count a deferred record in its `Spawned:`.

Load a bundled reference when its line applies, and not before:
- Before writing, shortening, superseding or modifying a decision, settling a question, recording a change or taking one on, load `dq-design skill --reference decisions.md`.
- Before running `dq-design init`, or when `init` prints open questions, load `dq-design skill --reference init.md`.
- For the full contract (status tags, `implementation.md`, changes, manual pages, code traceability, baseline ratchet), load `dq-design skill --reference conventions.md` (`--section <heading>` for one part).
- Before consolidating decisions (a new decision that supersedes several), load `dq-design skill --reference consolidating.md` (the same text as `dq-design skill --consolidate`).
- For the file-by-file parser reference (required vs. expected vs. optional fields), load `dq-design skill --reference model-files.md`.
- For layer headings, subsystem tables and Mermaid diagram grammar, load `dq-design skill --reference readme-format.md`.
- To adopt `dq-design` in an existing repository (the end-to-end workflow and conversion gotchas), or to move a project whose tags are in an older spelling (`dq-design migrate tags`), load `dq-design skill --reference migrate.md`.

## Rules that must never be broken

- **IDs are permanent.** Every decision, question, research topic and implementation item (see "Item types") carries the prefix of its subsystem from `<docs>/README.md`. When adding a new subsystem to `<docs>/README.md`, name its prefix `<L><S>-` (its parent layer's single capital letter followed by one or two letters for the subsystem, e.g. `PX-` under `## P: Platform`; a mismatch is reported as `prefix-layer`). Give a new item the next number in its subsystem; never renumber, reuse, or delete one (retire it with a status). Every decision, question, and research topic starts with a status tag (`*(proposed)*`, `*(approved)*`, `*(todo)*`, `*(done; by XX-Dn)*`, ...).
{{if.ids}}
- **Take every new number from `next-id`.** Run `dq-design next-id <series>` (a series is a prefix with its kind letter: `XX-D` decision, `XX-Q` question, `XX-R` research topic, `XX-I` implementation item, and the project's change and goal series, such as `P-C` and `P-G`) for each new decision, question, research topic, implementation item, change or goal. Take all the numbers of a change in one call: `dq-design next-id TC-D:3 TC-I:2 P-C` (`SERIES:COUNT`, count 1 by default, at most 100 numbers in all) prints one id per line and reserves them, so no other worktree or machine takes them. Never look through the files for the next number (`dq-design skill --reference conventions.md --section "Numbering a new record"`). If `next-id` fails (exit 1, for example with no network), wait until the remote can be reached, or ask the user; never number the record by looking at the tree. `check` and `build` report an id that `next-id` did not reserve (`id-unreserved`).
- **Only the user approves.** Write `*(approved)*` (it has no date; git holds it) only for a decision the user just made in this conversation; never promote a `*(proposed)*` decision on your own; never edit, delete, or reopen an approved decision (add a new decision that supersedes it; the one exception is the revision in `decisions.md`). `build --strict` reports approval-guard violations, and **an agent must never set the approval-guard bypass environment variable** (`[approval] bypass_env`, here `{{setting.bypass-env}}`).
- **Put the open questions of `init` to the user, never answer them yourself.** A default is not an answer.

## Implementing the design

1. **Start from `dq-design show <id> [<id>...]`** (at least one id; pass several in one call; an implementation item also prints the decisions it covers), not grep, sed or the whole design.
   **Before you write a decision, run `dq-design list --subsystem XX`** (one line per live record, sorted by id; add `--kind decision|question|research|implementation|change|goal` or `--status <word>`; `--history` adds the superseded and dropped ones; `list` alone prints counts, `--all` every record). Read it to find the decision to modify or supersede instead of writing a duplicate, then `show` the ones that matter.
   **To find out whether the design already settles a point, run `dq-design search <term>...`** (case-insensitive substrings, any of several terms, a quoted phrase is one term; `--kind`, `--subsystem XX`, `--status <word>`, `--history`, `--findings`, `--word`, `--limit N`), and `dq-design search <id>` for the record that defines an id and every record that cites it. Never `grep`, `ls` or `cat` the design for this.
2. **Never invent design decisions in code.** If the design is unclear, wrong or missing something, record **one** of these in `design.md`, never both for the same gap: a `*(proposed)*` decision when you can say what you think the answer should be (the proposal is the request for approval, so add no question asking for it), or an open question when you cannot recommend an answer (it needs facts or a preference only the user has). Put its id in the implementation item's `Blocked By` and stop that implementation item. Never record a departure from the design in `implementation.md` (it has no "Deviations" section), and never mark an implementation item `done` while a proposed decision stands behind it.
3. **Every implementation item has one single-line `Summary:` directly under its `###` heading:**
   `Summary: <id> Status: <todo|blocked|in progress|done|dropped> Blocked By: <ids, comma-separated> Desc: <short outcome>`
   The heading, the line and the fields are closed (`implementation-malformed`): one space between the parts, a bare status word, an ids list separated by `, ` or ` and ` (empty is empty, never `none` or `nothing`, no final period; the one exception is `Covers: none (<reason>)` for an implementation item that covers no decision on purpose), the field names `Covers`, `Deliverables`, `Done when`, `Implementation Item Dependencies`, `Builds On`, `Evidence`, `Known gaps` and `Manual` only, each once. `dq-design migrate tags` fixes the mechanical cases of an old repository and lists the rest.
   `Blocked By` is empty for `todo`, `done`, and `dropped`, and non-empty for `blocked`. `Implementation Item Dependencies` is the permanent record of what an implementation item is built on and is not edited when those implementation items finish. The fields differ: `Covers:` takes the decisions the implementation item implements, each with the points it takes when it takes part (`CX-D20 (2, 3)`; a bare id is the whole decision, and the same `(points)` form goes in `modifies`, `see` and `Builds On:`, and `on (points)` in `modified by`; what part an implementation item takes is also said in its `Done when` bullets), `Blocked By` the ids that are unfinished and in the way, `Implementation Item Dependencies` the implementation items it is built on, and `Builds On` any other id (of any kind) it rests on without waiting for it; `Builds On` blocks nothing.
4. **Find work with `dq-design ready` (do not rely on memory):**
   - What is next: `dq-design ready --next --ai`, or `dq-design ready --next --ai --target P-C19` for an assigned id
   - An overview, blocked or waiting items, or an open change to pick: `dq-design ready --ai`
   - `dq-design ready --help` lists the other views.
{{if.claims}}
   - An item marked `held by <who> since <date>` is claimed by someone else, and `--next` and `--ai` skip it. Claim what you start on (a change, a research topic or an implementation item) with `dq-design claim <id>` and `dq-design release <id>` when it is done; a refused claim means someone holds it, so take the next ready id (`dq-design skill --reference conventions.md --section "Claiming an item"`).
5. **Write code, tests, and docs together.** Cite the decision ID in code comments and name tests after the decision (default: `<prefix>_d<n>_*`, optionally with `test_`). Update a referenced manual page's `<!-- {{setting.covers}}: ... -->` comment if `[checks] manual` is on.
6. **Update status and unblock dependents in the same change.** When you finish an implementation item, settle a question, or record the user's approval of a decision:
   - Update the implementation item's `Summary`, `Evidence`, header `*Status:*`, and `Coverage` table.
   - Run `dq-design search <id>` for every record of any kind (implementation item, change, decision, question, research topic) whose `Blocked By` or `blocked; by` names it, and remove the id. When nothing is left, an implementation item becomes `todo`, a decision `proposed`, a question or research topic `todo`, and a change `open` (always `open`, never the status it had before it was blocked).

## Verification before committing

Run this from the repository root (it must be clean). It regenerates the overview pages (`STATUS.md`, the changes index, the HTML) and then checks everything:
```text
dq-design build --strict
```
- To publish the overview from CI: `dq-design build --site <dir>` writes the HTML as one folder a static host serves (it writes nothing else), and `dq-design init --ci github [--public] [--force]` writes the GitHub workflow that checks, builds and uploads it (`--public` also deploys to Pages). The manual page `ci-publishing.md` has GitLab, Azure DevOps and Jenkins.
- Never pass `--allow-new` to `baseline update`: the baseline only shrinks. Fix new findings instead of baselining them.
- When `build --strict` finishes with no new findings, its last line starts with `Next:` and says what comes next in the whole repository (implement an implementation item, or what the user must settle, answer or close). What you do with it depends on what the user asked:
  - **Implement a change or a goal:** run `dq-design skill --implement` and follow it.
{{if.commit-per-implementation-item}}
  - **Committing in an implement run.** `[work] commit_per_implementation_item` is on in this project, so the run does not ask whether to commit: the parent commits the changed files that are clearly related to the run before each implementation item and commits each finished implementation item, and stops to ask the user about any other changed file. Run `dq-design start-work <id> --commit no` to turn this off for one run. It allows no commit outside an implement run.
  - **Keep implementing** (or implement everything that is ready): follow the `Next:` line implementation item by implementation item without asking. Stop when it says the user must act, and tell the user.
  - **One implementation item, or talk about decisions, questions, research or the like:** do not start the next implementation item. Tell the user what the line says and ask whether to take it.
- Keep LF line endings in all design and text files.
