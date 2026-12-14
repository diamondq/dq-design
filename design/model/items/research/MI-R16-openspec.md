# MI-R16 What dq-design can learn from OpenSpec

Findings for `XX-Rn`, gathered on 2026-12-07 from the OpenSpec repository, its `docs/` pages, the openspec.dev reference
and the npm package page (sources at the end). Nothing here is decided: each idea is only a candidate, and none has
become a change.

The item is `MI-`: the strongest overlap is OpenSpec's change folder and its task list—its proposal, delta edits and
checked-off tasks sit where dq-design keeps a change (`MI-D6`) and implementation items (`MI-D4`), not where it keeps
approved decisions or the traceability checks.

## What OpenSpec is

OpenSpec (command `openspec`, npm package `@fission-ai/openspec`) is "spec-driven development (SDD) for AI coding
assistants": a lightweight agreement layer where a person and an agent agree on specs before code, and every change is
a folder of planning documents that is archived into the main specs when finished. It is written in TypeScript, MIT
licence, from Fission AI. Version 2.3.0 was published to npm five days before these notes (1,843,606 weekly downloads);
the GitHub repository has 76.6k stars, 5.3k forks, 163 open issues and 70 open pull requests over 1,087 commits, so it
is mature and actively developed. Version 2.0 dropped the `/opsx:` command files and installs skills only.

- **Cost to adopt.** Node 22.20.0 or higher (or the standalone binary and Homebrew formula), a global CLI, and an
  `openspec/` folder in the repository. The skills are installed into `~/.agents/skills/` for every project, or into
  `.agents/skills/` and the tool's own folder with `--scope project`. There is no service, database or network call in
  the workflow. Telemetry is on by default and sends only command names and the version; it is off in CI and can be
  turned off with `telemetry.enabled false`, `OPENSPEC_TELEMETRY=0` or `DO_NOT_TRACK=1`. "Stores" (beta) move the
  planning folder into a separate repository shared by several code repositories.
- **What it models.** Two trees. The truth is `openspec/specs/<capability-path>/spec.md`, one spec per capability, made
  of `## Purpose`, `### Requirement: <name>` and `#### Scenario: <name>` in WHEN/THEN form. In-flight work is a folder
  `openspec/changes/<change-name>/` holding `proposal.md`, delta specs under `specs/<capability>/spec.md`, an optional
  `design.md`, `tasks.md`, and `.openspec.yaml` (`schema`, `created`, `skip_specs`, `retire_capabilities`, custom
  `x-*` keys). The default schema, `spec-driven`, declares the artifacts and their `requires`: proposal, then specs and
  design, then tasks.
- **Ids and statuses.** A change is identified by its kebab-case folder name, a capability by its path, a requirement
  by its header text (matched whitespace-insensitively, trailing `#` ignored) and a scenario by its name. There are no
  numeric ids, no project prefix and no id-gap notion; a rename is a `RENAMED` delta with `FROM:`/`TO:`. Status is
  derived, not stored: `openspec list` reports `no-tasks`, `in-progress` or `complete` from the task checkboxes, and
  `view` groups changes as Draft, Active and Completed. Artifact state is a checklist (`[x]` exists, `[ ]` ready, `[-]`
  blocked by a missing dependency, `(skipped)`).
- **Dependencies and blockers.** Artifact dependencies come from the schema's `requires`; there are no dependencies or
  blockers between changes, between capabilities or between requirements. A task is a checkbox (`- [ ] 1.1 ...`) under
  a numbered group, and progress is the count of checked boxes. Approval is not a modelled state: the user reviews and
  the skills stop before code and before archive writes, but nothing records who approved what or when, and no check
  guards a spec from being edited. Archive deliberately rewrites the main specs (`MODIFIED` replaces, `REMOVED`
  deletes, removing the last requirement retires the file when the change opted in with `retire_capabilities: true`).
  The truth lives in Markdown files in the repository, versioned by git; the archive keeps each finished change whole
  under `openspec/changes/archive/YYYY-MM-DD-<name>/`. There is no database and no state in git refs.
- **How an agent uses it.** The agent reads a skill's `SKILL.md` (with `references/` opened only when needed) and the
  change folder. `openspec-propose` creates every artifact; `openspec-apply-change` works through the tasks checking
  boxes; `openspec-update-change` revises the plan; `openspec-sync-specs` merges deltas early; `openspec-archive-change`
  validates, merges and moves the folder. The optional `openspec-verify-change` is a report-only reading of the
  implementation against the plan. For machine reads there is `openspec list --json`, `openspec show <name> --json`
  (with `--no-scenarios` or `-r <n>` to keep a capability's text out of context), `openspec status --change <id>` and
  `openspec instructions <artifact> --change <id> --json`, which returns the project's context and rules, the built-in
  instruction and the template. There is no claim, assignee or lease: two sessions on one checkout share the working
  tree, and git is the only coordination. Finding work means listing active changes and reading their task counts; the
  artifact checklist says which document is ready next. Nothing records "what I found while working" except edits to
  the change's own artifacts.
- **What it checks.** `openspec validate` is a CLI validator (usable in CI as `--all --strict`), not a git hook. It
  checks that delta files sit at `specs/<capability>/spec.md`, that a change has at least one delta unless it declares
  `skip_specs: true`, that every requirement has at least one `####` scenario, that a scenario has a WHEN/GIVEN and a
  THEN (a warning that only `--strict` fails), that a requirement's description is at most 500 characters and a new
  capability's `## Purpose` at least 50 (both warnings), and that task files contain checkboxes. It also runs the
  archive merge builder without writing and reports a missing `MODIFIED` target or a conflicting `ADDED` requirement
  as `INFO`; `INFO` never changes the exit code, even under `--strict`, because a sibling change may not have archived
  yet. `openspec archive` itself refuses to merge a missing `MODIFIED` target. It does not check id uniqueness or gaps
  (there are no ids), cross-file link integrity beyond matching requirement headers, traceability from code or tests,
  or immutability of an accepted spec. Severity is ERROR, WARNING or INFO, and `--report findings` prints only items
  with issues.

## Where it overlaps dq-design

| Concern | OpenSpec | dq-design |
|---|---|---|
| Unit of work | change folder with proposal, delta specs, design, tasks | change file plus implementation items |
| Kinds of document | spec, proposal, delta spec, design, tasks | decision, question, research, item, change (`MI-D2`) |
| Ids | kebab-case change name, capability path, requirement header text | subsystem prefix + sequential number, never reused (`MI-D2`) |
| Statuses | derived task and artifact progress (`no-tasks`, `in-progress`, `complete`; Draft/Active/Completed) | fixed status words per kind (`MI-D3`, `MI-D9`) |
| Dependencies | schema `requires` between artifacts; none between changes | `Depends on items` and a hand-kept `Blocked By` (`MI-D4`) |
| Editing the truth | `ADDED`/`MODIFIED`/`REMOVED`/`RENAMED` deltas merged on archive | edit in place; an approved decision is superseded, never changed (`CX-D3`) |
| Human approval | review before apply and before archive, nothing recorded | approved tag with date and the approval guard (`CX-D3`) |
| Structural validation | `openspec validate`, ERROR/WARNING/INFO, archive preflight | `check` with finding kinds and groups (`CX-D1`, `CX-D2`) |
| Traceability from code and tests | none; `verify` is an agent's report | test names and comments cite decisions (`CS-D8`) |
| Storage | Markdown in `openspec/`, archive by date | Markdown in `design/`, `history/` (`MI-D1`) |
| Agent instructions | installed skills, `instructions` command | `CLAUDE.md`, `docs/conventions.md`, `init` (`TC-D3`) |
| Overview | `view`, `list`, `status` | `STATUS.md`, the HTML page, JSON (`OV-D1`) |
| Old work | `changes/archive/YYYY-MM-DD-<name>/` | changes stay in the changes folder; `history/` for documents (`MI-D1`) |

The difference that matters most: OpenSpec tracks a *proposed behaviour change* against a mutable spec. dq-design tracks
*design decisions and the work that follows from them*, with approval and immutability at the centre. OpenSpec has no
decision record, no approval state and no code-to-design link, so the overlap is the change workflow and its task list,
not the design model.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **Archive finished changes into a dated folder.** Finished and rejected changes stay in `design/changes/` forever,
   and agents read past them; the archive keeps the working set to what is live. OpenSpec moves a finished change whole
   to `changes/archive/YYYY-MM-DD-<name>/`, preserving proposal, specs and tasks for later reading. dq-design already
   has the instinct—`history/` is registered and not counted (`MI-D1`)—but changes have no such place. Mechanism: a
   move step (the `baseline update` command, or a new one under `TC-D59`) and a `[changes]` setting; the layout decision
   is `MI-D8` (replaced by `MI-D15`). A decision that adds a dated archive folder is still needed, and the move must
   keep `Spawned:` links
   resolvable.

2. **A deliberate "no design change" marker for an accepted change.** OpenSpec rejects a zero-delta change unless its
   `.openspec.yaml` says `skip_specs: true`; that lets a tooling or documentation change pass without inventing a
   requirement. In dq-design an accepted change that spawns nothing is `change-nothing-spawned`. A change that only
   fixes a typo or a build script has nothing to spawn, so the author either raises a fake item or leaves the change
   `open`. Mechanism: a field on the change (or one more status word) and a matching exception in the check; `MI-D6`
   and `MI-D9` fix the current fields and statuses, so a decision superseding them, plus a change to the finding kind,
   is the candidate. The marker has to carry a reason, the way `skip_specs` marks "no spec-level behaviour change".

3. **Show how far each accepted change has got.** In the overview, an accepted change is a count; the reader cannot see
   whether its spawned work is half done. OpenSpec computes a change's progress from its checked tasks (`2/5 tasks`,
   `✓ Complete`) and groups changes as Draft, Active and Completed. dq-design can compute the same from the statuses of
   the ids in `Spawned:` without storing anything new. Mechanism: a column or a small bar in all three renderings and a
   version bump for the JSON; `OV-D1` ("one model, three renderings") and `OV-D2` (the JSON `format` version). Fits the
   model as it is; the change is to the overview only.

4. **A `show <id>` command with output filtered for context.** OpenSpec keeps an agent's context small with
   `openspec show --json --no-scenarios` and `-r <n>`, and with `instructions` returning only the one artifact's
   guidance. dq-design has `build --json` and the HTML page, but no way to print one decision with its status, settler,
   questions, coverage and items and nothing else. Mechanism: a new command over the model `build` already assembles;
   `TC-D59` fixes the command list, so a decision superseding it is needed. `OV-D2` applies if it emits JSON. Small and
   in keeping with the plain-text model.

5. **A severity between a finding and a notice.** dq-design's findings are either baselined or fatal under `--strict`;
   there is no way to say "this will fail once a sibling change lands". OpenSpec's `INFO` reports a merge that would
   fail today because a sibling change has not archived, and never changes the exit code, even with `--strict`. A
   similar class could carry, for example, a change whose `Spawned:` item is still proposed, or a `deferred until`
   target that is nearly finished. Mechanism: a severity on the finding, a config switch and a line in the check
   contract; `CX-D1` (every finding has a kind) and `CX-D2` (groups). This is a design change, not a tweak.

6. **`instructions` as a generated, versioned prompt.** OpenSpec composes the project's `context` and `rules`, its
   built-in guidance and the artifact template into one prompt, and `openspec update` refreshes the installed skills to
   the CLI version (`--dry-run` previews the files). dq-design has `init` (`TC-D3`) writing a config and a starter tree,
   but each project copies the working rules into `CLAUDE.md` by hand and can drift from the release it pins. A
   generated prompt for an item or a subsystem—reading list, seams, the rules that apply—would replace some of that
   copying. Mechanism: a new command or an `init` output; `TC-D59` and `TC-D3`. Beads' `bd prime` is the same idea
   from the task side; this version reads the design rather than a tracker.

7. **A delta summary on the change.** OpenSpec's change says exactly what it will do to the truth, and archive is the
   one step that applies it. dq-design's change says what it spawned (`Spawned:`) but not what it will change in the
   design; the edit is spread across the decisions and questions it names. An optional `Delta:` field could list the
   decisions to add, the questions to settle and the decisions to supersede, so a change reads as one planned edit and
   `check` can compare it with what actually happened. Mechanism: a change field and a finding; `MI-D6`, `MI-D15` and
   `MI-D10` (links live on the change). It needs a decision that supersedes `MI-D8`/`MI-D10`, and it is the largest
   change in this list.

## What does not fit

- **Specs as a second source of truth.** Requirements and scenarios are a behaviour contract; dq-design's truth is the
  design of decisions, questions and items (`MI-D6`). A spec tree beside `design.md` would duplicate it and leave the
  reader unsure which one wins. Deltas would inherit the same problem.
- **Mutable accepted text.** OpenSpec edits the main specs on archive and has no approved state. dq-design's approved
  decisions are immutable and superseded instead (`CX-D3`); adopting `MODIFIED`/`REMOVED` in place would remove the
  guard and the history it protects.
- **Names as ids.** Kebab-case change names and requirement headers are readable but not citeable, not orderable and
  change when the text is edited. dq-design's short numbered ids, never reused, are what make `Covers:`, `Blocked By:`
  and test names work (`MI-D2`).
- **Task checkboxes as the unit of status.** A checkbox records only that a step was done. dq-design's items carry a
  status, `Blocked By`, Evidence and a Coverage row, and a `done` item's evidence is checked; a checkbox would be a
  regression (`MI-D4`).
- **A change-local `design.md`.** OpenSpec's change design holds technical decisions with no ids, no status and no
  approval. In dq-design that content belongs in `design.md` as decisions, so a second design document inside a change
  would split the record.
- **Schema/artifact graphs and profiles.** OpenSpec's `requires` graph, custom schemas and per-machine profiles are a
  second grammar over the documents. dq-design fixes the shape on purpose (`MI-D5`) and allows one runtime dependency
  (`TR-D13`); a schema engine is not worth it.
- **Lifecycle hooks that run actions.** `lifecycle: triggers` with `mode: auto` runs agent actions at `apply` and
  `archive` checkpoints. dq-design is a checker and a set of conventions, not an agent runtime; an action that runs
  itself would be a new execution model, not a check.
- **Stores and multi-repo planning.** Sharing one `openspec/` across repositories is a deployment feature. dq-design
  moves one docs tree with `[project] docs` (`MI-D11`); a shared planning repository is outside its scope.
- **`RENAMED` as a delta operation.** dq-design never renumbers or reuses an id (`MI-D2`), and a superseded decision
  already handles "the name changed"; a rename operation has nothing to act on.
- **Telemetry.** dq-design makes no network calls and should stay that way.

## Not verified

- The complete set of `openspec validate` rules, and whether it also refuses duplicate requirement names inside a
  capability. The CLI page summarises; the schema and the skills pages give the detail. The source was not read.
- Whether `openspec init` installs any git hook or CI configuration. The docs describe a validator meant for CI and
  mention jobs that only run `validate`; no hook is documented. The source was not inspected.
- The latest commit date and the exact open-issue mix. The GitHub page gave the counts and npm gave "5 days ago" for
  2.3.0; the commit date itself was not shown.
- Telemetry beyond the README: whether it is enabled when an agent runs the CLI outside CI, and what the first-run
  prompt does. Only the README's opt-out list was read.
- The beta "Stores" and "Worksets" mechanics, which were only skimmed; the notes above use only what the README and the
  glossary say.
- The sources disagree on the delta list: the getting-started page shows ADDED, MODIFIED and REMOVED, while the schema,
  the CLI and the glossary show those plus RENAMED. This file follows the CLI/schema reading (four operations).
- The scenario-header rule is stated two ways: the schema says three hashtags "fail silently", while the validator
  documentation says a scenario missing a WHEN/THEN is a warning that only `--strict` fails. This file treats the
  missing step as the warning and the four-hashtag form as the parsing rule.
- `openspec verify` is described only from the skills page (a report-only agent pass); its exact checks were not read.

## Sources

- https://github.com/Fission-AI/OpenSpec — README, licence, stars, forks, issues, pull requests, commits
- https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/README.md — telemetry and the comparison with Spec Kit and Kiro
- https://www.npmjs.com/package/@fission-ai/openspec — version 2.3.0, weekly downloads, Node requirement
- https://openspec.dev/docs/cli — `init`, `list`, `show`, `view`, `validate`, `archive`, `new`, `status`, `config`
- https://openspec.dev/docs/setup — the `openspec/` tree, the skills, `--scope`, `openspec update`
- https://openspec.dev/docs/skills — the router and the twelve workflows, apply and archive behaviour
- https://openspec.dev/docs/glossary — capability, change proposal, delta spec, main specs, store
- https://openspec.dev/docs/project-config and https://openspec.dev/docs/configuration/config-yaml — `context`,
  `rules`, `operations`, `lifecycle`, `references`
- https://openspec.dev/docs/schemas/spec-driven — artifacts, drafting order, delta format, apply
- https://github.com/Fission-AI/OpenSpec/blob/main/docs/concepts.md — specs, changes, deltas, schemas, archive
- https://github.com/Fission-AI/OpenSpec/blob/main/docs/writing-specs.md — delta choice, requirement and change sizing
