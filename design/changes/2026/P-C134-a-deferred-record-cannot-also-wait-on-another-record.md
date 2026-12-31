# P-C134 A deferred record cannot also depend on another record

Summary: P-C134 Status: done Scope: CX Desc: A record cannot be both deferred and depend on another record, so a record that is put off until something else is taken up has no machine-readable link to it; add a way to defer a record and keep the dependency, so that the deferred record is revisited when the other one is handled.

- *Created:* 2026-12-30
- *Spawned:* `MI-D56`, `MI-D57`, `CX-D54`, `OV-D68`, `OV-D70`, `MI-I34`, `MI-I35`, `MI-I36`, `CX-I43`, `CX-I44`, `OV-I59`, `CX-D55`, `CX-I45`
- *Outcome:* A record can be put off and still name what it waits for: `*(deferred; until <ids>)*` (`MI-D56`), read by the model, the checks (`CX-D54`: unknown id, itself, cycle) and the overview (`OV-D68`). `ready` lists a record whose `until` records have left `deferred` under `revisit`, which replaces the waiting action `decide` (`OV-D70`). A change does not count a deferred record that it spawned (`MI-D57`, `CX-I44`), and a `done` change may name a deferred question or decision in a question tag (`CX-D55`, `CX-I45`). Done by `MI-I34`, `MI-I35`, `MI-I36`, `CX-I43`, `CX-I44`, `OV-I59` and `CX-I45`; the guide, the references and `CHANGELOG.md` describe it.

Raised by the user on 2026-12-30, while working on the tengri project (the checkout `C:\DQGitHub\tengri`, a change that makes one component find another), where a new question could not be answered until an older question was taken up.

## What was seen

In tengri, a question about the versioning of contract libraries is `*(deferred)*`, until the decision "no versioning in the first version" is reopened. A new question, whether the manifest of a component JAR carries the version of a contract, cannot be answered before the versioning question is, so it depends on it.

The user tagged the new question `*(blocked; by <the versioning question>)*`, and `build --strict` reported `blocked-by-deferred`: the question "is blocked by" a question "which is deferred, so the wait never ends; drop the blocker or take it up again". That is `CX-D29` (2): "waiting for something chosen not to do now never ends". Tagging the new question `*(deferred)*` instead is accepted, but then the dependency is only a sentence in its text. `deferred until` is an old spelling that `CX-D30` reports and tells the author to write `blocked; by`.

The word of a tag is one of its kind's (`MI-D37`), so `deferred` and `blocked` exclude each other, and the tool has no way to say both "put off" and "depends on that record".

## What a change that spawns a deferred record shows

Checked on 2026-12-30 (tengri, a change that spawns the deferred question above next to 13 decisions and 9 items):

- **The deferred record does not show up when the change is implemented.** `ready --ai --target <change>` printed `ready: 1, blocked: 9, waiting: 0` and listed no deferred record, and `ready --next --target <change>` named only the ready item. The deferred record is in no list: not ready, not blocked, not waiting.
- **It is counted as not done.** The same output said `13/23 done`, so the denominator holds the deferred record, and the change cannot reach `23/23` while it stays deferred.
- **It stops the change from being closed.** `change-unfinished` reports a `done` change whose spawned record is not finished (`src/dq_design/checks/cross.py`, reading the `finished` set of `model/docs.py`: `done`, `dropped`, `approved`, `superseded`), and `deferred` is not in it. So the change can be closed only after the deferred record is taken out of `Spawned` or settled, and nothing says so until `done` is set. (Read in the source, not run.)

So a deferred record in `Spawned` is invisible to an agent that implements the change, and then it makes the close fail.

The user's position (2026-12-30): a record becomes `deferred` only when the user says so, so a change that spawned a deferred record does not count it at all. This holds whatever tag form is chosen, and it is wanted for every deferred record in `Spawned`, with or without a dependency:

- It is out of the `done/total` count (tengri would read `13/22 done`), so the change can reach all done.
- `ready --target` does not list it as ready, blocked or waiting, and does not name it in another line (no "deferred, until <id>").
- `change-unfinished` does not report it, so it does not stop the change from being set `done`.
- It does not block implementing the change.
- It stays in `Spawned` (the change did create it) and stays on the deferred pages (`OV-D15`) and in the overview's deferred count.
- When the record is taken up again (it leaves `deferred` and is not finished) and its change is `done`, `change-unfinished` reports it again. That is wanted: the record is live again.
- It does not change `blocked-by-deferred` for an item of the same change that is blocked by the deferred record, nor `goal-needs-deferred`.

## What is wanted

A way to defer a record and keep it dependent on another record. The aim, in the user's words: when the other record is handled, the deferred one can be revisited. Today nothing tells the author that the versioning question has come back and the new one can be looked at again.

What a solution has to give:

- The dependency is part of the tag, so `check` and `ready` can read it, not a sentence that the tool cannot see.
- A deferred record that has such a dependency is not reported as `blocked-by-deferred`, and is not counted as waiting for an answer that cannot come.
- When the record that it depends on is handled, `ready` (and the overview) says that the deferred record can be revisited.

The shape is for the discussion. Ideas, none decided:

1. A clause on `deferred`, for example `*(deferred; until <id>)*`. It reuses the old spelling `deferred until` in a closed form, which `CX-D30` would have to stop reporting for the clause form. The record is revisitable when the record that it names leaves `deferred` or is finished.
2. A second clause on `deferred` with another name, for example `*(deferred; depends on <id>)*`, which leaves the `until` spelling alone.
3. Keep `blocked; by` and relax `blocked-by-deferred` to a notice when the blocked record is a question or a research topic, which says that the blocker is deferred and so is the wait. The tag then carries no sign that the record is itself put off.

## Questions to settle when accepted

1. *(done; by MI-D56)* Which form of tag: option 1, the clause `*(deferred; until <id>)*`. The old spelling `deferred until` (no semicolon) stays reported by `CX-D30`.
2. *(done; by MI-D56)* When is the deferred record revisitable: when the record that it names is no longer `deferred`, whether or not that record is finished. Then the author retags it by hand (`blocked; by <id>` while the named record is unanswered, `todo` or `proposed` otherwise).
3. *(done; by MI-D56)* Which kinds may take the clause: the four that can be deferred (changes, questions, research topics, decisions). Items and goals do not.
4. *(done; by MI-D56, OV-D68, OV-D70)* How do `ready`, the overview and the deferred pages (`OV-D15`) show a deferred record that depends on another, and one that can be revisited? The deferred pages show "deferred until <id>", and "can be revisited" once the named record has left `deferred`; `ready` and the overview list the revisitable ones in a line of their own, not as ready, blocked or waiting.
5. *(done; by MI-D56, CX-D54)* What happens to a record that is already `deferred` with its dependency in prose? Nothing automatic: no migration and no check for the prose; the author adds the clause by hand (the tengri question is one).
6. *(done; by CX-D54)* Do the cycle check (`CX-D29` (3)) and `goal-needs-deferred` read the new dependency? The cycle check reads it (a loop of `deferred; until` records is reported, since none could be revisited); `goal-needs-deferred` is unchanged.
7. *(done; by MI-D57)* When a change spawns a deferred record, the change does not count it: not in `done/total`, not in `ready --target`, not in `change-unfinished`, and it does not block implementing the change (see "What a change that spawns a deferred record shows"). Kept in this change (the user, 2026-12-30), not split into a change of its own.
8. *(done; by CX-D55)* Reopened on 2026-12-30: P-C134 covered the `Spawned:` list only. In tengri, change P-C23 has a question that is settled by a deferred question (`*(done; by <that question>)*`), and `change-question-ref` (`CX-D15`) still rejects it in a `done` change, because it allows only a `done` question. Should a `done` change accept a deferred question? Proposed: yes, a deferred question only (`CX-D55`).
