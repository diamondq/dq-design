# MI-R50 What dq-design can learn from Mem0

Findings for `MI-R50`, gathered on 2026-12-16 from Mem0's documentation and repository (sources at the end), for `P-C20`.
Nothing here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because Mem0 is the opposite pole to dq-design on where an agent's recorded knowledge lives: facts
extracted automatically into a service, instead of notes and items written to files.

## What it is

Mem0 ("mem-zero") "enhances AI assistants and agents with an intelligent memory layer". It has a hosted Platform and a
self-hosted open-source library with one model.

- **Licence.** The repository is "Apache 2.0". The hosted platform's terms were not on the pages read.
- **Maturity.** About 70.6k stars, 8.4k forks, 649 open issues and 2,689 commits in one snapshot; the README cites a paper
  (arXiv 2504.19413). The newest tagged SDK releases were dated "25 Sep" with no year in the page text.
- **Price.** Free plan with "unlimited end users": for the first 30 days 10,000 adds and 1,000 retrievals a month with model
  calls included, then 50,000 adds and 10,000 retrievals with your own LLM key, with usage billing past limits. Custom plan by
  volume, with graph memory, user profiles, "Dream" consolidation, SSO and on-premises deployment. The older Starter, Growth and
  Pro plans "are no longer sold to new accounts"; no prices were on the pages read. With your own key, adds cost "about
  $3.55 to $5.34 per 1,000".
- **Adoption cost for dq-design.** A service, or a vector store and an LLM to run yourself. It is against `TR-D13` and the
  files-in-git stance.

## What is unique about it

- **Memory written by an LLM on every add.** "Mem0 checks related existing memories so it can avoid storing the same fact
  again"; a single LLM pass extracts facts, and with `infer=False` it "stores your payload exactly as provided, so duplicates
  can land".
- **Add-only, with a background clean-up.** The default path produces "ADD-only facts". A separate "Dream" feature marks "an
  older fact as outdated when a newer one contradicts it" and merges duplicates, and "Nothing Dream does is destructive.
  Superseded and merged memories are retained, never erased."
- **Scope per speaker.** Records carry `user_id`, `agent_id`, `app_id` and `run_id`, and "each extracted fact is attributed to
  whoever stated it, so a record carries user_id or agent_id, not both".
- **A hosted memory server for agents.** `https://mcp.mem0.ai/mcp` gives an agent tools to save, search, update and delete
  memories, "so it can decide for itself when to save something, look something up, or update what it already knows". An
  OpenMemory variant is "a persistent MCP AI memory layer that works with Cursor, VS Code, Claude".
- **A measured claim, with a caveat.** Mem0 reports LoCoMo 92.5, LongMemEval 94.4 and BEAM scores, "all measured by Mem0 on
  Mem0's managed platform", with "a ±1 point confidence interval due to judge inconsistency"; the evaluation framework is open
  source. Its weakest category is knowledge update (93.6), which it attributes to the add-only design.

## What it models

- **Units.** A memory: text, an embedding, metadata (timestamps, hash, categories, `attributed_to`), a `memory_id`, optional
  `expiration_date`. Temporal types listed are event, state, plan, preference, relationship and absence.
- **Statuses.** None beyond expired (hidden from search unless asked for).
- **Dependencies.** A graph of linked entities, on all plans per one page and Custom only per the pricing page; the pages
  disagree.
- **Change record.** A per-memory history of `ADD`, `UPDATE` and `DELETE` events with old and new text.
- **Approval and immutability.** A flag `immutable` marks memories that "must be deleted and re-added instead of updated"; how
  a memory gets the flag, and any approval before a memory is saved, are not stated.
- **Where the truth lives.** A SQL store for facts and metadata, a vector store for embeddings and an entity store; "memories
  you store this way live in your Mem0 account, not on your computer". Region: not stated.

## How an agent uses it

- **Tools (hosted MCP).** `add_memory`, `search_memories`, `get_memories`, `get_memory`, `update_memory`, `delete_memory`,
  `delete_all_memories`, `delete_entities`, `list_entities`, `list_events`, `get_event_status`. An add is asynchronous: it
  returns `PENDING` with an event id.
- **Finding relevant memory.** Search returns memory documents with vectors, metadata and timestamps, with `top_k`, a
  threshold and an optional rerank. The evaluation page states "under 7,000 tokens per retrieval call" for its benchmark
  setting; a default per-search figure is not stated.
- **Told what to save.** By guidance ("Call add only for information worth reusing later") and custom instructions on the
  platform (not read). The agent decides.
- **Claiming and finishing.** Not applicable.

## What it checks, and how

- Deduplication by hash and context lookup; contradiction handled by keeping both until Dream supersedes; no approval step; no
  link integrity or traceability. Quality is a benchmark, not a check.

## Where it overlaps dq-design

| Concern | Mem0 | dq-design |
|---|---|---|
| What was found while working | auto-extracted memories | a `Known gaps` entry or a recorded change by the agent (`MI-D6`) |
| Storage | SQL, vector and entity stores | files in git |
| Review before it persists | none | the diff, and approval for decisions (`CX-D3`) |
| History of a record | per-memory event history | git history |
| Superseding | Dream marks a fact outdated | `superseded by` (`CX-D24`) |
| Scope of a record | user, agent, app, run | layer and subsystem |
| Reading back | search, a token budget | `ready`, `show` |

## What dq-design could learn

1. **Keep the old, mark it superseded.** Dream retains superseded memories rather than erasing them, the same principle as
   dq-design's rule that a decision is superseded and never deleted (`CX-D3`, `CX-D24`). It confirms the rule for a record an
   agent wrote itself.
2. **Record who said it.** Each fact is attributed to the speaker. A note or item an agent writes could carry which session or
   agent wrote it; today git author and commit message are the only trace. Would be a field or a convention in `Known gaps`
   (`MI-D6`); a question would be needed.
3. **An expiry on a note.** An optional `expiration_date` hides stale memory from search. A `Known gaps` entry or a proposal
   with a review-by date would let `ready` report overdue ones. New; low value until notes grow.
4. **Publish the token budget of a read.** Mem0 states "under 7,000 tokens per retrieval call" for its benchmark. dq-design's
   `measure` reports what an agent reads; the same number could be recorded against `ready --next --ai` (see `MI-R45`).

## What does not fit, and why

- **LLM-extracted memory.** Not reviewable in a diff, can store a wrong fact with no check, and dq-design keeps only what an
  agent chose to write down and a person can approve.
- **A hosted store and a vector index.** A service, a cost and an LLM dependency (`TR-D13`).
- **Scoring on a recall benchmark.** Measures conversation recall, not design consistency.

## Not verified

- The hosted platform's terms, paid prices, region, how a memory gets the `immutable` flag, custom instructions, advanced
  retrieval and the hosted default `top_k`, and OpenMemory's licence and tools. Zep and Letta were not read here (`MI-R51`,
  `MI-R52`).
- Some pages were model-extracted summaries. The pages disagree on graph memory: the pricing page lists it under Custom, the
  features page under all plans, and one page says the open-source library has none. All benchmark numbers are Mem0's own;
  no independent evaluation was found.

## Sources

- https://docs.mem0.ai/ , `/llms.txt`, `/core-concepts/how-it-works`, `/core-concepts/memory-operations/add`, `/update`,
  `/delete`, `/search`, `/core-concepts/memory-evaluation`, `/platform/mem0-mcp`, `/platform/features/dream`,
  `/platform/features/graph-memory`, `/platform/features/entity-scoped-memory`, `/platform/pricing`,
  `/api-reference/memory/history-memory` (2026-12-16)
- https://mem0.ai/pricing , https://mem0.ai/openmemory , https://github.com/mem0ai/mem0 and its releases page (2026-12-16)
