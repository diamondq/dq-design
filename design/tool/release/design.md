# Packaging and release

*Depends on:* `TC`.
*Used by:* nothing.

The package, its licence, its releases, its CI, and how projects (healthly first) take up a release.

## Decisions

- **TR-D1** *(superseded; by TR-D13)* **Standard library only.** Archived: see archive.md.
- **TR-D2** *(approved; settles TR-Q1)* **Python 3.11 floor.** Python 3.11 is the floor (`requires-python >= 3.11` in `pyproject.toml`), because it has
  `tomllib`. Supporting an older Python would make `tomli` a second dependency, or move the configuration to JSON.
- **TR-D3** *(approved)* **Apache License 2.0.** Apache License 2.0, owner DiamondQ Consulting Inc. (abbreviated dq); every source
  file carries the Apache header.
- **TR-D4** *(approved; settles TR-Q2)* **Releases as tagged git dependencies.** Releases are distributed as tagged git dependencies
  (`dq-design @ git+https://github.com/diamondq/dq-design.git@vX.Y.Z`); a package index (PyPI) only if someone outside
  asks.
- **TR-D5** *(approved)* **Semantic versions and changelog.** Semantic versions. A new check is a minor version, and its `CHANGELOG.md` entry
  says when it is on by default. Every release lists in `CHANGELOG.md` each finding kind that was added, removed or renamed and each message whose subjects
  changed, since those change what a project's baseline holds.
- **TR-D6** *(approved)* **CI on Linux and Windows.** CI runs the tests on Linux and Windows with Python 3.11 and 3.13. There is no CI
  job against a pinned healthly: dq-design has no requirement against healthly, and healthly checks a new release
  itself when it bumps its pin.
- **TR-D7** *(superseded; by TR-D19)* **Pre-commit framework supported.** Archived: see archive.md.
- **TR-D8** *(approved)* **healthly takes a pinned release.** healthly takes a release by a pinned requirement (`docs/requirements.txt` there,
  installed with `python -m pip install -r docs/requirements.txt`); a zipapp was considered and rejected. Development
  against healthly uses an editable install, and healthly is pinned to a tag only at checkpoints.
- **TR-D9** *(approved)* **LF line endings.** LF line endings in every text file (`.gitattributes`).
- **TR-D10** *(approved)* **Extraction changed no behaviour.** The extraction from healthly changed no behaviour, and the generalisation changed
  behaviour one step at a time, each step checked by a golden run: the old and new tool on the same healthly commit (and
  on a deliberately broken copy), outputs compared after normalising dates. The snapshot tools stay outside any
  repository (`C:\DQGitHub\dq-design-work`) because they are tied to healthly.
- **TR-D11** *(approved)* **History stays in healthly.** The history of the three original files stays in healthly (healthly commit
  `cb3601e18cc3cf6964fc87afe71034f74b8b4d5e`); it is not carried into this repository.
- **TR-D12** *(approved)* **dq-design tracks its own design.** dq-design tracks its own design with itself, in `design/`, run from the source
  tree (`python -m dq_design check --strict`), not from a release, so the docs and the code move together. The user
  documentation in `docs/` is the manual the manual checks read.
- **TR-D13** *(approved; modified by TR-D23)* **One runtime dependency.** Replaces `TR-D1`. The package has one runtime dependency, `markdown-it-py`
  (`>=3,<5` in `pyproject.toml`), which renders the HTML copies of the docs (`OV-D11`); a project that pins dq-design
  gets it from pip with the pin. Everything else stays standard library, and another dependency needs a decision. Test
  helpers (pytest, pytest-xdist) are an optional extra. It was chosen over Python-Markdown, mistune and cmarkgfm by
  rendering the 145 docs files of healthly and dq-design with each: it was the only one to render the lists nested by two
  spaces, every table and `<placeholder>` text correctly with no extra code, at about 4 ms a file. cmarkgfm was about 15
  times faster but is compiled code and drops or hides the placeholders.
- **TR-D14** *(approved; settles TR-Q3)* **No NOTICE file.** No `NOTICE` file. The Apache header in each source file (`TR-D3`)
  and `LICENSE` carry the attribution. The runtime dependencies (`TR-D13`: markdown-it-py and the mdurl it pulls in)
  are MIT, ship no `NOTICE`, and are installed by pip from their own wheels with their own licence files rather than
  copied into this repository, so they need no entry. Revisit if third-party code is ever vendored into the repository
  or bundled into a single distributed file.
- **TR-D15** *(approved; settles TR-Q4)* **Relicensing conflicts with nothing.** Licensing the files extracted from healthly as Apache 2.0 (`TR-D3`)
  conflicts with nothing: healthly is itself under the Apache License 2.0 and has no `NOTICE` file to carry over.
- **TR-D16** *(approved; settles TR-Q5)* **Golden-run tools dropped.** The golden-run tools of `TR-D10` (`C:\DQGitHub\dq-design-work`:
  snapshot.py, compare.py, make_broken.py, the broken copy of healthly and the snapshots) are deleted now that Phase B
  is over, and the golden run is no longer a step of a change. A change that should not alter healthly's output relies
  on the tests, and healthly checks each release itself when it bumps its pin (`TR-D6`). The results of the Phase A and
  Phase B runs stay recorded in `design/history/TODO.md`.
- **TR-D17** *(approved)* **Source tree layout.** Source tree layout: `src/dq_design/` is split into modules and subpackages matching
  the four design layers—`config.py`, `grammar.py`, `git.py`, `cli.py`, `model/` (`docs.py`, `impl.py`, `build.py`),
  `checks/` (`cross.py`, `source.py`, `approval.py`, `baseline.py`), `output/` (`html.py`, `markdown.py`, `json.py`,
  `copies.py`), and `languages/`. Compiled regexes and status lookup tables live in a `Grammar` object built from
  `Config` rather than module-level mutable globals, and `pyproject.toml` points `dq-design` at `dq_design.cli:main`.
- **TR-D18** *(approved)* **Version rule while 0.x.** Refines the version rule of `TR-D5` while the package is `0.x`: `0.x` is the major
  number and `0.x.y` is the minor number, so a new check increments the third number (`0.3.0` → `0.3.1`), and `1.0.0`
  begins ordinary semantic versioning.
- **TR-D19** *(approved; supersedes TR-D7)* **Pre-commit not supported.** The pre-commit framework is not supported for now. The
  hook definition `.pre-commit-hooks.yaml` is removed from the repository, with the README line that points to it and
  the test that reads it. Projects run the check from a plain git hook that `init --hooks` writes (`TC-D29`). The
  framework route can come back with a new decision, tried first with `pre-commit try-repo`, if it is ever wanted.
- **TR-D20** *(approved; modified by TR-D23)* **Apprise as an optional extra.** Extends `TR-D13` (`P-C51`): Apprise is an optional extra, `dq-design[notify]`,
  imported only by `notify`. It was about 26 MB installed with its dependencies (Apprise 2.4.0, on Windows), so it is
  not a runtime dependency.
- **TR-D21** *(approved)* **LF test checks tracked files.** Refines `TR-D9` (`P-C60`): the test of the LF rule checks only the files git
  tracks (`git ls-files`), not every file under the repository folder. A git-ignored file such as the machine-local
  `dq-design.local.toml` (`MC-D8`) is outside the rule, so a local CRLF copy does not fail the test suite or print the
  file's contents (which may hold notification URLs) in the assertion diff.
- **TR-D22** *(approved; modified by TC-D96)* **Generated workflow pin.** The generated workflow of `TC-D92` installs the tool as the tagged git dependency of `TR-D4`
  and `TR-D8`, `dq-design @ git+https://github.com/diamondq/dq-design.git@vX.Y.Z`, with `X.Y.Z` the version of the
  tool that generated the file (`P-C88`). PyPI is not used: nothing is published there, and a daily release needs no
  index step. When the tool runs from a build that is not a tagged release (a source tree with a version no tag
  names, or a dirty `.dev` version), `init --ci` stops and says so, rather than write a pin that does not exist.
  `CHANGELOG.md` names the new command (`TR-D5`).
- **TR-D23** *(approved; modifies TR-D13, TR-D20)* **Apprise is required.** Apprise is a required runtime dependency (`P-C109`): `apprise`
  (`>=1.9,<3`) is in `dependencies` in `pyproject.toml` beside `markdown-it-py`, so `notify` works after a plain
  install, and a project that pins dq-design gets it with the pin. The extra `dq-design[notify]` stays as an empty alias,
  so an existing `pip install dq-design[notify]` keeps working. Apprise is still imported only by `notify`, and only
  when a message is sent, so no other command pays for the import. The size is accepted: about 26 MB installed with its
  dependencies (Apprise 2.4.0, on Windows), in every install, the generated workflow's included (`TC-D92`), whether or
  not a project has `[notify]` URLs. `TR-D13`'s "one runtime dependency" becomes two, and `TR-D14` is unchanged in kind
  (Apprise is BSD-2-Clause, installed by pip from its own wheel, so it needs no entry). The message of `notify` for a
  missing Apprise stays for a broken install.

## Questions

- **TR-Q1** *(done; by TR-D2)* **Python floor.** Is Python 3.11 the right floor, or must an older Python be supported?
- **TR-Q2** *(done; by TR-D4)* **Distribution channel.** Tagged git dependency, or an internal or public package index?
- **TR-Q3** *(done; by TR-D14)* **A NOTICE file.** A `NOTICE` file: wanted? It is not required by the licence.
- **TR-Q4** *(done; by TR-D15)* **healthly licence conflict.** Does healthly's own licence (if any) conflict with relicensing the extracted files as Apache 2.0?
- **TR-Q5** *(done; by TR-D16)* **Drop the snapshot tools.** Phase B is over: drop the snapshot tools in `C:\DQGitHub\dq-design-work` now?
