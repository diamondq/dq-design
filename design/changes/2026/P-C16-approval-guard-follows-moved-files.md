# P-C16 The approval guard follows moved files

Summary: P-C16 Status: open Scope: CX Desc: A design file that is moved or renamed is compared with its HEAD copy under the old path, so a move alone makes no approval findings.

- *Created:* 2026-12-06
- *Spawned:*
- *Outcome:*

Found on 2026-12-06 while renaming healthly's design tree from `docs/` to `design/` (the default since `P-C4`), with
`git mv docs design` and the `docs = "docs"` line removed from `dq-design.toml`. The approval guard (`CX-D3`,
`approval_guard()` in `impl_checks.py`) lists the changed files with `git diff HEAD --name-only --no-renames` and reads
each one's HEAD copy with `git show HEAD:<path>` under its new path. A moved file has no copy there, so every decision in
it counts as new: in healthly the move alone gave 281 `approved-undated-new` findings (decisions approved before dates
were written) and 139 `newly-approved` notices, and `--strict` failed.

The same blind spot hides real edits: an approved decision whose text changes in the same commit as a move is not
reported as `approved-text-changed`, and one dropped during a move is not reported as `approved-removed`.

What is wanted: the guard uses git's rename detection (for example `git diff HEAD --name-status -M`), or maps the
configured design folder's old location, and compares a moved file with its HEAD copy under the old path. A moved file
with unchanged decisions then gives no finding, and an edited approved decision still does. Moving the whole design
folder (the `[project] docs` setting changes in the same commit) is the case to test first.
