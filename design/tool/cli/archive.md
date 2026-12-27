## TC-D1

- **TC-D1** *(superseded; by TC-D59)* **The first set of commands.** The commands are `build`, `check`, `baseline update` and `init`. No command means
  `build`, and every option of earlier releases keeps working (`--strict`, `--stale-days`, `--baseline`, `-o`,
  `--markdown`, `--json`).

## TC-D12

- **TC-D12** *(superseded; by TC-D40)* **Companion skills bundled.** Extends `TC-D8`: bundle additional companion skills (starting with `dq-design-orca`, the Orca
  worktree orchestration workflow for implementing `dq-design` changes and ready items) as package data under
  `src/dq_design/skill/` (keeping repo copies under `skills/<name>/SKILL.md` and `.agents/skills/<name>/SKILL.md` in
  sync via tests), and extend `dq-design skill install-stub` so installing into a skills directory automatically
  installs all bundled skill stubs (without overwriting existing files unless `--force` is given).

## TC-D24

- **TC-D24** *(superseded; by TC-D60)* **Build is the one refresh and verify command.** `build --strict` is the one command that refreshes
  and verifies. (1) `build` (and the default command) always writes `STATUS.md` and the changes index, as well as the
  HTML and the JSON; it no longer needs `--markdown`, and there is no way to turn the Markdown off. (2) `--markdown` is
  still accepted, by `build` and the default command, and does nothing except print one line on stderr that it is
  deprecated and no longer needed; it is removed in a later release. A path given to it still names where `STATUS.md`
  goes, as before. (3) `build` runs the same checks as `check`, exits 1 under `--strict` on a new finding, and ends
  with the `Next:` line and the `next` JSON key when the run is clean, and takes `--target <id>`, exactly as `check`
  does (`TC-D22`, `TC-D23`). (4) `check` is unchanged and writes nothing (`TC-D2`); it is the command for a pre-commit
  hook or CI. (5) The stale-finding messages, the skill guide, the companion skills, the README and the manuals name
  `build --strict`, and `check --strict` only as the read-only variant (`P-C33`).

## TC-D26

- **TC-D26** *(superseded; by TC-D27)* **Init explains the README.** Extends `TC-D7` and `TC-D25`: `init` explains the
  README and offers a CLAUDE.md snippet. (1) `INIT_README` gets text near the top that says what the file is for (it
  names the layers and subsystems the tool is built on), that the first layer is the lowest, that a prefix is the layer
  letter plus one or two letters, and where the grammar is (`dq-design skill --reference readme-format.md`); and under
  the layer heading a sentence, written as an example the project replaces, saying what the layer is for and what
  belongs in it. The parser ignores this prose (`readme-format.md`). (2) The same text is in `examples/minimal/`'s
  README and in `readme-format.md`, and a test keeps the three in step. (3) `init` writes a short CLAUDE.md section
  that points to the `dq-design` skill and says where the project's own design facts go: when there is no CLAUDE.md it
  creates one; when there is one without the section it appends the section under a marker line; it never changes
  existing text and never writes the section twice. The snippet names no project-specific rule (`P-C35`).

## TC-D30

- **TC-D30** *(superseded; by TC-D32)* **Init as a loop of questions.** `init` is a loop of
  questions that ends in the work. (1) *One question list.* The questions are one table in code, each with an id, its
  default, what the answer affects, the option that carries the answer, and the earlier answer it depends on, if any.
  The prompt text, `init --help` and the skill guide are built from or checked against that table, and a test keeps
  them in step, as `TC-D27` does for the README text. A later change (the hook of `TC-D29` is the first) adds a
  question by adding a row. (2) *The questions.* Project name, docs folder, first layer and subsystem with their
  prefixes, the agents to install for, the instruction file (`TC-D28`) and the hook (`TC-D29`). License and owner are
  not asked. (3) *A turn.* Each run of `init` reads the answers on the command line. A default is shown but is not an
  answer. A question that depends on an earlier answer (the hook route only when a hook is wanted) is asked only once
  that answer is known, so the set of missing answers can grow from turn to turn, and the text says so. A wrong value
  (an unknown layer letter, a prefix that clashes) is asked again with the reason. While any answer is missing, `init`
  writes nothing and prints only the questions still open, each with its default, what it affects and its option, in
  plain text addressed to the AI: put these to the user, do not answer them yourself, then run `init` again with the
  answers added. `--json` prints the same as data. (4) *Exit codes.* 0 when `init` has done its work, 1 on an error
  or when it refused (`TC-D31`), and 2 while questions remain, so the AI can tell "asking" from "done" (`TC-D5`).
  (5) *`--yes`* accepts every default for the questions not answered, and so ends the loop at once. It does not
  override `TC-D31`. (6) *When the project exists.* In a repository that already has a `dq-design.toml`, `init` asks
  nothing and fills in what is missing, as `TC-D3` does today. (7) *Repeating.* The last call with the same answers
  changes nothing (`TC-D2`, `TC-D3`); it never overwrites a file.
