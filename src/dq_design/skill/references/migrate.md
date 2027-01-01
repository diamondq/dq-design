# Migrating an existing repository to dq-design

This guide covers adopting `dq-design` in a repository that already has code and legacy documentation (`vision.md`, `architecture.md`, `PLAN.md`, ADRs, spikes, or notes). Pair it with `conventions.md`, `model-files.md`, and `readme-format.md` for exact syntax.

## End-to-end migration workflow

### 1. Inventory docs and real code first

Before writing any `{{setting.docs}}/` files:

- Read all legacy documentation (`vision.md`, `architecture.md`, `PLAN.md`, ADRs, RFCs, findings, and checklists).
- List the **actual** source and test file paths currently in the repository. Legacy plans often cite renamed or deleted files; verifying real paths first prevents `deliverable-missing-path` and `evidence-missing-path` findings on `done` implementation items.
- Check the installed tool version with `dq-design --version` so you are not shadowed by an older global install.

### 2. Propose the taxonomy before writing files (human gate)

Stop and present a migration proposal for the user to approve before creating the tree:

- **Layers** (`## <L>: <Name>`, ordered bottom-up in `{{setting.docs}}/{{setting.readme}}`). Avoid layer letter `P` when `[ids] project_prefix = "P"` (the default) so subsystem prefixes do not visually collide with project changes (`P-C<n>`).
- **Subsystems** using the `<L><S>-` prefix convention (parent layer's single capital letter followed by one or two letters for the subsystem, e.g. `FV-` under `## F: Foundation`; enforced by `prefix-layer`).
- **File-to-subsystem mapping** showing where each legacy doc, ADR, spike, and plan will land.
- **Up-front choices for the user:**
  - Whether to convert vision principles and non-goals into tracked foundation decisions (`FV-D*`) or keep them as prose.
  - Whether to baseline legacy `coverage-tests` gaps initially or rename existing tests to `<prefix>_d<n>_*` right away.
  - Whether to archive old `docs/` into `{{setting.docs}}/history/` (preserving git rename history) or leave them in place.

### 3. Standard mapping rules

Apply these mappings once the taxonomy is approved:

- **Vision, principles, and non-goals** -> foundation subsystem decisions (e.g. `FV-D*`) and open questions (`FV-Q*`). Non-code subsystems work cleanly **without** an `implementation.md` — do not invent dummy implementation item files for them.
- **Efforts and `PLAN.md` files** -> change files (`{{setting.changes}}/<year>/<P>-C<n>-<slug>.md`), with concrete implementation items split into the owning subsystem's `implementation.md` and listed in the change's `Spawned:` line.
- **Spikes, findings, and surveys** -> subsystem research files at `<subsystem>/research/<L><S>-R<n>-<slug>.md` with a `# <id> <Title>` first heading, linked from `design.md` via `*(done; findings research/<id>-<slug>.md)*`.
- **Superseded decisions** -> keep in `design.md` tagged `*(superseded; by XX-Dn)*` rather than dropping them, so historical references continue to resolve.
- **Crosswalk** -> write `{{setting.docs}}/MIGRATION.md` (already in `[layout] top_level_ignore` by default) mapping old doc paths and ADR/plan IDs to the new `dq-design` IDs.
- **Archived originals** -> move legacy docs into `{{setting.docs}}/history/` (or `<subsystem>/history/`) and normalise them to LF so `git` preserves rename history and old docs stay out of active counts and checks.

### 4. Configure `dq-design.toml` and `.gitattributes` for the actual stack

Tailor `dq-design.toml` to the repository instead of leaving defaults that do not match:

- **Language adapters (`[source] languages`):** `dq-design` ships adapters for `rust`, `python`, `java`, and `wit`. Set `[source] roots` and `languages` to match the repo; if the codebase uses a language without an adapter yet (e.g. TypeScript/JavaScript), disable `[checks] source = false` rather than leaving broken scans.
- **Evidence extensions (`[evidence] extensions`):** The defaults are `[".rs", ".py", ".wit", ".md", ".sh", ".ps1"]`. Add any other file extensions cited in `Deliverables:` or `Evidence:` (for example `.ts`, `.tsx`, `.js`, `.xml`, `.properties`, `.json`, `.toml`, `.yaml`).
- **Manual checks (`[checks] manual`):** Set `manual = false` when the repository does not maintain a user manual tracked with `<!-- {{setting.covers}}: ... -->` comments yet.
- **Line endings (`.gitattributes`):** Add `.gitattributes` with `{{setting.docs}}/**/*.md text eol=lf` so Windows checkouts do not reintroduce CRLF.

### 5. Verify and finish

- Run this from the repository root (it writes the overview pages, then checks everything):
  ```text
  dq-design build --strict
  ```
- Fix all structural findings. If the user agreed to baseline specific legacy gaps (such as `coverage-tests` on pre-existing code), record only those agreed findings in `{{setting.baseline}}` with explicit user approval.
- Install the discovery stub so AI agents load the version-matched skill automatically:
  ```text
  dq-design skill install-stub
  ```
- Set up the tree with `dq-design init`, which asks its questions until every answer is given (`--name`, `--docs`, `--layer`, `--layer-name`, `--subsystem`, `--subsystem-name`, `--install-for`, `--instruction-file`, `--hooks` or `--no-hooks`, `--agent-hooks` or `--no-agent-hooks`; `--yes` takes the default for every question with no answer yet). It reads back the name, docs folder, first layer and subsystem, instruction file and hooks from a project that already has a `dq-design.toml`, and stores every answer in its `[init]` table. Put its questions to the user and run it again with the answers. It writes only when an AI agent runs it; a script or CI adds `--force-human`. In a repository that already has changes or design documents it leaves out the example change and the example design layer, and a `CLAUDE.md` or `AGENTS.md` that already names the `dq-design` skill is left as it is (put the markers round that text to let `init` keep it up to date).
- Offer a pre-commit hook: `dq-design init --hooks` writes `.githooks/pre-commit` (it runs `check --strict` when design files are staged, and keeps a hook file that already exists). It prints `git config core.hooksPath .githooks`, which each clone runs once; `init` never runs it.
- Offer notification hooks: `dq-design init --agent-hooks` writes hooks for Claude Code, OpenCode and Antigravity that notify the user when an agent is waiting. They do nothing until a URL is listed in `[notify] urls` (usually in `dq-design.local.toml`).
- Update `CLAUDE.md` / `AGENTS.md` to point contributors and agents to `{{setting.docs}}/{{setting.readme}}`, `dq-design skill`, `dq-design ready --next --ai`, and the verification commands.
- Leave a map from the pre-migration ids and files to the new ones (for example `{{setting.docs}}/MIGRATION.md`), and point to it from `CLAUDE.md` / `AGENTS.md`, so an old reference in a commit, an issue or a code comment can still be resolved.

## Conversion gotchas to preempt

- **`<L><S>-` prefix convention (`prefix-layer`):** Every subsystem prefix must begin with its parent layer's single capital letter (`## F: Foundation` -> `FV-`, not `VS-`). Mismatches fail `build --strict` with `prefix-layer`.
- **`Implementation Item Dependencies` forces `Blocked By` (`depends-unfinished`):** When converting flat Markdown checklists into `implementation.md`, any implementation item whose `Implementation Item Dependencies:` names an unfinished implementation item must be `Status: blocked` with that dependency in `Blocked By:`, never `Status: todo`.
- **Bidirectional `done; by` / `settles`:** Every question tagged `*(done; by XX-Dn)*` requires a matching `; settles YY-Qn` in `XX-Dn`'s tag, and every `settles` requires the matching `done; by` on the question.
- **`done` changes (`change-unfinished`):** A completed effort (`Status: done`) can only list finished IDs in `Spawned:`. Open follow-up questions discovered during that effort belong in a new change or stand alone.
- **Windows CRLF in archived files:** Legacy docs on Windows often have CRLF line endings. Normalise files moved into `{{setting.docs}}/history/` to LF and add `.gitattributes` (`{{setting.docs}}/**/*.md text eol=lf`) during migration.
- **Approvals (`notice[newly-approved]`):** `*(approved)*` has no date, so a migrated decision carries none; git holds when it was approved. On the initial migration commit, the approval guard emits `notice[newly-approved]` for each migrated approval; these notices are expected and do not fail `build --strict`.
- **The tag grammar is closed.** A tag is one status word, then clauses after `; ` (`*(approved; settles XX-Qn)*`, `*(done; by XX-Dn)*`, `*(blocked; by XX-In)*`), and the line is `- **XX-Dn** *(tag)* text`. Write it this way from the start; `conventions.md` ("Status tags") has the words and clauses of each kind. A line that breaks it is `tag-malformed` or `design-record-malformed`.

## A project with tags of an earlier release

A project that already uses `dq-design` and has the older spellings (`approved 2026-12-03`, `open`, `settled by`, `folded into`, `superseded by`, `done: <path>`, `extends`, `adds to`, `deferred until`) moves to the closed grammar with one command:

1. Upgrade `dq-design`.
2. Run `dq-design migrate tags`. It is a dry run: it prints each edit as a diff and changes nothing, or prints `nothing to migrate`.
3. Read the diff. The approval dates are dropped (git has them), `extends` and `adds to` become `modifies` and the decisions they name gain `modified by`, and the numbered questions of a change read `*(done; by <id>)*`.
4. Run `dq-design migrate tags --write`. It refuses to write over uncommitted changes to the files it would touch, so that the commit holds the migration alone.
5. Run `dq-design build --strict`.
6. Commit.

A line the command cannot rewrite (a bare change id in a tag, a detail on a word that takes none, a missing id, a lower-case or non-bold id) is printed with its file, line and reason and left for a person to fix. Until it is fixed it is a `tag-malformed` or `design-record-malformed` finding, which the baseline may hold (it only shrinks).
