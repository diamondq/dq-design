# P-C60 `test_every_text_file_has_lf_endings` should skip git-ignored `dq-design.local.toml`

Summary: P-C60 Status: done Scope: TR Desc: Skip `dq-design.local.toml` (or git-ignored files) in `PackagingTests.test_every_text_file_has_lf_endings` so a user's local CRLF file does not fail the test suite.

- *Created:* 2026-12-14
- *Spawned:* `TR-D21`, `TR-I11`
- *Outcome:* Implemented in `TR-I11` (`TR-D21`): `PackagingTests.test_every_text_file_has_lf_endings` checks only the files `git ls-files` lists, so a git-ignored local file with CRLF endings no longer fails the suite.

Noticed in `tests/test_checks.py` (`PackagingTests.test_every_text_file_has_lf_endings`, around line 4105) during `TC-I49`: the test walks the repository tree and asserts that every `.py`, `.md`, `.toml`, `.yaml`, `.yml`, and `.txt` file has LF endings, including the git-ignored machine-local `dq-design.local.toml`. If the user's local `dq-design.local.toml` uses Windows CRLF line endings, the test fails (and pytest prints the file contents in the assertion diff, which may contain notification URLs).

## Questions to settle when accepted

- *(settled by TR-D21)* Should `test_every_text_file_has_lf_endings` skip only `dq-design.local.toml` or check only git-tracked files (`git ls-files`)?
