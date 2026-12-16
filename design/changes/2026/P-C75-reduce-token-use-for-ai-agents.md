# P-C75 Reduce the tokens an AI agent spends using dq-design

Summary: P-C75 Status: done Scope: project Desc: find out where an AI agent's tokens go when it works with a dq-design tree (the guides and skill text, command output, the design files it reads), then cut the largest sources without losing what the agent needs to act correctly.

- *Created:* 2026-12-15
- *Spawned:* TC-R3, TC-R4, TC-R5, TC-D71, TC-D72, TC-D73, TC-D74, TC-D75, TC-D76, TC-I59, TC-I60, TC-I61, TC-I62
- *Outcome:* Measured first (`TC-R3`, `TC-R4`, `TC-R5`), then cut: `build` prints one line for what it wrote (`TC-D72`, 563 to 227 bytes); `skill` prints a core of 7634 bytes instead of 13196, with `init.md` and `decisions.md` as references (`TC-D73`); `skill --reference <name> --section <heading>` loads one section, 7042 bytes instead of 64753 for the whole of `conventions.md` (`TC-D74`); `design/token-baseline.json` and `measure --compare` hold the sizes so that they only shrink (`TC-D75`). The layout of the design files is unchanged (`TC-D76`). Items `TC-I59` to `TC-I62`; `CHANGELOG.md` entry under Unreleased.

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
- A way to compare against the baseline when a cut is made, as proposed, and built right after `TC-R3` (it needs the
  measurement script that topic leaves). A committed snapshot, `design/token-baseline.json`, holds the size in bytes of
  each measured output on the test fixture, not on this repository or healthly, so that a changed number means a changed
  tool and not a changed tree. A test regenerates the numbers and fails when one is above the snapshot, and also when one
  is below it, with a message to run `baseline update`, so that the snapshot only shrinks, like the findings baseline
  (`design-baseline.txt`), and a cut is recorded in the commit that makes it. A small tolerance may allow for trivial
  wording changes. A `measure --compare` report prints before and after per output and per scenario, with the saving, and
  also runs against this repository and healthly, whose numbers drift as items are added and are not snapshotted. An
  implementation item's `Evidence` cites the diff of the snapshot. Real token counts are not used in the tests; they
  recalibrate the bytes-to-tokens ratio once per release. Bytes only: words are close to redundant and appear in the
  report only.
- `P-C73` and `P-C74` are related work and are cited, not absorbed: their items count toward this change's baseline.

## Questions to settle when accepted

1. *(settled by TC-D75)* How is a token measured? Bytes of output are a cheap proxy that runs offline in the tests; real counts need the
   token-counting endpoint of the Claude API, which needs a key and a network. Is the proxy enough for the snapshot
   and the ceilings, with real counts used only in `TC-R3` (and once per release) to check that the proxy tracks them?
   **Answered 2026-12-15:** yes. The tests and the snapshot use bytes. `measure --compare` converts to tokens with the
   ratio of each kind of output (`TC-R3` found the usual 4 bytes per token wrong by 1.5 to 2 times for this text, though
   bytes track tokens well within one kind), and real counts recalibrate the ratios once per release.
2. *(settled by TC-D75)* Which agent sessions are the scenarios? Proposed: what is next, implement one item, settle a question, run the checks
   and fix findings, and record a new change. Are there others you want counted, or one you want weighted more?
   **Answered 2026-12-15:** the five proposed, with equal weight.
3. *(settled by TC-D71)* How much may the default output shrink at the cost of a second call? One call that prints everything is expensive,
   while an agent that needs three calls pays for each call's own overhead too.
   **Answered 2026-12-15:** a default output may be cut when the cut saves more than about 500 bytes on a typical run,
   even if the agent then needs a second call for the rest. `TC-R3` measured a second call at 130 to 250 tokens of
   fixed overhead, about 500 bytes, so a smaller saving is not worth the extra call. Text no agent acts on may be cut
   whatever its size.
4. *(settled by TC-D73)* May the guide and skill text be split so that detail loads only when it is needed (as the `--reference` files
   already are), even though an agent may then skip a rule it did not know to load?
   **Answered 2026-12-15:** yes, with a pointer. The always-loaded text keeps a short core (the starting point, what to
   run, the rules that must never be broken), and detail moves to `--reference` files, each named in one line of the
   core that says when to load it, so that an agent can tell what it has not read.
5. *(settled by TC-D76)* Is a change of a finding kind, a subject or a file grammar acceptable for this goal, given that healthly must keep
   working with every release (`TR-D5`), or is `TC-R5` to treat the layout as fixed and look only at output and text?
   **Answered 2026-12-15:** yes, if costed. `TC-R5` may propose changes to a finding kind, a subject or the grammar;
   each states its cost to healthly and goes in `CHANGELOG.md` (`TR-D5`).
