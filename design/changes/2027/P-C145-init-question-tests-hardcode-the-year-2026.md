# P-C145 The InitQuestionTests hardcode the year 2026

Summary: P-C145 Status: done Scope: project Desc: three tests of `InitQuestionTests` look for a file under `design/changes/2026/`, so they fail from 2027-01-01 because `init` files the example change under the current year.

- *Created:* 2027-01-01
- *Spawned:* `TC-I160`
- *Outcome:* Done on 2027-01-01 through TC-I160. `tests/test_checks.py` has one helper, `example_change_path`, that builds the path of the example change from the year of the run, and the five places of `InitQuestionTests` that named 2026 use it. `init` is unchanged.

Observed on 2027-01-01 by the child of the `P-C139` run, and confirmed by running the tests: in `tests/test_checks.py`
`InitQuestionTests` has 39 tests, and 3 fail.

- `test_tc_d33_a_project_with_neither_gets_both_examples`
- `test_tc_d33_a_readme_row_alone_means_the_project_has_design_documents`
- `test_tc_d33_a_removed_example_comes_back_when_the_project_has_none`

The first reads `os.path.join(root, "design", "changes", "2026", "P-C1-example-change.md")`. `dq-design init` files the
example change in the year folder of its `Created:` date (the year of the run), so the path has the year of the day the
tests run. They passed until 2026-12-31 and are not a defect of `init`.

## What the user wants

The three tests do not depend on the date the suite runs: the expected folder comes from the year of the run (or the
test fixes the date that `init` uses), so the suite passes on any day. The full suite then shows no known failures, and
the merge check of an implement run no longer has to ignore three.

## Questions to settle when accepted

1. *(done; by TC-I160)* Does the test compute the year (`datetime.date.today().year`), or does `init` take a date the
   test can fix (an environment variable or an option), so that a run at a year boundary cannot fail?
   *Answered:* the test computes the year, as the test at line 5684 already does. `init` gets no
   new option; the few seconds of a run across midnight on 31 December are accepted.
2. *(done; by TC-I160)* Do other tests of the suite hardcode a year (`tests/test_checks.py` has 157 lines with `2026`)?
   A search decides which are fixtures and which depend on the day.
   *Answered:* the search found four places in `InitQuestionTests` that name the year of the
   example change (one is a "file does not exist" check that would pass whatever the year). The other `changes/2026`
   paths are fixtures with a fixed `Created:` date, and the tests that use today's date already compute it.
