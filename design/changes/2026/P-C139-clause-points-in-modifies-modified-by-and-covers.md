# P-C139 Clause points in modifies, modified by and Covers

Summary: P-C139 Status: done Scope: project Desc: a tag and a `Covers:` field name only ids, so which point of a decision is modified or implemented is written in prose that no tool reads.

- *Created:* 2026-12-31
- *Spawned:* `MI-D60`, `MI-D61`, `MI-D62`, `CX-D58`, `TC-D139`, `CX-D59`, `TC-D140`, `MI-I41`, `MI-I42`, `MI-I43`, `MI-I44`, `CX-I48`, `CX-I49`, `TC-I143`, `TC-I144`, `TC-I145`
- *Outcome:* `modifies`, `modified by` (`on (points)`), `see`, `Covers:` and `Builds On:` take points, read by one reader and written by one writer (`MI-D60`, `MI-D62`); `decision-point-unknown` reports a point the decision lacks (`CX-D58`); `consolidate` holds an entry with points as a block and `migrate tags` keeps it (`TC-D139`). The run also superseded `CX-D45`: a repeated id in `Covers:` or `Builds On:` is `implementation-malformed` (`CX-D59`) and `consolidate` merges it (`TC-D140`).

Raised by the user on 2026-12-31, in a review of the consolidation of a new decision (never committed) that superseded
`CX-D20`, `CX-D21` and `CX-D47`. Optional and later; it benefits from the clause map of `P-C138` (the modified points of a base are half of
that map), and `P-C138` does not need it.

## What the review found

1. **`Covers:` names only ids.** An item that implements part of a decision cannot say which part.
2. **`modifies` and `modified by` hold only decision ids** (`tag_grammar.py`: a list of ids separated by `, ` or
   ` and `). Which point is changed is in prose, as `CX-D47` wrote it ("It modifies `CX-D20` (1)"). `modified by` is
   added to the base by the tool (`TC-D113` (2)) and never written by hand.

## What the user wants

- **(a) Clause-level `Covers`.** An item may name the points it implements (`Covers: CX-D20 (3, 4)`); a bare id means
  the whole decision. A consolidation with a clause map repoints the item to the new points, or lists it when a point it
  covered was dropped; the items of a dropped point are found exactly; `Done when` and Coverage could be checked against
  the points.
- **(b) Clause points in `modifies`.** `modifies CX-D20 (2)`: the modifier names the points of the base that it changes.
  A consolidation of a base and its modifiers then knows which base points were replaced, and `show` could mark them.
- **(c) A generated `modified by`** that carries the points, so the two halves cannot drift.
- **(d) One model of the tag, read by one function.** Decided by the user on 2027-01-01 with the point
  groups `(2)` (question 1); the user prefers one consistent model produced by one parse function and used in every
  place, whether it is built on regular expressions or a parser. Today only `read_item_line()` gives a model (`ItemTag`,
  whose clauses are detail strings), and about ten other places find the tag with their own `[^)]*` or `[^;)]+`
  patterns, which fail on an inner `)`. The change makes `read_item_line()` (and a `read_tag()` for a tag found
  without the whole line) the only reader: its model holds each clause parsed (a `modifies`, `modified by` or
  `Covers` entry is an id and a list of points, not a string), and the other places call it instead of matching the tag
  themselves. What they change goes through one writer that renders a tag from the model and leaves the rest of the line
  as it was. The shared `<clause-text>` pattern below lives inside that function and nowhere else.
- **(e) A clearer message for a clause given twice.** `MI-D38` (3) already says that a clause appears at most once in a
  tag, and `_check_tag()` already reports a repeat as a reason of `tag-malformed` (test "tag-malformed#clause twice").
  It stays a reason of `tag-malformed`, not a new finding kind (a new kind needs `config.py` and a `CHANGELOG.md`
  entry, `TR-D5`). Only the message changes, because today it says "give it once, with its ids in one list", which is
  wrong for a clause that takes one value. A clause that takes a list (`by` after `done` or `blocked`, `proposed by`,
  `until`, `modifies`, `modified by`, `supersedes`, `see`, and `settles` with question ids): the message says to merge
  the repeats into one clause and shows the merged text, joining the points of an id named in both
  (`modifies CX-D20 (1); modifies CX-D20 (2)` becomes `modifies CX-D20 (1, 2)`). A clause that takes one value (`by`
  after `superseded`, `settles P-Cnn`, `findings`, `revised`, `rationale`): the message says to remove one of them,
  since there is nothing to merge. `MI-D38` (3) is not changed. The reader (d) does the detection, so the message is
  built in one place, and a test covers each of the two cases and the merge of points.
- **(f) Common readers of a list of references.** Today no function reads "a list of decision ids" once. Each place
  has its own: `_mod_ids()` in `checks/approval.py` (two regexes and `decision_id_re.findall`), `_clause_ids()` in
  `model/docs.py` (`findall` with duplicates removed), `_list()` in `item_grammar.py` (the `Covers` and `Blocked By`
  lists, which also keep a free note in parentheses after an entry), `_ids()` in `change_grammar.py`, the `_list()`
  and `_DETAIL` patterns of `tag_grammar.py`, and `numbers_in()` in `consolidate.py` (the numbers of a prose
  citation, with ranges). The change adds, in one pure module next to the grammars, two readers and one writer:
  `read_decision_refs(text)` for a `<decision-ref-list>` (and the same with `on`, for a `<carrier-ref-list>`),
  `read_any_refs(text)` for an `<any-ref-list>`, and `format_refs(refs)` that writes a list back. A reference in the
  model is an id and a tuple of points (empty: the whole decision). A reader returns the list of references, or the
  reasons that it is not one (as `Malformed` does), so that a clause check, the `Covers` check and `Blocked By` use the
  same code and give the same messages. The ad hoc readers above are removed in favour of them, and the model of
  item (d) holds these references in its clauses.
- **(g) The guidance stops mentioning the note in `Covers`.** The note is still accepted and read (question 7), so
  `healthly` keeps working, but no text tells an author to write one. Removed from: `docs/conventions.md` (line 492)
  and `docs/model-files.md` (line 286) and their copies in `src/dq_design/skill/references/`, the docstring of
  `item_grammar.py` (the example with a note after the id), its `Covers:` message (the reason that says "each
  optionally followed by one balanced parenthetical note"), and the `CHANGELOG.md` entry of this change, which says
  only that a number-only parenthetical is now read as points. The approved `MI-D44` (3) and `MI-D47` are not edited:
  the new decision that modifies `MI-D44` (3) says what a `Covers` entry is (an id and optional points) and leaves the
  note out, and the tests of the note stay as tests of compatibility. Where an author says what part of a decision an
  implementation item takes, see question 8.

## The grammar

A pseudo BNF. `{ x }` is zero or more, `[ x ]` is optional, `|` is a choice, a quoted string is literal text, and
`(* ... *)` is a comment. The first block is the reusable part (the points and the reference with points); the second
is the whole first line of a decision, question or research topic with the change applied. Words in `<angle brackets>`
are productions. `tag_grammar.py` keeps the closed details of each clause (`_DETAIL`); this is what they become.

### The clause reference with points (reused)

```
<sep>          ::= ", " | " and "                       (* interchangeable, as SEP in tag_grammar.py *)
<number>       ::= "1".."9" { "0".."9" }                (* a point: a number, no ranges (MI-D41 (2)) *)
<points>       ::= <number> { <sep> <number> }          (* "2", "2, 3 and 4" *)
<point-group>  ::= "(" <points> ")"                     (* the only parentheses a tag may hold *)

<prefix>       ::= <capital> <capital> [ <capital> ]    (* "CX", "TC", "MI" *)
<decision-id>  ::= <prefix> "-D" <n>
<question-id>  ::= <prefix> "-Q" <n>
<research-id>  ::= <prefix> "-R" <n>
<impl-id>      ::= <prefix> "-I" <n>
<change-id>    ::= "P-C" <n>
<goal-id>      ::= "P-G" <n>
<any-id>       ::= <decision-id> | <question-id> | <research-id> | <impl-id> | <change-id> | <goal-id>

<decision-ref>      ::= <decision-id> [ " " <point-group> ]       (* a bare id is the whole decision; as a citation "CX-D20 (2)" *)
<decision-ref-list> ::= <decision-ref> { <sep> <decision-ref> }

<carrier-ref>       ::= <decision-id> [ " on " <point-group> ]    (* the points are of the decision that carries the tag *)
<carrier-ref-list>  ::= <carrier-ref> { <sep> <carrier-ref> }

<any-ref>           ::= <decision-ref> | <question-id> | <research-id> | <impl-id> | <change-id> | <goal-id>
<any-ref-list>      ::= <any-ref> { <sep> <any-ref> }             (* only a decision can have points *)
```

Two forms. `<decision-ref>` (used by `modifies` and `Covers:`) puts the points right after the id they belong to, as
every citation reads. `<carrier-ref>` (used by `modified by`) needs `on`, because the points are not those of the id
beside them: in `modified by CX-D47 (2)` the `(2)` would read as a point of `CX-D47`, but it is a point of the decision
that carries the tag. The tool writes `modified by`, so nobody types the odd form by hand. One id is named at most once in a
list (the rule of `supersedes`, MI-D51 (1), for `modifies` and `modified by` too, with its points in the one entry). A
named point must exist in the decision (`clause_points()`).

### The tag, as the one parse function reads it (d)

```
<tag>          ::= "*(" <status> { "; " <clause> } ")*"     (* ends at the first ")*" outside a point-group *)
<clause-text>  ::= { <char> | <point-group> }               (* one or more; <char> is any character except ";" "(" ")" *)
```

`<clause-text>` is the text of one clause, with a `<point-group>` allowed in it; it replaces `[^)]*` and `[^;)]+`. The
whole text of the tag is `<status>` followed by clauses separated by `"; "`. A `;` is never inside a group. Only
`tag_grammar.py` holds this definition. Other modules do not match a tag: they call the reader and use its model.

### The first line of a design record item

```
<item-line>    ::= <indent> "- **" <item-id> "** " <tag> " " <text>
<item-id>      ::= <decision-id> | <question-id> | <research-id>

<status>       ::= "proposed" | "approved" | "superseded" | "deferred" | "blocked"     (* decision *)
                 | "todo" | "done" | "dropped" | "superseded" | "deferred" | "blocked"   (* question *)
                 | "todo" | "done" | "deferred" | "blocked"                              (* research topic *)

<clause>       ::= "by " <by-detail>                                  (* required by done (question), superseded, blocked *)
                 | "findings research/" <file> ".md"                  (* required by done (research topic) *)
                 | "until " <until-list>                              (* optional after deferred *)
                 | "proposed by " <decision-list>                     (* optional after todo (question) *)
                 | "settles " <settles-detail>                        (* decision *)
                 | "modifies " <decision-ref-list>                    (* decision: CHANGED, points of the named bases *)
                 | "modified by " <carrier-ref-list>                  (* approved decision, written by the tool: CHANGED *)
                 | "supersedes " <decision-list>                      (* decision, ids only, each once *)
                 | "revised " <date>                                  (* approved decision *)
                 | "see " <any-ref-list>                              (* any design record item: CHANGED, a decision may have points *)
                 | "rationale"                                        (* decision, alone *)

<by-detail>    ::= <decision-or-research-list>      (* status done, a question *)
                 | <decision-id>                    (* status superseded, a decision *)
                 | <question-id>                    (* status superseded, a question *)
                 | <any-list>                       (* status blocked *)

<settles-detail> ::= <question-id> { <sep> <question-id> }
                   | <change-id> [ " question" [ "s" ] " " <points> ]

<decision-list>  ::= <decision-id> { <sep> <decision-id> }
<any-list>       ::= <any-id> { <sep> <any-id> }
<until-list>     ::= ( <decision-id> | <question-id> | <research-id> | <change-id> )
                     { <sep> ( <decision-id> | <question-id> | <research-id> | <change-id> ) }
<decision-or-research-list> ::= ( <decision-id> | <research-id> ) { <sep> ( <decision-id> | <research-id> ) }
<date>         ::= <year> "-" <month> "-" <day>
```

Each clause name at most once in a tag. `modified by` and `revised` follow `approved` only. `<status>` words are fixed
(`TC-D81`). The clauses that change are `modifies`, `modified by` and `see`: their ids become `<decision-ref-list>`,
`<carrier-ref-list>` and `<any-ref-list>`, so every existing tag is still valid. `supersedes` stays ids only, because a
decision is superseded whole; `by` (after `blocked`), `until`, `proposed by` and the rest name whole records (question
6). In `modified by Y on (2)` on decision X, the point 2 is a point of X, the carrier; in `modifies X (2)` it is a point of X, the id beside it.

### `Covers:` of an implementation item (not a tag)

```
<covers-field> ::= "Covers: " ( <decision-ref-list> | "none (" <reason> ")" )
```

The same `<decision-ref-list>`; the field is in `implementation.md`, not in a tag, so the parentheses of
`none (<reason>)` are not part of this change. The field is written as a bullet (`- *Covers:* ...`) with the ids
often in backticks, and it already allows one free note in parentheses after an entry; a parenthetical of numbers
only is the points and any other is the free note, which stays accepted but is no longer documented (question 7,
item (g)).

### `Builds On:` of an implementation item (not a tag)

```
<builds-on-field> ::= "Builds On: " [ <any-ref-list> ]
```

The same `<any-ref-list>` as `see`. `Blocked By` and `Implementation Item Dependencies` stay ids only.

### Examples

Only the tag is shown, because a whole line of this shape in a change file would be read as a design record item:

```
on the modifier:   *(approved; modifies CX-D20 (1, 2), CX-D21 (3); revised 2027-01-01)*
on CX-D20:         *(approved; modified by CX-D47 on (1, 2))*
on CX-D21:         *(approved; modified by CX-D47 on (3))*
a Covers field:    Covers: CX-D20 (3, 4), CX-D21
```

## Notes for the questions below

- **The number's direction.** In `modifies X (2)` the number is a point of X, as every citation reads. In the reverse
  link the number is also a point of the base, but `modified by Y (2)` would read as a point of Y, so the reverse link
  alone takes `on`: `modified by Y on (2)` (decided by the user on 2027-01-01: two forms).
- **Several points of one id, several ids.** `modifies CX-D20 (2, 3 and 4), CX-D21 (1)`: an entry is an id,
  optionally followed by a parenthesised run of numbers (single numbers, no ranges, as `NUMBERS` and `MI-D41 (2)` have it).
  The `)` ends the run, so a `,` or `and` inside the parentheses separates numbers and one outside separates entries.
  `;` cannot separate, because `repoint_clauses()` splits the tag on `; `, and the splitting of entries must skip
  commas inside parentheses. The form is `<id> (n)` for `modifies` and `Covers`, and `<id> on (n)` for `modified by`. Parentheses match
  how points are cited in prose; the form without them (`on 2, 3 and 4`, like `settles ... questions 1, 4 and 7`) was
  considered and not taken.
- **Parentheses inside a tag.** A tag is `*( ... )*`, so the tag ends at the first `)*` and an inner `(2)` is
  unambiguous. The patterns are the problem: the tag grammar (`ITEM` with `[^;)]+`, `_ENVELOPE`, the shape checks and
  the pattern near line 327 in `tag_grammar.py`), `guard_tag_re` in `grammar.py`, `QUESTION_TAG_RE` in `model/docs.py`,
  `TITLED_LINE_RE` in `model/show.py`, `archive_move.py`, `migrate_tags.py`, `cross.py` and `_mark_revised()` in
  `consolidate.py` all read the tag as `[^)]*`, so on `... (2))*` they fail to match (malformed, or skipped).
  `TAG_RE` in `approval.py` is non-greedy and survives. Item (d) replaces them all by the one reader, and a test
  must show that every place that reads a tag accepts an inner pair.
- **A silent failure to test.** `repoint_clauses()` compares each piece of a clause to an old id, so `CX-D20 (2)` would
  not be repointed and would stay on the superseded decision; the `_list(DEC)` validator rejects it too.
- **The reverse link.** `tag_grammar.add_modified_by` writes the entry with the points of the `modifies` entry on the
  other side, leaves an equal one alone (a second `consolidate` run changes nothing) and does not rewrite a different
  one: `modifies-mismatch` reports it, comparing points (`TC-D139` (1)). There is no merge, because `modifies` names an
  id once, so the entry has one source.
- **Checks.** A named point must exist in the decision (`clause_points()`); a second check, that every point of an
  approved decision is covered by some item or by `none` with a reason, is a later step.
- **Guard and migration.** The approval guard accepts only an id repoint in a tag; a point inside a tag is new.
  `migrate tags` and the repointing of `see`, `modifies` and `modified by` (`TC-D111`, `TC-D113`) keep the points or
  hold them like a citation with a clause number (`TC-D130`).

## Questions to settle when accepted

1. *(done; by MI-D60, MI-D62)* Which syntax: `on` (preferred so far) or brackets? Settled by the user: parenthesised points, `modifies CX-D20 (2, 3 and 4)` and `Covers: CX-D20 (2)`, with `on` only in the reverse link (`modified by CX-D47 on (2)`), and one tag model read by one function (d).
2. *(done; by MI-D60)* Is a point optional everywhere (a bare id means the whole decision)? Settled by the user on 2027-01-01: yes, in
   `modifies`, `modified by` and `Covers`. A bare id in `Covers` implements the whole decision (the later check counts
   all its points as covered); a bare id in `modifies` changes the base in a way it does not say, and a consolidation
   treats the whole base as affected; a bare `modified by` entry is written when the modifier's entry was bare. No
   requirement of points for a new decision now; a later ratchet finding may ask for them when a base has several.
3. *(done; by MI-D60)* May a modifier change points of the base and also say which of its own points do it? Settled by the user on
   2027-01-01: no. A `modifies` entry names only the points of the base. Which of the modifier's own points does the
   change stays in its prose. No check needs the mapping, `modified by` would need a third number with its own
   direction, and the modifier's points can renumber. A bare entry stays valid, so an optional suffix can be added
   later (for example if the clause map of `P-C138` needs the mapping) without breaking anything written now.
4. *(done; by CX-D58, TC-D139)* What happens when a base is edited and its points renumber (an approved decision is held, so rarely)? Settled by
   the user on 2027-01-01: no new mechanism; three parts already cover it. (1) An approved decision cannot renumber:
   the approval guard reports any change to its text, and the one exception, correcting a citation with `revised
   <date>`, must not add, remove or reorder a point. (2) A point that no longer exists is a finding: the check that a
   named point must exist (`clause_points()`) reports every entry that names it, including an entry that names a point
   of a proposed decision that was edited afterwards. (3) Real renumbering goes through a consolidation, where the
   clause map of `P-C138` repoints the entries (`CX-D50` (1)); this change only gives an entry the point to repoint.
   One gap is accepted: a point edited in place that keeps its number, in a decision that is not yet approved, cannot
   be detected. No finding for "base edited after the reference was written" is added, because it would need the
   history of what the reference meant.
5. *(done; by MI-D61)* Does the Coverage table take points too, or only `Covers:`? Settled by the user on 2027-01-01: only `Covers:`.
   The Coverage table is unchanged. Points in the table would repeat what `Covers` says, by hand, and the two could
   drift; the later check that every point of an approved decision is covered reads the union of the points of the
   `Covers` fields; the test names are a prefix by decision. `coverage-mismatch` compares ids only, so an item that
   covers `CX-D20 (3, 4)` matches a row that names it for `CX-D20`, and a decision covered in parts by two items is
   two items in the one Item cell. `show` and `ready` may print the points from `Covers` later; that is display, not
   grammar.
6. *(done; by MI-D60)* Which clauses and fields take an `<any-ref-list>` (so that a decision in it can carry points)? The candidates are
   `see`, `by` after `blocked`, and the `Builds On` and `Blocked By` fields. Settled by the user on 2027-01-01: `see`
   and `Builds On` take it. `by` after `blocked`, `Blocked By`, `until`, `proposed by` and `Implementation Item
   Dependencies` stay ids only, because they mean waiting on a whole record, and a point cannot be unfinished. `by`
   after `done` on a question (`done; by CX-D20 (2)`) is left out for now; a bare id stays valid, so it can be added
   later. Only a decision id can carry points: a point on any other kind is malformed. A consolidation's clause map
   repoints the points of a `see` entry, and an entry that names a dropped point is listed for review.
7. *(done; by MI-D61)* `Covers` already lets an entry be followed by one free note in parentheses (`` `MI-D44` (what the implementation
   item takes from it) ``). How is a point group told from a note? Settled by the user on 2027-01-01: by content. A
   parenthetical of numbers only (numbers separated by `, ` or ` and `) is the points; any other parenthetical is the
   note; an entry may have both, points first. Survey of the projects that use dq-design (2027-01-01): only `healthly`
   has notes (262 of 314 `Covers` lines, in all 25 of its `implementation.md` files); `mobiley`, `medialy`,
   `financial-modelling` and `tengri` have none (their only parentheses are `none (<reason>)`); no note anywhere is
   numbers only, so no existing line changes its meaning. The note stays accepted and read, so `healthly` keeps
   working, but the guidance stops mentioning it (item (g)).
8. *(done; by MI-D61)* Where does the text that says what an implementation item takes from a decision go, now that the guidance no longer
   offers the note? The candidates: the `Done when` bullets (nothing reads them today, so no grammar changes); a new
   field; or a column of the Coverage table. Settled by the user on 2027-01-01: `Done when`, one bullet per decision
   or point, beginning with the reference (`` `CX-D20 (2)`: the rule in a few words ... ``), and where the point already says it, nothing at all.
