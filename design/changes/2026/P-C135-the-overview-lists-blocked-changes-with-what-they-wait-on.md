# P-C135 The overview lists blocked changes with what they wait on

Summary: P-C135 Status: done Scope: OV Desc: the "Changes: open and accepted" section of `design-overview.html` (and of `STATUS.md`) lists blocked changes too, under the heading "Changes: open, accepted and blocked", with `blocked` in the status column and a first description line that says what the change is blocked on.

- *Created:* 2026-12-30
- *Spawned:* `OV-D71`, `OV-I60`
- *Outcome:* The overview lists blocked changes (`OV-D71`): the heading is "Changes: open, accepted and blocked", the status column reads `blocked`, and the description starts with `Blocked on <ids>.`, in the HTML page and in `STATUS.md`; the JSON is unchanged. Done by `OV-I60`.

Raised by the user on 2026-12-30: a change that is `blocked; by <ids>` is not shown in the overview today, so a reader of
`design-overview.html` cannot see that it exists or what it waits on. Show it.

The request:

- The section "Changes: open and accepted" becomes "Changes: open, accepted and blocked", and lists the changes whose
  status is `blocked` as well as the `open` and `accepted` ones (`OV-D14`, `OV-D56`).
- The status column of a blocked change shows `blocked`.
- The description cell of a blocked change starts with one sentence that says what it is blocked on (the ids in its
  `Status: blocked; by ...`), and after that sentence it holds the description the other changes show today.

Where it lands: the list is built in `src/dq_design/output/html.py` and `markdown.py` (`LIVE_CHANGE`), and `OV-D14`
(approved) says which changes the list holds, so the change needs a new decision that modifies `OV-D14`, and probably
`OV-D48` and `OV-D62` (the table of open and accepted changes and its Spawned column), plus the heading wording wherever
the manual or the tests quote it.

## Questions to settle when accepted

1. *(done; by OV-D71)* Does `STATUS.md` change the same way as the HTML page? I recommend yes: both lists are built from the same set
   (`OV-D14`), and a difference between them would be a new thing to explain.
2. *(done; by OV-D71)* Does the first line name only the ids (`Blocked on <id> and <id>.`), or the id with its title? I recommend the ids
   with their titles when the id is known to the model, as `ready` prints them, and the bare id otherwise.
3. *(done; by OV-D71)* Does the JSON (`OV-D2`) change? It already lists every change with its status, so I recommend no change to it.
4. *(done; by OV-D71)* Does the sort of `OV-D56` (by change number, ascending) stay, with the blocked changes in it? I recommend yes, with no
   separate group.

## To record when accepted

- A decision (proposed; modifies `OV-D14`) for the heading, the changes listed, the `blocked` status word and the
  first description sentence.
- An implementation item for the two renderers, with a test that builds a fixture holding a blocked change and asserts
  the heading, the status and the first line in the HTML page and in `STATUS.md`, and a `CHANGELOG.md` entry (the
  generated overview changes).
