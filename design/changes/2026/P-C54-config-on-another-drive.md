# P-C54 A settings file on another Windows drive may stop the checks

Summary: P-C54 Status: done Scope: CX Desc: The cross checks take the path of a settings file relative to the project, which Windows refuses across drives.

- *Created:* 2026-12-13
- *Spawned:* `CX-I18`
- *Outcome:* `check` and `build` run with a `--config` file on another drive. The same fault in `worktree-setup` is
  `P-C57`.

Seen while implementing `MC-I4`, by reading `run` in `src/dq_design/checks/cross.py`; not reproduced. The checks
`local-config-tracked` and `notify-url-committed` call `os.path.relpath` on the settings file and the project root. On
Windows that raises `ValueError` when `--config` names a file on another drive than the project.

## Questions to settle when accepted

None.
