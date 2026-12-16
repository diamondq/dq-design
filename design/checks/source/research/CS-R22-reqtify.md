# CS-R22 What dq-design can learn from Reqtify

Findings for `CS-R22`, gathered on 2026-12-16 from search-result summaries of Dassault Systèmes, MathWorks and INCOSE
pages (sources at the end), for `P-C20`. Nothing here is decided: each idea is only a candidate, and none has become a
change. The vendor product page returned 404 to the fetch tool and none of the sources below was fetched in full, so
this file is short and says so.

Subsystem: `CS-`, because Reqtify's job is to trace a requirement into code and tests, which is `CS-D8`.

## What it is

Reqtify (now CATIA Reqtify, from Dassault Systèmes) is "an interactive requirement traceability and impact analysis tool
which can trace requirements from system, program and project levels to the entire levels of your software." [search]

- **Price, licence, deployment.** Not found. First-pass description: quote-only.
- **Maturity.** A 2021x release note and a 2025x product overview exist; the product has "more than 100 connectors to
  commercial tools and standard formats". [search]
- **Adoption cost for dq-design.** A desktop and server product; dq-design would not depend on it.

## What is unique about it

- **It reads existing documents in place.** The pitch is connectors to requirement documents, models and code
  (formats include C, Ada, C++, Java and VHDL files), tests defined in SIMULIA V&V and VectorCAST projects, and Simulink
  models, so requirements stay where they were written and Reqtify builds the links. [search]
- **A qualification kit.** A "Qualification kit for safety standards such as ISO 26262 and DO-178C" is sold with it, so the
  tool itself is evidence in an audit. [search]
- **Continuous integration support.** [search]
- **A traceability graph.** MathWorks shows the graph "high-level requirements and low-level code and verification".

## What it models

- **Units.** Requirements as found in the source documents, the code and test elements they link to, and the links.
- **Ids.** Whatever the source documents use; how an id is recognised in code (a tag or pattern) was not found.
- **Statuses, dependencies, approval.** Not found. The "Coverage and Impact Analysis provide ... important KPIs about
  your project status". [search]
- **Where the truth lives.** In the source documents and code; Reqtify holds an analysis of them.

## How an agent uses it

Not found. No API, command-line or MCP detail was in the results.

## What it checks, and how

- **Coverage and impact analysis.** Reports which requirements have links down to code and tests, and "changes are
  automatically tracked and impact analysis based on traceability is suggested". [search]
- **Enforcement.** Not found.

## Where it overlaps dq-design

| Concern | Reqtify | dq-design |
|---|---|---|
| Ids found in source | connector parsing | language adapters (`languages/`) |
| Coverage | coverage analysis | source traceability checks (`CS-D8`) |
| Impact of a change | impact analysis | candidate from `CS-R7` |
| Where requirements live | the documents, in place | the design tree in git |
| Test results | VectorCAST, SIMULIA V&V projects | candidate from `CS-R5` and `CS-R6` (JUnit) |

## What dq-design could learn

1. **Read the record where it is.** Reqtify's central choice is not to move the requirements. dq-design already does
   this for the design tree and for code and tests (`CS-D8`); it confirms keeping a per-language adapter (`languages/`)
   instead of requiring a marker format.
2. **A qualification statement.** Selling a kit that shows the tool itself is trustworthy is a model for a short
   statement of how `dq-design` itself is checked (the tests, the self-check). Documentation only.

## What does not fit, and why

- **A graphical traceability graph for ISO 26262 and DO-178C audits.** Regulated-product mechanics.
- **Connectors to Word, DOORS and simulation tools.** Out of scope for a design tree in git.

## Not verified

- Everything beyond the search summaries: licence, price, how ids are found in code, what the reports flag as untraced,
  command-line and CI use, any agent surface, and whether Reqtify enforces or only reports.
- The 3ds.com product page returned HTTP 404 twice; the vendor's own current documentation was not read. The 2025x feature
  set may differ from the 2021x release note.

## Sources

- Search results (2026-12-16, not fetched in full): https://www.3ds.com/products/catia/reqtify ,
  https://www.incose.org/wp-content/uploads/2026/01/demoday_012-catia_reqtify_2025x-product_overview.pdf ,
  https://www.3ds.com/fileadmin/Welcome_to_Reqtify_2021x.pdf , https://www.visiativ.com/wp-content/uploads/2023/03/catia-reqtify.pdf ,
  https://au.mathworks.com/products/connections/product_detail/reqtify.html
- https://www.3ds.com/products/catia/no-magic/reqtify (HTTP 404, not read)
