# P-C84 Cut the time spent in git blame and git log calls

Summary: P-C84 Status: open Scope: TC Desc: `ready`, `check` and `build` spend 54% to 91% of their time in git subprocess calls (`blame` per design file, `log` per file), so a cache, fewer calls or running them side by side would cut most of the run.

- *Created:* 2026-12-16
- *Spawned:*
- *Outcome:*

Found by `TC-R6` (research/TC-R6-where-the-time-goes.md), for `P-C81`. On a generated repository of 1,000 items the
tool makes 76 git calls and spends 3.5 s of a 4.3 s `check` in them (45 `blame` at 54 ms each, 25 `log` at 35 ms
each); on this repository 20 calls take 1.6 s of 2.8 s, with a `blame` at 200 ms each because of the long history.
The count follows the number of design files, and the cost of each call follows the history, so both grow.

Ideas, none decided: run the calls side by side (they are independent and read-only), ask git for several files in
one call, keep the result keyed by the commit of `HEAD` and the file (a cache that `check` must not write into the
repository, `TC-D2`), or skip the `blame` for a command that does not show the age of a line. Record the baseline of
`P-C81` first, so the gain can be read from it.

## Questions to settle when accepted

1. Which of the ideas is taken first (side by side, fewer calls, a cache, or skipping the blame), once the baseline of `P-C81` exists to read the gain from?
