# P-C23 Bundled migration guide

Summary: P-C23 Status: done Scope: TC Desc: Bundle a version-matched migration reference (dq-design skill --reference migrate.md) with an end-to-end conversion workflow and gotchas for adopting dq-design in an existing repo.

- *Created:* 2026-12-08
- *Spawned:* `TC-D11`, `TC-I7`
- *Outcome:* Single-sourced `src/dq_design/skill/references/migrate.md` covering the five-step adoption workflow and six conversion gotchas, exposed via `dq-design skill --reference migrate.md` (`--references` and `--full`), and advertised in `src/dq_design/skill/guide.md` and the discovery `SKILL.md` stub (`TC-D11`, `TC-I7`).

Raised from the end-to-end migration of `mobiley` on 2026-12-08. Instead of a separate skill that can drift from
dq-design's grammar, bundling `migrate.md` alongside `conventions.md`, `model-files.md` and `readme-format.md` under
`dq-design skill --reference migrate.md` (`TC-D8`) keeps the migration instructions version-matched to the installed
tool.

## Workflow to document

1. **Inventory docs and real code first.** Read all legacy docs (`vision.md`, `architecture.md`, `PLAN.md`, findings,
   ADRs) and list the actual source and test paths in the repository so `Deliverables:` and `Evidence:` paths on `done`
   items do not inherit stale filenames from old plans.
2. **Propose the taxonomy before writing files (human gate).** Present the proposed layers (`## <L>: <Name>`, bottom-up,
   avoiding `P` when `project_prefix = "P"`), subsystems (`<L><S>-`, `CX-D10`), file-to-subsystem mapping, and up-front
   choices: whether to convert vision principles into decisions, whether to baseline legacy `coverage-tests` gaps or
   rename tests immediately, and whether to archive-and-remove old `docs/` or keep them.
3. **Standard mapping rules:**
   - Vision, principles and non-goals -> foundation subsystem decisions (`FV-D*`) and open questions (`FV-Q*`). Note
     explicitly that non-code subsystems work cleanly without an `implementation.md` so agents do not invent dummy item
     files for them.
   - Efforts and `PLAN.md` files -> change files (`design/changes/<year>/<P>-C<n>-<slug>.md`), with tasks split into
     owning subsystem `implementation.md` items.
   - Spikes, findings and surveys -> subsystem `research/<L><S>-R<n>-<slug>.md` files (with `# <id> <Title>` heading).
   - Superseded decisions -> keep in `design.md` as `*(superseded by ...)*` rather than dropping them.
   - Crosswalk -> `design/MIGRATION.md` (already in `top_level_ignore`).
   - Originals -> move/archive into `design/history/` (normalised to LF) so git preserves rename history and old docs
     stay out of active counts.
4. **Configure `dq-design.toml` for the repo's actual stack.** Check supported language adapters, set `[evidence]`
   extensions for non-default file types (such as `.ts`, `.xml`, `.properties`), set `[checks] manual = false` when no
   user manual exists yet, and add `.gitattributes` for LF line endings (`TR-D9`).
5. **Verify and finish.** Run `build --markdown` and `check --strict`, baseline only agreed legacy gaps (with user
   approval), run `dq-design skill install-stub`, and update `CLAUDE.md`/`AGENTS.md`.

## Conversion gotchas to preempt

- **`<L><S>-` prefix convention (`CX-D10`):** Cross-reference the layer-letter rule enforced by `prefix-layer`.
- **`Depends on items` forces `Blocked By` (`depends-unfinished`):** When converting flat Markdown checklists into
  `implementation.md`, any item that depends on an unfinished item must be `Status: blocked` with that dependency in
  `Blocked By:`, not `todo`.
- **Bidirectional `settled by` / `settles`:** Every `*(settled by XX-Dn)*` question needs a matching `; settles YY-Qn`
  on the decision, and vice versa.
- **`done` changes (`change-unfinished`):** A completed effort can only list finished ids in `Spawned:`. Open follow-up
  questions discovered during that effort belong in the next change or stand alone.
- **Windows CRLF in archived files:** Legacy docs on Windows often have CRLF; files moved into `design/history/` should
  also be normalised to LF, and `.gitattributes` (`design/**/*.md text eol=lf`) should be added during migration.
- **Historical approval dates:** Migrated decisions keep their original dates (`*(approved YYYY-MM-DD)*`); the resulting
  `notice[newly-approved]` lines on the first commit are expected and do not fail `--strict`.

## Questions to settle when accepted

None.
