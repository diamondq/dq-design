# P-C20 Survey commercial tools that overlap dq-design

Summary: P-C20 Status: accepted Scope: project Desc: Work through closed-source and paid products that overlap dq-design, creating research items to compare their approaches and identify ideas worth adopting.

- *Created:* 2026-12-07
- *Spawned:* `MI-R24`, `MI-R25`, `MI-R26`, `MI-R27`, `MI-R28`, `MI-R29`, `CX-R7`, `CX-R8`, `CS-R8`, `CS-R9`, `CS-R10`, `MI-R30`, `MI-R31`, `MI-R32`, `MI-R33`, `MI-R34`, `MI-R35`, `MI-R36`, `MI-R37`, `MI-R38`, `MI-R39`, `MI-R40`, `MI-R41`, `MI-R42`, `MI-R43`, `MI-R44`, `MI-R45`, `MI-R46`, `MI-R47`, `MI-R48`, `MI-R49`, `MI-R50`, `MI-R51`, `MI-R52`, `MI-R53`, `MI-R54`, `CX-R9`, `CX-R10`, `CX-R11`, `CX-R12`, `CX-R13`, `CX-R14`, `CX-R15`, `CX-R16`, `CX-R17`, `CX-R18`, `CX-R19`, `CX-R20`, `CX-R21`, `CX-R22`, `CX-R23`, `CX-R24`, `CX-R25`, `CS-R11`, `CS-R12`, `CS-R13`, `CS-R14`, `CS-R15`, `CS-R16`, `CS-R17`, `CS-R18`, `CS-R19`, `CS-R20`, `CS-R21`, `CS-R22`, `CS-R23`, `CS-R24`, `CS-R25`, `CS-R26`, `CS-R27`, `CS-R28`, `CS-R29`, `OV-R5`, `OV-R6`, `OV-R7`, `OV-R8`, `OV-R9`, `OV-R10`, `OV-R11`, `OV-R12`, `OV-R13`, `OV-R14`, `OV-R15`
- *Outcome:*

Recorded on 2026-12-07 from a web-search survey of closed-source, paid and commercial products, as the companion to P-C18,
which covered open-source tools. None of the tools found covers all of dq-design (combining design decisions, statuses,
approval guards, work items, cross-file checks, changes, and code/tests citing the design), so each group overlaps with a
different slice. Entries below are based on search-result summaries only; licences, repositories and maturity have not been
verified, and the prices are vendor or third-party figures that move often.

Intention: an AI works through these later (not right away), inspecting each tool in depth and creating one research item
per tool (`-R<n>`), then recording those ids in `Spawned:` once this change is accepted. A tool that spans several concerns
still gets one item, not one per concern. The item answers the same nine questions, keeps the same order and uses the same
file shape as a P-C18 item (see `design/changes/2026/P-C18-survey-overlapping-tools.md`, "What each research item must answer", and
`design/model/items/research/MI-R1-beads.md`), and it belongs to the same subsystem rule: the subsystem whose commands, fields or
checks the tool's ideas would change — a task tracker is `MI-`, a decision-record tool `CX-` or `OV-`, a traceability tool
`CS-` — with the choice and its reason stated in one line at the top of the findings file.

The pass creates research items only. An idea that would change the design is a candidate in the findings, naming the
mechanism it would change and the change or question it would need; that change or question is not written in the same pass.

## Already covered by P-C18, and not repeated here

P-C18's own survey is finished: its 40 tools have research items `MI-R1`–`MI-R23`, `CX-R1`–`CX-R6`, `CS-R1`–`CS-R7` and
`OV-R1`–`OV-R4`. Five of those are commercial, so they are left out of this list rather than researched twice: **Kiro**
(`MI-R18`), **Zenflow** (`MI-R20`), **Traycer** (`MI-R22`), **Tessl** (`CS-R1`) and **ReqView** (`CS-R7`). A commercial
tool that is only mentioned in passing in a P-C18 findings file, and has no research item of its own, may still be listed
here.

## Trackers that keep items for AI agents

Closest to dq-design's implementation items and `Summary:`/`Blocked By` workflow. Almost all keep the truth in a SaaS or a
database rather than in files in the repository.

- **Jira (Atlassian)**: closed, free to 10 users then per user, Jira Cloud or Data Center. Work items, links and fields,
  with an official Rovo MCP server and the `acli` CLI for agents; no decisions, approval or code citation.
- **Linear**: closed, free (250 issues), Basic $10 and Business $16 per user a month, Enterprise by quote. Remote MCP,
  Linear Agent and coding sessions; an agent can be assigned an issue and open a pull request against it.
- **GitHub Issues and Projects**: closed, Team $4 and Enterprise $21 per user a month. Issue-to-pull-request traceability;
  the paid Copilot agent takes an issue to a branch and a pull request.
- **GitLab Premium/Ultimate**: closed, Premium about $29 per user a month, Ultimate by quote. Ultimate adds requirements,
  compliance frameworks and traceability over merge requests.
- **Azure DevOps Boards**: closed, per user (Basic and Basic + Test tiers). Work items, test plans and requirement-to-test
  links.
- **YouTrack (JetBrains)**: closed, free to 10 users then per user, SaaS or on-premises. Issues, boards and custom
  workflows.
- **Asana, ClickUp, monday, Height, Notion, Airtable, Wrike, Hive**: closed SaaS, roughly $7–$30 per user a month plus AI
  add-ons. Planning and agents only, with no repository coupling and no design model.
- **Shortcut**: closed, about $8.50 per user a month. Issues and sprints.
- **Plane**: open-core (AGPL core) with a paid cloud; listed because the paid product is what would be adopted. Work items
  and an official MCP server.

## Spec-driven development, planning and agent memory

Closest to dq-design's changes, design decisions, approval guards and AI-steering workflow, and to its "read as little as
possible" goal. Almost all are closed and metered by credits or seats.

- **Factory (Droid)**: closed; free with your own inference, Pro $20, Plus $100 and Max $200 a month, Teams $60 plus $40 a
  seat. Tickets from Linear or Jira become approved Missions and then pull requests, with parallel agents, AutoWiki and
  Agent Readiness.
- **Cognition Devin**: closed; free, $20 and $200 a month, Teams $80 plus $40 a seat. An autonomous ticket-to-pull-request
  engineer in a cloud VM.
- **Warp Factories**: closed; $0 plus usage, Build $20 and Business $50 per user a month. Issues from Linear, Jira, GitHub,
  GitLab or Slack drive fleets of agents that end in reviewed pull requests.
- **Cursor (Anysphere)**: closed; free, $8, $30, $100 and $200 a month, Teams by seat. Rules files, plan mode, cloud agents
  and Bugbot review.
- **Augment Code**: closed; $20 or $100 a month flat for up to 50 seats. A Context Engine indexes the codebase so agents
  spend fewer tokens searching.
- **Sourcegraph**: closed; quote with a reported annual minimum, and Amp billed by usage. Code search and codebase context
  for agents.
- **GitHub Copilot**: closed; $10, $39 and $100 per user a month. Custom instructions, Spaces, a coding agent and code
  review.
- **Qodo, CodeRabbit and Greptile**: closed; per seat plus credits. Repository-aware review checks, with Greptile indexing
  the whole codebase as a graph before reviewing a change.
- **SpecStory**: freemium with a paid cloud. Saves each AI session as Markdown in `.specstory/history/` in the repository,
  the nearest commercial thing to "record what the agent found" as a file in git.
- **SpecFlow.ai and CrewPE**: closed. A paid PRD generator from one-line ideas, and a spec-driven pilot with no published
  price.

## Architecture decision records and enterprise architecture

Decision records are a small commercial niche; most paid products wrap them inside an enterprise-architecture suite.

- **Structurizr server**: closed, annual subscription licence by quote. Architecture decision records with an id, title,
  date and status, tied to a C4 model in workspace DSL files.
- **IcePanel**: closed, per-seat SaaS. A C4 model and architecture decision records in one tool.
- **Decision Studio and Decision Log for Confluence**: closed Atlassian Marketplace apps. A decision register across a
  Confluence site with status, owner, date, supersedes and status history.
- **SAP LeanIX**: closed, quote only (buyer reports range from about $19,000 to $91,000 a year). Architecture decisions and
  fact sheets inside an enterprise-architecture model.
- **Ardoq**: closed, app-based quote with no list price. Enterprise architecture and decision governance.
- **Sparx Enterprise Architect**: closed, perpetual licence with tiers. Requirements, traceability, decision and SysML
  modelling in a file or database.
- **Avolution Abacus, Bizzdesign, Software AG ARIS, MEGA HOPEX, ADOIT**: closed enterprise-architecture suites, quote only,
  with decisions as one artifact type.
- **Confluence and Notion**: closed SaaS, roughly $5–$20 per user a month. Decision logs by template and convention, with no
  checks.

## Requirements-as-code and traceability

The commercial market is deepest here, and it is where the storage model occasionally matches dq-design (files in git)
rather than a SaaS.

- **Jama Connect**: closed, role-based named seats, quote only. Live traceability across requirements, risks and tests.
- **Siemens Polarion ALM**: closed, quote only. ALM, requirements and test traceability, on-premises or SaaS.
- **PTC Codebeamer**: closed, role and usage quote, with a free startup programme. Requirements, risk, test and variant
  traceability.
- **IBM DOORS Next / ELM**: closed, quote only. Classic requirements traceability, on-premises or SaaS.
- **Perforce Helix RM**: closed, quote only. Requirements-to-test traceability.
- **Visure Requirements**: closed, quote only. ISO 29148 requirements and end-to-end traceability.
- **Modern Requirements4DevOps**: closed, per-user editions. Requirements and traceability inside Azure DevOps.
- **SpiraTeam (Inflectra)**: closed, quote only. Requirements and test traceability.
- **Ketryx**: closed, free for pre-market startups and roughly $12,000 a year to start. Overlays Jira and GitHub or GitLab
  with live requirements, risk and test traceability, release gates and approvals.
- **Greenlight Guru and Veeva Vault**: closed QMS, quote only. Regulated traceability and document control.
- **Cameo and MagicDraw (Dassault)**: closed, quote only. SysML requirements traceability.
- **Reqtify and Pure Variants**: closed, quote only. Requirement-to-code-to-test traceability and variant management.
- **LDRA, VectorCAST and Parasoft**: closed, quote only. DO-178 and IEC 62304 traceability from code and tests.
- **TestRail, Xray and qTest**: closed, per user. Test-to-requirement traceability only.

## Adjacent commercial categories

Included because they carry ideas dq-design could borrow, though none models design decisions.

- **Engineering intelligence**: LinearB (about $29–$59 per contributor a month), Jellyfish (quote, about $30,800 for 15
  seats), Faros (quote or about $15 per user a month), Swarmia (about $45 per developer a month), DX, Haystack and Waydev.
  Delivery metrics and AI usage, the nearest commercial analogue to the overview's rollups.
- **Service catalogues and scorecards**: Cortex (reported median about $75,000 a year), OpsLevel (reported median about
  $28,800) and Roadie. "Standards as scorecards" is the nearest commercial analogue to `check --strict`.
- **Code health**: CodeScene (about €18–€27 per active author a month). Deterministic code-health gates and an MCP server
  that gives agents a quality target.
- **Code-coupled docs**: Swimm (quote by lines of code). Documentation linked to code snippets that flags when the snippet
  changes, analogous to code citing design ids.
- **Docs hosting**: Mintlify, GitBook, ReadMe and Read the Docs. Publishing only, with no design model.
- **Agent memory**: Mem0 (open-core, $19 and $249 a month), Zep ($125 and $375 a month), Letta, Pieces and Supermemory.
  SaaS or vector-store memory, the opposite of dq-design's "files in the repository" stance.

## What stands out

- **Storage model is the main dividing line.** Of the commercial products, only SpecStory keeps its primary artifact in the
  repository; Jira, Linear, Kiro, Factory, Jama, Polarion and the rest put the truth in a service or a database. That is the
  incompatibility to test against `TR-D13` and the decisions that keep the tree in git.
- **Approval is usually a workflow state, not an immutability guard.** Factory Missions, Kiro and Ketryx have gates, but the
  summaries showed no check that an approved record cannot be edited in place (`CX-D3`).
- **Traceability is the most commercially mature slice.** Jama, Polarion, Codebeamer, DOORS and Ketryx sell exactly
  requirement-to-code-to-test links, while dq-design's difference is that the same tree also holds decisions and work items.
- **Agent-facing work queues are converging on MCP.** Jira, Linear, GitHub, Plane, OpsLevel and CodeScene publish MCP
  servers; that is the commercial equivalent of dq-design's "one command, low context" goal.
- **Spec-driven tools are the closest workflow neighbours**, but they optimise for producing code from a spec, not for
  ratcheting design consistency across a long-lived repository.

## Not verified

What the reading did not establish: whether each tool truly enforces (rather than documents) immutability; the licence
text of the open-core products; and the figures for the vendors that publish no price. Where sources disagreed, the vendor
page was preferred; for Traycer the P-C18 item (`MI-R22`) is the record, because the sources there disagree on whether the
desktop app became open source. The prices above were read in December 2026 and will drift.

## Progress

The change is worked in passes, so it stays `accepted` until every group below is surveyed or the user drops what is
left. Each pass adds its research items to `Spawned:` and moves the tools from "Not yet surveyed" to "Surveyed".

### Surveyed

First pass, 2026-12-16 (priority subset: the nearest neighbours and the trackers with MCP servers), 11 research items,
all `done`:

- **Jira** (`MI-R27`), **Linear** (`MI-R28`), **GitHub Issues and Projects** (`MI-R29`), from the trackers group.
- **Factory** (`MI-R25`), **Cursor** (`MI-R26`), **SpecStory** (`MI-R24`), from the spec-driven group.
- **Structurizr** (`CX-R7`), **IcePanel** (`CX-R8`), from the decision-records group.
- **Ketryx** (`CS-R8`), from the traceability group.
- **Swimm** (`CS-R9`) and **CodeScene** (`CS-R10`), from the adjacent group.

Second pass, 2026-12-16 (the nearest workflow neighbours, the review tools and the most documented traceability tools),
12 research items, all `done`:

- **Cognition Devin** (`MI-R43`), **Warp Factories** (`MI-R44`), **Augment Code** (`MI-R45`) and **GitHub Copilot**
  (`MI-R47`, instructions, Spaces, custom agents and hooks), from the spec-driven group.
- **Qodo** (`CX-R9`), **CodeRabbit** (`CX-R10`) and **Greptile** (`CX-R11`), from the review tools.
- **Jama Connect** (`CS-R11`), **Siemens Polarion** (`CS-R12`), **PTC Codebeamer** (`CS-R13`), **Reqtify** (`CS-R22`) and
  **pure::variants** (`CS-R23`), from the traceability group.

Third pass, 2026-12-16 (the remaining trackers with requirement links, a decision register, the service-catalogue
scorecards and agent memory), 7 research items, all `done`:

- **GitLab Premium and Ultimate** (`MI-R30`) and **Azure DevOps Boards** (`MI-R31`), from the trackers group.
- **Mem0** (`MI-R50`) and **Zep** (`MI-R51`), the two agent-memory services kept as the contrast to files in the repository.
- **Decision Studio** (`CX-R12`), from the decision-records group.
- **Cortex** (`CX-R23`) and **OpsLevel** (`CX-R24`), from the service catalogues and scorecards.

Limits of the third pass: `CX-R12` is thin, because the Marketplace pricing tab did not load and the listing and vendor
docs say nothing of ids, links or an API. The "reported median" prices for Cortex and OpsLevel quoted above were not on the
pages read. `MI-R31` could not read Azure DevOps's traceability or field-rules pages (404).

Added from the second pass on: each findings file has a "What is unique about it" section straight after "What it is", so that
what sets a product apart is recorded, not only what it shares with dq-design. This is one heading more than the nine
questions of P-C18. The eleven first-pass files were given the same section afterwards, written only from what each file
already recorded, with no new research.

Limits of the second pass: `CS-R13`, `CS-R22` and `CS-R23` are thin. The PTC product pages and help-centre home refused
the fetch tool (HTTP 403) and the Dassault page returned 404, so those three rest on search-result summaries and say so
under "Not verified". `CS-R11` and `CS-R12` have no documentation-site text (Jama's help site returned an empty page;
Polarion's documentation was not reachable from its product pages), so suspect links and baselines rest partly on
summaries and are marked. `MI-R47` did not read how the Copilot cloud agent keeps two sessions apart.


### Recorded, research not started

On 2026-12-16 a research item was recorded for every tool below that was not yet surveyed, one per tool, as `todo` with no findings file. The second and third passes above have since done 19 of them; the rest are still `todo`. Each item went to the subsystem whose ideas it would change: trackers, spec-driven tools and agent memory to `MI-` (`MI-R30` to `MI-R54`); the review tools, decision records, enterprise architecture and service catalogues to `CX-` (`CX-R9` to `CX-R25`); requirements and traceability to `CS-` (`CS-R11` to `CS-R29`); engineering intelligence and docs hosting to `OV-` (`OV-R5` to `OV-R15`). Cameo and MagicDraw share one item. The change stays `accepted` until each item is `done`.

Numbers for any further item continue from `MI-R54`, `CX-R25`, `CS-R29` and `OV-R15`.

### Not yet surveyed (a research item is recorded for each)

- **Trackers:** GitLab Premium/Ultimate, Azure DevOps Boards, YouTrack, Shortcut, Plane, and the one-line group (Asana,
  ClickUp, monday, Height, Notion, Airtable, Wrike, Hive).
- **Spec-driven, planning and memory:** Cognition Devin, Warp Factories, Augment Code, Sourcegraph, GitHub Copilot
  (beyond the coding agent read in `MI-R29`), Qodo, CodeRabbit and Greptile, SpecFlow.ai and CrewPE.
- **Decision records and enterprise architecture:** Decision Studio and Decision Log for Confluence, SAP LeanIX, Ardoq,
  Sparx Enterprise Architect, the enterprise-architecture suites (Avolution Abacus, Bizzdesign, ARIS, MEGA HOPEX,
  ADOIT), Confluence and Notion as decision logs.
- **Requirements and traceability:** Jama Connect, Siemens Polarion, PTC Codebeamer, IBM DOORS Next, Perforce Helix RM,
  Visure, Modern Requirements4DevOps, SpiraTeam, Greenlight Guru and Veeva Vault, Cameo and MagicDraw, Reqtify and Pure
  Variants, LDRA, VectorCAST and Parasoft, TestRail, Xray and qTest.
- **Adjacent:** the engineering-intelligence tools (LinearB, Jellyfish, Faros, Swarmia, DX, Haystack, Waydev), service
  catalogues and scorecards (Cortex, OpsLevel, Roadie), docs hosting (Mintlify, GitBook, ReadMe, Read the Docs) and agent
  memory (Mem0, Zep, Letta, Pieces, Supermemory).

Most of the quote-only suites publish little, so a later pass may record a tool as not researchable (a findings file that
says so, as the template allows) rather than leave it open.

Limits of the first pass: the findings come from public pages read through a fetch tool on 2026-12-16. The Ketryx
documentation site is behind a login, so `CS-R8` rests on marketing pages; several prices were not on the pages read. Each
findings file lists its gaps under "Not verified".

## Questions to settle when accepted

None.
