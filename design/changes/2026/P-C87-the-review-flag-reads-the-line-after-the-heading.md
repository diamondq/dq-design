# P-C87 The review flag of an in-progress item reads the line after the heading, not its Summary line

Summary: P-C87 Status: done Scope: TC Desc: `ready` flags an in-progress item as "unchanged in git for N days" from the age of the line under its `###` heading, which is the blank line when the Summary is not directly under the heading (as in every file of this repository), so the flag follows the blank line and not the Summary or the item.

- *Created:* 2026-12-17
- *Spawned:* TC-D88, TC-I77
- *Outcome:* Done 2026-12-17 under `TC-D88`. The review flag of `ready` ages the `Summary:` line of an in-progress item (`TC-I77`).

Found while implementing `TC-I76` (`TC-D87`, `P-C84`). `_analyze` in `src/dq_design/model/ready.py` takes the age of an
item from `times[rec["line"]]`, the blame of the line after the heading (the comment says the Summary line is "directly
under the heading"). In this repository's fixture and docs a blank line stands between the heading and the `Summary:`
line, so the flag is the age of the blank line, which a later edit of the Summary does not renew. The skill says the
Summary is directly under the heading, but the parser accepts both and nothing reports the blank line.

`TC-I76` keeps the behaviour as it is (the output of `ready` must not change); it now blames those two lines only. This
change decides what the flag should read (the Summary line, which the parser knows, or the newest line of the item), and
so whether the output of `ready` changes.

## Questions to settle when accepted

1. *(settled by TC-D88)* Which age does the flag use: the `Summary:` line of the item (needs its line number from `impl.py`), or the newest line
   of the item's block? The proposal is the Summary line, since that is where the status is written.
