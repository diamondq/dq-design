# OV-R3 What dq-design can learn from adr-viewer

Findings for `XX-Rn`, gathered on 2026-12-07 from the adr-viewer repository (README, `setup.py`, the `adr_viewer`
source, its own and its test ADRs, the CI workflow and `pa11y.json`), its PyPI page and its commit history; sources at
the end. Nothing here is decided: each idea is a candidate, and none has become a change.

The item belongs to `OV` (output/overview): adr-viewer is a renderer of decision records, and every idea below would
change the overview page or the HTML copies, not the design grammar or the checks.

## What adr-viewer is

**What it is.** A visualisation tool for Architecture Decision Records: "Show off your Architecture Decision Records with
an easy-to-navigate web page, either as a local web-server or generated static content." It is a Python CLI (Click),
MIT licence ("Copyright (c) 2018 Alex Wilson"), written by Alex Wilson. Version 1.4.0 was released on 2024-04-21; a
1.5.0rc1 pre-release (2024-07-07) was never released, and the last commit is a dependabot bump on 2024-09-01 (111
commits, 6 open issues, 7 open pull requests, 197 stars, 31 forks when read). It reads `*.md` from one directory (default
`doc/adr/`, the adr-tools path), sorted by filename, and writes one `index.html`, or serves that string on
`localhost:8000` with `--serve` and `--port`. Its options are `--adr-path`, `--output`, `--title` (default: the current
folder's basename), `--serve`, `--port` and, in the code but not in the README, `--template-dir`.

Adopting it would cost dq-design no service, database or build step, only the decision to render. Copying its stack
would cost five runtime dependencies (`click`, `mistune`, `bs4`, `jinja2`, `bottle`), each of which `TR-D13` would have
to admit. The page it writes is *not* self-contained: Bootstrap, jQuery, FontAwesome and, when used, Mermaid are loaded
from CDNs, so viewing it makes network calls. The page is a header and one collapsible Bootstrap panel per record,
titled with the record's `h1` and tinted and iconed by status; the body is the whole record rendered by `mistune`, and
superseded titles are struck through.

**What it models.** One unit: an ADR (`Adr` = title, status, rendered body, index, a Mermaid flag). There is no id in
the model: the number is only in the filename and in the title text, and nothing parses it. Status is inferred from the
first word of a paragraph or list item under `## Status`, in this order: "Amended by" gives `amended`, "Accepted" gives
`accepted`, "Superseded by" gives `superseded`, "Proposed" or "Pending" gives `pending`, anything else `unknown`. There
are no dependencies, blockers or ordering beyond filename order. Approval is the word "Accepted" in the file, with no
date, author or guard; accepted text can be edited freely. The truth is Markdown in the repository: no index, git ref,
database or SaaS. Absent: first-class ids, resolved relations between records, dates as data, owners, questions, work
items, changes, traceability and any query.

**How an agent uses it.** Not aimed at agents: no MCP server, no JSON, no ready work, claim or finish, no session
instructions. An agent runs one command (or imports `parse_adr_files`) and reads the result; the context cost is one
command, and the tool cannot help an agent decide what to do next.

**What it checks, and how.** Nothing. Link integrity, id uniqueness and gaps, traceability from code and tests, and
immutability of accepted decisions are all absent, and enforcement is only a convention. A file with no `h1` prints
"Could not parse … in ADR format, ignoring." to the console and is skipped; a file with no recognisable status is still
rendered as `unknown`. The project's own CI runs `black`, `pytest` and `mypy` on its code, not on the ADRs. A
`pa11y.json` for WCAG2AA and Section508 exists in the repository, but the pre-merge workflow read does not run it, so
accessibility is a target there, not a check.

## Where it overlaps dq-design

| Concern | adr-viewer | dq-design |
|---|---|---|
| Unit of record | one Markdown file per ADR with an `h1` title and a `## Status` section | decisions, questions, research and items inside a subsystem's Markdown (`MI-D2`) |
| Ids | none in the model; the number lives only in the filename and title text | subsystem prefix and sequential number (`MI-D2`) |
| Status | inferred from the first word of the Status section: accepted, proposed/pending, superseded, amended, unknown | one tag on the id line, fixed roles (`MI-D3`) |
| Supersession | shown (grey, struck through) but never resolved to another record | `*(superseded by XX-Dn)*`, and the pairing is checked |
| Approval | "Accepted" is text, with no date and no guard | dated approval, guarded against edits (`CX-D3`) |
| Checks | none; unparseable files are skipped with a console message | `check`, findings with kinds (`CX-D1`) |
| Overview | one HTML page, a panel per record, colour and icon by status | HTML, `STATUS.md` and JSON (`OV-D1`) |
| Record pages | none; the whole body sits in the panel | rendered copies with an anchor per id (`OV-D11`) |
| Offline viewing | no: Bootstrap, jQuery, FontAwesome and Mermaid come from CDNs | inline CSS, no external assets, works without scripts (`OV-D19`) |
| Theme | packaged Jinja template, `--template-dir` override | built-in renderer; `--name` sets the title (`OV-D3`) |
| Preview | `--serve` and `--port` on localhost | writes files; no server command (`TC-D59`) |

The difference that matters most: adr-viewer only *shows* records and never resolves what they say about each other.
dq-design already parses the relations, so the overlap is the presentation of status and supersession, which
adr-viewer does with more care than dq-design does.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **An amendment relation beside supersession.** adr-viewer gives "Amended by" its own status, ranked above
   "Accepted": a record that was partly changed by a later one is neither current nor replaced. dq-design has only
   `superseded by`, so any edit to an approved decision's text is `approved-text-changed` (`CX-D3`) and the only lawful
   route is a decision that supersedes the whole thing, even for a typo or a clarification. A new role in `MI-D3`
   (`amended by XX-Dn`, with the amending decision saying `amends XX-Dn`, checked both ways like `settles`/`settled by`)
   would let the old text stand and point at the correction, and would give the approval guard a narrow, explicit
   exception instead of none. This changes the design and needs a decision in `MI` and one in `CX`; it is the strongest
   idea here because it fills a gap dq-design has today, not just a way of drawing one.
2. **A decision log page.** adr-viewer's whole output is a page of records with their status visible at a glance. In
   dq-design, `build` writes the counts table and the per-kind pages for deferred items only (`OV-D15`); there is no
   page that lists the decisions themselves. One page listing every decision by subsystem, coloured by status and with
   superseded ones struck through and linked to their successor, would answer "what is settled, and what replaced it"
   without reading the table. It reuses `OV-D1`'s renderings and `OV-D11`'s anchors and needs no dependency. Candidate:
   a new `OV` decision and a page written by `build`.
3. **Status drawn, not only tagged, in the copies.** adr-viewer's colours and icons make a long log scannable. In
   dq-design the rendered copy of a subsystem's `design.md` (`OV-D11`) shows the status word in italics and nothing
   else. A class per canonical status role on the decision's list item, a coloured badge for the tag, a strikethrough
   for superseded, a legend and the successor link would let a reader see the state while scanning; it is CSS only and
   so keeps `OV-D19`'s no-script rule. The class must come from the role, the way checks compare roles and not words
   (`CX-D8`). Candidate: an addition to `OV-D11` (new decision).
4. **A `serve` command for preview.** adr-viewer can serve the page instead of writing it (`--serve`, `--port`).
   dq-design only writes files, so a reader opens them from disk. `dq-design serve` could build into a temporary folder
   and serve it with the standard library's `http.server`, printing the URL; the page already refreshes every 15
   seconds (`OV-D19`), so edits would appear on the next reload. It needs no new dependency, and it is the better half
   of adr-viewer's server, whose bottle app captures the HTML once and needs a restart per change. Candidate: a new
   `TC` decision extending `TC-D59`'s command list; it is not the checker, so `CX-D7` is not at stake.
5. **Show on the page which files were skipped.** adr-viewer prints what it could not parse to the console, which
   nobody reads after a build; a reader of the page cannot tell an omitted file from an empty one. `build` could carry
   the files it could not read onto the overview page, next to the counts, the way `check` reports them. Weak fit: in
   practice the page is built after a clean `check`, and the finding already exists, so this is only worth doing if the
   page is ever read without the check. Candidate: a small addition to the page under `OV-D1` (new).
6. **A project CSS hook instead of a template.** adr-viewer accepts a whole Jinja template via `--template-dir`.
   dq-design should not take the engine (`TR-D13`), but an optional CSS file named in `[output]` and included in the
   generated page would let a project adjust its look without one. Low fit: presentation is not dq-design's job, and
   `--name` (`OV-D3`) already covers the title. Candidate only if a project asks (new setting).

## What does not fit

- **Inferring status from free text.** adr-viewer matches the first word of a sentence under `## Status`, with a fixed
  priority and an `unknown` fallback. dq-design's tags are fixed per kind and its checks compare canonical roles
  (`MI-D3`, `CX-D8`); fuzzy inference would make `approved-text-changed` and every status finding unreliable.
- **Display without validation.** adr-viewer never fails a build over a bad record; it skips it. Checking is the point
  of dq-design, so there is nothing to adopt, only a reason not to weaken `check`.
- **CDN-loaded assets.** Bootstrap, jQuery, FontAwesome and Mermaid make the page dependent on a network and on
  scripts. dq-design's page is inline CSS with no external request and works with scripts off (`OV-D19`); copying this
  would undo that and contradict `CX-D7`'s no-network stance at read time.
- **Mermaid from a CDN script.** It needs JavaScript and a network call, and a diagram would disappear in the no-script
  viewer (`OV-D19`). Only rendering to SVG at build time would fit, and that adds a renderer dependency (`TR-D13`).
- **A Jinja template override.** A new runtime dependency plus a template to keep in step with the model; the CSS hook
  above is the part worth having.
- **The bottle server.** One route in a five-dependency stack; the standard library does it, as in idea 4.
- **Collapsible panels driven by jQuery and Bootstrap.** Scripts again; `OV-D19` already opens rows with a checkbox and
  CSS, and `OV-D21` says what happens without scripts.
- **The filename number as an id.** adr-viewer never parses it and nothing links to it; dq-design's ids are part of the
  model and are what code, tests and links resolve (`MI-D2`).

## Not verified

- C18's description and the repository disagree: C18 says "a single self-contained HTML overview page with parsed
  relationship links". The master code writes one page, but it loads assets from CDNs and parses no relationship (the
  status word only, and the template has no cross-record links). That description matches C18's next entry,
  adrscope, more closely. I used the repository code as the reading of adr-viewer and treated neither "self-contained"
  nor "relationship links" as fact. An unreleased branch or 1.5.0rc1 may add them; 1.5.0rc1 was not read.
- The README's "Supported Record Types" is an image, so the advertised formats could not be read. "Nygard-shaped
  (`h1` plus `## Status`)" is my reading of `parse.py`, not the project's list; whether MADR or other headings work was
  not tested.
- Release, commit and issue counts are those shown on 2026-12-07 and will change; no page read states a support policy
  or roadmap.
- The README's usage block omits `--template-dir` although the CLI accepts it, and the README says Python 3.7+ while
  the classifiers and the CI matrix start at 3.8. I used the code for the option and the classifiers for the floor.
- `pa11y.json` sets WCAG2AA and Section508, but the pre-merge workflow I read runs only `black`, `pytest` and `mypy`;
  I did not establish that accessibility is checked anywhere, so I do not record it as enforced.

## Sources

- https://github.com/mrwilson/adr-viewer (README, repository listing, commit history), read 2026-12-07
- `setup.py`, `LICENSE`, `pa11y.json`, `.github/workflows/pre-merge-checks.yaml` in the same repository
- `adr_viewer/__init__.py`, `adr_viewer/parse.py`, `adr_viewer/render.py`, `adr_viewer/server.py`,
  `adr_viewer/templates/index.html`
- `doc/adr/0001-record-architecture-decisions.md`; `test/adr/0004-proposed-status.md`,
  `test/adr/0005-has-mermaid.md`
- https://pypi.org/project/adr-viewer/ (version 1.4.0 and release history), read 2026-12-07
- https://adr.github.io/adr-tooling (the listing that identified the project), read 2026-12-07
