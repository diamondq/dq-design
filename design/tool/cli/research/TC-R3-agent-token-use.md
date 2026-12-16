# TC-R3 Where an AI agent's tokens go when it works with a dq-design tree

Findings for `TC-R3`, gathered on 2026-12-15 for `P-C75`. Sizes are **measured**; the per-scenario totals are sums of
measured parts; the "how much the agent used" column is a **hand estimate** (method step 5). Nothing here is decided.

Subsystem: `TC` (command line). dq-design 0.3.9. Measured on this repository (about 130 items) and on healthly (about
620 commits, a much larger tree, read-only commands only).

## How it was measured

- `tools/token_measure.py` (kept in the repository, read-only, standard library only) has three modes:
  `static --root <repo>` (size in bytes and words of the guide text and the command output, and of the design
  files), `sessions --dir <transcripts>` (what agents read in Claude Code session transcripts), and
  `calibrate --dir <transcripts>` (real token counts, see below).
- The baseline it produced is left next to this file: `TC-R3-baseline-dq-design.json`,
  `TC-R3-baseline-healthly.json`, `TC-R3-baseline-sessions.json` and `TC-R3-baseline-calibration.json`. A later change
  re-runs the script and compares.
- The `static` mode does not run `build`, because `build` writes the overview files and the script must stay read-only.
  The size of what `build` prints comes from the transcripts. A clean `build --strict` prints about 690 bytes today,
  and 1,300 to 1,400 bytes on average in the transcripts (which include findings).
- Sessions: the 90 Claude Code transcripts of this project (2026-12-06 to 2026-12-15). 69 of them ran a `dq-design`
  command. The 24 transcripts of the subagents they started are counted with their session. Only Claude Code on this
  project was observed; healthly's transcripts were not read.
- Reading a design file is counted four ways: the `Read` tool, the `Grep` tool, and shell commands (Bash or PowerShell)
  that hold a reading verb and a path in `design/`, plus the `dq-design` commands themselves. The first version of the
  script counted only `Read`; the user asked whether `grep` and `sed` were covered, and they were not.
- **Real token counts without the token-counting endpoint.** There was no API key on this machine, so step 4 of the
  method could not be done as written. A transcript records the API's own `usage` for every assistant message, so the
  growth of the context across a turn that adds one tool result, less the previous output, is the real token count of
  that result (plus wrapping). 494 results were used (one result per turn, no other new text).

## Where the tokens go, over all 69 sessions

The transcripts of each session and of the subagents it started (24 files) are counted together. A design file is
reached in four ways, and each is counted on its own:

| Source | Calls | Bytes | Share of what the agent read | Tokens (at the ratio of its kind) |
|---|---|---|---|---|
| Guide text: `skill` (70), `--implement` (21), `--worktrees` (1), `--reference` (7), and `--help`, `skill --force` and the like | 108 | 989 KB | 17% | about 340 K |
| `build --strict`, `--target`, `--markdown`, `build`, `check --strict` | 447 | 627 KB | 11% | about 285 K |
| `ready` in all its forms, `state`, `baseline`, others | 94 | 111 KB | 2% | about 45 K |
| `Read` of files under `design/` and the READMEs (214 whole, 283 ranged) | 497 | 2,182 KB | 38% | about 1,150 K |
| The `Grep` tool with a path in `design/` | 291 | 698 KB | 12% | about 350 K (ratio assumed) |
| Shell commands that read a path in `design/`: `sed`, `grep`, `cat`, `head`, `tail`, `Get-Content` and the like | 282 | up to 1,055 KB | up to 19% | up to 530 K (ratio assumed) |

- **The shell row is an upper bound.** A command is counted when it holds a reading verb and a `design/` path, and all
  of its output is counted, including `git status`, `ls` or a `cat` of another file in the same command. A sample of 14
  of the 426 matching commands showed mostly real design reads, with some `sed -i` edits and other output mixed in.
  Not counted at all: `git diff` or `git log` of design files without a reading verb, and 147 repo-wide `Grep` calls
  (464 KB) that may or may not have hit design files. So the share of design-file access is **between 51% (`Read` and
  `Grep` only) and about 69% (with the shell commands)**, and is not known better than that. The first version of this
  table counted only `Read` (1,815 KB, 56% of a smaller total), which undercounted by a factor of 1.5 to 2.
- Per session that ran `dq-design`: about 25 KB of `dq-design` output and 42 to 57 KB of design files, 67 to 82 KB or
  31 to 39 K tokens, added once. Each result stays in the context for every later turn of the session, so what is read
  early costs more. Subagents account for 1,073 KB of the counted results.
- **The design files are the largest source, not the commands.** 77 reads of `tool/cli/implementation.md` (68 KB) and
  62 of `tool/cli/design.md` (70 KB) lead the list of files read with `Read`; the top 8 files are all `design.md` or
  `implementation.md` of a subsystem. Whole-file and ranged reads averaged 4.7 KB and 4.2 KB per result, so the Read
  tool's own cap bites on the big files. 270 reads were of a file already read in the same session (ranged reads of
  different parts count, so this is an upper bound; the `Grep` and shell ways cannot be attributed to a file).
- **The guide is loaded in almost every session, and again by subagents.** `dq-design skill` ran 70 times in 69
  sessions (10.8 KB on average, 8 sessions more than once); the `Skill` tool loaded
  the stub (2.5 KB) 57 times. A session that only asks "what is next" still pays for it.
- `build --strict` runs 4.4 times per session that ran it at all, 1.4 KB each. Every run prints 7 `wrote ...` and
  `copies in ...` lines (about 600 of the 690 bytes of a clean run) that an agent cannot act on.
- `ready --ai` is small (1.0 KB here, 3.1 KB on healthly) and `ready --next --ai` smaller (0.2 KB). `ready --json`
  grows with the tree (11 KB here, **285 KB on healthly**) but only 2 calls used it. `show` does not exist yet
  (`P-C73`).
- `--reference` loads a whole file: `conventions.md` is 63.5 KB, `model-files.md` 23.5 KB, `migrate.md` 8.4 KB,
  `readme-format.md` 5.2 KB. The 7 calls averaged 6.7 KB, so agents mostly asked for the small ones.

## Static text an agent can read (this repository, bytes)

| Text | Bytes | Grows with the tree? |
|---|---|---|
| The instruction section in `AGENTS.md` / `CLAUDE.md` (the dq-design part) | about 500 | no |
| The stub `SKILL.md` | 2,535 | no |
| `skill` (guide plus the settings header) | 13,196 | slightly (settings) |
| `skill --implement` | 8,445 | no |
| `skill --implement --worktrees` | 13,626 | no |
| `ready --next --ai` / `ready --ai` / `ready --ai --target X` | 214 / 1,040 / 250 to 690 | the list, yes |
| `check` (clean) | 143 | findings, yes |
| `STATUS.md` / `changes.md` | 7.9 KB / 14.9 KB (healthly's `STATUS.md`: 47.9 KB) | yes |
| A subsystem's `design.md` / `implementation.md` | up to 70 KB / 68 KB (healthly: up to 79 KB) | yes |

The guide sections: Starting point 1.5 KB, Working with the design 3.4 KB, Taking on a change 1.6 KB, Implementing the
design 2.7 KB, Verification before committing 3.4 KB. The implement guide: Reaching the user 1.0 KB, the rest each
under 1.5 KB.

## Is bytes a good enough proxy for tokens?

Tokens against bytes, as a straight line (tokens = overhead + bytes / ratio), from the real counts:

| Kind of result | Samples | Bytes per token | Fixed overhead per call | R² |
|---|---|---|---|---|
| `build --strict` | 160 | 2.2 | 130 tokens | 0.97 |
| `skill` (guide) | 31 | 2.9 | 250 tokens | 0.80 |
| All `dq-design` commands | 420 | 2.6 | 200 tokens | 0.81 |
| `Read` of a design file | 74 | 1.5 | none | 0.48 |
| Everything together | 494 | 2.2 | 134 tokens | 0.57 |

- **The usual 4 bytes per token is wrong for this text by a factor of 1.5 to 2.** Ids, paths, tables and `|` and `-`
  are expensive. Bytes divided by 2.5 is nearer for commands and the guide.
- **For a ceiling on one output over time, bytes are a good proxy**: within one kind the line is tight (R² 0.97 for
  `build`). **Across kinds they are not**: a byte saved in a design file is worth about twice a byte saved in the guide
  prose. So the snapshot and its ceilings can stay in bytes (question 1 of `P-C75`), but a report that adds a cut in
  one kind to a cut in another needs the ratio of its kind (the table above), and `measure --compare` should say so.
- **The fixed overhead per call is 130 to 250 tokens.** It includes the model's own call and reminders that this
  method cannot separate, so it is an upper bound. It is the figure for question 3 of `P-C75` (what a second call
  costs): a second call is worth it only when it saves more than about 200 tokens, which is about 500 bytes.
- The `Read` fit is poor (R² 0.48) because the Read tool adds line-number prefixes and caps what it returns; use its
  bytes only as an order of magnitude.

## The five scenarios

Each total is the sum of measured parts for this repository; "used" is a **hand estimate** from what this
repository's own guide and outputs say, not measured.

| Scenario | What the agent reads, in order | Bytes | Tokens | Used (estimate) |
|---|---|---|---|---|
| What is next | stub 2.5 KB, guide 13.2 KB (loaded by habit), `ready --ai` 1.0 KB | 16.8 KB | about 6 K | 11% of the guide (Starting point), all of `ready` |
| Implement one item (parent) | stub, guide, `--implement` 8.4 KB, `ready --ai --target` 0.7 KB, 3 `state` calls 3 KB, 4 `build --strict` 5.6 KB, the item's `design.md` and `implementation.md` ranges 10 to 40 KB | 45 to 75 KB | 20 to 30 K | 70% of the guide, 80% of `--implement`, a build line in 7 |
| Implement one item (each subagent) | stub, guide, its own reads, `build --strict` | 20 to 45 KB | 9 to 18 K | as above |
| Settle a question | stub, guide, the question's `design.md` range, `build` x2 to 3 | 35 to 55 KB | 15 to 22 K | one decision section out of 10 to 40 KB read |
| Run the checks and fix findings | `build --strict` x4, `check --strict` x1, the files named by findings | 7 to 25 KB (plus the guide if loaded) | 3 to 10 K | the finding lines only; the 7 `wrote` lines never |
| Record a new change | stub, guide, `conventions.md` or `model-files.md` (24 to 64 KB) if loaded whole, `changes.md` 15 KB, a design file range | 35 to 120 KB | 15 to 45 K | one rule of a 24 to 64 KB reference |

- The estimate of use was made by reading the outputs and the guide sections against the work of each scenario. The
  figures for the guide are the share of its sections that the scenario's steps name. They are approximate and may be
  off by half. They show the order, not a number to build on.
- The two ends of every row differ by a factor of 2 to 4, and the difference is nearly all the design files read and
  the references loaded whole, not the commands.

## Findings that matter for `TC-R4` and `TC-R5`

1. The design files an agent opens (51% of bytes read through `Read` and `Grep` alone, up to about 69% with the shell
   commands) cost more than the guide and every command together. `TC-R5` is where the largest saving may be; `P-C73`
   (`show`) attacks the same source. Which of the four ways to reach a file is cheapest for the agent is not known;
   `Grep` and `sed -n` return less per call than a whole-file `Read`, so a `show` command competes with them, not only
   with `Read`.
2. The guide text is a fixed 17% of bytes and is loaded in nearly every session, even when only `ready` is needed. It
   is the cheapest to cut and the easiest to measure (a fixed size).
3. Every `build --strict` of today's version prints about 600 bytes that are never acted on. The transcripts hold 303
   runs; if each had printed them, that is about 180 KB, or 80 K tokens, for nothing. This is an upper bound: the
   `wrote` and `copies` lines actually captured total 59 KB in 237 outputs (about 27 K tokens), because older
   versions printed fewer lines (`TC-R4` has the corrected figure).
4. `ready --json` and the overview files grow with the tree (healthly's is 25 times this repository's); the commands
   an agent uses (`ready --ai`, `ready --next --ai`, `check`) grow slowly. A ceiling test on this repository's fixture
   will not see the growth; the report that also runs on healthly should.
5. `--reference` files are loaded whole; `conventions.md` alone is 63 KB.

## Limits of these findings

- One agent (Claude Code), one project, 9 days. Other agents, and healthly's own sessions, may read differently.
- The ratios for `Grep` and shell results are assumed to be those of `Read` and of commands; only `build`, `skill` and
  `Read` were calibrated.
- The transcripts hold what the agent read, not what it used; "used" is an estimate.
- The token counts are the API's usage figures, differenced; the per-call overhead may include thinking tokens and
  reminders. No count came from the token-counting endpoint, so the once-per-release recalibration in `P-C75` should
  use it if a key is available, and check the ratios above.
- Old transcripts show older versions of the guide and the outputs, so the totals describe the sessions, not today's
  text; the "static" tables describe today's.
