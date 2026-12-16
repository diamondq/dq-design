# CS-R9 What dq-design can learn from Swimm

Findings for `CS-R9`, gathered on 2026-12-16 from Swimm's documentation and blog (sources at the end), for `P-C20`.
Nothing here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `CS-`, because Swimm is the mirror image of dq-design's citations: documentation that points at code and is
checked when the code moves, where dq-design has code that points at design ids.

## What it is

Swimm is a "code-coupled" documentation tool, with an editor plugin for VS Code and IntelliJ and an optional web app.
Its docs say "Swimm's patented Auto-sync feature" keeps snippets current.

- **Licence and price.** Proprietary in practice; the pages do not say so. `swimm.io/pricing` now shows a "How it works"
  page for a consulting-led offer ("Book a scoping call") with no price list.
- **Maturity.** The auto-sync and continuous-integration posts are from 2021 (the first says the feature "is still under
  heavy development"); the 2026 pages describe a broader product ("Agentic modernization", a "grounding layer"), so the
  docs and the marketing site describe different scopes.
- **Adoption cost for dq-design.** A paid product and a CLI whose setup is by contacting Swimm. It needs a full git clone
  (not a shallow one) and `user.name` and `user.email` set.

## What is unique about it

- **Documentation that points at code and notices when the code moves.** It is the mirror image of dq-design, where code
  points at design ids: a snippet, a smart token (a function name, variable or value) or a path is bound to prose, and a
  path "is tracked when renamed, moved or deleted".
- **Auto-sync in CI.** It "automatically keeps code snippets up to date with routine code changes via your CI", asking
  whether the code moved, the change is trivial or the code vanished; only an impactful change fails the check and marks
  the doc "potentially out of date". Its own blog says the behaviour cannot be fully predicted.
- **Two outcomes for a failure.** Block the pull request, or open an issue to resolve within a time frame; blocking is
  "completely up to you".
- **The CLI never sends code.** "The CLI never sends your code to Swimm's servers."

## What it models

- **Docs in the repository.** "All docs will be saved under the `.swm` folder once the docs are committed", as Markdown
  `.swm/<name>.sw.md`. How a snippet is stored inside the file was not stated.
- **Elements.** A code snippet ("live code"), a smart token (a function name, variable or value; several values can be one
  token), a path (tracked when renamed, moved or deleted), a link to another doc or a playlist, a diagram, an image.
- **Binding.** Not stated as a hash or a content match. The blog says auto-sync uses "line markers, line numbers, token
  references, size of the change, history of the file in version control, and many other things", and relies on git.
- **Statuses.** The pages say "potentially out of date" and "verified"; the labels "synced", "review required" and
  "outdated" were not on them.
- **Absent.** Ids or links to requirements and tickets; doc links are internal.

## How an agent uses it

- **AI features.** An "/ask Swimm" assistant (it analyses the repository first, up to 30 minutes), AI suggestions,
  generating a doc from a pull request or from snippets, and doc rule suggestions.
- **MCP and CLI for agents.** Not on the docs pages. The pricing URL's copy says agents "reach the grounding layer over
  MCP" with examples such as `swimm.impact("HRD-FLG")`; it is marketing copy for the consulting offer, with no tool list.
- **Resolving an out-of-date doc.** A person reselects or accepts a snippet. How an agent would is not stated.
- **Context cost.** Not stated.

## What it checks, and how

- **Auto-sync in CI.** "Automatically keeps code snippets up to date with routine code changes via your CI". If a change is
  "impactful enough that Swimm oversight is needed", the verification check fails and the affected docs are marked as
  potentially out of date. The questions it asks: did the code just move, is the change trivial (a rename), did the code
  vanish. No threshold is published, and the blog says its behaviour cannot be fully predicted.
- **How strict.** The check exits non-zero with output. Blocking the pull request is recommended but optional ("we leave
  that completely up to you"); the other option is to open an issue to resolve within a time frame, through a webhook.
  It also runs in a pre-commit hook.
- **Providers.** A GitHub App for GitHub.com and a CLI for GitHub Enterprise, GitLab, Bitbucket and Bamboo; "the CLI never
  sends your code to Swimm's servers".
- **Not stated.** The name of the verify command, its flags and exit codes, and pull request comments.

## Where it overlaps dq-design

| Concern | Swimm | dq-design |
|---|---|---|
| Link from prose to code | snippet, smart token, path | the manual's `covers` comment (`CS-`) |
| Link from code to prose | none | code and tests cite ids (`CS-D8`) |
| Detect drift | auto-sync and a verification check | `check --strict`; evidence paths (`CS-`) |
| Block the change | optional, in CI | the findings ratchet (`CR-`) |
| Fix drift | auto-sync, else a person reselects | a person edits |
| Where docs live | `.swm/*.sw.md` | `design/` and `docs/` |

## What dq-design could learn

1. **A manual page pinned to the code it describes.** dq-design's manual pages say what they cover with an id comment.
   Swimm binds prose to a snippet and a path and flags it when the snippet changes. An evidence or manual link that names a
   file path could be reported when that path changed in git since the page was last edited (`last_change` already exists
   in `git.py`). It would add a finding kind in `[checks] manual` (`CS-`); this is the "freshness check on a manual
   coverage claim" already noted in `CS-R1`, so it would be a candidate for the same change, not a new one.
2. **Paths that follow a rename.** Swimm tracks a path when renamed or moved. A rename recorded in git
   (`git log --follow`) could fix an evidence path automatically, or at least make the finding say "moved to". It would
   change the evidence-path check and a possible `--fix`; a change would be needed.
3. **Two outcomes for a failure.** Block the merge, or open an issue to resolve within a period. dq-design has the ratchet
   for the first; the second has no counterpart and is only a convention.

## What does not fit, and why

- **Automatic sync of text.** Rewriting prose from a code diff is guesswork and its own docs say it cannot predict the
  result; dq-design never edits an approved decision, and a docs sync that edits would meet that rule.
- **A patented, closed algorithm and a full clone requirement.** The first cannot be borrowed; the second conflicts with
  checks that run in shallow CI clones.
- **A server and an editor plugin.**

## Not verified

- Price, licence, the binding mechanism, status names, the significance threshold, the verify command and flags, pull
  request comments, MCP tools, and the pages for the GitHub App, Doc Rules and security.
- The blog posts are from 2021 and the docs site is current, so the algorithm description may be out of date.

## Sources

- https://docs.swimm.io/features/keep-docs-updated-with-auto-sync, `/new-to-swimm/benefits-of-code-coupled-documentation`,
  `/continuous-integration/`, `/continuous-integration/swimm-cli/`, `/swimm-ai/`, `/features/commit-docs-to-repository/`,
  `/getting-started-guide/creating-a-doc/` (2026-12-16)
- https://swimm.io/blog/how-does-swimm-s-auto-sync-feature-work/ (2021-12-30) and
  https://swimm.io/blog/continuous-documentation-through-continuous-integration-with-swimm (2021-10-12), read 2026-12-16
- https://swimm.io/pricing (2026-12-16; a consulting offer page, not a price list)
