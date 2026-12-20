# P-C110 Notifications are sent as plain text, with no project or event marker and no summary of the item

Summary: P-C110 Status: done Scope: TC Desc: the messages of `notify`, the agent hooks and `end-work` are sent to Apprise as plain text, so Matrix shows a literal `# <project>` line; they carry no marker of the event or the project, and name an item only by its id; send them as markdown to every service, with an event glyph, a project glyph, the item's own text as a quiet quote under the lead line and the comment, as rendered markdown, below it.

- *Created:* 2026-12-20
- *Spawned:* `TC-D103`, `MC-D13`, `TC-I99`, `MC-I8`
- *Outcome:* MC-I8 and TC-I99 are done. `[notify]` takes `glyph`, and a project without one gets a square picked by the
  SHA-256 of its name. `notify`, the agent hooks and `end-work` build one message (project glyph and name as the title,
  an event glyph, word and id as the lead line, the item's text as a quote, then the comment) and send it to Apprise as
  markdown. `notify` takes `--kind`.

Raised by the user on 2026-12-20, who reads the messages in the Cinny Matrix client, where the notifications of several
projects (healthly, medialy, dq-design, ...) arrive in one room. This change is the record only: no decision is written
and nothing is implemented.

## Vocabulary

The existing texts call everything a "summary", which is wrong once a message also carries the summary of an item. This
change uses these words, and the decisions and the code follow them:

- **Title line:** the first line of the message, `# <project glyph> <project name>`. It is the `title` given to Apprise.
- **Lead line:** the first line of the body: `<event glyph> <event word> <id>`, for example `✅ Finished P-C12`. The event
  word is `Finished` or `Aborted` for a run, and is absent for a question, a permission prompt and the end of a turn.
  The id is absent when the message names no item.
- **Item text:** the `Desc:` text of the item named by the id, else its title (the helper of `TC-D95` (4)). New. It is
  shown as a block quote on the line under the lead line, a quieter line than the comment.
- **Comment:** what the caller says about the event, shown below the item text as rendered markdown. It is what
  `dq-design notify "<...>"`
  takes today, which `TC-D52` and the code call the "summary", and also the text the hooks and `end-work` build (such as
  "2 commit(s), 1 change(s) recorded"). The word "summary" is kept only for the `Summary:` line and the summary of an
  item.
- **Event glyph** and **project glyph:** the emoji described below.

## What the code does today

- `notify.py` (`_send_one`) calls Apprise's `notify(body=..., title=...)` with no `body_format`, so Apprise treats the
  body as plain text. For Matrix, the plugin (Apprise 2.4.0, `plugins/matrix/base.py`) then sends only
  `body = "# <title>\r\n<body>"` with no `formatted_body`, so Cinny shows the `# <project>` line literally. With the body
  format set to markdown the plugin also sends `format: org.matrix.custom.html` and a rendered `formatted_body`, and the
  same `# title` becomes a heading. The `msgtype` of the URL (`text` or `notice`) is not involved.
- Apprise takes one body in one declared format and converts it for each service to that service's own format; it does
  not take a text version and a markdown version and pick one. Markdown becomes HTML for Matrix and the other HTML
  services (a `# ` heading, emphasis and code are rendered). For a text-only service the conversion leaves most of the
  markdown as it is: a `\_` escape stays, and a fenced block loses its fence to a single backtick (tested with
  Apprise 2.4.0).
- Four places build a message, each with its own text: `dq-design notify "<comment>" --id <id>` (`cli.py`,
  `"<id>: <comment>"`), the delayed send of the agent hooks (`agent_hooks.py` `send`, `"<id>: <comment>"` where the id
  was found in the question or the agent's last message), the finish message of `end-work` (`workrun.py`,
  `"Finished <id>: N commit(s), N change(s) recorded"`), and the skill texts that tell an agent to call `notify`
  (`skill/implement.md`, `skill/implement-worktrees.md`).
- The title is the project name (`[project] name`, else the root folder's name) for every message.
- `workrun.py` already has a helper that returns the `Desc:` text of a goal, change or item, and its title when it has
  none (`TC-D95` (4)).
- Apprise's Matrix `?image=yes` posts the icon as a separate `m.image` event (so one more message), with an http(s) URL
  where Matrix expects `mxc://`; the HTML pages' icon (`P-C108`) is a local file embedded as a `data:` URI. Neither
  serves as an icon in the message, so a glyph in the text is used instead.

## Proposal

What the user settled in conversation:

1. **Markdown for every service.** `notify` passes `body_format=NotifyFormat.MARKDOWN` to Apprise for all URLs, not a
   setting per URL.
2. **An event glyph, before the first line of text**, that is at the start of the lead line, one per kind of event.
   Suggested set: a question `❓`, a permission prompt `🔔`, the end of a turn and a finished run `✅`, an aborted run
   `🛑`. Only long-established, single-codepoint emoji, so an older client does not show a box.
3. **A project glyph in the title line**: `# 🩺 healthly`. It is the glyph of a new `[notify]` setting (one emoji) in
   `dq-design.toml`; an empty value turns it off. When the setting is absent, a coloured square (🟥 🟧 🟨 🟩 🟦 🟪 🟫 ⬛
   ⬜) is derived from a stable hash of the project name, so a project with no setup is still told apart from the others
   in a shared room (a collision is resolved by setting the glyph).
4. **The item text as a quote under the lead line, the comment below it as markdown.** The item text is that of the id
   the message names, for every message that names one: `notify --id`, the hooks (question, permission, end of turn),
   `end-work` and the `skill` texts. An id that is not found in the design keeps the bare id and has no quote line. The
   comment is separated from the quote by a blank line (a single newline would be folded by markdown) and is rendered
   as markdown, so the caller decides what is rendered; it is not escaped. The user first proposed the comment in a code
   block and changed it to markdown, with the item text as the quiet part. Without a comment there is no last part;
   without an id the lead line is the event glyph and the event word alone.

Examples (the title line is the Matrix heading):

````text
# 🩺 healthly
✅ Finished P-C12
> notifications get a summary

2 commit(s), 1 change(s) recorded
````

````text
# 🟦 dq-design
❓ OV-D58
> the HTML pages get an icon

waiting for your answer
````

## What changes

- A decision (proposed) for the markdown format, the layout, the vocabulary, the glyphs and the lookup of the item text,
  which modifies `TC-D52` (and `TC-D53`/`TC-D54` where they name the body); its text says "comment" where `TC-D52` says
  "summary" of a message. A second one for the `[notify]` glyph setting and its default.
- `notify.py`: the body format on the send, and one function that builds the title line, the lead line, the item text
  quote and the comment from the glyphs, the id, the item text and the comment.
- `config.py`: the `[notify]` glyph setting with validation, `--show-config`, and the default from the hash.
- `cli.py`, `agent_hooks.py`, `workrun.py`: call that function instead of building the text in four places. The hook's
  waiting process loads the design model, or only the one id's `Desc:`, to find the item text.
- The `skill` texts (`implement.md`, `implement-worktrees.md`) and the manual page for `notify` and its setting: the
  argument of `notify` is called the comment.
- Tests with false-positive cases: an id not in the design, an item with no `Desc:`, text with markdown characters in
  the item text, a comment with markdown (sent unchanged), no comment, no URL, a project glyph that is empty, set, and
  defaulted (stable across runs and machines).
- `CHANGELOG.md` gets one entry (the text of every notification changes).

## Questions to settle when accepted

1. *(done; by TC-D103)* Is the set of event glyphs fixed, or can the `[notify]` section change or switch them off?
   Answer: fixed.
2. *(done; by TC-D103)* What event glyph has a message sent by hand with `dq-design notify "<comment>"`, which has no
   kind of event? Answer: a `--kind` option with the four kinds, and no event glyph when it is not given.
3. *(done; by TC-D103)* Is the argument of `dq-design notify` renamed in the help text and the docs only, or does it get
   a new option such as `--comment`? Answer: the help text and docs only; the positional stays.
4. *(done; by TC-D103)* Which characters of the id and the item text, which are data, are escaped for markdown?
   Answer: the characters that change the rendering (backslash, backtick, asterisk, underscore, brackets, a leading `#`
   or `>`). The comment is not escaped, since it is markdown on purpose (question 6).
5. *(done; by TC-D103)* A service that shows text only displays the markdown as it is. Is that cost accepted, with one
   markdown body for every service? Answer: accepted.
6. *(done; by TC-D103)* Is the comment shown in a code block or in a block quote? Answer: neither. The comment is
   markdown, rendered, so that a caller decides what is rendered; the item text is the quiet part, a block quote under
   the lead line.
7. *(done; by MC-D13)* How is the default project glyph derived? Answer: the SHA-256 of the project name, one of nine
   squares.
8. *(done; by TC-D103)* Where does the hook's waiting process find the item text? Answer: the full model, with a
   fallback to the bare id on any failure.

## Recorded when accepted

- `TC-D103` (the message: format, title line, lead line, item text, comment, glyphs, `--kind`, vocabulary, lookup) and
  `MC-D13` (the `[notify]` `glyph` setting and its default), both `proposed` for the user to approve.
- `TC-I99` (the message builder and its callers, blocked by `MC-I8` and `TC-D103`) and `MC-I8` (the setting, blocked by
  `MC-D13`).
