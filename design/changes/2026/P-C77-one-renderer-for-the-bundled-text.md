# P-C77 One renderer for the bundled text

Summary: P-C77 Status: done Scope: TC Desc: The guides and references fill in the text that varies (settings, calling agent, hooks, shared sections) through one strict renderer, instead of four ways of filling in text.

- *Created:* 2026-12-16
- *Spawned:* `TC-D79`, `TC-I65`
- *Outcome:* done on 2026-12-16: one strict `{{kind.key}}` renderer (`src/dq_design/skill/render.py`) fills in the
  guide, the implement workflows, the stub and the references; the old markers are includes, conditionals and values of
  it; the guide's settings block and `--show-config` read the same lookup (`TC-D79`, `TC-I65`).

Raised by the user on 2026-12-16, while recording P-C76: the bundled Markdown is filled in by different mechanisms, and
each new need adds another.

What exists today:

- `str.replace` on plain markers (`{{worktrees}}`, `{{subagent-state}}`, `{{subagent-no-state}}`, `{{hooks-present}}`).
- A regex include (`{{shared: <heading>}}`) in `implement-worktrees.md`.
- A regex conditional (`{{if-no-hooks}}`) in `implement.md`.
- Sentence constants and `%` formatting in `skill/__init__.py`, and a settings block built by string concatenation
  (`format_project_settings`).

The bundled text names settings that do vary per project (the docs folder, the changes folder, the approval bypass
variable, the manual's covers keyword) as placeholders of its own or not at all, and the stubs in `.agents/skills/`,
`.claude/skills/` and `skills/dq-design/` cannot vary per project.

The id letters, the status words and the goal word are not part of this change. They stop being settings in P-C78, after
which the text states them as plain words and needs no placeholder for them. If a setting that names a word is ever
added again, it joins this renderer as one more placeholder.

Proposed:

- One small renderer for the bundled Markdown, with one placeholder syntax (for example `{{setting.docs}}`,
  `{{agent.name}}`), standard library only (`TR-D13`; no template engine).
- The existing markers (`shared`, `if-no-hooks`, `subagent-state`, `hooks-present`, `worktrees`) move onto the same
  renderer, as includes, conditionals or values.
- The renderer is strict: an unknown placeholder, or a `{{` left after rendering, is an error, and a test renders every
  bundled file.
- The Python modules that print settings (the guide's settings block, `--show-config`) read them through the same lookup
  the renderer uses.
- A test renders every bundled text with the `build_variant` settings and fails if a default setting value survives in
  the text (for example the default docs folder).
- The checked-in stubs stay neutral and point at `dq-design skill`.

The token baseline (`TC-D75`) is checked with `measure --compare`.

## Questions to settle when accepted

1. *(settled by TC-D79)* Which placeholder syntax: `{{kind.key}}` as above, or another form that is easy to tell from
   the Markdown around it and from the existing markers?
2. *(settled by TC-D79)* Does the renderer apply to the references (`conventions.md`, `model-files.md`, ...), or only
   to the guide, the implement workflows and the stub? The references mention the docs folder and the changes folder in
   many places, and an example id (the made-up `example-PC-D5`) must stay as written.
3. *(settled by TC-D79)* Where does the lookup of settings live: in `grammar.py` beside `Grammar`, or a module of its
   own?
4. *(settled by TC-D79)* Are the existing markers moved in this change, or left until a later one?
5. *(settled by TC-D79)* Is the strict leftover-`{{` check too strict for text that shows the marker syntax itself (a
   reference on how the renderer works)? If so, how is such text written?
