# P-C79 Show follows a decision to what it modifies

Summary: P-C79 Status: done Scope: TC Desc: `show` prints a decision's `modifies` targets after it, following every chain, so an agent that opens a decision written as a change to older ones also reads the parts of those that still stand.

- *Created:* 2026-12-16
- *Spawned:* `TC-D82`, `TC-I68`
- *Outcome:* `dq-design show` follows a decision back to the decisions it `modifies` (`TC-D82`, `TC-I68`), printed in full under `modified by <id>`, every chain to its end.

Raised by the user on 2026-12-16, while trying `dq-design show` on an overview item about the `AI Guidance:` line of
`ready` (the item and its decision were uncommitted work of another session when this was recorded, so their ids are not
cited). The output printed the item and the decision that covers it, which modifies `OV-D29`, `OV-D44` and `TC-D78`, but
not those three. That decision cannot be read alone: it says "the rest of the order is that of `OV-D44`", orders waiting
items by "the order of `OV-D29`" and "replaces (2) of `TC-D78`". The item says its other lines are "as in `OV-D44` and
`OV-D45`". An agent that implements the item from the `show` output has to guess at everything the new decision leaves
unchanged.

Why it is missing. `TC-D77` (3) follows a decision only forward, to the decisions that supersede it or are `modified
by` it, so that an agent never reads text that has since changed. It does not follow the other direction, from a
decision to the older ones it `modifies`. Those are the decisions whose unchanged parts the new one depends on. `TC-D77`
(3) also says "Ordinary citations in the text are not followed", which stays: a `modifies` id in the tag is the author
saying the decision does not stand alone, a citation in the text is not.

Proposed:

- A decision with `modifies` ids in its tag also prints each of those decisions, in full, after it, headed
  `modified by <id>` (the same style as `covered by` and `supersedes`). A record that is followed to is followed on in
  the same way, in both directions: forward to what supersedes it or modifies it, and back to what it modifies. Every
  chain is followed to its end, however long. Each id prints once and a cycle stops where it comes back, as in `TC-D77`
  (3). A cut at a fixed number of steps is not made: the reader would take where the output stops for the end of the
  chain, and it is better that the output is long than that the agent loses the thread.
- `--no-follow` stops it with the rest. `--brief` prints the bases as it prints every followed record. `--json` carries
  the new records with the new `why`.
- For an implementation item that covers a decision with `modifies` ids, the chain is item, decision, bases. The
  example above prints the item, its decision, then `OV-D29`, `OV-D44` and `TC-D78`.
- Plain citations in a decision's text (`OV-D31` and `OV-D45` in that decision) are still not followed.
- `show` is the only place that changes. `ready --ai --next` keeps its hint `read it with: dq-design show <id>`, and the
  bases come through `show`.
- `docs/` and `src/dq_design/skill/references/conventions.md` ("Reading one id (`show`)") say it.
- A new decision modifies `TC-D77` and the user approves it (`TC-D77` is approved, so a decision, not an edit).
- The change is of output, so it goes in `CHANGELOG.md` (`TR-D5`), and `measure` is run to see what the longer output
  does to the "implement one item" scenario of `P-C75`.

## Questions to settle when accepted

None. The four questions of the first draft were settled with the user before this was recorded: every `modifies` chain
is followed to its end, the bases print in full, and `show` is the only place that changes. The question of whether the
header should say how a decision changes its base was dropped, because the tag does not record that.
