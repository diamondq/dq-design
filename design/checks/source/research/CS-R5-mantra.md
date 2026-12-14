# CS-R5 What dq-design can learn from Mantra

Findings for `XX-Rn`, gathered on 2026-12-07 by reading the Mantra repository (sources at the end). Nothing here is
decided: each idea is only a candidate, and none has become a change. It is filed under `CS` (source traceability)
because the overlap is the check that code and tests cite existing design ids, and the evidence that a cited test
actually verifies anything.

## What Mantra is

Mantra (command `mantra`, "Manuels Anforderungs-Tracing" or "MANaged TRAcing") is a requirements-traceability tool:
requirements define the intent, and traces in source code plus test results define the actual state, so that each
requirement's state can be computed instead of maintained by hand. It is written in Rust, MIT licensed, at 0.9.0
(released 2026-09-01), with 18 releases, about 583 commits, 54 stars, 6 open issues on GitHub, one maintainer (Manuel
Hatzl) and about 22K lines of code. It is aimed at safety-critical work: the goals say traceability is "highly
recommended or even mandated" there, and the non-goals rule out becoming a requirements-management system (no
authentication, no roles) or a test framework.

- **Units.** A *product* (name and a base such as `main`, or an explicit id) owns requirements. Each requirement has an
  id, a title, a description, an optional origin (a URL and access date, often an issue tracker), a free kind, further
  custom properties, `Parents`, and the flags `optional`, `manual_verification`, `draft`, `deprecated`, `exclude` and
  (since 0.9.0) `replaces`. Traces live in code, test runs come from JUnit, coverage from Cobertura, and reviews are a
  separate input.
- **Storage.** Requirements may be JSON5/TOML (`RequirementSchema`) or Markdown with a heading syntax
  (``# `req-1`: Title`` plus a key/value bullet list); traces are Rust macros or comments, or the `AnnotationSchema`;
  reviews and test runs have schemas too. `mantra collect` loads everything into a SQLite file (`mantra.db`), and
  `mantra report` renders HTML or JSON. The truth for the analysis is that database, not the files alone: the command
  "will update the database and remove outdated data".
- **Adopting it would cost** a Rust toolchain and a native C compiler, a SQLite file as a build artefact, and (for the
  usual Rust setup) `cargo-nextest` and `grcov` to produce JUnit and Cobertura input. There is no service and no
  network call that the docs mention. For dq-design that is a database and a build step, which `TR-D13` (one runtime
  dependency) does not allow; reading the ideas is the point, not adopting the tool.

Mantra documents itself in its own requirement format: `docs/requirements/` is a tree of Markdown requirements such as
`requirement.state.verified`, and `mantra.json5` runs the tool on the repository, so the documentation is also the
input it consumes.

## Where it overlaps dq-design

| Concern | Mantra | dq-design |
|---|---|---|
| Unit of record | requirement, scoped to a product and base | decision, question, research and implementation item (`MI-D2`) |
| Ids | free string, unique per product, dot-notation children | subsystem prefix, kind letter and number, never reused (`MI-D2`) |
| Hierarchy | several parents, cycles refused, state propagates up | subsystem tree and the `Spawned:` links of changes; no parent among decisions (`MI-D6`) |
| Status | nine states computed from collected evidence | one hand-written tag with a fixed role (`MI-D3`) |
| Trace from code | `satisfies`, `verifies`, `clarifies`, `links` traces in macros or comments | any id in a comment, read by the language adapters (`CS-D1`, `CS-D2`) |
| Trace from tests | JUnit results plus Cobertura coverage decide verification | Coverage table, test-name regex, existence only (`MI-D5`, `CS-D8`) |
| Manual verification | `manual_verification` flag plus reviews with authors, dates and revisions | absent |
| Approval and immutability | absent (only `deprecated` and `replaces`) | approved date in the tag, guarded against git `HEAD` (`CX-D3`) |
| Dangling references | a trace must name an existing requirement; a deprecated one must not be used (`analyze.validate.*`) | `source-unknown-ref`, `source-superseded-ref`, `dangling-ref` (`CS`) |
| Gaps in ids | not checked | `id-gap` (`MI-D2`) |
| Ignore rules | `.gitignore`, `.ignore`, and per-artifact `.mantraignore-<kind>` | `[source] roots`/`skip_dirs`, `[evidence] ignore_dirs` (`CS-D1`, `CS-D5`) |
| Output | static HTML site, JSON, custom templates (minijinja) | HTML, `STATUS.md` and JSON from one model (`OV-D1`) |
| CI use | `collect` then `report`; no fail-the-build gate documented | `check --strict` fails the run (`TC-D59`) |
| Change detection | content hashes and metadata, an optional VCS link, rename hints | the approval guard compares the tree with `HEAD` (`CX-D3`) |
| Scope | several products and baselines in one database | one design tree per repository (`MI-D1`) |

The difference that matters most: Mantra's state is *derived* from evidence every time it collects; dq-design's status
is *declared* by the person editing the file. Mantra has no decision, no approval and no work item, so the design half
of dq-design has no counterpart. The overlap is the evidence half, and there Mantra goes further than dq-design's
citation checks.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A passing test name is not verification.** Mantra's rule is explicit: a `verifies` trace alone is not enough; a
   test only verifies a requirement when its passing run covers the `satisfies` trace, and the docs name the loss of
   safety when coverage is per binary rather than per test. dq-design's `coverage-tests` check proves that a test with
   the expected name exists, and a done item's Evidence proves that someone said it passed. The mechanism is the
   Coverage table (`MI-D5`) and the test-name rule (`CS-D8`). A candidate change is a new finding kind or setting that
   accepts recorded test results (JUnit) and downgrades "verified" to "cited" when no run is available. This fits
   because the table already relates decisions to tests; it changes what the check may claim, not the model.
2. **Kinded traces instead of one citation.** Mantra separates `satisfies` (this code implements it), `verifies` (this
   test checks it), `clarifies` (this document explains it) and `links` (a plain mention). dq-design reads every id in
   every comment the same way (`CS-D1`, `CS-D2`). A small syntax change in the comment convention (`// example-PC-D5` becomes
   `// verifies example-PC-D5`, say) would let the tool tell a decision that is implemented from one that is only mentioned in
   passing, and would explain why a test name is not a citation (`CS-D8`). It is a candidate for a new decision on the
   comment syntax; the adapters already parse comments, so no new dependency is needed.
3. **A derived coverage state per decision in the overview.** Mantra computes `unknown`, `satisfied`, `verified` and
   `partially-verified` from what was collected. dq-design's overview counts item statuses (`OV-D1`); `done` is a
   claim by the author, and nothing shows which decisions have no implementing item or no test. A derived column or a
   per-subsystem count (decisions with no citation, with a citation but no test, with both) would sit naturally in the
   three renderings. It depends on 1 and 2 for meaning, and would need a new decision to add the column; the model and
   the ratchet do not change.
4. **`optional` on a relation, so "partially verified" is legitimate.** Mantra lets a requirement or a specific
   parent relation be optional, and an optional child does not stop its parent from being verified. In dq-design an
   uncovered decision is simply uncovered; there is no way to record "no test is expected for this one, on purpose".
   The mechanism is the Coverage table (`MI-D5`) or a new status word on the decision (`MI-D3`). A candidate is one
   explicit marker in a Coverage row, with inheritance rules kept simple (no propagation beyond the row), so the
   overview can show a real gap instead of a silent exception.
5. **A review record for manual verification.** Mantra's `manual_verification` flag forces at least one review, and a
   review carries a name, a UTC date, authors, numbered revisions with a summary, and a rationale per requirement.
   dq-design's only human record is the approval date (`CX-D3`), which says the design was accepted, not that anyone
   checked a behaviour that cannot be tested. The mechanism would be the Evidence field of an item (`MI-D4`) or a new
   review block; a candidate is a `manual:` evidence form that names who checked it and when, and a finding when the
   name is missing. It fits because Evidence is already free text the checks read for paths (`CS-D5`).
6. **A published schema for what an importer must write.** Mantra defines a JSON schema per input (requirements,
   annotations, test runs, reviews) and generates `schema-gen/generated`, which is how "external tools may convert
   extracted data". dq-design's schema is its Markdown grammar (`MI-D5`) and its only export is the overview JSON
   (`OV-D1`, `OV-D2`). A documented JSON shape of an implementation item would let an importer from a tracker write
   records that `check` validates, which is the ground of the deferred questions `MI-Q1` and `MI-Q2`. Low fit until
   those are taken up; it would be a new decision, not a model change.

## What does not fit

- **A database as the analysis store.** Mantra's report reads SQLite, which is rebuilt by `collect`. dq-design reads
  Markdown in the working tree and writes a file people diff; a database would be a build artefact that has to be
  produced before `check` can answer, and a new dependency (`TR-D13`).
- **A Rust toolchain and tree-sitter.** Mantra's built-in trace detection needs native C and its own macro crates.
  dq-design's adapters are plain Python (`CS-D2`); adopting the extractor would change the packaging (`TR`) for a
  capability the existing scan already has.
- **Test execution and coverage collection as a required input.** dq-design runs no tests and has no build step; many
  of its adopters check a repository that has no test run available. Accepting results is possible (idea 1); making
  them mandatory is not.
- **The nine-state lifecycle with inheritance.** `optional`, `manual`, `draft`, `deprecated` and `exclude` propagate
  from parents and combine into nine states. dq-design has exactly one role word per kind (`MI-D3`); that simplicity
  is what makes hand-edited tags and the approval guard work. The useful part is 3 and 4, not the vocabulary.
- **Approval or immutability from Mantra.** It has none; `replaces` and `deprecated` are lifecycle hints, not an
  approval. dq-design's date tag and guard (`CX-D3`) are stronger and should stay.
- **Dot-notation hierarchies and `Replaces`.** dq-design's ids are flat and its supersession is a tag; an explicit
  `Replaces` field would duplicate `*(superseded by XX-Dn)*`, and a citation of a superseded decision is already
  refused (`source-superseded-ref`).
- **Several products and baselines in one database.** dq-design is one tree per repository (`MI-D1`); a multi-product
  mode would change the config and the overview for no current need.

## Not verified

- Whether 0.9.0 implements the requirements for `validate`, `query`, `extract` and `collect --dry-run`. The subcommand
  enum in `mantra/src/cmd/mod.rs` has only `report`, `collect`, `prune` and `clear`; the rest are written requirements
  in `docs/requirements/usage/cli.md`, not observed commands.
- Whether traces in doc- and line-comments are detected. The 0.8.0 notes say comment traces were not supported, the
  Rust extraction requirements specify them in detail, and the README still says detection is macro-based. The v0.9.0
  notes mention Markdown requirements, not comment traces; no reading settled it.
- Whether duplicate ids, dangling traces or cycles are rejected at `collect` or only discovered later. The validation
  requirements say invalid data is stored separately, but the enforced behaviour was not read in the database code.
- The default report's pages and the JSON report shape; the templates were not opened, so "coverage report for CI" is
  the brief's summary and the documented JSON output, not a verified page.
- Project health beyond the repository page: the issue titles, the last commit date and whether the 6 open issues are
  active were not read. "Last activity" is the 0.9.0 release date (2026-09-01).
- The RustWeek 2025 talk and the Infineon community blog appeared in search results and were not read; the repository
  was identified from them and read directly.
- `docs/usage/collect/README.md` and `docs/usage/report.md` are near-empty stubs, so usage detail comes from the
  README and the requirement docs rather than the usage guide.

## Sources

- https://github.com/mhatzl/mantra (README, `LICENSE`, repository metadata, `docs/` tree; read 2026-12-07)
- https://github.com/mhatzl/mantra/releases (v0.9.0, v0.8.0 notes; read 2026-12-07)
- https://lib.rs/crates/mantra (version list, dependency list; read 2026-12-07)
- `docs/overview.md`, `docs/usage/README.md`, `docs/usage/configuration.md`
- `docs/requirements/`: `README.md`, `requirement.md`, `annotation.md`, `changes.md`, `analyze.md`, `collect.md`,
  `report.md`, `goals.md`, `non-goals.md`
- `docs/requirements/extraction/`: `README.md`, `extract.md`, `lang.md`, `languages/rust.md`
- `docs/requirements/usage/`: `README.md`, `cli.md`
- `mantra/src/cmd/mod.rs`
