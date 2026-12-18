# P-C100 `start-work` prints its status as one fenced block, with the instruction to report it first

Summary: P-C100 Status: done Scope: TC Desc: The note that `P-C99` added sits between the status line and the subagent brief and was ignored in use, so `start-work` prints the instruction first, then the status as three lines (the change, the hand-off, its summary) in one fenced `text` block, then the rest.

- *Created:* 2026-12-17
- *Spawned:* TC-D100, TC-I96
- *Outcome:* `start-work` prints the instruction to report first, then the status in one fenced `text` block of three
  lines (the change line, the hand-off line, the summary with its backticks removed), then a line saying the rest is
  for the subagent, then the rest; nothing of this when there is no hand-off line; the two implement guides and
  `CHANGELOG.md` say so (`TC-D100`, `TC-I96`).

Seen in use, on `P-C98` (the first run after `P-C99`): `start-work` printed the status line, then the note `Report the
status line(s) above to the user in your reply, word for word: the user does not see tool output.`, then about fifteen
lines of brief for the subagent. The agent did not repeat the line. Its reply was a paraphrase ("I've committed the
settled design, so I'm handing item TC-I93 to a subagent, which adds --scope and --parent-session flags to each
subcommand"), and it came after another tool call. Why it fails, as far as the output shows:

- The note sits between the data and a long brief, so the output reads as one prompt to pass on and the note is lost.
- Nothing marks where the text to relay ends and the subagent's brief begins.
- "In your reply" does not say when, so the agent can run another tool first and fold the status into a closing
  summary.
- The status is one long line, which invites a paraphrase. The user wants to keep the summary of the item (to see what
  is being worked on), so it stays, on a line of its own.

## What is wanted

`start-work` prints, in this order:

1. The instruction, first: report the block below to the user exactly, as the next message text and before any tool
   call.
2. One fenced block (three backticks, info string `text`) holding the status as three lines: the change line (`P-C98
   stands at 0 of 2 items done.`), the hand-off line (`Handing off TC-I93 to a subagent:`), and the item's summary.
3. Everything that is printed today after the status lines, unchanged in content, including the commands to the
   subagent. A line says that this part is for the subagent and is not repeated to the user.

The code removes every backtick from the summary before it prints it, so the summary cannot close the fence. When there
is no status line (a question or a next action only), no block and no instruction are printed, as with the note today.
`end-work` is unchanged. The guides' "Status lines" section, the `CHANGELOG.md` entry and the tests follow the new
shape.

## Questions to settle when accepted

The user's answers of 2026-12-17:

1. *(done; by TC-D100, TC-I96)* Does this modify `TC-D99` (the note after the status lines), replace it by a new
   decision that supersedes it, or is the wording left to the tool as `TC-D99` question 3 settled, with only an
   implementation item? Answer: only an implementation item; no new decision. Later the same day, because `TC-D99`
   (2) says "right after the status lines" and the instruction now comes first, the user asked for a proposed
   decision that modifies `TC-D99` (`TC-D100`); the item covers it.
2. *(done; by TC-I96)* Is the "Implementing `<change id>`: `<summary>`" line that starts a change's run part of the block too, as the
   change line, or only the `stands at` and `Handing off` lines? Answer: the block has three lines. The change line is
   `P-C98 stands at 0 of 2 items done.`, the hand-off line is `Handing off TC-I93 to a subagent:`, and the summary line
   is the item's summary alone (`Each subcommand adds --scope NAME and --parent-session ID to its own options, ...`).
3. *(done; by TC-I96)* Does a status line that has no summary (an item without a `Desc`) print two lines, or a placeholder third line?
   Answer: the user recalls having decided that the summary line is printed even when there is no `Desc`; the decision
   was not found when this was written, so the implementation item checks what the summary line holds then.
4. *(done; by TC-I96)* Are other characters than backticks removed from the summary (a newline, for one), or only backticks? Answer: only
   backticks.
