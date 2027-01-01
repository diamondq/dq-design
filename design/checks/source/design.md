# Source traceability

*Depends on:* `MI`, `MC`.
*Used by:* `CR`, `TC`.

Code and tests point back at the design: the source scan, the language adapters (`src/dq_design/languages/`), the
test-name rule, and the checks on the files an implementation item names.

## Decisions

- **CS-D1** *(approved)* **Scan roots and skipped folders.** Only the folders in `[source] roots` are scanned, skipping the folder names in
  `[source] skip_dirs`. An id whose prefix is not a subsystem of the project is ignored, so another project's ids and
  examples in comments are not findings.
- **CS-D2** *(approved)* **One adapter module per language.** Each language is an adapter module in the `languages` package: its file
  extensions, how a function is found, its comment syntax, what marks a test and a skipped test, and how a skip is
  spelled in a message. `[source] languages` picks the adapters. Rust, Python, WIT and Java exist; Java was added to
  prove the abstraction.
- **CS-D3** *(superseded; by CS-D7)* **What counts as a test.** Archived: see archive.md.
- **CS-D4** *(superseded; by CS-D8)* **Test-name convention.** Archived: see archive.md.
- **CS-D5** *(approved; revised 2026-12-31)* **Evidence paths by extension.** A backticked token in an implementation item's Evidence or Deliverables is a file path when it has
  one of the `[evidence] extensions`; paths under `[evidence] ignore_dirs` are not checked. The operating-system path
  heuristics (`/proc`, ...) stay fixed.
- **CS-D6** *(approved)* **Language matrix scenarios.** Every adapter runs through the same set of end-to-end scenarios
  (`LanguageMatrixTests`), including the false-positive cases; a test fails when an adapter is added without being
  added to the matrix.
- **CS-D7** *(approved; settles CS-Q1; modified by CS-D11)* **Python tests by name glob.** Replaces `CS-D3`, which counted every Python `def` as a test. What
  counts as a test is the language's own rule: a Rust `fn` under a test attribute, a Java method under `@Test`, a
  Python `def` whose name matches one of the glob patterns in `[source] python_tests` (default `["test_*"]`, the
  pattern style of pytest's `python_functions`). A skipped test must give a reason.
- **CS-D8** *(approved)* **Test-name rule accepts test_ prefix.** Replaces `CS-D4`, whose default rule missed a test named `test_pc_d5_...`, the
  only form a Python test can take under `CS-D7`. The test-name convention is one regex for the whole project
  (`[source] test_name`) with the named groups `prefix` and `number`; empty means the snake-case rule built from
  `[ids]`, which allows an optional `test_` before the id (`pc_d5_...` or `test_pc_d5_...`). Under that default, a
  Coverage cell's `pc_d5_*` also finds a test named `test_pc_d5_...`. It is not set per adapter unless a project turns
  out to mix conventions.
- **CS-D9** *(approved; settles CS-Q2)* **Failed git ls-files is not empty.** Extends `CS-D5`: `source.repo_files()` distinguishes "git returned 0
  files" from "git failed (`None`)" and never treats a failed `git ls-files` as an empty repository. When `git ls-files`
  fails (after config-isolated retry per `TC-D14`), fall back to walking the repository filesystem (`os.walk`, skipping
  `.git` and `[source] skip_dirs`) so non-git checkouts and restricted environments still verify Evidence and
  Deliverables paths without false-positive `*-missing-path` findings (`P-C26`).

- **CS-D10** *(approved; settles P-C14 question 4)* **Project-prefixed ids in source.** Extends `CS-D1`: the source scan reads the form
  `<project>-<id>` (`MI-D20`) in comments and test names and checks it as `CX-D20` says, and an id whose prefix is no
  subsystem of the project and that is not part of that form is reported as `id-unknown-prefix`. This replaces the last
  sentence of `CS-D1` (which ignored such an id); its folders and skipped names stay.
- **CS-D11** *(approved; modifies CS-D7)* **Annotations may span lines.**
  The Java adapter reads the annotations of a method as one block, not line by line, and so does the Rust adapter for
  the attributes of a `fn` (`P-C133`):
  1. The block is the lines above the method up to a blank line, the end of the previous statement or member, or a
     comment, joined into one text with the contents of string literals blanked, so that a `"@Test"` inside a value
     is not an annotation.
  2. `CS-D7` applies to that text: a method under a test annotation is a test, and a bare `@Disabled` or `#[ignore]`
     in the block is a skipped test without a reason, wherever it sits in the block.

## Questions

- **CS-Q1** *(done; by CS-D7)* **Which Python defs are tests.** Python treats every `def` as a test, which is wrong for ordinary code. Should the Python adapter
  use a naming rule (`test_*`), the framework's marker, or a `[source]` option?
- **CS-Q2** *(done; by CS-D9)* **Fallback when git ls-files fails.** When `git ls-files` fails in `source.repo_files()`, should `dq-design` fall back to `os.walk` (so
  non-git checkouts and restricted environments still verify paths) or emit a problem? (`P-C26`).

## Research

- **CS-R1** *(done; findings research/CS-R1-tessl.md)* **Tessl.** Tessl is a commercial agent-context platform whose spec-driven methodology links
  each requirement to the test that proves it. Find out what dq-design could learn from it: a test link beside the
  statement it verifies, a freshness check on a manual coverage claim, and severity and scope as separate switches.
- **CS-R2** *(done; findings research/CS-R2-strictdoc.md)* **StrictDoc.** StrictDoc keeps requirements as text in git and traces them to scoped source
  markers, with hard link checks and statistics whose counts link to the nodes behind them. Find out what dq-design
  could learn from it: backlinks on every rendered id, counts that are links, and Evidence anchored to a symbol.
- **CS-R3** *(done; findings research/CS-R3-doorstop.md)* **Doorstop.** Doorstop keeps each requirement as a YAML file and fingerprint-stamps links,
  so a changed parent makes its children suspect. Find out what dq-design could learn from it: suspect citations, a
  check extension point for a project, and per-project templates and assets.
- **CS-R4** *(done; findings research/CS-R4-openfasttrace.md)* **OpenFastTrace.** OpenFastTrace is a Java CLI and build plugin that traces requirement ids
  in documents to coverage tags in code and reports broken, missing and outdated links. Find out what dq-design could
  learn from it: a declared need per decision, manual coverage in the same trace, and a revision that makes citations
  outdated.
- **CS-R5** *(done; findings research/CS-R5-mantra.md)* **Mantra.** Mantra is a Rust CLI that traces requirement ids through source macros and
  comments and combines JUnit and Cobertura results, so a requirement's state is derived. Find out what dq-design could
  learn from it: recorded test results as verification, kinded traces, and a derived coverage state.
- **CS-R6** *(done; findings research/CS-R6-sphinx-needs.md)* **Sphinx-Needs.** Sphinx-Needs adds typed requirement, decision and test objects with
  unique ids to Sphinx docs, with companion code links and traceability matrices. Find out what dq-design could learn
  from it: JUnit report ingestion, rendered code links, and declared link kinds.
- **CS-R7** *(done; findings research/CS-R7-reqview.md)* **ReqView.** ReqView is a commercial requirements tool that keeps JSON documents in git
  with typed traceability links and suspect flags. Find out what dq-design could learn from it: suspect citations, an
  impact view, and a state of its own for an unresolved cross-project citation.
- **CS-R8** *(done; findings research/CS-R8-ketryx.md)* **Ketryx.** Ketryx is a commercial overlay on Jira and GitHub or GitLab with live requirements, risk and test
  traceability, release gates and approvals. Find out what dq-design could learn from it: gates that block a release, and
  how an approval is recorded and enforced (`P-C20`).
- **CS-R9** *(done; findings research/CS-R9-swimm.md)* **Swimm.** Swimm is a commercial documentation tool that links text to code snippets and flags when a snippet
  changes. Find out what dq-design could learn from it: how a link to code is kept fresh, the mirror image of code citing
  design ids (`P-C20`).
- **CS-R10** *(done; findings research/CS-R10-codescene.md)* **CodeScene.** CodeScene is a commercial code-health tool with deterministic gates and an MCP server that gives
  agents a quality target. Find out what dq-design could learn from it: gates as a ratchet, and a machine-readable target
  for an agent (`P-C20`).
- **CS-R11** *(done; findings research/CS-R11-jama-connect.md)* **Jama Connect.** Jama Connect is a quote-only requirements product with live traceability across requirements,
  risks and tests. Find out what dq-design could learn from it: its trace model and what a coverage view shows
  (`P-C20`).
- **CS-R12** *(done; findings research/CS-R12-polarion.md)* **Siemens Polarion ALM.** Siemens Polarion ALM is a quote-only ALM with requirements and test traceability, on-premises or
  SaaS. Find out what dq-design could learn from it: its trace links and baselines (`P-C20`).
- **CS-R13** *(done; findings research/CS-R13-codebeamer.md)* **PTC Codebeamer.** PTC Codebeamer is a quote-only ALM with requirements, risk, test and variant traceability. Find
  out what dq-design could learn from it: its trace model and how a variant is handled (`P-C20`).
- **CS-R14** *(todo)* **IBM DOORS Next and ELM.** IBM DOORS Next and ELM is a quote-only classic requirements tool with traceability, on-premises or
  SaaS. Find out what dq-design could learn from it: its link types and how a change in a requirement marks its links
  suspect (`P-C20`).
- **CS-R15** *(todo)* **Perforce Helix RM.** Perforce Helix RM is a quote-only requirements tool with requirements-to-test traceability. Find
  out what dq-design could learn from it: its trace links to tests (`P-C20`).
- **CS-R16** *(todo)* **Visure Requirements.** Visure Requirements is a quote-only requirements tool for ISO 29148 with end-to-end traceability.
  Find out what dq-design could learn from it: its trace views and what it reports as untraced (`P-C20`).
- **CS-R17** *(todo)* **Modern Requirements4DevOps.** Modern Requirements4DevOps is a per-user requirements and traceability product inside Azure
  DevOps. Find out what dq-design could learn from it: how it adds traceability over work items (`P-C20`).
- **CS-R18** *(todo)* **SpiraTeam.** SpiraTeam is a quote-only Inflectra product with requirements and test traceability. Find out what
  dq-design could learn from it: its trace links and coverage reports (`P-C20`).
- **CS-R19** *(todo)* **Greenlight Guru.** Greenlight Guru is a quote-only quality management system for regulated products with traceability
  and document control. Find out what dq-design could learn from it: how it ties a design control to its evidence
  (`P-C20`).
- **CS-R20** *(todo)* **Veeva Vault.** Veeva Vault is a quote-only quality and document control system with regulated traceability. Find
  out what dq-design could learn from it: how its document control and traceability record who approved what (`P-C20`).
- **CS-R21** *(todo)* **Cameo and MagicDraw.** Cameo and MagicDraw is Dassault's quote-only SysML modelling tools with requirements traceability.
  Find out what dq-design could learn from it: its requirement-to-element traces and its validation rules (`P-C20`).
- **CS-R22** *(done; findings research/CS-R22-reqtify.md)* **Reqtify.** Reqtify is a quote-only tool for requirement-to-code-to-test traceability. Find out what dq-design
  could learn from it: how it finds the link from a requirement to code and to a test (`P-C20`).
- **CS-R23** *(done; findings research/CS-R23-pure-variants.md)* **Pure Variants.** Pure Variants is a quote-only variant management tool with requirement-to-code-to-test
  traceability. Find out what dq-design could learn from it: how variants change what a trace covers (`P-C20`).
- **CS-R24** *(todo)* **LDRA.** LDRA is a quote-only tool for DO-178 and IEC 62304 traceability from code and tests. Find out what
  dq-design could learn from it: how it proves that code and tests trace to a requirement (`P-C20`).
- **CS-R25** *(todo)* **VectorCAST.** VectorCAST is a quote-only tool for DO-178 and IEC 62304 traceability from code and tests. Find
  out what dq-design could learn from it: how it traces tests to requirements and reports coverage (`P-C20`).
- **CS-R26** *(todo)* **Parasoft.** Parasoft is a quote-only tool for DO-178 and IEC 62304 traceability from code and tests. Find out
  what dq-design could learn from it: how it traces code and tests to requirements (`P-C20`).
- **CS-R27** *(todo)* **TestRail.** TestRail is a per-user test management tool with test-to-requirement traceability only. Find out
  what dq-design could learn from it: its requirement-to-test coverage report (`P-C20`).
- **CS-R28** *(todo)* **Xray.** Xray is a per-user test management tool inside Jira with test-to-requirement traceability only.
  Find out what dq-design could learn from it: its coverage of a requirement by tests (`P-C20`).
- **CS-R29** *(todo)* **qTest.** qTest is a per-user test management tool with test-to-requirement traceability only. Find out what
  dq-design could learn from it: its requirement-to-test coverage report (`P-C20`).
