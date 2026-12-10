# P-C35 The skill covers what projects restate in their CLAUDE.md

Summary: P-C35 Status: open Scope: project Desc: Make the `dq-design` skill guide cover the rules a project had to keep restating in its own CLAUDE.md after adopting dq-design (healthly's case), so that the CLAUDE.md section can shrink to a pointer plus the project's own facts.

- *Created:* 2026-12-10
- *Spawned:* `TC-D8`

Raised by the user on 2026-12-10. While adopting dq-design, healthly compacted its CLAUDE.md and kept a "The design (dq-design)" section, because the skill did not cover some rules. Reviewing that section against the skill (`src/dq_design/skill/guide.md`) found these gaps:

- **Approval is the user's job.** The guide already says "Only the user approves" and that an agent must never set the bypass variable, and the effective-settings header names the variable. Healthly still restates it, so check whether the wording is findable enough or the project simply did not trust it.
- **`history/` is ignored.** The tool registers files under `[layout] history_dir` but does not count them, and a reference to an id that exists only there is reported as "is only in history/". The guide does not say either.
- **Which installation to run.** The guide says to run the tool from the source tree for this repository only; it says nothing about a project running the tool from its own venv, with the version pinned in a requirements file that only the user changes. That is project-specific, so the guide may only need to say that a project can record such a rule in its own CLAUDE.md.
- **Old ids.** A migrated project keeps a map from pre-migration ids and files to the new ones (healthly's `design/MIGRATION.md`). That is project-specific; check whether `migrate.md` should recommend leaving such a map and pointing to it from the CLAUDE.md.

More suggestions from the user are to be added before this is taken on.

## Questions to settle when accepted

1. *(open)* Which of the gaps above belong in the skill guide, and which stay as project-specific rules in each project's CLAUDE.md?
2. *(open)* Should the guide (or `init`) offer a short CLAUDE.md snippet for a project to paste, so every project's section starts the same?
