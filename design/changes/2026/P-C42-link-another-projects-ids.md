# P-C42 Link another project's ids through its checkout

Summary: P-C42 Status: done Scope: OV Desc: Turn a cited `<project>-<id>` into a hyperlink to its definition in the local checkout that the project's `[projects]` path names.

- *Created:* 2026-12-13
- *Spawned:* `OV-D47`, `OV-I37`
- *Outcome:* done on 2026-12-16: the HTML overview, the deferred pages and the HTML copies of the docs link a cited
  `<project>-<id>` of a project with a `path` to its anchor in that project's own built copy, or to its Markdown file;
  `STATUS.md`, the indexes and the JSON hold no path (`OV-D47`, `OV-I37`).

Raised by the user on 2026-12-13. A `<project>-<id>` such as `healthly-PS-D21` is plain text in the HTML overview and
the copies of the docs. A project with a `path` in `[projects]` (`MC-D7`) already has that checkout read, to report an
id that is missing or superseded there (`CX-D20`), so the file that defines the id can be found.

This change covers only the `path` case. A `url` is not enough to reach an id, so links made from `url` are left out.

`MC-D8` (7) says that a generated file never holds a `[projects]` `path`, so that it is the same on every machine. A
link into a local checkout has to hold that path in some form, so taking this change on needs a new decision that
narrows that rule.

## Questions to settle when accepted

1. *(settled by OV-D47)* Which generated files may hold a link into a checkout, given `MC-D8` (7)? The HTML pages are
   built under `target/`, while `STATUS.md` and the indexes are committed.
2. *(settled by OV-D47)* What does the link open: the other project's Markdown file, a copy of that file rendered into
   this project's copies folder (which can carry an anchor on the id), or the copy the other project has built itself?
3. *(settled by OV-D47)* Where are cited ids linked: the overview and deferred pages, the copies of the docs, or both?
