# P-C81 Track performance: a timing report, scaled fixtures and baselines to compare against

Summary: P-C81 Status: done Scope: TC Desc: a way to see where `ready`, `build` and `check` spend their time, a generator for repositories of known size, and a committed baseline that a manual, periodic comparison reads for hotspots.

- *Created:* 2026-12-16
- *Spawned:* `TC-D85`, `TC-R6`, `TC-I72`, `TC-I73`, `TC-I74`
- *Outcome:* Done 2026-12-16 under `TC-D85`. `tools/perf.py generate` builds a repository of a stated size (`TC-I72`). `DQ_DESIGN_TIMINGS` and `[perf] timings` print a per-phase timing report on stderr, with git call counts and the counts of the run (`TC-I73`). `tools/perf.py baseline` and `compare` write and read `design/perf-baseline.json`, and `RELEASE-INSTRUCTIONS.md` runs the comparison, which is not a gate (`TC-I74`). `TC-R6` found that git `blame` and `log` calls are 79 to 91% of a run at 1,000 items and that run-to-run noise is under 2%, so the thresholds of `TC-D85` stand. Cutting the git time is left to `P-C84`.

Raised by the user on 2026-12-16. As the number of items grows (changes, decisions, questions, research topics,
implementation items), the commands that read the whole tree (`ready`, `build`, `check`) get slower. Nothing measures
that today: there is no timing or profiling code in `src/`. The aim is to see where the cost goes, keep a baseline, and
compare against it from time to time to find hotspots before they hurt.

The user decided on 2026-12-16 that the comparison is manual and periodic. It is not part of `check` or `build`, it is
not in the findings ratchet, and no run fails because of a time. Timing is noisy, and a gate that fails on noise
teaches people to ignore it.

Proposed as first drafted (the answers to the questions below are what is decided, and they replace what differs):

- **A timing report inside the tool.** A switch (an environment variable or a `dq-design.toml` setting, not a
  command-line option) turns on recording for `build`, `check` and `ready`. It records `time.perf_counter` spans around the major phases: git calls, parsing the docs, assembling the model, each
  check group, each renderer, and the HTML copies. It prints a per-phase table and can write JSON. With the switch off
  it costs nothing measurable, and it adds no dependency (`TR-D13`).
- **Subprocess calls counted as their own metric.** On Windows the git calls (`last_change`, `blame_times`, the
  approval guard) are the likeliest hotspot and they grow with the item count. The report gives the number of calls and
  the total time in them.
- **Scale recorded beside time.** Each report carries the counts it ran on (decisions, questions, research topics,
  changes, implementation items, files, bytes), so a baseline reads as time for N items. A real regression and honest
  growth then look different.
- **A fixture generator.** A script under `tools/` builds a throwaway git repository of a stated size (for example
  100, 1,000 and 5,000 items) with realistic cross-references, so the numbers are reproducible and the growth curve
  (linear or worse) shows. This repository's own tree, and healthly's, are real-world check points.
- **A committed baseline and a compare command.** The baseline stores the machine-independent numbers (git call counts,
  each phase's share of the total, the growth between sizes) and the absolute times tagged with machine and Python
  version, the latter as advice only. A compare script prints the phases that grew beyond a tolerance. It exits 0
  whatever it finds.
- **Where the code lives.** The timing hook is in the package (small, off by default). The generator and the compare
  script are in `tools/`, so a release carries no benchmarking code. This is a proposal, not decided.
- **When it runs.** A step in `RELEASE-INSTRUCTIONS.md` runs the comparison at each release, and anyone may run it
  sooner. The precedent for a committed baseline is `design/token-baseline.json` (`TC-D75`), which is also not a gate.

What changes in the design. The new switch (an environment variable or a setting, which `config.py` and
`--show-config` must know about) and its output need decisions, and a `CHANGELOG.md` entry (`TR-D5`). The baseline file and the compare step get a decision of their
own, like `TC-D75`. `check` stays read-only (`TC-D2`).

Things to verify before any of it is decided (a research topic is the way to do it):

- Where the time goes today, on this repository and on a generated one of 1,000 items, measured with `cProfile` once,
  before choosing which spans to put in the code.
- How much two runs on the same machine differ, so the tolerance of the compare script is based on a measurement.
- Whether the HTML copies (`OV-D11`, `OV-D12`) dominate `build`, and whether the "rewritten only when stale" rule keeps
  a second run cheap at scale.

## Questions to settle when accepted

1. *(settled by TC-D85)* Is the switch an environment variable, a setting in `dq-design.toml`, or both? (The user leans away from
   a `--timings` option on each command.) (Answered 2026-12-16: both, the variable `DQ_DESIGN_TIMINGS` and `[perf] timings`, the variable winning.)
2. *(settled by TC-D85)* Which sizes does the generator build, and does it also reproduce a realistic mix of statuses and
   cross-references, or only a count of items? (Answered 2026-12-16: 100, 1,000 and 5,000 items, with a realistic mix.)
3. *(settled by TC-D85)* Does the timing hook live in the package, or does the compare script wrap the commands from outside and
   only time whole commands and the git calls it can count? (Answered 2026-12-16: in the package, off by default.)
4. *(settled by TC-D85)* Where does the baseline live (`design/perf-baseline.json` beside `token-baseline.json`, or under
   `tools/`), and is it refreshed by a command or by hand at each release? (Answered 2026-12-16: `design/perf-baseline.json`, rewritten by `tools/perf.py baseline`.)
5. *(settled by TC-D85)* What tolerance flags a phase, and is it a share of the total, an absolute growth, or a growth between the
   generated sizes? (Answered 2026-12-16: share and growth, with the thresholds as constants in the script.)
