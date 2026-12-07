# XX-Rn: what dq-design can learn from adrscope

Findings for `XX-Rn`, gathered on 2026-12-07 from the adrscope repository, its documentation on the repository and its
crate pages (sources at the end). Nothing here is decided: each idea is only a candidate, and none has become a change.

The item belongs to `OV` because what adrscope offers that dq-design lacks is a *view*: a single self-contained HTML
file, a filter panel and a graph of the links between records. Its checks are narrow and its approval model is absent,
so its ideas would change the overview, not the item grammar or the checker.

## What adrscope is

adrscope is a Rust CLI, and a GitHub Action wrapping the same binary, that reads a folder of Architecture Decision
Records in the "structured-MADR" format and either validates them or renders them. Its four commands are `validate`,
`generate`, `stats` and `wiki`. MIT licence by Robert Allen (zircote), version 0.3.0 on crates.io and as the
latest GitHub release (2026-01-15), after 0.2.0 (2026-01-15, the release that added the Action). The repository shows 4
stars and 12 open pull requests; the three open issues, all opened 2026-06-12, are automated documentation fixes. `main`
carries an unreleased section and an unresolved merge-conflict marker in `CHANGELOG.md`, so the project is still moving
but 0.3.0 is the last release. Rust 1.95, edition 2024.

- **Cost of adopting it.** A prebuilt Rust binary, or a GitHub Action that downloads one from the project's releases.
  No service, no database, no network call at run time. For dq-design it would still be a second runtime next to
  Python, i.e. a new dependency in the sense of `TR-D13`; the ideas below are worth taking without the binary.
- **Commands.** `generate` (HTML viewer), `validate` (field checks), `stats` (counts), `wiki` (Markdown pages for
  GitHub's wiki). The Action exposes all four as inputs, publishes `passed`, `error-count`, `warning-count` and
  `output-file` as outputs, and ships a problem matcher so validation issues appear as inline PR annotations.
- **Deliberate limits.** `#![forbid(unsafe_code)]`, `cargo-deny` in CI, SHA-pinned workflow actions, SLSA provenance on
  release binaries. The README calls the tool "lightweight"; there is no configuration file ("All ADRScope behavior is
  controlled via command-line arguments"), only flags and a glob for finding files.

## What it models

- **The unit is one ADR per Markdown file**, with YAML frontmatter: `title`, `status`, `description`, `type`,
  `category`, `tags`, `created`, `updated`, `author`, `project`, `technologies`, `audience`, `related`. The body is a
  context / decision / consequences document; the sections are recommended in prose, not checked.
- **Ids** are the file stem (`AdrId::from_path`: `docs/decisions/adr_0001.md` becomes `adr_0001`). Nothing enforces a
  format, a sequence, uniqueness or the absence of gaps; the docs only recommend `adr-NNNN-short-title.md`.
- **Statuses** are `proposed`, `accepted`, `deprecated`, `superseded`, with `proposed` the default. The frontmatter
  deserializer is lenient: an unknown word prints a warning once and becomes `proposed`.
- **Relationships** are one `related:` list of filenames. `Graph::from_adrs` turns each into a `related` edge and, when
  the target file is not in the folder, adds an untitled placeholder node rather than failing anything. A `supersedes`
  edge type exists and is tested, but nothing in `from_adrs` builds one, and the frontmatter has no field naming a
  replacement.
- **Approval and immutability are absent.** `accepted` is a value in the file that anyone can write or change; there is
  no approved-by, no date of approval, and no check that an accepted record stayed the same.
- **Truth lives in the Markdown files in the repository.** The HTML viewer, the wiki pages and the statistics are
  outputs, rebuildable and normally gitignored.
- **Absent:** work items, blockers, ready work, claiming, questions, changes, code references, and any link from a
  record to the code that implements it.

## Where it overlaps dq-design

| Concern | adrscope | dq-design |
|---|---|---|
| Unit of record | one ADR file with YAML frontmatter | a decision bullet in `design.md`, beside questions and research (`MI-D2`) |
| Ids | file stem, no format or sequence enforced | subsystem prefix + sequential number, gaps and duplicates reported (`MI-D2`) |
| Status words | four fixed words, unknown ones default to `proposed` | one tag from a fixed role set, project words mapped (`MI-D3`) |
| Approval | none: `accepted` is a value in the file | approved tag with a date, guarded against git `HEAD` (`CX-D3`) |
| Immutability | none | the approval guard (`CX-D3`) |
| Supersession | a status word, with no pointer to the replacement | `*(superseded by XX-Dn)*` and `*(settles XX-Qn)*`, both checked |
| Links between records | one `related:` list, `related` edges only | `Blocked By`, `Depends on items`, `Spawned:`, settles and superseded-by (`MI-D4`, `MI-D10`) |
| Per-file checks | required and recommended frontmatter fields, with severities and a `--strict` mode | finding kinds, switchable groups, a ratchet (`CX-D1`) |
| Cross-file checks | none: the validator sees one ADR at a time | link integrity, ids, tags, approval, traceability (`CS-D8`) |
| Viewer | one self-contained HTML file: filter panel, graph, themes | HTML page, rendered copies, deferred pages, `STATUS.md`, JSON (`OV-D1`, `OV-D11`, `OV-D15`) |
| Other renderings | `stats` in text, JSON and Markdown; Markdown wiki pages | `STATUS.md`, the HTML page and JSON from one model (`OV-D1`) |
| CI | a published GitHub Action with a problem matcher and outputs | `check --strict` in the project's own CI; no Action |
| Agent use | none | ready-work `grep`, `Summary:` and `Blocked By` (`MI-D4`) |

The difference that matters most: adrscope renders *one kind of record* and treats approval as a string; dq-design
holds a *tree of four kinds plus changes* and treats approval as something git must not see change. The overlap is the
output half, and there adrscope is the more polished: fewer facts, better shown.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **A single self-contained HTML file, as an option.** adrscope's `generate` writes one file with embedded CSS and JS
   and the whole body text of every ADR, so it can be opened alone, mailed or committed. dq-design's page is a page
   plus `design-overview.files/` (`OV-D11`) plus four deferred pages (`OV-D15`), and `OV-D21` already records the
   consequence: in a viewer that opens one file and runs no scripts, every link to a deferred page has to become plain
   text. A `build` option that inlines the copies and the deferred lists into one file would give a portable artefact
   without changing the multi-file output everyone else uses. It changes how the page is written (`OV-D1`, `OV-D11`,
   `OV-D15`, `OV-D21`); the change or question ("one file for viewers that open one file") is written when this is
   taken up. The tension is `OV-D19`: adrscope's filter panel is script-driven, and dq-design's detail rows are
   CSS-only on purpose, so the inlining must not bring the script in from the cold.

2. **A filter panel with counts, not only a tree of counts.** adrscope computes six facets (status, category, tags,
   author, project, technologies), shows each value with the number of ADRs that have it, and sorts by count. dq-design
   counts per column per row, and a cell opens the list behind the number, but there is no way to ask "show me only the
   rows with something blocked" or "only this status word" — a reader walks the tree. A small filter over status role
   and item kind, in the spirit of `OV-D19`'s checkboxes and `:has()`, would answer the question the table invites. It
   changes the page (`OV-D1`), needs no new data (`build` already has every status), and is new.

3. **A generated graph of the links between decisions and items.** adrscope draws nodes coloured by status and
   `related` edges, with an untitled node for a reference to a file it could not find, so the picture shows the holes.
   dq-design has the edges as text: `Blocked By`, `Depends on items`, `Spawned:`, `settles` and `superseded by`. Its
   only diagram, the layer mermaid in `design/README.md`, is hand-kept and shows subsystems, not decisions. A page
   drawn from the model could show a decision, what superseded it and what it spawned, and what an item waits on, and
   would render an id that nothing defines as an obvious gap (today it stays plain text, `OV-D11`). It adds a page
   beside the deferred ones (`OV-D15`); the "how to draw it without a script" question is the hard part and belongs in
   a question when this is taken up. New.

4. **Findings that name a file and a line.** Each adrscope issue carries a severity, a path, an optional line, a
   message and a stable `rule` name, which is what lets the Action annotate the exact line in a PR. dq-design's
   findings carry a kind and a subject and are written as text; some of them (a bad `Summary:` line, an unknown status
   word, a heading out of shape) know exactly which line is wrong, and pointing at it would make the same annotation
   possible from `check --json` without a plugin. It changes the finding shape and the JSON (`CX-D1`); the line is new
   per finding, the kind already stable.

5. **A timeline of approvals built from the tags, not from git.** adrscope's wiki has a chronological view and `stats`
   reports the date range of the collection. dq-design has "Last change" and "Oldest waiting" from git in the HTML page
   and JSON, but deliberately keeps git out of `STATUS.md` (`OV-D18`). The approval dates are already in the tags
   (`*(approved 2026-12-03)*`), so a short "decided this month, in order" page would need no git and no new field. It
   adds a page like the deferred ones (`OV-D15`); low demand, but it fits the existing data exactly. New.

## What does not fit

- **An `accepted` value as the whole of approval.** adrscope's CI checks that a status is present, not that it is
  earned or unchanged, so an accepted record can be rewritten in the same commit that rewrites the decision. That is
  the gap `CX-D3` exists to close; taking adrscope's model would be a regression.
- **Lenient statuses defaulting to `proposed`.** A typo in `accepted` silently turns an approved decision into a
  proposal, and the only trace is one warning on stderr. dq-design reports the unknown word as a finding, which is the
  opposite and the right way round.
- **Supersession as a status word with no pointer.** dq-design requires the replacement to be named and checks that
  the pair agrees; adrscope's `superseded` records that a decision died, not what replaced it.
- **GitHub Wiki output.** A second target whose links leave the repository, and one more place for the docs to drift.
  dq-design's copies live next to the page (`OV-D11`) and the tool never calls the network (`CX-D7`).
- **Five fields of frontmatter per decision.** Title, author, category, tags and a created date make sense for a record
  that is a document. A dq-design decision is a bullet with a tag (`MI-D3`), and requiring a schema block would change
  the grammar `MI-D5` holds still.
- **Script-driven filtering as the only way in.** The filter panel is the part of adrscope that assumes a viewer with
  scripts; `OV-D19` moved dq-design the other way after a viewer showed a blank page.

## Not verified

- **The checks are narrower than the documentation says.** The pages list `title` and `status` as required and
  `description`, `created`, `author`, `category` and `tags` as recommended. In `src/domain/validation.rs` the two
  rules error only on an empty `title` and warn for a missing `description`, `created` or `category`; `author` and
  `tags` produce nothing, and a missing `status` can never error because the frontmatter defaults it to `proposed`.
  Where the two disagree, this file describes the code.
- **Whether the `supersedes` edge is ever built.** `EdgeType::Supersedes` and `Edge::supersedes` exist and are
  tested, but `Graph::from_adrs` reads only `related` and the frontmatter has no supersession field. Whether another
  module builds one was not established.
- **Whether the viewer needs a script.** The filter panel, the graph and the theme toggle are described as
  interactive; whether they degrade without JavaScript was not established, because the Askama templates were not
  read. The `OV-D19` caution in idea 1 depends on it.
- **The rest of the validation rule list.** Only the built-in rules in `validation.rs` were read; whether the CLI
  assembles more rules than `default_rules()` was not established.
- **Maturity detail.** The star count (4) comes from a search-result page, not from a page that states it. The number
  of open pull requests (12) is the repository header. The unreleased section with a conflict marker in `CHANGELOG.md`
  suggests recent uncut changes, but no commit dates were read.
- **Licence text.** MIT is taken from `Cargo.toml`, the README badge and the changelog entry; the `LICENSE` file itself
  was not read.

## Sources

- https://github.com/zircote/adrscope — README, `CHANGELOG.md`, `Cargo.toml`, issues page (2026-12-07)
- `src/domain/`: `adr.rs`, `frontmatter.rs`, `status.rs`, `facets.rs`, `graph.rs`, `validation.rs` (2026-12-07)
- `docs/`: `user-guide.md`, `configuration.md` (2026-12-07)
- https://github.com/zircote/adrscope/blob/main/ACTION.md, and the Marketplace listing for the Action (2026-12-07)
- https://crates.io/crates/adrscope and https://docs.rs/adrscope/latest/adrscope/ (2026-12-07)
- https://github.com/zircote/adrscope/releases (2026-12-07)
