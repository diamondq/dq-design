# Research ideas to take up later

Ideas from the `P-C18` research that no change has taken up yet, ranked by how well they fit dq-design as it is.
Recorded on 2026-12-09, after `dq-design ready` (`P-C19`) was implemented. This is a scratch list, not a design
document: nothing here is decided, and each idea needs a change (or a question) of its own when it is taken up.

## 1. Suspect citations

- *Research:* `CS-R3` (Doorstop), `CS-R7` (ReqView).
- *Gap:* a done item's `Covers:`, Evidence and Coverage rows name decisions, and nothing notices when one of those
  decisions is edited or superseded afterwards.
- *Idea:* record a fingerprint of the cited decision when the item is finished (Doorstop stores the parent's
  fingerprint on each link; ReqView flags the link when the parent changes), and report the item as suspect when the
  decision no longer matches, until someone re-reads it and clears it.
- *Fits:* the findings fingerprint (`baseline.py`) and the git `HEAD` reads of the approval guard (`CX-D3`) already
  exist.
- *Would change:* a new finding kind under `CX-D1`, off by default, with a `CHANGELOG.md` entry (`TR-D5`).

## 2. `check --fix` for mechanical findings

- *Research:* `MI-R5` (beans), `MI-R8` (git-issues), `MI-R14` (sprint.md), `MI-R3` (Backlog.md), `MI-R4` (taskmd).
- *Gap:* some findings have exactly one right answer (a finished id still in `Blocked By`, `blocked` with an empty
  list, a Coverage row out of step, a duplicate id after a merge), yet a person fixes each by hand. `ready` already
  reports the stale `Blocked By` entries it skips.
- *Idea:* `check --fix` rewrites only those one-answer repairs, names what it changed, offers a `--dry-run` preview,
  and refuses anything ambiguous (cycles, cross-references).
- *Would change:* `TC-D2` (commands write nothing) and `TC-D59` (the command surface); the repairs themselves need a
  decision on which findings qualify.

## 3. A `show <id>` lookup and a reverse "what cites this" view

- *Research:* `MI-R7` (tisket), `MI-R13` (bodega), `MI-R16` (OpenSpec), `CS-R2` (StrictDoc), `CS-R7` (ReqView),
  `MI-R3` (Backlog.md), `MI-R18` (Kiro); `CS-R6` (Sphinx-needs) ideas 2 and 4 use the same data.
- *Gap:* an agent reading one decision greps for it or loads a whole subsystem file. The source scan finds every file
  and line that cites an id, then discards the location.
- *Idea:* `show example-XX-D5 [--field status]` prints one record with its status, the items that cover it and the files and
  tests that cite it. Keeping the scan's locations also gives an "incoming links" list on the rendered copies
  (`OV-D11`) and a finding for an approved decision that nothing implements.
- *Would change:* the command list (`TC-D59`), the JSON key set (`OV-D2`), the source scan (`CS-D8`), and possibly a new
  finding kind.

## 4. A `rejected` status for decisions

- *Research:* `MI-R15` (trackboi), `OV-R1` (Log4brains).
- *Gap:* a decision the user weighed and turned down has no status word, so it is deleted or squeezed into `deferred`
  or `superseded`, and the same idea gets raised again.
- *Idea:* a first-class `rejected` decision kept as a record with its reasons, immutable like an approved one.
- *Would change:* the decision status words (`MI-D3`, `MC-D3`), the approval guard (`CX-D3`) and one overview column.
  The smallest of the five.

## 5. A reciprocal-link finding

- *Research:* `CX-R5` (adrs), `MI-R8` (git-issues), `CS-R6` (Sphinx-needs).
- *Gap:* dq-design relies on paired references (`settles` / `settled by`, `Spawned:` against the questions and
  decisions it names, Coverage against Evidence) but checks only some of the pairs, and does not check that a link
  names the right kind of record.
- *Idea:* warn when A points at B and B has no link back, or when a link targets the wrong kind of thing.
- *Would change:* a new finding kind in `config.py` (`CX-D1`), off by default.

## Left out on purpose

- Agent index in the `llms.txt` style (`MI-R6`) and a context budget on the files agents read (`MI-R21`): `ready
  --next` and `--limit` (`P-C25`, `P-C27`) cover most of the need.
- A `diff` over git refs (`CX-R6`) and a timeline from git (`MI-R4`): larger, and they overlap with `ready --since`.
- Archiving finished changes (`MI-R16`, `MI-R4`): worth doing once the changes folder is unwieldy.
- Test results as recorded facts (`CS-R5`, `CS-R6`): needs a runner or JUnit parsing, which strains `TR-D13`.
- Claim, lease and assignee fields: already rejected in `P-C19`.
