# P-C86 Tighten the syntax of the first line of a decision, question and research topic

Summary: P-C86 Status: done Scope: TC Desc: The first line of a decision, question or research topic is read by one loose pattern, so a malformed line is mostly accepted or silently skipped; make the tag a status word followed by closed `; ` clauses, give each word its own detail grammar, require the line's shape, and report a line that looks like an item but is not one.

- *Created:* 2026-12-16
- *Spawned:* MI-D36, MI-D37, MI-D38, MI-D39, MI-D40, MI-D41, MI-D42, MC-D12, CX-D30, CX-D31, OV-D51, TC-D89, TC-D90, TC-D91, MC-I7, OV-I41, MI-I20, TC-I78, CX-I24, MI-I21, TC-I80, MI-I22, CX-I25, MI-I19, TC-I79
- *Outcome:* The tag is a status word with closed `; ` clauses, read by one grammar module (`MI-D36` to `MI-D42`); the
  question words are renamed and `approved` carries no date (`MC-D12`, `MI-D39`, `CX-D31`); `tag-malformed` and
  `item-line-malformed` report a line that breaks it (`CX-D30`); the Questions columns are done, todo, later, superseded
  (`OV-D51`); `migrate tags` moves a project and this repository was migrated (`TC-D89`, `TC-D91`). Found on the way:
  the guard and the citation check needed to read the new shapes (`P-C89`, done), and a change written `deferred
  until` is still read (`P-C90`, open).

Raised by the user on 2026-12-16, who asked whether the first line of a decision, question and research topic
(`- **XX-Dn** *(tag)* text`) is enforced, and whether the content of the tag is. It is enforced in part. The probe below
was run on 2026-12-16 against the fixture of `tests/test_checks.py`, one edit per case, with `check`.

What is enforced today (each is a finding or a problem, so the item is not counted):

- A tag missing, or not directly after the id: text before it, plain parentheses `(open)`, a space inside `*( open )*`,
  a capital `*(Open)*`.
- A status word of another kind (`*(open)*` on a research topic).
- An approved date that is missing on a newly approved decision (`approved-undated-new`), not a date, an impossible one
  (`2026-13-45`), or in the future (`approved-date-invalid`).
- `settled by` with no id, but only for a question that nothing else names (`settled-no-settler`).
- `done` with no path, or a path to a file that is not there (`research-file-missing`).
- A tag id that does not exist, and a decision's `settles XX-Qn` that the question does not name back.

What is not enforced (each ran clean, no finding, no problem):

- **The id is not followed by a single space.** `**XX-Qn***(open)* text` is read as an item.
- **A tag that takes no detail may carry any.** `*(open whatever junk)*`, `*(proposed maybe)*`, `*(dropped because)*`,
  `*(todo asap)*`. The `\b` after the word also lets `*(open-ish)*` through as `open` with the detail `-ish`.
- **A tag that needs ids may have none.** `*(superseded by)*`, `*(folded into)*`, `*(deferred until)*` are accepted, so a
  superseded decision points nowhere and a deferred one waits on nothing. `*(settled by)*` is reported only through
  `settled-no-settler`, and not by the parser.
- **Anything after the approval date.** `*(approved 2026-12-01 by bob)*`, `*(approved 2026-12-01; colour blue)*`,
  `*(approved 2026-12-01; modifies nothing)*` and a bare `; settles` are all read; the unknown words are never looked at.
- **A second tag.** `*(open)* *(dropped)*` is an open question with a tag-shaped word in its text.
- **No text.** `- **XX-Dn** *(proposed)*` is a decision with an empty statement.
- **A line that is almost an item is skipped without a word.** `**xx-qn**` (lower case) gives nothing at all. `XX-Qn`
  not in bold, a `*` bullet and `**XX-Qn:**` give only a `dangling-ref` on whoever cites it, not a finding on the line
  that was meant to define it.

What the tree really contains (read from `design/`, 2026-12-16, files under `history/` left out). It shapes what can
be required without a rewrite of approved decisions, which the approval guard forbids except by a tag-only edit the user
approves:

- No line has spacing other than one space after the id, no tag with detail on `open`, `proposed`, `todo` or `dropped`,
  and no `superseded by`, `folded into` or `settled by` without ids. Today those words are `settled by` (19),
  `superseded by` (15) and `folded into`, `open proposed by` and `deferred until` (none now); this change spells them
  `done; by`, `superseded; by` and so on (`settled by` becomes `done; by`, see below), and `folded into` becomes
  `superseded; by`.
- `deferred` always stands alone (3 times); `done` is always `done: research/<id>-<slug>.md`.
- Only `approved` is followed by anything, always after the date and separated by `; `. The clauses in use are
  `settles <ids, or P-Cnn [question|questions <numbers>]>` (71 decisions), `modifies <ids>`, `modified by <ids>`,
  `extends <ids>`, `supersedes <id>`, `adds to <ids>`, `see <ids>`, `revised <date>`. Three tags do not fit these: two
  say `extends ID, which supersedes ID` and one is a bare change id (`; P-C66`). Only `settles XX-Qn`, `modifies`,
  `modified by` and `revised` are read by a check.

Proposed (to be recorded as decisions when the change is accepted):

- **One shape for the line.** A bullet that starts a decision, question or research topic is
  `- **<id>** *(<tag>)* <text>`: exactly one space before and after the tag, and a non-empty text. A line that breaks the
  shape stops being an item and is reported (see Checks), instead of dropping out unseen.
- **The tag is a status word, then clauses.** `*(<status>[; <clause>]*)*`, where `[...]*` is zero or more. There is
  exactly one status word and it comes first; each clause is a word with its own detail, separated by `; ` (a semicolon
  and one space). Nothing else may stand between the parentheses.
- **A status word is a bare word.** None takes a detail of its own; whatever it must name is a clause. `<ids>` is one or
  more ids, separated by `, ` or ` and `.

  | Word | Kind | Clause it requires or allows |
  |---|---|---|
  | `proposed`, `approved` | decision | none |
  | `superseded` | decision, question | `by` (required) |
  | `todo` | question | `proposed by` (optional) |
  | `done` | question | `by` (required) |
  | `dropped` | question | none |
  | `todo` | research | none |
  | `done` | research | `findings` (required) |
  | `deferred` | any | `until` (optional) |

  The word is followed by `)` or `;`, never `-` or a space, so `open-ish` and `settled by XX-Dn` (the old form) are not
  words of the tag. `todo` and `done` are words of two kinds, a question and a research topic, and what they require
  follows the kind: `proposed by` (optional) after `todo` on a question, `by` after `done` on a question and `findings`
  after `done` on a research topic. A decision keeps `proposed` (the user decided on 2026-12-16): it is the word that
  says the decision is written and waits for the user to approve it, which `todo` would not. The words are the fixed
  words of `TC-D81`; this changes their spelling (`open` becomes `todo` on a question, `settled by` becomes `done`,
  `superseded by` becomes `superseded`) and removes one: `folded into` on a question is the same relation as
  `superseded by` on a decision (the item is replaced by another of its own kind and stays so that older text resolves),
  so a question that is replaced is `superseded; by <question id>`. The overview's Questions group gets the column that
  the Decisions group already has (next point).
- **A superseded question is a column of its own, `settled` is renamed `done` and `open` is renamed `todo`.**
  `config.py` gets a counter `q_superseded` (the question word `superseded` maps to it, where `folded` mapped to
  `q_settled`), and the question word `settled` becomes `done` and `open` becomes `todo`, the words of a research
  topic, an implementation item, a change and a goal; the counter `q_settled` becomes `q_done` and `q_open` becomes
  `q_todo`, and `dropped` counts in `q_done`. The Questions group of `COLUMNS` in `output/__init__.py` becomes done,
  todo, later, superseded, in the HTML, the Markdown and the JSON, with the labels `done`, `todo` and `superseded` (the
  user's choices, 2026-12-16): the first letters `d`, `t`, `l` and `s` differ, as a narrow page needs, which `settled`
  and `superseded` would not (both start with `s`). The waiting list of `ready` ("open questions to answer") keeps its
  meaning and its place; it is now "todo questions to answer". A decision is `superseded; by` a decision
  and a question `superseded; by` a question; a mixed pair is `tag-malformed`.
- **What the rename of `settled` leaves as it is.** The clause `settles` of a decision keeps its name (a decision settles
  a question, which is then `done`), and so do the finding kinds `settled-no-settler`, `settled-wrong-kind`,
  `settled-superseded`, `settled-unapproved` and the others that start with `settled`, because a consumer's baseline
  (`design-baseline.txt`) names them and a rename would make every baselined finding new (settled by the user,
  2026-12-16). The text of the
  guide ("Settling a question") and the conventions say "a question is done by a decision" where they now say "settled by".
- **The clauses of a status word.** Each has its own closed detail, and the ids it names must be of the kind in the table:

  | Clause | After | Detail |
  |---|---|---|
  | `by` | `done` (a question), `superseded` | ` <ids>`: decisions or research topics for `done`; for `superseded` one id of the item's own kind (a decision for a decision, a question for a question) |
  | `until` | `deferred` | ` <ids>` of any kind |
  | `proposed by` | `todo` (a question) | ` <decision ids>` |
  | `findings` | `done` (a research topic) | ` research/<file>.md` |

  A word that requires a clause carries exactly one of it (`*(done; by XX-Dn)*` on a question, `*(done; findings
  research/XX-Rn-slug.md)*`), and no other word takes it. The path of `findings` is resolved, and the file checked, as
  the path after `done:` is today (`research-file-missing`, `research-file-name`); the two checks read the clause. A word
  without its required clause, or a clause after another word, is `tag-malformed`. `blocked` of `P-C83` joins the table
  as a word for decision, question and research, with `by` (required, ids of any kind): `*(blocked; by XX-In)*`.
- **The other clauses, which describe the item.** They do not depend on the status word (`*(proposed; settles XX-Qn)*`
  and `*(approved; settles XX-Qn)*` are both well formed), but on the kind of the item and, for two of them, the word.
  A clause on a kind that is not listed is a finding. Today only `approved` is followed by anything, so `open`/`todo`,
  `proposed`, `todo` and `dropped` now take them too, and a `proposed` decision takes the same ones as an `approved` one.

  | Clause | Item kinds | Detail |
  |---|---|---|
  | `settles` | decision | ` <question id>`, or ` P-Cnn`, or ` P-Cnn question[s] <numbers>` (numbers: `1, 4 and 7`, `2 to 5`) |
  | `modifies` | decision | ` <decision ids>` (replaces, extends or amends part of them, as `decisions.md` already defines it) |
  | `modified by` | decision, after `approved` only | ` <decision ids>` |
  | `supersedes` | decision | ` <decision id>` |
  | `revised` | decision, after `approved` only | ` YYYY-MM-DD` |
  | `see` | decision, question, research | ` <ids>` of any kind |

  So `approved` is one more bare word, and the questions of the first draft (which clauses follow the date, whether
  `proposed` may carry clauses, whether `settles P-Cnn questions` is grammar) become rows of the tables. The pattern's
  `clauses` group is a coarse envelope; the second pattern checks each clause against these two tables, and the kind of
  the item against the "Item kinds" column (question 3).
- **The pattern.** The line is read by this pattern (Python, named groups; the `clauses` group is then matched, in full,
  by a second pattern of the clause table). The status word and the clause words are the only places the grammar lives:

  ```python
  ID    = r"[A-Z]{2,3}-[DQRI]\d+"
  IDS   = rf"{ID}(?:(?:,[ ]|[ ]and[ ]){ID})*"
  DATE  = r"\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])"
  ITEM = re.compile(rf"""
  ^(?P<indent>[ ]*)-[ ]\*\*(?P<id>(?P<prefix>[A-Z]{{2,3}})-(?P<kind>[DQR])(?P<num>[1-9]\d*))\*\*
  [ ]\*\(
  (?:
      (?P<status>proposed|approved|superseded|dropped|todo|done|deferred)
  )
  (?P<clauses>(?:;[ ][^;)]+)*)
  \)\*
  [ ](?P<text>\S.*)$
  """, re.X)
  ```

  (`ID`, `IDS` and `DATE` are for the second pattern, which reads the clauses; no status word takes a detail.) The
  pattern does not know the kind of the word (`proposed` on a research topic), which clause may follow which word, or whether
  an id exists; the checks that exist today keep those, and the tables above are their rule.
- **`approved` carries no date.** Nothing but the approval guard reads it (`checks/approval.py`), git holds the date and
  the author of the commit that approved, and an agent that writes "today" cannot be checked. The date goes, from the tag
  and from the checks: `approved-date-invalid` and `approved-undated-new` are removed from `config.py`. `revised
  <date>` stays dated, since the date of a revision is the only record of it in the file. A newly approved decision is
  still reported by `notice[newly-approved]`, which compares with `HEAD` and does not read the date (question 4). The
  guard no longer compares a date: a tag-only edit that only removes the date of `approved <date>` at `HEAD` is not a
  change of the decision, so the migration below needs no bypass variable.
- **Checks.** Two new finding kinds join `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry) so the test that guards the
  list passes: `tag-malformed` (the line is an item, but its tag breaks the shape or the grammar of its word or clause;
  the message names the rule and the line) and `item-line-malformed` (a bullet in a `design.md` that starts with an id of
  a known prefix and a `D`, `Q` or `R` number, in any case, bold or not, with or without the colon, but is not read as an
  item). A malformed tag keeps the id registered, as a missing tag does today, so that text that cites it is not
  dangling; the item is not counted.
- **The existing tags.** About 230 `approved <date>` tags in this repository lose the date, and the three odd tags are
  rewritten as `modifies ID; supersedes ID` and `settles P-C66`, or exempted by id (question 1).
- **`extends` and `adds to` are `modifies`.** No check reads `extends` or `adds to`, and the guide already says that
  `modifies` covers a decision that "replaces, extends or amends part of an approved one" (`decisions.md`); a relation
  that changes nothing in the older decision is `see`. So the two clauses are removed, and `modifies` pairs with
  `modified by` as before. 37 approved tags in this repository carry `extends` or `adds to` (8 of them written after
  `modifies` existed on 2026-12-15).
- **The migration is a command, for every project that uses dq-design.** `dq-design migrate tags` (the name is question
  5) rewrites a project's design files to the new grammar. It is a dry run that prints each edit as a diff and changes
  nothing; `--write` applies them. It is idempotent (a second run finds nothing), refuses to `--write` over uncommitted
  changes to the files it would touch, so that the diff of the migration commit is the migration, and needs no bypass
  variable (see above). It makes only the edits that are mechanical:
  - `approved <date>` becomes `approved`, the date is dropped;
  - the id and the tag are separated by exactly one space (`**XX-Qn***(todo)*` becomes `**XX-Qn** *(todo)*`);
  - `extends <ids>` and `adds to <ids>` become `modifies <ids>`, and each named decision gains `modified by <this id>` in
    its tag (a tag-only edit of an approved decision, as `MI-D31` allows; the two tags must agree). Every one is
    `modifies`, none is downgraded to `see` (question 10);
  - `extends <ids>, which supersedes <id>` becomes `modifies <ids>; supersedes <id>`;
  - `done: research/<file>.md` becomes `done; findings research/<file>.md`;
  - `settled by <ids>`, `superseded by <ids>`, `open proposed by <ids>` and `deferred until <ids>` become
    `done; by <ids>`, `superseded; by <ids>`, `todo; proposed by <ids>` and `deferred; until <ids>` (about 19
    `settled by` and 15 `superseded by` in this repository);
  - `open` on a question becomes `todo` (this repository has none);
  - `folded into <id>` on a question becomes `superseded; by <id>` (healthly has one; this repository has none).

  Every other line the new grammar rejects is listed with its file and line and a reason, and left alone, for a person
  to fix or to baseline: a bare `; P-C66`, a detail on a word that takes none, a missing id, a lower-case or non-bold id.
  The command covers the files under `history/` too, since they are registered, and prints `nothing to migrate` for a
  project that is already clean. The way for a consumer is: upgrade, run `dq-design migrate tags`, read the diff, run
  it with `--write`, run `build --strict`, commit. The migration reference of the skill (`migrate.md`) and the release
  notes say so.
- **The ratchet.** A project that has such a line gets a new finding on its next release. Both kinds go to the baseline
  of a project that has them (`design-baseline.txt`), which only shrinks, so a consumer that has not yet migrated is not
  stopped; the migration then shrinks it (`baseline update`). `dq-design` has none today, apart from the three tags above
  and the dates; `healthly` must be checked when it bumps its pin, and the change goes in `CHANGELOG.md` (`TR-D5`) with
  the two kinds, the two removed kinds and the migration command named.
- **Text.** The status table and the "What a tag's detail holds" section of `model-files.md`, `conventions.md` and the
  guide say what is closed; the tests add one case per row of the probe above, and keep the clean cases (`ConfigTests`'s
  variant must still check clean).

What is not in this change: a rule on what the text says, the first-sentence cut at 300 characters (`OV-D17`), or a limit
on the number of clauses. The status words of a change and a goal (`Status: folded into`, `rejected`) are not tags of this
line and keep their spelling.

`P-C83` is accepted and its decisions `MI-D35`, `CX-D29` and `OV-D49` fix the tag `*(blocked by XX-In, XX-Rn)*`, which is
not implemented yet. This change spells it `*(blocked; by XX-In, XX-Rn)*`, so the decision that fixes the spelling
(`MI-D35`) is modified by it (`modifies MI-D35`, and the `modified by` of `MI-D35`, a tag-only edit the user approves) and
no consumer has a `blocked by` tag to migrate. `P-C83`'s implementation items write the new spelling.

## Questions to settle when accepted

1. *(done; by TC-D89)* The three approved decisions whose tag does not fit the grammar (two with
   `extends ID, which supersedes ID`, one with a bare `; P-C66`) get a tag-only edit each (to `modifies ID; supersedes ID`
   and `settles P-C66`), as for `modified by`, so the grammar has no exemption. The migration command makes the two
   `which supersedes` edits itself and lists the bare `; P-C66` for a person, since whether it means `settles` is a
   judgement.
2. *(done; by MI-D38)* `done` is a plain word with no detail; its file moves to a `findings` clause. The
   name `findings` is mine, because the file holds the findings of the topic; the user may pick another.
3. *(done; by MI-D38)* Which kinds may carry which clause? A question and a research topic take no
   clause that describes the item except `see`, every other such clause is for decisions only, and `modified by` and
   `revised` are allowed only after `approved`, as in the table. The clauses of a status word (`by`, `until`,
   `proposed by`, `findings`) are named by the user (2026-12-16), each belongs to the one or two words of its table.
   `folded` is merged into `superseded` (2026-12-16), which shows as a column of the Questions group.
4. *(done; by CX-D31)* With no date, a newly approved decision is still only a notice
   (`newly-approved`), as it is today beside the date checks. It does not become a finding: a finding cannot be fixed by
   anyone but the user and would only be baselined.
5. *(done; by TC-D89)* The migration command is `dq-design migrate tags`, a command of its own, because
   it writes design files, which `build` does not do beyond the generated pages.
6. *(done; by TC-D89)* The approval dates are not kept anywhere once they are dropped: they are in git,
   and the migration commit does not need a second copy.
7. *(done; by CX-D30)* The two finding kinds are in the ratchet as well as in `check`, so a project
   baselines them as it does every other kind.
8. *(done; by CX-D30)* A line that fails `item-line-malformed` still registers its id (so citations of
   it are not dangling) when the id is read with only its case or its bolding changed, and not if no id can be read.
9. *(done; by OV-D51)* The label of the new Questions column is `superseded`, and `settled` is
   renamed `done` in this change, so that the first letters of the group's columns differ. The finding kinds that start
   with `settled` (`settled-no-settler` and the others) keep their names, so that no baseline changes.
10. *(done; by MI-D38)* The migration turns every `extends` and `adds to` into `modifies`, and so gives
    each older decision a `modified by`. Every one is `modifies`, with no downgrade to `see`.
