# P-C125 Finishing a change does not tell the agent to unblock the changes that wait on it

Summary: P-C125 Status: done Scope: TC Desc: The guide says to unblock the implementation items that wait on a finished item, question or decision, but not the changes that wait on a finished change, and neither `start-work` nor the implement guide prompts for it; only the `blocked-by-finished` finding notices, so an agent can close a change and leave its dependent change `blocked`.

- *Created:* 2026-12-26
- *Spawned:* `TC-D123`, `TC-I124`
- *Outcome:* `TC-D123` and `TC-I124`: the guide and both implement guides say to unblock every record that waits on a finished one, `start-work` and `end-work` name those records, and the `blocked-by-finished` message names the fix and prints first.

Seen in use, in the `medialy` repository (`dq-design` 0.3.12), while implementing its change `P-C103` with `start-work`.
Another session had recorded `P-C104` as `blocked; by P-C103` (a change that needs the API of `P-C103`). The run
finished `P-C103`: its two items were done, its `Outcome:` was written, it was marked `done`, `build --strict` was run,
and `end-work` ran. Nothing in the process said that `P-C104` was now unblocked, and it stayed `blocked` until the user
asked why.

## What the agent was given

- **Items.** The guide (`dq-design skill`, step 6 of the workflow, "Update status and unblock dependents in the same
  change") says that on finishing an implementation item, settling a question or approving a decision, the agent greps
  for every *implementation item* whose `Blocked By` names it, removes the entry, and changes `blocked` to `todo` when
  `Blocked By` is empty. Every implementer subagent reads that guide, so item blockers were cleared (the subagent of
  one item cleared the blocker of the next item of the same change).
- **Changes.** The same step names only implementation items. It does not mention a change whose status is `blocked;
  by <id>`. The implement guide (`dq-design skill --implement`), section 4 "End of the run", says only that a change
  whose `Spawned:` work is finished is marked `done` with an `Outcome:`, then `build --strict`, then commit, then
  `end-work`. The parent closes a change itself ("A change stays in the parent"), so no subagent reads the guide's
  step 6 for it. `start-work`'s last prompt ("every item of P-C103 is done; write its `Outcome:`, mark it done, run
  `dq-design build --strict`, commit or stage it as the user chose, then run `dq-design end-work`") and `end-work`'s
  output (the commits and the changes recorded) do not mention dependents either.
- **The one signal** was the finding `check[blocked-by-finished]: P-C104 (...) is blocked by P-C103, which is already
  done`, printed among the `build --strict` output as "1 new finding". It is the right signal, but it is a finding
  among others in output the agent reads for "0 problems", and it appears only after the change is already marked
  `done`. This was the first blocked change that the medialy project had, so no earlier run had met it.

## The problem

The rule to unblock dependents exists for items and is missing for changes, so the process leaves a gap exactly where
the parent works alone. A dependent change stays `blocked`, `ready --next` does not offer it, and nothing but a
ratchet finding says why.

## Proposed solution

1. **The guide.** Step 6 of the workflow says: grep for every implementation item *and every change* whose `Blocked
   By` (or `Status: blocked; by <id>`) names the record that was finished, settled or approved. Remove the entry; when
   nothing is left, an item becomes `todo` and a change becomes `open` (or `accepted` if it was accepted before it was
   blocked, which the agent reads from the change's history).
2. **The implement guide.** Section 4 "End of the run" adds, after "marked `done`, with an `Outcome:`": unblock the
   changes that name this change in their status, in the same commit.
3. **`start-work`.** When it prints the final next action ("every item of <change> is done; write its `Outcome:` ..."),
   it appends the ids of the changes and items whose `Blocked By` names the target (found the way
   `blocked-by-finished` finds them), for example "then unblock P-C104, which waits on P-C103". Nothing is appended when
   no record waits on it.
4. **`end-work`.** It lists any record still blocked by a finished target, so a missed one shows at the end of the run
   too, and it says what to do.
5. **The finding.** Optionally, `blocked-by-finished` says what the fix is ("set it to `open`", or "remove the id from
   `Blocked By`") and ranks above the other findings in the `build` summary, so that an agent reading only the summary
   line sees it.

Points 1 and 2 are text only; point 3 is the one that would have stopped this miss, because the agent reads the last
`start-work` output before it closes the change.

## Questions to settle when accepted

1. *(done; by TC-D123)* Which status does a change return to when its blocker finishes: always `open`, or the status it had before it was
   blocked? (`P-C104` was `open` before; a change accepted before it was blocked would otherwise lose that.)
2. *(done; by TC-D123)* Should the tool unblock automatically (a `dq-design unblock <id>`, or `end-work` doing it), or only tell the agent?
   The rule that only the user approves a decision is not touched, because unblocking changes no decision.
3. *(done; by TC-D123)* Does point 3 also list blocked *items* of other changes (an item of one change that waits on an item of the
   target), or only changes?
4. *(done; by TC-D123)* Does the same gap exist for a goal that is blocked by a change, and for a research topic? Check `blocked-by-finished`
   and the guide for every record kind that can be blocked.

## To record when accepted

- A decision (proposed): finishing a change unblocks the changes (and items) that name it, the guide says so, and
  `start-work` and `end-work` report them.
- An implementation item for the guide text (`skill`, `implement.md`, `implement-worktrees.md`), the `start-work` and
  `end-work` output, the test for each, and a `CHANGELOG.md` entry.
