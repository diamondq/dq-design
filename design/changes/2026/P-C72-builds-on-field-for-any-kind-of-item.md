# P-C72 A `Builds On` field for items of any kind

Summary: P-C72 Status: done Scope: project Desc: add a field `Builds On` to an implementation item that records, permanently, the ids of any kind that the item rests on without covering them or waiting for them.

- *Created:* 2026-12-15
- *Spawned:* MI-D34, CX-D28, MI-I18, CX-I22
- *Outcome:* An implementation item may carry `Builds On` (`MI-D34`, `MI-I18`): ids of any kind, blocking nothing, pulled
  into a goal as links that are not hard. Three new always-on kinds (`CX-D28`, `CX-I22`) report an unknown or retired
  id there and an id of the wrong kind in `Implementation Item Dependencies`. The guide, `docs/` and `CHANGELOG.md` say so.

Found together with `P-C71`. `Implementation Item Dependencies` takes only implementation items (`MI-D32`). `Covers:`
takes the decisions an item implements, and `Blocked By` takes any id while it is unfinished. Nothing records that an
item rests on an already approved decision, a settled question, a research topic or a change that it does not cover. The
session that raised this had to choose between claiming to cover the decisions it built on and leaving them out.

What to change, as proposed (the answers below are the user's to give):

- A field `Builds On` on an implementation item, with the ids of any kind (decision, question, research topic,
  implementation item, change, goal), which must exist.
- It is a permanent record, like `Implementation Item Dependencies`: it is not edited when what it names finishes, and it
  is never read for readiness, so an unfinished id there blocks nothing. `Blocked By` stays the only field that blocks.
- Its ids pull into a goal, like those of the other links (`MI-D23`).
- The guide and `docs/conventions.md` say how the fields differ: `Covers:` for the decisions the item implements,
  `Blocked By` for ids that are unfinished and in the way, `Implementation Item Dependencies` for the implementation
  items it is built on, `Builds On` for any other id it rests on.
- `CHANGELOG.md` records the new field.

## Questions to settle when accepted

1. *(settled by MI-D34)* Is `Builds On` the final name? (The user chose it on 2026-12-15 over `Related Items`, which says nothing about what the
   tool does with it.)
2. *(settled by MI-D34, CX-D28)* Do its ids pull into a goal (`MI-D23`), and does a dropped or superseded id in it give a finding?
3. *(settled by CX-D28)* Should an id of the wrong kind in `Implementation Item Dependencies`, or a word that is no id, be reported with a
   message that points to `Builds On`, instead of being dropped without a message as `docs/model-files.md` says today? A
   silent drop is what let the original misreading go unnoticed.
4. *(settled by MI-D34)* May an id that names another project's item (`MI-D20`) stand in `Builds On`? It cannot be tracked, so it would never
   block, which suits this field, but the cross-project form is not allowed in the other link fields.
