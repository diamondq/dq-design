# dq-design: AI Usage Guide

`dq-design` manages a project's design tree: decisions, questions, research topics, implementation items, and changes, with generated overviews (HTML, Markdown, JSON) and cross-file consistency checks.

## Starting point

Start at `<docs>/README.md`, which names the layers and subsystems (each with its id prefix and folder) that the overview, the id prefixes and the checks are built on (`dq-design skill --reference readme-format.md` has the grammar), and run `dq-design ready --ai` for what is next.
- Files under `[layout] history_dir` (`history/`) are registered but not counted, and a reference to an id found only there is reported.
- A project may record its own rules, such as which installation of the tool to run, in its own `CLAUDE.md`.
- Decisions, questions and research topics live in `<docs>/<layer>/<subsystem>/design.md`.
- Implementation items live in `<docs>/<layer>/<subsystem>/implementation.md`.
- Ideas and requests live in `<docs>/<changes>/<year>/<id>-<slug>.md` (indexed by the generated `<docs>/changes.md`).

For deeper reference on exact grammar and checks, load one of the bundled references on demand:
- `dq-design skill --reference conventions.md` — full contract: status tags, `implementation.md`, changes, manual pages, code traceability, baseline ratchet.
- `dq-design skill --reference model-files.md` — file-by-file parser reference (required vs. expected vs. optional fields).
- `dq-design skill --reference readme-format.md` — layer headings, subsystem tables, and Mermaid diagram grammar.
- `dq-design skill --reference migrate.md` — end-to-end workflow and conversion gotchas for adopting `dq-design` in an existing repository.

## Working with the design

- **A change records an idea, not every piece of work.** An idea or request the user wants recorded for later, or one that still needs working out, becomes `<docs>/<changes>/<year>/<id>-<slug>.md` (next project change number, status `open`, a `Created:` date matching the year folder, and a `Scope:` of `project`, a layer letter, or a subsystem prefix). `Spawned:` names every question, decision, research topic, or implementation item that answers the change—including pre-existing implementation items that already cover part of it, which may be listed while the change is still `open`. When taken on, it becomes `accepted` (with `Spawned:` non-empty); it is `done` only when everything in `Spawned:` is finished, with an `Outcome:`. When the user asks directly for a specific decision or implementation, write the decision and the implementation item without a change.
- **IDs are permanent.** Every decision (`-D<n>`), question (`-Q<n>`), research topic (`-R<n>`), and implementation item (`-I<n>`) carries the prefix of its subsystem from `<docs>/README.md`. When adding a new subsystem to `<docs>/README.md`, name its prefix `<L><S>-` (its parent layer's single capital letter followed by one or two letters for the subsystem, e.g. `PX-` under `## P: Platform`; a mismatch is reported as `prefix-layer`). Give a new item the next number in its subsystem; never renumber, reuse, or delete one (retire it with a status). Every decision, question, and research topic starts with a status tag (`*(proposed)*`, `*(approved DATE)*`, `*(open)*`, `*(settled by XX-Dn)*`, ...).
- **Only the user approves.** Write `*(approved YYYY-MM-DD)*` (today's date) only for a decision the user just made in this conversation; never promote a `*(proposed)*` decision on your own; never edit, delete, or reopen an approved decision (add a new decision that supersedes it; the one exception is the revision below). `build --strict` reports approval-guard violations, and **an agent must never set the approval-guard bypass environment variable** (`[approval] bypass_env`, default `DQ_DESIGN_ALLOW_APPROVED_EDIT`).
- **When you supersede a decision**, review every decision that cites it, and search for decisions that depend on it without citing it. A decision whose own rule would change is superseded too, and the decisions citing it are reviewed the same way. An approved decision that only needs its citation corrected (`cites-superseded`) may be revised, only with the user's approval: show them the new text, and once they approve, make the edit so that it cites the new decision and says which one that supersedes, and add `; revised YYYY-MM-DD` (today's date) to its tag.
- **When a new decision changes part of an approved one** (it replaces, extends or amends part of it, and the rest of the old one stands), put `modifies XX-Dn` in the new decision's tag (`*(approved YYYY-MM-DD; modifies XX-Dn)*`), not only a sentence in its text. The approved decision then gains `modified by <new id>` in its tag, a tag-only edit, which the user approves (`*(approved YYYY-MM-DD; modified by XX-Dm)*`). Both decisions stay `approved`; several ids are separated by commas.
- **When the user settles a question**, add a decision to the owning subsystem's `design.md` tagged `*(approved YYYY-MM-DD; settles XX-Qn)*`, and change the question's tag to `*(settled by XX-Dn)*`.

## Taking on a change

When the user asks you to implement, accept or work on a change (such as `P-C28`), follow these steps in order:

1. **Accept the change.** Set its status to `accepted`.
2. **Put every open question to the user, and wait.** Ask each one in the change's `## Questions to settle when accepted` section. Never answer one yourself and never start coding before the user has answered. Tag each answered question `*(settled by <id>)*` with the decision, implementation item or question that settles it.
3. **Record the decisions and items.** Write each decision the user made (the user approves it; see "Only the user approves") and each implementation item, and list them all in `Spawned:` (`build --strict` reports an `accepted` or `done` change that names nothing there).
4. **Ask whether to commit the acceptance** (the change set to `accepted`, the answered questions, the recorded decisions and implementation items), only when the change is accepted without being implemented. If the user's prompt explicitly says to commit, commit without asking. Otherwise commit only when the user answers yes. The commit message is the user's to approve. When the change is also to be implemented, skip this step: the workflow of step 5 has its own question about committing.
5. **Implement** the implementation items: run `dq-design skill --implement` and follow it.
6. **Mark the change `done` last,** once everything in `Spawned:` is finished, with an `Outcome:`. A `done` change's question tags must name an approved decision, a `done` item or a settled question.

## Implementing the design

1. **Start from the subsystem's `implementation.md`** (its Seams, then the decisions the next implementation item covers), not from the whole design.
2. **Never invent design decisions in code.** If the design is unclear, wrong or missing something, record **one** of these in `design.md`, never both for the same gap: a `*(proposed)*` decision when you can say what you think the answer should be (the proposal is the request for approval, so add no question asking for it), or an open question when you cannot recommend an answer (it needs facts or a preference only the user has). Put its id in the implementation item's `Blocked By` and stop that item. Never record a departure from the design in `implementation.md` (it has no "Deviations" section), and never mark an implementation item `done` while a proposed decision stands behind it.
3. **Every implementation item has one single-line `Summary:` directly under its `###` heading:**
   `Summary: <id> Status: <todo|blocked|in progress|done|dropped> Blocked By: <ids, comma-separated> Desc: <short outcome>`
   `Blocked By` is empty for `todo`, `done`, and `dropped`, and non-empty for `blocked`. `Implementation Item Dependencies` is the permanent record of what an implementation item is built on and is not edited when those implementation items finish. The fields differ: `Covers:` takes the decisions the implementation item implements, `Blocked By` the ids that are unfinished and in the way, `Implementation Item Dependencies` the implementation items it is built on, and `Builds On` any other id (of any kind) it rests on without waiting for it; `Builds On` blocks nothing.
4. **Find work with `dq-design ready` (do not rely on memory):**
   - What is next: `dq-design ready --ai` (one `AI Guidance:` instruction, then the ready, blocked and waiting items and open changes)
   - Progress toward a change or implementation item: `dq-design ready --ai --target P-C19`
   - `dq-design ready --help` lists the other views, for the rare case.
5. **Write code, tests, and docs together.** Cite the decision ID in code comments and name tests after the decision (default: `<prefix>_d<n>_*`, optionally with `test_`). Update any referenced manual page's `<!-- covers: ... -->` comment if `[checks] manual` is enabled.
6. **Update status and unblock dependents in the same change.** When you finish an implementation item, settle a question, or record the user's approval of a decision:
   - Update the implementation item's `Summary`, `Evidence`, header `*Status:*`, and `Coverage` table.
   - Grep for every implementation item whose `Blocked By` names it, remove the entry, and change `blocked` to `todo` when `Blocked By` becomes empty.

## Verification before committing

Run this from the repository root (it must be clean). It regenerates the overview pages (`STATUS.md`, the changes index, the HTML) and then checks everything:
```text
dq-design build --strict
```
- Never pass `--allow-new` to `baseline update`: the baseline only shrinks. Fix new findings instead of baselining them.
- When `build --strict` finishes with no new findings, its last line starts with `Next:` and says what comes next in the whole repository (implement an implementation item, or what the user must settle, answer or close). What you do with it depends on what the user asked:
  - **Implement a change or a goal:** run `dq-design skill --implement` and follow it.
  - **Keep implementing** (or implement everything that is ready): follow the `Next:` line item by item without asking. Stop when it says the user must act, and tell the user.
  - **One implementation item, or talk about decisions, questions, research or the like:** do not start the next implementation item. Tell the user what the line says and ask whether to take it.
- `dq-design init` sets up a new project by asking questions (`TC-D32`). Each run reads the answers given as options (`--name`, `--docs`, `--layer`, `--layer-name`, `--subsystem`, `--subsystem-name`, `--install-for`, `--instruction-file`, `--hooks` or `--no-hooks`, `--agent-hooks` or `--no-agent-hooks`) and the answers the project already holds (its files, then the `[init]` table of `dq-design.toml`, where `init` stores every answer); while any is missing it writes nothing, prints the questions still open and exits 2. Put those questions to the user, never answer them yourself, and run `init` again with the answers added. A default is not an answer. `--yes` takes the default for the questions with no answer yet, and `--json` prints the open questions as data. In a project that has been through `init`, run it again to be asked only what is new (a question a newer release added); an option on the command line overrides the stored answer and is reported. When every answer is found, `init` writes the project and exits 0, but only when an AI agent runs it (`TC-D31`): any other caller gets a message to run `init` from its AI agent and the full command with every answer plus `--force-human`, exits 1 and writes nothing. `--force-human` skips that test (for a person, a script or CI) and does not skip the questions. `init` leaves out the example change when the project already has changes, the example design layer when it already has design documents, and the instruction section when the instruction file already has the markers or names the `dq-design` skill (`TC-D33`); it says so in one line. It also adds `dq-design.local.toml`, the settings of one machine (`MC-D8`), to `.gitignore` unless git already ignores it (`TC-D34`).
- `dq-design init --agent-hooks` writes hooks for Claude Code, OpenCode and Antigravity (those named in `--install-for`) that run `notify` when the agent has waited 60 seconds for the user; they are project files to commit, and what a file already holds is kept (`TC-D55`).
- `dq-design init --hooks` writes a git pre-commit hook (`.githooks/pre-commit`) that runs `check --strict` when design files are staged; enable it once per clone with `git config core.hooksPath .githooks`.
- Keep LF line endings in all design and text files.
