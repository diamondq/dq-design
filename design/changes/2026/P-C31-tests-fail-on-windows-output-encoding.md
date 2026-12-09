# P-C31 Nine tests fail on Windows because the tool's output is not UTF-8

Summary: P-C31 Status: done Scope: project Desc: Make the nine subprocess-based tests that read `skill` and `ready` output pass on Windows, where the child process writes its output in the console code page and the test decodes it as UTF-8.

- *Created:* 2026-12-09
- *Spawned:* `TC-D19`, `TC-I15`
- *Outcome:* The tool writes UTF-8 to stdout and stderr (`TC-D19`, `TC-I15`); the nine tests pass on Windows.

Found on 2026-12-09 while implementing `MI-I9`: `pytest -n auto` fails the same nine tests with and without that work: `test_tc_d8_skill_prints_guide_with_effective_project_settings`, `test_tc_d8_skill_references_and_full`, `test_tc_d9_cli_version_flag_show_config_and_skill_header`, `test_tc_d10_ready_cli_command_read_only_and_skill_guide`, `test_tc_d11_bundled_migration_reference`, `test_tc_d15_default_root_and_skill_fall_back_to_config_walkup`, `test_tc_d16_ready_combined_default_explicit_ready_and_ai_flag`, `test_ov_d29_ready_output_formats_and_versioned_json` and `test_ov_d32_ov_d33_ov_d34_bounded_combined_output`. The helper `sh()` in `tests/test_checks.py` decodes the child's output as UTF-8, but the guide and the migration reference contain characters (such as an em dash) that the child writes as cp1252 when stdout is a pipe on Windows (`UnicodeDecodeError: 'utf-8' codec can't decode byte 0x97`). They were not caught earlier because they pass where the console is UTF-8.

## Proposed direction

- Decide whether the tool should write UTF-8 to a pipe itself (reconfigure `sys.stdout` in `main()`), or the tests should set `PYTHONIOENCODING=utf-8` for the child. Writing UTF-8 itself also helps users who pipe `dq-design skill` into a file on Windows.

## Questions to settle when accepted

1. *(settled by TC-D19)* Should the fix be in the tool (always UTF-8 output) or only in the tests (`PYTHONIOENCODING`)? Settled
   2026-12-09 by the user: all text reading and writing in the project, tests included, is UTF-8 (`TC-D19`).
