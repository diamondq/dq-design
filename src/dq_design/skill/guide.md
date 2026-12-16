# dq-design: AI Usage Guide

`dq-design` manages a project's design tree: decisions, questions, research topics, implementation items, and changes, with generated overviews (HTML, Markdown, JSON) and cross-file consistency checks.

## Starting point

Start at `<docs>/README.md`, which names the layers and subsystems (each with its id prefix and folder) that the overview, the id prefixes and the checks are built on (`dq-design skill --reference readme-format.md` has the grammar), and run `dq-design ready --ai` for what is next.
- Files under `[layout] history_dir` (`history/`) are registered but not counted, and a reference to an id found only there is reported.
- A project may record its own rules, such as which installation of the tool to run, in its own `CLAUDE.md`.
- Decisions, questions and research topics live in `<docs>/<layer>/<subsystem>/design.md`.
- Implementation items live in `<docs>/<layer>/<subsystem>/implementation.md`.
- Ideas and requests live in `<docs>/<changes>/<year>/<id>-<slug>.md` (indexed by the generated `<docs>/changes.md`).

Load a bundled reference when its line applies, and not before:
- Before superseding or modifying a decision, settling a question, recording a change or taking one on, load `dq-design skill --reference decisions.md`.
- Before running `dq-design init`, or when `init` prints open questions, load `dq-design skill --reference init.md`.
- For the full contract (status tags, `implementation.md`, changes, manual pages, code traceability, baseline ratchet), load `dq-design skill --reference conventions.md`.
- For the file-by-file parser reference (required vs. expected vs. optional fields), load `dq-design skill --reference model-files.md`.
- For layer headings, subsystem tables and Mermaid diagram grammar, load `dq-design skill --reference readme-format.md`.
- To adopt `dq-design` in an existing repository (the end-to-end workflow and conversion gotchas), load `dq-design skill --reference migrate.md`.

## Rules that must never be broken

- **IDs are permanent.** Every decision (`-D<n>`), question (`-Q<n>`), research topic (`-R<n>`), and implementation item (`-I<n>`) carries the prefix of its subsystem from `<docs>/README.md`. When adding a new subsystem to `<docs>/README.md`, name its prefix `<L><S>-` (its parent layer's single capital letter followed by one or two letters for the subsystem, e.g. `PX-` under `## P: Platform`; a mismatch is reported as `prefix-layer`). Give a new item the next number in its subsystem; never renumber, reuse, or delete one (retire it with a status). Every decision, question, and research topic starts with a status tag (`*(proposed)*`, `*(approved DATE)*`, `*(open)*`, `*(settled by XX-Dn)*`, ...).
- **Only the user approves.** Write `*(approved YYYY-MM-DD)*` (today's date) only for a decision the user just made in this conversation; never promote a `*(proposed)*` decision on your own; never edit, delete, or reopen an approved decision (add a new decision that supersedes it; the one exception is the revision in `decisions.md`). `build --strict` reports approval-guard violations, and **an agent must never set the approval-guard bypass environment variable** (`[approval] bypass_env`, default `DQ_DESIGN_ALLOW_APPROVED_EDIT`).
- **Put the open questions of `init` to the user, never answer them yourself.** A default is not an answer.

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
- Keep LF line endings in all design and text files.
