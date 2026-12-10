# P-C35 The skill covers what projects restate in their CLAUDE.md

Summary: P-C35 Status: done Scope: project Desc: Make the `dq-design` skill guide cover the rules a project had to keep restating in its own CLAUDE.md after adopting dq-design (healthly's case), so that the CLAUDE.md section can shrink to a pointer plus the project's own facts.

- *Created:* 2026-12-10
- *Outcome:* The skill guide and references now cover what projects restated in their CLAUDE.md (`TC-D25`), `init` explains the README and writes one instruction file with links to it (`TC-D27`, `TC-D28`), the README's structure is checked (`CX-D16`), `ready` shows the state of each subsystem (`OV-D37`), and a done item on a proposed decision is reported by the existing `done-covers-proposed` (`CX-D17`, `CX-D18`).
- *Spawned:* `TC-D8`, `TC-D25`, `TC-D26`, `TC-D27`, `TC-D28`, `CX-D16`, `CX-D17`, `CX-D18`, `OV-D37`, `TC-I21`, `TC-I22`, `TC-I23`, `CX-I10`, `CX-I11`, `OV-I26`

Raised by the user on 2026-12-10. While adopting dq-design, healthly compacted its CLAUDE.md and kept a "The design (dq-design)" section, because the skill did not cover some rules. Reviewing that section against the skill (`src/dq_design/skill/guide.md`) found these gaps:

- **Approval is the user's job.** The guide already says "Only the user approves" and that an agent must never set the bypass variable, and the effective-settings header names the variable. Healthly still restates it, so check whether the wording is findable enough or the project simply did not trust it.
- **`history/` is ignored.** The tool registers files under `[layout] history_dir` but does not count them, and a reference to an id that exists only there is reported as "is only in history/". The guide does not say either.
- **Which installation to run.** The guide says to run the tool from the source tree for this repository only; it says nothing about a project running the tool from its own venv, with the version pinned in a requirements file that only the user changes. That is project-specific, so the guide may only need to say that a project can record such a rule in its own CLAUDE.md.
- **Old ids.** A migrated project keeps a map from pre-migration ids and files to the new ones (healthly's `design/MIGRATION.md`). That is project-specific; check whether `migrate.md` should recommend leaving such a map and pointing to it from the CLAUDE.md.

Also raised by the user on 2026-12-10: two more parts.

**Explanatory text in the starter README.** `init` writes `INIT_README` (`src/dq_design/cli.py`), which is only a title, one layer heading and a one-row table, with no explanation. The parser ignores every line that is not a layer heading, a subsystem row or the diagram (`readme-format.md`), so prose is safe. The change adds:

- text near the top of the overall README: what the file is for (it names the layers and subsystems the whole tool is built on), that the first layer is the lowest, that a prefix is the layer letter plus one or two letters, and where to read the grammar (`dq-design skill --reference readme-format.md`);
- example text under a layer heading: a sentence saying what the layer is for and what belongs in it, written as an example the project replaces.

**New checks on the README's structure.** Today the README is read leniently: a line that does not match a pattern is skipped without a word. The checks that exist are `prefix-layer`, `folder-unlisted`, `layer-direction` and the warning that an id's prefix is in no table. Candidates for new ones, to be compared with what `checks/cross.py` and `model/docs.py` already report before any is added:

- no layer heading at all, or a level-2 heading that looks like a layer but is not one (`## Platform`, `## p: Platform`);
- two layers with the same letter, or two rows with the same prefix or the same folder;
- a table row that nearly matches and is skipped (a prefix without the trailing dash or the backticks, fewer than three cells);
- a subsystem row before the first layer heading (ignored today);
- a row whose folder does not exist or has no `design.md`;
- a diagram box id that is neither a layer letter nor a subsystem prefix, or an edge naming an id that is in no box.

Each new finding kind goes in `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry) and in `CHANGELOG.md` (`TR-D5`), and needs false-positive tests in `tests/test_checks.py`.

**A one-line purpose of the README in the main guide.** The main guide (`src/dq_design/skill/guide.md`, line 7) only says to start at `<docs>/README.md` ("layers and subsystems"); it never says what the file is for. The user wants one line there that says so: it names the layers and subsystems (and gives each subsystem its id prefix and folder) that the overview, the id prefixes and the checks are built on, and `readme-format.md` has the grammar. The compact guide is loaded in full, so the line stays to one sentence.

**Stop pointing the AI at `STATUS.md`.** Discussed with the user on 2026-12-10. The generated `STATUS.md` is a wide table of counts (22 columns by one row per subsystem, plus the open changes) that grows with the project, and an AI gets little from it: what to do next comes from `dq-design ready --ai`, the map of layers and subsystems from the README, and the rules from the skill. It is also only as current as the last `build`, while `ready` computes from the docs each time. It stays generated, for people and for review diffs. The places that send an AI to it:

- `guide.md` line 7 ("Start at `<docs>/STATUS.md` (the generated overview) and `<docs>/README.md`"): start at the README and run `ready --ai` for what is next;
- `migrate.md` line 58, which tells an adopting project to point its CLAUDE.md and AGENTS.md at `design/STATUS.md`: drop it;
- healthly's own CLAUDE.md section, which repeats the pointer, follows once the skill stops saying it.

The `guide.md` line 56 sentence that `build` regenerates it, and the stub's trigger text that mentions it (`SKILL.md` line 9), are accurate and stay. Not known yet: whether `ready` can show a compact state of one subsystem (percent implemented, open items), which `STATUS.md` does and the README does not.

**Three edits to `guide.md`.** Raised by the user on 2026-12-10:

1. *Taking on a change:* add a step before the items are implemented. The AI asks the user whether to commit the acceptance first (the change set to `accepted`, the answered questions, the recorded decisions and items), unless the user's prompt explicitly says to commit, in which case it commits without asking. The guide already tells the AI that it commits only when the user asks in that turn; this step makes the question part of the workflow. The commit message is the user's to approve, as in the user's global rules.
2. *Implementing the design, item 2:* drop the "small gap that changes no behaviour goes into `design.md` as a `*(proposed)*` decision" route. The AI must not mark an item `done` while a proposed decision stands behind it. If the design is unclear, wrong or missing something, the AI adds an open question (or a proposed decision for the user to settle), puts it in the item's `Blocked By`, and stops that item. Check whether the tool should also report a `done` item that depends on a `*(proposed)*` decision (the `done`-change rule in `cross.py` covers a change's tags, not an item's), and whether `conventions.md` and `migrate.md` repeat the small-gap wording.
3. *Implementing the design, item 4 (find work):* cut the list to what an AI needs. Keep `dq-design ready --ai` (what to do next) and `dq-design ready --ai --target <id>` (progress toward a change or item, for example `--target P-C19`; checked on 2026-12-10, the two flags work together). Drop `--ready`, `--next`, `--order`, `--tracks`, `--explain`, `--blocked`, `--waiting`, `--json` and the `grep` fallback from the guide, and add one line that `ready --help` lists the rest for the rare case. The skill is read by an AI, not a user, so the less-used flags are not worth the context.

More suggestions from the user are to be added before this is taken on.

## Questions to settle when accepted

1. *(settled by TC-D25)* Which of the gaps above belong in the skill guide, and which stay as project-specific rules in each project's CLAUDE.md?
2. *(settled by TC-D28)* Should the guide (or `init`) offer a short CLAUDE.md snippet for a project to paste, so every project's section starts the same?
3. *(settled by TC-D27)* Does the explanatory text go only into the README that `init` writes, or also into `examples/minimal/` and the `readme-format.md` reference (so the three do not drift apart)?
4. *(settled by CX-D16)* Which of the candidate README checks are wanted, and is each a problem (fails `--strict`) or an advisory finding? Which group in `[checks]` do they belong to (`layout`, or a new one), so a project can switch them off?
5. *(settled by CX-D16)* Do existing projects get the new checks without a baseline entry for what they already have (healthly's README must keep working with every release, so the new findings may need to be advisory or baselined first)?
6. *(settled by OV-D37)* Does `ready` get a compact per-subsystem state (percent implemented, open items) so that nothing is lost when the AI stops reading `STATUS.md`, or is the subsystem's `implementation.md` enough?
7. *(settled by CX-D17)* Is a `done` item that stands on a `*(proposed)*` decision only forbidden in the guide, or does the tool report it as well (and as a problem or an advisory finding)?
8. *(settled by TC-D25)* Does the "ask whether to commit the acceptance" step apply when the change is accepted in the same turn as it is implemented (the user said "implement P-Cn"), or only when the user only asked to accept it?
