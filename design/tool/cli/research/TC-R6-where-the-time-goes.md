# TC-R6 Where does the time go today, for P-C81

Findings for `TC-R6`, gathered on 2026-12-16 for `P-C81` (`TC-D85`). Everything here is **measured**; the
recommendations are a **judgment**. Nothing here is decided.

Subsystem: `TC` (command line). dq-design 0.3.9, run from the source tree. One machine (Intel Core Ultra 9 285K,
Windows 11, Python 3.14.11, a quiet desktop, warm file cache). This repository was measured on a copy of its working
tree (so `build` could write its output without touching the real one). The generated repositories come from
`tools/perf.py generate --seed 1` (`TC-I72`) with 100, 1,000 and 5,000 items. The measuring script was a throwaway
(`cProfile` in-process, `subprocess.run` wrapped to count and time the git calls, and whole-process wall times).

## Summary

- **Git subprocess calls are the cost.** They are 81% of `check`, 91% of `ready` and 79% of `build` on the 1,000-item
  repository (3.3 to 3.6 s of 3.6 to 4.5 s), and 54% to 86% on this repository (1.4 to 1.6 s of 1.6 to 3.0 s). Two
  functions make nearly all of the calls: `git blame` per design file (`blame_times`) and `git log` per file
  (`last_change`). The Python work is 0.3 to 1.2 s.
- **The HTML copies do not dominate `build`.** Written cold (nothing under `target/`) they add 0.7 s (17%) at 1,000
  generated items and 1.4 s (52%) here, from wall times. A second `build` with nothing changed spends 0.09 s (1,000
  items) and 0.19 s (here) in them, 2% to 6% of the run: `OV-D12` holds at scale.
- **Two runs on one machine differ by little.** Five runs each: the standard deviation is 0.1% to 1.8% of the mean and
  the spread (slowest over fastest) 0.3% to 4.5%.
- **The cost grows a little less than linearly in items, because the git call count does.** `check`: 0.76 s (100
  items), 4.14 s (1,000), 10.9 s (5,000). Git calls: 12, 76, 149.

## Wall time, five runs each (whole process, seconds)

| Repository | Command | Mean | Sd | Sd % | Spread % | Runs |
|---|---|---|---|---|---|---|
| generated 1,000 | `ready` | 3.66 | 0.04 | 1.1 | 2.9 | 3.62 3.66 3.65 3.66 3.73 |
| generated 1,000 | `check` | 4.14 | 0.01 | 0.4 | 0.9 | 4.15 4.15 4.14 4.14 4.12 |
| generated 1,000 | `build` (second run on) | 4.33 | 0.04 | 0.9 | 2.4 | 4.27 4.32 4.32 4.34 4.38 |
| this repository | `ready` | 1.69 | 0.00 | 0.1 | 0.3 | 1.69 x5 |
| this repository | `check` | 2.54 | 0.04 | 1.8 | 4.5 | 2.53 2.53 2.62 2.52 2.51 |
| this repository | `build` (second run on) | 2.77 | 0.02 | 0.8 | 2.0 | 2.74 2.76 2.79 2.78 2.79 |

Three runs each on the other sizes: generated 100 `check` 0.76 s and `ready` 0.55 s; generated 5,000 `check` 10.89 s
(sd 0.4%) and `ready` 9.56 s (sd 0.9%). The variance is a lower bound: one quiet machine, back-to-back runs, warm cache. It does
not cover another day, another load or another machine, and the git cost depends on the history (below).

## Where the time goes (one `cProfile` run each)

`cProfile` adds some Python overhead; the subprocess time is real wall time (measured around `subprocess.run`).

| Repository | Command | Total s | Git calls | Git s | Git share | Of which `blame_times` | `last_change` |
|---|---|---|---|---|---|---|---|
| generated 100 | `check` | 0.63 | 12 | 0.51 | 81% | | |
| generated 1,000 | `ready` | 3.61 | 71 | 3.29 | 91% | 45 calls, 2.41 s (54 ms each) | 25 calls, 0.87 s (35 ms each) |
| generated 1,000 | `check` | 4.32 | 76 | 3.51 | 81% | | |
| generated 1,000 | `build` | 4.49 | 76 | 3.53 | 79% | 45 calls, 2.43 s | 25 calls, 0.89 s |
| generated 5,000 | `check` | 12.46 | 149 | 8.97 | 72% | | |
| this repository | `ready` | 1.59 | 14 | 1.37 | 86% | | |
| this repository | `check` | 2.75 | 20 | 1.60 | 58% | | |
| this repository | `build` | 2.98 | 20 | 1.60 | 54% | 5 calls, 1.00 s (200 ms each) | 8 calls, 0.34 s (43 ms each) |

- The count of git calls follows the number of design files (a `blame` per design file and a `log` per file or subsystem; the exact
  rule was not traced), not the number of items. It is 45 + 25 + 6 at 1,000 items. The cost per call follows the history:
  a `blame` is 54 ms on a generated repository of a few commits and 200 ms here, with a long history.
- Beyond git, in `build` at 1,000 items (cumulative seconds): the cross-file checks (`checks/cross.py run`) 0.51, the
  approval guard 0.18 (partly git), parsing the implementation files 0.15, classifying items 0.09, finding the source
  files 0.08, `build_order` 0.05, rendering the overview page 0.05. Here: the cross-file checks 0.93 (the biggest
  non-git phase; `check_lines` in `checks/projects.py` is 0.13 of it), the approval guard 0.19, scanning the source
  0.07.
- `ready` runs the model build (2.1 s at 1,000 items, with 25 `log` calls and some `blame`) and then its own analysis
  (1.4 s, the rest of the `blame` calls through its own cache). It is the fastest of the three only because it skips
  the checks and the writing.

## The HTML copies and `OV-D12`

Measured with `target/` removed (cold), then a second `build` with nothing changed (warm), under `cProfile`:

| Repository | Files written | Cold `write_copies` | Warm `write_copies` | Cold minus warm, wall time of a whole `build` |
|---|---|---|---|---|
| generated 1,000 (174 copies, 1.1 MB) | 179 HTML files | 1.53 s | 0.09 s | 5.10 s vs 4.37 s (+0.73 s) |
| this repository (179 copies, 3.0 MB) | 184 HTML files | 3.14 s | 0.19 s | 4.09 s vs 2.70 s (+1.39 s) |

The copies are the one phase of `build` that is large only when cold (rendering with `markdown-it-py`, about 6 to 13
ms a file, and `_split_ids` and the link rewriting). They do not dominate a normal `build`, because after the first
one only the stale files are rewritten and the check for stale costs 0.1 to 0.2 s at these sizes. The work in the
warm figure grows with the number of files, so it is the thing to watch at 5,000 items.

## Recommendation for TC-I73: which spans to record

Record these, because each is at least about 5% of one of the three commands somewhere in the table above, or the
variable part of one:

1. **Git calls** as their own total (count and seconds), and split by function: `blame_times`, `last_change`, and the
   rest (`run_git` callers such as the approval guard's reads and `current_branch`). The split matters because the
   blame count follows files and its cost follows history. The git time is nested inside the phases below (the model
   build, the `ready` analysis, the approval guard), so the report must say that the phases include it and show git as
   its own line, not a sibling that adds up.
2. **Parse the docs** (`model/docs.py`, `model/impl.py`).
3. **Assemble the model** (`model/build.py` `build`), and for `ready` the **analysis** (`model/ready.py` `_analyze`).
4. **Each check group**, and the cross-file checks (`checks/cross.py` `run`) in particular: it is the biggest non-git
   phase. The approval guard and the source scan (`scan_source`, `repo_files`) are their own spans.
5. **Each renderer** (`render_html`, Markdown, JSON) and the **HTML copies** as two numbers: the time and the count of
   files rewritten against skipped. A cold run and a warm run then show apart in the report.

Leave out `build_order`, `classify_items` and the per-file helpers: each is under 3% of a run and adds noise to a
table. Count the counts of the run (items, files, bytes) as `TC-D85` says, and add the number of design files, since
the git call count follows files.

## Recommendation for the tolerance of TC-D85

- The measured noise floor is a standard deviation of under 2% and a spread of under 5% of the total, back to back on
  one quiet machine. A phase's *share* of the total moves by a fraction of a point between two runs, so the 10 point
  threshold for the share is far above the noise. The 25% growth beyond item growth between two sizes is five times the
  spread, so it is also safe. Both constants as written in `TC-D85` (5) are justified by the measurement; they could
  be tighter, but there is no need.
- An absolute time should never be compared across machines (the 0.76 / 4.14 / 10.9 s of `check` is this one), and
  not across days without a re-run: the noise floor is measured within one session. `tools/perf.py compare` should
  take the median of three runs of each size, not one.
- The git phase depends on the length of the history, not only on the number of items. The generated repository has a
  fixed, short history (same seed, same commits), which is what makes its shares comparable from one release to the
  next; this repository's own tree, whose history grows, should be reported as a check point and flagged with care (a
  growing `blame` cost is honest growth, not a regression).
- Keep comparing the number of git calls exactly: it is the one number that is machine-independent and it is what
  follows the design files (12, 76, 149 at 100, 1,000 and 5,000 items).

## What was not measured

- Other machines, a loaded machine, a cold file cache, and a Python other than 3.14.11.
- healthly's repository (not in scope here).
- The `approval guard` against a repository with many commits in its working tree.
- The share noise itself was not computed run by run; it is argued from the spread of the totals.
