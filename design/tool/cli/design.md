# Command line

*Depends on:* `MI`, `MC`, `CX`, `CS`, `CR`, `OV`.
*Used by:* `TR`.

The `dq-design` command and `python -m dq_design` (`src/dq_design/build_overview.py`, `main`).

## Decisions

- **TC-D1** *(superseded; by TC-D59)* **The first set of commands.** Archived: see archive.md.
- **TC-D2** *(approved)* **Check writes nothing.** `check` writes nothing: no page, no Markdown.
- **TC-D3** *(approved; modified by TC-D29, TC-D32, TC-D144)* **Init writes a starter and never overwrites.** `init` writes a starter `dq-design.toml` and a one-subsystem docs tree, and never
  overwrites a file.
- **TC-D4** *(approved)* **Root defaults to the git top level.** `--root` defaults to the git top level of the current directory; nothing is derived
  from where the package is installed.
- **TC-D5** *(approved)* **Exit codes.** Exit 0 when clean, 1 when `--strict` meets a finding the baseline does not allow, 2
  for an unusable configuration, docs tree or baseline.
- **TC-D6** *(approved)* **Package entry points.** The package runs as `python -m dq_design` and as the console script `dq-design`.
  Messages and generated files name `python -m dq_design`, never the old `docs/build-overview.py`.
- **TC-D7** *(approved; modified by TC-D33)* **Starter example change.** The starter tree that `init` writes also holds one example change, `P-C1` in the
  changes folder, scoped to the project and `open`, so that it can be edited or deleted without a finding.
- **TC-D8** *(approved; modified by TC-D83, TC-D36, TC-D49)* **The skill command.** Add a `skill` command (`dq-design skill` / `python -m dq_design skill`) that serves a
  version-matched AI usage skill directly from the installed package using the discovery-stub pattern. The package
  bundles a compact workflow guide (extracted from the generic design-workflow rules in `CLAUDE.md`) and the reference
  docs (`docs/conventions.md`, `docs/model-files.md`, `docs/readme-format.md`) as package data read via
  `importlib.resources` (no new runtime dependency, keeping `TR-D13`). `skill` prints the compact guide to stdout and,
  when run inside a repository with `dq-design.toml`, prepends the effective project settings (docs folder, non-default
  status words, and `[approval] bypass_env`) so the agent uses the project's actual conventions immediately.
  `skill --references` lists the bundled references, `skill --reference <name>` prints one reference on demand for
  progressive disclosure, and `skill --full` prints the guide followed by all references. `skill install-stub` writes a
  small, stable discovery `SKILL.md` stub (trigger frontmatter, CLI resolution, and the `dq-design skill` command) into
  a target skills directory without overwriting an existing file unless `--force` is given; this repository keeps the
  same stub at a standard path and trims its own `CLAUDE.md` to repository-specific contributor guidance.
- **TC-D9** *(approved; modified by TC-D142)* **Version on the command line.** Surface the installed `dq-design` version on the CLI so a shadowed global install is
  immediately obvious: `-V` / `--version` prints `dq-design <version>` and exits `0`; `--show-config` begins with a
  `# dq-design <version>` TOML comment header; and `skill` always starts with a version header
  (`**dq-design version:** \`<version>\``) whether or not a `dq-design.toml` is loaded. The version comes from
  `importlib.metadata` (falling back to `dev` when package metadata is unavailable).
- **TC-D10** *(approved; settles TC-Q1, TC-Q2; revised 2026-12-14)* **The ready command.** Extends `TC-D59` (which supersedes `TC-D1`): add a read-only `ready` command (`dq-design ready` /
  `python -m dq_design ready`) that writes nothing (`TC-D2`), takes `--root` for the repository root (`TC-D4`), includes
  the installed `dq-design` version in its output (`TC-D9`), and supports view modes (`--blocked`, `--waiting`,
  `--next`, `--order`, `--tracks`, `--explain`, `--worktrees`, `--since <ref|date>`), filters (`--layer`,
  `--subsystem`, `--kind`, `--status`, `--target <id>` for subtree/change scoping so it does not collide with
  `--root`), and output options (`--ids`, `--json`, `--field <name>`, `--limit <n>`).
- **TC-D11** *(approved; revised 2026-12-31)* **Migration guide reference.** Extends `TC-D8`: bundle a version-matched migration guide as `migrate.md` under
  `dq-design skill --reference migrate.md`, single-sourced at `src/dq_design/skill/references/migrate.md` (not
  duplicated into `docs/`; the reference-sync test only compares references that have a `docs/` manual counterpart)
  and included in `skill --references` and `skill --full`. The guide documents an end-to-end workflow for adopting
  `dq-design` in an existing repository — (1) inventory legacy docs and real source/test paths first, (2) propose
  layers (avoiding `P` when `project_prefix = "P"`), `<L><S>-` subsystems (`CX-D10`), file mapping, and up-front
  choices for human review before writing files, (3) map vision/principles to foundation decisions (noting non-code
  subsystems need no `implementation.md`), efforts/`PLAN.md` to changes and subsystem implementation items, spikes/findings to
  `research/<id>-<slug>.md`, superseded decisions in place, crosswalk to `design/MIGRATION.md`, and archived originals
  to `design/history/` normalised to LF, (4) configure `dq-design.toml` (`[source]`, `[evidence]`, `[checks] manual`)
  and `.gitattributes` (`TR-D9`), and (5) verify with `build --markdown` and `check --strict`, baseline only
  user-approved legacy gaps, install the discovery stub, and update `CLAUDE.md`/`AGENTS.md` — and preempts the common
  conversion gotchas (`prefix-layer`, `depends-unfinished`, bidirectional `settled by`/`settles`, `change-unfinished`,
  Windows CRLF in archived files, and expected `notice[newly-approved]` on historical approval dates). Update
  `src/dq_design/skill/guide.md` and the discovery stub (`src/dq_design/skill/SKILL.md`, `skills/dq-design/SKILL.md`)
  to advertise `migrate.md` and trigger on migration/adoption requests.
- **TC-D12** *(superseded; by TC-D40)* **Companion skills bundled.** Archived: see archive.md.
- **TC-D13** *(approved; revised 2026-12-13; modified by TC-D42, TC-D147)* **Version marker on stubs.** Extends `TC-D8`, `TC-D9`, `TC-D40` (which supersedes `TC-D12`): stamp
  every bundled skill stub with a version marker so installed stubs can be checked for staleness. When
  `dq-design` runs against a repository, if any bundled skill stub is installed in the repository's skill directories
  (such as `.agents/skills/`, `.claude/skills/`, or `skills/`) and its version marker is missing or out of date
  relative to the running `dq-design` package, emit a message advising the user to refresh it with
  `dq-design skill install-stub --force` (naming the out-of-date stub path).
- **TC-D14** *(approved; settles TC-Q3)* **Git calls isolated from global config.** Extends `TC-D4`: isolate `dq-design`'s read-only git calls
  (`git.run_git`, `git.default_root`, `git.extract_tree`) from unreadable global and system git configuration only as a
  retry fallback when a normal git call exits non-zero (retrying with `GIT_CONFIG_GLOBAL=os.devnull`,
  `GIT_CONFIG_NOSYSTEM=1`, and `-c safe.directory=<repo>` or `*` as needed) and capture git `stderr` on failure instead
  of swallowing it. When `git.default_root()` fails, include git's `stderr` in the error message so environment or
  config failures are distinguishable from running outside a git repository (`P-C26`).
- **TC-D15** *(approved; settles TC-Q4)* **Root found by walking up.** Extends `TC-D4` and `TC-D14`: when `git rev-parse --show-toplevel`
  fails, resolve the default `--root` by walking up from the current working directory looking for `dq-design.toml`
  before failing and asking for `--root`, so commands work even when `git` is unavailable or blocked in a sandbox. Use
  the same fallback resolution in `skill` when `--root` is omitted (`P-C25`).
- **TC-D16** *(approved)* **Ready and AI flags.** Extends `TC-D10`: add `--ready` (show only ready items, the previous default) and
  `--ai` (include an AI guidance header and next-step summary in text output, or attach structured guidance in `--json`
  per `OV-D30`) to `dq-design ready`. Calling `dq-design ready` with no mode flag (`--ready`, `--blocked`, `--waiting`,
  `--next`, `--order`, `--tracks`) selects the combined default view (`OV-D30`, `P-C25`).
- **TC-D17** *(approved; modified by TC-D78, TC-D41)* **Compact discovery stub.** Extends `TC-D8`: compact the `dq-design` discovery `SKILL.md` stub for fast,
  low-token read-only queries: (1) add "what's next" trigger phrases (e.g., "what's next", "what to work on next",
  "ready work") to the frontmatter `description`; (2) replace the multi-step "Resolve the CLI for this repository"
  section with a static `DQ_DESIGN` command definition injected by `dq-design skill install-stub` (detecting whether the
  target repository is the `dq-design` repository itself via `src/dq_design/` or a consuming repository); and (3) add a
  brief "Quick read-only queries" section pointing directly to `ready --ai`, reserving `dq-design skill` for editing
  design docs or loading conventions (`P-C25`).

- **TC-D18** *(approved; revised 2026-12-31)* **Stub triggers on any record id.** Extends `TC-D8` and `TC-D17`: the discovery stub's `description` triggers on any
  mention of a change, decision, question, research or implementation id (such as `P-C28` or `OV-D27`) and on a request
  to implement, accept or work on one, and its body says to run `DQ_DESIGN skill` and read all of it first. The skill
  guide gains a "Taking on a change" section: accept the change, put every open question to the user and wait (never
  answer them or start coding first), record the decisions and implementation items and list them in `Spawned:`, implement, mark the
  change `done` last. This repository's installed stubs are regenerated with `skill install-stub --force`
  (`P-C29`).

- **TC-D19** *(approved)* **UTF-8 everywhere.** Extends `TC-D5`: all text the tool and its tests read or write is UTF-8,
  whatever the platform's default code page. The tool opens every text file with `encoding="utf-8"` (and
  `newline="\n"` when writing), and `main()` reconfigures `sys.stdout` and `sys.stderr` to UTF-8, so output piped or
  redirected on Windows is UTF-8 and not the console code page. The tests decode the tool's output as UTF-8 and do not
  set `PYTHONIOENCODING` to make that work (`P-C31`).

- **TC-D20** *(approved; revised 2026-12-13)* **Stubs for every agent.** Extends `TC-D8` and `TC-D40` (which supersedes `TC-D12`): `skill install-stub` and `init` install the bundled
  stubs into the skills folder of each agent tool that is installed, and add `--claude` and `--agents` flags to force
  one. (1) `.claude/skills/` is installed when Claude Code is detected, and `.agents/skills/` when Antigravity or
  OpenCode is detected. (2) A tool is detected when its command (`claude`, `antigravity`, `opencode`) is on `PATH` or
  its per-user folder exists (such as `~/.claude`). (3) `--claude` forces the `.claude/skills/` install and `--agents`
  forces the `.agents/skills/` install; each flag skips detection for its own folder only, and both together install
  both. A folder with no flag still follows detection. (4) When nothing is detected and no flag is given, nothing is
  installed and the tool says so, naming `--claude` and `--agents`; it exits 0. (5) No overwrite without
  `--force` (`TC-D8`), the version marker is stamped, `DQ_DESIGN` is injected, and `--target` still names any
  other folder. (6) `TC-D13` already checks `.claude/skills/`. A test keeps this repository's `.claude/skills/` copy in
  sync with the bundled stub, as the superseded `TC-D12` did for `.agents/skills/` and `skills/` (`P-C30`).
- **TC-D21** *(approved; modified by TC-D28, TC-D31, TC-D61, TC-D63, TC-D65)* **One table of AI agents.** Extends `TC-D20`: one table of AI agents in a new module `src/dq_design/agents.py` serves both
  the agents installed on the computer and the agent that is calling the tool. (1) Each agent is a record with its name,
  its command, its per-user folder, its own environment variable and its skills folder. The first release holds Claude
  Code (`claude`, `~/.claude`, `CLAUDECODE=1`), OpenCode (`opencode`, `OPENCODE=1`), Antigravity (`agy` and
  `antigravity`, `~/.gemini/antigravity-cli`, `ANTIGRAVITY_AGENT=1`) and Pi (`pi`, `~/.pi`, `PI_CODING_AGENT=true`), as
  observed in `TC-R1` on Windows. (2) An agent is installed when its command is on `PATH` or its per-user folder exists,
  as in `TC-D20`; nothing is run. (3) The caller is found by the per-agent variables first, using exact names only (never
  a prefix, and never `ORCA_*` or `CLAUDE_CODE_PLUGIN_DIRS`, which Orca sets in every terminal); when none is set, a
  non-empty `AI_AGENT` names the caller, reported as its raw value when it is not in the table; with neither, the caller
  is not an agent. (4) The code reads the variables it needs and never prints or logs the environment. (5) `skill
  install-stub` and `init` use this table instead of their own, which also finds Antigravity as `agy` and adds Pi.
  (6) `--show-config` prints the agents found installed and the detected caller; no other output changes (`P-C32`).
- **TC-D22** *(approved; modified by TC-D60)* **Next line after a clean check.** Extends `TC-D10`: a `check` run that ends with no new findings prints one more line on stdout,
  after the existing output and without removing any of it, that says what to do next. (1) The line is printed on every
  such run, whoever calls it, and also when known findings are held in the baseline; it is not printed when the run has
  new findings or problems. (2) It starts with `Next:` and follows the first state that applies, from the same ranking
  as `ready --next`: `Next: implement <id> (run ready --next for details).`, `Next: the user must settle decision <id>
  before work can continue.`, `Next: the user must answer question <id>.`, `Next: close change <id> (everything it
  spawned is done).`, or `Next: nothing left to implement.`; items blocked on something outside the repository are named
  with what blocks them. (3) When the run also writes JSON (`--json`), the document gets a top-level `next` key with the
  state, the id and the same sentence, as `ready --json --ai` has its `ai` key (`TC-D10`). (4) The line is the output of
  the `ready` query run in process on the model already built, so a clean `check` does not build twice (`P-C32`).
- **TC-D23** *(approved; revised 2026-12-31)* **Target option for the Next line.** Extends `TC-D22`: `check` (and the default command) takes `--target <id>`, which limits only
  the `Next:` line. (1) The id is a change, implementation item, decision or question, scoped as `ready --target` scopes it
  (`TC-D10`): a change covers what it spawned and what those depend on. An unknown id is an error and exits 2, as it
  does for `ready`. (2) Nothing else changes: the checks, the findings, the baseline, the summary line and the exit
  status cover the whole repository, so `check --strict --target <id>` passes and fails exactly as `check --strict`
  does. (3) With a target, the `Next:` line follows the states of `TC-D22` but looks only inside the target, so it never
  names an item outside it, and it also says when a decision, question, review or closing in the target is waiting on
  the user. When nothing in the target is left, it says so and names the target (`Next: nothing left to implement in
  <id>.`). The line is still printed only when the run has no new findings (`TC-D22`), and the JSON `next` key follows
  the target. (4) The skill guide tells an AI that is implementing a change to run `check --strict --target <change id>`
  after each implementation item and follow its `Next:` line, in place of running `ready --target <change id>` (`TC-D22`).
- **TC-D24** *(superseded; by TC-D60)* **Build is the one refresh and verify command.** Archived: see archive.md.
- **TC-D25** *(approved; modified by TC-D78, TC-D35, TC-D47; revised 2026-12-31)* **Skill guide covers project rules.** Extends `TC-D8`: the skill guide (`src/dq_design/skill/guide.md`) and the bundled
  references cover what a project would otherwise restate in its own CLAUDE.md (`P-C35`). (1) The guide says in one
  sentence what `<docs>/README.md` is for: it names the layers and subsystems (each with its id prefix and folder) that
  the overview, the id prefixes and the checks are built on, and `readme-format.md` has the grammar. (2) The guide no
  longer sends an AI to `STATUS.md`: it starts at the README and runs `dq-design ready --ai` for what is next. The
  sentence that `build` regenerates `STATUS.md` stays, and `migrate.md` stops telling an adopting project to point its
  CLAUDE.md and AGENTS.md at it. (3) The guide says that files under `[layout] history_dir` are registered but not
  counted, and that a reference to an id found only there is reported. (4) `migrate.md` recommends that a migrated
  project keep a map from its pre-migration ids and files to the new ones, and point to it from its CLAUDE.md. Which
  installation of the tool a project runs stays project-specific; the guide says only that a project may record such a
  rule in its own CLAUDE.md. The "only the user approves" wording is unchanged. (5) *Taking on a change* gets a step
  before the implementation items are implemented: the AI asks the user whether to commit the acceptance (the change set to
  `accepted`, the answered questions, the recorded decisions and implementation items), also when the user said "implement" in the
  same turn, unless the prompt explicitly says to commit, and then it commits without asking; the commit message is
  the user's to approve. (6) *Implementing the design, item 2* drops the route that records a small gap as a
  `*(proposed)*` decision: an unclear, wrong or missing design becomes an open question or a proposed decision for the
  user to settle, goes in the implementation item's `Blocked By`, and stops that implementation item; an implementation item is not marked `done` while a proposed
  decision stands behind it. `conventions.md` and `migrate.md` are cleared of the small-gap wording if they repeat it.
  (7) *Item 4* (find work) keeps `dq-design ready --ai` and `dq-design ready --ai --target <id>`, drops the other
  flags and the `grep` fallback, and adds one line that `ready --help` lists the rest.
- **TC-D26** *(superseded; by TC-D27)* **Init explains the README.** Archived: see archive.md.
- **TC-D27** *(approved; settles P-C35 questions 2 and 3; modified by TC-D28)* **Init sets up agent instruction files.** Replaces `TC-D26`: `init` explains the README and
  sets up the agent instruction files. (1) `INIT_README` gets text near the top that says what the file is for (it
  names the layers and subsystems the tool is built on), that the first layer is the lowest, that a prefix is the layer
  letter plus one or two letters, and where the grammar is (`dq-design skill --reference readme-format.md`); and under
  the layer heading a sentence, written as an example the project replaces, saying what the layer is for and what
  belongs in it. The parser ignores this prose (`readme-format.md`). (2) The same text is in `examples/minimal/`'s
  README and in `readme-format.md`, and a test keeps the three in step. (3) `init` writes a short section that points
  to the `dq-design` skill and says where the project's own design facts go, into the project's agent instruction
  files as `TC-D28` says; the section names no project-specific rule (`P-C35`).
- **TC-D28** *(approved; modifies TC-D21 and TC-D27; modified by TC-D33)* **One real instruction file and links.** The agent instruction files of a project are one real
  file and links to it, so the section of `TC-D27` is written once. (1) *The files.* `AGENTS.md` (read by OpenCode, Pi
  and others), `CLAUDE.md` (Claude Code) and `GEMINI.md` (Gemini CLI and Antigravity). The agent table of `TC-D21`
  gets an `instructions` field with each agent's file, and a Gemini CLI entry (command `gemini`, no per-agent variable,
  so it is only ever found installed and never names a caller). (2) *The real file* is the first of `AGENTS.md`,
  `CLAUDE.md`, `GEMINI.md` that exists as a real file (not a link, `(5)`); when none exists, `init` creates `AGENTS.md`.
  When more than one is a real file with different content, the section goes into the first in that order only, the
  others are left untouched, and `init` names them and says to merge them and run it again. (3) *The links.* For each
  installed agent whose file is not the real file, and for each of the three names that already exists, `init` makes
  that name a link to the real file, with a relative target; a name that is already a link to it is left alone, and a
  real file in its way is never replaced. (4) *Making a link* tries a symbolic link first. When that fails for any
  reason (on Windows, no privilege or Developer Mode, or `core.symlinks` off), it writes a pointer file: a short line
  saying the instructions are in the real file, and the real file's name as an `@` import on its own line, which Claude
  Code and Gemini CLI follow. The line printed for that file says it is a pointer and how to get a real link (turn on
  Developer Mode, `git config core.symlinks true`, delete the file and run `init` again); `init` still exits 0.
  (5) *Reading what is there.* A name counts as linked to the real file when it is a symbolic link that resolves to it,
  when it is a file that git checked out in place of a symbolic link (its whole content is the target path), or when it
  is a pointer file of (4). `init` reads these and never writes through them. (6) *The section* carries a begin and an
  end marker line; when the markers are in the real file, `init` does not write it again and never changes text outside
  the markers, so running `init` twice changes nothing (`TC-D2`, `TC-D3`). (7) *Output:* one line per file saying it was
  created, linked, written as a pointer, kept, or left as a separate real file. (8) *Testing.* Link creation, link
  reading and the agent detection are separate functions, so tests can replace them. Tests cover every case of (2) to
  (6) in a throwaway directory; a test that needs a real symbolic link first tries to make one and skips when the
  platform refuses; the refusal is also simulated (`OSError` with Windows error 1314, `PermissionError`,
  `NotImplementedError`) so the pointer fallback is tested on every platform; a case holds a file that git checked out
  in place of a link. The suite is run on Windows and in WSL (`P-C35`).
- **TC-D29** *(approved; modifies TC-D3; settles P-C34 questions 1, 2, 3, 4 and 7; revised 2026-12-14; modified by TC-D32, TC-D55)* **Pre-commit hook.** `init --hooks` writes a plain
  git pre-commit hook. (1) The hook is opt-in: `init` without `--hooks` writes none. With it, `init` writes
  `.githooks/pre-commit` and never touches `.git/hooks` or `.pre-commit-config.yaml`; the framework route is not
  offered (`TR-D19`). (2) `init` never changes git configuration. It prints the command that enables the hook, `git
  config core.hooksPath .githooks`, once per clone. (3) A hook file that already exists is never overwritten, merged
  or edited, as with every file of `TC-D3`; `init` says it was kept and prints the lines to add to it. (4) The hook
  runs `check --strict` (`TC-D2`, `TC-D60`, which supersedes `TC-D24`), so a commit never gets generated files that were not staged, and the
  baseline-growth notice of `CR-D5` shows in its output. (5) The hook runs only when the commit stages a file under
  the docs folder, the baseline file or `dq-design.toml`. The script is generated: the docs folder and the baseline
  path are read from the project's settings when `init` runs, not hard-coded as `design/`, and a comment in the script
  says to run `init --hooks` again after moving them. (6) The script is POSIX `sh`, written with LF line endings
  (`TR-D9`), so it runs under Git Bash on Windows. It prefers the project's `.venv` (`.venv/bin/python`, then
  `.venv/Scripts/python`) over the `python` on `PATH`, and when `dq_design` cannot be imported it stops with the
  install command and exit 1. It is created executable where the platform has an executable bit. (7) Output: one
  line saying the hook was written or kept. (8) Tests cover the written script for default and non-default settings,
  a kept existing file, no `--hooks` writing nothing, and running the script in a throwaway git repository (a clean
  tree passes, a new finding blocks, an unrelated commit skips the check); they run `sh` where it is available.
- **TC-D30** *(superseded; by TC-D32)* **Init as a loop of questions.** Archived: see archive.md.
- **TC-D31** *(approved; modifies TC-D21 and TC-D32; settles P-C36 questions 2, 3 and 4; modified by TC-D32)* **Init writes only when an agent runs it.** `init` writes only
  when an AI agent runs it. (1) *The test* is the calling-agent detection of `TC-D21`. It cannot tell a command the
  model chose to run from one the user typed inside the agent (`TC-R1`), which is acceptable: both are inside an
  agent. (2) *Not an agent.* The loop of `TC-D32` still runs to the end, asking every question and ending with all
  answers given. When it does, `init` writes nothing and prints a short message that `init` is meant to be run from
  the user's AI agent (for example by asking it to set up dq-design), then the full command line with every answer
  as an argument plus `--force-human`, and exits 1. (3) *`--force-human`* skips the test and writes, so the user
  can run the printed command, and CI, scripts and the tests are not blocked. It does not skip the questions: a run
  that gives neither every answer nor `--yes` still asks. (4) *An agent not in the table* (`TC-D21`) sets none of the
  signals and is treated as not an agent by (2); the message names `--force-human`. (5) *Departure from `TC-D3`.* This
  extends it: what `init` writes, never overwriting a file and repeating safely stay as `TC-D3` says; only who may
  call `init`, and when it writes, change. Callers that used `init` without answers (the tests, `healthly`) now give
  `--yes --force-human`, and `CHANGELOG.md` says so (`TR-D5`). (6) *Testing.* The detection is a function the tests
  replace; tests cover each turn of the loop, the dependent question, a wrong value asked again, the exit codes, the
  non-agent dry run and its printed command, `--yes`, `--force-human`, and a repeat run changing nothing.
- **TC-D32** *(approved; modifies TC-D3, TC-D29 and TC-D31; settles P-C38 questions 1, 2, 3, 4, 5, 6, 7 and 8; modified by TC-D31, TC-D33, TC-D55)* **Init loop uses existing answers.** Replaces `TC-D30`:
  `init` is a loop of questions that ends in the work, and a project that has been initialised supplies the
  answers it already has. (1) *One question list.* The questions are one table in code, each with an id, its default,
  what the answer affects, the option that carries the answer, and the earlier answer it depends on, if any. The prompt
  text, `init --help` and the skill guide are built from or checked against that table, and a test keeps them in
  step, as `TC-D27` does for the README text. A later change (the hook of `TC-D29` is the first) adds a question by
  adding a row. (2) *The questions.* Project name, docs folder, first layer and subsystem with their prefixes, the
  agents to install for, the instruction file (`TC-D28`) and the hook (`TC-D29`). License and owner are not asked.
  (3) *Where answers are kept.* Every answer `init` is given, on the command line or by `--yes`, is written to an
  `[init]` section of `dq-design.toml`, one key per question id, and the file is committed with the project. The
  section holds the answers only, not the release that asked each question. `config.py` accepts the section and
  `--show-config` shows it. (4) *Where an answer comes from.* For each question, in this order: the command-line
  option; the project's own files, for an answer that can be read from them (name and docs folder from `[project]`,
  layers, subsystems and prefixes from the README table, the instruction file from which of the three names is the
  real file (`TC-D28`), the hook from the hook file of `TC-D29`); the stored answer. When the files and the stored
  answer disagree, the files win, so a hand edit of the README is never undone. An answer found this way counts as
  given. A default is shown but is not an answer. (5) *A turn.* A question with no answer from (4) is asked. A
  question that depends on an earlier answer (the hook route only when a hook is wanted) is asked only once that
  answer is known, so the set of missing answers can grow from turn to turn, and the text says so. A wrong value (an
  unknown layer letter, a prefix that clashes), also one that was stored and no longer passes its check, is asked
  again with the reason. While any answer is missing, `init` writes nothing and prints only the questions still open,
  each with its default, what it affects and its option, in plain text addressed to the AI: put these to the user, do
  not answer them yourself, then run `init` again with the answers added. `--json` prints the same as data. A project
  initialised by a newer release is asked only the questions that release added. (6) *Exit codes.* 0 when `init` has
  done its work, 1 on an error or when it refused (`TC-D31`), and 2 while questions remain, so the AI can tell
  "asking" from "done" (`TC-D5`). (7) *`--yes`* accepts the default for every question that has no answer from (4),
  so in an initialised project it fills in only the new questions, and it ends the loop at once. It does not override
  `TC-D31`. (8) *A changed answer.* A command-line answer that differs from the stored one replaces it. `init` then
  adds only what is now missing (the skill stubs of a newly named agent, for example), never rewrites or overwrites an
  existing file (`TC-D3`), and says in one line which answer changed. (9) *A project from an older release.* One with
  no `[init]` section gets every answer that (4) can read from its files, is asked for the rest (the agents to
  install for, the hook), and then has all of them stored. (10) *Layer and subsystem.* The first layer and subsystem
  answers are stored and read back like any other, so an initialised project is never asked for them again. Which
  starter files an initialised project is still given is `P-C37`. (11) *Repeating.* When every answer is found, a
  repeated run changes nothing (`TC-D2`, `TC-D3`) and never overwrites a file. (12) *Departure from the superseded `TC-D30`.* It
  asked nothing in a repository that already had a `dq-design.toml` and took every default; that rule (its (6)) is
  gone, and the rest of the superseded `TC-D30` is restated here.
- **TC-D33** *(approved; modifies TC-D7, TC-D28 and TC-D32; settles P-C37 questions 1, 2, 3, 4 and 5; modified by TC-D34, TC-D144)* **Init writes only what is missing.** `init` writes a
  starter file, or a section of an instruction file, only when the project does not already have what it shows.
  (1) *The example change* is written only when the project has no change. A change is any `*.md` file under the
  changes folder, in any year folder. (2) *The example design layer* (the starter layer and subsystem row in the
  README and its `design.md`) is written only when the project has no design documents. A design document is a
  `design.md` or `implementation.md` under the docs folder, or a subsystem row in the README table. When either exists,
  nothing for the starter layer and subsystem is written. (3) *Judged on every run.* Both tests look at the project as
  it is now, not at whether `init` ran before: a project that has deleted its last change or all its design documents
  is given the example again, which the user accepted on 2026-12-10, as with any file `init` defines (`AGENTS.md`, for
  example) that a user removes. (4) *The instruction section.* The real
  instruction file (`TC-D28` (2)) has the section when it has the markers, or when it names the `dq-design` skill (the
  two words together, with or without backticks round the name), so a hand-written section is recognised. In either
  case `init` does not add the section. (5) *A section found without markers.* `init` writes nothing and prints one line
  that names the file, says it already names the skill, and says that wrapping that text in the markers lets `init` keep
  it up to date. (6) *Repeating.* A run is idempotent when the same version of dq-design runs again with the same effective
  parameters (the command line and the stored answers of `TC-D32`) and the project has not otherwise changed: it
  changes nothing and never overwrites a file (`TC-D2`, `TC-D3`). A file that `init` defines and that has since been
  removed is written again; this holds for `TC-D32` (11) as well. (7) *Departure from `TC-D7`.* It wrote one example change in every run that found its path free; only that
  condition changes, the content of the example does not. (8) *Testing.* Tests cover a project with changes, one with
  only a README row, one with only an `implementation.md`, one with none of them, a hand-written `CLAUDE.md` that names
  the skill, and a second run changing nothing.

- **TC-D34** *(approved; modifies TC-D33; settles P-C14 question 1)* **Local settings file is git-ignored.** `init` adds `dq-design.local.toml`
  (`MC-D8`) to the project's `.gitignore` when `init` writes, creating the file if there is none, appending one line
  and changing no other line. Like `TC-D33` it is judged on every run: nothing is written when git already ignores that
  file name (`git check-ignore`).

- **TC-D35** *(approved; modifies TC-D25; modified by TC-D38; revised 2026-12-31)* **A gap is recorded once.** A gap in the design found while implementing is recorded once, as
  a proposed decision or as an open question, never both. A `*(proposed)*` decision is for when the implementer can say
  what the answer should be; the proposal is the request for approval, so no question asks for it. An open question is
  for when the implementer cannot recommend an answer (it needs facts or a preference only the user has). Its id goes in
  the implementation item's `Blocked By` and the implementation item stops, as in `TC-D25` (6). The guide, `conventions.md` and the Orca companion
  skill say so. No check reports a redundant pair: it cannot tell one from a question that existed before its proposal.
- **TC-D36** *(approved; modifies TC-D8; settles P-C44 questions 1, 4 and 5; modified by TC-D125; revised 2026-12-27)* **Implement workflow is part of the skill.** The workflow for implementing a
  change or a goal is part of the `dq-design` skill, not a companion skill. Its text is package data, served by
  `dq-design skill --implement`; it is not a reference, and `skill --full` does not print it. The guide and the discovery
  stub only say when to run that command. It replaces the guide's rule for implementing a change, including the
  instruction `TC-D23` added there; the rule for implementing everything that is ready, which has no change or goal as
  its target, stays. `dq-design-orca` does not change.
- **TC-D37** *(approved; settles P-C44 questions 2 and 3; modified by TC-D38, TC-D125, TC-D47, TC-D56, TC-D67, TC-D68 and TC-D95; revised 2026-12-31)* **The implement run.** The run that `TC-D36` serves. The parent is the
  session the user talks to, and it is given a change or a goal as the target.
  (1) Before any code, the parent settles everything the target needs with the user: it accepts the open changes, puts
  their open questions to the user, gets the decisions approved and records the implementation items.
  (2) It asks once whether to commit after each implementation item. The answer covers the whole run and the commit messages, which
  the parent writes without asking again and lists at the end. With permission, the settled design is committed before
  the first implementation item. Without it, the run goes on, stages each finished implementation item and proposes one commit message at the end.
  (3) The parent takes the next implementation item from `dq-design ready --target <id> --ai` and gives it to a subagent, which
  implements it with its code, tests, docs and status updates, runs the tests and `build --strict`, and returns. A
  subagent never commits.
  (4) The parent reruns `build --strict`, looks over the changed files without doing a full code review, commits or
  stages, and takes the next implementation item. If a commit fails, the run stops with the work staged.
  (5) At the end, a change whose `Spawned:` work is all finished is marked `done`. Only the user marks a goal `done`, so
  the parent asks.
  (6) When the target needs only one implementation item, and where the agent has no subagents, the same steps run in the current
  session.
- **TC-D38** *(approved; modifies TC-D35 and TC-D37; modified by TC-D94; revised 2026-12-31)* **What an implementer does with findings.** What an implementer in a `TC-D37` run does with what it
  finds. (1) A gap is something the approved decisions do not settle that changes behaviour, an interface or a file
  format; choices inside the code are the implementer's own. For a gap it records what `TC-D35` says, stops and returns
  the pending ids. The parent stops too and puts them to the user, because the unfinished work is still in the tree; once
  they are answered, a new subagent resumes the implementation item. (2) Anything needed for the implementation item to do what its `Covers:`
  decisions say, including tests for its edge cases, is part of the implementation item and is done, not recorded for later.
  (3) Anything else it notices, such as a cleanup, an improvement or a bug in other code, it records as an `open` change
  saying what was seen, where and during which implementation item, and carries on without fixing it. The file is committed with the
  implementation item, it is not added to the target's `Spawned:`, and the parent lists these changes at the end. (4) A subagent may do
  a research topic the target needs; the parent then stops for the user to act on the result.
- **TC-D39** *(superseded; by TC-D125)* **The worktree variant.** Archived: see archive.md.
- **TC-D40** *(approved; settles P-C45 question 2; modified by TC-D42)* **Companion skill removed.** The `dq-design-orca` companion skill is removed, and with
  it the code that bundles, installs and syncs companion skills. `dq-design` is the only skill the tool installs.
  It replaces `TC-D12`.
- **TC-D41** *(approved; modifies TC-D17 and TC-D125; settles P-C45 question 3; revised 2026-12-27)* **Stub points to the worktree variant.** The `dq-design` stub,
  its description included, always says to run `skill --implement --worktrees` for implementing with worktrees. It is
  the same wherever it is installed: `install-stub` does not look for Orca, which is decided when the text is served
  (`TC-D125`).
- **TC-D42** *(approved; modifies TC-D13 and TC-D40; settles P-C45 question 1)* **Leftover companion skill reported.** A leftover `dq-design-orca`
  skill is reported, and the tool deletes nothing. (1) One line on stderr on every `build`, `check`, `ready` and `skill`
  run, for each copy in the repository's `.agents/skills/`, `.claude/skills/` or `skills/` that carries the dq-design
  version marker. It is not a finding, does not change the exit status and stops once the folder is deleted. The user's
  home folder is not looked at. (2) When an AI agent is the caller (`TC-D21`), the report also tells it to delete the
  folder after asking the user and getting approval, with or without `--ai`. `skill install-stub` does not give this
  instruction.
- **TC-D43** *(superseded; by TC-D125)* **Worktree run takes items.** Archived: see archive.md.
- **TC-D44** *(superseded; by TC-D125)* **Commits with worktrees.** Archived: see archive.md.
- **TC-D45** *(superseded; by TC-D125)* **Worktrees without Orca.** Archived: see archive.md.
- **TC-D46** *(superseded; by TC-D125)* **Worktree run needs commit permission.** Archived: see archive.md.
- **TC-D47** *(approved; modifies TC-D25 and TC-D37)* **Commit question when accepting a change.** The commit question of `TC-D25` (5), and its approval of
  the message, apply when a change is accepted without being implemented. In a run of `TC-D37`, the one question of
  `TC-D37` (2) takes their place and covers the messages. A prompt that explicitly says to commit answers that question,
  and nothing is asked.
- **TC-D48** *(approved; modifies TC-D125; revised 2026-12-27)* **Duplicate numbers in a worktree run.** In a worktree run, two children can give a new record the same
  number. The parent does not ask the user: the record already on its branch keeps its id, and the one from the branch
  being merged gets the next free number, with every reference that branch added. The parent lists the old and new ids
  at the end of the run. An id that was on the parent's branch before the run never changes.
- **TC-D49** *(approved; modifies TC-D8; see CX-D24)* **Review citers of a superseded decision.** The skill guide tells the AI, when a decision is
  superseded, to review every decision that cites it and to search for decisions that depend on it without citing it.
  A decision whose own rule would change is superseded, and its citers are reviewed the same way. A revision (`CX-D24`)
  needs the user's approval, cites the new decision and says which one that supersedes.

- **TC-D50** *(approved; settles P-C52 questions 1, 2, 3, 4, 5 and 6; modified by TC-D58)* **Worktree setup command.** `dq-design worktree-setup`, a command of its
  own and not part of `init`, is run in a new git worktree and copies into it, from the main checkout,
  `dq-design.local.toml` (whether or not it is listed) and the files that `[worktree] copy` (`MC-D9`) names. (1) The
  main checkout is taken from git's list of worktrees; giving it on the command line is optional and overrides that.
  (2) A file that already exists in the worktree is kept, and the command says so. (3) Only files that git ignores
  are copied: a match that git does not ignore is skipped, and the command says so. (4) An entry that matches
  nothing is reported and does not fail the command. (5) The local file is copied as it is. When a relative
  `[projects]` `path` in it leads to a folder from the main checkout but not from the worktree, the command warns.
- **TC-D51** *(approved; modifies TC-D125; see TC-D50; modified by TC-D58; revised 2026-12-27)* **Children run worktree setup.** The worktree variant of the implement workflow
  tells each child to run `dq-design worktree-setup` in its worktree before anything else.
- **TC-D52** *(approved; modifies TC-D59; see TR-D20 and MC-D10; revised 2026-12-14; modified by TC-D53, TC-D103)* **Notify command.** `dq-design notify "summary" [--id ID]` sends a
  message to every configured URL. The title is the project name and the body is `ID: summary`, or the summary alone
  when no id is given. A message goes through a third-party service, so it carries the project name, any id and a short
  summary of what is needed, never code or file contents. With no URLs configured the command says so and exits 0, so a
  workflow can always call it. With URLs configured but Apprise not installed, or a send that fails, it reports an
  error, and the agent carries on.
- **TC-D53** *(approved; modifies TC-D52; modified by TC-D54, TC-D58)* **Delayed notify.** `notify "summary" --delay SECONDS --key KEY` sends after that time,
  unless `notify --cancel KEY` comes first.
- **TC-D54** *(approved; modifies TC-D53; see TC-R2; modified by TC-D55, TC-D56, TC-D57, TC-D58, TC-D103)* **Agent hooks start and cancel notifications.** Hooks of Claude Code, OpenCode and Antigravity start and
  cancel the delayed send: for a question, a permission prompt and the end of a turn, so that the user is notified
  after 60 seconds without an answer, and an answer or a new prompt cancels it. Where the agent has already waited 60
  seconds when the hook runs (Claude Code's end of turn) the message is sent at once. Antigravity has no event for a
  permission prompt, so it is not covered. A hook's message names the id found in the question's text, when there is
  one, and a fixed summary of what is needed; the agent records no current item for a hook to read. A hook does nothing
  when no URL is configured or dq-design is not installed, and never changes what the agent is permitted to do.
- **TC-D55** *(approved; modifies TC-D29, TC-D32 and TC-D54)* **Init installs agent hooks.** `init` installs the hooks, as it does the pre-commit
  hook: a new question, answered with `--agent-hooks` or `--no-agent-hooks`, so a project already set up is asked it
  on its next `init`. Yes writes committed project files for the agents named in `--install-for`. What a file already
  holds is kept. There is no other command that installs them.
- **TC-D56** *(approved; modifies TC-D37 and TC-D54; modified by TC-D70, TC-D58, TC-D61)* **Questions name their id.** The implement workflow has every question to the user name
  its id. An agent with no hook starts the delayed send (60 seconds) itself before it asks, and cancels it on the
  answer. A notification is also sent, with no delay, when an implement run finishes or stops, for example when a
  commit fails because the user is not there to give a passphrase.
- **TC-D57** *(approved; modifies TC-D54; see TC-R2)* **Claude Code permission prompt limits.** Claude Code raises no event when a permission prompt is refused or a
  question dismissed, and none for an approval until the tool ends. So its delayed send for a question or a permission
  prompt is sent only if the `permission_prompt` notification, raised about six seconds into a prompt that is still
  open, has come since; an answer within those seconds sends nothing. A later answer that raises no event can still
  send one message, which is accepted.
- **TC-D58** *(approved; modifies TC-D50, TC-D51, TC-D53, TC-D54 and TC-D56; modified by TC-D129)* **End-of-turn notifications can be suppressed.** End-of-turn hook notifications
  can be suppressed when an agent waits for other agents instead of the user, with no change to the committed hook files
  (`TC-D55`).
  (1) `dq-design notify --skip-end` suppresses the next end-of-turn hook notification for the project root and clears
  automatically once consumed by an end-of-turn event or on the next turn start (`UserPromptSubmit` in Claude Code,
  `session.execution.started` in OpenCode; not `PreInvocation` in Antigravity, which also fires mid-turn after tool
  calls). It needs no settings or configured URLs and exits 0.
  (2) `dq-design worktree-setup --child` additionally mutes end-of-turn hook notifications in that worktree for its
  lifetime.
  (3) Neither suppresses question or permission-prompt hooks, so a stalled permission prompt in a parent or child still
  notifies.
  (4) The worktree implement workflow tells each child to run `dq-design worktree-setup --child` instead of
  `dq-design worktree-setup`, and under Orca tells the parent to run `dq-design notify --skip-end` before ending its turn
  to wait for children.
- **TC-D59** *(approved; supersedes TC-D1; settles P-C58 questions 1 and 2; modified by TC-D84, TC-D52, TC-D60, TC-D62, TC-D64, TC-D77, TC-D112)* **The full command list.** The commands are `build`,
  `check`, `baseline update`, `init`, `skill`, `ready`, `worktree-setup` and `notify`. Omitting the subcommand defaults
  to `ready` (read-only) rather than `build`. The top-level parser accepts the shared options (`-V`/`--version`,
  `--root`, `--config`, `--show-config`, `--stale-days`) and every `ready` option (including `--ready` and boolean
  `--json`), and removes the `build`-only top-level options (`--strict`, `-o`/`--output`, `--markdown`, `--baseline`,
  `--update-baseline`, `--allow-new`, `--name`). Callers that build, check or update the baseline name `build`, `check`
  or `baseline update` explicitly.
- **TC-D60** *(approved; supersedes TC-D24; modifies TC-D59, OV-D24 and TC-D22)* **Build refreshes and verifies.** `build --strict` is the one
  command that refreshes and verifies. (1) `build` always writes `STATUS.md` and the changes index, as well as the HTML
  and the JSON; it no longer needs `--markdown`, and there is no way to turn the Markdown off. (2) `--markdown` is still
  accepted by `build`, and does nothing except print one line on stderr that it is deprecated and no longer needed; it
  is removed in a later release. A path given to it still names where `STATUS.md` goes, as before. (3) `build` runs the
  same checks as `check`, exits 1 under `--strict` on a new finding, and ends with the `Next:` line and the `next` JSON
  key when the run is clean, and takes `--target <id>`, exactly as `check` does (`TC-D22`, `TC-D23`). (4) `check` is
  unchanged and writes nothing (`TC-D2`); it is the command for a pre-commit hook or CI. (5) The stale-finding messages,
  the skill guide, the README and the manuals name `build --strict`, and `check --strict` only as the read-only variant.
- **TC-D61** *(approved; modifies TC-D21, TC-D125 and TC-D56; settles P-C59; revised 2026-12-27)* **Antigravity guide notes.** When `dq-design skill --implement`
  (with or without `--worktrees`) detects that the Antigravity agent is calling (`calling_agent(environ) == "antigravity"`,
  via `ANTIGRAVITY_AGENT`), the rendered `## Reaching the user` section notes that `dq-design notify` requires outbound
  network access and should be retried outside the command sandbox if blocked, carrying on only if the send still fails:
  "A summary is a few words on what is needed, never code or file contents. `notify` is safe to call when no URL is
  configured. Under Antigravity, `dq-design notify` needs outbound network access; if the command sandbox blocks it,
  retry outside the sandbox, and carry on only if the send still fails." For all other callers, the existing wording is
  unchanged.
- **TC-D62** *(approved; modifies TC-D59; settles P-C61)* **Help puts the command first.** The help puts the command first. (1) The usage line
  is `dq-design [shared options] <command> [options]`, and the top-level help lists the commands with one line each and
  says that `ready` runs when no command is given. (2) The top-level help shows only the shared options `-h`, `-V`,
  `--root`, `--config` and `--show-config`. (3) The `ready` options and `--stale-days` are still accepted before the
  command, exactly as `TC-D59` says, so scripts, hooks and the skill stubs keep working, but they are hidden from the
  top-level help. (4) `--stale-days` and the `ready` options are shown in the help of the commands that take them
  (`ready`, `build`, `check`, `baseline`).
- **TC-D63** *(approved; modifies TC-D21 and TC-D125; settles P-C63; modified by TC-D94; revised 2026-12-31)* **Implementer does not defer work to changes.** The implement guide (`skill --implement`
  and `--implement --worktrees`) steers an implementer away from deferring work to changes. (1) A doubt whether
  something is a gap or an observation is treated as a gap. (2) A decision the implementation item `Covers:` that the implementer
  cannot meet is a gap, or part of the implementation item, and never a change. (3) Before recording a change, the implementer looks
  for an open one with the same cause or symptom and adds to it; the subagent's or child's task says so, since it
  starts without the conversation. (4) A change is recorded only for something outside the implementation item that needs a decision
  or work of its own, not for each flaky test, each cleanup or each place the same thing recurs. (5) For each change it
  recorded, the implementer returns a one-line reason it is not part of the implementation item, which the parent checks before the
  commit. (6) The implementer also adds the change to the implementation item's `Known gaps` as `[tracked: <change id>]`, so it shows
  with the implementation item. (7) The parent tells the user as soon as the run has recorded 3 changes (the number is written in the
  guide text, not a setting), and asks before a third change from one implementation item is recorded. (8) The `Known gaps` check
  accepts a change id as a `[tracked:]` target, and counts a change as finished when it is `done`, `rejected` or
  `folded into`.
- **TC-D64** *(approved; modifies TC-D59; see TC-D21; settles P-C62; modified by TC-D69, TC-D66, TC-D68)* **The state command.** The `state`
  command remembers small pieces of state for one agent session: `dq-design state <key> [<value>] [--delete]
  [--scope <name>] [--parent-session <id>]`. (1) With a value it sets the key, prints nothing and exits 0. (2) Without a
  value it gets the key: it prints the value and exits 0, or prints nothing and exits 1 when the key is missing or
  deleted. (3) With `--delete` it deletes the key and exits 0; when a value is also given it deletes only when the key
  currently equals the value, and otherwise does nothing and exits 1. (4) A key matches `[a-z0-9._-]+` and a value is
  one line. (5) Every call needs a session identifier (`TC-D65`): when none is found, `state` prints an error and exits
  2, and never falls back to the working directory. (6) `dq-design skill --implement` (with or without `--worktrees`)
  sets `implement=loaded` in the calling session; nothing reads it yet. (7) `state` is a command of its own and is listed
  in the help like the others (`TC-D62`).
- **TC-D65** *(approved; modifies TC-D21; settles P-C62; modified by TC-D66)* **Where state lives.** Where state lives and who owns it. (1) The session
  identifier is one more field of each agent in the table of `TC-D21`: `CLAUDE_CODE_SESSION_ID` for Claude Code,
  `OPENCODE_SESSION_ID` for OpenCode and `ANTIGRAVITY_CONVERSATION_ID` for Antigravity (measured in P-C62); an agent
  without the field has no session, and a new agent is added when its variable has been measured. (2) State is stored in
  a folder named `state` inside the design docs folder (the folder `dq-design.toml` names), one JSON file per agent and
  session id, and the folder holds its own `.gitignore` containing `*` so that git ignores it without a change to the
  project's `.gitignore`. A file name uses only the characters of the session id that are safe in a file name. (3)
  Every `dq-design` call, not only `state`, first removes the state files last written more than 7 days ago (the number
  is in the code, not a setting), and a failure to remove one never fails the call. (4) A new session id (a `/clear` in
  Claude Code, for example) starts with no state.
- **TC-D66** *(approved; modifies TC-D64 and TC-D65; settles P-C62; modified by TC-D69, TC-D68, TC-D98)* **Subagent state layer.** A subagent has its own layer of state on
  top of its parent's. (1) A call reads layers from the innermost out: the first layer that has the key decides, and a
  tombstone (a deleted key) ends the search with the key missing. A set writes only the innermost layer. A delete
  writes a tombstone in the innermost layer, so the parent's value does not show through again for that subagent, and
  the parent's own layer is not changed. The parent's later changes are visible to the subagent unless the subagent has
  set or deleted that key. (2) Layers are found as follows. Antigravity: when `ANTIGRAVITY_ROOT_CONVERSATION_ID` differs
  from `ANTIGRAVITY_CONVERSATION_ID` the call is in a subagent, the layer is its conversation id and the parent layer
  is the root conversation id; nothing is passed. Claude Code (a subagent's environment is the same as its parent's,
  measured in P-C62): `--scope <name>` (or the variable `DQ_DESIGN_SCOPE`) names a subagent layer inside the session's
  own file, on top of the session layer. OpenCode (a subagent has its own session id and nothing names its parent):
  `--scope <name>` is the same, and `--parent-session <id>`, which the parent takes from its own
  `OPENCODE_SESSION_ID`, names the parent's session whose layer sits below. (3) `skill --implement` (with or without
  `--worktrees`) tells the implementer how to start a subagent, and only for the calling agent, to keep the guide short
  (`TC-D61` does the same for `notify`): Claude Code: "When you delegate work to a subagent, tell it to add `--scope
  <name>` (a short name, different for each subagent) to every `dq-design state` call. Its sets then stay in its own
  layer and its gets still see yours."; OpenCode: the same, plus "and to add `--parent-session <your
  OPENCODE_SESSION_ID>`"; Antigravity, an unknown agent and a caller that is not an agent: nothing. The guide does not
  mention `DQ_DESIGN_SCOPE`. A subagent that does not follow the instruction writes into its parent's layer; that
  limit is accepted.
- **TC-D67** *(approved; modifies TC-D37; settles P-C64; revised 2026-12-31)* **Tests run once per implementation item.** In `skill --implement` (not the worktree variant, whose
  parent runs the tests on the merged tree), the test suite runs once per implementation item. (1) The subagent runs the full test
  suite once, at the end of its work, and reports the command and its outcome. (2) The parent does not rerun the suite:
  it trusts the reported result and runs only `dq-design build --strict`. (3) When the subagent's report names no test
  result, the parent runs the suite itself. This replaces the rerun of the checks that `TC-D37` (4) describes, for the
  suite only.
- **TC-D68** *(approved; modifies TC-D37, TC-D64 and TC-D66; settles P-C68; revised 2026-12-31)* **Implementer records what it works on.** The implement guide has the AI
  record what it is working on with `dq-design state`. (1) Both guides (`skill --implement`, with or without
  `--worktrees`) carry one shared section, "Recording what you work on": on a goal, `state implementing-goal <id>` as
  soon as work starts; on a change, `state implementing-change <id>` as soon as work starts, after the goal call when the
  change is part of a goal, each later change replacing the earlier value; before each implementation item, `state
  implementing <id>`, the value moving on with each implementation item (a standalone implementation item needs only this one). (2) At the very end of
  the run the AI deletes each key it set with `state <key> --delete`, with no value. (3) When a `state` call fails, the
  AI stops and reports it. (4) In `skill --implement` the parent sets all three keys in its own layer, before it hands an
  implementation item to a subagent, and the subagent sets none. For Claude Code and OpenCode only (the agents that get the `--scope`
  sentence of `TC-D66` (3)) the guide adds one short sentence telling the parent to say so to the subagent; Antigravity,
  an unknown agent and a caller that is not an agent get no such sentence. (5) In `skill --implement --worktrees` the
  children are separate sessions that cannot see the parent's state: the parent sets the goal and change keys in its own
  session, and each child sets `implementing <item id>` in its own session before it starts and deletes it before it
  returns. The `--scope` sentence of `TC-D66` (3) is not changed there.
- **TC-D69** *(approved; settles P-C69; modifies TC-D64, TC-D66)* **Ready tells a subagent from its parent.** `ready` can tell a subagent from its parent,
  and the session records which implement guide it loaded, so that `ready --ai` can nudge (`OV-D45`). (1) `skill
  --implement --worktrees` sets `implement-worktrees=loaded` in the calling session next to `implement=loaded`, and a
  plain `skill --implement` deletes `implement-worktrees` from it; a failure to write or delete never fails the guide
  (`TC-D64` (6) says nothing reads `implement` yet: `OV-D45` now reads both). (2) `ready` takes `--scope <name>` and
  `--parent-session <id>` with the meaning they have for `state` (`TC-D66` (2)) and finds its layers the same way. (3) A
  caller is in a subagent when its layers include a subagent layer: a scope was given, or the layers are more than the
  session's own (OpenCode with `--parent-session`, Antigravity with a root conversation other than its own). (4) A
  caller with no session identifier has no state: `ready` reads nothing and never fails over state, and every other
  output of `ready` is unchanged by it. (5) The sentence of `TC-D66` (3) now says "to every `dq-design state` and
  `dq-design ready` call", in both guides.
- **TC-D70** *(approved; settles P-C70; modifies TC-D56)* **Guide covers the agent's hooks only.** The implement guide (both variants, in the shared
  section "Reaching the user") says only what applies to the calling agent's notification hooks, and the tool checks the
  project for them. (1) When the caller is Claude Code, OpenCode or Antigravity and its hooks are present in the project,
  the guide has one short line saying the hooks do the delayed send and the agent starts none itself, and has no "With no
  hook" bullet. (2) When the caller is one of the three and its hooks are not present, the guide has no hook line and
  keeps the "With no hook" bullet. A caller with no hooks (Pi, Gemini CLI, an unknown agent, or no agent) gets the same
  as that: nothing about hooks, and the "With no hook" bullet. (3) A caller's hooks are present when: for Claude Code,
  `.claude/settings.json` names `dq_design_hook.py` in at least one event and `.claude/hooks/dq_design_hook.py` exists;
  for OpenCode, `.opencode/plugins/dq-design-notify.js` and `.opencode/hooks/dq_design_hook.py` exist; for Antigravity,
  `.agents/hooks.json` has the `dq-design-notify` entry and `.agents/hooks/dq_design_hook.py` exists. A file that cannot
  be read or parsed means not present. (4) The test is one function in `agent_hooks.py`, built from the same checks that
  `init` uses to decide it has nothing to add, so the two cannot disagree. The bullet for when the run finishes or stops,
  and the Antigravity sandbox note on the notify line, are unchanged.
- **TC-D71** *(approved)* **Minimal default output.** The rule for what a command prints or the guide says, for `P-C75`. (1) A command's default
  output is the minimum an AI agent needs to act, and more comes with a flag (`--verbose`, `--json`, a section name).
  (2) A default output is cut when the cut saves more than about 500 bytes on a typical run, even if an agent then
  needs a second call for the rest: a second call costs 130 to 250 tokens, about 500 bytes (`TC-R3`). A smaller
  saving is not worth a second call. (3) Text that no agent acts on, such as the absolute paths of files written, may
  be cut whatever its size. (4) The rule is about the output an agent reads; a person's view (`STATUS.md`, the HTML
  pages, `--help`) is not cut for it. (5) The measure is bytes, converted to tokens with the ratio of each kind of
  output (`TC-D75`).
- **TC-D72** *(approved)* **Build prints one line.** `build` prints what it wrote as one line, for `P-C75` (`TC-R4` cut 1). Instead of one line
  per file with an absolute path (7 `wrote ...` lines and 1 `copies in ...` line, about 580 bytes, on every run) it
  prints `wrote N files (STATUS.md, the changes index, the HTML pages)` and the count of HTML copies written, and with
  `--verbose` it prints the list as it did. A line that carries a result is unchanged: the problem count, the
  findings line, the notices and `Next:`. Warnings and errors name their file as before.
- **TC-D73** *(approved)* **Guide has a core and references.** The guide has a core and references, for `P-C75` (`TC-R4` cuts 2 and 3; answer to question 4
  of `P-C75`). (1) `dq-design skill` prints a core: the starting point, what to run, and the rules that must never be
  broken ("IDs are permanent", "Only the user approves" with the bypass rule, and "put the open questions of `init` to
  the user, never answer them"). (2) The detail moves to `--reference` files: the `init` options and settings to
  `init.md`, and the procedures for superseding, modifying, settling and the change lifecycle to `decisions.md`; they
  join the references the guide already names. (3) Each reference is named in one line of the core that says when to
  load it (for example "before superseding or modifying a decision, settling a question or recording a change, load
  `decisions.md`"), so that an agent can tell what it has not read. (4) `conventions.md` stays the full contract: a new
  reference is a shorter statement of it and not a second source of truth, and a test fails when a rule the core names
  is missing from its reference or when a reference contradicts `conventions.md` in a fact the test lists. (5) A
  subagent's short text (`TC-R4` cut 4) is not made. It was looked at again once the core existed (2026-12-16): the
  core is 7.7 KB and a subagent needs most of it, so a separate text would save about 2 to 3 KB a subagent, and it
  would be a third text to keep in step with the core and `conventions.md`. The waste is the parent's `skill
  --implement` (8.6 KB), which half of the subagents loaded. "What to tell the subagent" tells a subagent to read
  `dq-design skill` and nothing else from the guide.
- **TC-D74** *(approved)* **Reference sections load alone.** A section of a reference can be loaded alone, for `P-C75` (`TC-R4` cut 5). `dq-design skill
  --reference <name> --section <heading>` prints the section whose heading matches (a case-insensitive prefix, with its
  subsections) and nothing else; a heading that matches nothing or more than one prints the list of headings and exits
  2. `--references` lists the headings of each file. Without `--section` a reference is printed whole, as now. The
  option is additive: nothing that works today changes (`TC-D8`).
- **TC-D75** *(approved; modified by TC-D86; revised 2026-12-31)* **Snapshot of output sizes.** A snapshot of output sizes holds each cut, for `P-C75`. (1) `design/token-baseline.json`
  holds the size in bytes of each measured output (a clean `build --strict`, `skill`, `skill --implement`, `ready --ai`,
  `ready --next --ai` and the like) on the test fixture, not on this repository or healthly, so that a changed number
  means a changed tool and not a changed tree. (2) A test regenerates the numbers and fails when one is above the
  snapshot, and also when one is below it, with a message to run `baseline update`, so that the snapshot only shrinks,
  like `design-baseline.txt`, and a cut is recorded in the commit that makes it. A small tolerance may allow for
  trivial wording changes. (3) `measure --compare` prints, per output and per scenario (the five of `TC-R3`: what is
  next, implement one item, settle a question, run the checks and fix findings, record a new change), the size
  before and after and the saving, in bytes and in tokens at the ratio of the kind of output; it also runs against this
  repository and healthly, whose numbers drift as items are added and are not snapshotted. It is built from
  `tools/token_measure.py` and the three layout scripts. (4) An implementation item that cuts size cites the diff of
  the snapshot in its `Evidence`. (5) Real token counts are not used in the tests; they recalibrate the ratios once per
  release. (6) Bytes only: words appear in the report only. (7) `P-C73` and `P-C74` are related work: their implementation items count
  toward the snapshot but are not absorbed.
- **TC-D76** *(approved)* **Design file layout stays.** `P-C75` leaves the layout of the design files and their grammar alone (`TC-R5`:
  `show` recovers most of what the layout costs, and the rest is under 2 K tokens a session). A later change to a
  finding kind, a subject or the grammar for the sake of size must state its cost to healthly and go in `CHANGELOG.md`
  (`TR-D5`). The idea of moving done implementation items to a second file is looked at again once `show` exists and
  the snapshot of `TC-D75` shows how much of a session the reads of `implementation.md` still are.
- **TC-D77** *(approved; modifies TC-D59; settles P-C73 questions 1, 2, 3, 4 and 5; modified by TC-D82)* **The show command.** `dq-design show <id>...` prints the
  definition of each id, so an agent no longer finds an id with grep and reads it with a guessed sed range. (1) It is a
  subcommand of its own, read-only, and writes nothing. (2) Each id prints from its heading or tagged line to the start
  of the next sibling, under a short header with its kind, status, blockers, and file and line. Several ids go in one
  call, and an id prints once per call. `--brief` prints only the header, the title and the first paragraph, and
  `--json` gives the same data for machines. (3) It follows references forward without being asked, because its reader
  is an AI: for an implementation item it also prints each decision in `Covers`; for a decision that is `superseded by`
  or `modified by` another it also prints that other decision, and so on down the chain, with cycles cut. A superseded
  decision prints as its header, heading and tag only, followed in full by its successor. Other kinds (decision,
  question, research topic, change, goal) print only their own definition. Ordinary citations in the text are not
  followed. Each added section is headed with why it is there (for example `covered by TC-I62`). `--no-follow`
  prints only the ids asked for. (4) An implementation item prints whole: `Summary:`, `Covers`, `Deliverables`, `Done
  when`, `Evidence` and the `Coverage` rows of its decisions, since the agent that implements it needs them all. (5)
  `ready --ai --next` ends with a hint line, `read it with: dq-design show <id>`, and `ready --ai` without `--next`
  does not. The guide, the stub skill and `docs/` tell agents to use `show` instead of grep and sed. (6) An id that does
  not exist prints an error naming it and the exit code is 1, and the other ids still print. A retired id (dropped or
  superseded) prints with its status in the header, a superseded one following its successor as in (3). An id found
  only under the history folder prints headed `history, not counted`.
- **TC-D78** *(approved; modifies TC-D17, TC-D25, OV-D44; settles P-C74 questions 1, 2, 3 and 4; modified by OV-D46; revised 2026-12-31)* **Ask for next with the next flag.** An agent that asks what is
  next runs `dq-design ready --next --ai` (one item), not `ready --ai` (every ready, blocked and waiting item and open
  change). (1) *Wording.* Every place that names `ready --ai` as the way to find work names `ready --next --ai` instead:
  the stub quick-read section (`TC-D17` (3)), the guide and its item 4 (`TC-D25` (2) and (7)), the implement guides, the
  references, the instruction section that `init` writes, the help texts and `docs/`. A session that has a change, a goal
  or an implementation item assigned, in a worktree or not, runs `ready --next --ai --target <id>`. The full `ready --ai` stays, and the
  guide says when to use it: the user asks for an overview, what is blocked or what is waiting, or an open change has to
  be picked. (2) *Nothing ready.* When `ready --next --ai` finds no item to start, finish or refine, its text output
  still has the `AI Guidance:` line of `OV-D44` and then lists what that line names, as the flat list of `OV-D44` does:
  the open changes for `Present the open changes, and accept one`, the waiting items for `Ask the user to <actions>`,
  and the blocked items for `Nothing is ready. Resolve the blocker of <id>`; one call is enough. `ready --next --ai
  --json` and the output without `--ai` are unchanged. (3) *Stub.* The stub carries the package version as before, so
  the next release refreshes it, and a project that has an older stub gets the existing out-of-date warning; no new
  version rule is added, and the release is recorded in `CHANGELOG.md`. (4) *Worktrees.* `--next` gets no rule about
  worktrees: a session in a worktree already has its implementation item and passes it with `--target`, so implementation items in progress in a
  sibling worktree are not its concern. (5) *Decisions.* `TC-D10`, `TC-D16` and `OV-D44` still describe the command and
  stay as they are, except that `TC-D17` (3), `TC-D25` (2) and (7) and `OV-D44` (the output of `--next --ai`) are
  modified by this decision.
- **TC-D79** *(approved; settles P-C77 questions 1, 2, 3, 4 and 5; modified by TC-D83)* **One strict template renderer.** One strict renderer fills in all the bundled
  Markdown. (1) *Syntax.* A placeholder is `{{kind.key}}` (for example `{{setting.docs}}`, `{{agent.name}}`), standard
  library only (`TR-D13`; no template engine). (2) *Scope.* It renders every bundled text: the guide, the implement
  guides, the stub and the references. The references name the docs folder and the changes folder through placeholders;
  the made-up example ids (`example-PC-D5`) stay written out. (3) *Lookup.* The settings lookup is a module of its own
  (for example `src/dq_design/skill/render.py`), not part of `grammar.py`; the renderer, the guide's settings block and
  `--show-config` all read settings through it. (4) *Existing markers.* `shared`, `if-no-hooks`, `subagent-state`,
  `subagent-no-state`, `hooks-present` and `worktrees` move onto the renderer in the same change, as includes,
  conditionals or values. (5) *Strictness.* An unknown placeholder, or a `{{` left after rendering, is an error. Text
  that shows the syntax itself writes `{{{{` for a literal `{{`. A test renders every bundled file, and another renders
  them with the `build_variant` settings and fails if a default setting value survives in the text. The checked-in
  stubs stay neutral and point at `dq-design skill`. The id letters, status words and goal word are not placeholders
  (`P-C78`). The size snapshot (`TC-D75`) is checked with `measure --compare`.
- **TC-D80** *(approved; settles P-C76 questions 1, 2, 3 and 4; modified by TC-D83, TC-D90)* **Guide defines the item types.** The guide defines the item types. (1) *Where.*
  `src/dq_design/skill/guide.md` carries an "Item types" list of about 20 lines, one line per type (decision, question,
  research topic, implementation item, change, goal), not `SKILL.md`, which stays a neutral discovery stub. The list
  replaces the repeated id letters in the "IDs are permanent" rule. (2) *Content of a line.* What the type is, where it
  lives, the status it starts in, and who may move it on where that is not the agent (only the user approves a
  decision, only the user marks a goal `done`). It does not list every status: the full lists are in `conventions.md`,
  the words are configurable per project, and the checks reject a wrong one. The starting statuses are `*(proposed)*`
  (decision), `*(open)*` (question), `*(todo)*` (research topic), `todo` (implementation item), `open` (change) and
  `planned` (goal). (3) *Research topic against question.* In one clause: a research topic is fact-finding, a question
  is a choice still to be made. (4) *Copies.* There are no copies of the guide: it is bundled in the package and
  printed by `dq-design skill`. The three checked-in copies (`skills/`, `.claude/skills/`, `.agents/skills/`) are
  stubs of `SKILL.md`, installed by `skill install-stub` and unaffected by this change. The definitions are taken from
  `conventions.md` and `decisions.md` so they do not drift, and the size added is held by the token baseline (`TC-D75`)
  and checked with `measure --compare`.
- **TC-D81** *(approved; settles P-C78 questions 1, 2, 3 and 4; modified by MI-D64)* **Fixed letters, words and goal word.** The id letters, the status words and the goal word
  stop being settings. (1) *Removed.* The `[ids]` kind letters (`decision`, `question`, `research`, `implementation`,
  `change`, `goal`), every `[status.<kind>]` table and `[goals] word`. The letters are D, Q, R, I, C and G, the words
  are the default table of each kind, and the goal word is "goal". `[ids] prefix` and `project_prefix` stay, since they
  shape the ids a project writes. (2) *Loud.* A project file that still sets a removed key stops the run with the
  unknown-key error (exit 2, `MC-D1`); there is no deprecation release. (3) *No translation.* `Grammar` loses
  `tag_canon`, `item_canon`, `decision_canon`, `change_canon` and the per-kind word maps, and the checks compare the
  fixed words. The words and roles stay as constants in `config.py`, listed in the manual as plain text. (4) *Text.*
  The guide, the references and the output state the fixed vocabulary as plain text; the guide's settings block no
  longer reports custom ids or status words, and `--show-config`, the `config.py` docstring and the manual lose the
  removed settings. The `build_variant` fixture keeps the settings that remain. (5) *One release.* The settings, the
  translation and the text clean-up land together, with an entry in `CHANGELOG.md` (`TR-D5`). (6) *Approved decisions
  affected* (the audit of the design tree; each edit to an approved decision waits for the user's approval, see
  `decisions.md`): `MC-D3` and `MC-D4` are superseded; `MI-D6` and `MI-D21` are modified (the "word and letter are
  settings" sentences go); `MI-D3` cites `MC-D3` and is revised to cite this decision; `TC-D8` is modified (the guide
  reports no non-default status words); `TC-D79` and `TC-D80` are modified where they call the words configurable; and
  the decisions of `design/checks/source/design.md` that build the test-name rule from `[ids]` are reviewed for the
  removed keys.
- **TC-D82** *(approved; modifies TC-D77; revised 2026-12-31)* **Show follows modifies.** `show` also follows a decision back to the decisions it
  `modifies`, since a decision written as a change to older ones cannot be read without the parts of those that still
  stand. (1) A decision with `modifies` ids in its tag also prints each of those decisions, in full, after it, headed
  `modified by <id>`, naming the decision just printed (the same style as `covered by` and `supersedes`). (2) A record that is followed to is followed on in the same way, in
  both directions: forward to what supersedes it or modifies it, and back to what it modifies. Every chain is followed
  to its end, however long; each id prints once and a cycle stops where it comes back, as in `TC-D77` (3). There is no
  cut at a fixed number of steps, because the reader would take where the output stops for the end of the chain. (3)
  For an implementation item that covers a decision with `modifies` ids, the chain is implementation item, decision, bases. (4)
  `--no-follow` stops it with the rest, `--brief` prints the bases as it prints every followed record, and `--json`
  carries the new records with the new `why`. (5) Plain citations in a decision's text are still not followed, and
  `show` is the only command that changes: `ready --ai --next` keeps its hint. (6) `docs/` and `conventions.md`
  ("Reading one id (`show`)") say it, `CHANGELOG.md` notes the output change (`TR-D5`), and `measure` is run to see what
  the longer output does to the "implement one item" scenario of `P-C75`. (7) This decision answers `P-C79` and
  modifies `TC-D77`, which carries `modified by TC-D82` in its tag.
- **TC-D83** *(approved; modifies MC-D3, MC-D4, MI-D6, MI-D21, TC-D8, TC-D79, TC-D80)* **Edits to approved decisions for TC-D81.** The
  edits to approved decisions that `TC-D81` (6) calls for. (1) `MC-D3` (a `[status.<kind>]` table maps words to roles)
  and `MC-D4` (the kind is called `implementation` in the settings) are modified, not superseded as `TC-D81` (6) said,
  by the user's choice of 2026-12-16: the table and the setting go, the status words and the kind names are fixed
  constants in `config.py`, and the roles and the rest of both stand. Superseding them would have made 34 citations,
  among them approved decisions and research, cite a superseded decision, though what they cite is unchanged. (2) `MI-D6` and `MI-D21` are modified:
  the sentences that make the word and the letter of a change, and of a goal, settings no longer hold; the letters are
  `C` and `G` and the word is "goal". (3) `TC-D8` is modified: the guide's settings block reports no non-default status
  words. (4) `TC-D79` and `TC-D80` are modified where they call the words configurable: they are fixed. (5) `MI-D3` is
  not revised: `MC-D3` is no longer superseded, so its citation stands. (6) The decisions of `design/checks/source/design.md`
  that build the test-name rule from `[ids]` were reviewed and stand: only `[ids] prefix` still feeds the rule, and
  the decision letter in it is the fixed `D`. (7) Decisions and research that cite `MC-D3` or `MC-D4` for the roles
  keep their meaning: the roles are unchanged.
- **TC-D84** *(approved; modifies TC-D59; settles P-C80 questions 1, 2, 3, 4, 5, 6, 7 and 8; modified by TC-D93; revised 2026-12-31)* **Claims through a git ref.** A claim made through a git ref
  keeps two sessions, on one machine or on two, from taking the same item. (1) *Commands.* `claim <id>` and `release
  <id>` are commands of their own, added to the list of `TC-D59`. `claim` pushes the ref `refs/<namespace>/<id>`
  to the remote, where the namespace is a setting (4) that defaults to `dq-design/claims`. The ref points at a commit made with `git commit-tree` on the empty tree and with signing off, so the
  working tree, the index and the current branch are untouched and no passphrase is asked for. The commit message names
  the holder: the git user name and the folder name of the worktree, never an email address. An implementation item, a
  change, a research topic or a goal may be claimed while it is not finished. (2) *First claim wins.* The push is made without force. A
  rejected push means someone holds the item: the command prints who and since when, and exits 1. The same holder (the
  same user name and worktree folder) claiming again renews the claim: the ref is replaced by a new commit with a push
  that names the commit it saw (`--force-with-lease`), so a claim that someone else took in between is never
  overwritten, and the date, which is the date of the claim commit, starts again. (3) *Release.* `release <id>` deletes
  the ref. It refuses a ref held by another holder unless `--force`, which is also how a stale claim is reclaimed.
  Nothing releases a claim by itself. The `implement` guide and the `implement --worktrees` guide each have a step,
  before any work starts, that says to `claim` the id being started on, whether it is a change, a research topic or an
  implementation item, and to `release` it when it is done (when it is marked `done`, and in a worktree run once the
  parent has merged the child's branch, so a claim is never given up while the work is still outside the main
  branch); `docs/` says the same. The guide names the three kinds
  because they are the work an agent starts on; a goal is claimable, but an agent working through a goal claims the
  changes and items it takes up. For an implementation item the claim comes before the implementation item is marked `in progress`,
  and for a change before it is accepted. A claim that is refused stops that id and the agent takes the next ready
  one, or tells the user when nothing else is ready. In a worktree run the parent claims for each child's id and
  releases each one after the merge of that child's branch, and a child that is started by hand claims and releases
  its own. (4) *Settings.* A `[claims]` table in `dq-design.toml` has `enabled` (default `true`, see (10)),
  `remote` (default `origin`), `namespace` (default `dq-design/claims`, the part of the ref name between `refs/` and the id: it must make a valid
  ref name, and may not start with `heads/` or `tags/`, which would turn a claim into a branch or a tag) and
  `stale_days` (default 2), validated in `config.py`. A repository with no remote keeps the claim as a local ref in the
  same namespace, which the worktrees of the repository share, so the same commands work. (5) *`ready`.* When there is a
  remote, `ready` reads the claims by default with one `git ls-remote` and a short timeout, and `--no-claims` turns
  that off. An item held by someone else is marked `held by <who> since <date>` in the text and in `--json`, and
  `--next` skips it; an item held by the same holder is not skipped. A claim older than `stale_days` is marked stale,
  and a claim on a finished item is noted; it stays held until it is released. When the remote cannot be reached,
  `ready` works as before and says once that the claims were not checked. (6) *`check`.* `check` and `build` make no
  network call unless given `--claims`. With it they read the claims and report `claim-stale` and `claim-finished` as
  findings, new kinds in `config.py`. `TC-D2` stands: neither writes. (7) *`show`.* `show` does not read claims; it
  stays an offline lookup. (8) *Before the code.* The first implementation item checks on a bare repository, and on the
  remote this project uses, that a second unrelated commit pushed to an existing claim ref is refused, that `git
  commit-tree` asks for no passphrase, and what `ls-remote` costs. (9) `CHANGELOG.md` notes the new commands and the
  new `ready` output (`TR-D5`), and the guide, the help texts and `docs/` say it. The stub is static text and says
  nothing about claims: `ready` is what reports them. (10) *The switch.* `[claims] enabled = false` turns the whole
  feature off for a project, and the texts that mention claims are left out, not merely unused. `ready`, `check` and
  `build` then make no claim call, print no claim note and no "claims not checked" line, and the JSON of `ready` has
  none of the claim keys. The guides, the references and the help leave out every step and sentence about claiming
  (`implement` no longer says to claim or release, and no claim option is described). `claim` and `release` stop with
  one line saying that claims are switched off in `dq-design.toml`, and exit 2, and `check --claims` does the same;
  `--no-claims` is accepted and does nothing. The other `[claims]` keys are still validated, so a typo shows, and are
  unused. The `claim-stale` and `claim-finished` kinds are never produced.
- **TC-D85** *(approved; settles P-C81 questions 1, 2, 3, 4 and 5; revised 2026-12-31)* **Performance tracking.** Performance is tracked by a timing report in the
  tool, repositories of known size, and a committed baseline that is compared by hand from time to time. Nothing about
  it is a gate. (1) *The report.* A switch turns on a timing report for `build`, `check` and `ready`; there is no
  command-line option for it, so the command surface (`TC-D59`) is unchanged. The switch is the environment variable
  `DQ_DESIGN_TIMINGS` (`1` prints the report, any other non-empty value is a file path that also receives the report
  as JSON) or the `dq-design.toml` setting `[perf] timings = true` (default `false`, with `[perf] json` for the file
  path, default empty), validated in `config.py` and shown by `--show-config`. The environment variable wins over the
  setting. With the switch off, the recorder does nothing measurable and writes nothing. (2) *What it records.* A
  `time.perf_counter` span around each major phase (git calls, parsing the docs, assembling the model, each check
  group, each renderer, the HTML copies), the number of git subprocess calls and the total time in them, and the
  counts the run was on (decisions, questions, research topics, changes, implementation items, files, bytes). The
  table goes to stderr at the end of the run, so stdout and the JSON of `ready` are unchanged, and `check` still writes
  nothing to the repository (`TC-D2`). The hook is part of the package and adds no dependency (`TR-D13`). (3) *Fixtures.*
  `tools/perf.py generate` builds a throwaway git repository of a stated number of items (the baseline uses 100, 1,000
  and 5,000), with a realistic mix: statuses of every kind, decisions that cite each other, changes that spawn implementation items,
  items that block each other, and source and test files that cite ids. The same seed gives the same repository.
  (4) *Baseline.* `design/perf-baseline.json`, beside `design/token-baseline.json` (`TC-D75`), holds for each size the
  counts, the number of git calls, each phase's share of the total, and the absolute times tagged with the machine
  and the Python version. `tools/perf.py baseline` rewrites it, and `RELEASE-INSTRUCTIONS.md` has a step that runs
  `tools/perf.py compare`. (5) *Compare.* `tools/perf.py compare` runs the same sizes and prints each phase that is a
  hotspot, and always exits 0. A phase is flagged when its share of the total rose by more than 10 points since the
  baseline, or when its time between two sizes grew by more than 25% more than the item count did. The number of git
  calls is compared exactly. Absolute times are shown and never flagged. The two thresholds are constants at the top of
  the script. (6) `CHANGELOG.md` notes the setting and the environment variable (`TR-D5`); the generator, the
  baseline and the compare script are not part of a release.
- **TC-D86** *(approved; modifies TC-D75)* **Size check becomes manual.** The size check of `TC-D75` becomes a manual operation: a growth
  of an output no longer stops a run of the tests. (1) The test that compares the fixture's sizes with
  `design/token-baseline.json` runs only when the environment variable `DQ_DESIGN_TOKEN_CHECK` is set to `1`; without
  it the test is skipped, with a message naming the variable. It still fails when a size is above or below the
  snapshot by more than the tolerance, so a person or a CI job that wants the check turns it on. (2) `baseline update`
  no longer refuses a size above the snapshot: it writes the new sizes and prints each growth as a warning, and
  `--allow-new` is accepted and does nothing for the sizes (it still applies to the findings baseline). The
  `check[size-grew]` refusal goes. (3) `measure` and `measure --compare` are unchanged and are how the sizes are
  checked by hand; the snapshot is advice, not a ratchet, so the growth of an output is a choice made in the change
  that causes it and is recorded in that change's `Evidence`. (4) Parts (2) and (4) of `TC-D75` are replaced by this
  decision; the rest of `TC-D75` stands. (5) `docs/conventions.md` and the bundled `conventions.md` reference say so,
  and `CHANGELOG.md` notes it.
- **TC-D87** *(approved; settles P-C84 questions 1 and 4)* **Git blame and log time cut.** The time that `build`, `check` and `ready` spend in
  `git blame` and `git log` is cut in this order, each step measured against `design/perf-baseline.json` (`TC-D85`)
  before the next is taken. (1) The git calls run side by side (they are independent and read-only), with no change of
  output. (2) One `git log --name-only` pass replaces the `git log` per subsystem. (3) `git blame -L` reads only the
  lines that are used. (4) A cache keyed by the commit of `HEAD` and the file comes last, and only if the first three
  are not enough; it never writes into the repository (`TC-D2`). (5) `check` makes no git age call unless a check needs
  the result, whatever the setting of `MC-D11` is: the columns are written by `build`, and the review flag belongs to
  `ready`. The other commands keep the calls they have today.
- **TC-D88** *(approved; settles P-C87 question 1; revised 2026-12-31)* **Review flag uses the Summary line age.** The review flag of `ready` ("unchanged in git for N days")
  for an `in progress` implementation item uses the age of the implementation item's `Summary:` line, which is where the status is written, and no
  longer the line after its `###` heading. The line number of the `Summary:` line comes from the implementation parser.
  The flag of an implementation item whose Summary is edited is renewed by that edit. This changes the output of `ready` for implementation items whose
  heading is followed by a blank line, and `CHANGELOG.md` notes it.
- **TC-D89** *(approved; settles P-C86 questions 1, 5 and 6; modified by TC-D91, MI-D42, TC-D147; revised 2026-12-31)* **Tag grammar migration command.** The migration to the new tag grammar is a command, for
  every project that uses dq-design (`MI-D36` to `MI-D40`). (1) *The command.* `dq-design migrate tags` is a command of
  its own, since it writes design files, which `build` does not do beyond the generated pages. It is a dry run that
  prints each edit as a diff and changes nothing; `--write` applies them. It is idempotent (a second run finds nothing),
  refuses to `--write` over uncommitted changes to the files it would touch, so that the diff of the migration commit is
  the migration, and needs no bypass variable (`CX-D31`). It prints `nothing to migrate` for a project that is already
  clean. (2) *The edits it makes, all mechanical.* `approved <date>` becomes `approved`; the id and the tag are
  separated by exactly one space (`**XX-Qn***(todo)*` becomes `**XX-Qn** *(todo)*`); `extends <ids>` and `adds to <ids>`
  become `modifies <ids>`, and each named decision gains `modified by <this id>` in its tag, a tag-only edit of an
  approved decision that `MI-D31` allows (the two tags must agree), and none is downgraded to `see`;
  `extends <ids>, which supersedes <id>` becomes `modifies <ids>; supersedes <id>`; `done: research/<file>.md` becomes
  `done; findings research/<file>.md`; on a question `open` becomes `todo`, `open proposed by <ids>` becomes
  `todo; proposed by <ids>`, `settled by <ids>` becomes `done; by <ids>`, `superseded by <ids>` becomes
  `superseded; by <ids>` (on a decision too) and `folded into <id>` becomes `superseded; by <id>`; and the
  `*(settled by <ids>)*` tag of a change's numbered question becomes `*(done; by <ids>)*` (`MI-D40`). (3) *What it
  lists and leaves alone.* Every other line the grammar rejects is printed with its file, its line and a reason, and
  left for a person to fix or to baseline: a bare change id such as `; P-C66`, a detail on a word that takes none, a
  missing id, a lower-case or non-bold id. The bare `; P-C66` of this repository is edited by hand to `settles P-C66`,
  which `CX-D31` accepts. (4) *Where it reads.* Every file the tool registers, the files under `history/` too, and the
  change files. (5) *The dates are not kept.* The approval dates are in git, and the migration commit needs no second
  copy. (6) *The way for a consumer.* Upgrade, run `dq-design migrate tags`, read the diff, run it with `--write`, run
  `build --strict`, and commit. The migration reference of the skill (`migrate.md`) and the release notes say so. (7)
  *This repository.* It is migrated with the command, in the implementation item that makes the tool read the new grammar, and the
  user approves the tag-only edits of the approved decisions when committing them. About 230 `approved` tags lose their
  date, and the three whose tag does not fit the grammar are edited as `CX-D31` says.
- **TC-D90** *(approved; modifies TC-D80; revised 2026-12-31)* **Text and release of the tag grammar.** The text and the release of `P-C86`. (1) *Text.*
  The status table and the "What a tag's detail holds" section of `model-files.md`, `conventions.md` (`docs/` and the
  copies under `src/dq_design/skill/references/`) and the guide say what is closed: the words of each kind, the
  clauses, the line shape and the removal of the date. `migrate.md` carries the way for a consumer (`TC-D89`). The
  item types of the guide say `*(todo)*` for a question, where `TC-D80` has `*(open)*`; "a question is done by a
  decision" replaces "settled by" where the guide and the conventions name the tag. The size of the guide is measured
  with `measure --compare` (`TC-D75`). (2) *Tests.* One case per row of the probe in `P-C86`, a clean case for each
  well formed form, and the non-default fixture of `ConfigTests` still checks clean. (3) *One entry in `CHANGELOG.md`*
  (`TR-D5`) for the whole change, naming the new kinds `tag-malformed` and `item-line-malformed`, the removed kinds
  `approved-date-invalid` and `approved-undated-new`, the renamed words, the Questions columns, the JSON `"format"` 2 and
  the command `migrate tags`. (4) *The ratchet.* A project that has such a line gets a finding on its next release;
  both kinds go to its baseline, which only shrinks, so a consumer that has not migrated is not stopped
  (`CX-D30`). `healthly` is checked when it bumps its pin (`TR-D5`). (5) *Order of release.* The word `blocked` of
  `P-C83` is written in the new spelling, `blocked; by`, and is read by the implementation items of `P-C83` that wait for this
  grammar; the rewrite of `deferred until <ids>` to `blocked; by <ids>` is added to `migrate tags` there too, and until
  then the command lists such a line as one it leaves alone. So no release is cut between the implementation item that makes the tool
  read the new grammar and the implementation item of `P-C83` that reads `blocked`. `TC-D80`'s starting status for a question is
  modified as (1) says.
- **TC-D91** *(approved; modifies TC-D89; modified by TC-D147; revised 2026-12-31)* **Legacy mode while migrating.** The tool keeps checking its own tree while `P-C86` is implemented, so every
  commit passes `build --strict`. (1) *A legacy mode.* The grammar module (`MI-D36`) reads the old spellings as well as
  the new ones for a while: with the mode on, it rewrites an old tag to the new one (the rewrite that `migrate tags`
  makes, `TC-D89` (2)) and then reads that, so every reader of the model sees only the new words. A tree with old
  tags checks clean in this mode. (2) *This repository is migrated in a step of its own.* With the readers on the new
  words, `migrate tags --write` is run on this repository and its result committed alone, so the migration commit is
  only the migration (`TC-D89` (1)); `TC-D89` (7) said the migration was made in the implementation item that makes the tool read the
  new grammar, and this decision puts it in a separate implementation item. (3) *Then the mode goes.* The old spellings are rejected
  as `tag-malformed` (`CX-D30`) and the module has no legacy mode. (4) *Never released.* The legacy mode is never in
  a release: `TC-D90` (5) already forbids a release between the implementation item that makes the tool read the new grammar and the
  implementation item of `P-C83` that reads `blocked`, and the mode is gone before that implementation item.
- **TC-D92** *(approved; modified by TC-D96)* **CI publishing.** CI publishing (`P-C88`). (1) *The flag.* `build --site <dir>` is the site mode of `OV-D52`.
  (2) *The generator.* `init --ci github` writes `.github/workflows/design-site.yml` and is the only engine the tool
  generates; it does not overwrite an existing file without `--force`. `--public` is the choice of the Pages
  deployment and is recorded only by what the file contains (no setting in `dq-design.toml`). (3) *What the workflow
  does.* On every push and pull request: check out with the full history (`fetch-depth: 0`), install the tool at the
  pin of `TR-D22`, run `check --strict`, run `build --site`, and upload the folder as an artifact. A private
  repository's workflow stops there. With `--public` it also has a job, on the default branch only, that deploys the
  folder to GitHub Pages (`upload-pages-artifact` and `deploy-pages`, with the permissions they need). A pull request
  never deploys, since Pages serves one site per repository. (4) *Other engines.* A page of the manual in `docs/`
  gives the same steps for GitLab Pages (a `pages` job publishing `public/`), Azure DevOps and Jenkins; the tool
  generates nothing for them.
- **TC-D93** *(approved; modifies TC-D84; settles P-C92)* **AI Guidance skips held items.** The `AI Guidance` line of `ready --ai` skips an item held by
  someone else, as `--next` does. Amends `TC-D84` (5), which made only `--next` skip held items. (1) *The line.* The
  `Start <id>` line never names an item held by someone else, with or without `--next`; an item held by the caller's
  own name is still named. (2) *The note.* The note "skipped, held by someone else: ..." that `--next` prints is printed
  in the same way by `ready --ai` when it skipped an item for that reason. (3) *The lists.* The listed items keep their
  `held by <who> since <date>` marks, and nothing is removed from a list. (4) *The rest of (5) stands.* `--no-claims`,
  the stale and finished marks, the unreachable remote and `[claims] enabled = false` (10) are as `TC-D84` says; with
  claims off or not read, nothing is skipped and no note is printed. (5) *Release.* `CHANGELOG.md` notes the changed
  output of `ready` (`TR-D5`).
- **TC-D94** *(approved; modifies TC-D38 and TC-D63; settles P-C91; revised 2026-12-31)* **Implementer returns observations.** An implementer returns what it notices outside its
  implementation item, and the parent asks the user before any change is recorded. Replaces `TC-D38` (3) and `TC-D63` (3) to (7); the
  rest of both stands. (1) *The observation.* Something noticed that is outside the implementation item and needs a decision or work of
  its own (a cleanup, an improvement, a bug in other code) is not recorded by the implementer: it carries on with its
  implementation item, does not fix it, and returns a one-line observation saying what was seen, where and during which implementation item, with the
  reason it is not part of the implementation item. A doubt whether it is a gap or an observation is still treated as a gap
  (`TC-D63` (1)), and `TC-D38` (1), (2) and (4) and `TC-D63` (2) stand. (2) *The stop.* The parent checks each reason,
  moves back into the implementation item anything that is a gap or part of the implementation item, and stops the run at once, as for a gap, to
  discuss the rest with the user. The unfinished work stays in the tree, so no commit is made until the user has
  answered. (3) *The change.* Only the user decides whether a change is recorded; the parent then records it as an `open`
  change, looking first for an open one with the same cause or symptom, and the implementation item's `Known gaps` names it as
  `[tracked: <change id>]`. The parent lists the changes recorded at the end of the run. (4) *Both modes.* `implement.md`
  and `implement-worktrees.md` carry the same rule (the shared text "Part of the item, or not"), and the task given to a
  subagent or child says to return observations and record nothing. (5) *The prompt.* A short prompt such as "implement
  `P-C86` using subagents, committing between items" is enough: nothing about stopping on an observation or asking
  before a change need be said. The rule for using subagents (`P-C69`, `TC-D69`, `OV-D45`) and the mode named in the
  prompt are unchanged. (6) *Release.* `CHANGELOG.md` has the one entry of `P-C91`.
- **TC-D95** *(approved; modifies TC-D37 and OV-D45; settles P-C94; modified by TC-D97; revised 2026-12-31)* **Every implementation item goes to a subagent.** The implement run hands every implementation item to a subagent,
  prints two kinds of status line, and keeps a change in the parent. Amends `TC-D37` (3) and (6) and `OV-D45` (5); the
  rest of both stands. (1) *Every implementation item.* The parent gives each implementation item to a subagent, however many implementation items
  the target needs. Where the agent has no subagents, the parent does the implementation item itself with the same rules (`TC-D37` (6)
  without its one-item case). (2) *The nudge.* `ready --ai --target <id>` says `Start <id> in a subagent` when at least
  one implementation item of the target remains, counted as `OV-D45` (5) counts (ready to start, ready to refine, in progress and
  blocked, not the waiting ones and not the open changes); conditions (1) to (4) and (6) of `OV-D45` stand. (3) *A
  change stays in the parent.* The parent does everything about a change itself, including one inside a goal:
  accepting it, settling its questions and decisions, recording its implementation items and closing it with an `Outcome:`. Only an
  implementation item goes to a subagent (a subagent may still do a research topic, `TC-D38` (4)), so a change with no
  implementation items is done entirely in the parent. (4) *The status lines.* The parent prints each as plain text, apart from
  `dq-design state`. When it starts a change: `Implementing <change id>: <summary>`; for a goal, first
  `Implementing goal <goal id>: <summary>`, then the change line as each of its changes starts. At each hand-off:
  `Handing off <item id> to a subagent: <summary>`. The summary is the `Desc:` text of the `Summary:` line of the change
  or implementation item, and its title when it has none. (5) *Both modes.* `implement.md` and `implement-worktrees.md` carry the same
  rules; in the worktrees guide the hand-off line reads `Handing off <item id> to a child: <summary>`. (6) *Release.*
  `CHANGELOG.md` has the one entry of `P-C94`.
- **TC-D96** *(approved; modifies TC-D92 and TR-D22)* **CI workflow from source.** `init --ci github --from-source` writes a workflow that installs
  the checkout, for a project that is the tool itself (`P-C97`). Adds to `TC-D92` (2) and (3) and `TR-D22`; the rest of
  both stands. (1) *The option.* `--from-source` is an option of `init --ci github`, with or without `--public`. It
  changes one thing in the file of `TC-D92` (3): the install step is `pip install .` run in the checkout, in place of
  the tagged git dependency of `TR-D22`. The checkout step, the full history, `check --strict`, `build --site`, the
  artifact and the Pages job stay as they are, so the run tests the tool of the commit it checks out, for a push and for
  a pull request. (2) *No pin.* The file holds no pin, so `TR-D22`'s refusal of a tool that is not a tagged release does
  not apply to it, and `CX-D32` finds nothing to read in it and prints no note. Without `--from-source` the file, the
  pin and the refusal are as `TR-D22` says. (3) *The check.* `--from-source` stops with a message when the repository
  root has no `pyproject.toml`, since `pip install .` could not work there; nothing else is checked, and the tool does
  not detect which project it runs on. (4) *The file says so.* The comment at the top of a `--from-source` file says it
  installs the checkout and that a project that is not the tool itself should not use it. (5) *This repository.* Its
  workflow is regenerated with `init --ci github --public --from-source --force`. (6) *Release.* `CHANGELOG.md` has the
  one entry of `P-C97`, and `docs/ci-publishing.md` describes the option.
- **TC-D97** *(approved; modifies TC-D95; settles P-C96 questions 1 and 2; modified by TC-D99, TC-D124; revised 2026-12-31)* **Start-work and end-work.** `start-work` and `end-work` run the implement cycle (`P-C96`). Adds to
  `TC-D95` (4) and (5); the rest of it stands. (1) *`start-work <id>`.* With the id of a goal, change, implementation
  item or research topic, it records the run in `dq-design state` (the target, the answer about committing, the git
  `HEAD` and the `git status` at the start), does the start for that type, claims what it starts when claims are on and
  sets `state implementing`. It prints a status line and then one next action: what waits on the user, the question about
  committing, or the subagent task for the first implementation item. (2) *`start-work` with no id.* It continues the recorded run. It
  checks that the implementation item that just returned is `done`, that `build --strict` passes and, when the user chose to commit,
  that nothing beyond the starting `git status` is uncommitted. It releases that implementation item, finds the next implementation item (or the next
  change of a goal once the current change is closed with an `Outcome:`) and prints its line and task. A failed check
  prints why and exits non-zero, as a refused `claim` does, so a blocked implementation item, a returned observation or an unclean tree
  stops the run. (3) *The task text.* The subagent task of "What to tell the subagent" is printed by `start-work`, built
  by the tool, and says that only the parent runs `start-work` and `end-work`; a test checks it. (4) *The progress
  prefix.* The hand-off line reads `<change id> stands at <n> of <m> implementation items done. Handing off <item id> to a subagent:
  <summary>` (`to a child` in the worktrees guide), with `m` the implementation items the change spawned and `n` those that are `done`,
  both counted by the tool and per change, also inside a goal; the goal line stays as `TC-D95` fixes it. (5)
  *`end-work`.* It refuses while implementation items remain, then deletes the state keys, releases any claim still held, lists the
  commits since the starting `HEAD` and the changes recorded during the run, and sends the finish notification.
  `end-work --abort` does the same for a run that stopped early. (6) *A stale run.* `start-work <id>` while another run
  is recorded refuses and names it; `--restart` or `end-work --abort` clears it. (7) *Only the parent.* A change stays
  in the parent (`TC-D95` (3)). (8) *The guides.* `implement.md` and `implement-worktrees.md` change together: "Claiming
  what you work on" and "Recording what you work on" go, and the steps become "run `start-work`, do what it prints,
  repeat". `claim`, `release`, `state` and `notify` stay as the lower-level commands. (9) *Release.* `CHANGELOG.md` has
  the one entry of `P-C96`.
- **TC-D98** *(approved; modifies TC-D66; settles P-C98 questions 1, 2 and 3)* **Scope on every subcommand.** Every subcommand accepts `--scope` and
  `--parent-session` (`P-C98`). Adds to `TC-D66` (2) and (3); the rest of it stands. (1) *Where.* Each subcommand adds
  `--scope NAME` and `--parent-session ID` to its own options, written after the command as `state` and `ready` have
  them; they are not shared options before the command. (2) *Who reads them.* Only the commands that use state read
  them: `state`, and `ready` for `--ai` (`TC-D69`). Every other subcommand accepts them and ignores them: no warning, no
  effect on its output or its exit code. (3) *The help.* A command that ignores them hides them from its `--help`
  (they are suppressed), so the help does not suggest they do something there. (4) *The guides.* The sentence that
  tells a subagent to add `--scope` to its `state` and `ready` calls (`TC-D66` (3), `TC-D68`, the subagent task of
  `TC-D97` (3)) is not changed: it is still the right advice, and a subagent that adds the option to another command
  is no longer refused. (5) *Release.* `CHANGELOG.md` has the one entry of `P-C98`.
- **TC-D99** *(approved; modifies TC-D97; settles P-C99 questions 1, 2 and 3; modified by TC-D100)* **Status lines reported to the user.** `start-work` tells the agent to report
  its status lines to the user (`P-C99`). Adds to `TC-D97` (1) and `TC-D95` (4); the rest of both stands. (1) *Why.* The
  user sees the agent's reply and not tool output, so a status line that only `start-work` prints never reaches them.
  (2) *The note.* `start-work` prints one more line right after the status lines that start its output (`Implementing
  ...` and the hand-off line), asking the agent to repeat them to the user in its reply, word for word. Its text is the
  tool's, not fixed here. (3) *When.* Only when the output starts with at least one status line; a run that starts with
  a question or a next action alone has no note. The status lines and the next action are otherwise as `TC-D97` (1)
  says. (4) *`end-work`.* It prints no status line and gets no note. (5) *The guides.* "Status lines" in
  `implement.md` and `implement-worktrees.md` says that the agent repeats the lines in its reply, in place of "you print
  none of them yourself". (6) *Release.* `CHANGELOG.md` has the one entry of `P-C99`.
- **TC-D100** *(approved; modifies TC-D99; revised 2026-12-31)* **Status as one fenced block.** `start-work` reports its status as one fenced block, with the instruction
  first (`P-C100`). Replaces (2) and (3) of `TC-D99` and adds to (5); the rest of it stands. (1) *Why.* The note of
  `TC-D99`, placed after the status lines and before a long subagent task, was not followed: the agent paraphrased the
  line and did so after another tool call. (2) *The order.* When the output starts with at least one status line,
  `start-work` prints first one instruction line asking the agent to report the block below to the user exactly, as its
  next message text and before any tool call; then the block; then the rest of the output (the next action and the
  subagent task), unchanged in content, introduced by a line saying that it is for the subagent and is not repeated to
  the user. (3) *The block.* One fenced block, three backticks and the info string `text`, holding three lines: the
  change line (`<change id> stands at <n> of <m> implementation items done.`), the hand-off line (`Handing off <item id> to a
  subagent:`) and the summary line, which is the implementation item's summary alone, without a leading space. The summary is printed
  even when the implementation item has no `Desc`, as it is today. Every backtick is removed from the summary before it is printed, and
  no other character is changed, so the summary cannot close the fence. The `Implementing <change id>: <summary>` line
  that starts a change's run stays outside the block. (4) *When.* Only when the output starts with at least one status
  line; with a question or a next action alone, neither the instruction nor the block is printed. `end-work` is
  unchanged. (5) *The text.* The wording of the instruction and of the line after the block is the tool's, as `TC-D99`
  (2) left it; the order, the fence and the three lines are fixed here. (6) *The guides.* "Status lines" in
  `implement.md` and `implement-worktrees.md` says that the agent reports the block exactly, as the next message text
  and before any tool call. (7) *Release.* `CHANGELOG.md` has the one entry of `P-C100`.
- **TC-D101** *(approved; modified by TC-D105)* **No end message while a subagent runs.** The end message of Claude Code is not sent while a subagent of the session is
  running (`P-C104`). Adds to `TC-D54`; the rest of it stands. (1) *Why.* The main agent may end its turn while a
  subagent has handed its work to a background shell, and the user is then told the agent "is waiting for you" while
  work continues. `TC-R7` found that Claude Code holds `idle_prompt` back while a subagent is actively working, and does
  not once the subagent has handed its work to a background shell: `SubagentStop` fires at the hand-off and
  `SubagentStart` fires again when the shell ends. The shell case is the one this decision covers. (2) *How the tool
  knows.* Hooks, added to `CLAUDE_EVENTS` and so to a project's settings by the next `init --agent-hooks`, keep two
  files per `agent_id` in the notify state folder. A `SubagentStart` hook records a *running* marker. A `PostToolUse`
  hook of a shell tool call that has an `agent_id` (a subagent) and runs in the background records a *waiting on a
  shell* marker. `SubagentStop` removes the running marker, and leaves the waiting marker; the next `SubagentStart` of
  that `agent_id` (the shell ended) removes the waiting marker, and the `SubagentStop` after it ends the work. Both
  markers have an age limit, because a subagent or a shell that dies leaves no event; its length is the
  implementation's to choose. (3) *What happens to the message.* While either marker of any subagent of the session
  stands, the end message of the main agent's `idle_prompt` is dropped, not held: the user still gets the message of
  the next `idle_prompt` if the main agent is idle then. (4) *The text.* The end message keeps its fixed summary; no
  text about what finished is added. (5) *Other agents.* OpenCode and Antigravity already check for a subagent
  (`payload.subagent`, `rootConversationId`) and are not changed. (6) *Not covered.* A subagent that waits on
  something other than a background shell (a monitor, a long tool call that is not a shell) is not seen, because no
  hook marks it; `TC-R7` did not test it. (7) *If `TC-R9` finds that the `PostToolUse` payload of a subagent's
  background shell call has no `agent_id` or no way to tell a background call,* this decision is withdrawn and
  nothing is built: a `SubagentStart` and `SubagentStop` marker alone changes nothing, since Claude Code already holds
  `idle_prompt` back for a working subagent. (8) *Release.* `CHANGELOG.md` has the one entry of `P-C104`; the hooks
  `init` writes gain two events.
- **TC-D102** *(approved)* **PostToolUse hook shows the status block.** A `PostToolUse` hook of Claude Code shows the fenced status block of `start-work` to the
  user itself (`P-C106`). Adds to `TC-D99` and `TC-D100`; the rest of both stands. (1) *Why.* The instruction to the agent
  to report the block exactly is a request to the model, and in use the agent paraphrased it. A hook is run by Claude
  Code, so the block reaches the user whatever the agent writes. (2) *How.* `agent-hook` handles `PostToolUse` for
  `Bash` calls: it reads the tool result from stdin, and when the command is a `dq-design start-work` run it takes the
  fenced `text` block of `TC-D100` and returns it as `systemMessage`. A command that only mentions `start-work` (a commit
  message, a `grep`) shows nothing; how the hook tells the two apart is the implementation's to choose, and it is
  tested. (3) *The instruction stays.* The note of `TC-D99` and the fenced layout of `TC-D100` are unchanged, so a project
  that has not installed the hook still gets the agent's report. (4) *Install.* `init --agent-hooks` writes the
  `PostToolUse` entry into the launcher events and a project's `settings.json`, as it does the other events. (5) *Not
  `end-work`.* It prints no status block (`TC-D99`) and gets no hook. (6) *If `TC-R8` finds that `systemMessage` is not
  shown to the user* in the places the user works, this decision is withdrawn and nothing is built. (7) *Release.*
  `CHANGELOG.md` has the one entry of `P-C106`; the hooks `init` writes gain an event.
- **TC-D103** *(approved; modifies TC-D52, TC-D54; modified by TC-D104)* **Notification as markdown.** A notification is sent as markdown, with a title line, an event
  glyph, the text of the item it names and a comment (`P-C110`). Replaces the body of `TC-D52` (`ID: summary`) and the
  fixed text of `TC-D54`; the rest of both stands. (1) *Words.* What `notify "<...>"` takes, which `TC-D52` calls the
  summary, is the *comment*. The *item text* is the `Desc:` text of the item the message names, else its title. The word
  summary stays for the `Summary:` line of an item. (2) *Format.* Every message goes to Apprise with the body format
  markdown, to every service. Apprise converts it for each service; a service that shows text only shows the markdown
  as written, and that cost is accepted. (3) *Title line.* The title given to Apprise is the project name, preceded by
  the project glyph (`MC-D13`) when there is one: `# <glyph> <project>` in Matrix. (4) *Lead line.* The first line of the
  body is the event glyph, then the event word, then the id, each only when there is one: `✅ Finished P-C12`,
  `❓ OV-D58`. The event word is `Finished` or `Aborted` for `end-work` and absent for a question, a permission prompt
  and the end of a turn. A message with no glyph, no event word and no id has no lead line. (5) *Item text.* When the
  message names an id that is found in the design, the line under the lead line is the item text as a block quote
  (`> <item text>`), a quieter line than the comment. An id that is not found is shown as it is, with no quote line. The
  id and the item text are data and are escaped for markdown: backslash, backtick, asterisk, underscore, square
  brackets, and a `#` or `>` at the start of a line. (6) *Comment.* A blank line, then the comment as the caller wrote
  it: it is markdown and is rendered, so a caller decides what is rendered, and it is not escaped. The message stays a
  short statement of what is needed, never code or file contents (`TC-D52`). (7) *Event glyphs.* Fixed in the tool, not
  set in the settings: `❓` a question, `🔔` a permission prompt, `✅` the end of a turn and a finished run, `🛑` an
  aborted run. `dq-design notify` takes `--kind question|permission|finished|aborted` for a message sent by hand, and
  has no event glyph without it. (8) *The argument.* The argument of `notify` is called the comment in the help, the
  docs and the skill texts; the command line is unchanged. (9) *Finding the item text.* `notify --id`, the hooks and
  `end-work` look the id up in the design; the waiting process of a hook builds the model for it, and on any failure
  sends the bare id, so a message is never lost to a slow or broken build. (10) *Release.* `CHANGELOG.md` has the one
  entry of `P-C110`; the text of every notification changes.

- **TC-D104** *(approved; modifies TC-D103)* **Lead line of a notification.** When the lead line of a notification would be only the event glyph, with no
  event word and no id (`notify --kind finished "<comment>"`, or the end of a turn that names no item), the comment
  follows the glyph on that line, after a space (`✅ <comment>`), in place of the blank line of `TC-D103` (6). A comment
  of several paragraphs starts on that line and keeps its other paragraphs. A message with an event word or an id, and
  a message with no comment, keep the layout of `TC-D103`. Raised by `P-C111`; `CHANGELOG.md` has its entry.
- **TC-D105** *(approved; modifies TC-D101)* **Waiting marker per background shell.** The waiting state of a subagent of Claude Code is one marker per background
  shell, not one marker per subagent (`P-C112`). Replaces the waiting marker of `TC-D101` (2) and its use in (3); the rest
  of it stands. (1) *Why.* `TC-R10` found that the end of each background shell gives its own `SubagentStart` of the
  subagent, so one marker per subagent is removed by the first end while the second shell runs. (2) *How the tool
  knows.* The `PostToolUse` of a subagent's background `Bash` or `PowerShell` call records a marker named by the
  `backgroundTaskId` of its result (one per agent and shell, in the notify state folder). Each `SubagentStart` of an
  agent removes the oldest waiting marker of that agent, if any: it names the agent and not the shell, which is enough,
  because only "none left" matters. A shell call whose result has no `backgroundTaskId` still records a marker, named
  by its own event. The running marker of `TC-D101` is unchanged. (3) *The message.* The end message of the main agent's
  `idle_prompt` is dropped while any running or waiting marker of the session stands. (4) *Age limit.* A marker is
  ignored after one hour, as in `TC-D101`; a shell that runs longer, or one that is killed with no event, is no longer
  seen after that. (5) *Release.* `CHANGELOG.md` has the one entry of `P-C112`; `init` writes no new event.

- **TC-D106** *(approved; revised 2026-12-31)* **Commit per implementation item.** A setting makes an implement run commit a clean starting point before each implementation
  item and commit after each one, without asking (`P-C114`). It applies on top of the commit question of `TC-D37` (2)
  and `TC-D125`, which stand for a project that leaves it off. (1) *The setting.* `[work] commit_per_implementation_item`
  in `dq-design.toml`, a boolean, `false` by default. The name says "implementation item" because the setting concerns
  only that kind. It is in `--show-config`, validated, and it enables this one pattern only: it allows no commit in any
  other situation. (2) *The question.* With the setting on, `start-work` starts the run with the answer `yes` and never
  asks the question about committing. An explicit `start-work --commit no` still wins for that run. (3) *The clean
  start.* Before the first implementation item and before each next one, the parent looks at `git status`. A dirty file is committed by
  the parent, with a message the parent writes without asking, only when it is clearly related to the run: a file under
  the design folder, or a file the target change or item names in its `Deliverables` or `Evidence`. Any other dirty file
  stops the run and the parent asks the user what to do. (4) *After each implementation item.* The parent commits the finished implementation item, as
  after a `yes` in `TC-D37` (4), and the commit messages are the parent's. (5) *Worktrees.* In a worktree run the parent
  does the check of (3) before it creates each child worktree, because a new worktree holds only committed work; each
  child commits on its own branch as in `TC-D125`, and the children do not check their own tree. (6) *The prose.* The
  `implement` guides, the generic skill guide and the output of `start-work` and `end-work` describe this pattern when
  the setting is on and say what they say today when it is off. (7) *The acceptance step.* The step of `decisions.md`
  that asks whether to commit an accepted but not implemented change is unchanged: the setting does not make that commit
  automatic. (8) *Release.* `CHANGELOG.md` has the one entry of `P-C114`.
- **TC-D107** *(approved; modified by MI-D50, TC-D109)* **Live decisions only by default.** Every command that prints the text of a decision prints only the live ones by default, and
  `--history` brings the rest back (`P-C115`). (1) *The commands.* `show`, every view of `ready` (including `--ai` and
  `--json`) and any other command that prints decision text. One flag, `--history`, with the same meaning in each; a
  command that prints no decision text does not take it. (2) *The default.* A `superseded` or `dropped` decision prints
  as its first line only, the id and the tag (`TC-D12 superseded by TC-D40`), whether its body is already archived
  (`MI-D48`) or still in `design.md`. `show` does not follow `modifies` or a citation into a decision that prints that
  way. (3) *With `--history`.* The whole text prints, read from `archive.md` when the decision is archived and from
  `design.md` when it is not. (4) *The guides.* The skill guide and the `implement` guides tell the AI to read through
  these commands and not to open `archive.md` unless the user asks. (5) *Release.* `CHANGELOG.md` has the one entry of
  `P-C115`.
- **TC-D108** *(approved; modified by MI-D50, TC-D150, TC-D151)* **Archive command.** A command, `dq-design archive`, moves the bodies of superseded and dropped decisions into the
  archive, and it also converts an existing repository (`P-C115`). (1) *What it does.* For every `superseded` or
  `dropped` decision whose body is in `design.md`, it writes the entry to `archive.md` (`MI-D48`), leaves the stub, and
  checks that the entry equals the text it removed. A second run changes nothing. It edits no other text and no other
  kind of item. (2) *The conversion.* The same command converts a repository that has such decisions already; there is
  no separate migration. (3) *The review.* The AI runs it, shows the user the diff, and does not commit until the user
  has reviewed it, because the approval guard (`CX-D35`) allows the move only when the text is identical and the user
  is the one who checks the result. (4) *When.* The command is run by hand, and `build --strict` reports a decision
  that is still unarchived (`decision-unarchived`, `CX-D35`), so it is not forgotten; `build` does not edit
  `design.md`. (5) *The guides* tell the AI to run the command when it supersedes a decision, in the same step as the
  supersession. (6) *Release.* `CHANGELOG.md` has the one entry of `P-C115`.
- **TC-D110** *(approved; modified by TC-D111, TC-D132, TC-D133 and TC-D152)* **Consolidate command.** A command, `dq-design consolidate <id>`, repoints the citations of the decisions that a
  consolidation supersedes (`P-C116`). (1) *When.* The AI runs it by hand after the user has approved the new decision
  `<id>` and run `dq-design archive`; `build` never runs it, and it refuses a decision that is not `approved` or has no
  `supersedes` clause. (2) *What it rewrites.* In the design tree and in the comments and tests of the source, every
  citation of a decision named in the `supersedes` clause becomes a citation of `<id>`. It leaves alone the tags, the
  text of `<id>` itself, `archive.md`, the files under the history folder, and a citation inside a history sentence
  (one holding a word the tool already reads, such as `supersedes`, `superseded by`, `modifies`, `modified by` or
  `settles`). (3) *Approved decisions.* It edits an approved decision only to change such a citation, and the approval
  guard allows exactly that edit when the only change in the decision is an id named by the clause; the tag gains
  `; revised YYYY-MM-DD` (today's date), as `decisions.md` says for a revised citation. The user's approval of `<id>`
  covers it, and the user reviews the diff before any commit. (4) *Report.* It prints each change as file, line, old id
  and new id, and a second run changes nothing. (5) *Only chains.* A decision superseded by one decision with no
  modifiers (`MI-D51` (3)) keeps being handled as today, by hand.
- **TC-D109** *(approved; modifies TC-D107; revised 2026-12-31)* **Show passes through a superseded decision.** `show` passes through a superseded decision (`P-C115`). In `TC-D107` (2),
  a superseded decision that `show` reaches by following (from an implementation item's `Covers`, or from another decision's
  `superseded by` or `modified by`) prints as its first line only, as one that was asked for does, and `show` goes on
  to follow its successors, so the chain of `TC-D77` (3) from a replaced decision to the live one that replaced or
  changed it is kept. Only the body of the superseded decision stays out of the output. With `--history` the whole text
  prints, as before, and `--no-follow` still prints only the ids asked for.
- **TC-D111** *(approved; modifies TC-D110; modified by TC-D113, TC-D140)* **Consolidate tags and history files.** `consolidate` repoints a citation in a tag and leaves the history files
  alone (`P-C120`). (1) *Tags.* In `TC-D110` (2), a citation in the tag of a decision, in a clause that the tool does not
  read as a relation (`see`), of a decision named by the `supersedes` clause becomes a citation of `<id>`. The clauses
  the tool reads (`supersedes`, `superseded by`, `modifies`, `modified by`, `settles`) and the tag of `<id>` itself stay
  as they are. An approved decision whose tag changes gains `; revised YYYY-MM-DD`, and the approval guard accepts that
  edit when the only change in the decision is an id named by the clause, as it does for a revised citation in the text
  (`CX-D39`). (2) *Left alone.* Besides what `TC-D110` (2) names, it leaves the change files, the goal files and the
  findings files under a `research/` folder of the design tree, which record history as the files under the history
  folder do. The research topics listed in a `design.md` are repointed, as they are live design text. (3) *Report.* The
  rows and `Covers:` fields that now hold `<id>` more than once are listed as before, and the list says that `check`
  reports a decision with more than one Coverage row (`CX-D41`).
- **TC-D112** *(approved; modifies TC-D59; settles P-C119 questions 1, 2, 3, 4 and 5; modified by TC-D116, CX-D46 and TC-D126)* **Next-id command.** A command, `dq-design next-id
  <series>`, gives a new record the next free number and reserves it through a git ref, so that two worktrees or two
  machines never give one number to two records (`P-C119`). (1) *Command.* A series is an id prefix with its kind
  letter, such as `TC-D`, `TC-I`, `P-C` or `P-G`; the command is added to the list of `TC-D59`. It prints the reserved
  id and nothing else, and creates no file. (2) *Number.* The candidate is one more than the highest number of the
  series defined in the design tree (the archive files included) of the checked-out tree; no other branch is scanned.
  With a remote, one `git ls-remote` of the reservations of the series comes first, and the candidate starts above the
  highest number reserved there; with no remote the local refs are read. (3) *Reservation.* The reservation is the ref
  `refs/<namespace>/<id>` on a commit made as `TC-D84` (1) makes a claim, so the holder is the git user name and the
  worktree folder and never an email address, and it is pushed without force (a local `update-ref` that expects no
  old value when there is no remote). A refusal means the number is taken: add one and try again, up to 20 times, and
  then stop with an error. The push decides; the read of (2) only saves round trips. If the remote cannot be read or
  pushed to, the command stops with exit 1 and gives no number. (4) *Never released.* No command deletes a reservation
  and `release` does not touch one, so a number whose branch is unmerged, cancelled or failed stays taken. A gap in a
  series is accepted. Pruning the reservations that the default branch holds is not part of this decision. (5)
  *Settings.* An `[ids]` table in `dq-design.toml` has `enabled` (default `true`), `remote` (default `origin`) and
  `namespace` (default `dq-design/ids`, valid as `TC-D84` (4) requires, and different from the claims namespace and not
  inside it). It is validated in `config.py` even when switched off. With `enabled = false` the guides, references and
  help leave out every sentence about `next-id`, `next-id` stops with one line saying it is switched off and exits 2,
  and a new record is numbered by looking at the tree, as before. (6) *Guides.* The guide, the `implement` guides and
  `docs/` tell the AI to take the number of every new change, goal, decision, question, research topic and
  implementation item from `next-id`, never to look for it; the renumbering step of `implement-worktrees.md` stays for
  an id that was numbered by hand. (7) *Duplicates.* `check` already reports an id defined twice for every kind and
  gains no finding. (8) *Release.* `CHANGELOG.md` has one entry for `P-C119` (`TR-D5`).

- **TC-D113** *(approved; modifies TC-D111; modified by TC-D114, TC-D115, TC-D139 and TC-D140)* **Consolidate repoints relation clauses.** `consolidate` repoints the relation clauses of other decisions
  (`P-C120`). (1) *Clauses.* In `TC-D111` (1), a decision whose tag has a `modifies` or `modified by` clause that names a
  decision of the `supersedes` clause of `<id>` has that id replaced by `<id>`, an id then named twice in the clause
  being kept once. The clauses `supersedes`, `superseded by` and `settles`, and the tag of `<id>` itself, stay as they
  are. (2) *Targets.* Each decision that the `modifies` clause of `<id>` names and that does not yet say `modified by
  <id>` gains it in its tag, so that the two clauses match (`modifies-mismatch`). (3) *Revision.* An approved decision
  whose tag changed gains `; revised YYYY-MM-DD`, and the approval guard accepts the edit when its only change is such
  an id, or the added `modified by <id>`, in a `modifies` or `modified by` clause, as it accepts the edit of `TC-D111`
  (1). (4) *Report.* Each change is printed as file, line, old id and new id, and a second run changes nothing.

- **TC-D114** *(approved; modifies TC-D113)* **Consolidate adds the reverse link.** `consolidate` adds the reverse link to the tag of `<id>` (`P-C120`). In
  `TC-D113` (1), the tag of `<id>` itself stays as it is except for `modified by`: when `consolidate` repoints a
  `modifies` clause of another decision to `<id>` (so that decision now modifies `<id>`), `<id>` gains that decision in
  its `modified by` clause, so that the two clauses match (`modifies-mismatch`). A decision that `<id>` already lists
  is not added twice. When `<id>` is approved and already at `HEAD`, the approval guard accepts the added id as it
  accepts any `modified by` that a decision's `modifies` clause backs (`CX-D26`); a `<id>` that is new needs no guard.
  The report prints each addition as file, line, old and new clause, and a second run changes nothing.

- **TC-D115** *(approved; modifies TC-D113; modified by TC-D130 and TC-D131)* **Consolidate lists clause citations.** `consolidate` lists the citations that carry a clause number, for review
  (`P-C120`). In `TC-D113` (4), a repointed citation that is followed directly by a clause number, such as `TC-D33 (2)`
  or `TC-D33 (1), (2)`, keeps its number, but the new decision is a condensed restatement and numbers its clauses
  differently, so the number may now point at the wrong clause or at none. (1) *What is listed.* Each repointed
  citation, in any file `consolidate` edits (design files, sources and tests), whose old id is followed, after at most
  a closing backtick and one space, by a parenthesised clause number or a list of them (`(2)`, `(1), (2)`, `(2) to
  (6)`). (2) *The report.* After the repointed citations, a separate list "Clause numbers to review": file, line, the
  old id with its number as it was, and the new id, one line each, and nothing when there is none. The text is not
  changed by this list. (3) *No check.* No check verifies a clause number against a decision's text, which would mean
  reading every source file on every build; the list is the only flag, and the AI reviews each line against the new
  decision's numbering by hand. (4) A second run lists nothing, since the citations are repointed already.
- **TC-D116** *(approved; modifies TC-D112; settles TC-Q5; modified by CX-D46)* **Unreserved ids reported.** `check` and `build` report a new record whose id `next-id`
  did not reserve, so a hand-numbered id is caught before the merge (`TC-Q5`). The check is always on while `[ids]` is
  enabled, and writes nothing (`TC-D2`). (1) *Kind.* The new finding kind `id-unreserved` is added to `OTHER_KINDS` in
  `config.py` with the comment `TC-D116`. It is an ordinary finding, so `--strict` only decides the exit code, and
  `disable_kinds` can turn it off alone. The new notice kind `ids-unchecked` is added the same way. (2) *Which ids.* An
  id of a decision, question, research topic, implementation item, change or goal that the checked-out tree defines and
  the base does not. The base is the merge base of `HEAD` and the default branch of `[ids] remote` (`origin/HEAD`, else
  `main`, else `master`); uncommitted and untracked design files count as added. Every id in the tree before the base
  is left alone, so a repository that began before `next-id` reports nothing for its old records. (3) *Reserved.* An id
  is reserved when `refs/<namespace>/<id>` of `TC-D112` (3) exists, read with one `git ls-remote` of the namespace on
  `[ids] remote`; with no remote the local refs are read. The read is made only when the run has an added id, so a run
  that adds none makes no network call. An added id with no such ref is a finding. (4) *Switched off.* With `[ids]
  enabled = false` the check does not run and nothing is reported. (5) *Cannot verify.* If the reservations cannot be
  read, or no base can be found (a shallow clone, no default branch), the run is not failed: it prints the notice
  `ids-unchecked` with the reason, and reports no `id-unreserved` finding. A run that could not verify therefore says
  so, and never reads as one that did. (6) *Message.* The finding names the id and its file and line, says that it was
  not taken from `next-id`, and says to renumber it by the renumbering step of `implement-worktrees.md` and to take the
  new number from `dq-design next-id <series>`. No command reserves an id after the fact, since another worktree may
  have taken the number. (7) *Ratchet.* It is an ordinary finding for `design-baseline.txt` (`--allow-new` is never
  passed to baseline an `id-unreserved` finding, as for any other). (8) *Guides.* The guide, the `implement` guides and
  `docs/` say that `check` and `build` report an id that `next-id` did not reserve, and leave it out when `[ids]
  enabled` is false. This replaces the sentence of `TC-D112` (7) that `check` gains no finding. (9) *When `next-id`
  fails.* In `TC-D112` (3), the one-line error that `next-id` prints when the remote cannot be read or pushed to
  (exit 1) also says to wait until the remote can be reached, or to ask the user, and never to number the record by
  looking at the tree. The guide, the `implement` guides and `docs/` say the same, so an outage does not send the AI back
  to numbering by hand. A record numbered by hand during an outage is reported as `id-unreserved` by the first `check`
  or `build` that can read the reservations. (10) *Release.* `CHANGELOG.md` has one entry (`TR-D5`).
- **TC-D117** *(approved)* **Show prints the rationale pointer.** `show` prints a pointer line, `Rationale: <path>`, after a decision whose tag says
  `rationale` (`MI-D52`), and prints the file's text only with `--rationale`, a flag of its own and not part of
  `--history`. `P-C117`. The path is relative to the project root, like the location in the header of the entry (for
  example `design/model/items/rationale/MI-D52.md`), so that it opens as printed; the `rationale/<id>.md` of `MI-D52`
  names the place relative to the subsystem folder, as `research/` does. With `--json` the decision's entry gains a
  `rationale` key holding the path (relative to the root as well), and the text when
  `--rationale` is given (an added key does not raise the format, `OV-D60`). `ready` does not print a rationale.
- **TC-D118** *(approved)* **Guides carry the short-decision rules.** The guides carry the rules of `MI-D52`, `CX-D48`, `CX-D49` and `CX-D50`, so that an agent keeps a
  decision short without being told per project. The files an agent always loads stay short and do not cover the corner
  cases; those are in the references, which an agent loads when the line applies (`TC-D71`, `TC-D73`). `P-C117`.
  1. *Core, in `guide.md`.* A few sentences, only what an agent needs on every run: a decision holds the rule and may
     wrap over several lines; several points are one numbered list; the reasons go in `rationale/<id>.md`, which the AI
     does not open unless asked; and a pointer to `decisions.md` for the rest. It gives no limit, no check name and no
     exception.
  2. *Stub, `SKILL.md`.* It names the `--rationale` flag of `show` (`TC-D117`) and nothing else of this change. The
     installed copies follow the stub.
  3. *Detail, in the references.* `references/decisions.md` (the procedures): the wrapping at about 120 columns with
     the two-space indent; the numbered list (one at most, written `1. `, `2. `, never `(1) ... (2) ...` run together,
     `MI-D52` (7), `CX-D50`); where the rationale file is, the `rationale` clause of the tag and `show <id> --rationale`;
     the limit `[checks] decision_max_chars` (default 1400, about 12 lines of 120 columns) and that `decision-too-long`
     fails the build unless it is in the baseline; and how to shorten an existing decision. `references/conventions.md`
     and `docs/conventions.md` (the contract, which the tests hold equal): the folder, the clause and the three finding
     kinds with the setting. `references/model-files.md`: the folder and the clause.
  4. *Shortening an existing decision.* In place, approved ones too, because a supersession would add a decision and
     make the file bigger: the AI rewrites the decision to the rule, moves the reasons to `rationale/<id>.md` and adds
     the `rationale` clause to the tag (`MI-D52`). The approval guard (`CX-D3`) then refuses the edit, which is meant:
     the AI leaves the diff for the user, who reviews it and commits with the bypass variable set (`[approval]
     bypass_env`). The AI never sets the variable and never commits. This is written in `decisions.md` only.
  5. *Size.* The text added to `guide.md` and `SKILL.md` is small, and `dq-design measure` shows what it added.
  6. *Release.* `CHANGELOG.md` has one entry (`TR-D5`).
- **TC-D119** *(approved; settles P-C122 questions 1, 2, 3 and 4; modified by TC-D121, TC-D136)* **The list command.** `dq-design list` prints one line per record, so an agent
  sees what a subsystem already settles without opening `design.md`. `P-C122`.
  1. *Command.* A subcommand of its own, read-only, writing nothing, reading through the model and never the files.
     Filters `--kind decision|question|research|item|change|goal`, `--subsystem XX` and `--status <word>`; `--history`
     also lists superseded and dropped records, which are left out otherwise.
  2. *Line.* The id, the status word (a superseded record prints `superseded by <id>`) and the first sentence of the
     text, cut at 100 characters with `...`. The length is fixed and has no setting. Sorted by id, so the output
     diffs and feeds `show <id>...`.
  3. *No filter.* With no `--kind` and no `--subsystem` it prints a count of records per subsystem and kind and a hint,
     not the records; `--all` prints every record.
  4. *Kinds.* Goals and changes are covered as well as the records of `design.md` and `implementation.md`.
  5. *JSON.* `--json` has its own flat list (`id`, `kind`, `subsystem`, `status`, `summary`), not the item list of
     `ready --json`; the format number is unchanged (`OV-D60`).
  6. *Docs.* The guide's "Implementing the design" and the stub say to run it before writing a decision, to find the one
     to modify or supersede; `measure` counts its output (`TC-D85`); `CHANGELOG.md` has one entry (`TR-D5`).
- **TC-D120** *(approved; settles P-C123 questions 1, 2, 3 and 4; modified by TC-D136; revised 2026-12-31)* **The search command.** `dq-design search <term>...` finds the live records
  whose text matches, so an agent sees whether the design already settles a point before it writes a decision. `P-C123`.
  1. *Command.* A subcommand of its own, read-only, standard library only, reading through the model and never the
     files. Filters `--kind`, `--subsystem XX` and `--status <word>`; `--history` also searches superseded and dropped
     records; `--json` prints a flat list; `--limit N` sets the number of hits.
  2. *Terms.* Case-insensitive substrings, so `supersed` finds `superseded`; `--word` makes them whole words. A quoted
     phrase is one term. Several terms mean any of them. There are no regular expressions.
  3. *Ids.* A term shaped like an id is a whole token (`TC-D10` never matches `TC-D100`). `search <id>` prints the record
     that defines it first, then every record that cites it.
  4. *What is searched.* The bodies of decisions, questions, research topics, implementation items, changes and goals, and the rationale
     file of a decision (a hit there names the decision and the file). Research findings files only with `--findings`.
  5. *Hit.* The id, the status word, the file and line range (read from the model, as `show` prints them) and the line
     that matched, cut at 100 characters. Ranked by the number of terms matched, then by a match in the first line of the
     record, then by id. The default limit is 20 and is not a setting.
  6. *Docs.* The guide's "Implementing the design" and the stub name it; `measure` counts its output (`TC-D85`);
     `CHANGELOG.md` has one entry (`TR-D5`).
- **TC-D121** *(approved; modifies TC-D119; modified by TC-D122)* **Titles in list, show and ready.** `show`, `ready` and `list` print the title of `MI-D54` (`P-C124`).
  1. *Line.* The line of `list` is `<id> (<status>) <title>`, the title without its bold markers and with its full
     stop, replacing the cut first sentence of `TC-D119` (2). A record without a title still prints the cut first
     sentence of `TC-D119` (2), kept even when the `titles` group is on, so a project that switches the group off gets
     a useful line. `show` prints the title in the header and in `--brief`, and `ready` uses it as the summary of a
     question, a decision or a research topic.
  2. *Migration.* A model writes a title for every existing decision, question and research topic, one batch per
     subsystem (CR, CS, CX, MC, MI, OV, TR, then TC), and the user reviews each diff and commits it with the bypass
     variable (`MI-D54` (4)). A batch adds the title and changes nothing else in the text, and a superseded decision gets
     its title in the stub and in `archive.md`.
  3. *Switch.* `dq-design.toml` of this project sets the `titles` group off until the last batch is committed, and the
     last batch turns it on, so the build stays clean between batches.
  4. *Docs.* The guide, the stub and the references say how to write a title (a few words that name the rule, ending in
     a full stop, 80 characters at most), and `CHANGELOG.md` has one entry for `P-C124` (`TR-D5`).
- **TC-D122** *(approved; modifies TC-D121)* **show prints the text on the line after the title.**
  `show` prints the text of a decision, question or research topic on the line after its title (`P-C127`). Adds to
  `TC-D121`; the rest of it stands.
  1. *Rule.* For a titled record, `show` prints the title on its own line and then the rest of the text, also for a
     record written with the text on the same line as the title. `show --brief` is unchanged: the title alone.
  2. *JSON.* `show --json` is unchanged: `title` and the text are separate keys (`MI-D54` (2)).
  3. *Release.* `CHANGELOG.md` has the one entry of `P-C127`.
- **TC-D123** *(approved; settles P-C125 questions 1, 2, 3 and 4; revised 2026-12-31)* **Finishing a record reports what waits on it.** When a record is finished, the agent is told
  which records wait on it and how to unblock them (`P-C125`).
  1. *Guide.* Step 6 of the workflow and "End of the run" of the implement guides say: for every record of any kind (implementation item,
     change, decision, question, research topic) whose `Blocked By` or `blocked; by` names the finished id, remove the
     id; when nothing is left, an implementation item becomes `todo`, a decision `proposed`, a question or research topic `todo`, and a
     change `open`, always `open` and never the status it had before.
  2. *start-work.* Its last prompt, before the change is marked `done`, appends the ids that wait on the target (found the
     way `blocked-by-finished` finds them), as "then unblock P-C104, which waits on P-C103". Nothing is appended when
     none waits.
  3. *end-work.* It lists every record still blocked by a finished target and says how to unblock it.
  4. *Tell only.* No command edits the records: the agent makes the edit, so it is in the same diff.
  5. *Finding.* The message of `blocked-by-finished` names the fix, and the finding is printed first in the summary.
  6. *Release.* `CHANGELOG.md` has one entry for `P-C125` (`TR-D5`).
- **TC-D124** *(approved; modifies TC-D97; settles P-C126 questions 1, 2 and 3; revised 2026-12-31)* **A subagent runs the suite in the foreground.**
  The task of `start-work` and the implement guides say how a subagent runs the test suite and leaves no background
  work behind (`P-C126`). Adds to `TC-D97` (3); the rest of it stands.
  1. *Task text.* The line about the suite says to run it in the foreground with a long timeout and to write its output
     to a file, and to start no background command and no monitor.
  2. *Fallback.* If a run cannot finish in the longest foreground time, the subagent may start it in the background; it
     then waits for it and makes sure none of it still runs before the final report.
  3. *Guides.* `skill --implement` and `--worktrees`, in the section that gives the task to a subagent, say the same,
     and say that the parent takes no action on a repeated report of a finished implementation item.
  4. *Release.* `CHANGELOG.md` has one entry for `P-C126` (`TR-D5`), and a test checks the printed task.
- **TC-D125** *(approved; supersedes TC-D39, TC-D43, TC-D44, TC-D45, TC-D46; modifies TC-D36 and TC-D37; modified by TC-D41, TC-D48, TC-D51, TC-D61, TC-D63)* **One worktree per run, driven by the child.**
  Replaces the worktree variant of `P-C128`; `TC-D41`, `TC-D51`, `TC-D58`
  and `TC-D69` stand with their text adjusted, and `TC-D48` applies only to a branch merged after the parent's branch
  took the same number. `skill --implement --worktrees` serves this model:
  1. *One worktree.* For a set of ids (usually one change, or implementation items, one or several, or the ready ones when none are named) the parent makes one worktree and
     branch, named for the first id unless the user names another. If it exists, the parent asks whether to resume it
     or pick another name. A second set of ids is a second run.
  2. *The child.* The same kind of agent as the parent. It runs `worktree-setup`, then `skill --implement`, and runs
     `start-work`, `end-work` and the claims. The parent runs neither; it records the kickoff and the merge.
  3. *Kickoff.* The parent settles the design, commits it, and starts the child with the ids and `yes` or `no`, passed
     as `--commit` to the child's first `start-work`. With `no` the child commits once, when the work is complete; at a
     gap it stops with its work staged.
  4. *Questions and hand-off.* A question of the child goes to the parent, which asks the user, naming the id. The
     child's `worker_done` (Orca) carries the `end-work` report; without Orca the parent reads it in the worktree.
  5. *Without Orca.* The parent runs `git worktree add`, tells the user the command that starts a session in it, and
     waits for the user to say the child is finished.
  6. *Merge and cleanup.* The parent merges only into a clean tree, else it asks the user. The merge is correct with no
     conflicts (or only in generated files, which it regenerates) and `build --strict` and the full build with tests
     clean; otherwise it stops and keeps the worktree. Then it deletes the worktree by its exact selector (never
     `active`) and the branch with `git branch -d`, for a hand-started child too, and reports it. A worktree deleted
     before `end-work` gets `dq-design release` for each requested id.
- **TC-D126** *(approved; modifies TC-D112)* **Next-id reserves several numbers.**
  `next-id` takes several series in one call and reserves every number of the call (`P-C129`); `TC-D112` and `TC-D116`
  stand for each number.
  1. *Arguments.* One or more `SERIES` or `SERIES:COUNT` (`next-id TC-D:3 TC-I:5 P-C`); the count defaults to 1 and is at
     least 1. A series may appear once. A bad series, a bad count or a series given twice exits 2 and reserves nothing.
  2. *Limit.* A call reserves at most 100 numbers in all; a larger total exits 2 with one line and reserves nothing.
  3. *Cost.* The tree is built once and the reservations of each series are read once per call. Each number is reserved
     through its own ref as `TC-D112` (3) says, a refused number is skipped and the next tried, and the reservations
     may be pushed together.
  4. *Output.* One id per line, in the order of the arguments and increasing within a series, printed after the
     reservations are made. `next-id <series>` prints one id as before.
  5. *Failure.* If a reservation fails after others were made (exit 1), the call prints the ids it reserved, one per
     line, and the error on stderr. The ids printed are taken, and no other number is given. A failure before any
     reservation prints no id.
  6. *Guides.* The guide, the `implement` guides, `decisions.md`, `conventions.md` and `docs/` tell the AI to take all the
     numbers of a change in one call, and `TC-D116` (6) keeps naming `next-id <series>` for a renumbering.
  7. *Release.* `CHANGELOG.md` has one entry for `P-C129` (`TR-D5`).
- **TC-D127** *(approved; modified by TC-D128; revised 2026-12-31)* **Commands record live status.**
  The commands that record work write the live file of `OV-D63` (`P-C130`). A failed write prints one note and never
  changes the exit status.
  1. *Events.* `start-work` (its ids and target), each implementation item finished, `end-work` and `end-work --abort`, `next-id` (the
     reserved ids), and `claim` and `release` run by hand. An entry is keyed by item id, which a claim keeps to one
     holder (`TC-D84`); two sessions in one worktree are told apart only by their items.
  2. *Where.* Beside `[output] html` in the main worktree (the first of `git worktree list`), found from any worktree.
  3. *One writer.* Take `live-status.lock` (`O_EXCL`, retried for a few seconds, broken when about 10 seconds old), read
     the file (an unreadable one is empty), apply the change, prune, write it whole with the retry of `OV-D57`, release.
  4. *Prune.* Each write drops the entries whose branch is merged into main (`git merge-base --is-ancestor`) or whose
     worktree is gone. `dq-design live refresh` does the prune alone, for changes made outside the commands.
  5. *Crashed runs.* No heartbeat: the page greys an entry by age.
  6. *Settings.* `[live] enabled` (default true) and `stale_minutes` (default 60), validated in `config.py`; none for the
     place. The overlay does not depend on `[status] git_age` or `[claims] enabled`.
- **TC-D128** *(approved; modifies TC-D127)* **Reserved and idle entries are dropped.**
  `next-id` reserves ids in blocks (20 or 70 at once), most of which are then written into the design, and the file
  must not grow.
  1. *Defined.* Each write of the live file and `dq-design live refresh` also drop a `reserved` entry whose id is defined
     in the design of the entry's worktree or of the main worktree, read from disk (the uncommitted file counts).
  2. *Old.* The same writes drop a `reserved` entry whose `updated` is older than `[live] stale_minutes`, so an id that
     is never used does not stay. The number itself stays reserved in git (`TC-D112`).
  3. *Idle.* The same writes drop every entry of a holder and branch that has no `started` entry and whose newest
     entry is older than `[live] stale_minutes` (all its `done`, `ended` and `aborted` entries), merged or not.
  4. *Cost.* One parse of each of the two designs per write, however many ids the write reserves. When a design cannot
     be parsed nothing is dropped for rule 1.
  5. *Limits.* A `started` entry is never dropped by this decision, and the rule of `TC-D127` (4) stands.
- **TC-D129** *(approved; modifies TC-D58; settles P-C132 questions 1 and 2)* **A child worktree is not muted.**
  A child that ends its turn is the session the user waits on (`TC-D125`), so its end-of-turn notification is sent.
  1. *No mute.* `worktree-setup --child` no longer mutes end-of-turn hook notifications in the worktree. `TC-D58` (2) and
     the child part of `TC-D58` (4) no longer hold.
  2. *The flag stays.* `--child` is still accepted and does nothing beyond a plain `worktree-setup`, so a task text from
     an earlier release keeps working. The served worktree texts say `worktree-setup`.
  3. *Old markers.* A `mute-end-*` marker that an earlier release wrote is no longer honoured. The end-of-turn check
     deletes it when it finds it, and a worktree needs no other cleanup.
  4. *Parent.* The one-turn `notify --skip-end` of `TC-D58` (1) and the parent's use of it under Orca stay, as do the
     question and permission-prompt hooks (`TC-D58` (3)).
- **TC-D130** *(approved; modifies TC-D115; settles P-C136 questions 1, 8 and 10; modified by TC-D139 and TC-D155)* **Consolidate holds back numbered citations.**
  `consolidate` repoints a bare id and never rewrites a citation that carries a clause number, because no rule maps an
  old clause to a new one (`P-C136`). In `TC-D115`, a held citation stays as written and still names the superseded
  decision, so `cites-superseded` and `source-superseded-ref` report it until the AI corrects it.
  1. *After the id.* `(2)`, `(1), (2)`, `(1) to (3)` or `(1) and (2)` right after the id, with or without a backtick or
     one space.
  2. *Before the id.* One or more numbers, with or without a noun (clause, part, step, rule, point, instruction,
     condition, item, section), then `of` or `in`, then the id, as in `(2) of TC-D110` or `rule 4 of TC-D110`. When
     several ids follow, every id of the run is held.
  3. *Weak signal.* One of those nouns, `§` or an ordinal word (first to tenth, last, final) within 40 characters of the
     id in the same sentence holds it as a possible clause reference.
  4. *Mixed runs.* In a run of ids the bare ones are repointed and the numbered one is kept.
  5. *A heuristic.* A phrasing it does not recognise is repointed. The tests use the lines of this repository that carry
     numbers.
  6. *Tags.* Tag clauses carry no clause number, so `TC-D113` (1) is unchanged.
- **TC-D131** *(approved; modifies TC-D115; settles P-C136 question 9; modified by TC-D155)* **Consolidate reports held citations as blocks.**
  `consolidate` lists each held citation (`TC-D130`) for the AI to correct, one block per old id and number, in place of
  the "Clause numbers to review" list of `TC-D115` (2) (`P-C136`).
  1. *Block.* The old clause text, the numbered points of `<id>`, and under "Cited at" each file and line with its
     comment line. A text is cut at about 160 characters and the cut shows as `...`.
  2. *Extraction.* The old clause is read from the archived decision, or from `design.md` when it is not archived, by the
     markers `(1)`, `(2)` in sequence (a number right after an id is a citation, not a point) or from an indented `1.`
     list.
  3. *Cannot extract.* When the old clause is not found, or `<id>` has no numbered points, the block says in capitals
     that code cannot extract it and that this is no sign the citation is correct. It tells the AI to read `show <old
     id> --history` and `show <id>`, find the point that carries the meaning and correct the number, or cite the
     decision alone when it has no points.
  4. *Possible clause reference.* A weak signal (`TC-D130` (3)) is a block with that heading: correct the number if the
     comment relies on part of the old decision, otherwise replace the id.
- **TC-D132** *(approved; modifies TC-D110; settles P-C136 questions 2, 3, 4, 5 and 15; modified by TC-D135)* **Consolidate lists the other files that name an old id.**
  `consolidate` also searches the repository for the old ids and lists the files it did not read, for the AI to correct;
  it never edits them (`P-C136`). In `TC-D110` (2), the sources and the design tree are repointed as before.
  1. *Files.* Every text file that git lists (tracked, or untracked and not ignored) that the source scan and the design
     scan did not read. A file with a NUL byte or over 1 MB is skipped.
  2. *Ids.* Only the old ids of the `supersedes` clause, in one pass; ids that exist nowhere are not searched.
  3. *Skipped.* The files `TC-D111` (2) leaves alone, a citation inside a history sentence, and the paths of the
     `ignore` setting.
  4. *Setting.* `[consolidate] ignore` in `dq-design.toml`, a list of glob patterns relative to the project root
     (default empty), validated in `config.py` and shown by `--show-config`.
  5. *List.* One item per file with its lines, at most 10 of them: the second kind of outstanding work of `TC-D133`.
  6. *No finding.* `check` gains no kind, so a project that never consolidates has no check for these files.
  7. *`CHANGELOG.md`.* It names the setting (`TR-D5`).
- **TC-D133** *(approved; modifies TC-D110; settles P-C136 questions 7, 13, 14, 18 and 19; modified by TC-D156)* **Consolidate prints the same outstanding work on every run.**
  The outstanding work is computed from the repository, not from the edits of the run, and one run shows a batch of it
  (`P-C136`). In `TC-D110` (4):
  1. *Outstanding work.* The held citations (`TC-D131`), the files that name an old id (`TC-D132`), the rows and
     `Covers:` fields that hold `<id>` more than once, and the test names not renamed because the new one exists. They
     print on every run, the same while nothing changes; the list of edits made says what the run did, so a rerun
     prints none.
  2. *Order.* Each list by relative path (with `/`), then line, then id, compared as plain strings; the edits in the
     same order.
  3. *Exit code.* 0 when nothing is outstanding, 1 when items remain, 2 on an error. The last line says that the edits
     were applied and how many items need review before `build --strict` passes.
  4. *Batch.* One run shows 5 items (a group of held citations, a file, a row or field, a test name) in the order of
     point 1. `--limit N` sets the number, `--all` shows every item, `[consolidate] batch` sets the default. A group or
     file shows at most 10 places and says how many more.
  5. *Subset.* The first and last lines say "SHOWING 5 OF 143 OUTSTANDING ITEMS; 138 NOT SHOWN" with the count of each
     list, and the last tells the AI to correct the shown items and run the command again. Only the report is limited:
     the first run repoints every bare id.
  6. *`CHANGELOG.md`.* It names the exit code and the setting (`TR-D5`).
- **TC-D134** *(approved; settles P-C136 questions 6, 16 and 17; modified by TC-D148, TC-D152 and TC-D157)* **A guide to read before consolidating.**
  The AI reads one guide before it consolidates decisions, and it covers what no tool can check (`P-C136`).
  1. *Reference.* `references/consolidating.md`, in `REFERENCES` and in the stub `SKILL.md`; `skill --consolidate`
     prints the same file, as `--implement` prints its workflow. `consolidate` has no flag for it.
  2. *Pointers.* A line in `guide.md` for superseding or consolidating a decision, the first sentence of "Superseding a
     decision" in `decisions.md` (its long paragraph on `consolidate` becomes that pointer), and the first and last
     lines of the output of `consolidate`. `conventions.md` keeps what the command changes and leaves alone.
  3. *Steps.* Before the command: write the new decision with every part that still holds, get the user's approval,
     tag the old ones, search the citers by id and topic, run `archive`. Then the command and each list of its report;
     then rerun until the exit code is 0, run `build --strict`, leave the diff and never commit.
  4. *Comments.* In a non-design file the AI writes the new id and nothing else: no "replaced by" or "supersedes", since
     git and the design hold the history.
  5. *Reading.* The AI reads each outstanding citation and applies no one rule to the whole list, works from the
     batches of `consolidate` and not from `build --strict`, and checks that a repointed comment still says what the new
     decision supports. When no point carries what a comment relied on, it leaves the comment and lists it, with file
     and line, for the user to decide.
- **TC-D135** *(approved; modifies TC-D132)* **Consolidate leaves history files alone.**
  A history file records what was true when it was written, so `consolidate` neither edits it nor lists it (`P-C137`).
  It adds to the files that `TC-D132` (3) skips:
  1. *Setting.* `[consolidate] history_files`: a list of glob patterns relative to the project root, with `/` as the
     separator and the syntax of `ignore`. The default is `["CHANGELOG.md"]`, the root file alone, the name and place
     that already get an HTML copy. A list a project sets replaces the default.
  2. *Effect.* A file that matches is not rewritten and not listed, wherever the command would have read it: the
     design tree, the sources and the other files. The other checks are as before.
  3. *Not `ignore`.* `ignore` stays the project's own list of files that are not searched for other files, empty by
     default, so a project that sets it keeps the default history file.
  4. *Validation.* `config.py` checks the entries as it does those of `ignore`, and `--show-config` prints the setting.
  5. *Text.* `consolidating.md` and `conventions.md` ("Consolidating") name the setting, and `CHANGELOG.md` says that
     the root file is no longer listed (`TR-D5`).

- **TC-D136** *(approved; modifies TC-D119, TC-D120)* **The kind of an implementation item is `implementation`.**
  A record that is an implementation item has the kind `implementation`, not `item` (`MI-D58`, `P-C140`).
  1. *Filter.* `--kind decision|question|research|implementation|change|goal` in `list`, `search` and `ready`. The old
     value `item` is still accepted and means `implementation`; help and docs show only the new value.
  2. *Output.* Wherever a command prints or writes the kind of a record (the `"kind"` of the `--json` output of
     `list`, `search`, `show` and `ready`, the kind in the plain output and the entries of `live-status.js`), an
     implementation item is `implementation`. A stored value that holds the old kind (a claim) is read as the new one.
  3. *Templates.* The conditions of the bundled templates are `commit-per-implementation-item` and
     `no-commit-per-implementation-item`, as the setting `[work] commit_per_implementation_item` is named.
  4. *Release.* `CHANGELOG.md` names the new value, the JSON output and the alias (`TR-D5`).

- **TC-D137** *(approved; modifies CX-D30, CX-D34, MI-D44, MI-D45)* **Finding kinds name the record they are about.**
  The finding kinds that say "item" are renamed for what they mean (`MI-D58`, `P-C140`):
  `item-malformed` to `implementation-malformed`, `item-summary` to `implementation-summary`, `item-deviations` to
  `implementation-deviations`, `item-evidence` to `implementation-evidence`, `item-manual` to `implementation-manual`,
  `coverage-unknown-item` to `coverage-unknown-implementation`, and `item-line-malformed` (a `design.md` bullet that is
  not read as a design record item) to `design-record-malformed`. `depends-on-items-renamed` keeps its name, because it
  reports the old field name. The messages, `config.py`, the guide, the references, `docs/` and the tests use the new
  names, and `CHANGELOG.md` lists every rename (`TR-D5`).

- **TC-D138** *(approved)* **The old finding kind names keep working.**
  A project that has a baseline or a configuration naming an old finding kind (`TC-D137`) is not broken by the rename.
  1. *Baseline.* A line of `design-baseline.txt` that names an old kind is read as the new kind; `baseline update`
     writes the new names.
  2. *Configuration.* `[checks]` settings that name an old kind (a disabled kind or group member) are read as the new
     kind, and `--show-config` prints the new name.
  3. *Output.* Findings are printed and written under the new name only.
  4. *Removal.* The aliases stay until a later decision removes them.

- **TC-D139** *(approved; modifies CX-D26, TC-D113, TC-D130; modified by TC-D147 and TC-D155)* **Consolidate and the guard carry points.**
  `modified by` carries points, and a consolidation holds back an entry that carries points (`MI-D60`, `P-C139`).
  1. *Modified by.* Each decision that the `modifies` clause of `<id>` names gains `modified by <id>` (`TC-D113` (2)),
     with `on (points)` when the entry had points. The entry mirrors the `modifies` entry exactly: one already equal is
     left alone, so a second run changes nothing, and one that differs is not rewritten but reported by
     `modifies-mismatch`, which now compares points.
  2. *Held.* `TC-D113` (1) repoints a bare id as before. An entry that carries points is held as written, as a citation
     with a clause number is (`TC-D130`), and reported as a block (`TC-D131`), because no rule maps an old point to a
     new one. It still names the superseded decision, so `cites-superseded` reports it. This changes `TC-D130` (6).
  3. *Guard.* The guard accepts the tag-only edit that adds `modified by <id>` with points as it accepts the id alone
     (`CX-D26`), when the points are those of the `modifies` entry on the other side. Any other edit of points is
     `approved-text-changed`.
  4. *Migration.* `migrate tags` keeps points and the `on` form.

- **TC-D140** *(approved; modifies TC-D111, TC-D113)* **Consolidate merges a repeated cover.**
  `consolidate` leaves no `Covers:` field that names one decision twice (`CX-D59`, `P-C139`). It changes `TC-D111` (3),
  whose report listed such fields, and `TC-D113`.
  1. *Merge.* When `consolidate` repoints the ids of a `Covers:` or `Builds On:` field and the result names `<id>` more
     than once, it merges the entries into one at the place of the first. Entries with points are joined, each number
     once and in order (`` `CX-D20` (3), `CX-D20` (2) `` becomes `` `CX-D20` (2, 3) ``). An entry with no points names
     the whole decision, so it absorbs the entries with points: the merged entry is the bare one.
  2. *Held entries.* An entry that carries points to a superseded decision is held as written (`TC-D130`, `TC-D139` (2))
     and still names the old id, so it is never part of a repeat of `<id>`; it stays a block for the AI. When the AI
     corrects it to `<id>` and that makes a repeat, `implementation-malformed` reports it (`CX-D59`).
  3. *Report.* Each merge is printed as file, line, the field as it was and as it is now, and a second run changes
     nothing. The list of `TC-D111` (3) names only the Coverage rows that now hold `<id>` more than once.
  4. *Only the field.* The text around the entries and the other fields of the implementation item stay as they were.
     The report says for each merged field to reread the `Done when` and `Deliverables` of the implementation item, which
     may describe the old split.

- **TC-D141** *(approved; settles P-C143 questions 2 and 7)* **The project state file.**
  A project records the dq-design release it was migrated to in `.dq-design-state.toml` (`P-C143`).
  1. *Place.* The project root (`--root`, by default the git top level), beside `dq-design.toml`. The place is fixed and
     no setting names it, so the gate of `TC-D143` finds it without reading any settings.
  2. *Contents.* `version`, the release the project was last fully migrated to. While a migration is in progress it also
     holds `target`, the release being migrated to, and `done`, the ids of the Migration Steps (`TC-D145`) finished
     toward it. It holds no dates; git holds them.
  3. *Writer.* Only `init` (`TC-D144`) writes it. It is committed and never edited by hand.
  4. *Unversioned.* A project with no such file is unversioned. It is treated as being at 0.3.9, the oldest release in
     use, so `init` checks every Migration Step of a later release.

- **TC-D142** *(approved; modifies TC-D9; settles P-C143 question 1)* **The running version is one constant.**
  The version of the running tool is one constant, read by everything that needs it (`P-C143`).
  1. *The constant.* `__version__` in `src/dq_design/__init__.py`, which `pyproject.toml` reads as its dynamic version.
     `package_version()` returns it, so `-V`, `--show-config`, the header of `skill`, the stamp of the skill stubs
     (`TC-D13`) and the gate (`TC-D143`) cannot disagree. The package metadata is no longer read and there is no `dev`
     value, which changes `TC-D9`.
  2. *Override.* `DQ_DESIGN_VERSION=<version>` makes the tool act as that version, for the gate and for `init`. The
     tests use it, and so does a developer who tests a migration. The user guide does not describe it.
  3. *Release.* A release changes the constant and does not reinstall the package. Its own stub copies are refreshed by
     `init` (`TC-D145`); the published `skills/dq-design/SKILL.md` is still edited by hand.

- **TC-D143** *(approved; settles P-C143 question 3)* **Every command checks the project's version first.**
  Before any settings are read, every command compares `version` of the state file (`TC-D141`) with the running version
  (`TC-D142`).
  1. *Refusal.* A project with no state file, or with an older `version`, is refused with "run `dq-design init`". A
     project whose `version` is newer is refused with the minimum tool version, which is that `version`. The exit code is
     3, a code of its own (1 is a finding and 2 an error). A `version` that is not a dotted release is refused the same way.
  2. *Compared as numbers.* `0.3.10` is after `0.3.9`.
  3. *Not gated.* `init`, `--version`, `--help`, `skill`, `agent-hook` and `notify`. `skill` prints what the AI needs
     during a migration; the other two are run by hooks on every AI event and must not fail there.

- **TC-D144** *(approved; modifies TC-D3, TC-D33; settles P-C143 questions 6 and 8)* **`init` migrates an existing project.**
  `init` scaffolds a new project and migrates an existing one (`P-C143`).
  1. *Two jobs.* With no design tree it scaffolds as before and writes the state file at the running version. With a
     tree it migrates. A Migration Step may rewrite an existing file, which `TC-D3` and `TC-D33` forbid for scaffolding.
  2. *Migrating.* It lists the Migration Steps (`TC-D145`) after `version` that are not done, runs each automatic fix and
     checks it again, and prints each manual step as instructions for the AI. With every step clean it writes `version`
     at the running version and removes `target` and `done`, and exits 0. Otherwise it writes `target` and `done` and
     exits 1.
  3. *`--done <migration-step-id>`.* It records in `done` a step that has no check.
  4. *Settings.* A TOML syntax error stops `init` (exit 2). An unknown key or an invalid value takes the default and is
     reported; the check of a Migration Step finds it and its fix resolves it.
  5. *The end.* With every step clean it runs `check` and prints its summary line, saying that a new finding is fixed
     and that only the user baselines or disables one. It never delays the state update.

- **TC-D145** *(approved; settles P-C143 questions 5 and 9)* **Migration Steps.**
  A Migration Step is one unit of work that a release asks of a project (`P-C143`).
  1. *Definition.* An id, the release that introduced it, instructions for the AI, an optional check and an optional
     automatic fix. The check returns what is wrong, is empty when clean, is idempotent and reads the files as they are.
  2. *Pending.* A step with a check is pending while its check finds something; one without is pending until
     `init --done` records it. An automatic fix is followed by its check, which must be clean.
  3. *Built in.* Every release has two: create the state file of an unversioned project, and refresh the stamped skill
     stubs (`TC-D13`).
  4. *Approved decisions.* A step edits one only as the approval guard accepts (`CX-D60`). Any other edit the
     instructions leave to the user, and no step sets the bypass variable.
  5. *Not steps.* The new finding kinds, the changes of the JSON output, the generated files that `build` rewrites, the
     new settings that have defaults, and `live-status.js` with its lock file.

- **TC-D146** *(approved; modified by TC-D149, TC-D150; settles P-C143 question 5)* **The Migration Steps of the first release.**
  After the two built-in steps, each with its check and its fix (`TC-D145`).
  1. `tag-spellings`: an old spelling of a tag, a change, a goal or an implementation item; the rewrite of `migrate tags`.
  2. `removed-settings`: a `[ids]` letter, a `[status.<kind>]` table or `[goals] word` (`TC-D81`); removed when equal to
     the default, manual when the project set its own words.
  3. `agent-hooks`: hooks that lack `SubagentStart` or `PostToolUseShow`, or a launcher that differs from the bundled one;
     the hook files and the launcher are rewritten.
  4. `ci-workflow`: a generated `.github/workflows/design-site.yml` pinned to an older release; regenerated.
  5. `archive-superseded`: the finding `decision-unarchived`; `dq-design archive`, after asking when the project baselined it.
  6. `renamed-finding-kinds`: an old kind name in `[checks]` or `design-baseline.txt` (`TC-D138`); rewritten.

- **TC-D147** *(approved; modifies TC-D13, TC-D89, TC-D91, TC-D139)* **`migrate tags` becomes a Migration Step.**
  The command is removed and its work is the step `tag-spellings` (`TC-D146`).
  1. *Kept.* The rewrite (`TC-D89` (2)), the list of lines it leaves to a person (`TC-D89` (3)), the points and the `on`
     form (`TC-D139` (4)) and the refusal to write over uncommitted changes to the files it would touch (`TC-D89` (1)).
  2. *Changed.* The command, its dry run and `--write`: the step runs in `init`, and what it cannot rewrite is printed as
     instructions with file, line and reason. The messages, the references and the help that name `migrate tags` name
     `dq-design init`.
  3. *The stub warning.* The message that a skill stub is out of date (`TC-D13`) goes: the gate refuses the run and the
     built-in step refreshes the stubs.

- **TC-D148** *(approved; modifies TC-D134)* **The guide replaces by default and consolidates on request.**
  The AI replaces and archives, and only the user starts a consolidation (`P-C144`).
  1. *Default.* A decision that takes the place of others carries `replaces` (`MI-D64`). The AI tags each old one
     `replaced; by`, runs `dq-design archive` and stops: it corrects no citation of the old id and does not run
     `consolidate`.
  2. *User only.* `consolidate` is run, and `supersedes` written, only when the user asks for it in that turn; an earlier
     request carries over to nothing. The command has no confirmation flag: the rule is in the text.
  3. *Pointers.* In `TC-D134` (2) the line of `guide.md` and the first sentence of "Superseding a decision" in
     `decisions.md` name replacing and consolidating apart, the second as the user's. The sentence of `decisions.md` that
     runs `consolidate` right after the archive goes. `consolidating.md`, its output and the stub open by saying that
     only the user starts it, and that it collapses a base decision and the decisions that modify it.

- **TC-D149** *(approved; modifies TC-D146, CX-D32)* **The CI workflow pin is a Migration Step of every release.**
  The step `ci-workflow` (`TC-D146` (4)) is a step of every release like the refresh of the skill stubs (`TC-D145` (3)),
  and the notice of an outdated pin goes (`P-C143`).
  1. *Every release.* `ci-workflow` names no release of its own. Each migration compares the pin of a generated
     `.github/workflows/design-site.yml` with the running release, and its fix regenerates the file as
     `init --ci github --force` does, keeping the Pages deployment or the `--from-source` form the file has.
  2. *Notice gone.* `check` no longer prints `notice[workflow-pin-old]` and no longer reads the files under
     `.github/workflows/`: the gate stops a project at an older release until `init` has run the step (`TC-D143`).
  3. *Unchanged.* A `--from-source` file has no pin and is clean, and a file this tool did not generate is left alone.

- **TC-D150** *(approved; modifies TC-D108, TC-D146)* **Archive and its Migration Step take a replaced decision.**
  `dq-design archive` and the step `archive-superseded` handle a `replaced` decision as a `superseded` one (`MI-D65`,
  `CX-D62`, `P-C144`).
  1. *Command.* In `TC-D108` (1), `archive` moves the body of every `superseded` or `replaced` decision whose body is in
     `design.md`, leaves the stub with its tag, and checks that the entry equals the text it removed.
  2. *Step.* `archive-superseded` (`TC-D146` (5)) finds `decision-unarchived` for either status and runs the same
     command, after asking when the project baselined the finding. The name of the step does not change.
  3. *Release.* A project that writes `replaced` needs this release: once `init` has written the state file's
     `version`, the gate (`TC-D143`) stops an older tool on that project, and the `CHANGELOG.md` entry of `P-C144` says so.

- **TC-D151** *(approved; modifies TC-D108; modified by TC-D157)* **The manual says a replaced decision is archived as a superseded one.**
  `docs/conventions.md`, in the section "The archive of superseded decisions", and every other manual page that names
  only `superseded` for the archive, name `replaced` as well, and say that an agent replaces and archives while only the
  user starts a consolidation (`TC-D148`, `P-C144`). The heading of the section may keep its words.
  The archive page of the HTML output says "superseded or replaced and archived".

- **TC-D152** *(approved; modifies TC-D110, TC-D134)* **A consolidation is three calls.**
  `consolidate` takes one parameter per call, and the three calls replace the bare `consolidate <id>` (`P-C138`). Each
  is computed from the repository, stores nothing and can be repeated.
  1. *Plan.* `--plan <id>...` is read-only and finds the set that goes together (`TC-D153`).
  2. *Check the map.* `--check-map <new id>...` works on a `proposed` or `approved` decision, edits nothing, and checks
     the clause map (`TC-D154`). It prints what is wrong and what to write. Exit 0 when the map is complete, 1 when not.
  3. *Finalize.* `--finalize <new id>...` refuses a decision that is not `approved`, has no `supersedes` clause
     (`MI-D51`) or whose map fails `--check-map`. It repoints (`TC-D155`) and lists the outstanding work (`TC-D156`,
     `TC-D133`); `TC-D110` (2), (3) and (4) hold.
  4. *Order.* Plan; the user answers; write the new decision and its map as `proposed`; `--check-map` until it exits
     0; the user reviews both and approves; tag the old decisions and run `archive`; `--finalize` until it exits 0;
     `build --strict`; leave the diff.
  5. *No parameter.* `consolidate` alone prints the usage, which names `--plan`, and exits 2. `TC-D110` (1) no longer
     applies.
  6. *Guide.* `consolidating.md`, its output and the stub (`TC-D134`) name the three calls in that order, and each call
     ends with what to run next. Only the user starts a consolidation (`TC-D148`).

- **TC-D153** *(approved)* **Plan finds the set to consolidate.**
  `consolidate --plan <id>...` reads the ids the user named and returns the whole set that must go together
  (`TC-D152` (1), `P-C138`).
  1. *Set.* The connected group of decisions linked by `modifies`, `modified by`, `replaces`, `replaced by` and
     `part of`, up to the base and down to every other modifier; a decision that is in a group (`MI-D67`) brings in
     the whole group. It includes `approved` and `replaced` decisions, leaves out a decision that is already
     `superseded`, and ignores `see` and plain citations. A member that is `proposed` is named, with the note that it
     is settled first.
  2. *Output.* The count, and for each decision its id, title, status and number of points, in id order. It never
     refuses because the set is large.
  3. *Instruction.* Show the user the set and wait for the answer: they may narrow it or name more starting ids. Then
     write the new decision, with one `supersedes` clause naming the set and a clause map (`TC-D154`), as `proposed`,
     carrying every part of the set that still holds. Nothing is written before the user answers.
  4. *Pending.* A decision of the set that a new decision's `supersedes` clause already names is reported with that
     new id, so a second plan after a stop says where the work is.
  5. *Exit.* 0, or 2 on an unknown id.

- **TC-D154** *(approved)* **A consolidation carries a clause map.**
  Each old point is mapped to a point of the new decision, or dropped with a reason (`P-C138`).
  1. *Where.* Section `## Clause map` of `rationale/<new id>.md`; the tag carries `rationale` (`CX-D51`).
  2. *Rows.* `- <old id> (<n>) -> <new id> (<m>), <new id> (<k>)` or `- <old id> (<n>) -> dropped: <reason>`. A decision
     with no numbered points has one row, `- <old id> -> ...`. Many-to-one and one-to-many are allowed.
  3. *Group.* Each decision of a group (`MI-D67`) lists only the rows that go to its own points; a drop is listed in
     one file, and once across the group.
  4. *Checks.* Across the group: every point of every old decision of the set (read from `design.md` or `archive.md`)
     has a row; each target is a point of the named new decision; each drop has a reason; no point is both carried
     and dropped.
  5. *Not checked.* That a reason is true, or that a carried point carries the meaning. The user reviews the map with
     the new decision before approving, and samples the drops.

- **TC-D155** *(approved; modifies TC-D130, TC-D131, TC-D139)* **Finalize repoints numbered citations by the map.**
  `consolidate --finalize` repoints a citation that carries a point, which `TC-D130` held back, because the map gives
  the new point (`TC-D152` (3), `TC-D154`, `P-C138`).
  1. *Rewrite.* `<old id> (n)` becomes the targets of its row, `<new id> (m), <new id> (k)`; targets in one decision
     join, `<new id> (1, 3)`. A bare old id becomes the new id, and with a group every part that takes a point of it.
  2. *Where.* Where `TC-D110` (2) repoints a bare id, and the entries with points of `modifies`, `modified by`, `see`,
     `Covers:` and `Builds On:` (`TC-D139` (2)), joined as `TC-D140` says.
  3. *Dropped.* A citation of a dropped point is not rewritten. It is listed as a block with the reason from the map,
     for the AI to fix or to put to the user (`TC-D156`).
  4. *Not in the map.* A number that is no row, and a weak signal (`TC-D130` (3)), stay held as blocks (`TC-D131`),
     with the map row when there is one.

- **TC-D156** *(approved; modifies TC-D133)* **Finalize lists what rests on a dropped point.**
  For each dropped point `--finalize` lists what rests on it, for the AI to decide; the tool changes none of it
  (`P-C138`).
  1. *Items.* An implementation item whose `Covers:` names the dropped point, or names the old decision whole while it
     has a dropped point. The AI corrects the `Covers:`, or sets the item `dropped` or `superseded` (`MI-D68`); it is
     listed no more once it does either.
  2. *Rows.* Each Coverage row of an old decision that has a dropped point, with its items and test prefixes.
  3. *Tests.* The tests with the old prefix of such a decision are not renamed (`TC-D110`). They are listed until the
     AI renames or deletes them.
  4. *Outstanding.* These lists join the outstanding work of `TC-D133` (1), computed from the repository, in the
     batches and the exit code of `TC-D133`; the AI runs `--finalize` again until the exit code is 0.
  5. *Guide.* `consolidating.md` has a line for each of item, row and test.

- **TC-D157** *(approved; modifies TC-D134, TC-D151)* **Every guide and manual page names the three calls.**
  The skill, the guides and the manual say how a consolidation now runs (`TC-D152`, `P-C138`), in the same change
  as the code, so that no page still tells the AI to run `consolidate <id>`.
  1. *Pages.* `references/consolidating.md` (the whole procedure: plan, the set shown to the user, the map, check the
     map, review and approval, tags and archive, finalize, and a line for each list of the report), `guide.md`,
     `references/decisions.md` ("Superseding a decision"), `references/conventions.md` and its copy
     `docs/conventions.md` (the entries "The archive of superseded decisions" and "Consolidating"), and the stub
     `skill/SKILL.md`, whose installed copies (`.agents`, `.claude`) and stub version follow the release steps.
  2. *Command.* `consolidate --help` and the first and last lines of each call name the next call and the guide
     (`TC-D134` (2)).
  3. *What stays.* Only the user starts a consolidation, and an agent replaces and archives by default (`TC-D148`).
     A page names `replaces` and `supersedes` apart, and says a consolidation may take in replaced decisions
     (`MI-D66`) and may be a group (`MI-D67`).
  4. *Tests.* A test reads each page and fails when it still names the bare `consolidate <id>`.
  5. *`CHANGELOG.md`.* One entry for `P-C138` names the three calls, the map, the new status, the new clause and the
     new finding kind (`TR-D5`).

- **TC-D158** *(proposed; rationale)* **Finalize and the points of an old decision.**
  What `--finalize` does with an entry or a citation of an old decision that carries points (`P-C147`). It modifies
  `TC-D152`, `TC-D153`, `TC-D155` and `TC-D156`; on approval the tag gains `modifies TC-D152, TC-D153, TC-D155,
  TC-D156` and each gains `modified by TC-D158`.
  1. *Inside the set.* An entry `modifies OLD (points)` or `modified by OLD on (points)` in a decision of the set goes
     away with it, as every decision of the set is superseded (`TC-D153` (1)), and `--finalize` rewrites none of them.
     This changes `TC-D155` (2) for these entries.
  2. *The whole set.* The user may add starting ids at the plan step but never narrow the set; this changes `TC-D153`
     (3). `--finalize` refuses a `supersedes` clause that lacks a decision linked by `modifies` or `modified by` to one
     it names, and names the missing decision. So no decision outside the set carries an entry that names one in it.
  3. *Other citations.* Every other numbered citation of a point of an old decision, such as `see OLD (2)`, is rewritten
     through the map (`TC-D155` (1), (2)).
  4. *Left listed.* A bare `Covers:` entry and the Coverage row of an old decision that has a dropped point are not
     rewritten, so `TC-D156` (1) and (2) keep listing them. This changes `TC-D155` (1).
  5. *Whole decision dropped.* A bare citation of a decision whose row is `OLD -> dropped: <reason>`, with no point, is
     not rewritten and is listed as a block with the reason, as a dropped point is (`TC-D155` (3)).
  6. *One group.* `--finalize` takes new decisions of one group; ids of two groups are refused (`TC-D152` (3)).

## Research

- **TC-R1** *(done; findings research/TC-R1-agent-detection-signals.md)* **How a process knows its agent.** Which environment variables and process facts tell a
  process that Claude Code, OpenCode, Pi or Antigravity started it, and which command and folder show that each is
  installed? Observed on Windows with a probe script on 2026-12-09, for `P-C32`.
- **TC-R2** *(done; findings research/TC-R2-agent-waiting-hooks.md)* **Hooks for a waiting agent.** How do the hooks or plugins of Claude Code, Antigravity and OpenCode let a command run when the
  agent is waiting for the user, for `P-C51`? For each: which events cover a question, the end of a turn and a
  permission prompt; how long the agent has waited when the event fires, and whether that can be set to 60 seconds;
  whether an answer cancels or prevents it; what the command is told, and how it can learn the id of the item of
  interest; whether subagents and worktrees trigger it; and where the hook is configured, so that `init` could install
  it.
- **TC-R3** *(done; findings research/TC-R3-agent-token-use.md)* **Where an agent's tokens go.** Where do an AI agent's tokens go when it works with a dq-design tree, for `P-C75`? For each typical
  session (what is next, implement one item, settle a question, run the checks and fix findings, record a new change):
  which things the agent reads in order (the skill and guide text, the output of `ready`, `show`, `build` and `check`,
  the overview files, the design and implementation files it opens), how large each is, and how much of it the agent
  uses. Method: (1) list the static text (stub, guide, implement guides, references, the instruction section) and the
  command output an agent can read; (2) find what agents really read in the Claude Code session transcripts of this
  project (the `dq_design` commands, the `Read` calls on `design/` files, the size of each result, what is read twice),
  and fill the gaps of the five scenarios by running the commands by hand; (3) measure in bytes and words with a script
  kept in the repository, run against this repository and against healthly (read-only commands only), because many
  outputs grow with the number of items; (4) count real tokens for a sample of about ten outputs with the Claude API
  token counter and report whether the bytes-to-tokens ratio is stable enough for the proxy; (5) estimate by hand, on a
  sample, how much of each output the agent used, and say that this is an estimate. Leave the baseline, the findings
  file and the script, so that a later change can be compared against the baseline.
- **TC-R4** *(done; findings research/TC-R4-guide-and-output-waste.md)* **Which output wastes tokens.** Which parts of the guide text and the command output waste tokens, and which cuts save the most for
  the least risk, for `P-C75`? Candidates to test: text repeated between the guide, the stub, the skills and the
  instruction section; full listings where one item or a change since the last run would do; accepted findings that the
  baseline already covers, printed again; headers, tables and long ids that carry little; and detail in the guide that
  could move to on-demand `--reference` files. For each: the tokens saved per session, what an agent would lose, and
  whether it is reversible.
- **TC-R5** *(done; findings research/TC-R5-design-file-layout.md)* **Layout and grammar cost.** Does the layout or grammar of the design files cost tokens that no output change can recover, for
  `P-C75`? For example an agent that must read a whole `design.md` to get the status of one decision, tags and summary
  lines that repeat what the `Summary:` already says, or a file split that would let `show` read less. For each idea:
  the tokens saved, and what it would change for healthly and for `TR-D5` (finding kinds, subjects and the baseline).
- **TC-R6** *(done; findings research/TC-R6-where-the-time-goes.md)* **Where the time goes.** Where does the time go today, for `P-C81`? Profile `ready`, `build` and `check` once with
  `cProfile` on this repository and on a generated one of 1,000 items; how much two runs on one machine differ (so the
  tolerance of `TC-D85` rests on a measurement); whether the HTML copies dominate `build`, and whether "rewritten only
  when stale" (`OV-D12`) keeps a second run cheap at scale; and how much of the time is git subprocess calls.
- **TC-R7** *(done; findings research/TC-R7-idle-prompt-with-subagents.md)* **Idle prompt with a background subagent.** Does Claude Code raise `idle_prompt` for the main agent while a background subagent is still
  running, for `P-C104`? Keep a log of `Notification`, `Stop`, `SubagentStart` and `SubagentStop` events with timestamps
  for a run in which the main agent ends its turn while a subagent works and then stays idle for more than 60 seconds.
  `TC-R2` read in the documentation that `idle_prompt` comes only if no background agent is still running; this topic
  checks that by observation. The findings go in `research/TC-R7-idle-prompt-with-subagents.md`.
- **TC-R8** *(done; findings research/TC-R8-post-tool-use-system-message.md)* **Does a PostToolUse system message show.** Does the `systemMessage` of a `PostToolUse` hook show to the user, for `P-C106`? Read the Claude
  Code hooks documentation, then run a test hook for a `Bash` call and note whether and how prominently the text shows
  in a terminal session, in the desktop app and in an IDE; whether a hook fires for a `Bash` call made inside a subagent;
  and what the hook receives on stdin (the command and the tool result), to tell a `start-work` run from a command that
  mentions it. The findings go in `research/TC-R8-post-tool-use-system-message.md`.
- **TC-R9** *(done; findings research/TC-R9-subagent-background-shell-hook.md)* **PostToolUse input for a background shell.** What does the `PostToolUse` hook of Claude Code receive when a subagent runs a shell command in the
  background, for `P-C104` and `TC-D101`? Keep a log of the stdin of `PostToolUse` for a run in which a background
  subagent starts a background shell (the `TC-R7` run 1 prompt) and for one where it runs a foreground shell: whether
  `agent_id` is present, which field says the call runs in the background (`run_in_background` or another), the tool
  names for both shells (`Bash`, `PowerShell`), and the order of the events against the `SubagentStop` of the hand-off.
  Also note whether a hook for the end of a background shell exists. The findings go in
  `research/TC-R9-subagent-background-shell-hook.md`.
- **TC-R10** *(done; findings research/TC-R10-two-background-shells-of-a-subagent.md)* **Two background shells of one subagent.** When a subagent has two background
  shells, does the end of each give its own `SubagentStart`, for `TC-D101` (2) and the limit noted in `TC-R9`? Keep the
  log of a run with two shells that end well apart, and of one with two that end at nearly the same time, to see whether
  a count of shells (up on a background call, down on a `SubagentStart`) would stay right. The findings go in
  `research/TC-R10-two-background-shells-of-a-subagent.md`.
- **TC-R11** *(done; findings research/TC-R11-start-work-block-in-terminal-desktop-app-and-ide.md)* **Status block through the hook.** Does the status block of a `start-work` run show to the user through the `PostToolUse` hook of `TC-D102`, and how prominently, in an interactive terminal session, in the desktop app and in an IDE, for `P-C113`? The user runs a `start-work` that ends with a hand-off line in each place, after `init --agent-hooks` and in a fresh session, and says what shows. The findings go in `research/TC-R11-start-work-block-in-terminal-desktop-app-and-ide.md`.

## Questions

- **TC-Q1** *(done; by TC-D10)* **One query command or three.** Should the query be one command (`ready` with `--blocked` and `--waiting`) or
  three separate commands (`ready`, `blocked`, `waiting`)? `TC-D10` proposes one `ready` command with mode flags to
  keep the top-level command list small (`TC-D59`, which supersedes `TC-D1`, `P-C19`).
- **TC-Q2** *(done; by TC-D10)* **Name of the scoping flag.** What should the subtree/change-scoping flag be named, given that `--root` is
  already the repository root (`TC-D4`)? `TC-D10` proposes `--target <id>` (alternatives: `--for <id>`, `--under <id>`,
  `--subtree <id>`).
- **TC-Q3** *(done; by TC-D14)* **Isolating git config always.** Should `GIT_CONFIG_GLOBAL=os.devnull` and `GIT_CONFIG_NOSYSTEM=1` (with `-c safe.directory=...`)
  be applied unconditionally to `dq-design`'s read-only git calls, or only as a fallback when a normal `git` call exits
  non-zero? (`P-C26`).
- **TC-Q4** *(done; by TC-D15)* **When to walk up for the config.** Should `dq-design.toml` walk-up happen *after* `git rev-parse` fails, or *before* invoking `git` at
  all (which also saves spawning a `git` subprocess for read-only queries)? (`P-C25`)
- **TC-Q5** *(done; by TC-D116)* **Report an unreserved id.** Should `check` report a record whose id was not reserved by `next-id` (`TC-D112`), so that an AI
  that numbers a new record by looking at the tree is caught before the merge and not by a duplicate id after it? Today
  nothing enforces `TC-D112` (6): a hand-numbered id collides with another worktree's only when both land in one tree,
  where `check` reports it defined twice (`TC-D112` (7)). Open points: (1) *Whether at all.* The alternatives are no
  check (the guides and the duplicate finding stay the only guard), a finding for an id in the tree with no
  reservation ref, or a hook that blocks the write. (2) *Scope.* Records that exist before `next-id` have no
  reservation, so the finding would have to cover only the ids added since the base branch (which branch, and how it
  is found), not every id in the tree. (3) *Setting.* Off by default as a new `[checks]` group or kind, or on whenever
  `[ids] enabled` is true; it must be silent with `enabled = false` and when the remote cannot be read. (4) *Cost.* It
  needs the reservation refs, so one `git ls-remote` per run, which `check` makes none of today (`TC-D2`). (5) *Fix.*
  What the message tells the AI to do for an id already in use elsewhere: the renumbering step of
  `implement-worktrees.md` or a command that reserves the id after the fact. (`TC-D112`)
