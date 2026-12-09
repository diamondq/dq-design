# P-C24 Surface the tool version on the CLI

Summary: P-C24 Status: done Scope: TC Desc: Add --version to the CLI and include a version header in --show-config (and optionally skill) so a shadowed global install is immediately obvious.

- *Created:* 2026-12-08
- *Spawned:* `TC-D9`, `TC-I5`
- *Outcome:* Added `-V` / `--version` to the CLI, a `# dq-design <version>` TOML comment header to `--show-config`, and an unconditional `**dq-design version:** \`<version>\`` header at the top of `dq-design skill` output (`TC-D9`, `TC-I5`).

Raised from the `mobiley` migration on 2026-12-08. An older global `dq-design` (`0.2.0`) silently shadowed the newer
`.venv` install, producing confusing defaults (`docs/` instead of `design/`, and missing `changes/` and `skill`).

## Proposed surface

- `dq-design --version` (and `-V`) prints the installed package version and exits `0`.
- `dq-design --show-config` begins with a `# dq-design <version>` comment header.
- Consider also showing the version in the `dq-design skill` output header so an agent can immediately see which
  release it is talking to.

## Questions to settle when accepted

None.
