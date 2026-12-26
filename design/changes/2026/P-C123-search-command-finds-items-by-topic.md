# P-C123 A `search` command finds items by topic

Summary: P-C123 Status: done Scope: project Desc: `dq-design search <terms>` finds the live decisions, questions, research topics, implementation items and changes whose text matches, and prints id, status and the matching line, so an agent can check whether the design already settles a point before it records a new decision.

- *Created:* 2026-12-26
- *Spawned:* `TC-D120`, `TC-I119`, `TC-I120`
- *Outcome:* `dq-design search` finds live records by topic and by who cites an id (`TC-D120`, `TC-I119`), and the stub, the guide and the references send an agent to it instead of `grep` (`TC-I120`). The check that agents really use it waits for a release: run `tools/session_greps.py` on new session logs and compare with the 2026-12-26 counts in `TC-I120`'s `Known gaps`.

Raised by the user on 2026-12-26, with `P-C122`. `show` reads by id, so an agent that does not know the id falls back to
`grep` on `design.md`, which the guide tells it not to do. Before writing a decision, the agent has to know whether the
subsystem already says something about the point, so that it modifies or supersedes that decision instead of adding a
contradiction or a duplicate.

## What the agents searched for by hand

Measured on 2026-12-26 from the 338 session logs of this project (the `.jsonl` files under
`~/.claude/projects/C--DQGitHub-dq-design`): about 1,350 distinct `grep`, `Grep`-tool and `ls | grep` calls over
`design/`, `CHANGELOG.md` and `STATUS.md`. The kinds were sorted by pattern shape with a script, so the counts are rough,
and many sessions predate `show`, `list` and `next-id`.

| Kind of search | About | Replaced by |
|---|---|---|
| One id or several: `P-C20\b`, `TC-D99\b\|TC-D100\b` | 445 | `show` gives the definition; nothing gives "who cites this id" |
| Outline of a file: `^### TC-I`, `^- \*\*MI-D` | 280 | `list` (`TC-D119`) |
| Status or field: `Status: open`, `Questions to settle`, `Outcome:` | 265 | `list --status` and `ready`; the field checks are not covered |
| Topic words: `claim\|lease`, `worktree`, `hook`, `deferred until` | 300 | this change |
| Tag-clause words: `modifies`, `settles`, `folded into` | 50 | `show` follows them; audits belong to `check` |

Of 573 distinct `Grep`-tool calls under `design/`, 277 had an id in the pattern: 207 without context lines (who cites the
id) and 70 with them (reading the definition, which `show` now does). Of the other 296, 170 used real regular
expressions, almost all structural (`^### `, `Status:`), which `list` and `check` cover. 86 used a partial word such as
`supersed`, `approv`, `notif` or `consolidat`. Many were phrases such as "deferred until", "modified by" and "Questions to
settle". After a hit the agent usually ran `sed -n a,bp` and then edited the file.

About 40% of the greps were over code, tests, the tool's own docs and the generated HTML. Those are not design searches
and stay out of this change.

Proposed:

- `dq-design search <term>... [--kind ...] [--subsystem XX] [--status <word>] [--limit N] [--json] [--history] [--word]
  [--findings]`.
- Matches the text of the live records (the whole body, not only the first line) and prints, for each hit, the id, the
  status word, the file and line range (as `show` prints them, read from the model) and the line that matched, ranked by
  how many terms match and by whether the id's own first line matches.
- **Ids are whole tokens.** A term that looks like an id (`TC-D10`) never matches inside a longer one (`TC-D100`).
  `search <id>` prints the record that defines it first, then every record that cites it. This is the most common hand
  search, and the one nothing else answers.
- **Quoted phrases** (`"deferred until"`) match as one term.
- **Other terms are case-insensitive substrings**, so `supersed` finds "supersede", "superseded" and "supersedes".
  `--word` makes them whole words.
- Several terms mean any of them, ranked by how many match, as agents wrote `a|b|c`. No regular expressions.
- Leaves out superseded decisions and the archive unless `--history` is given, as `show` does (`TC-D107`).
- Searches the rationale file of a decision (`TC-D117`) as well, since the short decisions keep their reasons there; a hit
  in one prints the decision's id with the rationale path.
- Read-only, no network, standard library only (`TR-D13`, `TR-D23`: a new dependency needs a decision).
- Prints a short hit line, then the agent runs `show <id>` for the detail, so a search stays cheap.

Things to watch:

- It must not depend on the layout of the files, so that a later layout with one file per decision needs no change here
  (`P-C122` has the same need). The file and line come from the model, as in `show`.
- Not covered, on purpose: citations in code and tests (`check` does that), and field checks such as "changes with an
  empty `Outcome`" or "what is blocked by `CS-Q1`". The second could be a `--blocked-by` filter on `list`; raise it
  separately if wanted.
- A new command needs a `CHANGELOG.md` entry (`TR-D5`), `measure` should count its output (`TC-D85`), and the guide
  should name it in "Implementing the design".

## Questions to settle when accepted

The answers are in `TC-D120`, which the user has still to approve. The reasons from the logs:

1. *(done; by TC-D120)* Plain terms only, or whole words and regular expressions as options? Case-insensitive
   substrings by default, ids as whole tokens, quoted phrases, `--word` as an option, no regular expressions (the
   structural ones are `list` and `check`).
2. *(done; by TC-D120)* Are changes, goals and research findings files searched by default, or only with a flag? The
   bodies of decisions (and their rationale files), questions, items, changes and goals by default; research findings
   files only with `--findings`, because the agents grepped them only when they already knew the file.
3. *(done; by TC-D120)* What is the default limit on hits, and is it a setting? 20, not a setting; `--limit N`
   overrides it. The agents' own limits were 30 to 120, so the logs do not settle the number.
4. *(done; by TC-D120)* Is the ranking worth building (terms matched, id-line match), or is the order by id enough?
   Build it. Order by id would put the decision that settles a point below the items and changes that only mention it.
