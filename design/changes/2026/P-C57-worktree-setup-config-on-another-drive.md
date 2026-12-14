# P-C57 `worktree-setup` stops on a settings file on another Windows drive

Summary: P-C57 Status: done Scope: TC Desc: worktree-setup raises an error when --config names a file on another Windows drive than the project.

- *Created:* 2026-12-13
- *Spawned:* `TC-I46`
- *Outcome:* `worktree-setup` runs with a `--config` file on another drive. The local settings file next to it is
  outside the project, so it is read where it is and not copied.

Seen while implementing `CX-I18`, and reproduced with a drive mapped by `subst`. `setup` in `src/dq_design/worktree.py`
calls `os.path.relpath` on the local settings file next to the `--config` file and on the project root. Windows refuses
that across drives, so the command ends with `ValueError: path is on mount 'Q:', start on mount 'C:'` and copies nothing.

## Questions to settle when accepted

None.
