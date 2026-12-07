# XX-Rn: what dq-design can learn from Sphinx-Needs

Findings for `XX-Rn`, gathered on 2026-12-07 from the Sphinx-Needs documentation, its repository and PyPI page, and
the documentation of its companion `sphinx-codelinks` (sources at the end). The item is filed under `CS` (source
traceability), because the tool's distinctive contribution is linking documentation objects to lines of code and tests,
which is the mechanism `CS-D8` governs; its typed objects and reports touch `MI` and `OV` but are less far along there.
Nothing here is decided: each idea is only a candidate, and none has become a change.

## What Sphinx-Needs is

Sphinx-Needs is a Sphinx extension for "X-as-Code engineering": it adds *need* objects — requirements, specifications,
implementations, test cases and any type a project declares — to reStructuredText or MyST Markdown documentation, with
ids, links, filters and generated reports. It is written in Python (>=3.11, <4), MIT licensed, and developed by
useblocks; the repository is a uv workspace holding the extension plus `sphinx-codelinks`, `sphinx-test-reports`,
`sphinx-mounts` and smaller packages. Version 9.4.0 was released on 2026-12-07, after 9.0.0 on 2026-10-14, so it is in
active, frequent release (332 stars, 115 forks, 428 open issues).

- **Items.** A *need* has a type, which is a directive: `req`, `spec`, `impl`, `test` and `need` by default, and any type
  a project adds, each also written `.. need:<type>::` or as a MyST fence. A need has a title, content, an id, one
  status, tags, and links to other needs.
- **Fields.** Beside the core fields, `needs_fields` declares custom fields with a JSON-schema type (string, boolean,
  integer, number, or arrays of those), a default, and constraints (`enum`, `minimum`, `pattern`, ...). A need type may
  declare a field anew for its own needs, narrow it, require it (`nullable = false`) or own it alone, and a type may
  `inherits` from another (an `asil` field required on `safety_req`, absent on `test`).
- **Ids.** `needs_id_regex` and a per-type `id_regex` constrain ids, and a need whose id does not match is not created.
  An id is optional: without one, the type's prefix plus a short hash of the title is used (length 5 by default,
  optionally with the title). From 10.0 the default is namespaced ids, `nc::REQ_1`.
- **Statuses.** One free string per need, by default no list. A type may give `status` an `enum` and a `default`
  (`draft`/`approved`, `open`/`done`), checked by the schema validation. There are no fixed status roles.
- **Links.** `links` points at need ids, and `needs_links` declares further link *types* with an `outgoing` and
  `incoming` label (`verifies` / "is verified by"), `minItems`/`maxItems`, `target_types`, and a per-link condition
  (`:links: REQ_001[status=="open"]`, a warning when the target no longer satisfies it). A type may also require links
  pointing *to* it (`back_links`), such as "every spec is verified by a test". There is no blocking semantics and no
  readiness computation: links record traceability, they do not order work.
- **Approval and immutability.** Absent. Nothing marks a need as approved and nothing prevents a field being changed;
  `:delete:` and `:hide:` control whether a need exists in the output, `needextend` and dynamic functions can rewrite
  fields during the build, and the newer schema system can refuse a need without a required field, but a need that
  exists is editable.
- **Where the truth lives.** The sources are `.rst` or MyST `.md` files in the repository. The build writes
  `needs.json` (format 1, with a `needs_schema`, and a per-version history when the docs version is raised), a draft
  format `2a2` that its own docs call experimental, and a `needs_id` builder writing one JSON file per need.
  `needimport` and `needs_external_needs` read another project's `needs.json` as external needs.
- **Checks.** Sphinx warnings during the build, which `-W` turns into a failure: unknown outgoing links and unresolved
  references, duplicate ids (reported as "when merging needs from parallel processes"), links to the wrong target type,
  failed link conditions, and schema violations at `violation`, `warning` or `info`. Two older mechanisms remain:
  `needs_warnings`, a named filter that no need may match ("req need must not have an empty status field"), and
  `needs_constraints`, named per-need checks with a severity and an `on_fail` action.
- **Companion `sphinx-codelinks`.** Scans source files for markers in comments, attaches each to the adjacent code
  entity (function, class, test), and either creates a need from it (a one-line `// @ title, id, type, [links]` style,
  configurable per language) or records that the code cites an existing id. Each implementation need gets `local-url`
  and `remote-url` fields with the exact file and line, which is how the docs' own traceability page is built;
  `codelinks discover`, `analyse` and `write` run outside Sphinx.
- **Companion `sphinx-test-reports`.** Turns JUnit, ctest and googletest XML (and tox reports) into needs, so test
  results and test cases become objects that can be linked to specifications.
- **Agents.** Nothing agent-specific: no `ready`, no claim, no hand-off, no MCP server found in the pages read. An agent
  edits the RST/Markdown files and runs `sphinx-build`; `needs.json` is the machine-readable view of the result.
- **Cost to adopt.** A Sphinx build step and its Python dependency tree, configuration in `conf.py` or a
  `ubproject.toml`, and optionally PlantUML/Graphviz for diagrams. No database and no service; the GitHub services and
  external needs can make network calls, which dq-design forbids (`CX-D7`).

## Where it overlaps dq-design

| Concern | Sphinx-Needs | dq-design |
|---|---|---|
| Unit of work | a *need* of a configurable type (req, spec, impl, test, ...) | decision, question, research topic, implementation item, change (`MI-D2`) |
| Why the work exists | not modelled; links relate needs to needs | the design: decisions, questions, changes (`MI-D6`) |
| Ids | type prefix + hash if none is given, regex-checked, namespaced with `::` | subsystem prefix + sequential number (`MI-D2`) |
| Statuses | one free string, optionally an `enum` per type, no fixed meaning | one status tag per kind, each word with a fixed role (`MI-D3`) |
| Dependencies and blockers | link types can be declared; no readiness computation | `Blocked By` and `Depends on items` (`MI-D4`) |
| Where the truth lives | RST/MyST in git; `needs.json` with per-version history | Markdown in git (`MI-D1`); JSON is output only (`OV-D2`) |
| Link integrity | dead-link, duplicate-id, target-type, condition and schema warnings | finding kinds, each known to the config (`CX-D1`, `CX-D2`) |
| Code and test traceability | comment markers and source line links (`sphinx-codelinks`), test reports as needs | source scan and test-name rule (`CS-D8`) |
| Traceability completeness | a type can require incoming links (`back_links`) | Coverage rows and their tests (`CS-D8`), hand-kept |
| Overview | `needtable`, `needflow`, `needpie`, `needreport`, HTML pages, `needs.json` | `STATUS.md`, HTML, JSON (`OV-D1`) |
| Agent workflow | none | `Summary:` grep and `Blocked By` (`MI-D4`) |

Sphinx-Needs has no notion of a decision, of approval, or of immutability, so that half of dq-design has no
counterpart and no row. What it does have is a richer object and link vocabulary, and a better story for pointing at
code.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **Test results as recorded facts, not hand-kept cells.** `sphinx-test-reports` imports JUnit XML so that a test's
   existence and verdict are objects linked to specs. In dq-design a Coverage cell and an Evidence line are written by
   hand, and `check` only proves that a test of that name exists in the source (`CS-D8`). A setting naming a JUnit XML
   file (read with `xml.etree`, no new dependency) would let `check` confirm that the test in the cell *ran* and
   passed, with a new finding kind for a failed or missing result. Every new kind must be in the configuration
   (`CX-D1`), so this is a finding kind plus a `[source]` setting; it reads a build artifact, so it stays optional.

2. **Code links rendered back into the design.** `sphinx-codelinks` gives each implementation need a `local-url` and
   `remote-url` with the file and line it was found at, so a reader of the docs sees where the code is. dq-design's
   scan already finds every file and line that cites an id but discards the location after checking (`CR-D2`
   deliberately strips `:line`). Writing the citing files and lines into the overview's detail row, or into a
   per-decision page (`OV-D1`), would answer "what implements this decision" without a separate grep. This is an
   output change over data the model already has.

3. **A check that a link names the right kind of thing.** A need type declares `target_types` for its link types and
   `back_links` for incoming ones, so "a test verifies a spec" and "every spec is verified" are both findings. dq-design
   checks that a `Blocked By` entry names an item, but a change's `Spawned:` may name a question, decision, research
   topic or item and only the existence is checked (`CX-D5`). Declaring, per link field, which kinds it may point at —
   `Blocked By` only items, `Spawned:` never a change — is one new finding kind over the parsed model (`MI-D4`,
   `MI-D6`, `CX-D5`).

4. **Completeness in the other direction.** `back_links: verifies: minItems = 1` reports "a spec no test verifies".
   dq-design reports a Coverage row whose test is missing, but not an approved decision that no implementation item
   implements. The model already holds both sides; a finding from the cross-file checks would have no new data and
   fits `CX-D1`'s rule that a kind is either in a group or in the other kinds.

5. **A traceability matrix page.** `needtable` and `needflow` build views from filters over links; a project decides
   which tables it wants. dq-design's overview is a count table plus pages per kind (`OV-D15`). A matrix page of
   decisions against items against tests, built from the links that exist, would be a new page rather than a new
   check, and would show where the design is thin at a glance.

6. **Named, per-project extra rules.** `needs_warnings` maps a name to a filter that no need may match, with the
   message and the failing ids in the build log; schema rules add `severity` and a message. dq-design's finding kinds
   are fixed, and `--strict` treats them alike (`CX-D1`, `CR-D1`), which is deliberate. A project-only rule of its own
   (a filter over `Summary:` lines) with `warning` or `error` would be a candidate for the `[checks]` configuration
   (`CX-D2`), but it weakens the promise that `check --strict` means the same in every project, so it needs a decision
   and not a quiet addition.

7. **Ids that say which project they belong to.** With `needs_namespaced_ids`, `nc::REQ_1` is a need `REQ_1` in
   namespace `nc`, so another project can cite it before loading it. dq-design's prefixes separate subsystems inside
   one project, and `C14` already records that nothing says which project an id belongs to. A project-qualified id
   would change `MI-D2` and the id parsing, so it is a question about whether cross-project citation is wanted at all,
   not an implementation detail.

## What does not fit

- **A Sphinx build as the way dq-design works.** dq-design is an offline checker whose commands are fixed (`TC-D1`);
  adding docutils and a Sphinx build to read the design would trade a fast, deterministic check for a documentation
  toolchain, and would make a design file unreadable until it was built.
- **RST directives and a rendered HTML page as the primary artefact.** dq-design's items are Markdown bullets and
  headings that `grep` finds (`MI-D4`); a directive DSL is the opposite trade.
- **Per-type status vocabularies without roles.** Sphinx-Needs' `enum` catches a typo but does not say that `done`
  means the work is finished; dq-design's checks are built on the role of each word (`MI-D3`, `CX-D8`), and losing
  that would weaken every status check.
- **Hash ids and namespaced ids as the default.** A title hash cannot be read aloud or cited in prose, and dq-design's
  sequential ids are worth keeping (`MI-D2`); namespacing is only interesting for cross-project citation (6).
- **Duplicate ids with `:delete:` to pick a survivor.** dq-design treats a duplicate as a problem (`MI-D2`); the
  ability to override a need in a variant is a documentation-generation need, not a design need.
- **`needs.json` as an exchange format with a version history.** dq-design's JSON is an output (`OV-D2`); archiving a
  copy per release to get history would duplicate what git already holds.
- **Layouts, styles, Jinja templates, `needflow` diagrams, pie and gantt charts.** Presentation and project planning,
  not the design tree.
- **External needs and GitHub/Jira services.** They are network calls (`CX-D7`), and dq-design's tracker questions are
  deferred (`MI-Q1`, `MI-Q2`).

## Not verified

- Whether `sphinx-codelinks` fails or warns when a marker embeds an id that no need has. The pages read describe the
  markers, invalid markers and the extracted ids "for cross-referencing"; a missing-target warning was not read.
- The exact outcome of a duplicate id in an ordinary build. The warning list names `needs.duplicate_id` only "when
  merging needs from parallel processes", while the `:delete:` option documents two needs with one id on purpose; I
  could not tell whether the second need replaces the first, is dropped, or fails.
- Whether `needs_warnings` and `needs_constraints` are formally deprecated. The schema page says the new validation is
  "supposed to replace" them; the configuration page still documents both without a deprecation tag. Both were treated
  as present.
- The full `needs.json` format 1 field list and the stability of the `2a2` draft (its own docs call it experimental and
  readable only by the release that wrote it).
- That `sphinx-needs` requires a particular Sphinx major version, and its full dependency list: `pyproject.toml` was not
  read. The `>=3.11, <4` Python range is from PyPI.
- The repository's last commit date, and whether an MCP server or agent integration exists (none was found in the pages
  read; absence is not proof). Star, fork and open-issue counts are the repository page's figures on the reading date.
- The LICENSE file itself was not read; MIT is what the repository sidebar and PyPI metadata say.

## Sources

- https://github.com/useblocks/sphinx-needs (README, package list, repository metadata)
- https://sphinx-needs.readthedocs.io/en/latest/ (introduction, component index)
- https://sphinx-needs.readthedocs.io/en/latest/directives/need.html (need options, links, conditional links, extra links)
- https://sphinx-needs.readthedocs.io/en/latest/need_types.html (types, fields, statuses, required fields, `target_types`)
- https://sphinx-needs.readthedocs.io/en/latest/schema/index.html (schema validation, severities, network rules)
- https://sphinx-needs.readthedocs.io/en/latest/configuration.html (`needs_types`, `needs_warnings`, `needs_constraints`, warning list)
- https://sphinx-needs.readthedocs.io/en/latest/builders.html (`needs.json`, format `2a2`, `needs_id`)
- https://sphinx-needs.readthedocs.io/en/latest/directives/needtable.html (filtered tables)
- https://pypi.org/project/sphinx-needs/ (9.4.0, release history, licence, Python range)
- https://codelinks.useblocks.com/en/sphinx-codelinks-v2.3.0/ (introduction)
- https://codelinks.useblocks.com/en/sphinx-codelinks-v2.3.0/components/oneline.html (marker syntax, invalid markers)
- https://codelinks.useblocks.com/en/sphinx-codelinks-v2.3.0/development/traceability.html (source line links, `local-url`, `remote-url`)
