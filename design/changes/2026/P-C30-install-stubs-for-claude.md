# P-C30 Skill install-stub should support Claude Code's skills folder

Summary: P-C30 Status: open Scope: TC Desc: Let `dq-design skill install-stub` install the bundled skill stubs into `.claude/skills/` as well as `.agents/skills/`, so Claude Code finds them without a manual copy.

- *Created:* 2026-12-09
- *Spawned:*
- *Outcome:*

Raised by the user on 2026-12-09. Claude Code reads project skills from `.claude/skills/`, but `skill install-stub` writes only to `.agents/skills/` unless `--target` names another folder. In this repository the `dq-design` stub was copied by hand into `.claude/skills/dq-design/`, and that copy will not follow later changes.

## Proposed direction

1. `skill install-stub` installs all bundled stubs into Claude Code's skills folder (`.claude/skills/`) in addition to the default `.agents/skills/`, with the same rules as today: no overwrite without `--force`, version marker stamped, `DQ_DESIGN` command injected.
2. The staleness check (`TC-D13`) already looks in `.claude/skills/`, so a stale copy there keeps being reported and `--force` refreshes it.
3. `--target` keeps working for any other folder.

## Questions to settle when accepted

1. Should `install-stub` write to both folders by default, or only the ones that already exist, or only when asked (for example a `--claude` flag)?
2. Should `init` also install into `.claude/skills/`?
3. Does this extend `TC-D8` and `TC-D12` with a new decision, or does it need a decision of its own?
4. Should a test keep the repository's `.claude/skills/` copy in sync with the bundled stub, as `TC-D12` does for `.agents/skills/` and `skills/`?
