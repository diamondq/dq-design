# Source traceability

*Depends on:* `MI`, `MC`.
*Used by:* `CR`, `TC`.

Code and tests point back at the design: the source scan, the language adapters (`src/dq_design/languages/`), the
test-name rule, and the checks on the files an implementation item names.

## Decisions

- **CS-D1** *(approved 2026-12-06)* Only the folders in `[source] roots` are scanned, skipping the folder names in
  `[source] skip_dirs`. An id whose prefix is not a subsystem of the project is ignored, so another project's ids and
  examples in comments are not findings.
- **CS-D2** *(approved 2026-12-06)* Each language is an adapter module in the `languages` package: its file
  extensions, how a function is found, its comment syntax, what marks a test and a skipped test, and how a skip is
  spelled in a message. `[source] languages` picks the adapters. Rust, Python, WIT and Java exist; Java was added to
  prove the abstraction.
- **CS-D3** *(superseded by CS-D7)* What counts as a test is the language's own rule: a Rust `fn` under a test
  attribute, a Java method under `@Test`, a Python `def`. A skipped test must give a reason.
- **CS-D4** *(superseded by CS-D8)* The test-name convention is one regex for the whole project (`[source] test_name`)
  with the named groups `prefix` and `number`; empty means the snake-case rule built from `[ids]` (`pc_d5_...`). It is
  not set per adapter unless a project turns out to mix conventions.
- **CS-D5** *(approved 2026-12-06)* A backticked token in an item's Evidence or Deliverables is a file path when it has
  one of the `[evidence] extensions`; paths under `[evidence] ignore_dirs` are not checked. The operating-system path
  heuristics (`/proc`, ...) stay fixed.
- **CS-D6** *(approved 2026-12-06)* Every adapter runs through the same set of end-to-end scenarios
  (`LanguageMatrixTests`), including the false-positive cases; a test fails when an adapter is added without being
  added to the matrix.
- **CS-D7** *(approved 2026-12-06; settles CS-Q1)* Replaces `CS-D3`, which counted every Python `def` as a test. What
  counts as a test is the language's own rule: a Rust `fn` under a test attribute, a Java method under `@Test`, a
  Python `def` whose name matches one of the glob patterns in `[source] python_tests` (default `["test_*"]`, the
  pattern style of pytest's `python_functions`). A skipped test must give a reason.
- **CS-D8** *(approved 2026-12-06)* Replaces `CS-D4`, whose default rule missed a test named `test_pc_d5_...`, the
  only form a Python test can take under `CS-D7`. The test-name convention is one regex for the whole project
  (`[source] test_name`) with the named groups `prefix` and `number`; empty means the snake-case rule built from
  `[ids]`, which allows an optional `test_` before the id (`pc_d5_...` or `test_pc_d5_...`). Under that default, a
  Coverage cell's `pc_d5_*` also finds a test named `test_pc_d5_...`. It is not set per adapter unless a project turns
  out to mix conventions.
- **CS-D9** *(approved 2026-12-08; settles CS-Q2)* Extends `CS-D5`: `source.repo_files()` distinguishes "git returned 0
  files" from "git failed (`None`)" and never treats a failed `git ls-files` as an empty repository. When `git ls-files`
  fails (after config-isolated retry per `TC-D14`), fall back to walking the repository filesystem (`os.walk`, skipping
  `.git` and `[source] skip_dirs`) so non-git checkouts and restricted environments still verify Evidence and
  Deliverables paths without false-positive `*-missing-path` findings (`P-C26`).

- **CS-D10** *(approved 2026-12-10; settles P-C14 question 4)* Extends `CS-D1`: the source scan reads the form
  `<project>-<id>` (`MI-D20`) in comments and test names and checks it as `CX-D20` says, and an id whose prefix is no
  subsystem of the project and that is not part of that form is reported as `id-unknown-prefix`. This replaces the last
  sentence of `CS-D1` (which ignored such an id); its folders and skipped names stay.

## Questions

- **CS-Q1** *(settled by CS-D7)* Python treats every `def` as a test, which is wrong for ordinary code. Should the Python adapter
  use a naming rule (`test_*`), the framework's marker, or a `[source]` option?
- **CS-Q2** *(settled by CS-D9)* When `git ls-files` fails in `source.repo_files()`, should `dq-design` fall back to `os.walk` (so
  non-git checkouts and restricted environments still verify paths) or emit a problem? (`P-C26`).

## Research

- **CS-R1** *(done: research/CS-R1-tessl.md)* Tessl is a commercial agent-context platform whose spec-driven methodology links
  each requirement to the test that proves it. Find out what dq-design could learn from it: a test link beside the
  statement it verifies, a freshness check on a manual coverage claim, and severity and scope as separate switches.
- **CS-R2** *(done: research/CS-R2-strictdoc.md)* StrictDoc keeps requirements as text in git and traces them to scoped source
  markers, with hard link checks and statistics whose counts link to the nodes behind them. Find out what dq-design
  could learn from it: backlinks on every rendered id, counts that are links, and Evidence anchored to a symbol.
- **CS-R3** *(done: research/CS-R3-doorstop.md)* Doorstop keeps each requirement as a YAML file and fingerprint-stamps links,
  so a changed parent makes its children suspect. Find out what dq-design could learn from it: suspect citations, a
  check extension point for a project, and per-project templates and assets.
- **CS-R4** *(done: research/CS-R4-openfasttrace.md)* OpenFastTrace is a Java CLI and build plugin that traces requirement ids
  in documents to coverage tags in code and reports broken, missing and outdated links. Find out what dq-design could
  learn from it: a declared need per decision, manual coverage in the same trace, and a revision that makes citations
  outdated.
- **CS-R5** *(done: research/CS-R5-mantra.md)* Mantra is a Rust CLI that traces requirement ids through source macros and
  comments and combines JUnit and Cobertura results, so a requirement's state is derived. Find out what dq-design could
  learn from it: recorded test results as verification, kinded traces, and a derived coverage state.
- **CS-R6** *(done: research/CS-R6-sphinx-needs.md)* Sphinx-Needs adds typed requirement, decision and test objects with
  unique ids to Sphinx docs, with companion code links and traceability matrices. Find out what dq-design could learn
  from it: JUnit report ingestion, rendered code links, and declared link kinds.
- **CS-R7** *(done: research/CS-R7-reqview.md)* ReqView is a commercial requirements tool that keeps JSON documents in git
  with typed traceability links and suspect flags. Find out what dq-design could learn from it: suspect citations, an
  impact view, and a state of its own for an unresolved cross-project citation.
- **CS-R8** *(done: research/CS-R8-ketryx.md)* Ketryx is a commercial overlay on Jira and GitHub or GitLab with live requirements, risk and test
  traceability, release gates and approvals. Find out what dq-design could learn from it: gates that block a release, and
  how an approval is recorded and enforced (`P-C20`).
- **CS-R9** *(done: research/CS-R9-swimm.md)* Swimm is a commercial documentation tool that links text to code snippets and flags when a snippet
  changes. Find out what dq-design could learn from it: how a link to code is kept fresh, the mirror image of code citing
  design ids (`P-C20`).
- **CS-R10** *(done: research/CS-R10-codescene.md)* CodeScene is a commercial code-health tool with deterministic gates and an MCP server that gives
  agents a quality target. Find out what dq-design could learn from it: gates as a ratchet, and a machine-readable target
  for an agent (`P-C20`).
