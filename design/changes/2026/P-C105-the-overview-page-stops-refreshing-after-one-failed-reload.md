# P-C105 The overview page stops refreshing for good after one reload fails, because the error page has no script

Summary: P-C105 Status: done Scope: OV Desc: `design-overview.html` reloads itself every 15 seconds by a script (`OV-D19`); when a reload lands while the file is missing, the browser shows its 404 page, which has no script, so the page never reloads again even after a build writes the file back.

- *Created:* 2026-12-20
- *Spawned:* `OV-D57`, `OV-I47`
- *Outcome:* every generated overview file is written to a temporary file and renamed over the target, with a retry and an in-place fallback (`OV-D57`, `OV-I47`), so a reader never finds the file missing or half written; the page script is unchanged and a failed reload is left to a manual reload.

Raised by the user on 2026-12-20: the open `design-overview.html` showed a 404 after a refresh, apparently because a
rebuild had removed the file before writing it again, and the page did not come back by itself once the build was done.
This change is the record only: no decision is written and nothing is implemented.

What the code does today:

- The page ends with `RELOAD_JS` (`src/dq_design/output/html.py`): `setTimeout(function(){location.reload();},15000);`,
  for `OV-D19` (the page and the deferred pages refresh every 15 seconds by a script, not a `<meta http-equiv=refresh>`).
- Each `location.reload()` is a fresh request. If the file is missing at that moment, the browser replaces the page with
  its own error page (a 404 from a server, or a "file not found" page for `file://`). That page runs none of our script,
  so there is no next timer: the refresh loop ends there, and only a manual reload brings it back.
- The writer is `write` in `src/dq_design/cli.py`, which opens the path with mode `"w"`. That truncates the file in
  place and writes the text; it does not delete the file first. A search of `src/` found no code that removes
  `design-overview.html` itself (`output/copies.py` removes stale files inside the `design-overview.files/` folder only).
  So how the file was missing is **not established**: it may be a step outside this tool (a `git clean`, a branch switch,
  an editor or a sync tool that replaces files by delete and create, or a `build --site` into a folder that is first
  emptied), or the tool in a path the search did not show. A read of the page during the in-place write can also see a
  short or empty file, which is a different failure from a 404 but has the same cause, a write that is not atomic.

Two separate gaps follow, and either one can be the one the user hit:

1. The page cannot recover by itself from any failed reload (a 404, a connection error while a local server restarts).
2. The tool writes the page in place instead of writing a temporary file and renaming it over the target, so a reader can
   see the file half written, or (on Windows, where a rename over an open file can fail) the swap needs care.

## Questions to settle when accepted

1. *(done; by OV-D57)* What removed the file? This is a research topic: the answer comes from reproducing it (run `build` while the page is
   open, and watch the folder), not from a choice. If the tool itself deletes it, that is a defect to fix first; if
   something outside does, only the recovery of question 2 is left.
2. *(done; by OV-D57)* How does a page recover after a failed reload? Options: (a) the script fetches the page with `fetch` first and calls
   `location.reload()` only when the answer is good, otherwise it keeps the page it has and tries again on the next tick;
   (b) the same with a short retry interval after a failure; (c) nothing, since a manual reload is enough. I recommend (a):
   the page stays in front of the user, with its open rows, and the next tick picks up the file once it is back. This
   does not work from `file://` in some browsers (`fetch` of a `file:` URL is blocked), so for that case the script would
   need a fallback, for example an `<iframe>` or an image probe; whether to support it is part of the question.
3. *(done; by OV-D57)* Should the tool write the HTML page (and the other generated files) to a temporary file in the same folder and
   rename it over the target (`os.replace`), as `state.py` already does for the notify state? I recommend yes for the
   overview files, so a reader never sees a missing or partial file. On Windows `os.replace` can fail with a sharing
   violation when a viewer holds the file open without share-delete, so a retry or a fallback to the in-place write is
   part of the question.
4. *(done; by OV-D57)* Does the same apply to the deferred pages (`design-overview-deferred-*.html`, `OV-D15`) and the copies under
   `design-overview.files/`? They carry the same reload script, so I expect yes.

## To record when accepted

- A research topic for question 1, with the reproduction as its findings.
- A decision (proposed; modifies `OV-D19`) for the recovery of question 2, and one for the atomic write of question 3 if
  the user wants it.
- An implementation item for the script in `html.py`, the atomic write in `cli.py` (and `copies.py` if the copies
  follow), tests, and a `CHANGELOG.md` entry (the generated page changes).
