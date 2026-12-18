# P-C98 Every subcommand accepts `--scope` and `--parent-session`, so a subagent cannot waste a turn on one that does not

Summary: P-C98 Status: done Scope: TC Desc: Only `state` and `ready` take `--scope` and `--parent-session` (`TC-D66`), but the start-work subagent task says "add `--scope <name>` to every `dq-design state` and `dq-design ready` call" and a subagent read that as covering `show` too and got `unrecognized arguments: --scope mi-i23`; make the two options accepted by every subcommand, ignored where there is no state to read.

- *Created:* 2026-12-17
- *Spawned:* TC-D98, TC-I93, TC-I94
- *Outcome:* Done on 2026-12-17 through TC-D98 and the items TC-I93 and TC-I94. Every subcommand accepts `--scope` and `--parent-session`; only `state` and `ready` read them, and the others ignore them silently and hide them from `--help`.

Seen while watching the subagent of an implement run for `MI-I23` under `TC-D97`. The task text built by
`src/dq_design/workrun.py` (about line 234) says: "Add `--scope mi-i23` to every `dq-design state` and `dq-design
ready` call." The subagent then ran `dq-design show MI-I23 --scope mi-i23` and the parser refused it (exit code 2,
`unrecognized arguments: --scope mi-i23`), which cost a turn. The sentence is literal and `show` is not named, but
`show` is a read like `ready`, and the subagent took `--scope` for a general flag. Rewording the sentence would fix
this one case. Accepting the options everywhere removes the whole class: a subagent that adds `--scope` to a command
that does not use it is no longer wrong, and a later command that needs the layer already has it.

Today:

- `src/dq_design/cli.py` (about line 942) adds `--scope` and `--parent-session` to `ready`'s own options.
- `src/dq_design/cli.py` (about line 1106) adds them to `state`'s own options.
- `TC-D66` (2) and (3) describe them as options of `state`, and of `ready` through `TC-D69`.
- No other subcommand (`show`, `check`, `build`, `claim`, `release`, `end-work`, and so on) accepts them.

## Questions to settle when accepted

1. *(done; by TC-D98)* Where do the options live: on each subcommand or as shared options before the command?
   Settled 2026-12-17: on each subcommand, after the command, as `state` and `ready` have them.
2. *(done; by TC-D98)* Do the commands that ignore the options stay silent, or print a one-line note on stderr?
   Settled 2026-12-17: silent.
3. *(done; by TC-D98)* Is `TC-D66` edited, or does a new decision build on it? Settled 2026-12-17: `TC-D66` is approved
   and complete, so it is not edited; a new decision modifies it (the `modifies` clause of `decisions.md`).

## To record when accepted

- A decision (proposed; modifies `TC-D66`): every subcommand accepts the two options, the commands that read no state
  ignore them silently and hide them from `--help`.
- Implementation items: `TC-I93` for the parser change, with a test that each subcommand accepts both options and
  that `show`'s output is unchanged, and `TC-I94` for the reference text and the `CHANGELOG.md` entry.
