# TC-R5 Does the layout or grammar of the design files cost tokens that no output change can recover

Findings for `TC-R5`, gathered on 2026-12-15 for `P-C75`. The sizes are **measured** on this repository and on healthly
(read-only). The reads are the 69 sessions of `TC-R3` (`TC-R3-baseline-sessions.json`). The tokens saved are
**computed** from those sizes at 1.9 bytes per token (`TC-R3`: 2,182 KB of `Read` results cost about 1,150 K tokens),
and the effect on healthly is a **judgment**. Nothing here is decided.

Subsystem: `TC` (command line). dq-design 0.3.9. The measuring scripts are `tools/layout_status_share.py` (bytes of
`design.md` and `implementation.md` by item status), `tools/layout_impl_share.py` (what an implementation item is made
of) and `tools/layout_tag_share.py` (the size of the status tags); each takes a repository root.

## Summary

Yes, the layout costs tokens, but nearly all of it is the one fact that an agent reads a whole file to use one item, and
that is `P-C73` (`show`), not the grammar. What is left once `show` exists is small, and the one cut worth a decision
needs no change of grammar.

| # | Idea | Saves per session | What it changes for healthly and `TR-D5` | Verdict |
|---|---|---|---|---|
| 1 | `show` reads one item (`P-C73`, exists as a record) | most of 11 KB of `implementation.md` reads and 12 KB of `design.md` reads, so up to about 10 K tokens | nothing | already in hand; counted there |
| 2 | Done items out of `implementation.md` into a second file | up to 5 K tokens before `show`; about 1 to 2 K after | a new file the reader must follow; findings that cite a path get a new subject (`TR-D5`); the grammar changes (`MI-D5`) | not now; revisit after `show` |
| 3 | Drop the `Evidence:` of a done item from the file | 0.9 K tokens (16% of the implementation bytes here, 10% on healthly) | the field is read by a check; healthly cites evidence in its items | no: loses the proof, small gain |
| 4 | Drop `Summary: <id> Status: <s> Blocked By:` repeating the heading | 0.3 K tokens (4.3% of implementation bytes here, 1.8% on healthly) | the `Summary:` line is the grammar of every item; every file of healthly changes | no |
| 5 | Settled, superseded and done decisions out of `design.md` | 0.6 K tokens here (8.8% of the bytes), under 0.2 K on healthly (2.8%) | ids stay defined, but their file changes; references and `modifies` links cross files | no |
| 6 | Shorter status tags | under 0.2 K tokens (the tag is 8% of `design.md` here, 3.6% on healthly; what could be shortened, the part after the date, is 2.8% and 0.5%) | the tags carry `settles` and `modifies` links that checks read | no |
| 7 | Split a large `design.md` into several files of the same subsystem | none by itself | none: the grammar already allows other `*.md` files in a subsystem folder (`model-files.md`); items are attributed by prefix | a project choice, not a tool change; only helps an agent that reads a file by name, which `show` does better |

## What the numbers rest on

- **Where the reads go.** The 25 design files the transcripts read hold 1,971 KB of `Read` results: `implementation.md`
  files 764 KB (39%), `design.md` files 868 KB (44%), change files 209 KB (11%), research 49 KB (2%). Over 69
  sessions that is 11.1 KB of implementation files and 12.6 KB of design files per session, or 5.8 K and 6.6 K tokens
  at 1.9 bytes per token, of the 31 to 39 K of an average session. The two biggest files, `tool/cli/implementation.md`
  and `tool/cli/design.md`, are 139 reads and 702 KB between them.
- **What is in an implementation file.** On this repository 94.1% of the 172 KB is items that are `done` (healthly: 75.6%
  of 824 KB, with 10.9% `todo` and 7.9% `blocked`). An agent that implements one item needs that item and the
  `Known gaps` and `Coverage` of its file, and reads all of the rest as well. Each item is about 1.1 KB here (157 items).
- **What is in a design file.** Approved decisions are most of it (by the item tags, well over half of the file's
  bytes), and they are the part an agent may need. Superseded, done and settled items are 8.8% of the bytes here and 2.8% on healthly.
- **What one item is made of**, measured on the implementation files:

  | Part | This repository | healthly |
  |---|---|---|
  | `Evidence:` lines | 26.8 KB, 15.6% | 85.5 KB, 10.4% |
  | the fixed labels (`Covers:`, `Deliverables:`, `Code:`, `Unit tests:` and the like) | 19.6 KB, 11.4% | 37.6 KB, 4.6% |
  | `Summary: <id> Status: <s> Blocked By:` before the `Desc:` text | 7.3 KB, 4.3% | 15.0 KB, 1.8% |
  | `Manual: none: ...` lines | 3.1 KB, 1.8% | 0.2 KB, 0.02% |

  None is large enough alone to pass the 500-byte rule per session (`P-C75` question 3): the largest, the `Evidence:`
  lines, are 1.8 KB per session here, and an agent acts on the evidence of an item it is about to close.

## The ideas, one by one

1. **`show`.** The reads are mostly "what does item X say": the 62 reads of `tool/cli/design.md` and 77 of
   `tool/cli/implementation.md` are the top two files because those are where the next item is. `P-C73` prints one
   item and the `Covers:` decisions it names. It needs no change of layout, and healthly gains from it too. Of the
   `Read` bytes, 270 reads were of a file the session had already read. This is the saving the layout leaves on the
   table, and it is counted under `P-C73` and `P-C75`'s baseline, not again here.
2. **Done items in a second file.** `implementation.md` would hold the open items and the `Coverage` table; the done
   ones would sit in a file the reader also reads. Without `show` this is the largest layout saving (an agent reading
   the file would meet about 6% of its bytes here, the rest being open or unclassified, and about 20% on healthly,
   where 19% is `todo` or `blocked`), but the file name is part of the grammar
   (`implementation_file` in `[layout]`, and `MI-D5`: the section and field names of the implementation files are hard
   coded), so a second file is a new rule for the parser, for `check`, for the HTML copies and for the manual. It also
   moves a finding's subject when the finding names the file (`TR-D5`, `baseline.subjects`: the paths in a message are
   subjects), so healthly's baseline would need a one-off update at the release. With `show` the agent that cares
   about one item no longer reads the file, and what is left is the reads for editing, where `Read` of a range already
   gives the item. The estimated saving after `show` is 1 to 2 K tokens a session, for a change that touches the
   parser and the contract with healthly. Not worth it before `show` is measured.
3. **Evidence.** The line is the proof that an item is done, which is what `Evidence:` is for (`MI-D5`), and
   `source.py` checks the paths in it. Trimming it loses that.
4. **The `Summary:` line.** It repeats the id and the status of the heading above it, but it is the one line that the
   parser, `ready`, the overview and the checks read for every item; the heading carries the title. A change of its
   form touches every implementation file of every project, and the gain is under 0.5 KB a session.
5. **Settled and superseded decisions in an archive.** The ids stay registered (as `history/` ones do), but a
   decision's status line is read by `check` for the references to it (`cites-superseded`, `settles`, `modifies`), and
   the links would cross files. Small gain, here and more so on healthly.
6. **Shorter tags.** The date and the word are what the approval guard compares with git; the part after them names
   the questions settled and the decisions modified, and the checks follow those links.
7. **Splitting a large file.** No tool change is needed. It helps only when an agent picks the file by name, and it
   makes `Grep` results and ranged reads no smaller. A project may do it for people; it is not a cut for this change.

## What this implies for the decisions to propose

- **Layout is not the lever for this change; `show` is.** The file layout and the grammar are left alone for `P-C75`.
  No change to a finding kind, a subject or the grammar is proposed, so nothing goes in `CHANGELOG.md` for it (`TR-D5`).
- **Measure `show` first, then look at idea 2 again.** When `show` exists, the snapshot of `P-C75` should count the
  tokens of "implement one item" with `show`; if the remaining reads of `implementation.md` are still more than about
  10% of a session, record a new change for the archive file.
- The count of the size of an `implementation.md` item and of its parts is cheap to keep: the three scripts can be run
  by `measure` once it exists, and a growth of the done share of the file is the signal that idea 2 has become worth it.

## Limits of these findings

- The reads are of one agent on this project; healthly's transcripts were not read, so the saving there is inferred from
  its file sizes, which are larger (the biggest implementation file is 80 KB).
- The share of a whole-file read that an agent used was not estimated again; `TC-R3` did it for five scenarios by hand.
  The saving of idea 2 before `show` assumes that an agent uses the open items and not the done ones, which is an
  estimate.
- The figures for a session add up the files of the 25 listed, so they ignore `Grep` and shell reads of the same files
  (`TC-R3`: between 51% and about 69% of design-file access is by `Read` and `Grep` together or with the shell). A
  `Grep` of one id already returns one item, so the layout costs it less.
- No agent was run on a changed layout; ideas 2 to 6 are computed from sizes only.
