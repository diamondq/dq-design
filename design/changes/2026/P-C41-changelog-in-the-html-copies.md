# P-C41 A copy of CHANGELOG.md, linked from the overview

Summary: P-C41 Status: done Scope: OV Desc: When the project has a CHANGELOG.md, render an HTML copy of it with the copies of the docs, and link to that copy from the HTML overview.

- *Created:* 2026-12-13
- *Spawned:* `OV-D40`, `OV-D41`, `OV-I29`
- *Outcome:* done on 2026-12-13: `build` renders a root `CHANGELOG.md` as `CHANGELOG.md.html` with the copies, and the
  HTML overview links to it under the title (`OV-I29`).

Raised by the user on 2026-12-13. `build` renders an HTML copy of every Markdown file of the docs folder (`OV-D11`), under
`target/`. A project's `CHANGELOG.md` sits outside the docs folder, so it has no copy and the overview page has no way to
reach it. When the file is present, it should be rendered with the others (as `CHANGELOG.md.html`), and
`design-overview.html` should link to it. A project without one is unaffected.

The questions were answered by the user on 2026-12-13; the decisions named in `Spawned:` hold the answers.

## Questions to settle when accepted

1. *(settled by OV-D40)* Which file counts: only `CHANGELOG.md` at the repository root, or a setting that names the file
   (for a project that keeps it elsewhere or calls it something else)?
2. *(settled by OV-D41)* Where does the overview page link to it: a line at the top under the title, or at the foot of
   the page?
3. *(settled by OV-D40)* Are the ids in the changelog linked to their definitions, as in the copies of the docs
   (`OV-D22`)?
4. *(settled by OV-D40)* Does a link to `CHANGELOG.md` from a design doc open the copy instead of the original file, as
   links between docs do (`OV-D11`)?
