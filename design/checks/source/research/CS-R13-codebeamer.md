# CS-R13 What dq-design can learn from PTC Codebeamer

Findings for `CS-R13`, gathered on 2026-12-16 from search-result summaries of PTC's help centre (sources at the end), for
`P-C20`. Nothing here is decided: each idea is only a candidate, and none has become a change. The product page and the
help-centre home returned HTTP 403 to the fetch tool, and the help pages were not fetched in full, so this file is thin
and says so.

Subsystem: `CS-`, because Codebeamer is sold on requirement, risk, test and variant traceability, which `CS-D8` covers.

## What it is

Codebeamer is PTC's quote-only ALM product with requirements, risk, test and variant traceability. PTC also sells
pure::variants (`CS-R23`) and presents the two together.

- **Price, licence, deployment.** Not read. The first pass's description says quote-only with a free startup programme;
  neither was confirmed here.
- **Adoption cost for dq-design.** A service with a database; read only through an export.

## What is unique about it

- **A direction setting on every suspect.** An association or tracker-item reference can be set to "Propagate suspects"
  (suspected when the referred item changes), "Reverse direction" (suspected when the item holding the reference
  changes), or "Bi-directional" (either end). [search]
- **A Traceability Browser and a Traceability Report.** The browser shows suspected links with a badge (gray when
  propagated, red when suspected). The report "correlates any number of sets of any trackers or tracker types in a
  desired order" and exports to Word. [search]
- **References scoped to a baseline.** A tracker item reference can be scoped to "baselines or versions", and the
  baseline field is editable in the association dialog in release 3.2. [search]
- **Variants as a product pairing.** PTC's blog describes Codebeamer with pure::variants for a connected view from system
  models down to requirements and tests. Variant handling inside Codebeamer itself was not found.

## What it models

- **Units.** Trackers (typed collections) of items, associations with association types, references, baselines.
- **Ids.** Not stated on the results read.
- **Dependencies.** Upstream and downstream through associations.
- **Statuses and approval.** Not read. The Codebeamer pages read say nothing of approval or immutability.
- **Where the truth lives.** A server database; not read.

## How an agent uses it

Not read: no REST API, MCP or agent surface was found in the results.

## What it checks, and how

- **Flags, by direction.** A suspected badge on a link that changed; whether any state change is blocked: not read.
- **Reports.** The Traceability Report across tracker sets; untraced-item reports: not read.

## Where it overlaps dq-design

| Concern | Codebeamer | dq-design |
|---|---|---|
| Suspect marking | per-association direction setting | candidate from `CS-R7` |
| Trace view | Traceability Browser, Report | traceability checks and overview (`CS-D8`, `OV-D1`) |
| Scoped to a state | baseline or version on a reference | a citation to a revision of a decision |
| Variants | via pure::variants | none |

## What dq-design could learn

1. **A direction on a stale-mark.** Whether a link goes suspect when the target changes, the source changes, or either, is
   a per-link choice. dq-design's suspect-citation candidate (`CS-R7`) treats only "the cited decision was revised"; a
   second direction (the citing code changed after the decision it cites) would be a different finding. A candidate,
   needing a question; it would change the citation findings in `source.py`.
2. **A link pinned to a revision.** A reference that names a baseline or version is the same as a citation that records
   which revision of a decision it was written against (the revision rule in `decisions.md`). Another source for that
   existing candidate.

## What does not fit, and why

- **Tracker-based storage and a server database.** Against files in git.
- **A Word export of the trace report.** dq-design renders HTML and Markdown (`OV-D11`).

## Not verified

- Almost everything: licence, price, startup programme, deployment, ids, approval, REST API, MCP, variant handling, what
  reports flag as untraced. The product page and help-centre home returned 403; only search-result summaries were read.
- The result pages span releases 2.1, 2.2, 3.0, 3.2 and 3.3, so behaviour may differ by release.

## Sources

- Search results (2026-12-16, not fetched in full): https://support.ptc.com/help/codebeamer/r3.0/en/codebeamer/user_guide/ug_associations.html ,
  https://support.ptc.com/help/codebeamer/r3.0/en/codebeamer/user_guide/ug_tracker_item_ref_settings.html ,
  https://support.ptc.com/help/codebeamer/r2.2/en/codebeamer/user_guide/1822415.html ,
  https://support.ptc.com/help/codebeamer/r2.1/en/codebeamer/user_guide/9925267.html ,
  https://ptc.com/en/blogs/alm/new-era-scalable-product-development
- https://www.ptc.com/en/products/codebeamer and https://support.ptc.com/help/codebeamer/ (HTTP 403, not read)
