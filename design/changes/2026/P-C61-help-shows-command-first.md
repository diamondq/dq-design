# P-C61 Refactor `--help` to show the command first, then its own options

Summary: P-C61 Status: done Scope: TC Desc: `dq-design --help` presents the command as the first parameter and lists each command's own options under that command, instead of one flat list of options for every command.

- *Created:* 2026-12-15
- *Spawned:* `TC-D62`, `TC-I50`
- *Outcome:* The top-level `--help` shows the command first and only the shared options; the `ready` options and `--stale-days` are still accepted before the command and shown in each command's own help (`TC-D62`, `TC-I50`).

Today `dq-design --help` prints one flat option list (`--ready`, `--blocked`, `--target`, `--json`, `--layer` and so on) at the top level, although most of those options belong only to `ready`, and `ready` is also the default when no command is given. The usage line puts the options before the command (`[-h] [-V] [--root DIR] ... {build,check,...} ...`), so a reader cannot tell which options apply to which command.

The help should show that the command is the first parameter (`dq-design <command> [options]`), keep only the options shared by every command (such as `--root`, `--config`, `-V`) at the top level, and show each command's own options in that command's help (`dq-design ready --help`, `dq-design build --help`, and so on). The top-level help should list the commands with one line each and say that `ready` runs when no command is given.

Things to work out when accepted: whether options that now work before the command (for example `dq-design --json --ready`) keep working, so existing scripts, hooks and the skill stubs do not break, and which options count as shared across commands.

## Questions to settle when accepted

- *(settled by TC-D62)* Should the command-specific options (such as `--ready`, `--blocked`, `--target`, `--json`) still be accepted before the command, or only after it?
- *(settled by TC-D62)* Which options are shared by every command and stay at the top level (`--root`, `--config`, `--show-config`, `-V`)?
- *(settled by TC-D62)* Should the top-level usage line show a bare `dq-design <command> [options]`, with `ready` named as the default command?
