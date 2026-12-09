# P-C13 STATUS.md is stale as soon as it is committed

Summary: P-C13 Status: done Scope: OV Desc: A STATUS.md that was generated and committed together with the docs it describes still checks clean after the commit.

- *Created:* 2026-12-06
- *Spawned:* `OV-D18`, `OV-I13`
- *Outcome:* `STATUS.md` no longer has the git-derived "Last change" and "Oldest waiting" columns, so generating it
  before a commit is enough. The HTML page and the JSON keep both.

Found right after the commit that started `P-C5`. The Markdown overview carries values taken from git: the "Last
change" column says "uncommitted" for files that are not committed yet, and "Oldest waiting" ages come from git too.
Generated before a commit, the file therefore differs from what the tool generates after it, and `status-stale` fires
on a tree that nobody touched since. A second commit that only regenerates `STATUS.md` clears it, but if that commit
also changes docs, the cycle repeats. Ways out: leave git-derived columns out of the comparison, leave them out of the
Markdown file, or treat files staged for commit as committed on the day of the run. Taken on by the user on
2026-12-06, who chose to leave the columns out of the Markdown file.

## Questions to settle when accepted

None.
