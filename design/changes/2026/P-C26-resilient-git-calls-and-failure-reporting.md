# P-C26 Resilient git calls and explicit git failure reporting

Summary: P-C26 Status: done Scope: project Desc: Isolate dq-design's read-only git calls from unreadable global git config and stop silently treating git failures as an empty repository or skipping git-backed checks.

- *Created:* 2026-12-08
- *Spawned:* `TC-Q3`, `TC-D14`, `TC-I10`, `CX-Q3`, `CX-D13`, `CX-I7`, `CS-Q2`, `CS-D9`, `CS-I6`
- *Outcome:* Read-only git calls retry once isolated from global/system git config (`TC-D14`, `TC-I10`), `default_root()` surfaces git `stderr` on failure (`TC-D14`, `TC-I10`), the approval guard fails closed with ephemeral `approval-git-error` including git `stderr` when `.git` exists and git fails (`CX-D13`, `CX-I7`), and `source.repo_files()` falls back to `os.walk` (skipping `.git` and `[source] skip_dirs`) on `git ls-files` failure (`CS-D9`, `CS-I6`).

Raised on 2026-12-08 after running `dq-design check --strict` inside a sandboxed environment where `git` failed with
`fatal: unable to access 'C:/Users/me/.gitconfig-dqgithub': Permission denied`. Because `git.run_git()` swallows
`stderr` and returns `None`, `dq-design` silently degraded instead of recovering or reporting the error:

- `source.repo_files()` treated `run_git(repo, "ls-files", ...) is None` as an empty repository (`set()`), emitting
  300 false-positive findings (`197 deliverable-missing-path`, `103 evidence-missing-path`).
- The approval guard (`CX-D3`), `blame_times`, and `last_change` silently got empty results with no warning or error.
- `git.default_root()` (`TC-D4`) failed with a generic `not inside a git repository; pass --root` without showing
  git's `stderr` (related to `P-C25`).

## Proposed improvements

1. **Isolate read-only `git` calls from global/system config on failure (or by default).**
   - `dq-design` only runs read-only plumbing commands (`rev-parse`, `ls-files`, `log`, `blame`, `show`, `worktree list`,
     `archive`), none of which need user-level global config (`~/.gitconfig` aliases, credentials, or `includeIf` files).
   - When a `git` call fails (or unconditionally, with `-c safe.directory=<repo>` as needed), retry with
     `GIT_CONFIG_GLOBAL=os.devnull` and `GIT_CONFIG_NOSYSTEM=1` so sandboxed and CI environments with unreadable
     external gitconfig includes work cleanly on the first try.
2. **Never treat a failed `git ls-files` as an empty repository.**
   - In `source.repo_files()`, distinguish "git returned 0 files" from "git failed (`None`)". On failure, either fall
     back to walking the repository filesystem (skipping `.git` and `[source] skip_dirs`) or report a single clear
     problem instead of hundreds of bogus `*-missing-path` findings.
3. **Surface `git` failure diagnostics instead of swallowing `stderr`.**
   - When `git` is present and `.git` exists but `git` exits non-zero, surface a clear warning or error with git's
     `stderr` rather than silently skipping the approval guard or emitting misleading downstream findings.

## Questions to settle when accepted

1. *(settled by TC-D14)* Should `GIT_CONFIG_GLOBAL=os.devnull` and `GIT_CONFIG_NOSYSTEM=1` be applied unconditionally to `run_git()` (with
   `-c safe.directory=<repo>`), or only as a fallback when a normal `git` call exits non-zero?
2. *(settled by CX-D13)* When `git` genuinely fails inside a git repo during `check --strict`, should the approval guard (`CX-D3`) fail
   closed with a problem/error rather than silently skipping?
3. *(settled by CS-D9)* When `git ls-files` fails in `repo_files()`, should `dq-design` fall back to `os.walk` (so non-git checkouts and
   restricted environments still verify paths) or emit a problem?
