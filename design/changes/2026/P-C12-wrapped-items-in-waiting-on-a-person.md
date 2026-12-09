# P-C12 Wrapped items in "Waiting on a person"

Summary: P-C12 Status: done Scope: OV Desc: The overview's lists of open questions and proposed decisions show an item's whole first sentence, not just its first line.

- *Created:* 2026-12-06
- *Spawned:* `OV-D17`, `OV-I12`
- *Outcome:* an item's text is its bullet's lines joined, cut at the end of its first sentence (or at about 300
  characters, with an ellipsis), in `STATUS.md`, the overview's lists and the deferred pages. The JSON carries no such
  text and is unchanged.

Found while doing `P-C5`: a bullet wrapped at 120 columns, as this repository writes them, is cut at the end of its
first line in `STATUS.md` ("Should the Python adapter"), which can read as a different question. Taken on by the user
on 2026-12-06, with the deferred entries included.

## Questions to settle when accepted

None.
