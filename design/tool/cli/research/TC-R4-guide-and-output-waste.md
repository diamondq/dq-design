# TC-R4 Which parts of the guide text and the command output waste tokens

Findings for `TC-R4`, gathered on 2026-12-15 for `P-C75`. The sizes are **measured** (today's text and the 90
transcripts of `TC-R3`). The tokens saved are **computed** from those sizes at the ratios `TC-R3` found (2.9 bytes per
token for guide text, 2.2 for command output), and the risk is a **judgment**. Nothing here is decided.

Subsystem: `TC` (command line). dq-design 0.3.9. The rules used to rank the cuts are the user's answers to questions 3
and 4 of `P-C75` (2026-12-15): a default output may be cut when it saves more than about 500 bytes (one extra call costs
that much), text no agent acts on may be cut whatever its size, and the guide may be split into a short core plus
`--reference` files, each named by a pointer line in the core.

## Summary

| # | Cut | Saves per session | What an agent loses | Reversible |
|---|---|---|---|---|
| 1 | One line for the files `build` wrote, the list with `--verbose` | about 2.2 KB, 1.0 K tokens | the paths of the written files | yes |
| 2 | The `init` rules (about 2.4 KB) to `--reference init.md`, one rule line left | about 2.2 KB, 0.75 K tokens | the `init` detail until it loads it | yes |
| 3 | The rules for superseding, modifying and settling, and the change lifecycle (about 2.2 KB) to `--reference decisions.md`, with a pointer | about 1.9 KB, 0.65 K tokens | those rules, when an agent edits a decision without loading them | yes |
| 4 | A short text for subagents instead of the whole guide and `--implement` | 8 to 15 KB, 3 to 5 K tokens **per subagent** | detail the parent has to pass on | yes |
| 5 | A section of a reference by name (`--reference conventions.md --section ...`) | up to 60 KB, 20 K tokens, on the rare call | nothing, it is additive | yes |

Cuts 1 to 3 together are about 6 KB, 2.4 K tokens, or 6 to 8% of the 31 to 39 K tokens of an average session
(`TC-R3`). That is the most that guide text and command output can give: they are 28% of the bytes read, and the
design files are 51 to 69%. The larger saving is in `TC-R5` and in `P-C73`, not here.

## What the numbers rest on

- The guide (`skill`) is 12.8 KB plus a 0.4 KB settings header, and loads in nearly every session; `--implement` adds
  8.4 KB. Sections: Starting point 1.5 KB, Working with the design 3.4 KB, Taking on a change 1.6 KB, Implementing the
  design 2.7 KB, Verification before committing 3.4 KB.
- The guide's `init` rules are 2.4 KB: one bullet of 1.7 KB, the `--agent-hooks` and `--hooks` bullets, and the line
  endings line. They are used only by the handful of sessions that ran `init`.
- The procedural rules in "Working with the design" (a change records an idea, supersede, modifies, settle a question)
  are 2.2 KB. Its two rules that must never be broken, "IDs are permanent" and "Only the user approves" (1.2 KB), stay in
  the core.
- Of the 24 subagents the transcripts hold, 12 ran `dq-design skill` (127 KB in all, 10.6 KB each), and 6 of those also
  ran `skill --implement` (59 KB, 9.8 KB each), which is the guide for the parent and not for them.
- `build --strict` on a clean tree prints 8 lines about files written (7 `wrote ...` with absolute paths and 1
  `copies in ...`) of about 580 bytes, then 2 lines that carry the result (about 145 bytes). The transcripts hold 303
  runs, 4.4 per session that ran it. The `wrote` and `copies` lines the older versions printed total 59 KB in 237
  captured outputs (27 K tokens). This replaces `TC-R3`'s estimate of 182 KB, which assumed today's 8 lines on every run.

## Candidates from the topic, one by one

| Candidate | Finding |
|---|---|
| Text repeated between the guide, the stub, the skills and the instruction section | **Small.** Exact sentences shared between the guide and any other served text: nearly none. The implement and worktrees guides already share their sections by template (`{{shared: ...}}`), so there is no copy to remove. The instruction section is about 500 bytes. The one repeat is the list of four `--reference` commands in both the stub (about 520 bytes) and the guide (about 640 bytes); removing the stub's copy saves about 200 bytes, under the 500-byte rule, so it is not recommended on its own. |
| Full listings where one item would do | **Yes, and already in hand.** `ready --ai` is 1.0 KB here and 3.1 KB on healthly; `ready --next --ai` is 0.2 KB. Pointing the guide at `--next` saves 0.8 KB to 2.9 KB per "what is next" call. This is `P-C74`, so it is counted there and not again here. |
| Accepted findings the baseline covers, printed again | **Not happening.** `build` and `check` print a finding only when it is new; a known one is only counted in the summary line (`cli.py`, around the `new, known, fixed` split). Nothing to cut. The one repeat is the notices (`newly-approved`), about 100 bytes each on every run until the commit; 64 lines in 237 outputs, under the 500-byte rule. |
| Headers, tables and long ids that carry little | **Mostly not.** An agent rarely reads the overview files themselves (`STATUS.md` had 2 reads in 90 sessions). The per-kind count lines after a list of findings repeat the list, about 30 bytes a kind. Both are under the 500-byte rule. The one clear case is the `wrote` paths in cut 1. |
| Detail in the guide that could move to on-demand reference files | **Yes: cuts 2 and 3.** About 4.6 KB of the guide's 12.8 KB serves a scenario that most sessions never run. |

## The cuts in detail

1. **One line for what `build` wrote.** Print `wrote 7 files (STATUS.md, the changes index, the HTML pages); --verbose lists them`
   instead of 8 lines with absolute paths. Saves about 500 bytes a run, 4.4 runs a session. An agent never acts on a
   path. A person who wants the HTML page's path gets it with `--verbose`, or from the guide. Lowest risk, and no second
   call for an agent. Needs a decision, since it changes the output of a command, and a test that holds
   the size of a clean run.
2. **`init` rules out of the guide.** An agent that runs `init` gets the questions from `init` itself (it prints the
   open questions and exits 2), so the rule an agent must not break is one sentence: put the open questions to the user,
   never answer them. Keep that sentence in the core, with a pointer to `--reference init.md` for the options and the
   settings. Risk: an agent skips the reference and passes `--yes`. That risk is already there, since the 1.7 KB
   bullet is one of the least-read parts of a 13 KB text.
3. **The decision rules out of the core.** Keep "IDs are permanent" and "Only the user approves" in the guide, with the
   bypass rule. Move the rest of "Working with the design" to `--reference decisions.md`, with a pointer line that says
   when: "before superseding or modifying a decision, settling a question or recording a change, load it". Risk is
   higher than for cut 2: an agent that edits a decision without loading the reference may skip the supersede review.
   The checks (`cites-superseded`, the approval guard) catch part of that after the fact, and the pointer line must be
   written so that it is hard to miss. `conventions.md` already holds the full contract of these rules, so the new file
   is a shorter version and not a new source of truth: it needs a check that it does not drift (or generation from the
   same text).
4. **A short text for subagents.** Half of the subagents in the transcripts loaded the whole guide and a quarter the
   parent's implement guide. A subagent needs the part about not inventing decisions, gaps, status updates and
   verification (about 5 KB), not the rules for accepting a change or for the parent. A `skill --implementer` would
   serve that, and the "What to tell the subagent" section of `--implement` would name it. This is the largest cut per
   run (8 to 15 KB per subagent, so 3 to 5 K tokens each, and an implement run has one per item), but it is new text to
   maintain, and an implementer that lacks a rule fails silently. It needs its own decision and the most care.
5. **Load a section of a reference.** `--reference conventions.md` is 63.5 KB (about 22 K tokens), the largest single
   thing an agent can load. Observed loads were 7, so the average saving is small, but one
   call costs more than anything else in this table. Additive and low risk. `P-C73` (`show`) is a model for it.

## What this implies for the decisions to propose

These follow from the user's answers to questions 3 and 4 and are proposals, not yet written as decisions:

- **A default output is the minimum an agent needs to act**, and more comes with a flag. A cut that forces a second call
  must save more than about 500 bytes on a typical run; text no agent acts on may be cut whatever its size. (Question 3.)
- **The guide has a core and references.** The core holds the starting point, what to run, and the rules that must never
  be broken; each reference is named in one line of the core that says when to load it. (Question 4.)
- **A size ceiling holds each cut** on the test fixture (`design/token-baseline.json`, as `P-C75` proposes), starting
  with the size of a clean `build --strict`, of `skill`, and of `skill --implement`.
- The implementation items, if the user accepts them: cut 1; cuts 2 and 3 together (one guide split, one test that every
  rule the core names exists in a reference); cut 5; cut 4 later, after cuts 1 to 3 show what is left.

## Cut 4 looked at again (2026-12-16)

Measured after `TC-I61` (the core) and `TC-I62` (a section of a reference), with `measure --compare` and the served
text. The sizes are **measured**, the conclusion is a **judgment**.

- `skill` is now 7.7 KB (it was 12.8 KB plus the 0.4 KB header). Of its sections, the rules that must never be broken
  (1.4 KB), implementing the design (2.7 KB), verification (1.1 KB) and the settings header (0.4 KB) are what a subagent
  needs; only part of the starting point (1.8 KB) is not. A `skill --implementer` of about 5 KB would save 2 to 3 KB
  (under 1 K tokens) a subagent, not the 8 to 15 KB estimated above.
- `skill --implement` is 8.6 KB and unchanged. It is the parent's guide, and 6 of the 12 subagents that loaded the guide
  loaded it too. Not loading it is the larger saving, and it needs one clause in "What to tell the subagent", about
  150 bytes, and no new text.
- Result: cut 4 as a separate text is dropped, and the clause replaces it (`TC-D73` item 5). The 12 and 6 subagents
  are from the transcripts before the core existed; whether the clause stops the second load is not measured.

## Limits of these findings

- The savings per session are averages over 69 sessions of one agent on one project; a session that never runs `init`
  gains from cut 2 all the same, because the text is always loaded, but a session that edits no decisions gains nothing
  more from cut 3 than the bytes.
- Cut 3's risk is a guess. It could be tried in a test: give an agent the cut guide and a task that needs the supersede
  rule, and see whether it loads the reference. That has not been done.
- `TC-R5` may find a larger saving in the layout of the design files, which would change which of these cuts is worth
  the risk.
