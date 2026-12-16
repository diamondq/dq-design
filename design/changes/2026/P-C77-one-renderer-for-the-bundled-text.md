# P-C77 One renderer for the bundled text

Summary: P-C77 Status: open Scope: TC Desc: The guides, references and generated output take their words (type names, id letters, status words) from one vocabulary through one renderer, instead of four ways of filling in text.

- *Created:* 2026-12-16
- *Spawned:*
- *Outcome:*

Raised by the user on 2026-12-16, while recording P-C76: the bundled Markdown and the tool's output are filled in by
different mechanisms, and each new need adds another.

What exists today:

- `str.replace` on plain markers (`{{worktrees}}`, `{{subagent-state}}`, `{{subagent-no-state}}`, `{{hooks-present}}`).
- A regex include (`{{shared: <heading>}}`) in `implement-worktrees.md`.
- A regex conditional (`{{if-no-hooks}}`) in `implement.md`.
- Sentence constants and `%` formatting in `skill/__init__.py`, and string building in `output/`, `model/ready.py`,
  `model/show.py` and the checks' messages.

None of these takes a word from the project's settings. The guides, the references and the output therefore print the
default words, whatever `[ids]`, `[status.*]` and `[goals] word` say (the gap that the follow-up change on hard-wired
words closes). Stub copies in `.agents/skills/`, `.claude/skills/` and `skills/dq-design/` cannot vary per project.

Proposed:

- One `Vocabulary`, built from `Config` (next to `Grammar`): the name of each item type, its id letter, its status
  words by role, and the goal word. It is the only place that knows which words the project chose.
- One small renderer for the bundled Markdown, with one placeholder syntax (for example `{{id.decision}}`,
  `{{status.decision.approved}}`, `{{name.goal}}`), standard library only (`TR-D13`; no template engine). The existing
  markers (`shared`, `if-no-hooks`, `subagent-state`, `hooks-present`, `worktrees`) move onto the same renderer.
- The renderer is strict: an unknown placeholder, or a `{{` left after rendering, is an error, and a test covers every
  bundled file.
- The Python modules that print text for a person or agent (`ready`, `show`, the findings, `STATUS.md`, the HTML) read
  their words from the same `Vocabulary`. The checks keep comparing the default word of each role (`Grammar`).
- A test renders every bundled text with the `build_variant` settings and fails if a default word survives.
- The checked-in stubs stay neutral and point at `dq-design skill`.

The renderer takes the words as they are today (id letters, status words, goal word). When the item type names become
settings, the vocabulary gains entries and no placeholder syntax changes. The token baseline (`TC-D75`) is checked with
`measure --compare`.

## Questions to settle when accepted

1. Which placeholder syntax: `{{kind.key}}` as above, or another form that is easy to tell from the Markdown around it
   and from the existing markers?
2. Does the renderer apply to the references (`conventions.md`, `model-files.md`, ...) and the example ids in them, or
   only to the guide, the implement workflows and the stub? An example id (the made-up `example-PC-D5`) may need to stay as
   written.
3. Where does the vocabulary live: in `grammar.py` beside `Grammar`, or a module of its own?
4. Are the existing markers moved in this change, or left until a later one?
5. Is the strict leftover-`{{` check too strict for text that shows the marker syntax itself (a reference on how the
   renderer works)? If so, how is such text written?
