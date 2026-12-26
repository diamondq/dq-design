# P-C122 A `list` command prints one compact line per item

Summary: P-C122 Status: done Scope: project Desc: `dq-design list` prints one line per decision, question, research topic, implementation item or change (id, status, first line), filtered by kind, subsystem or status, so an agent or person can see what a subsystem already settles without opening `design.md`.

- *Created:* 2026-12-26
- *Spawned:* `TC-D119`, `TC-I118`
- *Outcome:* `dq-design list` exists (`TC-D119`, `TC-I118`): one line per record, filtered by kind, subsystem and status, counts when no filter is given, and its own JSON list.

Raised by the user on 2026-12-26, in a talk about design files that grow past 100 decisions (medialy's `processing`
subsystem has 126). `show` needs an id, and `ready` lists work, so nothing answers "what does this subsystem already
decide?". An agent that is about to write a decision has to skim or grep `design.md`, which is the one place where a large
file costs it something, and which gets worse if decisions ever move to one file each.

Proposed:

- `dq-design list [--kind decision|question|research|item|change|goal] [--subsystem XX] [--status <word>] [--json]
  [--history]`.
- One line per record: the id, the status word and the first sentence (or the first N characters) of the text. A
  superseded decision prints as it does in `show` (one line, `superseded by <id>`), and is left out unless `--history` is
  given, so the list shows the live rules.
- Read-only, no file written, and cheap in tokens (`TC-D85`, `measure`). The line ends where a long decision would
  otherwise run on.
- The output is stable and sorted by id, so it can be diffed and used as the input to `show <id>...`.

Things to watch:

- It has to work the same whatever layout holds the decisions (one `design.md` per subsystem today, possibly one file per
  decision later), so it reads through the model and never through the files.
- The guide's "Implementing the design" and the skill stub should say when to use it (before writing a new decision, to
  find the one to modify or supersede), and `measure` should count its output.
- A new command needs a `CHANGELOG.md` entry (`TR-D5`).

## Questions to settle when accepted

1. *(done; by TC-D119)* How long is the text on a line (first sentence, a character limit, or a setting in `dq-design.toml`)?
2. *(done; by TC-D119)* Does `list` with no filter print the whole project, or does it require a kind or a subsystem, so that a careless call
   does not print thousands of lines?
3. *(done; by TC-D119)* Does it cover goals and changes, or only the items inside `design.md` and `implementation.md`?
4. *(done; by TC-D119)* Is `ready --json`'s item list reused, or does `list` have its own JSON shape (`OV-D60`)?
