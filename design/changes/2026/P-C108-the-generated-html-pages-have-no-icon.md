# P-C108 The generated HTML pages have no icon, so their browser tabs show the browser's blank default

Summary: P-C108 Status: done Scope: OV Desc: the overview, the deferred pages and the HTML copies of the docs carry no `<link rel=icon>`, so every tab shows the default icon; a project should be able to put its own icon on them, found at a default location and overridable in `dq-design.toml`.

- *Created:* 2026-12-20
- *Spawned:* `OV-D58`, `OV-I48`
- *Outcome:* OV-I48 is done. The overview, the deferred pages and the HTML copies embed a `data:` URI icon link. The
  icon defaults to `<docs>/favicon.svg` and is set with `[output] icon` in `dq-design.toml` (empty turns it off, a named
  missing file or a wrong type is a config error), and its bytes are part of the copies' hash. This repository now has a
  `design/favicon.svg`.

Raised by the user on 2026-12-20: the generated HTML pages should show an icon. The tool should look for the icon file
at a default location, and `dq-design.toml` should be able to name another file. This change is the record only: no
decision is written and nothing is implemented.

What the code does today:

- Three places write a page head, none with an icon: the overview and the deferred pages in `src/dq_design/output/html.py`
  (two `<!DOCTYPE html>` heads), and the HTML copies of the docs in `src/dq_design/output/copies.py`.
- A search of `src/` for `icon` and `favicon` found nothing, and `config.py` has no setting for one.
- The pages are opened from `file://`, from a static host (`build --site <dir>`, `P-C88`), and from the CI deploy, so the
  icon has to work in all three. The copies sit in `design-overview.files/` below the overview, at different depths.

## Proposal

- **Default location:** `design/favicon.svg`, that is `<docs>/favicon.svg`, next to the README the design already starts
  from. The design folder is where the project's own design files live, the path follows the configured `docs` folder, and
  SVG is one small text file that scales to every tab size and is easy to review in a diff. If the file is absent the
  pages carry no icon link, as today, so nothing changes for a project that has none and no finding is raised.
- **Override:** one setting in `dq-design.toml`, a path relative to the repository root, for example
  `icon = "assets/logo.svg"` (the section it belongs in is question 2). An empty value turns the icon off even when the
  default file exists. A path that names a missing file is a config error that stops the run, as for other paths in the
  file, rather than a silent fallback.
- The generated pages reference or embed the file (question 1), and the type is taken from the extension (`.svg`, `.png`,
  `.ico`).

## Questions to settle when accepted

1. *(done; by OV-D58)* Link or embed? (a) Copy the icon into `design-overview.files/` and give each page a relative
   `<link rel=icon href=...>`; the pages stay small and the browser caches the file, but one more file must be written,
   kept in step and published by `build --site`. (b) Embed it in each page as a `data:` URI; each page is
   self-contained and works from `file://` and when a single page is mailed or copied, at the cost of the icon's size in
   every page (fine for a small SVG, wasteful for a large PNG). I recommend (b) for an icon up to a size limit (a few
   KB), and a clear finding above it.
2. *(done; by OV-D58)* Where does the setting live: a new `[output]` section, `[html]`, or an existing section? The answer follows
   what `config.py` already groups, so it is a look at that file before a choice.
3. *(done; by OV-D58)* Does a change of the icon file make the generated pages stale? The copies are rewritten only when stale
   (`OV-D12`, a hash in the first line), so the icon bytes have to go into that hash, or an edited icon would not reach the
   copies until their docs change.
4. *(done; by OV-D58)* Which types are accepted? I recommend `.svg`, `.png` and `.ico`, any other extension a config error, with
   the `type` attribute and MIME type taken from the extension.
5. *(done; by OV-D58)* Does `dq-design init` write a starter icon, or only mention the setting? I recommend only mention it: an
   invented logo in someone else's repository is not a default anyone asked for.

## To record when accepted

- A decision (proposed) for the default location, the override and the empty-value opt-out, one for the way the icon
  reaches the pages (question 1) and its hash (question 3).
- An implementation item for the setting in `config.py` (including `--show-config` and validation), the icon link in the
  three page heads, the copies hash, tests with false-positive cases (no icon file, icon turned off, a missing named
  file), the manual page for the setting, and a `CHANGELOG.md` entry (the generated pages change).
