# Configuration

*Depends on:* nothing.
*Used by:* `MI`, `CX`, `CS`, `CR`, `OV`, `TC`.

How a project tells dq-design about its own layout, words and policies (`src/dq_design/config.py`; the settings are in
its docstring and in `dq-design --show-config`).

## Decisions

- **MC-D1** *(approved 2026-12-06)* A project's settings are one file, `dq-design.toml`, looked up in the project root
  only (or named by `--config`). It starts with `schema = 1`. An unknown table or key, a value of the wrong type or an
  invalid value stops the run with exit 2; nothing is silently ignored.
- **MC-D2** *(approved 2026-12-06)* Every setting has a default, and with no file the tool runs on the defaults. The
  defaults are generic: none carries one project's policy (the approval bypass variable, folders exempt from the README
  tables, diagram aliases). A project that wants such a policy writes it in its file.
- **MC-D3** *(approved 2026-12-06)* A `[status.<kind>]` table maps each status word a project writes to a fixed role (a
  question's roles are open, open-proposed, deferred, settled, folded, dropped; a role is not a counter). A table that is
  given replaces the default table of that kind. The words are translated where they are read; the checks and the
  messages use the default word of each role.
- **MC-D4** *(approved 2026-12-06)* The kind of an implementation item is called `implementation` in the settings;
  "item" is the general word for every kind.
- **MC-D5** *(approved 2026-12-06)* A project has one docs folder and one README in it.
- **MC-D6** *(approved 2026-12-06)* A command-line option wins over the same setting in the file.
