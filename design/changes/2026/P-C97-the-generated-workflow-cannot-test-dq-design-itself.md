# P-C97 The generated CI workflow installs the last release, so it cannot test dq-design itself

Summary: P-C97 Status: done Scope: TC Desc: the workflow of `TC-D92` installs the tagged release of `TR-D22`, so on this repository, which pushes unreleased work to `main` between releases, the CI run checks the new tree with the old tool and fails; add a `--from-source` option to `init --ci github` that installs the checkout.

- *Created:* 2026-12-17
- *Spawned:* TC-D96, TC-I87
- *Outcome:* `init --ci github --from-source` writes the workflow with `pip install .` and no pin, so a push or a pull
  request tests the tool of the commit it checks out; it stops when the root has no `pyproject.toml`; this repository's
  workflow is regenerated with it; `docs/ci-publishing.md` and `CHANGELOG.md` describe it (`TC-D96`, `TC-I87`).

Seen after `P-C88` was pushed: the run of `design-site` on `main` failed. The workflow generated on this repository
pinned `v0.3.9`, the last release, which is 111 commits behind the tree it checks. That release still expects the older
grammar (153 `approved-date-invalid`, 204 `change-question-untagged`, 76 `research-file-missing`, 458 new findings) and
has no `build --site`. `TR-D22` pins the version of the tool that generated the file and refuses a version no tag
names, but it cannot tell that a tag is older than the tree, and for dq-design the tree is always ahead of the last tag.

Agreed with the user, 2026-12-17: other projects keep the pin of `TR-D22`, and dq-design itself needs the CI to use its
own checkout. The proposal is an explicit option, not a special case that detects the project:

- `init --ci github --from-source` writes the same workflow with the install step `pip install .`, so the run tests the
  tool of the commit it checks out, for a push and for a pull request alike.
- That file has no pin, so `CX-D32` reads nothing from it and `TR-D22`'s refusal of an untagged tool does not apply to it.
- This repository's workflow is regenerated with `--from-source` (with `--public`, as before).

## Questions to settle when accepted

None.
