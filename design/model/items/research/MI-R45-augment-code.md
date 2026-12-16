# MI-R45 What dq-design can learn from Augment Code

Findings for `MI-R45`, gathered on 2026-12-16 from Augment's public pages (sources at the end), for `P-C20`. Nothing
here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because the idea in question is how an agent's reading is kept small, which is what `ready --next --ai`
and `show` are for.

## What it is

Augment Code sells a coding agent (the Auggie CLI and IDE extensions) and, since early 2026, the Context Engine on its
own: an index of a codebase that any agent can query through an MCP server. The docs describe it as a way to "Plug
Context Engine into any agent via the Model Context Protocol".

- **Price (pricing page).** Standard "$20/month", "flat, no per-seat charge", with "$20/mo of usage included", up to 50
  seats; Business "$100/month" with "$100/mo of usage included"; Enterprise custom. Usage is "measured in dollars across
  LLMs, Context Engine, and compute", with "a flat 40% fee on LLM usage". The MCP docs put the average cost at "roughly
  $0.03–$0.06 per query", and the product page showed "1,000 free queries during launch".
- **Licence.** Not stated for the Context Engine service. Only "Context Connectors", an SDK library, is described as open
  source.
- **Maturity.** The Context Engine MCP reached general availability on 2026-02-06 per a search result; the changelog
  page itself returned 404 and was not read.
- **Adoption cost for dq-design.** A paid service and a network call, so a dependency to avoid. dq-design would only be
  read by it.

## What is unique about it

- **The product is retrieval, offered to other vendors' agents.** Setup guides cover Claude Code, Codex, Cursor, Zed,
  GitHub Copilot, OpenCode, Kiro, Gemini CLI and others. None of the other tools in this pass sells context to
  competitors' agents.
- **The index covers more than files.** The MCP overview says it indexes "commit history, codebase patterns, external
  sources (docs, tickets), and tribal knowledge".
- **One tool, `codebase-retrieval`.** The server exposes a single retrieval call for the working directory, so the
  schema cost an agent pays is one tool, not a tool family.
- **Measured claims.** Augment states 33% lower spend and 32% fewer tokens against Claude Code on Terminal Bench 2.0, and
  +80% quality for Claude Code with Opus 4.6 over 300 Elasticsearch pull requests. All are Augment's own measurements on
  Augment's own pages.

## What it models

- **Units.** None of its own for design. A Tasklist and a Task Manager exist (pages not read); rules are Markdown files.
- **Ids, statuses, dependencies, approval.** Not described on the pages read.
- **Where the truth lives.** The index is built by an indexer that "runs locally on your machine" and, for the hosted
  server, over "Selected repos' default branches" on Augment's side. Rules are files in the repository.

## How an agent uses it

- **Finding work.** It does not hand out work; it answers a query. The agent decides what to ask.
- **Context cost.** One tool, `codebase-retrieval`. The response size and any per-session figure are not stated. A figure
  on the Context Engine page, "context 2,847 / 32k tokens", is an illustration, not a limit.
- **Rules discovery (CLI page).** Five sources: files passed with `--rule`, `<workspace_root>/.augment/rules/`,
  `~/.augment/rules/`, `AGENTS.md` or `CLAUDE.md`, and `<workspace_root>/.augment-guidelines`. "In each directory, Auggie
  loads `AGENTS.md` if it exists and otherwise `CLAUDE.md`." Subdirectory files load when the agent touches files there.
- **Limits.** User guidelines are limited to 24,576 characters and workspace guidelines plus rules to 49,512 characters
  (IDE guidelines page).

## What it checks, and how

- **Permissions.** The engine "respects access permissions with proof of possession".
- **Code review.** Available on all plans for GitHub pull requests; the pages were not read.
- **Repository integrity.** No link, id, traceability or immutability checks.

## Where it overlaps dq-design

| Concern | Augment | dq-design |
|---|---|---|
| Keep an agent's reading small | indexed retrieval, one tool | `ready --next --ai`, `show --brief` |
| Steering files | `.augment/rules`, `AGENTS.md`, `CLAUDE.md` | `CLAUDE.md`, the skill |
| Size limits on steering | 24,576 and 49,512 characters | none |
| Source of truth | code, history and tickets, indexed | the design tree in git |
| Cost per query | $0.03–$0.06 average | a local command |

## What dq-design could learn

1. **A hard size limit on steering text, stated.** Augment publishes two character limits; dq-design's `dq-design
   skill` output has none. A finding or `--show-config` figure for the size of `CLAUDE.md` plus the skill output would
   change `config.py` (new finding kind) and needs a question on the limit. See also `MI-R43` (16 KiB) and `MI-R47`.
2. **Retrieval over history.** The index includes commit history. `dq-design` already has `last_change` and `blame_times`
   (`git.py`); a `show --history` view of when an id's text last changed would use the same data. New; it would need a
   change.
3. **Publish a token measurement.** Augment backs its claim with a benchmark. dq-design's "read as little as possible"
   goal has no measured figure; a recorded count of what `ready --next --ai` prints against reading the tree would make
   the goal checkable. A candidate for a research item, not a decision.

## What does not fit, and why

- **A semantic or embedding index.** dq-design answers from ids and statuses it parses exactly; an approximate retriever
  would blur what an id means.
- **A hosted index and per-query billing.** A service and a cost; against `TR-D13`'s small dependency stance.
- **The benchmark figures themselves.** Vendor-measured on vendor-chosen tasks.

## Not verified

- Licence, how the index stays fresh, what a `codebase-retrieval` call returns and its size, and the Tasklist, Task
  Manager and code-review pages.
- The changelog page for general availability returned 404. The GA date rests on a search result.
- The two rules pages differ: the CLI page says the search covers "every parent directory", the IDE page says it "stops at
  the workspace root". A third-party page claimed CLAUDE.md outranks AGENTS.md; the official CLI page says the opposite
  and was used.
- Who scored the +80% and +71% results is not stated; the linked benchmark post was not read.

## Sources

- https://docs.augmentcode.com/context-services/overview.md , `/context-services/mcp/overview.md`, `/cli/rules.md`,
  `/setup-augment/guidelines`, `/llms.txt` (2026-12-16)
- https://www.augmentcode.com/product/context-engine-mcp , `/context-engine`, `/pricing` (2026-12-16)
