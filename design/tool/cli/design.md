# Command line

*Depends on:* `MI`, `MC`, `CX`, `CS`, `CR`, `OV`.
*Used by:* `TR`.

The `dq-design` command and `python -m dq_design` (`src/dq_design/build_overview.py`, `main`).

## Decisions

- **TC-D1** *(approved 2026-12-06)* The commands are `build`, `check`, `baseline update` and `init`. No command means
  `build`, and every option of earlier releases keeps working (`--strict`, `--stale-days`, `--baseline`, `-o`,
  `--markdown`, `--json`).
- **TC-D2** *(approved 2026-12-06)* `check` writes nothing: no page, no Markdown.
- **TC-D3** *(approved 2026-12-06)* `init` writes a starter `dq-design.toml` and a one-subsystem docs tree, and never
  overwrites a file.
- **TC-D4** *(approved 2026-12-06)* `--root` defaults to the git top level of the current directory; nothing is derived
  from where the package is installed.
- **TC-D5** *(approved 2026-12-06)* Exit 0 when clean, 1 when `--strict` meets a finding the baseline does not allow, 2
  for an unusable configuration, docs tree or baseline.
- **TC-D6** *(approved 2026-12-06)* The package runs as `python -m dq_design` and as the console script `dq-design`.
  Messages and generated files name `python -m dq_design`, never the old `docs/build-overview.py`.
- **TC-D7** *(approved 2026-12-06)* The starter tree that `init` writes also holds one example change, `P-C1` in the
  changes folder, scoped to the project and `open`, so that it can be edited or deleted without a finding.
- **TC-D8** *(approved 2026-12-08)* Add a `skill` command (`dq-design skill` / `python -m dq_design skill`) that serves a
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
- **TC-D9** *(approved 2026-12-08)* Surface the installed `dq-design` version on the CLI so a shadowed global install is
  immediately obvious: `-V` / `--version` prints `dq-design <version>` and exits `0`; `--show-config` begins with a
  `# dq-design <version>` TOML comment header; and `skill` always starts with a version header
  (`**dq-design version:** \`<version>\``) whether or not a `dq-design.toml` is loaded. The version comes from
  `importlib.metadata` (falling back to `dev` when package metadata is unavailable).
- **TC-D10** *(approved 2026-12-08; settles TC-Q1, TC-Q2)* Extends `TC-D1`: add a read-only `ready` command (`dq-design ready` /
  `python -m dq_design ready`) that writes nothing (`TC-D2`), takes `--root` for the repository root (`TC-D4`), includes
  the installed `dq-design` version in its output (`TC-D9`), and supports view modes (`--blocked`, `--waiting`,
  `--next`, `--order`, `--tracks`, `--explain`, `--worktrees`, `--since <ref|date>`), filters (`--layer`,
  `--subsystem`, `--kind`, `--status`, `--target <id>` for subtree/change scoping so it does not collide with
  `--root`), and output options (`--ids`, `--json`, `--field <name>`, `--limit <n>`).
- **TC-D11** *(approved 2026-12-08)* Extends `TC-D8`: bundle a version-matched migration guide as `migrate.md` under
  `dq-design skill --reference migrate.md`, single-sourced at `src/dq_design/skill/references/migrate.md` (not
  duplicated into `docs/`; the reference-sync test only compares references that have a `docs/` manual counterpart)
  and included in `skill --references` and `skill --full`. The guide documents an end-to-end workflow for adopting
  `dq-design` in an existing repository — (1) inventory legacy docs and real source/test paths first, (2) propose
  layers (avoiding `P` when `project_prefix = "P"`), `<L><S>-` subsystems (`CX-D10`), file mapping, and up-front
  choices for human review before writing files, (3) map vision/principles to foundation decisions (noting non-code
  subsystems need no `implementation.md`), efforts/`PLAN.md` to changes and subsystem items, spikes/findings to
  `research/<id>-<slug>.md`, superseded decisions in place, crosswalk to `design/MIGRATION.md`, and archived originals
  to `design/history/` normalised to LF, (4) configure `dq-design.toml` (`[source]`, `[evidence]`, `[checks] manual`)
  and `.gitattributes` (`TR-D9`), and (5) verify with `build --markdown` and `check --strict`, baseline only
  user-approved legacy gaps, install the discovery stub, and update `CLAUDE.md`/`AGENTS.md` — and preempts the common
  conversion gotchas (`prefix-layer`, `depends-unfinished`, bidirectional `settled by`/`settles`, `change-unfinished`,
  Windows CRLF in archived files, and expected `notice[newly-approved]` on historical approval dates). Update
  `src/dq_design/skill/guide.md` and the discovery stub (`src/dq_design/skill/SKILL.md`, `skills/dq-design/SKILL.md`)
  to advertise `migrate.md` and trigger on migration/adoption requests.
- **TC-D12** *(approved 2026-12-08)* Extends `TC-D8`: bundle additional companion skills (starting with `dq-design-orca`, the Orca
  worktree orchestration workflow for implementing `dq-design` changes and ready items) as package data under
  `src/dq_design/skill/` (keeping repo copies under `skills/<name>/SKILL.md` and `.agents/skills/<name>/SKILL.md` in
  sync via tests), and extend `dq-design skill install-stub` so installing into a skills directory automatically
  installs all bundled skill stubs (without overwriting existing files unless `--force` is given).
- **TC-D13** *(approved 2026-12-08)* Extends `TC-D8`, `TC-D9`, `TC-D12`: stamp every bundled skill stub (`dq-design` and companion
  skills such as `dq-design-orca`) with a version marker so installed stubs can be checked for staleness. When
  `dq-design` runs against a repository, if any bundled skill stub is installed in the repository's skill directories
  (such as `.agents/skills/`, `.claude/skills/`, or `skills/`) and its version marker is missing or out of date
  relative to the running `dq-design` package, emit a message advising the user to refresh it with
  `dq-design skill install-stub --force` (naming the out-of-date stub path).
- **TC-D14** *(approved 2026-12-08; settles TC-Q3)* Extends `TC-D4`: isolate `dq-design`'s read-only git calls
  (`git.run_git`, `git.default_root`, `git.extract_tree`) from unreadable global and system git configuration only as a
  retry fallback when a normal git call exits non-zero (retrying with `GIT_CONFIG_GLOBAL=os.devnull`,
  `GIT_CONFIG_NOSYSTEM=1`, and `-c safe.directory=<repo>` or `*` as needed) and capture git `stderr` on failure instead
  of swallowing it. When `git.default_root()` fails, include git's `stderr` in the error message so environment or
  config failures are distinguishable from running outside a git repository (`P-C26`).
- **TC-D15** *(approved 2026-12-08; settles TC-Q4)* Extends `TC-D4` and `TC-D14`: when `git rev-parse --show-toplevel`
  fails, resolve the default `--root` by walking up from the current working directory looking for `dq-design.toml`
  before failing and asking for `--root`, so commands work even when `git` is unavailable or blocked in a sandbox. Use
  the same fallback resolution in `skill` when `--root` is omitted (`P-C25`).
- **TC-D16** *(approved 2026-12-08)* Extends `TC-D10`: add `--ready` (show only ready items, the previous default) and
  `--ai` (include an AI guidance header and next-step summary in text output, or attach structured guidance in `--json`
  per `OV-D30`) to `dq-design ready`. Calling `dq-design ready` with no mode flag (`--ready`, `--blocked`, `--waiting`,
  `--next`, `--order`, `--tracks`) selects the combined default view (`OV-D30`, `P-C25`).
- **TC-D17** *(approved 2026-12-08)* Extends `TC-D8`: compact the `dq-design` discovery `SKILL.md` stub for fast,
  low-token read-only queries: (1) add "what's next" trigger phrases (e.g., "what's next", "what to work on next",
  "ready work") to the frontmatter `description`; (2) replace the multi-step "Resolve the CLI for this repository"
  section with a static `DQ_DESIGN` command definition injected by `dq-design skill install-stub` (detecting whether the
  target repository is the `dq-design` repository itself via `src/dq_design/` or a consuming repository); and (3) add a
  brief "Quick read-only queries" section pointing directly to `ready --ai`, reserving `dq-design skill` for editing
  design docs or loading conventions (`P-C25`).

- **TC-D18** *(approved 2026-12-09)* Extends `TC-D8` and `TC-D17`: the discovery stub's `description` triggers on any
  mention of a change, decision, question, research or implementation id (such as `P-C28` or `OV-D27`) and on a request
  to implement, accept or work on one, and its body says to run `DQ_DESIGN skill` and read all of it first. The skill
  guide gains a "Taking on a change" section: accept the change, put every open question to the user and wait (never
  answer them or start coding first), record the decisions and items and list them in `Spawned:`, implement, mark the
  change `done` last. This repository's installed stubs are regenerated with `skill install-stub --force`
  (`P-C29`).

- **TC-D19** *(approved 2026-12-09)* Extends `TC-D5`: all text the tool and its tests read or write is UTF-8,
  whatever the platform's default code page. The tool opens every text file with `encoding="utf-8"` (and
  `newline="\n"` when writing), and `main()` reconfigures `sys.stdout` and `sys.stderr` to UTF-8, so output piped or
  redirected on Windows is UTF-8 and not the console code page. The tests decode the tool's output as UTF-8 and do not
  set `PYTHONIOENCODING` to make that work (`P-C31`).

- **TC-D20** *(approved 2026-12-09)* Extends `TC-D8` and `TC-D12`: `skill install-stub` and `init` install the bundled
  stubs into the skills folder of each agent tool that is installed, and add `--claude` and `--agents` flags to force
  one. (1) `.claude/skills/` is installed when Claude Code is detected, and `.agents/skills/` when Antigravity or
  OpenCode is detected. (2) A tool is detected when its command (`claude`, `antigravity`, `opencode`) is on `PATH` or
  its per-user folder exists (such as `~/.claude`). (3) `--claude` forces the `.claude/skills/` install and `--agents`
  forces the `.agents/skills/` install; each flag skips detection for its own folder only, and both together install
  both. A folder with no flag still follows detection. (4) When nothing is detected and no flag is given, nothing is
  installed and the tool says so, naming `--claude` and `--agents`; it exits 0. (5) The rules of `TC-D12` stay: no
  overwrite without `--force`, the version marker is stamped, `DQ_DESIGN` is injected, and `--target` still names any
  other folder. (6) `TC-D13` already checks `.claude/skills/`. A test keeps this repository's `.claude/skills/` copy in
  sync with the bundled stub, as `TC-D12` does for `.agents/skills/` and `skills/` (`P-C30`).
- **TC-D21** *(approved 2026-12-09)* Extends `TC-D20`: one table of AI agents in a new module `src/dq_design/agents.py` serves both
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
- **TC-D22** *(approved 2026-12-09)* Extends `TC-D10`: a `check` run that ends with no new findings prints one more line on stdout,
  after the existing output and without removing any of it, that says what to do next. (1) The line is printed on every
  such run, whoever calls it, and also when known findings are held in the baseline; it is not printed when the run has
  new findings or problems. (2) It starts with `Next:` and follows the first state that applies, from the same ranking
  as `ready --next`: `Next: implement <id> (run ready --next for details).`, `Next: the user must settle decision <id>
  before work can continue.`, `Next: the user must answer question <id>.`, `Next: close change <id> (everything it
  spawned is done).`, or `Next: nothing left to implement.`; items blocked on something outside the repository are named
  with what blocks them. (3) When the run also writes JSON (`--json`), the document gets a top-level `next` key with the
  state, the id and the same sentence, as `ready --json --ai` has its `ai` key (`TC-D10`). (4) The line is the output of
  the `ready` query run in process on the model already built, so a clean `check` does not build twice (`P-C32`).
- **TC-D23** *(approved 2026-12-09)* Extends `TC-D22`: `check` (and the default command) takes `--target <id>`, which limits only
  the `Next:` line. (1) The id is a change, item, decision or question, scoped as `ready --target` scopes it
  (`TC-D10`): a change covers what it spawned and what those depend on. An unknown id is an error and exits 2, as it
  does for `ready`. (2) Nothing else changes: the checks, the findings, the baseline, the summary line and the exit
  status cover the whole repository, so `check --strict --target <id>` passes and fails exactly as `check --strict`
  does. (3) With a target, the `Next:` line follows the states of `TC-D22` but looks only inside the target, so it never
  names an item outside it, and it also says when a decision, question, review or closing in the target is waiting on
  the user. When nothing in the target is left, it says so and names the target (`Next: nothing left to implement in
  <id>.`). The line is still printed only when the run has no new findings (`TC-D22`), and the JSON `next` key follows
  the target. (4) The skill guide tells an AI that is implementing a change to run `check --strict --target <change id>`
  after each item and follow its `Next:` line, in place of running `ready --target <change id>` (`TC-D22`).
- **TC-D24** *(approved 2026-12-09; adds to TC-D1, OV-D24 and TC-D22)* `build --strict` is the one command that refreshes
  and verifies. (1) `build` (and the default command) always writes `STATUS.md` and the changes index, as well as the
  HTML and the JSON; it no longer needs `--markdown`, and there is no way to turn the Markdown off. (2) `--markdown` is
  still accepted, by `build` and the default command, and does nothing except print one line on stderr that it is
  deprecated and no longer needed; it is removed in a later release. A path given to it still names where `STATUS.md`
  goes, as before. (3) `build` runs the same checks as `check`, exits 1 under `--strict` on a new finding, and ends
  with the `Next:` line and the `next` JSON key when the run is clean, and takes `--target <id>`, exactly as `check`
  does (`TC-D22`, `TC-D23`). (4) `check` is unchanged and writes nothing (`TC-D2`); it is the command for a pre-commit
  hook or CI. (5) The stale-finding messages, the skill guide, the companion skills, the README and the manuals name
  `build --strict`, and `check --strict` only as the read-only variant (`P-C33`).

## Research

- **TC-R1** *(done: research/TC-R1-agent-detection-signals.md)* Which environment variables and process facts tell a
  process that Claude Code, OpenCode, Pi or Antigravity started it, and which command and folder show that each is
  installed? Observed on Windows with a probe script on 2026-12-09, for `P-C32`.

## Questions

- **TC-Q1** *(settled by TC-D10)* Should the query be one command (`ready` with `--blocked` and `--waiting`) or
  three separate commands (`ready`, `blocked`, `waiting`)? `TC-D10` proposes one `ready` command with mode flags to
  keep the top-level command list small (`TC-D1`, `P-C19`).
- **TC-Q2** *(settled by TC-D10)* What should the subtree/change-scoping flag be named, given that `--root` is
  already the repository root (`TC-D4`)? `TC-D10` proposes `--target <id>` (alternatives: `--for <id>`, `--under <id>`,
  `--subtree <id>`).
- **TC-Q3** *(settled by TC-D14)* Should `GIT_CONFIG_GLOBAL=os.devnull` and `GIT_CONFIG_NOSYSTEM=1` (with `-c safe.directory=...`)
  be applied unconditionally to `dq-design`'s read-only git calls, or only as a fallback when a normal `git` call exits
  non-zero? (`P-C26`).
- **TC-Q4** *(settled by TC-D15)* Should `dq-design.toml` walk-up happen *after* `git rev-parse` fails, or *before* invoking `git` at
  all (which also saves spawning a `git` subprocess for read-only queries)? (`P-C25`)
