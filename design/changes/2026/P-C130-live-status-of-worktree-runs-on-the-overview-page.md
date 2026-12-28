# P-C130 Live status of worktree runs on the overview page

Summary: P-C130 Status: done Scope: project Desc: A run in a worktree changes nothing on the main branch's overview page until it is merged, so a dashboard open on main shows no progress; let `start-work`, `end-work` and the other commands that record work write a live overlay file that the page loads, so the ids being worked on are highlighted within about 15 seconds.

- *Created:* 2026-12-28
- *Spawned:* `OV-D63`, `TC-D127`, `OV-I53`, `TC-I128`, `OV-D66`, `OV-I57`, `TC-D128`, `TC-I129`
- *Outcome:* `OV-D63` set the overlay of the overview page and `TC-D127` the commands that write it; `TC-I128` implemented `live.py`, the `[live]` settings and `live refresh`, and `OV-I53` the page's script tag, strip, marks and freshness line. After a real run showed a strip that did not say what was in progress, `OV-D66` and `OV-I57` made the strip one line per holder and branch that names the started ids, links every id and uses a pastel green, and `TC-D128` and `TC-I129` made the commands drop reserved entries that exist or are old and idle holder and branch entries. The manual check in a real browser from `file:///` was left to the user.

Raised by the user on 2026-12-28, in a discussion of how to show the state that `next-id`, `start-work` and `end-work`
record in git on the overview page. Nothing has been decided; this file records the idea and the design the discussion
reached, so that it can be accepted, questioned and turned into decisions and items.

## Reopened 2026-12-28: the strip does not say what is in progress

The first outcome: `OV-D63` set the overlay of the overview page and `TC-D127` the commands that write it; `TC-I128`
implemented `live.py`, the `[live]` settings and `live refresh`, and `OV-I53` the page's script tag, strip, marks and
freshness line. The manual check in a real browser was left to the user.

The user watched a real run (`OV-I55` started on main) and saw the subsystem badge `1 in progress`, but nothing in the
live data section said that an item was being worked on. Checked in Chrome on the generated page, the strip read:

```text
live data from 249 s ago
main · Mike Mansell · 2 of 3 items done · run 2 h · last event 4 min ago · reserved OV-D64, OV-D65, OV-I54, OV-I56
```

The causes, in `LIVE_JS` of `output/html.py`:

- The line names the reserved ids but not the started ones, and has no word for "in progress".
- Runs are grouped by worktree name only, so the finished `OV-I53` and `TC-I128` of the earlier run count as "2 of 3 done"
  of the current one, and the target is read from whichever entry came first (a reserved one, so it is blank).
- The (yellow) highlight of a started id is on links inside collapsed detail rows, so it is not seen.

### How the UI changes (`OV-D66`, `OV-I57`)

Before, for the run above:

```text
live data from 249 s ago
main · Mike Mansell · 2 of 3 items done · run 2 h · last event 4 min ago · reserved OV-D64, OV-D65, OV-I54, OV-I56
```

After:

```text
live data from 12 s ago · 1 item in progress                (green left border on the box)
▶ in progress: P-C130 → OV-I57 · 1 of 3 items done · Mike Mansell · main · run 5 min · last event 4 min ago
reserved: <id>, <id>, <id>, <id>, <id>, <id> +14 items            (newest 6; tooltip lists all; only ids newer than 60 min)
```

With a second branch (a worktree) there is a second line, `▶ in progress: <change> → <item> … · Mike Mansell · feature/x · …`.
When nothing is started on a holder and branch, its line reads instead:

```text
no item in progress: P-C130 · 3 of 3 items done · Mike Mansell · main · run 20 min   (faded; removed after 60 min)
```

The id in progress (here `OV-I57`) is pastel green, and it is the only one named: the other items of `P-C130` are in the
Changes section of the page. The worktree folder is in the tooltip only, since the branch is enough to tell lines
apart. A change or goal claimed by hand and its started items are one line: the target first, then `→` and the items.

- **One line per holder and branch**, however many runs it has had (`OV-D66` (1)). Before, each worktree name was a
  line and the entries of earlier runs were counted in the current one.
- **Every id in the strip is a link**, like the ids elsewhere on the page: it goes where the page's other links to that
  id go (the design document's copy, at the id), and a started id is pastel green. The overlay copies the address from
  an existing link of the page, so an id the page has no link for (a number only reserved, not yet in the design) stays
  plain text.
- **Idle lines go away.** A holder and branch with no started entry says `no item in progress` (or `ended`,
  `aborted`), is faded, and once its newest entry is older than `stale_minutes` the page hides it and the commands drop
  its entries from the file (`TC-D128` (3)), so branches clean themselves up. At most one such line per holder and
  branch, never a growing list.
- **Only the started ids are named** on the run line, never the finished or waiting items of the target, and they carry
  the highlight and tooltip.
- **Pastel green for work in progress** (about `#d8f3dc`, border about `#74c69d`) replaces the yellow: the highlight of
  every started id, on the page and in the strip, and the left border of the strip.
- **`▶ in progress`** starts the line of a holder and branch with a started item. A stale line stays grey with `no news
  for N min`.
- **Reserved ids** (no target) are a line of their own, not part of a holder and branch line. Only those newer than
  `stale_minutes` are listed, the newest 6 by name and the rest as `+N items` with every id in a tooltip. And (`TC-D128`, `TC-I129`) the commands drop a reserved entry as soon as its id is defined in the design, and
  also when it is older than `stale_minutes`, since `next-id` reserves 20 or 70 at once and the file must not grow.
- **The freshness line counts**: `· 1 item in progress` or `· nothing in progress`.
- **The strip gets a coloured left border** while something is in progress, so it can be seen from across the room.
- **Not changed**: the subsystem badge (`1 in progress`), the marks on ids and the progress mark on change and goal rows,
  the file, the page without the file or scripts, and the other pages.

Nothing is left to ask the user: the design above is the proposal in `OV-D66`, which the user approves or changes. The
pruning of finished entries that stay in the file (the commands' side, `TC-D127`) is not part of this change.

## Why

The user keeps `design-overview.html` of the main branch open in a browser on a second monitor, as a dashboard. It is
opened from a `file:///` URL.

- When the agent works on the main branch, each finished implementation item rebuilds the page (`build`), the page
  reloads itself every 15 seconds (`OV-D19`), and the item leaves the Changes section. That is status enough.
- Large jobs are passed to a worktree (`TC-D125`). The main branch's page still shows every item as `todo` or `blocked`
  until the branch is merged, so for the whole job the dashboard shows nothing.

What is wanted is a view, on the main page, of what is under way in other worktrees, updated within about 15 seconds.
The real content of the page (statuses, counts, the Changes section) stays as it is until the merge.

## What the browser allows from a `file:///` page

This shapes the design more than anything else.

- `fetch()` or XHR of a sibling JSON file is blocked in Chrome and Edge (the origin is opaque), so the page cannot read a
  data file.
- A classic `<script src="live-status.js">` next to the page does load: scripts are not subject to CORS.
- A request to `http://localhost:<port>` can work with `Access-Control-Allow-Origin: *`, but newer Chrome versions may
  ask for a local-network permission, and it needs a long-running server. Not chosen.
- The page cannot read git. Something outside the page has to write what it should show, into a file.

The page already reloads itself every 15 seconds with `location.reload()` (`RELOAD_JS` and the script of `OV-D19` in
`output/html.py`), keeping the open detail rows in `sessionStorage`. A `<script src="live-status.js">` in the page is
read again on each reload, so no polling of its own is needed. To check in the first implementation item: that the
browsers in use read the script again on `location.reload()` from `file:///`, and that the page copes with a missing file
(the script tag has an `onerror`, and the page then looks exactly as it does today).

## The design the discussion reached

One file, `live-status.js`, written by the `dq-design` commands, next to the main checkout's overview HTML
(`[output] html`). The file is git-ignored and nothing in it goes through git or a branch.

```text
 WORKTREE BRANCH      dq-design           MAIN CHECKOUT (folder on disk)       BROWSER DASHBOARD
 (agent, big job)     commands            design-overview.html + live-status.js (file:/// page on main)
 ────────────────     ────────────────    ─────────────────────────────────    ────────────────────
        │                   │                          │                              │
 1      │── start-work ────>│                          │                              │
        │   (I1, I2, I3)    │── lock, read, add I1-I3, prune, write whole ──>│        │
        │                   │                          │<── 15 s reload ──────────────│
        │                   │                          │      highlight I1, I2, I3 and
        │                   │                          │      show the run in "Active runs"
 2      │── item I1 done ──>│── lock, read, I1 = done, write whole ─────────>│        │
        │   (committed)     │                          │<── 15 s reload ──────────────│
        │                   │                          │      strike through I1
 3      │── end-work ──────>│── lock, read, mark ended, write whole ────────>│        │
        │                   │                          │<── 15 s reload ──────────────│
        │                   │                          │      run shown as ended
 4      │   LATER: the branch is merged into main      │                              │
        │                   │── main build: the real statuses change ───────>│        │
        │                   │── next event: branch is in main, entry pruned ─>│       │
        │                   │                          │<── 15 s reload ──────────────│
        │                   │                          │      highlights gone, real status shows
```

- The command in the worktree writes **straight into the main checkout's folder**, as an ordinary file write. Nothing on
  the main branch fetches it. A worktree is another folder of the same repository, so the command finds main's folder
  from inside the worktree with `git worktree list` (the first entry is the main worktree) and the configured
  `[output] html` path. This is the one piece of path logic to get right: it must work from any worktree, and may need a
  setting if the output folder is configured somewhere unusual.
- Git is used only to read: to find main's folder and, for cleanup, to see whether an entry's branch is already merged
  into main (`git merge-base --is-ancestor`) or its worktree is gone. No ref and no commit is written for this feature.
  The claims (`TC-D84`) and `next-id` (`TC-D112`) still use git as they do.
- **No per-run files and no `.git` records.** An earlier idea kept one record per run (a run id, or one file per item)
  under the git directory and merged them. It was dropped: it only avoided a lock, and one file with a lock is simpler.
  There is no run id in `dq-design` today (a claim is per item id: a holder is the git user name plus the worktree folder
  name, `TC-D84`), and two sessions can share one worktree, so the entries are keyed by **item id**, which the claims
  already keep to one holder at a time.
- **One writer at a time.** Atomic replace (`os.replace`) stops a reader, the browser, from seeing a half-written file,
  but not two writers from losing each other's update (both read, then both write). So each event does:
  1. take `live-status.lock` (create with `O_EXCL`, retry for a few seconds; break a lock older than about 10 seconds,
     which a crashed writer leaves behind);
  2. read `live-status.js` and strip the `window.DQ_LIVE = ...;` wrapper to get the JSON (a missing or unreadable file
     is read as empty);
  3. apply the one change, and prune entries that are merged, whose worktree is gone or that are old enough;
  4. write a temporary file and `os.replace` it over `live-status.js`, with the retry and the fallback to writing in
     place of `OV-D57` (a rename over a file a viewer holds open can fail on Windows);
  5. release the lock.
  Events are seconds or minutes apart, so contention is low. The cost: if `live-status.js` is deleted, its state is lost
  and the runs in flight reappear only at their next event.
- `STATUS.md`, the Markdown and the JSON overview are not touched (`OV-D18`, `OV-D50`: the generated files that are
  tracked hold nothing taken from git). The overlay is part of the HTML page only. Site mode (`OV-D52`) does not write
  it: a published site has no live runs.

### The file

A sketch, not a decision. A versioned format, so a later change can add keys without breaking an old page:

```text
window.DQ_LIVE = {
  "format": 1,
  "updated": "2026-12-28T10:15:03+00:00",
  "entries": {
    "<item id 1>": {"state": "started", "holder": "...", "worktree": "dq-design-live", "branch": "feature/live",
                "target": "P-C130", "since": "...", "updated": "..."},
    "<item id 2>": {"state": "done", ...},
    "<reserved id>": {"state": "reserved", ...}
  }
};
```

`state` is one of `reserved` (a number taken by `next-id`, not yet written into the design), `started`, `done` (finished
in the worktree, not merged) or `ended` / `aborted` (the run is over, with the outcome). `target` is the change or goal
the run works on, so a run is shown as one group.

## What the dashboard can show

The overlay changes how things look and adds a strip; it never changes a status word or a count, since the real state is
whatever main says until the merge.

1. **An "Active runs" strip** at the top of the page, one line per worktree group: the worktree folder, the branch, the
   holder, the target (change or goal), the items done out of the items started (for example `3 of 7`), the time since
   the run started and since its last event, and the outcome of a run that has ended. A run whose last event is older than
   a threshold is drawn grey and marked "no news for N min" (stale: the process may have died).
2. **Each item id on the page** that has an entry gets a state, wherever the id appears (the tables, the detail rows of
   `OV-D36`, the Changes section, the blocker rankings, the HTML copies of the docs are not covered, see the questions):
   - `started`: a strong highlight (a solid background, optionally a slow pulse), with a tooltip "in progress in
     worktree W on branch B since T by H".
   - `done` in the worktree: strike-through or a green outline, with the tooltip "done on branch B, not merged yet".
   - `ended` or `aborted`: muted, with the outcome in the tooltip, until the entry is pruned.
3. **A change or goal row** whose items are being worked on in a worktree shows a small progress mark (`▶ 3/7 in
   worktree W`) beside it, since the change is what the dashboard is read by.
4. **A per-subsystem badge** (`▶ 2`) beside the subsystem's row when items of that subsystem are in progress elsewhere,
   so a run is visible without finding the item.
5. **Reserved ids** (`next-id`): a number reserved but not yet in the design is on no row of the page, so it is listed in
   the strip ("reserved: <ids>, by H in worktree W"), which also shows that another session is numbering a
   change.
6. **A freshness line** ("live data from 10 s ago", "live data stale", or nothing when the file is absent) so a dashboard
   that has stopped updating is noticed.
7. **The merge retires everything.** When the branch is merged into main, the main build changes the real statuses, and
   the next event (or `dq-design live refresh`) prunes the merged entries, so the highlights go as the real state
   arrives.

Everything is drawn by a script in the page and degrades without it: without scripts, or with no `live-status.js`, the
page is what it is today (`OV-D19`, `OV-D20`).

## Events that could write the file

- `start-work` (`TC-D97`): the ids of the run, the target, the worktree, the branch, the start time.
- A finished item: with `[work] commit_per_implementation_item` each item is committed as it finishes, which makes
  per-item progress natural.
- `end-work` and `end-work --abort`: the outcome.
- `next-id` (`TC-D112`): the reserved ids.
- `claim` and `release` run by hand (`TC-D84`): a claim on an item.
- A refresh command (`dq-design live refresh`, a name only) that re-reads git and prunes, for changes made outside the
  commands (a worktree removed by hand, a branch deleted), and optionally a watch loop.

## What changes in the design

- A new decision in the overview subsystem (`OV-`) for the overlay: the script tag, the file's name, place and format,
  what the page shows and that it degrades; and one in the command line subsystem (`TC-`) for which commands write it,
  the lock and the pruning. They would modify or build on `OV-D19` (the page's reload), `OV-D57` (files written whole, the
  rename retry), `OV-D52` (site mode writes none), and read `OV-D18`/`OV-D50` (nothing from git in the generated
  files) and `TC-D97`, `TC-D99`, `TC-D125`, `TC-D84` and `TC-D112` for the events and the holder.
- `config.py` gains any new setting (an on/off switch, a threshold) and a new finding kind if one is added; `build` must
  not remove `live-status.js` as a stray file, and the file needs a `.gitignore` entry.
- The tests, the served guide text and `docs/` describe it, and `CHANGELOG.md` (a new file and a new page behaviour).

## To read before accepting

- `workrun.py`: how `end-work` knows which items a session started, since entries are keyed by item id and `end-work`
  has to mark the right ones. Not read yet.
- Whether the commands run in a worktree can reach main's `[output] html` path from the worktree's own configuration.
- That the 15 second reload re-reads a `file:///` script in the browsers the user has (Chrome or Edge, and the IDE
  browser).

## Questions to settle when accepted

1. *(done; by TC-D127)* The user decided, 2026-12-28, on all the events. Which events write the file: only `start-work` and `end-work`, or also each finished item, `next-id` reservations and
   `claim` / `release` run by hand?
2. *(done; by TC-D127)* The user decided, 2026-12-28, on age only, with no heartbeat. How is a crashed run shown: by age only (grey after a threshold, which one), or does the child of a worktree run
   write a heartbeat while it works (it would need a long-lived process that can touch the file)?
3. *(done; by TC-D127)* The user decided, 2026-12-28, on the git reads on each event and a `dq-design live refresh` command, with no watch loop for now. Is cleanup the git reads on each event (branch merged into main, worktree gone), age only, or both, and is there a
   `dq-design live refresh` command, and a watch loop?
4. *(done; by TC-D127)* The user decided, 2026-12-28, on a `[live]` switch and a staleness threshold, with no setting for the place. Is a new setting needed for the place of the file (main's output folder is found from `git worktree list`), and an
   on/off switch (`[live] enabled`)? Is the overlay off when `[status] git_age = false` (`OV-D50`) or `[claims] enabled =
   false` (`TC-D84` (10))?
5. *(done; by OV-D63)* The user decided, 2026-12-28, on the overview page only. Which pages get the overlay: only `design-overview.html`, or also the deferred pages (`OV-D15`) and the HTML copies of
   the docs (`OV-D11`)? (Site mode writes none, `OV-D52`.)
6. *(done; by TC-D127)* The user decided, 2026-12-28, that it is enough. Two sessions in one worktree are told apart only by the item they work on, so a session-level fact (when this session
   started) is not kept. Is that enough?
7. *(done; by OV-D63)* The user decided, 2026-12-28, to rely on the overview page's folder being ignored (`target/` by default), with no `.gitignore` edit and no check. How is the file kept out of git: does the tool add a `.gitignore` entry (to which file), or is it documented for the
   user?
8. *(done; by OV-D63)* The user decided, 2026-12-28, on all seven displays in this change. Which of the displays in "What the dashboard can show" are wanted at first (the strip and the item highlights
   look essential; the change progress mark, the subsystem badge and the reserved-ids list may follow), and are the
   colours and the strike-through as described?
