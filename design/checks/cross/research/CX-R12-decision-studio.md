# CX-R12 What dq-design can learn from Decision Studio

Findings for `CX-R12`, gathered on 2026-12-16 from the Atlassian Marketplace listing and the vendor's documentation
(sources at the end), for `P-C20`. Nothing here is decided: each idea is only a candidate, and none has become a change.
The listing is thin and its pricing tab did not load, so this file is short and says so.

Subsystem: `CX-`, because what the app offers is a decision record with a status, and a register that lists records, which is
the cross-file side of decisions.

## What it is

"Decision Studio: Architecture Decision Records (ADR)" is a Confluence Cloud app by SprintEstimate Space. It "adds
structured Architecture Decision Records (ADRs) to Confluence: what was decided, why, and the consequences". It runs on
Atlassian Forge.

- **Price.** The pricing tab did not load ("We're unable to load the pricing calculator"). The listing says "License type:
  Commercial", "Paid via Atlassian" and "Try it free"; the docs name Free and Pro tiers without figures.
- **Maturity.** Version 4.1.0, released 2026-11-30; "Partner Supported"; "No reviews yet"; install count not stated; "not
  part of the Marketplace Bug Bounty program". The docs and privacy pages sit on a different company's domain, and the
  relationship was not verified.
- **Adoption cost for dq-design.** None; Confluence Cloud only, with no export or API mentioned.

## What is unique about it

- **A fixed ADR shape inside Confluence.** A record has a colour-coded status ("proposed, accepted, superseded or
  deprecated"), a title, an optional owner and date, and Context, Decision and Consequences sections in Markdown with a live
  preview.
- **A register that reads, not stores.** The Decision Log macro lists records "by status, owner and date" across spaces,
  "reads pages as the viewer ... and nothing is stored".
- **Plain-English drafting on the paid tier.** "AI drafting": describe the decision in a sentence and the app generates the
  record; "only that prompt leaves Atlassian".

## What it models

- **Units.** One decision record per macro on a Confluence page; a log macro that aggregates them.
- **Fields.** Status (four values), title, optional owner, optional date, three text sections.
- **Ids, supersedes and superseded-by links, related records, tags, status history, locking after approval:** not stated.
- **Where the truth lives.** On the Confluence page (the macro), with nothing stored by the log macro; other storage is not
  stated.
- **Limits.** Free lists "the first 5 decisions"; Pro "up to 500".

## How an agent uses it

Not stated: no REST API, Rovo tool, MCP server or export appears on either page. The only AI feature is the drafting
button in the editor.

## What it checks, and how

Not stated. The only constraint described is that the status is chosen from four values and the date is optional. No
required fields, approval flow, reminders or review dates.

## Where it overlaps dq-design

| Concern | Decision Studio | dq-design |
|---|---|---|
| Decision record | macro with three sections | an entry in `design.md` (`CX-D3`) |
| Status | four values | status tags, default words (`CX-D3`) |
| Superseded link | not stated | `superseded by` and `cites-superseded` (`CX-D24`) |
| Register | log macro, filtered by status, owner, date | overview pages (`OV-D1`) |
| Owner and date | optional fields | a date on approval; no owner field |
| Immutability | not stated | approval guard (`CX-D3`) |

## What dq-design could learn

1. **An optional owner on a decision.** The app carries an owner next to the date. dq-design records who approved only
   through git history. An optional owner field would change the decision grammar (`MI-D5` is the nearest decision on
   the hard-coded grammar) and need a question; low value for a one-owner project.
2. **A register filtered by status, owner and date.** `STATUS.md` and the HTML overview list decisions by subsystem and
   status; a filtered view by date range could be an output option. A presentation only, in `output/`.

## What does not fit, and why

- **Records inside wiki pages.** The record is a macro on a page; dq-design's record is a file in git.
- **A free tier that lists five decisions.** A pricing device.
- **AI drafting of a decision.** dq-design does not let an agent decide what a decision says; it may only propose.

## Not verified

- Price, install count, reviews, whether records have ids or supersession links, whether anything is stored beyond the
  Confluence page, any API, and the relationship between the vendor and the company hosting the docs.
- Both pages were read as model-extracted summaries, so quotes are paraphrase-level. Two other apps in the search results
  (Decisions Helper for Confluence, Simple Decision Log) were not read; `CX-R13` covers a Decision Log app.

## Sources

- https://marketplace.atlassian.com/apps/4252039788/decision-studio-architecture-decision-records-adr (overview and pricing
  tabs, 2026-12-16; the pricing tab did not load)
- https://legal.syncerp.work/decisionstudio/docs (2026-12-16)
