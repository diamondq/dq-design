# CS-R8 What dq-design can learn from Ketryx

Findings for `CS-R8`, gathered on 2026-12-16 from Ketryx's public pages (sources at the end), for `P-C20`. Nothing here
is decided: each idea is only a candidate, and none has become a change.

Subsystem: `CS-`, because Ketryx sells live traceability from requirements to code and tests, with release gates and
approvals as the enforcement; the traceability side is the closer one, over approval (`CX-`).

The documentation site was not readable: `docs.ketryx.com` redirects to a login. Everything below comes from marketing
pages and one blog post, so most mechanics are unverified.

## What it is

Ketryx's tagline is "AI-native compliance for regulated products". It overlays Jira and git hosts (the 2.6 post names
GitHub, GitLab and Bitbucket; a help title mentions Azure DevOps) to turn them into a validated platform for medical
device development.

- **Licence and price.** Not stated on the pages read; the pricing page was not fetched.
- **Maturity.** The newest post read, "Ketryx 2.6", is dated 2024-03-29. No current release or app version was stated.
- **Adoption cost for dq-design.** A hosted service and a Jira connector; not adoptable.

## What is unique about it

- **An overlay, not a replacement.** "Requirements and architecture live in Jira or other tools, while your software
  detailed design and automated tests live in your Git repository"; Ketryx adds the validated record on top.
- **Approval rules per document type.** "How many approvals each document needs, and from whom, depending on the type of
  document", for example a policy needing 10 approvers in a set order.
- **Release gating on traceability.** "Approvers can now gate releases until all pull requests have been tied to the
  appropriate Jira items", and "the system will block approvals unless the required documents are in place".
- **Tests found by a tag in code,** with a live matrix claimed to have "no coverage gaps", and AI-drafted requirements
  that are "human reviewed and approved through a Part 11-compliant workflow".

## What it models

- **Items.** Requirements (a Jira issue type "Requirement"), specifications, tests (cases and executions), risks,
  configuration items (made from tagged tests in code), documents (document typing from an EDMS), and, from help titles,
  change requests, CAPAs, anomalies and complaints.
- **Where things live.** "Requirements and architecture live in Jira or other tools, while your software detailed
  design and automated tests live in your Git repository."
- **Controlled records.** Ketryx adds a comment to the Jira issue "with a link to the effective controlled record in
  Ketryx". The definition of controlled against uncontrolled was not given.
- **Statuses.** A requirement moves to Closed "after all approval rules have been passed" and otherwise follows its Jira
  status.
- **Versions and history.** "Track changes between versions" and "a full history of changes".

## How an agent uses it

- **MCP.** "Real-time compliance context embedded directly into your IDE and LLM via MCP", with which an agent can "query
  and create requirements". Transport, authentication and tool list were not stated.
- **AI drafting.** It drafts requirements, test cases and specifications from a prompt; "every AI-generated item is human
  reviewed and approved through a Part 11-compliant workflow".
- **Claim and finish.** Not described: work stays in Jira.

## What it checks, and how

- **Approval rules per document type.** "How many approvals each document needs, and from whom, depending on the type of
  document"; the post's example is a policy needing 10 approvers in a set order. Approver groups can include the item
  assignee, product managers, R&D leads and quality managers.
- **Release gating.** "Approvers can now gate releases until all pull requests have been tied to the appropriate Jira
  items and the corresponding version", and "the system will block approvals unless the required documents are in place".
- **Traceability from code.** It "automatically identifies test cases in your code base with the required tag"; the tag
  syntax is not shown. Pull requests are tied to Jira items. A traceability matrix is claimed to be live with "no
  coverage gaps". Reports are pushed through an open API, and an SPDX bill of materials is shown with its transitive
  dependencies and vulnerabilities.
- **Not stated.** Whether an approved item is frozen and what happens when it changes after approval, how test results
  reach it from CI, and the validators and CI steps. An "Enforcement" page exists and was not read.

## Where it overlaps dq-design

| Concern | Ketryx | dq-design |
|---|---|---|
| Requirement to code and test | live matrix, tag in code | `Covers:`, citations, test names (`CS-D8`) |
| Approval | per-type rules, who and how many | `approved DATE`, the user only (`CX-D3`) |
| Approved is frozen | not stated | the approval guard (`CX-D3`) |
| Release gate | block until every pull request is tied to an item | `build --strict` and the baseline ratchet (`CR-`) |
| Report of coverage | matrix, SPDX | `STATUS.md`, Coverage tables (`OV-D1`) |
| Source of truth | Jira plus git, Ketryx record | the tree in git |

## What dq-design could learn

1. **A gate on the unlinked change.** The release check is "every pull request is tied to an item". dq-design can already
   fail a code or test that cites a missing decision (`CS-D8`); the reverse, a commit range that touches code citing no
   id, is not a check. A report of changed source files whose symbols cite nothing, over a git range, would cover it. It
   would add a finding kind (`config.py`) and a `check --since <ref>` option; a change would be needed.
2. **Approval rules as data.** A rule that says how many approvals, and from whom, a kind of record needs is a setting. In
   dq-design the answer is always one, the user, and not configurable (`CX-D3`); a regulated project might need two
   names. A `[approval] approvers` setting would be the mechanism, and a question would be needed first.
3. **Tests found by a tag.** Finding tests by the required tag is what dq-design does by name (`<prefix>_d<n>_*`); the
   idea that a project can choose the tag already exists in the default pattern and the language adapters.
4. **A controlled record, linked back.** Putting a comment with the link on the tracker item is the one-way projection
   already noted in `MI-R19`.

## What does not fit, and why

- **Electronic signatures and Part 11.** A regulatory product, with signature mechanics the pages do not describe.
- **A hosted record of truth next to the repository.** The opposite of files in git.
- **AI-drafted requirements approved in a workflow.** dq-design never lets an agent approve anything.

## Not verified

- Pricing, licence, current version, how a record is frozen and re-approved, how a release candidate works, CI and test
  result ingestion, tag syntax and the MCP surface.
- The docs site and the help articles were not readable, so every mechanism above is the marketing description.
- Apart from the blog's date (2024), the pages carry no dates, so the features may have changed.

## Sources

- https://www.ketryx.com/blog/ketryx-2-6 (2024-03-29, read 2026-12-16)
- https://www.ketryx.com/capabilities/traceability and `/capabilities/requirements-management` (2026-12-16)
- https://llm.ketryx.com/support/index.html (article titles only, 2026-12-16)
- https://docs.ketryx.com/ (redirected to a login; not read)
