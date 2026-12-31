# Decisions, questions and changes: the procedures

A shorter statement of the procedures in `conventions.md` (status tags, "Approved decisions are guarded", "Changes"), which stays the full contract. Rules that hold everywhere ("IDs are permanent", "Only the user approves") are in the guide.

## A change records an idea

A change records an idea, not every piece of work. An idea or request the user wants recorded for later, or one that still needs working out, becomes `<docs>/<changes>/<year>/<id>-<slug>.md` (next project change number, status `open`, a `Created:` date matching the year folder, and a `Scope:` of `project`, a layer letter, or a subsystem prefix). `Spawned:` names every question, decision, research topic, or implementation item that answers the change, including pre-existing implementation items that already cover part of it, which may be listed while the change is still `open`. When taken on, it becomes `accepted` (with `Spawned:` non-empty); it is `done` only when everything in `Spawned:` is finished, with an `Outcome:`. When the user asks directly for a specific decision or implementation, write the decision and the implementation item without a change.
{{if.ids}}
- Take the number of every new change, decision, question, research topic or implementation item from `dq-design next-id <series>` (such as `P-C` for a change), never by looking for it. Take all the numbers of a change in one call (`next-id TC-D:3 TC-I:2 P-C`). If `next-id` fails (exit 1), wait until the remote can be reached or ask the user; never number by looking at the tree.

## Superseding a decision

To consolidate a base decision and the decisions that modify it into one new decision, write the new decision with every part that still holds, tag it `*(approved; supersedes XX-D2, XX-D3)*` (new id XX-D4) once the user approves it (`MI-D51`), and give each old decision `*(superseded; by XX-D4)*`; the user reviews the new text, which the tool cannot check. Archive the old bodies as below.

When you supersede a decision, review every decision that cites it (`dq-design search <id>` lists the citers), and run a topic search (`dq-design search <word>...`, `--history` included) for decisions that depend on it without citing it. A decision whose own rule would change is superseded too, and the decisions citing it are reviewed the same way. An approved decision that only needs its citation corrected (`cites-superseded`) may be revised, only with the user's approval: show them the new text, and once they approve, make the edit so that it cites the new decision and says which one that supersedes, and add `; revised YYYY-MM-DD` (today's date) to its tag, or, when the tag has the clause already, replace its date by today's (`CX-D44`).

When a decision becomes `superseded`, run `dq-design archive` in the same step: it moves the body of the superseded decision into `archive.md` and leaves the stub (`TC-D108`). Show the user the diff and do not commit until they have reviewed it (the approval guard allows the move only because the text is identical).

After a consolidation (a new decision with `supersedes`), run `dq-design consolidate <new id>` right after the archive, in the same step: it repoints the citations of the superseded decisions to the new one, in the design files and the sources, leaves the history sentences, the `supersedes`, `superseded by` and `settles` clauses, the tag of the new decision (but for the `modified by <id>` of each decision whose `modifies` clause it repointed to the new one, `TC-D114`), the change, goal and research findings files and the archive alone (the `see`, `modifies` and `modified by` clauses of a tag are repointed, and each decision that the new one modifies gains `modified by <new id>`), and adds `; revised YYYY-MM-DD` (or replaces the date of the clause) to each approved decision it edits (`TC-D110`, `TC-D111`, `TC-D113`; the user's approval of the new decision covers it). Read its report. Under "Clause numbers to review" it lists each repointed citation that kept a clause number (`TC-D33 (2)`): the new decision numbers its clauses differently, so check each against the new text and correct the number by hand (`TC-D115`). Leave the diff for the user to review before any commit.

## Modifying part of a decision

Search first (`dq-design search <word>...`, then `show` the hits) to find the decision to modify, so that you do not write a duplicate.

When a new decision changes part of an approved one (it replaces, extends or amends part of it, and the rest of the old one stands), put `modifies XX-Dn` in the new decision's tag (`*(approved; modifies XX-Dn)*`), not only a sentence in its text; `extends` and `adds to` are not clauses. The approved decision then gains `modified by <new id>` in its tag, a tag-only edit (`*(approved; modified by XX-Dm)*`). The user's approval of the new decision is also the approval of this edit, so make it in the same step and do not ask again; it covers only the ids named by that decision's `modifies` clause. Both decisions stay `approved`; several ids are separated by `, ` or ` and `.

## Settling a question

When the user settles a question, add a decision to the owning subsystem's `design.md` tagged `*(approved; settles XX-Qn)*` (`approved` has no date: git holds it), and change the question's tag to `*(done; by XX-Dn)*`. A question is done by a decision.

## Putting a record off

Only the user puts a record off. A decision, question, research topic or change the user chooses not to do now is tagged `deferred`, with `; until <ids>` (`*(deferred; until XX-Qn)*`, a change `Status: deferred; until P-Cn`) when something brings it back: the ids are records that can be deferred, and the record is revisitable, and listed by `ready` under `revisit`, once none of them is `deferred`. Write `blocked; by <ids>` instead for a record that waits on other work. A deferred record in a change's `Spawned:` is not counted in the change's progress.

## Taking on a change

When the user asks you to implement, accept or work on a change (such as `P-C28`), follow these steps in order. Before step 3, run `dq-design search <word>...` on the change's topic, so that you modify or supersede the decision that already settles it instead of writing a second one.

1. **Accept the change.** Set its status to `accepted`.
2. **Put every open question to the user, and wait.** Ask each one in the change's `## Questions to settle when accepted` section. Never answer one yourself and never start coding before the user has answered. Tag each answered question `*(done; by <id>)*` with the decision, implementation item or question that settles it.
3. **Record the decisions and items.** Write each decision the user made (the user approves it; see "Only the user approves" in the guide) and each implementation item, and list them all in `Spawned:` (`build --strict` reports an `accepted` or `done` change that names nothing there).
4. **Ask whether to commit the acceptance** (the change set to `accepted`, the answered questions, the recorded decisions and implementation items), only when the change is accepted without being implemented. If the user's prompt explicitly says to commit, commit without asking. Otherwise commit only when the user answers yes. The commit message is the user's to approve. When the change is also to be implemented, skip this step: the workflow of step 5 has its own question about committing.
5. **Implement** the implementation items: run `dq-design skill --implement` and follow it.
6. **Mark the change `done` last,** once everything in `Spawned:` is finished, with an `Outcome:`. A `done` change's question tags must name an approved decision, a `done` item or a `done` question.

## Writing a title

A decision, question or research topic starts its text with a title (`MI-D54`, `CX-D52`, `TC-D121`): a few words that name the rule, in bold, with the full stop inside the bold, 80 characters at most counted over the words and the full stop. Write a new record with the title alone on its line and the text from the next line, indented two spaces as the continuation of the list item (`MI-D55`):

```text
- **XX-D5** *(proposed)* **One instance.**
  The service refuses to start twice.
```

A record whose text follows the title on the same line is still valid and raises no finding; never move the text of an existing record. The title names the rule, so `One instance.`, not `Decision about instances.`; it is not a sentence that repeats the first line of the text. `list`, `show` and `ready` print it in place of the cut first sentence, and an untitled record (a project that has `[checks] titles = false`) still prints its first sentence. A superseded decision keeps its title in the stub and in `archive.md`. Never add a title to an approved decision on your own: the approval guard refuses it, and the user adds it with the bypass variable.

## Keeping a decision short

A decision states the rule and no more. Wrap it at about 120 columns, the continuation lines indented by two spaces. The reasons, the alternatives and the trade-offs go in a rationale file, not in the decision.

- **Several points are one numbered list.** Write at most one list per decision, each point on its own indented line as `1. `, `2. `, never `(1) ... (2) ...` run together in a paragraph. A second list, or a list nested in a point, is `decision-multiple-lists`: merge the points or move them to the rationale file.
- **The rationale file** is `rationale/<id>.md` in the subsystem folder, beside `research/`. The tag of the decision says `rationale` (`*(approved; rationale)*`); a file without the clause is `rationale-orphan`, and the clause without the file is `rationale-missing`. `show <id>` prints only a `Rationale: <path>` line after the decision; `show <id> --rationale` prints the file as well. Do not open the file unless the user asks.
- **The limit** is `[checks] decision_max_chars` (default 1400, about 12 lines of 120 columns), counted over the text of the decision with each line trimmed and the lines joined by one space. A longer decision is `decision-too-long`, which fails the build unless the finding is in the baseline. Never add a finding to the baseline to get past it; shorten the decision.

### Shortening an existing decision

Do it in place, an approved decision too: a supersession would add a decision and make the file bigger.

1. Rewrite the decision to the rule, with its points as one numbered list.
2. Move the reasons to `rationale/<id>.md`.
3. Add the `rationale` clause to the tag.
4. Run `dq-design build --strict`. The approval guard refuses the edit of an approved decision, which is meant. Leave the diff for the user, who reviews it and commits with the bypass variable (`[approval] bypass_env`) set. Never set the variable, and never commit.
