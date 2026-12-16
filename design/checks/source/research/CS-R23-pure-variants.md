# CS-R23 What dq-design can learn from pure::variants

Findings for `CS-R23`, gathered on 2026-12-16 from search-result summaries of PTC, MathWorks, itemis and SoftwareOne
pages (sources at the end), for `P-C20`. Nothing here is decided: each idea is only a candidate, and none has become a
change. The vendor site redirected to a PTC page that returned HTTP 403, and none of the sources below was fetched in
full, so this file is short and says so.

Subsystem: `CS-`, because the question is how variants change what a trace covers, which is a question about
traceability (`CS-D8`).

## What it is

pure::variants (written "Pure Variants" on PTC's site; the vendor pure-systems now redirects there) is a commercial
product-line and variant management tool. It models features and generates product variants from them.

- **Price, licence, deployment.** Not found.
- **Maturity.** Part of PTC's portfolio, sold with Codebeamer (`CS-R13`).
- **Adoption cost for dq-design.** A desktop and server tool; dq-design would not depend on it.

## What is unique about it

- **Features as the index of everything.** "Features can be mapped to requirements, test cases, architecture elements,
  files, and code blocks, creating variation points." A selected set of features decides which of those elements belong
  to a given variant. [search]
- **An OSLC provider.** It acts as an OSLC provider, so links between engineering assets and features can be created and
  navigated across tools. [search]
- **Models that generate variants.** [search] Model elements are linked to features through rules, and the connector
  produces model variants (Simulink) matching the selected features. The itemis adapter reads both a feature model and a
  family model and "derive[s] traceability links from relations between model elements".

## What it models

- **Units.** Features, constraints, a family model (the elements that exist across all variants) and variant models (a
  chosen configuration). These terms come from a connector page; PTC's own definitions were not found.
- **Ids, statuses, approval.** Not found.
- **Where the truth lives.** Not found; models are files or a server in the tool's own formats.

## How an agent uses it

Not found.

## What it checks, and how

- **Variant selection.** A constraint solver is implied by "automatically generates product variants from feature
  models", but the pages say nothing of consistency checks or enforcement.
- **A third-party caution.** An independent review says full traceability "is easier when the wider toolchain already
  supports OSLC", and that binding strategies need "upfront architecture decisions per asset type". [search; third
  party]

## Where it overlaps dq-design

| Concern | pure::variants | dq-design |
|---|---|---|
| What applies to which build | feature selection | none |
| Link from requirement to code | feature to file or code block mapping | citing an id in code and tests (`CS-D8`) |
| Cross-tool links | OSLC provider | none |
| Which elements a trace covers | per variant | per the whole repository |

## What dq-design could learn

1. **Say which part of the repository a trace covers.** A decision that applies only on one platform (Linux-only code, a
   test run only on Windows) is today covered or not covered as a whole. A way to record that a decision is expected to be
   cited only where a condition holds would change `[checks]` configuration and the `Coverage` table. New, and it needs a
   question; dq-design has "no code reason" checks disabled in this repository (`no_code_reason`), which is the nearest
   existing mechanism.
2. **Variants as a filter, not a branch.** The tool treats a variant as a selection over one set of assets. That is the
   shape for a future "covers" filter, and confirms not duplicating decisions per platform.

## What does not fit, and why

- **A feature model and constraint solver.** dq-design has one product and no configuration space.
- **OSLC.** A cross-tool standard dq-design does not use.

## Not verified

- Almost everything: licence, price, deployment, PTC's definitions of family model and model variant, whether
  enforcement exists beyond variant generation, any command-line or CI use, and any agent surface.
- The PTC product page returned 403; the vendor domain redirected there.

## Sources

- Search results (2026-12-16, not fetched in full): https://www.ptc.com/en/products/pure-variants ,
  https://kr.mathworks.com/products/connections/product_detail/pure-variants.html ,
  https://www.itemis.com/en/yakindu/traceability/documentation/user-guide/pure_variants_adapter ,
  https://platform.softwareone.com/product/pure-variants/PCP-2352-2964 , https://www.rfp.wiki/vendors/pure-systems
- https://www.pure-systems.com/purevariants (redirected to the PTC page, HTTP 403, not read)
