# P-C111 A notification with only an event glyph shows a first line that is just the glyph

Summary: P-C111 Status: done Scope: TC Desc: a message sent with an event kind but no id and no event word, such as `notify --kind finished "<comment>"` or the end-of-turn hook with no item, has a lead line that is only the event glyph, so the comment sits below a first line holding a lone `✅`; put the comment on that line.

- *Created:* 2026-12-20
- *Spawned:* `TC-D104`, `TC-I100`
- *Outcome:* TC-D104 is approved and TC-I100 is done. A message with an event kind and a comment but no id and no event
  word is `✅ <comment>`; every other layout of `TC-D103` is unchanged.

Raised by the user on 2026-12-20, after a test message sent with `notify --kind finished` showed a first line with only a
green check mark and the comment below it.

`TC-D103` (4) builds the lead line from the event glyph, the event word and the id, each only when there is one, and
(6) puts the comment after a blank line. With a kind and nothing else, the lead line is the glyph alone, which reads as
a blank line with a mark on it. The proposal is `TC-D104`: in that case the comment follows the glyph on the same
line. A message with an event word or an id keeps the layout of `TC-D103`.

## Questions to settle when accepted

1. *(done; by TC-D104)* Does the user approve `TC-D104`, which puts the comment on the lead line when that line is only the event glyph?
