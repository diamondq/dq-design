# P-C115 Reads show only live decisions and a superseded body moves to an archive

Summary: P-C115 Status: done Scope: project Desc: `show`, `ready`, the digests and the guides leave out superseded bodies by default, and a superseded decision's body moves to an archive file, leaving a one-line stub in `design.md`.

- *Created:* 2026-12-23
- *Spawned:* MI-D48, CX-D35, TC-D107, TC-D108, TC-D109, OV-D59, OV-D60, MI-D49, MI-D50, CX-D36, CX-D37, MI-I28, CX-I29, CX-I30, TC-I103, TC-I104, OV-I49
- *Outcome:* A superseded decision's body now lives in `archive.md` next to its `design.md`, with a one-line stub left behind. The model, the approval guard, the checks (`decision-unarchived`, `archive-orphan`, `stub-without-entry`), the overview (an archive page, links and a JSON `archive` key), `show --history` and the `dq-design archive` command are implemented, and this repository's 15 superseded decisions are archived. Decisions have no `dropped` status (`MI-D49`, `MI-D50`), an added JSON key does not raise the format (`OV-D60`), and `show` passes through a superseded decision to its successors (`TC-D109`).

Raised by the user on 2026-12-23. New decisions often modify or supersede earlier ones, and the superseded text stays in
`design.md`. Over time the dead text grows, and an AI that reads it can take a replaced rule for a current one. Two
parts, to be done together:

- **Live-only reads by default.** `show`, the ready query, the subsystem digests and what the skill tells the AI to read
  leave out the bodies of superseded and dropped decisions. A superseded decision appears as one line, such as
  `TC-D12 superseded by TC-D40`. An explicit flag (name to be settled) brings the full text back.
- **Archive the body.** When a decision is superseded, its body moves to an archive file next to `design.md` (for example
  `design/<layer>/<subsystem>/archive/`), and a stub (the id, the `superseded by` tag and no body) stays in `design.md`
  so the id still resolves and the citation checks keep working. Git history and the originating change file keep the
  reasoning. The skill tells the AI not to read the archive folder unless asked.

What the user settled before recording this change:

- Moving the body of an approved decision out of `design.md` is acceptable, because the approval guard verifies that the
  archived body is identical to the original text. Nothing else about an approved decision changes.

Things to watch:

- The approval guard has to allow the move and must refuse an archived body that differs from the original.
- Ids stay permanent and resolvable: `show`, the checks, the HTML copies and the citation checks follow a stub to the
  archive when the full text is asked for.
- Research and change files cite superseded ids (about 60 citations in the case behind `P-C66`); those citations must
  keep working and must not be reported.
- Dropped questions, research topics and implementation items may need the same treatment; to be settled.

## Questions to settle when accepted

1. *(done; by TC-D107)* Which flag brings the full text of a superseded decision back (for example `--history`), and
   does it apply to every read command or only to `show`? (Answered 2026-12-23: `--history`, on every command that
   prints decision text.)
2. *(done; by MI-D48)* Is the archive one folder per subsystem, one file per decision, or one file per subsystem? Where
   does the stub keep the date and the id of the superseding decision? (Answered 2026-12-23: one file per subsystem; the
   stub keeps the tag with the superseding id, and git holds the date.)
3. *(done; by TC-D108)* Does the move happen automatically when a decision is tagged superseded (by `build`), or by an
   explicit command that the AI runs and the user approves? (Answered 2026-12-23: both: an explicit command, and a
   finding that reports a body left in `design.md`; `build` does not edit.)
4. *(done; by MI-D48)* Do dropped questions, research topics and implementation items get archived the same way, or
   only decisions? (Answered 2026-12-23: decisions only.)
5. *(done; by TC-D108)* May an existing repository be converted in one step (a command that archives every superseded
   decision already there), and does the conversion need the user's approval of the diff? (Answered 2026-12-23: yes,
   the same command, and the user reviews the diff.)
