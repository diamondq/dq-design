# P-C60 `test_every_text_file_has_lf_endings` should skip git-ignored `dq-design.local.toml`

Summary: P-C60 Status: open Scope: TR Desc: Skip `dq-design.local.toml` (or git-ignored files) in `PackagingTests.test_every_text_file_has_lf_endings` so a user's local CRLF file does not fail the test suite.

- *Created:* 2026-12-14
- *Spawned:*
- *Outcome:*

Noticed in `tests/test_checks.py` (`PackagingTests.test_every_text_file_has_lf_endings`, around line 4105) during `TC-I49`: the test walks the repository tree and asserts that every `.py`, `.md`, `.toml`, `.yaml`, `.yml`, and `.txt` file has LF endings, including the git-ignored machine-local `dq-design.local.toml`. If the user's local `dq-design.local.toml` uses Windows CRLF line endings, the test fails (and pytest prints the file contents in the assertion diff, which may contain notification URLs).

## Questions to settle when accepted

- Should `test_every_text_file_has_lf_endings` skip only `dq-design.local.toml` or check only git-tracked files (`git ls-files`)?
