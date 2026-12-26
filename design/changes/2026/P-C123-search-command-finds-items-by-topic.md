# P-C123 A `search` command finds items by topic

Summary: P-C123 Status: open Scope: project Desc: `dq-design search <terms>` finds the live decisions, questions, research topics, implementation items and changes whose text matches, and prints id, status and the matching line, so an agent can check whether the design already settles a point before it records a new decision.

- *Created:* 2026-12-26
- *Spawned:*
- *Outcome:*

Raised by the user on 2026-12-26, with `P-C122`. `show` reads by id, so an agent that does not know the id falls back to
`grep` on `design.md`, which the guide tells it not to do. Before writing a decision, the agent has to know whether the
subsystem already says something about the point, so that it modifies or supersedes that decision instead of adding a
contradiction or a duplicate.

Proposed:

- `dq-design search <term>... [--kind ...] [--subsystem XX] [--limit N] [--json] [--history]`.
- Matches the text of the live records (the whole body, not only the first line) and prints, for each hit, the id, the
  status word and the line that matched, ranked by how many terms match and by whether the id's own first line matches.
- Leaves out superseded decisions and the archive unless `--history` is given, as `show` does (`TC-D107`).
- Read-only, no network, standard library only (`TR-D13`, `TR-D23`: a new dependency needs a decision).
- Prints a short hit line, then the agent runs `show <id>` for the detail, so a search stays cheap.

Things to watch:

- Whether the matching is plain text, whole words, or regular expressions; a project's decisions are prose, so simple
  case-insensitive terms probably do most of the work.
- Whether research findings files and change files are searched, or only the items; those files are long and the
  result would drown the decisions.
- It must not depend on the layout of the files, so that a later layout with one file per decision needs no change here
  (`P-C122` has the same need).
- A new command needs a `CHANGELOG.md` entry (`TR-D5`), and the guide should name it in "Implementing the design".

## Questions to settle when accepted

1. Plain terms only, or whole words and regular expressions as options?
2. Are changes, goals and research findings files searched by default, or only with a flag?
3. What is the default limit on hits, and is it a setting?
4. Is the ranking worth building (terms matched, id-line match), or is the order by id enough?
