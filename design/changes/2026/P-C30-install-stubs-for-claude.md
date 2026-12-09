# P-C30 Skill install-stub should support Claude Code's skills folder

Summary: P-C30 Status: done Scope: TC Desc: Let `dq-design skill install-stub` install the bundled skill stubs into `.claude/skills/` (when Claude Code is installed) as well as `.agents/skills/` (when Antigravity or OpenCode is found), with `--claude` and `--agents` flags to force either, so Claude Code finds them without a manual copy.

- *Created:* 2026-12-09
- *Spawned:* `TC-D20`, `TC-I16`
- *Outcome:* `skill install-stub` and `init` install the stubs into `.claude/skills/` and `.agents/skills/` for the agent tools found, with `--claude` and `--agents` to force either (`TC-D20`, `TC-I16`).

Raised by the user on 2026-12-09. Claude Code reads project skills from `.claude/skills/`, but `skill install-stub` writes only to `.agents/skills/` unless `--target` names another folder. In this repository the `dq-design` stub was copied by hand into `.claude/skills/dq-design/`, and that copy will not follow later changes.

## Proposed direction

1. `skill install-stub` installs all bundled stubs into Claude Code's skills folder (`.claude/skills/`) in addition to the default `.agents/skills/`, with the same rules as today: no overwrite without `--force`, version marker stamped, `DQ_DESIGN` command injected.
2. The staleness check (`TC-D13`) already looks in `.claude/skills/`, so a stale copy there keeps being reported and `--force` refreshes it.
3. `--target` keeps working for any other folder.
4. Added by the user on 2026-12-09: `install-stub` first looks for an installed Claude Code and installs into
   `.claude/skills/` only when it finds one.
5. Added by the user on 2026-12-09: `skill install-stub` gains `--claude` to force the `.claude/skills/` install and
   `--agents` to force the `.agents/skills/` install.
6. Added by the user on 2026-12-09: without `--agents`, the `.agents/skills/` install is skipped when neither
   Antigravity nor OpenCode can be found.

## Questions to settle when accepted

1. *(settled by TC-D20)* Should `install-stub` write to both folders by default, or only the ones that already exist, or only when asked (for example a `--claude` flag)? (Proposed directions 4 to 6 above partly answer this: detection by default, flags to force.)
2. *(settled by TC-D20)* How should the tool detect each of Claude Code, Antigravity and OpenCode (an executable on `PATH`, a per-user config folder such as `~/.claude`, or either)? What should `install-stub` do when none of them is detected and no flag is given (install nothing and say so, or fall back to `.agents/skills/`)?
3. *(settled by TC-D20)* If both `--claude` and `--agents` are given, does it install into both? Does a flag skip the detection for its own folder only?
4. *(settled by TC-D20)* Should `init` also install into `.claude/skills/`?
5. *(settled by TC-D20)* Does this extend `TC-D8` and `TC-D12` with a new decision, or does it need a decision of its own?
6. *(settled by TC-D20)* Should a test keep the repository's `.claude/skills/` copy in sync with the bundled stub, as `TC-D12` does for `.agents/skills/` and `skills/`?
