# P-C84 Cut the time spent in git blame and git log calls

Summary: P-C84 Status: done Scope: TC Desc: `ready`, `check` and `build` spend 54% to 91% of their time in git subprocess calls (`blame` per design file, `log` per file), so a cache, fewer calls or running them side by side would cut most of the run.

- *Created:* 2026-12-16
- *Spawned:* TC-D87, MC-D11, OV-D50, TC-I76, MC-I6, OV-I40
- *Outcome:* Done 2026-12-17 under `TC-D87`, `MC-D11` and `OV-D50`. A `[status] git_age` setting (`MC-I6`) leaves the "Last change" and "Oldest waiting" columns and JSON keys out when false (`OV-I40`). The git calls run side by side, one `log` pass replaces the `log` per subsystem, `blame` reads only the used lines, and `check` makes no age call it does not need (`TC-I76`): `check` on 5,000 items went from 10.1 s to 1.7 s and from 149 git calls to 6.

Found by `TC-R6` (research/TC-R6-where-the-time-goes.md), for `P-C81`. On a generated repository of 1,000 items the
tool makes 76 git calls and spends 3.5 s of a 4.3 s `check` in them (45 `blame` at 54 ms each, 25 `log` at 35 ms
each); on this repository 20 calls take 1.6 s of 2.8 s, with a `blame` at 200 ms each because of the long history.
The count follows the number of design files, and the cost of each call follows the history, so both grow.

Ideas, none decided: run the calls side by side (they are independent and read-only), ask git for several files in
one call, keep the result keyed by the commit of `HEAD` and the file (a cache that `check` must not write into the
repository, `TC-D2`), or skip the `blame` for a command that does not show the age of a line. Record the baseline of
`P-C81` first, so the gain can be read from it.

## Where the git data is used

Read from the source on 2026-12-16 (not yet measured per command). There are two uses, and only the first drives the
columns of the status overview:

1. **The "Last change" and "Oldest waiting" columns** (`model/build.py`). `git.last_change` (one `git log -1` per
   subsystem, `build.py:221`) fills `stale["last"]`, the "Last change" column. `git.blame_times` (one `git blame` per file
   that holds a waiting item, `build.py:228`) fills `stale["oldest"]`, the "Oldest waiting" column. Both are rolled up
   to the layer and project rows, and shown by `output/html.py` (`stale_cells`, amber past `stale_days`) and
   `output/json.py` (`last_change` and the oldest waiting item). Whether `output/markdown.py` shows them is not checked.
2. **The review flag of `ready`** (`model/ready.py:541-555`). `git.blame_times` is called again, per file, to flag an
   `in progress` item as "unchanged in git for N days". This feeds the waiting list of `ready`, not the columns. It runs
   only when `include_git_age` is true, which is the default of `query()`; the other callers (`ready.py:132`, and the
   `--since` comparison at `ready.py:795`) pass false and make no git call.

So the saving from skipping the blame depends on the command: `build` writes the columns and needs both calls, `ready`
needs only the second use and only for `in progress` items, and whether `check` needs either is still to be checked.

## A setting to turn the columns off

Requested by the user on 2026-12-16: a flag in `dq-design.toml` that enables the "Last change" and "Oldest waiting"
columns, on by default. With it off, the git calls of use 1 are not made and the two columns are not shown (in the HTML
and the JSON). The setting is a project setting in `dq-design.toml`, so it is added to `config.py` with its validation
and its `--show-config` entry, and it needs a decision, because it changes what the output shows.

## Questions to settle when accepted

1. *(settled by TC-D87)* Which of the ideas is taken first (side by side, fewer calls, a cache, or skipping the blame), once the baseline of `P-C81` exists to read the gain from? The working recommendation is side by side first (no change of output), then one `git log --name-only` pass instead of one `log` per subsystem, then `blame -L` for only the lines that are read, and a cache last.
2. *(settled by MC-D11)* What is the setting called, and does it also switch off the review flag of `ready` (use 2), or only the two columns (use 1)? Use 2 is a different output, so a separate setting may be cleaner.
3. *(settled by OV-D50)* With the setting off, are the columns left out of the HTML and JSON, or shown empty? Leaving them out changes the shape of the JSON for a reader that expects the keys.
4. *(settled by TC-D87)* Does the setting default to on for every command, or can `check` skip the git calls even when it is on, since `check` writes no columns?
