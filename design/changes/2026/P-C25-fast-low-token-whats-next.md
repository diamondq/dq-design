# P-C25 Fast, low-token "what's next" query

Summary: P-C25 Status: done Scope: project Desc: Make answering "what's next?" a single fast, low-token command by making default ready a combined view (with explicit --ready and --ai guidance), falling back to dq-design.toml for root discovery, and compacting SKILL.md with static CLI injection and next-work triggers.

- *Created:* 2026-12-08
- *Spawned:* `TC-Q4`, `TC-D15`, `TC-D16`, `TC-D17`, `OV-Q2`, `OV-D30`, `TC-I11`, `OV-I22`, `TC-I12`, `TC-I13`
- *Outcome:* Implemented `dq-design.toml` walk-up fallback for `--root` (`TC-D15`/`TC-I11`), combined default `ready` view with open changes and `--ai` guidance (`OV-D30`/`OV-I22`, `TC-D16`/`TC-I12`), and compact `SKILL.md` stub with static CLI injection and "what's next" triggers (`TC-D17`/`TC-I13`).

Raised by the user on 2026-12-08 after asking "what's next to implement?" triggered a cascade of tool calls and file
reads: reading `.agents/skills/dq-design/SKILL.md`, running `dq-design skill` to discover `ready`, trying to read
`STATUS.md` at the repo root, failing three `ready` invocations because `git` did not resolve `--root` inside the
sandbox, re-running `ready`, `ready --waiting`, and `ready --blocked` separately, and still having to read
`design/STATUS.md` and `design/changes.md` because none of the `ready` modes surfaced open changes once `ready: 0`.

## Friction points observed

1. **Skill bootstrap forces the full editing guide for read-only queries.**
   `.agents/skills/dq-design/SKILL.md` only directs the agent to run `dq-design skill`, without mentioning `dq-design ready`.
   Answering a simple status question therefore costs an extra turn and loads the entire editing workflow just to learn
   the query command exists.
2. **Root discovery fails when `git` is unavailable or blocked in a sandbox (`TC-D4`).**
   `default_root()` relies solely on `git rev-parse --show-toplevel` and errors out with
   `not inside a git repository; pass --root` even when `dq-design.toml` sits in the current working directory (or an
   ancestor). That causes a wasted round-trip before the agent retries with `--root .`.
3. **No single-shot "what's next?" mode in `ready` (`TC-D10`, `OV-D29`).**
   Getting the full picture currently requires separate invocations (`ready`, `ready --waiting`, `ready --blocked`) — and
   even all three together omit `open` changes. When the implementation queue is empty (`ready: 0`), the agent still has
   to fall back to reading the full `STATUS.md` and `changes.md` files to tell the user what candidate changes exist.

## Proposed improvements

1. **Combined default view and explicit `--ready` filter in `ready`.**
   - Calling `dq-design ready` with no filter flags (`--ready`, `--blocked`, `--waiting`) produces a combined view covering
     ready items, blocked items, waiting items, and `open` changes (one line per change: id, scope, title) so a single
     command gives the complete picture even when the implementation queue is empty (`ready: 0`).
   - Add an explicit `--ready` flag that shows only ready items (the previous default behaviour).
2. **`--ai` guidance flag for `ready`.**
   - Add an `--ai` flag to `ready` that includes a header and summary section explaining what is happening in the
     current state and what the AI should do next.
   - When combined with `--json`, attach that guidance/summary information under a dedicated key in the top-level JSON
     object.
3. **Config-file fallback for `--root` discovery.**
   - When `git rev-parse --show-toplevel` fails (or returns an error such as sandboxed `safe.directory`), walk up from
     the current working directory looking for `dq-design.toml` before failing and asking for `--root`.
4. **Compact `SKILL.md` stub with injected `DQ_DESIGN` command, read-only query hint, and "what's next" triggers.**
   - Update the `SKILL.md` frontmatter `description` to include trigger phrases for "what's next" and similar variants
     (e.g., "what's next", "what to work on next", "ready work") so agents activate the skill on status/next-step prompts.
   - Remove the multi-step "Resolve the CLI for this repository" section from the installed `SKILL.md` stub and replace
     it with a static `DQ_DESIGN` command definition injected by `dq-design skill install-stub` when run. `install-stub`
     detects whether the target repository is the `dq-design` repository itself (e.g., `src/dq_design/` exists) or a
     consuming repository and injects the appropriate command directly.
   - Add a 2–3 line "Quick read-only queries" section directly in the `SKILL.md` discovery stub pointing straight to
     `ready` (with `--ai`), reserving `dq-design skill` for when the agent is actually editing design docs or needs
     conventions.

## Questions to settle when accepted

1. *(settled by TC-D15)* Should `dq-design.toml` walk-up happen *after* `git rev-parse` fails, or *before* invoking `git` at all (which also
   saves spawning a `git` subprocess for read-only queries)?
2. *(settled by OV-D30)* What exact top-level key name and structure should `ready --ai --json` use for the AI guidance/summary?
