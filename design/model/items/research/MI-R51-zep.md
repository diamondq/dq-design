# MI-R51 What dq-design can learn from Zep

Findings for `MI-R51`, gathered on 2026-12-16 from Zep's documentation and the Graphiti repository (sources at the end),
for `P-C20`. Nothing here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because Zep is the second contrast to dq-design on where recorded knowledge lives, and its dated facts
bear on how a superseded record is shown.

## What it is

Zep is "the unified context layer for enterprise data", described as "temporal Context Graphs", from Zep Software, Inc.
(founded 2023 per its page metadata). Graphiti, its open-source framework, is "an open-source Python framework for building
and querying temporal context graphs".

- **Licence and maturity.** Graphiti is Apache-2.0, with about 33.6k stars, 282 open issues and 1,143 commits in one
  snapshot; the latest release was not shown. Zep's own licence is not stated, and a Community Edition is not mentioned; Zep
  lists only Cloud, Cloud with your own keys, and Bring Your Own Cloud. Graphiti is "self-hosted only".
- **Price (pricing page).** Free: 10,000 credits a month. Flex: $125 a month, 50,000 credits, 600 requests a minute, 5
  projects. Flex Plus: $375 a month, 200,000 credits, 1,000 requests a minute, 10 projects. Enterprise: custom. "Save 17%"
  annually. Memory retrieval and storage cost 0 credits; an episode of up to 350 bytes costs 1 credit and each further 350
  bytes another.
- **Storage.** "Konig, Zep's graph database service" for Zep Cloud. Graphiti uses a backend you supply: Neo4j, FalkorDB, Amazon
  Neptune or an embedded one.
- **Adoption cost for dq-design.** A service or a graph database. It is against `TR-D13` and the files-in-git stance.

## What is unique about it

- **Two timelines on every fact.** A fact has `valid_at` and `invalid_at` ("when Zep infers the fact became valid" and "stopped
  being valid") and `created_at` and `expired_at` (when Zep recorded and invalidated it). The README: "Explicit bi-temporal
  tracking with automatic fact invalidation."
- **Old facts are invalidated, not deleted.** "Old facts are invalidated — not deleted"; a new fact that contradicts an old
  one makes Zep attempt "to invalidate the fact that Kendra loves Adidas shoes and creates two new facts".
- **Every fact traces to its source.** "Every entity and relationship traces back to the episodes (raw data) that produced
  it", and an episode is stored "verbatim alongside the entities, edges, and summaries it derives".
- **A user graph per person and shared graphs.** Plus custom entity and edge types as Pydantic models (10 on Flex, 20 on Flex
  Plus).
- **A context block as the retrieval unit.** Retrieval returns a block of facts with their date ranges, for example `FACT (Date
  range: 2024-11-14 02:03:58+00:00 - present)`, assembled from "the four most recent messages".

## What it models

- **Units.** Episodes (raw messages, text or JSON), entities (nodes), facts (edges, triplets with validity windows), threads,
  users, observations (on higher plans), thread summaries.
- **Ids.** UUIDs for graphs, edges, episodes and users.
- **Statuses.** A fact is current or invalidated, by its dates.
- **Dependencies.** Edges between entities; nothing like blockers.
- **Approval and immutability.** Not stated; an episode is stored verbatim, and a fact is deleted by deleting its edge.
- **Where the truth lives.** The graph database; facts "do not establish that the source content or the derived fact is true".

## How an agent uses it

- **Context MCP server** at `https://api.getzep.com/mcp`, OAuth 2.1 with PKCE and short-lived tokens. Tools: `search_graph`
  (scopes auto, observations, thread summaries, episodes, nodes, edges, with metadata filters), `get_user_summary`,
  `get_subgraph`, `get_node_neighbors`, `list_episodes`, `add_memory` and variants for shared graphs.
- **Graphiti's reference MCP server** is a different thing: "no authentication, no authorization, and no prompt-injection
  protection".
- **Told what to remember.** By instructions to the agent (an example: set `metadata.scope` to `global` "only when the user
  says that the preference applies to all apps") and, on Flex Plus, custom extraction instructions.
- **Context cost.** The size of a context block is not stated. Latency claims ("sub-200ms performance at scale") are the
  vendor's, with no method given.
- **Claiming and finishing.** Not applicable.

## What it checks, and how

- Contradiction handling is automatic and model-driven ("attempts"), needing structured-output LLMs. No approval step and no
  link integrity. Benchmarks: none found on the pages read; a paper is linked (arXiv 2501.13956, not read), and an analyst quote
  on the pricing page is not a measurement.

## Where it overlaps dq-design

| Concern | Zep | dq-design |
|---|---|---|
| Supersede, keep the old | fact invalidated with dates | `superseded by`, never deleted (`CX-D24`) |
| When a record was valid | `valid_at` and `invalid_at` | approval date; git history |
| Where a record came from | links to its source episode | citations and git blame |
| Storage | graph database | files in git |
| Review before it persists | none | the diff; approval for decisions (`CX-D3`) |
| Reading back | context block with date ranges | `ready`, `show` |

## What dq-design could learn

1. **Show a superseded decision with the dates it held.** The fact line carries a date range ending in "present". A `show`
   of a superseded decision could print "approved DATE, superseded DATE by ID", from the status tag and `git log`
   (`last_change` in `git.py`). It would change `show` output; the data exists. A candidate for the lineage page already noted
   in `CX-R3`.
2. **Keep the raw source next to the derived record.** Episodes are stored verbatim beside what was derived from them. The
   dq-design analogue is the research findings file beside the decision it informed: already how the tree is laid out.
3. **Say what a date does not prove.** Zep states its validity fields "do not establish that the source content ... is true".
   An approval date records when the user decided, not that the decision is right; a line in the conventions would say so.
   Documentation only.

## What does not fit, and why

- **A model that infers validity.** Dates inferred by an LLM from episode text; dq-design takes the date the user approved.
- **A graph database and a hosted service.** A service, a cost and a dependency (`TR-D13`).
- **Credit billing per byte ingested.** Hosted-product mechanics.

## Not verified

- Zep's licence, the Community Edition's fate, Graphiti's latest release, the size of a context block, the benchmark paper,
  custom entity types page, and the SDK reference for threads and users. Mem0 and Letta were not read here, so nothing is
  claimed about how Zep compares with them.
- Pages were read as model-extracted summaries in part. All claims are Zep's own.

## Sources

- https://help.getzep.com/ , `/llms.txt`, `/graphiti/getting-started/overview`, `/v4/facts.md`, `/v4/episodes.md`,
  `/v4/context-mcp-server.md`, `/v4/context-types.md`, `/v4/docs/build-with-context/retrieve/llms.txt` (2026-12-16)
- https://www.getzep.com/pricing/ , https://github.com/getzep/graphiti (2026-12-16)
