# Research ideas to take up later

Ideas from the `P-C18` research that no change has taken up yet, ranked by how well they fit dq-design as it is.
Recorded on 2026-12-09, after `dq-design ready` (`P-C19`) was implemented. This is a scratch list, not a design
document: nothing here is decided, and each idea needs a change (or a question) of its own when it is taken up.

## 1. Suspect citations

- *Research:* `CS-R3` (Doorstop), `CS-R7` (ReqView).
- *Gap:* a done item's `Covers:`, Evidence and Coverage rows name decisions, and nothing notices when one of those
  decisions is edited afterwards. (Checked 2026-12-16: the superseded case is already covered. `covers-superseded`,
  `covers-unknown`, `done-covers-proposed` and `done-open-question` in `cross.py` check a `Covers:` line, and
  `coverage-unknown` and `coverage-mismatch` check the Coverage rows. What is left is an edit to a decision that is
  still live, which the approval guard (`CX-D3`) stops only for an approved decision, and only without the user's
  override. Whether `modified by` should also make a covering item suspect is part of the same question.)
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
- *Done since this was written:* `dq-design show <id>...` (`P-C73`, `TC-D77`, `TC-I63`; `P-C79`, `TC-D82`) prints the
  definition of each id with `--brief`, `--json` and `--no-follow`. It follows forward only: the decisions an item
  covers, what supersedes or modifies a decision, and the decisions a decision modifies. For an item it also prints the
  Coverage rows of the decisions it covers.
- *Gap that remains (checked 2026-12-16):* `show` reads the model only and never runs the source scan, so it has no
  reverse view.
  - Printing a decision does not say which items cover it (`cross.py` builds `covered_by` while checking, and it is not
    kept in the model), nor print its Coverage row.
  - It does not say which files and tests cite it. The scan's `refs` do keep the file, line and text of every citation
    (so the old note that it discards the location is wrong), but only `check_source` uses them.
  - There is no `--field`, which `ready --field` has, so a script that wants one value still reads the whole record.
  - The rendered copies (`OV-D11`) have an anchor on each definition but no list of what cites it.
  - An approved decision that nothing implements is largely caught by `coverage-missing` and `coverage-tests`. What no
    check does is ask that code or a test cite it, since a Coverage row may say `none, no code: <reason>` on purpose.
- *Idea:* give `show` an opt-in reverse section (`--cited-by`, so the default output stays small, `P-C75`) listing the
  covering items, the Coverage row and the citing files and lines, and add `--field`. Keeping `covered_by` and the
  scan's locations in the model also gives an "incoming links" list on the rendered copies.
- *Would change:* the `show` decisions (`TC-D77`, `TC-D82`, modified in the same way), the JSON key set (`OV-D2`), the
  cost of `show`, which would then run the source scan (`CS-D8`), and perhaps a finding for a decision with no
  citation in code. The scan's cost on a large repository needs measuring (`measure`, `P-C75`).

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
- Claim, lease and assignee fields in the files: rejected in `P-C19`. A claim made through a git ref instead of a
  field is recorded as `P-C80`.
