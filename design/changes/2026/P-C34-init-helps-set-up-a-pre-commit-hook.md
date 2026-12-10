# P-C34 `init` helps set up a pre-commit hook

Summary: P-C34 Status: done Scope: project Desc: Let `dq-design init` set up the pre-commit hook that most projects write by hand today, and settle the deferred pre-commit framework route (`TR-D7`) on the way.

- *Created:* 2026-12-09
- *Outcome:* `init --hooks` writes a plain git pre-commit hook that runs `check --strict` when design files are staged (`TC-D29`), `check` and `build` print a baseline-growth notice compared with git `HEAD` (`CR-D5`), and the pre-commit framework route is dropped with its hook definition (`TR-D19`).
- *Spawned:* `TR-D7`, `TC-D3`, `TC-D29`, `TC-I24`, `CR-D5`, `CR-I3`, `TR-D19`, `TR-I10`

Raised by the user on 2026-12-09. Most projects that use dq-design install a pre-commit hook, but `init` writes only `dq-design.toml`, a docs tree, one example change and the skill stubs (`TC-D3`). It never touches `.git/hooks`, `core.hooksPath` or `.pre-commit-config.yaml`. The only help is `.pre-commit-hooks.yaml` in this repository, which the README calls untried, and `TR-D7` defers the whole pre-commit route.

The research already points here: `CX-R5` idea 6 (ship the hook and "a `pre-commit` snippet from `init`") and `MI-R20` idea 3 ("install the gate; do not describe it").

Healthly's `.githooks/pre-commit` is the working example. It is a plain git hook, enabled once per clone with `git config core.hooksPath .githooks`, and it:

- runs only when the commit stages `design/*.md`, the baseline, the requirements file or `dq-design.toml`;
- prefers the project's `.venv` over the global `python`, and stops with the install command when `dq_design` is missing;
- runs `python -m dq_design --strict` and blocks the commit on a new finding;
- afterwards prints every line the commit adds to the baseline (the baseline-growth notice, a warning that never blocks), by diffing the staged baseline file.

Two routes are possible and are not exclusive: a plain git hook that `init` writes (a template like healthly's), and an entry in `.pre-commit-config.yaml` for the pre-commit framework. The framework builds its own environment, so it would not use an editable install; that is why `TR-D7` was deferred.

## Questions to settle when accepted

1. *(settled by `TC-D29`)* Which route does `init` set up: a plain git hook template, a `.pre-commit-config.yaml` entry, or both (and which is the default)?
2. *(settled by `TC-D29`)* Is the hook opt-in (`init --hooks`) or written by default? Does `init` ever change `core.hooksPath` itself, or only print the `git config` command?
3. *(settled by `TC-D29`)* How does `init` treat an existing hook or `.pre-commit-config.yaml`: keep it as it does other files, or add to it?
4. *(settled by `TC-D29`)* Does the hook run `check --strict` (read-only, `TC-D2`) or `build --strict` (also rewrites the overview pages)?
5. *(settled by `CR-D5`)* Where does the baseline-growth notice live: a new `check` feature that compares the baseline with git `HEAD` (as the approval guard does), or only in the generated hook script?
6. *(settled by `TR-D19`)* Does `TR-D7` stay deferred for the framework route until it has been tried with `pre-commit try-repo` on a throwaway healthly branch, or is that trial part of this change?
7. *(settled by `TC-D29`)* Which files make the hook run (the docs folder, the baseline, `dq-design.toml`), and does it read them from the project's settings instead of hard-coding `design/`?
