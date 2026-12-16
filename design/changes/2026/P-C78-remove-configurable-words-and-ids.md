# P-C78 Remove the configurable words and ids

Summary: P-C78 Status: done Scope: TC Desc: The id letters, the status words and the goal word stop being settings: the tool uses one fixed vocabulary, so the guides, the references and the output can state it as plain text.

- *Created:* 2026-12-16
- *Spawned:* `TC-D81`, `TC-I67`
- *Outcome:* The id letters, the status words and the goal word are fixed constants (`TC-D81`, `TC-I67`); a project file that sets one stops the run. The approved decisions that called them settings are modified by `TC-D83`, which modifies `MC-D3` and `MC-D4` instead of superseding them.

Raised by the user on 2026-12-16, while recording P-C76. The guides, the references and the tool's output name the default
words (`*(approved)*`, `todo`, `-D<n>`, "goal") although `[ids]`, `[status.<kind>]` and `[goals] word` let a project
change them. Making all that text follow the settings would mean a vocabulary layer, a renderer for every sentence and a
guard test. Removing the settings costs less and leaves the text correct as written.

What the settings are worth. They came with the extraction from healthly, so that a project with its own words could adopt
the tool (`design/history/TODO.md`, step 3, and `MC-D3`); the type names ("decision", "question") were never settings
because they are prose, not something the tool reads. On 2026-12-16 the configs of healthly, mobiley, financial-modelling
and dq-design itself were checked: none sets `[ids]`, `[status.*]` or `[goals]`. The user controls every user of the
tool and expects no one else to override them, so the removal is outright, with no deprecation release.

Proposed:

- Remove the `[ids]` kind letters (`decision`, `question`, `research`, `implementation`, `change`, `goal`), the
  `[status.<kind>]` tables and `[goals] word`. The letters are D, Q, R, I, C and G, the words are the default table of
  each kind, and the goal word is "goal".
- A project file that still sets a removed key stops the run with the existing unknown-key error (exit 2, `MC-D1`), so the
  removal is loud and nothing is ignored.
- `Grammar` no longer translates words: `tag_canon`, `item_canon`, `decision_canon`, `change_canon` and the per-kind
  word maps go, and the checks compare the fixed words directly.
- The guide's settings block no longer reports "Custom ID settings" or "Custom status words". `--show-config`, the
  config module docstring and the manual lose the removed settings.
- The tests lose the non-default status and id parts of the `build_variant` fixture; the fixture stays for the settings
  that remain.
- The removal is a change of a setting, so it goes in `CHANGELOG.md` (`TR-D5`).
- The approved decisions that describe the settings are superseded or modified by new decisions the user approves
  (`MC-D3`, `MC-D4`, the "word and letter are settings" parts of `MI-D6` and `MI-D21`, and any others the audit finds).

This change makes the hard-wired text in the guides, the references and the output correct as it stands, so it replaces
the idea of rendering the project's own words. P-C77 still covers the other text that varies (the docs folder, the bypass
variable, the calling agent, hooks).

## Questions to settle when accepted

1. *(settled by TC-D81)* Which of the `[ids]` keys stay? The subsystem `prefix` pattern and `project_prefix` shape the ids a project writes
   (and `project_prefix` keeps change ids apart from subsystem prefixes), so the proposal keeps them. Is that right, or
   does the whole `[ids]` table go?
2. *(settled by TC-D81)* The status words become fixed, but the roles behind them stay in `config.py` as constants. Is it enough that they are
   constants, or should the tables stay as a documented list in one place?
3. *(settled by TC-D81)* Which approved decisions does this supersede or modify, and is the list in the proposal complete? An audit of the
   design tree (`dq-design show` on each cited id) settles it before the decisions are written.
4. *(settled by TC-D81)* Does the removal land in one release, or in two steps (first the settings and translation, then the clean-up of the
   texts)?
