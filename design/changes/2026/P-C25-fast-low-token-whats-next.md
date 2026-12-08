# P-C25 Fast, low-token "what's next" query

Summary: P-C25 Status: open Scope: project Desc: Make answering "what's next to implement?" a single fast, low-token command by giving ready a one-shot overview (including open changes), falling back to dq-design.toml for root discovery, and exposing the query in the SKILL.md stub.

- *Created:* 2026-12-08
- *Spawned:*
- *Outcome:*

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

1. **One-shot summary in `ready` (default or flag).**
   - Surface a compact combined view (e.g., via a `--summary` / `--all` flag, or automatically including waiting items
     and open changes in `ready` output when `ready: 0`, or printing concise counts for ready / blocked / waiting / open
     changes on the header line).
   - Include `open` changes (one line per change: id, scope, title) when listing what can be picked up next, or via a
     dedicated `--changes` / summary section, so an empty implementation queue still gives a complete answer in one
     call.
2. **Config-file fallback for `--root` discovery.**
   - When `git rev-parse --show-toplevel` fails (or returns an error such as sandboxed `safe.directory`), walk up from
     the current working directory looking for `dq-design.toml` before failing and asking for `--root`.
3. **Zero-overhead read-only hint in `SKILL.md`.**
   - Add a 2–3 line "Quick read-only queries" section directly in the `SKILL.md` discovery stub pointing straight to the
     one-shot `ready` command, reserving `dq-design skill` for when the agent is actually editing design docs or needs
     conventions.

## Questions to settle when accepted

1. Should `dq-design ready` with no flags stay strictly "ready items only" (adding a `--summary` or `--overview` flag
   for the combined view), or should default `ready` include compact counts plus waiting items and open changes when
   `ready: 0`?
2. Should `dq-design.toml` walk-up happen *after* `git rev-parse` fails, or *before* invoking `git` at all (which also
   saves spawning a `git` subprocess for read-only queries)?
