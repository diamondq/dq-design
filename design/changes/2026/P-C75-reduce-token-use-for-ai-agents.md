# P-C75 Reduce the tokens an AI agent spends using dq-design

Summary: P-C75 Status: open Scope: project Desc: find out where an AI agent's tokens go when it works with a dq-design tree (the guides and skill text, command output, the design files it reads), then cut the largest sources without losing what the agent needs to act correctly.

- *Created:* 2026-12-15
- *Spawned:* TC-R3, TC-R4, TC-R5
- *Outcome:*

An agent pays for every byte it reads: the skill and guide text on each session start, the output of `ready`, `build`
and `check`, the generated overviews, and the decision and implementation files it opens to understand one item.
`P-C73` (a `show` command that prints one item) and `P-C74` (point the guides at `ready --next --ai`) each cut one
source. This change looks at the whole, so that the next cuts are chosen by size and not by guess.

How it is worked, as proposed (the answers below are the user's to give):

- Research first, in three topics (all in the command-line subsystem, since the guide, the skill text and the command
  output are its; the change itself is project scope). `TC-R3` measures where the tokens go in typical sessions and
  leaves a baseline and a repeatable way to measure. `TC-R4` lists the causes of waste in the guide text and the command
  output and ranks the possible cuts by tokens saved per session and by risk. `TC-R5` asks whether the design file
  layout or grammar costs tokens that no output change can recover, and what changing it would cost healthly (`TR-D5`).
- Each topic ends in findings; the decisions that follow (for example the principles that every command's default
  output is the minimum needed to act, and that more is asked for with a flag) are proposed to the user for approval.
- The implementation items come from those decisions and are added to `Spawned:` then. Each carries a test that holds
  a size ceiling on a fixture, so a later change cannot quietly undo a cut.
- `P-C73` and `P-C74` are related work and are cited, not absorbed: their items count toward this change's baseline.

## Questions to settle when accepted

1. How is a token measured? Bytes or words of output are a cheap proxy that runs offline in the tests; real counts need
   the token-counting endpoint of the Claude API, which needs a key and a network. Is the proxy enough for the ceilings,
   with real counts used only once in `TC-R3` to check that the proxy tracks them?
2. Which agent sessions are the scenarios? Proposed: what is next, implement one item, settle a question, run the checks
   and fix findings, and record a new change. Are there others you want counted, or one you want weighted more?
3. How much may the default output shrink at the cost of a second call? One call that prints everything is expensive,
   while an agent that needs three calls pays for each call's own overhead too.
4. May the guide and skill text be split so that detail loads only when it is needed (as the `--reference` files
   already are), even though an agent may then skip a rule it did not know to load?
5. Is a change of a finding kind, a subject or a file grammar acceptable for this goal, given that healthly must keep
   working with every release (`TR-D5`), or is `TC-R5` to treat the layout as fixed and look only at output and text?
