# P-C143 A project version and migration state, checked before every command

Summary: P-C143 Status: done Scope: project Desc: a project has no record of which dq-design release its skills, tags and layout match, so a new release cannot tell a project that needs migrating from one that does not.

- *Created:* 2027-01-01
- *Spawned:* `TC-D141`, `TC-D142`, `TC-D143`, `TC-D144`, `TC-D145`, `TC-D146`, `TC-D147`, `CX-D60`, `TC-I146`, `TC-I147`, `TC-I148`, `TC-I149`, `TC-I150`, `TC-I151`, `TC-I152`, `TC-I153`, `TC-I154`, `TC-I155`, `TC-I156`, `TC-I157`, `TC-I158`, `CX-I50`, `TC-D149`, `TC-I161`
- *Outcome:* a project records its release in `.dq-design-state.toml`; every command but `init`, `--version`, `--help`,
  `skill`, `agent-hook` and `notify` refuses to run with exit code 3 until `dq-design init` has run the Migration Steps
  between the project's version and the running one (`TC-D141` to `TC-D146`). The steps are `state-file`,
  `skill-stubs` and `ci-workflow` (every release, `TC-D149`), `removed-settings` (0.3.10), `agent-hooks` (0.3.11),
  `archive-superseded` (0.3.12), `tag-spellings` (0.3.17) and `renamed-finding-kinds` (0.3.18); `migrate tags` and the
  notice `workflow-pin-old` are gone (`TC-D147`, `TC-D149`). The approval guard is content-based and names `init`
  (`CX-D60`).

Raised by the user on 2027-01-01. Each release changes at least the version stamped into the installed skills, and
some releases change the layout or the spelling of the design files. Today the tool only warns on stderr about a stale
skill stub (`TC-D13`), and `dq-design migrate tags` is a separate command that the user must know to run. The project
should record the release it was last migrated to, and every command should refuse to run until the project is
migrated to the release that is running.

## What the user wants

- **(a) A state file.** The project keeps a small machine-written file, committed to git
  (`.dq-design-state.toml` at the project root beside `dq-design.toml`, a fixed place so that the gate needs no
  settings to find it, and kept apart from the hand-edited `dq-design.toml`). It holds the dq-design version the
  project was last migrated to (`version`) and, while a migration is in progress, the release being migrated to
  (`target`) and the Migration Steps completed toward it (`done`). It holds no dates; git holds them.
- **(b) A gate.** Every command except `init`, `--version`, `--help` and `skill` first compares the state version with
  the running version. It fails (non-zero) with "run `dq-design init`" when the state is older. It also fails when the
  state is newer than the tool, and the message gives the minimum tool version, which is the state version. A project
  with no state file is unversioned and also fails with "run `dq-design init`". The gate runs before any settings are
  read and exits with code 3, a code of its own. `skill`, `agent-hook` and `notify` are also left ungated: `skill`
  prints the instructions the AI needs during a migration, and the other two are run by hooks on every AI event. The
  running version is one constant in the package, read by `pyproject.toml` as well, so there is no `dev` version and
  no case in which the gate is skipped.
- **(c) `init` does both jobs.** With no design tree it scaffolds a new project, as today, and writes the state file at
  the running version. With an existing tree it migrates: it lists the Migration Steps between the state version and
  the running version that are not yet done, runs the automatic ones, and prints the manual ones as instructions for the
  AI. When every Migration Step is clean it writes the running version to the state file, and normal commands resume.
- **(d) Migration Steps ship in the package.** A Migration Step is one unit of work that a release asks of a project
  to bring it from the previous release's layout to its own. Each Migration Step has an id, the release that
  introduced it, and its instructions. A Migration Step may have an idempotent check, so `init` verifies the work
  instead of trusting the AI. A Migration Step with no check is recorded as done with
  `dq-design init --done <migration-step-id>`, so an interrupted migration resumes. The output is plain text.
- **(e) Refreshing the skills is a built-in automatic Migration Step of every release.** `init` rewrites the stamped
  skill stubs itself. A release with no other Migration Steps therefore finishes in one `init` run with no AI work, which is what makes
  blocking on every version bump cheap. The stale-stub warning of `TC-D13` is folded into this Migration Step and no
  longer exists as a separate warning.
- **(f) First release.** A Migration Step creates the state file for every existing project. The `migrate tags`
  command is removed, and its work becomes a Migration Step whose check finds whether any of the old tag spellings
  still exist: the step is clean when none do, and otherwise `init` does the rewrite that `migrate tags` does today.
  Everything that names `migrate tags` (the rejection messages of the old spellings, the approval guard's message, the
  skill references, the help text) names `dq-design init` instead.
- **(g) Approved decisions.** A Migration Step that needs an approved decision edited tells the AI to stop and ask the user. It
  never uses the approval-guard bypass variable, which is for the user.
- **(h) A version override for testing.** The environment variable `DQ_DESIGN_VERSION=<version>` makes the tool act as
  that version, for the gate and for `init`. It is for the tests and for a developer who needs to test a
  migration. A developer can set a project's state to an older version, run `init` as the current version, and watch
  the Migration Steps run. The variable is not documented in the user guide.
- **(i) The Migration Steps of the first release.** The `CHANGELOG.md` entries from 0.3.10 to Unreleased were read
  (0.3.9 is the oldest release still installed, so nothing earlier needs a Migration Step). A project with no state
  file is treated as being at 0.3.9 and runs the check of every Migration Step below; the checks are idempotent, so
  running all of them is safe. Besides the built-in ones (creating the state file, and refreshing the skills in (e)),
  the Migration Steps are:
  1. **Old tag and grammar spellings** (0.3.10: `P-C86`, `P-C90`, `P-C93`, `P-C103`; 0.3.17: `deferred until`). The
     check finds a rejected old spelling. Automatic: the rewrite of `migrate tags`, as in (f).
  2. **Removed settings** (0.3.10: `P-C78`, `TC-D81`). The check finds a `[ids]` letter key, a `[status.<kind>]` table
     or `[goals] word` in `dq-design.toml`. Automatic when each value equals the default (the keys are removed);
     manual when a project set its own words, because its docs then need converting.
  3. **Agent hooks** (0.3.11: `P-C104`, `P-C106`). A project that ran `init --agent-hooks` holds a copy of the hook
     launcher, `dq_design_hook.py`: the small script that the hook files of the AI tool (Claude Code and others) run,
     and that calls `dq-design agent-hook`. The launcher is a copy in the project and is not updated by a new release
     (`init` keeps one that exists, and the release entry of 0.3.11 told the user to delete it first). The check finds
     installed hooks that lack the `SubagentStart` event or the `PostToolUseShow` group, or whose launcher differs from
     the bundled one. Automatic: rewrite the launcher and the hook files.
  4. **The generated CI workflow of the project** (0.3.10: `P-C88`, `P-C97`). `init --ci github` writes
     `.github/workflows/design-site.yml` into the project that uses dq-design (not into the dq-design repository,
     except that this repository regenerates its own with `--from-source`); it checks the design and publishes the
     overview site, and it pins the tag of the dq-design that wrote it. Only a project that ran `init --ci github` has
     the file. The check is the existing notice `workflow-pin-old`, a pin older than the running tool. Automatic:
     regenerate the file.
  5. **Archive the superseded decisions** (0.3.12: `P-C115`). The check finds the finding `decision-unarchived`.
     Automatic: `dq-design archive`. A project that chose to baseline that finding instead is a choice of the user, so
     the step asks first.
  6. **Renamed finding kinds in the project's files** (Unreleased: `P-C140`, `TC-D138`). The check finds an old kind
     name in a `[checks]` setting or in `design-baseline.txt`. Automatic: write the new names. It lets a later release
     drop the aliases that read the old names.

  Not Migration Steps: the new always-on finding kinds (the project fixes, baselines or disables them; `check` reports
  them), the changes of the JSON output (`c_folded`, `q_open`, `"kind": "item"`, `decide`), the generated files that
  `build` rewrites, and the new settings that have defaults.

- **(j) The CI workflow step runs in every release** (added after the first merge, 2027-01-01). A pin of the generated
  workflow goes stale with every release, not once, so `ci-workflow` cannot be tied to the release that introduced the
  workflow (0.3.10): a project that migrates from 0.3.17 to 0.3.18 would keep a workflow pinned to 0.3.17. Like the
  refresh of the skill stubs, it names no release and runs in each migration. The notice `workflow-pin-old` of `check`
  (`CX-D32`) then has nothing left to say, because the gate stops a project at an older release until `init` has
  refreshed the pin, so it goes (`TC-D149`, `TC-I161`).

## Not in this change

- An authoring check that a release with a breaking change ships a Migration Step. Raise it as its own later change;
  for now it is only recorded here, and the user does not want it taken further yet. It is a check that runs when
  someone develops dq-design itself, not in a project that uses it. This change makes a Migration Step something a
  release ships, but nothing makes the author of a release remember to write one. A change of a tag spelling or a file
  location released without its Migration Step passes the tests, and a project that takes the release then fails with
  errors the tool cannot fix, or is silently wrong, while `init` says there is nothing to migrate. The check would
  compare the new release with the previous one and flag a change that needs a Migration Step and has none. Three ways
  were considered:
  - Require that each `CHANGELOG.md` entry recording a change of a finding kind or subject (`TR-D5`) names a
    Migration Step id, or says explicitly that no migration is needed. It cannot be written until Migration Steps
    exist and `CHANGELOG.md` has somewhere to name them.
  - Keep a small project built at the previous release in the tests, run the new release's `init` and then `check` on
    it, and treat a new finding that no Migration Step cleared as a missing Migration Step. It is the most accurate
    and the most work to keep current, and it is a testing design of its own.
  - Add a line to `RELEASE-INSTRUCTIONS.md` asking the releaser whether the release needs a Migration Step. It is the
    cheapest and relies on a person remembering.
- How `RELEASE-INSTRUCTIONS.md` bumps the version that the gate reads. The decisions that this change spawns settle it.

## Questions to settle when accepted

1. *(done; by TC-D142)* Where does the running version come from, and how does `RELEASE-INSTRUCTIONS.md` bump it, so that the gate, the
   stamped skills and `pyproject.toml` cannot disagree?
2. *(done; by TC-D141)* What exactly does the state file hold (the version, the completed Migration Steps, a date), and is its name and folder fixed
   by a decision like the other project files (`MI-D5`)?
3. *(done; by TC-D143)* Which commands are exempt from the gate besides `init`, `--version`, `--help` and `skill` (for example
   `--show-config`), and which exit code does the gate use?
4. *(done; by CX-D60)* The tag rewrite of `migrate tags` may change the tag of an approved decision, which the approval guard allows only
   for that command (`tag_grammar.guard_rewrite`). How does the guard recognise the same rewrite when `init` makes it,
   without opening a way around the guard for any other edit, and does that fit clause (g)?
5. *(done; by TC-D145)* Is the check of a Migration Step (its idempotent test) part of the Migration Step's definition in the package, and
   how is a Migration Step with no check shown as pending until `init --done` records it?
6. *(done; by TC-D144)* **Removed settings break the config load.** A `dq-design.toml` that still sets a removed setting (Migration Step 2 of
   clause (i)) stops every run with the unknown-key error (exit 2), so a project that needs the step could never reach
   `init`. The gate and `init` must read the settings file leniently. How far does the lenient read go, and which
   errors does it still report?
7. *(done; by TC-D141)* **Finding the state file needs the settings.** The state file lives in the design folder, which is itself a setting
   (`dq-design.toml`). The gate must find it even when the settings file is in an old form, and even when it is
   missing. Is the state file's place fixed (for example next to `dq-design.toml`), or found through the settings, and
   what does the gate do when the settings cannot be read at all?
8. *(done; by TC-D144)* Should `init` end by listing the finding kinds added since the state version, so that the user is told which new
   findings to fix, baseline or disable, as a manual Migration Step? The kinds added since 0.3.9 include `titles`,
   `rationale`, `decision-too-long` and `id-unreserved`.
9. *(done; by TC-D145)* Are `live-status.js` and `live-status.lock` (written beside the overview since 0.3.15, `P-C130`) ignored by git
   automatically? If not, a Migration Step adds them to `.gitignore`. This was not verified when the list was made.
