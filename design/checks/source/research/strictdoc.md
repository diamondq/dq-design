# XX-Rn: what dq-design can learn from StrictDoc

Findings for `XX-Rn`, gathered on 2026-12-07 from StrictDoc's documentation and repository (sources at the end).
Nothing here is decided: each idea is only a candidate, and none has become a change.

The item is `CS-`: the part of StrictDoc that would change dq-design is its traceability from requirements to source
code and tests, and the checks and reports built on it, so the closest subsystem is the source checks (`CS-D8`).

## What StrictDoc is

StrictDoc is "software for technical documentation and requirements management", a Python package (`pip install
strictdoc`) under the Apache License 2.0, by Stanislav Pankevich and Maryna Balioura. It asks for Python 3.10 or newer
and is at 0.33.0 (released 2 Dec 2026), with 480 stars, 157 open issues and 14 open pull requests on GitHub; the first
commit is from 2019. It is a spare-time project, not a vendor product.

- **The problem it claims to solve.** Writing specifications as structured text files in git instead of in a
  requirements database: "The documentation files are stored as human-readable text files", then exported to HTML,
  RST, ReqIF, PDF, JSON and Excel. The stated focus is documents of "tens and hundreds of technical requirements".
- **Cost to adopt.** A separate toolchain, not a library: a pip install whose dependencies include textX (the SDoc
  grammar), docutils (RST), Jinja (templates) and Selenium with ChromeDriver (HTML2PDF), plus a build step
  (`strictdoc export`) that writes an output folder and a pickle cache under `output/_cache`. No database. The local web
  server is optional and its own security page says it is not hardened for a public network.
- **Items and ids.** Documents (`[DOCUMENT]`), `[[SECTION]]` nodes, and leaf nodes: `[REQUIREMENT]`, `[TEXT]`, or a
  type a document declares in its `[GRAMMAR]`. A requirement's fields are `UID`, `LEVEL`, `STATUS`, `TAGS`, `TITLE`,
  `STATEMENT`, `RATIONALE`, `COMMENT` and `RELATIONS`, and a custom grammar can add typed fields
  (`String`, `SingleChoice`, `MultipleChoice`, `Tag`) with `REQUIRED` flags. `UID` is optional and free-form
  (`REQ-001`, `cES1008`, `SAVOIR.OBC.PM.80`); `MID` is an auto-generated 32-character machine identifier, separate from
  the UID, used to match nodes across revisions. `strictdoc manage auto-uid` fills missing UIDs from a document or
  section prefix.
- **Statuses.** `STATUS` is one free string (`Draft`, `Active`, `Deleted`, or anything); the documentation says it
  "currently, only has an effect on the Project Statistics screen". There is no fixed vocabulary and no meaning attached
  to a word.
- **Dependencies and links.** `RELATIONS` lists `Parent`, `Child` and `File` links, optionally with a role declared in
  the grammar (`Refines`, `Test`, `Implementation`); `File` links may name a `LINE_RANGE`, `FUNCTION`, `CLASS` or
  `ELEMENT`. Prose carries `[LINK: <UID>]` tags and `[ANCHOR: ...]` anchors. A cycle in parent or child relations is
  detected and reported.
- **Approval and immutability.** Absent: there is no approved state, no owner, no signature and no guard against
  editing a requirement. The diff/changelog screen shows what changed between two git revisions; it does not prevent
  it.
- **Storage.** The `.sdoc` files (or Markdown, documented as experimental) in git are the source of truth. HTML is an
  output. No work item, no assignee, no claim, no ready set and no `Blocked By`: StrictDoc tracks requirements, not the
  work that writes them.
- **How an agent uses it.** By editing the files and running the CLI: `strictdoc export .`, `strictdoc format`,
  `strictdoc manage new`, `strictdoc manage auto-uid`, `strictdoc server --watch`. There is no MCP server, no work
  protocol and no agent guidance; the repository has `AGENTS.md` and `CLAUDE.md` for StrictDoc's own development only.
  The cost per session is one command or one file read. A language server is on the roadmap (issue #577).
- **What it checks, and how.** Parsing (the textX grammar and its "strict rules"), grammar validation, and the
  semantic checks done while the traceability index is built: a duplicate UID or MID is an error that names both nodes,
  a parent or child relation to a missing UID raises, a cycle raises, an inline link to a missing UID raises, a
  `REQUIRED` field with no value fails, and a document with requirements cannot be included twice. Duplicate UIDs print
  `error: DocumentIndex: two nodes with the same UID exist ...` and exit 1. Enforcement is the export or server start,
  not a hook or a CI plugin: the command tree has no `check` or `lint` command, and there is no baseline or suppression
  file. UID gaps are not a concept, because UIDs are free-form.
- **What it reports.** Static HTML with an "Incoming links from:" panel on each node, TRACE and DEEP-TRACE screens
  (requirements against parents, children and files), a source coverage page, a project statistics screen, a search
  screen with a Python-like query syntax, and an experimental diff/changelog screen. Statistics counts requirements with
  no UID, with no parent, with no `RATIONALE`, sections without text, source files by complete/partial/no coverage, the
  status breakdown, and `TBD`/`TBC` occurrences; every number links to a search that lists the nodes behind it.

## Where it overlaps dq-design

| Concern | StrictDoc | dq-design |
|---|---|---|
| Unit of work | requirement, text or section node in a document | decision, question, research topic, implementation item, change (`MI-D2`) |
| Why the work exists | not modelled; `RATIONALE` is free text | the design: decisions, questions, changes (`MI-D6`) |
| Ids | `UID` optional and free-form; `MID` auto-generated, separate | subsystem prefix + sequential number (`MI-D2`) |
| Statuses | one free string, counted in statistics only | one tag per kind, each word with a role (`MI-D3`) |
| Dependencies | `Parent`/`Child`/`File` relations with roles; cycles refused | `Blocked By` and `Depends on items` (`MI-D4`) |
| Human approval and immutability | absent | approved tags and the guard against git `HEAD` (`CX-D3`) |
| Code and test traceability | `@relation` markers in comments, scoped to file, class, function, line or range; `File` relations in the other direction; test reports as nodes | the source scan, the test-name rule and Coverage rows (`CS-D8`) |
| Link integrity | duplicate UID/MID, missing parent/child, cycle, missing inline link, grammar: hard errors | finding kinds, each known to the configuration (`CX-D1`, `CX-D2`) |
| Coverage of the design | statistics, traceability matrix and source coverage page | Coverage rows and their tests, kept by hand (`CS-D8`) |
| Overview | HTML export, TRACE/DEEP-TRACE, statistics, search | `STATUS.md`, HTML, JSON (`OV-D1`) |
| Change history | diff/changelog between two git revisions, matched by MID | git, and the approval guard against `HEAD` (`CX-D3`) |
| Where the truth lives | `.sdoc`/`.md` in git; HTML and a pickle cache as outputs | Markdown in git; the overview as output (`OV-D1`) |
| Agent workflow | none: edit files, run the CLI | `Summary:` grep and `Blocked By` (`MI-D4`) |

The difference that matters most: StrictDoc models *requirements of a system*, dq-design models *a design and the work
that follows from it*. StrictDoc has no decision, no approval, no work item and no notion of code being obliged to
follow a rule, so that half of dq-design has no counterpart. What it does have is a much stronger link from a
requirement to the code and tests that satisfy it — scoped, two-way and rendered back into the documents — and the
reports built on those links.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A rendered page says what points at an id.** StrictDoc prints "Incoming links from:" on every node, so a reader
   of a requirement sees the text, sections and code that cite it. dq-design's rendered copies (`OV-D11`) turn every
   defined id into a link but do not show the reverse: who cites this decision. The source scan behind `CS-D8` already
   finds each citing file and the functions named after an id; listing them in a panel of the copy, or in the overview's
   detail row, answers "what implements this" without a grep. Output only: the links are already discovered, and nothing
   new is checked.
2. **Counts that are links, including the things nobody counts.** StrictDoc's statistics screen counts requirements
   with no UID, no parent, no `RATIONALE`, sections without text, source files by coverage, and `TBD`/`TBC`, and each
   number opens the list of nodes behind it; a `Backlog` status is excluded from the orphan counts. dq-design's HTML
   already opens a list from a count (`OV-D1`, `OV-D15`), but only for statuses. A coverage block — approved decisions
   with no citing code or test, items with no Evidence, `TBD` in a text — is one pass over the model and adds no finding
   kind: it is information for a person, not a gate, and a deferred or superseded decision can be left out of a count.
3. **Evidence anchored to a symbol, not a file.** A StrictDoc `File` relation can name a `FUNCTION`, `CLASS` or
   `LINE_RANGE`, and its code markers say what they cover (`scope=function`, `scope=range_start`/`range_end`,
   `scope=line`); the reader resolves the symbol, so a rename shows as a broken link. dq-design's Evidence names a file
   and `CS-D5` checks only that the path exists, so a function renamed inside a file leaves the claim true on paper.
   Accepting a backticked `path::symbol` in Evidence and Deliverables and checking it in the scan would make the claim
   as precise as the code citation. It changes a field convention (`CS-D5`) and a scanner rule (`CS-D8`), so it needs a
   decision.
4. **A matrix page.** StrictDoc's TRACE and DEEP-TRACE screens lay each requirement against its parents, children and
   files, and the source coverage page lists each file's markers. dq-design's overview is a count table plus pages per
   kind (`OV-D1`). A page that lays the decisions of a layer against the items that implement them and the tests that
   name them would show where the design is thin at a glance. It renders links the model already holds, so it needs a
   page decision, not a new check.
5. **"What changed in the design since a revision".** StrictDoc's diff/changelog screen compares two git revisions and
   marks nodes added, removed, moved or edited, using `MID` when a UID changes. dq-design's overview always shows the
   working tree; the approval guard already reads git `HEAD` (`CX-D3`). dq-design's ids are stable, so two revisions
   match without a MID: a `--since <rev>` rendering of the same model would answer "what changed since the last
   release" in one page. No existing decision covers a historical view, so this is a new mechanism.
6. **The source scan reads `.gitignore`.** StrictDoc adds the root `.gitignore` to the filters it walks documents and
   source files with, beside its include/exclude paths. dq-design's scan uses `[source] roots` and `skip_dirs`
   (`CS-D1`), so a build tree that nobody listed is scanned and a copied id in it can become a finding. Reading
   `.gitignore`, which git already provides for the approval guard, would make the scan see what a person sees. It
   changes one setting and `CS-D1`.

## What does not fit

- **A web server and a browser editor as the way to change the design.** dq-design is an offline CLI whose files are
  read and diffed directly (`MI-D1`); a service, another port and a template stack would add the very thing the tool
  avoids. StrictDoc's own page says the server is not hardened and that commits still happen in another terminal.
- **A project-declared grammar with custom fields and choice types.** `MI-D5` fixes the section and field names, and
  `MI-D3`'s roles are what every status check is built on. Custom per-document fields would make the checks read fields
  they cannot know and would break the promise that `check` means the same in every project.
- **ReqIF and Excel interchange, and PDF through Chrome.** These are new dependencies and, for PDF, a browser and a
  network download, against `TR-D13`; exchanging with proprietary requirements tools is not what the design tree is
  for.
- **Importing test and coverage reports as documents.** StrictDoc turns JUnit XML and gcovr JSON into nodes in the
  graph. A committed run result goes stale immediately, and dq-design's Evidence is a claim about the code, checked
  against the code (`CS-D8`), not a log of the last run. Using a report only to confirm that a named test passed is a
  smaller idea, and belongs to `CS-D8` if it is ever wanted.
- **Auto-numbering ids and treating a gap as harmless.** `MI-D2` numbers each id when the text is written, and
  `id-gap` reports a gap because a missing number usually means a lost item. `manage auto-uid` would hide both.
- **A free-text `STATUS` with a statistics breakdown.** That is a weaker version of `MI-D3`: it catches nothing and
  says nothing about what a word means.
- **A query language over the model.** The search screen's Python-like expressions are another syntax to learn; the
  fixed pages and the JSON (`OV-D1`, `OV-D2`) answer the same questions for a person or a script.
- **A role on a link inside code.** StrictDoc needs `role=Test`/`role=Implementation` because its markers do not know
  what a function is; dq-design's adapters already tell a test from other code (`CS-D7`, `CS-D8`), so the role would be
  a word with nothing to check.
- **Incremental pickle caches.** dq-design rebuilds a design of this size in well under a second; a cache on disk would
  add a stale-state failure mode, and StrictDoc's own security page calls `pickle` unsafe.

## Not verified

- The exact validation messages and their exit codes. They were read in `traceability_index_builder.py` (duplicate UID
  and MID, missing parent/child, cycle, inline link, grammar, document included twice) and not run; whether every
  semantic error exits non-zero, or some only print, was not established.
- The full CLI surface and its options: the command list is the source tree's (`about`, `convert`, `export`, `format`,
  `launcher`, `manage assets|autouid|new`, `new`, `server`, `version`); `--help` was not run.
- Whether an MCP server or other agent integration exists outside the pages read. None was found; the repository's
  `AGENTS.md` and `CLAUDE.md` are for developing StrictDoc, not a feature.
- The last commit date and the exact counts: 0.33.0 on 2026-12-02, 480 stars, 157 open issues, 14 open pull requests and
  7,355 commits are the repository page's figures on 2026-12-07.
- The licence text itself; Apache 2.0 is what the README, the repository sidebar and the `NOTICE` reference say.
- The status of the experimental features. The JUnit report note expected the feature stable "by no later than 2025
  Q4", while the 0.33.0 page still marks it experimental; the newer page was used. Markdown input is also marked
  experimental, so `.sdoc` was treated as the main format.
- Whether "Incoming links from" is computed for every node type; it was seen on the rendered documentation for text and
  requirement nodes, not checked for sections or anchors.
- The security of the web server beyond its own warning, and whether the PDF export is the only part that calls the
  network (ChromeDriver download).

## Sources

- https://github.com/strictdoc-project/strictdoc (README, repository metadata, `strictdoc/cli/commands` listing)
- https://github.com/strictdoc-project/strictdoc/releases (0.33.0 and the releases list)
- https://strictdoc.readthedocs.io/en/stable/stable/docs/strictdoc_01_user_guide.sdoc.html and its source
  `docs/strictdoc_01_user_guide.sdoc` (syntax, grammar, relations, traceability, statistics, configuration,
  limitations)
- https://strictdoc.readthedocs.io/en/stable/stable/docs/strictdoc_02_feature_map.sdoc.html (feature list and status)
- https://strictdoc.readthedocs.io/en/stable/stable/docs/strictdoc_03_faq.sdoc.html (origin, history, Doorstop)
- https://strictdoc.readthedocs.io/en/stable/stable/docs/strictdoc_05_troubleshooting.sdoc.html (cache)
- `strictdoc/core/traceability_index_builder.py` (the checks done while building the index)
- `strictdoc/cli/commands/export_config.py` (the export options)
- `docs/sdoc_project_statistics.py` (the metrics and their search links)

All read on 2026-12-07.
