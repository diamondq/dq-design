# P-C124 Decisions, questions and research topics get a bold lead-in title

Summary: P-C124 Status: done Scope: project Desc: A decision, question or research topic starts its text with a bold title (`- **XX-Dn** *(approved)* **Site mode.** ...`), the model, `show`, `ready`, `list`, the HTML and the JSON carry it, a missing title fails the build, and a model titles every existing record in batches.

- *Created:* 2026-12-26
- *Spawned:* `MI-D54`, `CX-D52`, `CX-D53`, `TC-D121`, `MI-I31`, `CX-I41`, `TC-I121`, `TC-I122`
- *Outcome:* A decision, question or research topic now starts with a bold title (`MI-D54`). The model, `show`, `ready`,
  `list` and the JSON carry it (`MI-I31`, `TC-I121`), `title-missing` and `title-too-long` fail the build and
  `decision-too-long` counts after the title (`CX-I41`), and all 511 existing records are titled (`TC-I122`).

Raised by the user on 2026-12-26, after `P-C122` (`list`) showed that the first sentence of a decision is often a label
or a relation ("Adds to `OV-D7`:", "Site mode (`P-C88`).") and so makes a poor one-line summary. Implementation items,
goals and changes already have a title; decisions, questions and research topics do not. A title written on purpose
gives `list`, `show` and `ready` a line that says what the record is, with no heuristic over the prose.

Proposed:

- *Form.* A bold lead-in after the tag: `- **OV-D52** *(approved)* **Site mode.** A build with ...`. The title is a
  short phrase (a sentence fragment, ending in a full stop inside the bold) that names the rule or the topic. No new tag
  clause. The first line stays `- **XX-Dn** *(word; clause)* text`, with the title as the start of the text.
- *Model and output.* The model reads the title and keeps it apart from the rest of the text. `show` prints it in the
  header, `ready` and `list` use it as the line, the HTML copies show it, and the JSON gains a `title` key (an added key
  does not raise the format, `OV-D60`). A record without a title falls back to its first sentence, as `list` does today
  (`TC-D119`).
- *Check.* A new finding kind, `title-missing`, for a decision, question or research topic with no title. It is not
  baselined: it fails the build (`build --strict`) until every record has a title, so a new record cannot be added
  without one and the backlog is cleared at once.
- *Migration.* A model writes a title for every existing record, in batches by subsystem, and the user reviews each
  diff. An approved decision is guarded (`CX-D3`), so each batch that touches one is left as a diff for the user, who
  commits it with the bypass variable (`[approval] bypass_env`), as for the shortening of decisions. The migration adds
  the title and changes nothing else in the text. Titles of superseded decisions are written too, in `archive.md` as
  well as the stub.

Things to watch:

- The grammar is closed (`MI-D5`): the bold lead-in must not be read as the tag, an id or a clause, and a record whose
  text already starts with bold (for example a bold word) must not be mistaken for a title. The parser needs a rule for
  what makes a bold lead-in a title.
- A new finding kind goes in `config.py` (`OTHER_KINDS` or a `CHECK_GROUPS` entry), and healthly sees it when it bumps
  its pin, so `CHANGELOG.md` records it (`TR-D5`) and its first run after the migration must be clean.
- The approval guard compares the text of an approved decision, so adding a title must count as an edit the user can
  review and bypass, and not hide a real change. A tag-only exception is not enough, because the title is in the text.
- The rendered copies (`OV-D11`), `show --brief` and the token cost of the guides (`TC-D85`, `measure`) change, and the
  guide, the stub and `conventions.md` / `model-files.md` say how to write a title.
- `P-C122`'s `list` prints the title instead of the cut first sentence once the model carries it.

## Questions to settle when accepted

1. *(done; by MI-D54)* What exactly marks a bold lead-in as a title (the first text after the tag is a bold span that ends the sentence), and
   how are existing records that start with another bold span handled?
2. *(done; by CX-D52)* How long may a title be (a character limit as a check, or a convention only), and does it end with a full stop?
3. *(done; by CX-D52)* Does a title count in `decision_max_chars` (`CX-D49`), or is the limit counted over the text after the title?
4. *(done; by MI-D54)* Does a superseded decision keep its title in the stub left in `design.md`, or in `archive.md` only?
5. *(done; by TC-D121)* Are the titles of the migration written by one model pass per subsystem with the user reviewing each diff, or by a
   check that rejects a title that repeats the id or the first words of the text?
6. *(done; by TC-D121)* Does `list` still need the first-sentence fallback once every record has a title, or is a record without one only a
   `title-missing` failure?
