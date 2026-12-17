# P-C88 Publish the HTML pages from a CI run, as a static site or an artifact

Summary: P-C88 Status: done Scope: project Desc: `build` writes the overview pages into `target/` for a person at a checkout, with a page named `design-overview.html`, links to other projects as `file:` links and rewrites of tracked files, so a CI run cannot publish them; add a site mode that writes a self-contained folder, and a generated GitHub workflow that uploads it as an artifact and, for a public repository, deploys it to GitHub Pages.

- *Created:* 2026-12-17
- *Spawned:* OV-D52, OV-D53, OV-D54, TC-D92, TR-D22, CX-D32, OV-I42, OV-I43, TR-I12, TC-I81, TC-I82, CX-I26, TC-I86
- *Outcome:* `build --site <dir>` writes the pages as a self-contained folder with relative links, writes nothing
  tracked, shows other projects' ids as plain text and refuses a shallow clone when the age columns are on;
  `init --ci github [--public] [--force]` generates the workflow pinned to the tagged release; `check` prints
  `notice[workflow-pin-old]` for an old pin; `docs/ci-publishing.md` and `CHANGELOG.md` describe it, and this
  repository publishes its own site (`OV-D52`, `OV-D53`, `OV-D54`, `TC-D92`, `TR-D22`, `CX-D32`).

The request: a CI run generates the whole set of HTML pages (the overview, the four deferred pages and the copies of
the docs) so they can be used as an artifact, and on GitHub they are viewable as a site (GitHub Pages). The change is
not only about GitHub: any CI engine must be able to publish the folder, and GitHub must work completely.

What stands in the way today (read from the code on 2026-12-17):

- The entry page is `design-overview.html`, so a host that serves a folder has no `index.html`.
- `build` rewrites tracked files (`STATUS.md`, the changes index, the goals index), which dirties a CI checkout.
- Links to another project's ids (`output/foreign.py`, `OV-D47`) are `file:` links into a local checkout, dead on a
  published site.
- The age and heat columns need the git history, and GitHub's default checkout is shallow (depth 1), so they would be
  wrong or empty.

Agreed in discussion with the user, 2026-12-17:

- Pages is published from the default branch only. GitHub Pages serves one site per repository, so a site for every
  branch needs a `gh-pages` branch with a folder per branch and its cleanup; that is out of scope.
- A private repository gets the artifact only, a public one the artifact and the Pages deployment. The choice is made
  when the workflow is generated, so the workflow file carries it and the tool has no notion of visibility.
- Links to other projects are plain text in site mode.
- The install in CI is the tagged git dependency of `TR-D4` and `TR-D8`, not PyPI. A release a day suits it, since each
  project bumps its pin when it wants the new release.
- A generated workflow whose pin is older than the installed tool is reported by a check note, as the stale skill stub is.
- Other engines (GitLab Pages, Azure DevOps, Jenkins) get documented recipes in `docs/`, not generated files.

## Questions to settle when accepted

1. *(done; by TC-I86)* Does this repository get the generated workflow too, so that its own design site is published? The proposal
   is yes, once the generator exists, and it is a separate implementation item.
