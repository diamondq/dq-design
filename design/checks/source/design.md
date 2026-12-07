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

## Questions

- **CS-Q1** *(settled by CS-D7)* Python treats every `def` as a test, which is wrong for ordinary code. Should the Python adapter
  use a naming rule (`test_*`), the framework's marker, or a `[source]` option?
