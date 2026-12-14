# P-C53 Some errors in the local settings file name the shared file

Summary: P-C53 Status: done Scope: MC Desc: A bad value in dq-design.local.toml that is found after the merge is reported as an error of dq-design.toml.

- *Created:* 2026-12-13
- *Spawned:* `MC-I5`
- *Outcome:* An error found after the merge names `dq-design.local.toml` unless `dq-design.toml` has the same error on
  its own.

Seen while implementing `MC-I4`, by reading `load_text` in `src/dq_design/config.py`. An unknown table or key, or a
wrong type, is found when the local file is checked on its own, and the message names it. The checks of `_validate` run
on the merged settings only, and `load_text` prefixes their messages with the name of the shared file. So a value such
as `stale_days = 0` in `dq-design.local.toml` is reported as an error of `dq-design.toml`, although `docs/conventions.md`
says that an error in the local file names it.

## Questions to settle when accepted

None.
