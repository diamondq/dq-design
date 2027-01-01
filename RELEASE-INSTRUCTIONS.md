# Release instructions

The steps an AI follows when asked to create a release of dq-design (for example "release 0.3.5"). Versions follow
`TR-D5` and `TR-D18`: while the package is `0.x`, a new check or other new behaviour raises the third number, and
releases are distributed as tagged git dependencies (`TR-D4`), not through PyPI.

Commits are GPG-signed and need the user's passphrase, so do the steps up to the commit message, then stop and wait
for the user to ask for the commit, the tag and the push. Never run `git commit`, `git tag` or `git push` on your own
initiative, and put no `Co-Authored-By:` or other AI attribution in the commit message.

Use the Write tool for the commit message (a file in the scratchpad directory) and run `git commit -F <file>`; do not
pass multi-line text on the command line. Run every tool command from the source tree (`PYTHONPATH=src python -m
dq_design`), not an installed release.

## 1. Before changing anything

1. Start from `main` with a clean working tree (`git status --short` prints nothing). If there are uncommitted
   changes, stop and tell the user; do not fold them into the release.
2. Pick the version `X.Y.Z` from the user's request, or propose one from `CHANGELOG.md` (`## Unreleased`) and
   `TR-D18`, and confirm it if the user did not give it.
3. Run the checks and the tests. Both must pass before going on:
   - `PYTHONPATH=src python -m dq_design check --strict` (0 problems)
   - `.venv\Scripts\python -m pytest -n auto -q` (about 4 minutes, 852 tests on 2026-12-23; wrap in a time limit)
4. Look for performance hotspots (`TC-D85`): run `.venv\Scripts\python tools/perf.py compare` (it generates
   repositories of 100, 1000 and 5000 items and runs `check` three times on each, so it takes a few minutes; run it in
   the background). It prints the phases whose share of the time rose by more than 10 points since
   `design/perf-baseline.json`, the phases that grew more than 25% faster than the item count, and any change in the
   number of git calls; absolute times are shown and never flagged, and the command always exits 0. It is not a gate:
   tell the user what it flagged and carry on. Do not run `tools/perf.py baseline` as part of a release; the user
   decides when the baseline is rewritten (after a change that moved the numbers on purpose). The script and the
   baseline are not part of the release.

## 2. Bump the version everywhere

The version lives in more than one place. Change all of them in the same commit, to the same value:

1. `src/dq_design/__init__.py`: `__version__ = "X.Y.Z"`. This is the one place the version is set (`TC-D142`):
   `pyproject.toml` reads it as its dynamic version, and `-V`, `--show-config`, the header of `skill`, the stamp of the
   skill stubs and the gate all read the same constant.
2. `CHANGELOG.md`: rename `## Unreleased` to `## X.Y.Z (YYYY-MM-DD)` with today's date, and check it lists every finding
   kind added, removed or renamed and every message whose subjects changed (`TR-D5`). Add a fresh `## Unreleased`
   heading above it only if the file's convention at the time calls for one; the 0.3.4 release left none.
3. The skill stubs, which carry a `<!-- dq-design-stub-version: X.Y.Z -->` line:
   - `src/dq_design/skill/SKILL.md`
   - `skills/dq-design/SKILL.md` (the stub published for git-based skill loaders)
   - `.claude/skills/dq-design/SKILL.md` and `.agents/skills/dq-design/SKILL.md` (this repository's own copies)

   Edit the version comment of the published `skills/dq-design/SKILL.md` and of `src/dq_design/skill/SKILL.md` by hand
   (or with the Edit tool). This repository's own copies (`.claude/` and `.agents/`) are refreshed by `init`
   (`TC-D145`), not by hand. Do **not** regenerate the published `skills/` stubs with `skill install-stub --force` from
   the source tree: it writes the local `PYTHONPATH=src python -m dq_design` command into them instead of `dq-design`.

## 3. Confirm the version (there is no reinstall)

The tool reads its own version from the constant of step 2.1 and never from the package metadata (`TC-D142`), so the
editable install in `.venv` needs no refresh after a bump.

1. Confirm: `PYTHONPATH=src python -m dq_design -V` prints `dq-design X.Y.Z`.
2. Run `PYTHONPATH=src python -m dq_design check --strict` again. It must report 0 problems and print no
   "out of date" stub notes. A note that remains names a stub still carrying the old version; fix that file.

## 4. Verify, then propose the commit

1. Re-run the tests (`.venv\Scripts\python -m pytest -n auto -q`).
2. `git diff --stat` should show only the version bump: `src/dq_design/__init__.py`, `CHANGELOG.md` and the stub files, each
   changed by a line or two. Anything else belongs in a separate commit; tell the user.
3. Stage those files, show the user the result, and propose the commit message `Release X.Y.Z`. Say the work is ready
   for a commit, then stop.

## 5. After the user commits

Only when the user asks for each step:

1. Tag the release commit with an annotated tag: `git tag -a vX.Y.Z -m "Release X.Y.Z"` (earlier releases are
   annotated tags named `vX.Y.Z`).
2. Push the branch and the tag: `git push origin main` and `git push origin vX.Y.Z`. A push does not run CI.
3. Run CI on the pushed release commit. The workflow (`.github/workflows/test.yml`) runs only when started by hand, on
   Linux and Windows with Python 3.11 and 3.13:
   - `gh workflow run test.yml --ref main`
   - find the run with `gh run list --workflow test.yml --limit 1`, then wait for it with `gh run watch <run id>
     --exit-status` (about 5 minutes, because of the Windows jobs).
   - All four jobs must pass. If one fails, show the user the failing test (`gh run view <run id> --log-failed`) and
     stop; the tag is already pushed, so a fix is a new commit and the user decides what to do about the tag.
Never set an approval-guard bypass variable (`[approval] bypass_env`, `DQ_DESIGN_ALLOW_APPROVED_EDIT` in this
repository).
