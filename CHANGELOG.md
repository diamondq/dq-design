# Changelog

Every release lists here any finding kind that was added, removed or renamed, and any message whose subjects (the ids,
test names and paths it names) changed, because those can change what a project's `design-baseline.txt` must hold. A
reworded message that keeps its kind and subjects needs no baseline change, as of baseline format 2. A new check is a
minor version, and its entry says when it is on by default; while the version is `0.x`, the minor version is the third
number (`TR-D18`).

One entry per piece of work, not per implementation item. Work done under a change gets one entry when the change is
completed, naming the change. A new standalone decision that belongs to no change gets one entry naming the decision. An
entry may refer to the implementation items for details. If a release goes out before a change is completed, its entry
covers what that release holds.

## 0.3.18 (2027-01-02)

- **A consolidation is three calls, may take in replaced decisions and may be a group** (`P-C138`, `MI-D66`, `MI-D67`,
  `MI-D68`, `CX-D65`, `TC-D152` to `TC-D157`). **Command:** the bare `consolidate <id>` is gone (it prints the usage and
  exits 2); `consolidate --plan <id>...` prints the set of decisions that go together and writes nothing,
  `--check-map <new id>...` checks the clause map of a `proposed` or `approved` decision and edits nothing (exit 0 when
  complete), and `--finalize <new id>...` repoints the citations and lists the outstanding work (exit 0, 1 or 2 as the
  bare form did). **Clause map:** section `## Clause map` of `rationale/<new id>.md`, one row for each old point
  (`- <old id> (<n>) -> <new id> (<m>)` or `-> dropped: <reason>`); `--finalize` repoints a citation that carries a
  point by the map, and lists the implementation items, Coverage rows and tests that rest on a dropped point.
  **Tag:** a new clause `part of <head>` on a decision in any status, kept when the decision is retagged (`MI-D67`).
  **Finding kind added:** `part-of-mismatch` (a part whose head is missing, in another status, or does not supersede,
  and a head that is `proposed` or `approved` without `supersedes`). **Status:** an implementation item may be
  `superseded`, with a new field `Superseded By` in its Summary line; every place that reads `dropped` of an
  implementation item reads `superseded` the same. **Finding kind added:** `item-superseded-by` (a `superseded`
  implementation item whose `Superseded By` is missing, names no implementation item of the project or names the item
  itself, and a `Superseded By` on an implementation item that is not superseded). **Overview:** a new column
  `superseded` counts them apart from the `dropped` ones. **Approval guard:** it accepts a `replaced; by <new>` stub that becomes
  `superseded; by <new>` with its archive entry unchanged. **Guide:** `consolidating.md`, the stub `SKILL.md` and its
  copies, `guide.md`, `decisions.md` and `conventions.md` (and `docs/conventions.md`) name the three calls in order;
  only the user starts a consolidation (`TC-D157`). **Finalize and the points of an old decision** (`P-C147`,
  `TC-D158`): `--finalize` does not rewrite the `modifies` and `modified by ... on (points)` entries of the decisions of
  the set, and refuses a `supersedes` clause that lacks a decision linked by `modifies` or `modified by` to one it names
  (exit 2, naming the missing decision; the set is never narrowed, only added to); a bare `Covers:` entry and the
  Coverage row of an old decision with a dropped point are not rewritten and stay listed; a bare citation of a decision
  whose map row is `dropped` is not rewritten and is listed as a block with the reason; ids of two groups are refused.

- **A replaced decision is archived, and only the user consolidates** (`P-C144`, `MI-D64`, `MI-D65`, `CX-D61`,
  `CX-D62`, `TC-D148`, `TC-D150`). **Tag:** a decision can carry `replaces <decision ids>` and the old one is tagged
  `*(replaced; by XX-Dn)*`; `replaced` is a status word of a decision only, and a replaced decision is not live in
  Coverage, the rollups, `ready`, `list`, `show` and `archive`. `archive` moves its body like a superseded one.
  **Finding kinds added:** `replaces-mismatch`, `covers-replaced` and `replaced-unapproved` (a decision `replaced; by`
  a successor that is not approved). **Messages changed:** `archive-orphan` now reads "not superseded or replaced".
  **Reported as for a superseded decision:** `settled-superseded` (a question `done; by` a replaced decision) and
  `change-question-ref` (a change that names one). **Silent for a replaced id:** the three superseded-citation kinds
  (a tag, a `Covers:` or `Builds On:` of a finished implementation item, a comment or a test), and the approval guard
  accepts the edit to `replaced; by`. **Migration:** the step `archive-superseded` finds and fixes both words.
  **Guide:** an AI replaces and archives; `supersedes` and `consolidate` are started only by the user. **Manual:** the
  archive sections of `conventions.md` and `model-files.md` name `replaced` wherever they name `superseded`
  (`TC-D151`).

- **The project records its release, and `init` migrates it** (`P-C143`, `TC-D141` to `TC-D147`, `CX-D60`). **State
  file:** `.dq-design-state.toml` at the project root holds the release the project was last migrated to (`version`, and
  `target` and `done` while a migration is in progress); it is committed and only `init` writes it, and a project with
  none is treated as being at 0.3.9. **The gate:** every command except `init`, `skill`, `notify`, `agent-hook`,
  `--version` and `--help` compares that version with the running release before it reads any setting, and refuses a
  project that is not at the running release with "run `dq-design init`" and exit code 3 (a code of its own; 1 is a
  finding and 2 an error), or a project at a newer release with the minimum tool version. **Every project runs
  `dq-design init` once** after taking this release (`TR-D5`), and again after each later release that adds a
  Migration Step. **`init` migrates:** on a project with a design tree it runs the Migration Steps of the releases after
  the project's version, fixes what it can, prints the rest as instructions for the AI, and exits 0 when every step is
  clean (1 otherwise); `init --done <step-id>` records a step that has no check. **The steps** (the release is the one in
  which the change arrived): `state-file`, `skill-stubs` and `ci-workflow` (every release: the
  pin of the generated workflow goes stale with each one), `removed-settings` (0.3.10), `agent-hooks` (0.3.11), `archive-superseded` (0.3.12), `tag-spellings` (0.3.17) and
  `renamed-finding-kinds` (0.3.18). **Removed:** the command `migrate tags`; its rewrite is the step `tag-spellings`,
  which keeps the points and the `on` form, refuses to write over uncommitted changes to the files it would touch, and
  prints the lines it cannot rewrite with file, line and reason (the step stays pending until they are fixed), and the
  approval guard accepts that rewrite with no bypass variable and a message that names `dq-design init`. The note that a
  skill stub is out of date is gone: the gate refuses the run and the step `skill-stubs` refreshes the stubs. The
  version of the tool is the one constant `__version__`, and `DQ_DESIGN_VERSION` makes it act as another release.
  **The pin notice is gone** (`TC-D149`): `check` no longer prints `notice[workflow-pin-old]` or reads
  `.github/workflows/`, because the step `ci-workflow` refreshes the pin at every migration. **Findings:** no finding
  kind added, removed or renamed (`workflow-pin-old` was a notice, never a finding); the messages of the approval guard and of the checks that
  reject an old spelling name `dq-design init` in place of `dq-design migrate tags`, and their subjects do not change.

- **A reference to a decision may name its points** (`P-C139`, `MI-D60`, `MI-D61`, `MI-D62`, `CX-D58`, `CX-D59`,
  `TC-D139`, `TC-D140`). **Forms:** `modifies XX-Dn (2, 3)`, `see XX-Dn (2)`, `modified by XX-Dn on (2, 3)` (the points
  are those of the decision that carries the tag), and `XX-Dn (2, 3)` in `Covers:` and `Builds On:`; single numbers
  separated by `, ` or ` and `, no ranges, and a bare id is the whole decision as before. A tag now ends at the first
  `)*` outside a point group. A project that writes none of these sees no change. **Finding kind added:**
  `decision-point-unknown` (on by default, an ordinary kind that a baseline holds; its subjects are the decision that
  names the point and the decision it names), for a reference with a point that the decision does not have or a decision
  with no numbered list. **Read as points:** a parenthetical of numbers only after an id in `Covers:` (`CX-D20 (2)`) is
  now read as its points, where it was a free note; a project that wrote such a note gets `decision-point-unknown` if the
  numbers are not points of the decision, and any other parenthetical is still a note that is read and ignored (no guide
  or message tells an author to write one any more). **`modified by` and the guard:** the approval guard accepts the
  tag-only edit that adds `modified by <id> on (points)` when the points are those of the `modifies` entry on the other
  side, and `modifies-mismatch` now compares points. **`consolidate` and `migrate tags`:** `consolidate` holds back an
  entry that carries points (in `modifies`, `modified by`, `see`, `Covers:` or `Builds On:`) as it holds a citation with
  a clause number, reports it as a block, and `cites-superseded` keeps reporting it; `migrate tags` keeps points and the
  `on` form. **Changes that come from `CX-D59` (it supersedes `CX-D45`):** a repeated id in `Covers:` or `Builds On:` is
  now `implementation-malformed`, one finding per field, with the implementation item, the repeated decision and the
  line of the field as subjects; `coverage-repeated` no longer reports a `Covers:` field and reports only a decision
  that heads more than one row of a Coverage table (the kind stays, its subjects for a `Covers:` field are gone); and
  `consolidate` now merges such a repeat itself (the points joined, a bare entry absorbing the others) and prints each
  merge, so it no longer lists the field for you to merge by hand. A project that has such a field (healthly,
  `design/trust/signing/implementation.md` line 304, repeats one id) names the decision once, or baselines the
  `implementation-malformed` finding. **Message changed:** a tag that names a clause twice is still `tag-malformed`
  (`MI-D38` (3)), and its message now shows the merged clause for a clause that takes a list (joining the points of an id
  named in both) and says to remove one for a clause that takes one value (`MI-D62` (4)); the subjects do not change.
  The reference, manual and guide texts (`conventions.md`, `model-files.md`, `consolidating.md` and the guide) show the
  forms with points and say that what part of a decision an implementation item takes goes in its `Done when` bullets.
  The Coverage table takes no points and `coverage-mismatch` compares ids only.
- **Finding kinds name the record they are about** (`P-C140`, `TC-D137`). **Finding kinds renamed:** `item-malformed` to
  `implementation-malformed`, `item-summary` to `implementation-summary`, `item-deviations` to
  `implementation-deviations`, `item-evidence` to `implementation-evidence`, `item-manual` to `implementation-manual`,
  `coverage-unknown-item` to `coverage-unknown-implementation` and `item-line-malformed` to `design-record-malformed`.
  `depends-on-items-renamed` keeps its name. A project whose `design-baseline.txt` or `[checks]` settings name an old kind
  need not rename it (`TC-D138`): an old name in `design-baseline.txt` or in `[checks] disable_kinds` is read as the new
  kind (`RENAMED_KINDS` in `config.py`), `baseline update` writes the new names, `--show-config` prints the new name, and
  findings are reported under the new name only. The aliases stay until a later decision removes them. The bundled guide, references and manual now say "implementation
  item" where a sentence means that kind, "design record item" where it means a decision, question or research topic,
  and keep "item" for every kind (`MI-D58`). The help texts and the messages of the tool follow the same rule, so `start-work` prints `<n> of <m> implementation items done.` and the live strip of the overview says `N of M implementation items done`.
  **The kind of an implementation item is `implementation`** (`TC-D136`): `--kind decision|question|research|implementation|change|goal`
  in `list`, `search` and `ready` (the old value `--kind item` is still accepted and means `implementation`; help and docs show only the new
  one), and `"kind": "implementation"` in the `--json` output of `list`, `search`, `show` and `ready` (it was `"item"`), so a script that
  reads the kind must accept the new value. The kind in the plain output follows (a blocker reads `[implementation: todo]`, the counts of
  `list` say `implementation items`). `live-status.js` holds no kind and is unchanged; a run or claim recorded by an earlier release with the
  old kind is still read.
- **Consolidate leaves no stale citation unreviewed** (`P-C136`, `TC-D130` to `TC-D134`, `CX-D56`). `consolidate`
  holds back a citation that carries a clause number and prints one block per held citation, so `cites-superseded` and
  `source-superseded-ref` keep reporting it until a person corrects it; it searches the other text files that git lists
  for an old id and lists them (`[consolidate] ignore` leaves paths out), and computes its report from the repository,
  so a second run prints the same lists. The report is a batch of 5 items (`--limit N`, `--all`, `[consolidate] batch`)
  and the exit code is 0 when nothing is outstanding, 1 while items remain and 2 on an error. The approval guard
  accepts the correction of a held citation. A new reference, `consolidating.md`, holds the whole procedure for the AI;
  `dq-design skill --consolidate` prints it, and the guide, `decisions.md` and the first and last lines of the output of
  `consolidate` point to it. No finding kind changed.
- **Consolidate leaves history files alone** (`P-C137`, `TC-D135`). `consolidate` neither edits nor lists the files of the
  new setting `[consolidate] history_files`, whose default is the root `CHANGELOG.md`, so a project with a changelog that
  names an old id can reach exit code 0 without an `ignore` entry. A list a project sets replaces the default; `ignore`
  is unchanged. No finding kind changed.

## 0.3.17 (2026-12-30)

- **The overview lists blocked changes** (`P-C135`, `OV-D71`, `OV-I60`). The list of changes below the table, in
  `design-overview.html` and `STATUS.md`, is headed "Changes: open, accepted and blocked" (it was "Changes: open and
  accepted") and holds the blocked changes too: the status column reads `blocked` and the description starts
  `Blocked on <id>, <id> and <id>.`. Deferred changes stay out; the JSON and the changes index are unchanged. A project
  that commits `STATUS.md` sees it change on the next `build`.

- **A deferred record may name what it waits for** (`P-C134`, `MI-D56`, `MI-D57`, `CX-D54`, `OV-D68`, `OV-D70`). The
  word `deferred` takes the optional clause `until <ids>` on a decision, a question, a research topic and a change
  (`*(deferred; until XX-Qn)*`, `Status: deferred; until P-C12`); the bare `deferred` stays valid. The record is still
  deferred, not blocked, and is counted as deferred. It is revisitable once every record it names is no longer
  `deferred`; `ready` lists those under `revisit`, `--json` carries `until` and `revisitable`, and the overview marks
  them. Three new always-on finding kinds: `deferred-until-unknown` (a named id that does not exist),
  `deferred-until-self` and `deferred-until-cycle` (once for the whole cycle). They can be baselined. `deferred; until`
  is no longer an old spelling, and the message for the old `deferred until` (no semicolon) now names both fixes,
  `deferred; until <ids>` and `blocked; by <ids>`; `migrate tags` still rewrites `deferred until` to `blocked; by` and
  leaves `deferred; until` alone. A change no longer counts a spawned record that is `deferred`: `change-unfinished`
  leaves it out (and reports it again once it is taken up after its change is `done`), and `ready --target` leaves it out
  of `done/total`, the lists and the next ready id. The waiting action `decide` (a deferred record whose `deferred until`
  target was finished) is removed in favour of `revisit`, so a project that reads `waiting_by_action` in the JSON sees
  `revisit` where it saw `decide`. `change-question-ref` no longer reports, in a `done` change, a question tag that names
  a question or a decision that is `deferred` (`CX-D55`, `CX-I45`); a `todo`, `blocked`, `dropped` or `superseded`
  question and a `proposed` or `blocked` decision are still reported. The guide and the references describe the clause.

- **Annotations may span lines** (`P-C133`, `CS-D11`, `CS-I9`). The Java adapter reads the annotations of a method, and
  the Rust adapter the attributes of a `fn`, as one text (lines above up to a blank line, a comment in Java, or the end
  of the previous statement or member), with string contents blanked. A test under an annotation that spans lines is
  found, a bare `@Disabled` or `#[ignore]` anywhere in the block is `test-ignored`, and a string holding `@Test` is not
  an annotation. A project may see a test it had missed, or a `test-ignored` finding that was hidden. No finding kind
  changes.

- **A child worktree notifies when its turn ends** (`P-C132`, `TC-D129`, `TC-I130`). `worktree-setup --child` no longer
  mutes end-of-turn hook notifications in the worktree, so a finished child sends its end-of-turn notification like any
  other session. The flag is still accepted and does nothing; the served worktree texts and the manual say plain
  `worktree-setup`. A `mute-end-*` marker written by an earlier release is deleted by the end-of-turn check and not
  honoured. The one-turn `notify --skip-end` and the question and permission-prompt hooks are unchanged. No finding
  kind changes.

## 0.3.16 (2026-12-28)

- **The live strip counts the items of the target** (`P-C131`, `OV-D67`, `OV-I58`). `N of M items done` of the strip
  and `N of M in a worktree` of the progress mark of the overview page count the non-dropped items that the change
  spawned (for a goal, those of all its changes), not the live entries, which exist only for items reserved or started;
  N is raised by an item whose live entry says `done` and that the page does not yet show as done. The page carries the
  ids of those items and the done ones for each change and goal that has items; a page without that data counts the
  live entries as before. No finding kind changes.

## 0.3.15 (2026-12-28)

- **The live strip names what is in progress** (`P-C130`, `OV-D66`, `OV-I57`). The strip of the overview page has one
  line per holder and branch instead of one per worktree, `▶ in progress: <target> → <started ids> · N of M items done ·
  <holder> · <branch> · run <age> · last event <age> ago`, naming only the started items; a holder and branch with
  nothing started says `no item in progress` (or `ended`, `aborted`), is faded, and goes after `[live] stale_minutes`.
  The reserved ids are their own line (the newest 6 and `+N items`, whose tooltip lists all, only those newer than
  `stale_minutes`), every id in the strip links where the page's other links to it go, the freshness line adds the
  number of items in progress, and a pastel green (with a border on the strip) replaces the yellow of a started id. A
  page without the file or scripts is unchanged. Each write of the live file and `live refresh` also drop a `reserved`
  entry whose id the design of its worktree or of the main worktree now defines (read from disk, one parse of each
  design per write) or that is older than `stale_minutes`, and all the entries of a holder and branch with no started
  entry and none newer than `stale_minutes` (`TC-D128`, `TC-I129`); a started entry is never dropped that way. No
  finding kind changes.
- **The overview refresh swaps a hidden frame** (`OV-D65`, `OV-I55`, `OV-I56`). Where scripts run, the HTML overview
  page no longer calls `location.reload()`: every 15 seconds it adds a hidden `<iframe>` of its own file with `#frame`
  and the open row ids in the URL, and when that frame has loaded and revealed itself it sizes it to the height the
  frame reports by `postMessage`, shows it and removes the old frame in one step, so a `file:///` page shows no blank
  frame between two pages and the scroll stays in the page's own window. The shell keeps the open ids in
  `sessionStorage` as before; a frame not swapped in after 10 seconds is dropped. A viewer that runs no scripts is
  unchanged, and so are the deferred pages, which still reload. No finding kind changes.
- **The overview reload shows no flicker** (`OV-D64`, `OV-I54`). The HTML overview page hides its body from a script in
  the head until its other scripts (the live overlay, the reopened detail rows, the narrow column headers) have run,
  and a last script, or a timer of one second, shows it, so the 15-second reload paints the finished page and not a plain
  one that then changes. A viewer that runs no scripts is unchanged, and so are the deferred pages. No finding kind
  changes.
- **Live status of worktree runs** (`P-C130`, `OV-D63`, `TC-D127`, `TC-I128`). `start-work`, each finished item,
  `end-work` (and `--abort`), `next-id`, and `claim` and `release` run by hand now write `live-status.js`
  (`window.DQ_LIVE = {...}`, an entry per item id with its state, holder, worktree, branch and target) beside the HTML
  overview in the main worktree, from any worktree, under `live-status.lock`; each write prunes the entries whose
  worktree is gone or whose branch is merged, and the new `dq-design live refresh` does the prune alone. New `[live]`
  settings: `enabled` (default true) and `stale_minutes` (default 60). A failed write prints one note and never changes the
  exit status. The HTML overview page (not the deferred pages, the copies or `build --site`) loads the file with
  `<script src="live-status.js" onerror="">` and draws it as an overlay (`OV-I53`, `OV-D63`): a strip of the runs per
  worktree, highlighted, struck-through or muted item ids with a tooltip, a progress mark on a change or goal row, a count
  badge on a subsystem row, a freshness line, and grey "no news for N min" for an entry older than `stale_minutes`. It
  changes no status word and no count, the 15-second reload reads the file again, and with `[live] enabled` false, no file
  or no scripts the page is as it was. No finding kind changes.
- **`next-id` reserves several numbers in one call** (`P-C129`, `TC-D126`, `TC-I127`). `next-id` takes one or more
  `SERIES` or `SERIES:COUNT` arguments (`next-id TC-D:3 TC-I:2 P-C`), builds the tree once, reads each series once,
  reserves up to 100 numbers per call and prints one id per line. A bad count, a repeated series or a total above 100
  exits 2 and reserves nothing; a failure after the first reservation prints the ids already reserved and exits 1. The
  guides tell an agent to take all the numbers of a change in one call. `next-id <series>` behaves as before. No finding
  kind changes.
- **The Spawned column says done** (`OV-D62`, `OV-I52`). In the table of open and accepted changes, the HTML overview
  and `STATUS.md` now read `3 done, TC-D85, TC-I73` where they read `3 not-pending, ...`. The meaning is unchanged. No
  finding kind changes.

## 0.3.14 (2026-12-27)

- **One worktree per run, driven by the child** (`P-C128`, `TC-D125`, `TC-I126`). `skill --implement --worktrees` now
  serves a run in one worktree and branch for the whole set of ids, named for the first id (the parent asks when it
  exists). The child, an agent of the same kind as the parent, runs `worktree-setup`, then `skill --implement`, and runs
  `start-work`, `end-work` and the claims itself; the parent settles and commits the design, starts the child with the
  answer about committing (`--commit yes` or `no` on its first `start-work`), relays its questions, merges only into a
  clean tree, checks (`build --strict` and the full build with tests), and deletes the worktree by its exact selector
  and the branch with `git branch -d`. `--commit no` is valid: no commit between items, one when the work is complete,
  the work staged at a gap. Without Orca the parent runs `git worktree add` and the user starts the session by hand.
  The item-by-item cycle and the rule that a worktree run needs permission to commit are gone, and `start-work` no
  longer words a hand-off or a task for a child; `conventions.md` describes the new run. No finding kind changes.

## 0.3.13 (2026-12-26)

- **A new record puts its text on the line after its title** (`P-C127`, `MI-D55`, `OV-D61`, `TC-D122`). The guide,
  `decisions.md`, `conventions.md`, `model-files.md`, the stub, the `init` template and the examples write and show a new
  decision, question or research topic as `- **XX-D5** *(proposed)* **Title.**` with the text from the next line,
  indented two spaces. A record whose text follows its title on the same line still checks clean, and an existing record
  is not reformatted. `show` prints a titled record with its title alone on the first line and the rest on the next line,
  and the HTML copy of a design file starts the text on a new line after the bold title, whichever form the source uses;
  the anchor stays on the list item, `show --brief` and `show --json` are as before, and `STATUS.md`, the overview page
  and the Markdown files are unchanged. No finding kind or subject changes.
- **Finishing a record reports what waits on it** (`P-C125`, `TC-D123`, `TC-I124`). The guide (step 6 of the workflow
  and "End of the run" of both implement guides) says to remove a finished id from every record of any kind whose
  `Blocked By` or `blocked; by` names it, and what each kind returns to when nothing is left (an item `todo`, a
  decision `proposed`, a question or research topic `todo`, a change always `open`). `start-work` appends the waiting
  ids to its last prompt ("then unblock P-C104, which waits on P-C103"), and `end-work` lists the records still blocked
  by the finished target; neither edits anything. The message of `blocked-by-finished` now names the fix (same kind and
  subjects, so no baseline change), and that finding is printed first, both its `check[...]` lines and its line of the
  summary.
- **The implementer task says how to run the suite** (`P-C126`, `TC-D124`, `TC-I125`). The task that `start-work` prints
  says to run the test suite in the foreground with a long timeout, to write its output to a file and to start no
  background command and no monitor; a run that cannot finish in the longest foreground time may go to the background,
  and the subagent waits for it and stops all of it before it returns. `skill --implement` and `--worktrees` say the
  same and tell the parent to take no action on a repeated report of a finished item. No finding kind changes.

- **Titles of decisions, questions and research topics** (`P-C124`, `MI-D54`, `MI-I31`). The model reads a bold
  lead-in title (`**Title.**`, a full stop inside the bold, then a space or the end of the line) apart from the text of a
  decision, question or research topic. `show --json` carries it as `title` (`null` without one), and so does each
  blocker of the overview JSON (an added key, `OV-D60`). `archive` leaves a stub that keeps the title
  (`**Title.** Archived: see archive.md.`). Two finding kinds are added (`CX-D52`, `CX-D53`, `CX-I41`):
  `title-missing` (a decision, question or research topic that does not start with a title) and `title-too-long` (a
  title over 80 characters), in the new group `[checks] titles`, **on by default**. A project whose records are not
  titled yet fails its first check after the upgrade, so it sets `titles = false` under `[checks]` until the records
  are titled (healthly does this when it bumps its pin); the baseline holds none of them. `decision-too-long` now
  counts the text after the title, so titling a decision never makes it too long. `list` prints the title in place of
  the cut first sentence (an untitled record still prints the first sentence, whatever the `titles` group says),
  `show` prints it in the header and as `--brief`, and `ready` uses it as the summary of a decision, question or
  research topic (`TC-D121`, `TC-I121`); the `summary` key of `list --json` carries the title. The guide, the stub and
  the references say how to write a title.

- **`dq-design search`** (`P-C123`, `TC-D120`, `TC-I119`). A new read-only command, `search <term>...`, that prints the
  live records whose text matches (case-insensitive substrings, `--word` for whole words, an id such as `TC-D10` as a
  whole token, any of several terms), ranked by the terms matched, with the id, the status word, the file and line
  range and the matching line cut at 100 characters; `search <id>` prints the defining record first, then the records
  that cite it. It filters by `--kind`, `--subsystem` and `--status`, `--history` adds the superseded and dropped
  records, `--findings` adds the research findings files, `--limit N` sets the number of hits (default 20) and `--json`
  prints a flat list; the rationale file of a decision is searched with it. `measure` counts its output. No finding
  kind is added or renamed. The guide, the stub and its three installed copies, `decisions.md` and `conventions.md` (with `docs/conventions.md`)
  now send an agent to `search` (and `show` and `list`) in place of `grep`, `ls` or `cat` over the design (`TC-I120`):
  the guide's "Implementing the design" step 1 names it, and step 6 runs `search <id>` for the items whose
  `Blocked By` names a finished one. `tools/session_greps.py` counts the hand-written searches over `design/` in a
  folder of session logs, by kind.

- **`dq-design list`** (`P-C122`, `TC-D119`, `TC-I118`). A new read-only command that prints one line per decision,
  question, research topic, implementation item, change or goal (id, status, first sentence cut at 100 characters),
  sorted by id, filtered by `--kind`, `--subsystem` and `--status`; `--history` adds the superseded and dropped records,
  `list` alone prints counts and `--all` every record, and `--json` prints a flat list. The guide and the stub say to
  run it before writing a decision, and `measure` counts its output. No finding kind is added or renamed.

- **Rationale files and short decisions** (`P-C117`, `MI-D52`, `MI-D53`, `CX-D48` to `CX-D51`, `TC-D117`, `TC-D118`,
  `MI-I30`, `CX-I40`, `TC-I117`). A decision whose tag says `rationale` has a file `rationale/<id>.md` beside its
  `design.md`. New finding kinds, on by default: `rationale-orphan` and `rationale-missing` (group `[checks]
  rationale`), `decision-too-long` (a decision over the new setting `[checks] decision_max_chars`, default 1400
  characters) and `decision-multiple-lists` (a decision with more than one numbered list). `show` prints a
  `Rationale: <path>` line after such a decision and, with the new flag `--rationale`, the file; `show --json` gains a
  `rationale` key (and `rationale_text` with the flag). The guide, the stub and the references say how to keep a
  decision short. After upgrading, run `baseline update --allow-new` once: the decisions that are already too long, or
  hold two lists, are new findings that a project's `design-baseline.txt` does not list yet, and no file is renamed.

- **A goal is a defined id** (`CX-D47`, `CX-I39`). A goal cited as `<project>-<id>` (such as `healthly-P-G1`) is no
  longer reported as `project-id-unresolved` when that project's checkout defines it, whatever the goal's status. A
  goal id is now linked, with no `#<id>` anchor as for a change, in the HTML copies, the overview pages and the links
  into a checkout, and the goal files have HTML copies. No finding kind is added or renamed; a baseline line that
  listed such a `project-id-unresolved` finding becomes a fixed one.

- **`id-gap` is silent while `next-id` is enabled** (`P-C121`, `CX-D46`, `CX-I38`). With `[ids] enabled = true` (the
  default) the existing finding kind `id-gap` reports nothing, because a reservation is never released (`TC-D112` (4))
  and a gap in a series is normal; a hand-numbered record is still reported as `id-unreserved`. With `[ids] enabled =
  false` it reports gaps as before. The kind, its group (`layout`) and its subjects are unchanged, so no baseline line
  needs editing, but a line that listed an `id-gap` finding becomes a fixed one.

## 0.3.12 (2026-12-24)

- **`check` and `build` report an id that `next-id` did not reserve** (`TC-Q5`, `TC-D116`, `TC-I115`, `TC-I116`). New
  finding kind `id-unreserved`: an id that the design tree defines and the merge base with the default branch does not,
  with no reservation ref of `next-id`. It is on by default while `[ids] enabled` is `true` (`disable_kinds` turns it off
  alone), makes one `git ls-remote` only when a branch added an id, and is an ordinary finding for
  `design-baseline.txt`. When the reservations or the merge base cannot be read (no network, a shallow clone) the run
  passes and prints the new notice `ids-unchecked`. The error of `next-id` when the remote cannot be reached now says to
  wait or ask the user and never to number by looking at the tree, and the guides say the same. A project that adds ids
  by hand in its own tests or tooling sets `[ids] enabled = false` or lists `id-unreserved` in `disable_kinds`.

- **A new record takes its number from `next-id`** (`P-C119`, `TC-D112`, `TC-I109`, `TC-I110`, `TC-I111`). New command
  `dq-design next-id <series>` (a series such as `TC-D`, `TC-I`, `P-C` or `P-G`) prints the next free number of the
  series as an id and reserves it through the git ref `refs/<namespace>/<id>` (pushed without force, with up to 20
  retries when a number is taken), so two worktrees or two machines never give one number to two records; a reservation
  is never released, and a gap in a series is accepted. New `[ids]` settings `enabled` (default `true`), `remote`
  (default `origin`) and `namespace` (default `dq-design/ids`). The guide, the `implement` guides and the references
  tell the AI to take the number of every new record from `next-id`, and the renumbering step of the worktree guide
  stays for an id numbered by hand; with `[ids] enabled = false` every such sentence, the command and its help are left
  out, `next-id` says so and exits 2, and a record is numbered by looking at the tree as before. No finding kind or
  subject changes.

- **A consolidation ends clean** (`P-C120`, `TC-D111`, `TC-D113`, `TC-D114`, `TC-D115`, `CX-D45`, `CX-D40`, `CX-D41`, `CX-D42`, `CX-D43`,
  `CX-D44`, `TC-I108`, `TC-I112`, `TC-I113`, `TC-I114`, `CX-I37`, `CX-I32`, `CX-I33`, `CX-I34`, `CX-I35`, `CX-I36`).
  `dq-design consolidate` also repoints a citation in the `see`, `modifies` and `modified by` clauses of a decision tag
  (the `supersedes`, `superseded by` and `settles` clauses stay; an id then named twice is kept once), adds `modified by`
  to the tag of the new decision for each decision whose `modifies` clause it repointed, marks an approved decision whose
  tag changed `revised` (a decision already revised has the date of its one `revised` clause replaced, not a second
  clause added; the approval guard accepts the later date), and leaves the findings files under a `research/` folder
  alone, as it leaves the change and goal files; the approval guard accepts such a tag edit when its only change is an id
  named by the `supersedes` clause or the added `modified by`. `cites-superseded` reports nothing for a citation inside an
  entry of `archive.md` or a findings file under a `research/` folder; a citation in a `design.md` is reported as before.
  `change-question-ref` accepts, in a `done` change, a question settled by a superseded decision whose `superseded by`
  chain reaches an approved decision. A new finding kind, `coverage-repeated` (on by default, with the other coverage
  kinds), reports a decision that heads more than one row of a Coverage table, with the fix of merging the rows into one;
  a project that has such a decision merges the rows or baselines the finding. The list of repeated rows that
  `consolidate` prints names the new kind. After the repointed citations it also prints "Clause numbers to review",
  each repointed citation that kept a clause number (`TC-D33 (2)`), since the new decision numbers its clauses
  differently (`TC-D115`, `TC-I114`); the list changes no file and no check verifies a clause number. The finding `coverage-repeated` also reports an
  implementation item whose `Covers:` field names the same decision more than once (`CX-D45`, `CX-I37`), as
  `consolidate` leaves it when one item covered two superseded decisions; a project with such an item names the decision
  once or baselines the finding.

- **A command repoints the citations of a consolidation** (`P-C116`, `TC-D110`, `TC-I105`). New command
  `dq-design consolidate <id>`, run by hand after the user approved the new decision and `dq-design archive` ran. In the
  design tree (not `archive.md`, the history folder, the change and goal files or a tag) and in the sources, every citation
  of a decision named by the `supersedes` clause of `<id>` becomes a citation of `<id>`; a citation inside a history
  sentence and the text of `<id>` and of a superseded decision stay. An approved decision whose citation changed gains
  `; revised <today>` in its tag. The approval guard accepts that revision only when the only change in the text of the
  decision is such an id, with line wrapping and spacing ignored (`TC-I106`, `CX-D39`, which narrows `CX-D24` for these
  citations; a revision of a decision superseded without a `supersedes` clause keeps the rule of `CX-D24`). It prints each change
  as file, line, old id and new id, and a second run changes nothing. It refuses a decision that is not approved or has
  no `supersedes` clause. It also renames the test functions named after an old decision (`tc_d108_*` becomes `tc_d110_*`,
  with or without `test_`, and each place that cites the name; `TC-I107`), leaves a name whose new spelling already exists
  in the same file and reports it, and ends its report with the coverage rows and `Covers:` fields that now hold `<id>`
  twice, for the user to merge by hand. No finding kind or subject changed.

- **One decision may supersede several** (`P-C116`, `MI-D51`, `MI-I29`). The tag clause `supersedes` takes one or more decision ids, separated by `, ` or ` and `, each once (a repeated id is `tag-malformed`), and the model holds them as the `supersedes` list of the decision. A tag with one id reads as before. The checks match the clause (`CX-D38`, `CX-I31`): a new finding kind, `supersedes-mismatch` (always on), reports a clause naming a decision that is not superseded by this one, and a decision that two or more decisions name in `superseded; by` with no clause naming them all. A new notice, `notice[modification-chain-deep]`, is printed for an approved decision with at least `[checks] modification_chain_depth` `modified by` tags (default 2, `0` turns it off); it is not a finding and goes in no baseline. No existing finding kind or subject changed.

- **The overview leads to the archive of superseded decisions** (`P-C115`, `OV-D59`, `OV-I49`). In the HTML copies, the
  text of a stub (`Archived: see archive.md.`) links to its entry in the copy of `archive.md`, whose `## <id>` headings
  carry an anchor. `build` writes a new page, `design-overview-archive.html` (named after the page, rewritten only when
  its text changed), listing every archived decision by layer and subsystem, and a non-zero count of superseded
  decisions in the HTML table links to it. `STATUS.md` links the `archive.md` of each subsystem that has one. The JSON has
  an `archive` key (the path, or `null`) on each subsystem; it is an added key, so `"format"` stays 3 (`OV-D60`). No
  finding kind or subject changed.

- **The checks and the approval guard know the archive** (`P-C115`, `CX-D35`, `CX-D36`, `CX-I29`). Two new finding
  kinds, on by default: `decision-unarchived` (a superseded decision whose text is still in `design.md`; the fix is
  `dq-design archive`, and a project that does not archive its superseded decisions baselines the finding) and
  `archive-orphan` (an entry of `archive.md` whose stub is missing from the `design.md` of the same folder, or whose stub
  is not superseded). The approval guard allows the body of a decision to move into `archive.md` only as an identical
  copy of its text at `HEAD`; an entry that differs, a removed stub, an edited stub tag and a decision that leaves the
  archive are `approved-text-changed` or `approved-removed`. A citation of an archived id is not dangling, and the heading
  of an archive entry is not a citation. A third new kind, `stub-without-entry` (`CX-D37`, `CX-I30`), on by default,
  reports a stub in `design.md` (`Archived: see archive.md.`) whose `## <id>` entry is missing from the `archive.md` of
  the same folder; the fix is to restore the entry from git, or the body of the decision into `design.md`.

- **A command archives superseded decisions** (`P-C115`, `TC-D108`, `TC-I104`). New command `dq-design archive` moves the
  body of every superseded decision into the `archive.md` next to its `design.md`, leaves the stub, checks that each entry
  equals the text it removed, and changes nothing on a second run. It is also how a repository that has such decisions
  already is converted, and the guides tell the AI to run it in the same step as a supersession. `show` and `ready` now
  print a superseded decision as its first line only (`TC-D107`, `TC-D109`, `TC-I103`), and `show` still follows through one to the live decision that replaced it; the
  new `--history` flag on both prints the whole text, read from `archive.md` when the decision is archived. No finding
  kind or subject changed.

- **The model reads the archive of superseded decisions** (`P-C115`, `MI-D48`, `MI-I28`). A subsystem may hold `archive.md`
  next to `design.md`: the full text of a superseded decision under a `## <id>` heading, with a one-line stub
  (`Archived: see archive.md.`) left in `design.md`. The model attaches each entry to the stub of the same id as that
  decision's text, counts the stub as the decision, registers the file without counting it, and defines no id twice.
  `show --history` prints the archived text. The `archive` command writes the archive and the checks read it (the
  entries below). No finding kind or subject changed here.

- **A setting makes an implement run commit before and after each implementation item** (`P-C114`, `TC-D106`,
  `TC-I102`). New setting `[work] commit_per_implementation_item` (default `false`, a boolean, listed by `--show-config`).
  With `true`, `start-work` starts the run with the answer `yes` and never asks about committing (`--commit no` still
  wins for a run); before each item (before each child worktree in a worktree run) the parent commits the changed files
  that are under the design folder or named in the `Deliverables` or `Evidence` of the target or its items, and the run
  stops for the user on any other changed file; each finished item is committed too. The implement guides, the skill
  guide and the output of `start-work` and `end-work` describe this when it is on and read as before when it is off. The
  acceptance step of `decisions.md` is unchanged. No finding kind or subject changed.

## 0.3.11 (2026-12-20)

- **A hook shows the start-work status block to the user** (`P-C106`, `TC-D102`, `TC-I98`). The agent paraphrased the
  block it was asked to report, so a synchronous `PostToolUse` hook of Claude Code now takes the fenced `text` block from
  the output of a `dq-design start-work` run (a command that only mentions it shows nothing) and prints it as a
  `systemMessage`. `init --agent-hooks` adds a second `PostToolUse` group (matcher `Bash|PowerShell`, no `async`, event
  `PostToolUseShow`) to a project that has the other events, also one that already has the async `PostToolUse` entry.
  The hook launcher `.claude/hooks/dq_design_hook.py` now passes the output of `agent-hook` on, but `init` keeps a
  launcher that exists, so delete the old copy before running `init --agent-hooks` to get it. OpenCode and Antigravity are
  unchanged. No finding kind or subject changed.

- **A subagent's waiting state is one marker per background shell** (`P-C112`, `TC-D105`, `TC-I101`). The waiting marker
  of `TC-D101` was one per subagent, so the end of the first of two background shells removed it while the second still
  ran. The `PostToolUse` of a subagent's background shell call now records one marker per shell, named by the
  `backgroundTaskId` of its result (by its own event when it has none), and each `SubagentStart` of the agent removes the
  oldest of its waiting markers. The end message is still dropped while any marker of the session stands, and a marker is
  still ignored after an hour. No new hook event, so `init` writes nothing new; no finding kind or subject changed.

- **No end message while a subagent runs** (`P-C104`, `TC-D101`, `TC-I97`). The Claude Code hooks keep two markers per
  subagent in the notify state folder (running: `SubagentStart` to `SubagentStop`; waiting on a shell: a subagent's
  background `Bash` or `PowerShell` call until its next `SubagentStart`, one per shell since `P-C112`), each ignored after an hour, and the end
  message of the main agent's `idle_prompt` is dropped while one stands. `init --agent-hooks` adds the `SubagentStart`
  hook to a project that has the other events, so run it once to get the change. No finding kind or subject changed.

- **A notification with only an event glyph puts the comment on that line** (`P-C111`, `TC-D104`, `TC-I100`). A message
  with an event kind but no id and no event word (`notify --kind finished "<comment>"`, or an end-of-turn message that
  names no item) was a lone glyph with the comment below it; it is now `✅ <comment>`. A message with an id or an event
  word keeps its layout. No finding kind or subject changed.

- **Apprise is a required dependency** (`P-C109`, `TR-D23`, `TR-I13`). `apprise>=1.9,<3` joins `markdown-it-py` in
  `dependencies`, so `notify` works after a plain install (about 26 MB more installed, in every install, the generated
  workflow's included). The extra `dq-design[notify]` stays as an empty alias, so existing instructions keep working.
  Apprise is still imported only by `notify`, and only when a message is sent. The message for a missing Apprise now
  says to reinstall, and `init --agent-hooks` no longer says the extra is needed. No finding kind or subject changed.

- **Notifications are sent as markdown, with glyphs, the item text and a comment** (`P-C110`, `TC-D103`, `MC-D13`,
  `TC-I99`, `MC-I8`). The text of every notification of `notify`, the agent hooks and `end-work` changes (the body
  `ID: summary` and the plain title are gone), so a project that compares messages must expect the new layout. Every
  message goes to Apprise with the body format markdown, to every service. The title is the project name preceded by the
  project glyph (the new `[notify] glyph` setting; absent, one of nine squares picked by the project name; an empty string
  turns it off), which Matrix shows as the heading. The body is a lead line (the event glyph, then `Finished` or `Aborted`
  for `end-work`, then the id), the `Desc:` text of the named goal, change or item as a block quote when the design has it,
  and a blank line and the comment as the caller wrote it, which is rendered. `notify` takes `--kind
  question|permission|finished|aborted` for the event glyph, looks `--id` up in the design, and calls its argument the
  comment in the help, the manual and the skill texts; the command line is otherwise unchanged. The waiting process of a
  hook looks the id up too, and sends the bare id when that fails. No finding kind or subject changed (the setting is
  `MC-I8`).

- **The generated HTML pages carry an icon** (`P-C108`, `OV-D58`, `OV-I48`). `[output] icon` (default `favicon.svg` in
  the docs folder; `.svg`, `.png` or `.ico`, at most 16 KB; empty turns it off) is embedded as a `data:` URI
  `<link rel=icon>` in the overview page, the deferred pages and the HTML copies, whose stamp now includes the icon
  bytes. With no icon file the pages are as before; a named file that is missing, of another type or too large stops the
  run with exit 2. `init` mentions the setting. This repository gets `design/favicon.svg`. No finding kind or subject
  changed.

- **The generated files are written by a rename** (`P-C105`, `OV-D57`, `OV-I47`). `build` writes each generated file
  (the overview page, `STATUS.md`, the changes index, the HTML copies and the other files it writes) to a temporary
  file in the same folder and renames it over the target, so a reader or a page that reloads itself never finds the
  file missing or half written. A rename that fails (on Windows, a sharing violation) is retried briefly, then the
  target is written in place. Content and line endings are unchanged; no finding kind or subject changed.

- **The open and accepted changes are sorted by change number** (`P-C107`, `OV-D56`, `OV-I46`). The list "Changes: open
  and accepted" in the HTML page and in `STATUS.md` is sorted by the number of the change id, ascending, so `P-C20`
  comes before `P-C107` (the year folder and the id break a tie). The JSON, the changes index and the deferred page keep
  their order. The generated order of that list changes; no finding kind or subject changed.

- **An implementation item may cover no decision on purpose** (`P-C103`, `MI-D47`, `MI-I27`). `- *Covers:* none
  (<reason>)` (the word `none`, one space and one balanced, non-empty parenthetical, with nothing else) is read by the
  grammar and `ready` lists the item as `ready to start`; an empty `Covers:` stays `ready to refine`. A bare `none` or
  `nothing`, an empty parenthetical and a mix with ids stay `item-malformed`. `dq-design migrate tags` no longer rewrites
  a bare `none` or `nothing` in `Covers` to an empty list: it lists the line for a person to give a reason. It still
  rewrites them in `Implementation Item Dependencies`, `Builds On` and `Blocked By`. No finding kind was added or
  removed.

- **`ready` leaves out an item with an unreadable Summary line** (`P-C101`, `MI-D45`, `MI-I26`). Such an item has no
  status, and `ready` no longer reads it as a `todo`: it is in no list (ready, blocked, waiting or `--next`) and is
  counted nowhere. `check` still reports it as `item-malformed`. No finding kind or subject changed.

## 0.3.10 (2026-12-17)

- **The heading, the Summary line and the fields of an implementation item are closed** (`P-C93`, `MI-D44`, `CX-D34`,
  `MI-I24`, `MI-I25`). One grammar module reads them: one space between the parts, the words `todo`, `blocked`,
  `in progress`, `done` and `dropped` bare, a `Blocked By` that is an ids list (`, ` or ` and `, plain or in backticks, or
  bare subsystem prefixes) and is empty unless the status is `blocked`, a non-empty `Desc:`, a heading `### <id> <title>`,
  closed field names (`Covers`, `Deliverables`, `Done when`, `Implementation Item Dependencies`, `Builds On`, `Evidence`,
  `Known gaps`, `Manual`, each once), ids only in `Implementation Item Dependencies` and `Builds On`, and decision ids with
  one balanced parenthetical in `Covers`. **Finding kind added:** `item-malformed` (one finding per line, with every
  reason; an ordinary kind of the ratchet, never a guard kind). **Replaced:** the model warnings for an unreadable Summary
  line, for `blocked` with nothing in `Blocked By` and for a `Blocked By` on another status are now `item-malformed`;
  `item-summary` keeps the number of Summary lines, the line not directly under the heading and the line naming another id.
  A project that has such a line (healthly's `Dropped` and `Seam change` fields, a `Blocked By: none.`) sees `item-malformed`
  until it is migrated or baselined; healthly shows it until `dq-design migrate tags --write` has been run there and the
  rest fixed by hand. `dq-design migrate tags` now removes a final period of a `Blocked By:` list or of an ids field,
  rewrites `none` and `nothing` as the empty list, sets one space between the parts of a Summary line, lists every other
  rejected line with file, line and reason, is a dry run unless `--write` is given, is idempotent and refuses over
  uncommitted changes.

- **start-work reports its status as one fenced block** (`P-C100`, `TC-D100`, `TC-I96`). The note of `P-C99` was
  not followed. `dq-design start-work` now prints an instruction first (report the block below exactly, as the next
  message text and before any tool call), then one fenced `text` block of three lines (`<change id> stands at <n> of <m>
  items done.`, `Handing off <item id> to a subagent:` and the item's summary, with its backticks removed), then a line
  saying the rest is for the subagent, then the rest unchanged. The `Implementing ...` lines stay as they were, before
  the instruction. When there is no hand-off line, nothing of this is printed; `end-work` is unchanged. "Status lines" in
  the two implement guides says so. No finding kind or subject changed.

- **Every subcommand accepts --scope and --parent-session** (`P-C98`, `TC-D98`, `TC-I93`, `TC-I94`). A subagent that adds
  the two options to a command other than `state` or `ready` is no longer refused by the parser. Each subcommand takes
  them after its name; only `state`, and `ready` for `--ai`, read them, and every other command ignores them (no warning,
  no change to its output or exit code) and hides them from its `--help`. The sentence telling a subagent to add `--scope`
  to its `state` and `ready` calls is unchanged. `references/conventions.md` says so. No finding kind or subject changed.

- **The Summary line, the fields and the heading of a change and a goal are closed** (`P-C90`, `MI-D43`, `CX-D33`,
  `OV-D55`, `MI-I23`, `CX-I28`, `OV-I45`, `TC-I92`). One grammar module reads them: one space between the parts, the
  change words `open`, `accepted`, `deferred`, `done`, `rejected`, `blocked` (`; by <ids>`) and `superseded` (`; by
  <change id>`), the goal words `planned`, `active`, `done` and `dropped`, closed field names, ids only in `Spawned`,
  `Needs` and `Excludes`, and `Outcome` required on a finished file. **Finding kinds added:** `change-malformed` and
  `goal-malformed` (one finding per line, with every reason; in the ratchet). **Removed:** `change-folded` (and the
  earlier `change-deferred-finished`); a baseline line with either kind is no longer produced. `change-summary` and
  `goal-summary` keep their meaning for a missing or misplaced heading or Summary line. **Spellings now rejected:** a
  change written `Status: deferred until <ids>`, `Status: blocked by <ids>` (no `;`) or `Status: folded into <id>`; they
  are `Status: blocked; by <ids>` and `Status: superseded; by <id>`, and `dq-design migrate tags` rewrites them (and the
  spacing of the Summary line of a change and a goal), lists every other rejected line with file, line and reason, is a dry
  run unless `--write` is given, is idempotent and refuses over uncommitted changes. **JSON:** the key `c_folded` became
  `c_superseded` and `"format"` is now 3. The overview counts a `superseded` change in its own column (HTML, Markdown
  and JSON).

- **start-work tells the agent to report the status lines** (`P-C99`, `TC-D99`, `TC-I95`). The user sees the agent's
  reply and not tool output, so the status lines of `start-work` never reached them. `dq-design start-work` now prints
  one more line right after the status lines that start its output (`Implementing ...` and the hand-off line), asking
  the agent to repeat them to the user in its reply, word for word; it prints none when the output has no status line,
  and `end-work` is unchanged. "Status lines" in `skill --implement` and `skill --implement --worktrees` says the same.
  No finding kind or subject changed.

- **start-work and end-work run the implement cycle** (`P-C96`, `TC-D97`, `TC-I88`, `TC-I89`, `TC-I90`, `TC-I91`).
  `dq-design start-work <id>` records the run in `dq-design state` (the target, the answer about committing, the git
  `HEAD` and `git status`), starts a goal, change, implementation item or research topic, claims what it starts, and
  prints a status line and one next action: what waits on the user, the question about committing, or the subagent
  task, built by the tool. With no id it continues the run: it checks that the returned item is `done`, that `build
  --strict` passes and, when the user chose to commit, that nothing beyond the starting `git status` is uncommitted,
  releases the item and prints the next one; a failed check exits non-zero. The hand-off line carries the progress
  prefix `<change id> stands at <n> of <m> items done.`. `dq-design end-work [--abort]` refuses while items remain,
  deletes the state keys, releases any claim still held, lists the commits and the changes recorded during the run and
  sends the finish notification; `--commit yes|no` and `--restart` are options of `start-work`. `skill --implement` and
  `skill --implement --worktrees` change: "Claiming what you work on", "Recording what you work on" and the hand-written
  "What to tell the subagent" and "What to tell the child" are gone, and the steps are "run `start-work`, do what it
  prints, repeat", then `end-work`; `claim`, `release`, `state` and `notify` stay as the lower-level commands. The
  guides change (`design/token-baseline.json`). No finding kind or subject changed.

- **The workflow can install the checkout** (`P-C97`, `TC-D96`, `TC-I87`). `init --ci github --from-source` writes the
  workflow with `pip install .` as the install step and no pin, so the run tests the tool of the commit it checks out;
  everything else in the file is as without it, with or without `--public`. It is for the `dq-design` repository itself:
  a comment in the file says so, and the command stops when the repository root has no `pyproject.toml`. The file holds
  no pin, so an untagged tool is not refused and `check` prints no `workflow-pin-old` notice for it. The option without
  `--ci` is an error. This repository's workflow is regenerated with it. No finding kind or subject changed.

- **CI publishing** (`P-C88`, `TC-D92`, `OV-D52`, `CX-D32`, `TC-I82`). `build --site <dir>` writes the HTML pages as one
  self-contained folder (`index.html`, the deferred pages, the copies folder, `.nojekyll`) with relative links, writes
  nothing tracked, removes any other file in the folder, shows an id of another project as plain text, and refuses a
  shallow clone while the age and heat columns are on. `init --ci github [--public] [--force]` writes
  `.github/workflows/design-site.yml` (check, build the site, upload; with `--public` a Pages deployment from the default
  branch), pinned to the tag of the running tool, and refuses an untagged tool and an existing file without `--force`.
  `check` prints the notice kind `workflow-pin-old` for a generated workflow whose pin is older than the installed tool;
  it is a notice, not a finding, so no finding kind or subject changed and no baseline changes. A new manual page,
  `docs/ci-publishing.md`, gives the steps for GitLab Pages, Azure DevOps and Jenkins. The guide grows by one line
  (`design/token-baseline.json`).

- **The size check is manual** (`P-C95`, `TC-D86`, `TC-I75`). `baseline update` no longer refuses a size above
  `design/token-baseline.json`: it writes the new sizes and prints each growth as a `warning:` line on stderr, and
  `--allow-new` does nothing for the sizes (it still applies to the findings baseline). The finding-style message
  `check[size-grew]` is removed. The test that compares the fixture's sizes with the snapshot runs only when
  `DQ_DESIGN_TOKEN_CHECK=1`. The conventions reference says so. No finding kind or subject changed.

- **The implement run hands every item to a subagent** (`P-C94`, `TC-D95`, `TC-I85`, `OV-I44`). The text of
  `skill --implement` and `skill --implement --worktrees` changes: the parent gives every implementation item to a
  subagent (a child in the worktrees run), however many remain, and does the item itself only when it has no subagents;
  a change, also inside a goal, stays in the parent; and the parent prints the status lines `Implementing <change id>:
  <summary>`, `Implementing goal <goal id>: <summary>` and `Handing off <item id> to a subagent: <summary>` (`to a
  child` with worktrees). The output of `ready --ai --target <id>` changes: it says `Start <id> in a subagent` whenever
  at least one item of the target remains, not only for two or more. The guides grow (`design/token-baseline.json`).
  No finding kind or subject changed.

- **A blocked column in the overview** (`P-C83`, `OV-D49`, `OV-I39`). The HTML overview and `STATUS.md` gain a `blocked`
  column in the Changes, Questions, Research and Decisions groups (`c_blocked`, `q_blocked`, `r_blocked`, `d_blocked`;
  the JSON counts already carried them): an item tagged `blocked by` is counted there and not in the column it came
  from. The detail row of a blocked item, in the HTML and in the blocked list of `STATUS.md`, names its blockers. The
  "Implemented" percentage is unchanged. No finding kind or subject changed.

- **Checks of the tag `blocked by`** (`P-C83`, `CX-D29`, `CX-I23`). Three finding kinds are added, always on:
  `blocked-by-deferred` (a blocker that is `deferred`), `blocked-by-cycle` (a cycle of blockers across kinds, reported
  once for the whole cycle, with the `Blocked By` and `Implementation Item Dependencies` edges of implementation items;
  a cycle of dependencies alone stays `depends-cycle`) and `blocked-by-self` (an item that blocks itself).
  `blocked-by-unknown` and `blocked-by-finished` now also report the ids of the tag `blocked; by` of a decision, a
  question and a research topic and of `Status: blocked by` of a change, and a change counts as a known blocker of an
  item. `change-deferred-finished` is retired: a baseline line with that kind is no longer produced.

- **The implement guides return observations and the parent asks** (`P-C91`, `TC-D94`, `TC-I84`). The text of
  `skill --implement` and `skill --implement --worktrees` changes: an implementer records no change for something it
  notices outside its item, and returns it as an observation with a one-line reason; the parent stops the run at once, as
  for a gap, and records a change only when the user says so. The rule of 3 changes is gone. No finding kind or subject
  changed.

- **`ready --ai` skips an item held by someone else** (`P-C92`, `TC-D93`, `TC-I83`). The output of `ready` changes: with
  the claims read, the `AI Guidance:` line of `ready --ai` (and the `ai` key of `ready --json --ai`) never names an item
  held by someone else, as `--next` already did, and `ready --ai` prints the note `skipped, held by someone else: ...`
  (`claims.skipped` in `--json`). The lists keep every item and its `held by` mark. An item the caller holds is still
  named, and nothing is skipped without `--ai`, with `--no-claims`, when the remote cannot be read or with
  `[claims] enabled = false`. No finding kind or subject changed.

- **Claim an item through a git ref** (`P-C80`, `TC-D84`, `TC-I69`, `TC-I70`, `TC-I71`). New commands `dq-design claim <id>` and
  `dq-design release <id> [--force]` (the command list of `TC-D59` gains them): `claim` pushes `refs/<namespace>/<id>`
  to the remote with a parentless commit on the empty tree (no signing, no email address, the working tree, the index
  and the branch untouched), a second holder is refused with who and since when (exit 1), the same holder claiming
  again renews it, and `release` deletes the ref (another holder's needs `--force`). A repository with no remote keeps
  the claim as a local ref. New table `[claims]` in `dq-design.toml`: `enabled` (default `true`; `false` makes both
  commands print one line and exit 2), `remote` (default `origin`), `namespace` (default `dq-design/claims`) and
  `stale_days` (default 2), validated and listed by `--show-config`. New output of `ready`: it reads the claims with
  one `git ls-remote` (a 5 second limit; with no remote, the local refs) and marks an item held by someone else
  `held by <name> (<worktree>) since <date>` (`, stale` after `stale_days`) in the text, and with a `claim` key on the
  item in `--json`; `--next` skips such an item but not one the caller holds; a claim on a finished item, and what
  `--next` skipped, are noted below the list (`claims` in `--json`, only when there is something to note); a remote that
  cannot be read is said once (`claims were not checked`) and `ready` works as before; `--no-claims` turns the read
  off, and `show` reads no claims. Two new finding kinds, reported only by `check --claims` and `build --claims` (without
  the option `check` and `build` make no network call): `claim-stale` and `claim-finished`, with the id of the claim as
  the subject. The `implement` and `implement --worktrees` guides gain a step that claims the id being started on and
  releases it when it is done (in a worktree run the parent claims for each child and releases after the merge), and
  the guide and the manual say so. `[claims] enabled = false` leaves all of this out: no claim call, note or JSON key in
  `ready`, `check` and `build`, `check --claims` prints one line and exits 2, `--no-claims` does nothing, and the guides,
  the references (the manual section "Claiming an item") and the help (the `claim` and `release` commands and the claim
  options) say nothing about claiming. A bundled text can now put `{{if.<key>}}` before a heading to drop the whole
  section, and before an indented bullet.
- **A closed grammar for the tag of an item** (`P-C86`, `MI-D36` to `MI-D42`, `MC-D12`, `CX-D30`, `CX-D31`, `OV-D51`,
  `TC-D89` to `TC-D91`, `TC-I79`). This is a breaking change for a project that has tags in the older spellings. The
  first line of a decision, a question and a research topic is `- **XX-Dn** *(word; clause; ...)* text`, read by one
  pattern; the words of each kind are closed and each clause has its own detail. Two new finding kinds, always on:
  `tag-malformed` (the id and tag are there but the tag breaks its grammar: a wrong word, a missing or misplaced clause,
  a clause twice, an id of the wrong kind, a second tag, an old spelling) and `item-line-malformed` (a bullet that
  starts with an id of a known prefix and a `D`, `Q` or `R` number and is not read as an item, which was skipped
  silently before). Two kinds are removed: `approved-date-invalid` and `approved-undated-new`, since `approved` has no
  date any more (git holds it); a date after `approved` is `tag-malformed`, and the approval guard accepts the edit that
  drops it. Renamed words: a question's `open` is `todo`, `open proposed by` is `todo; proposed by`, `settled by` is
  `done; by`, `folded into` and `superseded by` are `superseded; by` (a decision and a question), `done: <path>` is
  `done; findings <path>`, `extends` and `adds to` are `modifies`, and `deferred until` is `blocked; by` (reported as
  `tag-malformed`); `settles` takes no range (`1 to 4` is `1, 2, 3, 4`), and the numbered question of a change is
  tagged `*(done; by <id>)*`. The finding kinds that start with `settled` keep their names, so no baseline changes for
  them. The Questions group of the overview has the columns `done`, `todo`, `later` and `superseded` (it had `settled`,
  `open` and `later`), and in the JSON of `build` the keys `q_open` and `q_settled` are renamed `q_todo` and `q_done`,
  `q_superseded` is added and `"format"` is 2; `ready` says "todo questions to answer". New command
  `dq-design migrate tags` (a dry run that prints each edit as a diff; `--write` applies it): upgrade, run it, read
  the diff, run it with `--write`, run `build --strict` and commit; what it cannot rewrite is listed with its file, line and reason. A project
  that has not migrated gets `tag-malformed` or `item-line-malformed` findings on its next release (`TR-D5`); the
  baseline only shrinks, so migrate. `healthly` is checked when it bumps its pin. `skill`, the references and `docs/`
  describe the grammar and the way for a consumer.
- **The review flag of `ready` ages the Summary line** (`P-C87`, `TC-D88`, `TC-I77`). The "unchanged in git for N
  days" flag of an `in progress` item now reads the age of its `Summary:` line, not the line after its `###` heading
  (a blank line when the Summary is not directly under the heading), so an edit of the Summary renews the flag. Output
  of `ready` changes for such items. No finding kind or subject changes.
- **A timing report** (`P-C81`, `TC-D85`, `TC-I73`). New environment variable `DQ_DESIGN_TIMINGS` (`1` prints a report on
  stderr after `build`, `check` or `ready`; any other non-empty value is a file path that also receives it as JSON) and
  new settings `[perf] timings` (default `false`) and `[perf] json` (default empty, a path relative to the project
  root); the variable wins, and `--show-config` lists the table. The report has the time of each phase, the number
  and time of the git calls (split into `blame_times`, `last_change` and the rest) and the counts of the run. With the
  switch off nothing is recorded, printed or written. stdout, the JSON of `ready` and the command line do not
  change, and `check` still writes nothing. No finding kind or subject changes.
- **The Spawned column counts what is not pending** (`P-C82`, `OV-D48`, `OV-I38`). In the table of open and accepted
  changes, in the HTML overview and in `STATUS.md`, the Spawned cell now reads `<n> not-pending` followed by the
  spawned ids that are still pending, for example `3 not-pending, TC-D85, TC-I73`. An id is not-pending when it is
  finished in the sense of `ready` (an approved or superseded decision, a settled, folded or dropped question, a done
  research topic, a done or dropped item, a done, rejected or folded change); everything else, deferred and
  unresolved ids included, is listed. With nothing not-pending the cell is the plain list as before. The table of
  every change in `changes.md` and the JSON still list every id. No finding kind or subject changes.
- **The id letters, status words and goal word are no longer settings** (`P-C78`, `TC-D81`, `TC-I67`). Removed from
  `dq-design.toml`: the `[ids]` keys `decision`, `question`, `research`, `implementation`, `change` and `goal`, every
  `[status.<kind>]` table and `[goals] word`. The letters are D, Q, R, I, C and G, the words are the former defaults,
  and the goal word is "goal". A file that still sets one of them stops the run with the unknown-key error (exit 2); there
  is no deprecation release. `[ids] prefix` and `project_prefix` stay. `Grammar` no longer translates words
  (`tag_canon`, `item_canon`, `decision_canon`, `change_canon`, `goal_canon` are gone), the guide's settings block no
  longer reports "Custom status words", and `--show-config` prints no `[status.*]` tables. A project that never set
  these keys is not affected, and no finding kind or subject changes.
- **`show` follows a decision to what it modifies** (`P-C79`, `TC-D82`, `TC-I68`). A decision with `modifies` ids in
  its tag now also prints each of those decisions, in full, after it, headed `modified by <id>`, and follows every chain
  of them to its end (each id once, a cycle stops). `--no-follow` stops it, `--brief` prints the bases briefly and
  `--json` carries them with the new `why`. Plain citations in the text are still not followed, and `ready --ai --next`
  is unchanged. The output of `show` grows for such a decision. No finding kind or subject changes.
- **The guide defines the item types** (`P-C76`, `TC-D80`, `TC-I66`). `dq-design skill` has an "Item types" list: one
  line each for a decision, question, research topic, implementation item, change and goal, saying what it is, where
  it lives, the status it starts in and who may move it on (only the user approves a decision or marks a goal `done`).
  A goal is no longer named only in passing. The id letters are said once, in the list, and the folder lines of
  "Starting point" moved into it. The guide grows by the list (see `design/token-baseline.json`). No finding kind or
  subject changes.
- **One strict renderer for the bundled text** (`P-C77`, `TC-D79`, `TC-I65`). The guide, the implement workflows,
  the stub and the references are filled in by one renderer (`src/dq_design/skill/render.py`) with one placeholder
  syntax, `{{kind.key}}`: `setting.<key>` for the project's settings (the docs folder, the README, the changes and
  goals folders, the overview and baseline files, the approval bypass variable, the manual folder and its covers
  keyword), `agent.<key>`, `text.<key>`, `shared.<heading>` and `if.<key>`, which replace the earlier markers. An
  unknown placeholder, or a `{{` that starts none, is an error; `{{{{` writes a literal `{{`. The references no longer
  say `design/`, `design/changes/`, `manual/`, `covers:` or the bypass variable's default name as plain text, so a
  project with other settings reads its own; where they gave a default, they now say "here" and print the project's
  value. `--show-config` ends with the placeholders it reads. The stubs name no folder. `docs/conventions.md`,
  `docs/model-files.md` and `docs/readme-format.md` are the references rendered with this repository's settings. No
  finding kind or subject changes.
- **Another project's ids link through its checkout** (`P-C42`, `OV-D47`, `OV-I37`). In the HTML overview, the
  deferred pages and the HTML copies of the docs, a cited `<project>-<id>` of a project with a `[projects]` `path` is a
  link to the id's anchor in the HTML copy that project built itself, or, when it has none, to its Markdown file. An id
  the checkout does not define, and a project with only a `url`, stay plain text. `STATUS.md`, the indexes and the JSON
  never hold the path. No finding kind or subject changes.
- **`ready --next` returns the one item the guidance names** (`OV-D46`, `OV-I35`, `OV-I36`). The `AI Guidance:` line of
  `ready --ai` and `ready --next` follows one order: waiting on a person, in progress, ready to start, ready to refine,
  open changes, blocked. Open changes now rank below all implementation work (they were second). `ready --next` returns
  the one item of the first non-empty row, in the plain text, with `--ai` and in `--json`, where it returned only a
  ready-to-start item, so a waiting item or an item in progress can now come first; use `--status ready-to-start` for
  the old pick. Its line names that item (`Ask the user to <action> <id>`, `Finish`, `Start`, `Refine`, `Nothing is
  ready. Resolve the blocker of <id>`), and for open changes says `Ask the user to accept an open change. Get the list
  via dq-design ready --ai --kind change` (`Ask the user whether to accept <id>` with `--target`, never accepting it
  itself). The list that `--next --ai` printed when nothing was ready to start is gone. No finding kind or subject
  changes.
- **The guides point at `ready --next --ai`** (`P-C74`, `TC-D78`, `TC-I64`, `OV-I34`). The guide, the stub skill (and its
  installed copies, which refresh with the next release's version), the instruction section that `init` writes,
  `skill --implement` and `migrate.md` tell an agent to ask what is next with `ready --next --ai` (with `--target <id>`
  for an assigned id), one item instead of every ready, blocked and waiting item and open change; the full `ready --ai`
  stays for an overview, blocked or waiting items, or picking an open change. When nothing is ready to start,
  `ready --next --ai` now lists the items its `AI Guidance:` line names (waiting items, open changes, items in progress
  or to refine, or blocked items), so one call is enough; the JSON and the text without `--ai` are unchanged. The sizes
  of `skill` and `skill --reference conventions.md` fall (9 and 20 bytes, held in `design/token-baseline.json`). No
  finding kind or subject changes.
- **`dq-design show <id>...`** (`P-C73`, `TC-D77`, `TC-I63`). A new read-only command prints the definition of each
  id (decision, question, research topic, implementation item, change or goal) under a header with its kind, status,
  blockers, file and lines, so an agent no longer finds an id with grep and reads it with a guessed sed range. It
  follows references forward: an item also prints the decisions it covers (with their `Coverage` rows), and a decision
  also prints what supersedes or modifies it. `--no-follow`, `--brief` and `--json` change that. An id no file defines
  is an error and exit 1. `ready --ai --next` ends with a `read it with: dq-design show <id>` line (35 bytes more, held
  in `design/token-baseline.json`). No finding kind or subject changes.
- **Fewer tokens for an AI agent** (`P-C75`, `TC-D71` to `TC-D76`, `TC-I59` to `TC-I62`). `build` prints what it wrote
  as one line (the list comes back with `--verbose`). `skill` prints a core, and the `init` options and the procedures
  for superseding, modifying, settling and taking on a change moved to two new references, `init.md` and
  `decisions.md`, each named in one line of the core. `skill --reference <name> --section <heading>` prints one
  section of a reference, and `--references` lists each file's headings under its name. `dq-design measure` (with
  `--json` and `--compare`) reports the size of each output an AI agent reads, and `design/token-baseline.json` holds
  those sizes on a fixture, so that `baseline update` refuses growth without `--allow-new`; the size tests and the
  finding kind `size-grew` are new. `skill --implement` tells a subagent to read `dq-design skill` and nothing else
  from the guide, since the parent's `skill --implement` was the largest text a subagent loaded; a separate, shorter
  text for subagents (`TC-R4` cut 4) was measured and dropped (`TC-D73` item 5). No other finding kind or subject
  changes.
- **Less git time in `build`, `check` and `ready`** (`P-C84`, `MC-D11`, `OV-D50`, `TC-D87`, `MC-I6`, `OV-I40`, `TC-I76`).
  New setting `[status] git_age` (default `true`, a boolean, listed by `--show-config`): with `false` the overview asks
  git for no age, and the "Last change" and "Oldest waiting" columns of the HTML and `STATUS.md`, and the `last_change` and
  `oldest_waiting` keys of the JSON, are left out (not written as null). The git calls of `build` and `ready` now run side
  by side, one `git log --name-only` pass replaces the `git log` per subsystem, and `git blame -L` reads only the lines
  that are used. `check` asks git for no age unless a result needs it: `check --json` (which writes the columns) and a
  `Next:` line that a review flag could change still do. On a generated repository of 5,000 items `check` took 9.8 s
  before and 1.7 s after, with 6 git calls instead of 149. The output of `build`, `check` and `ready` does not change
  when the setting is on, and no finding kind or subject changes.

## 0.3.9 (2026-12-15)

- **A `Builds On` field for items of any kind** (`P-C72`, `MI-D34`, `CX-D28`, `MI-I18`, `CX-I22`). An implementation
  item may now carry `Builds On`, a permanent list of ids of any kind that it rests on without covering or waiting for
  them; it blocks nothing, and a goal pulls the ids in as links that are not hard. Three new kinds are always on:
  `builds-on-unknown` (an id that does not exist), `builds-on-retired` (a dropped, superseded or rejected id) and
  `depends-wrong-kind`, which reports an id of another kind or a word that is no id in `Implementation Item
  Dependencies`, where it was dropped silently before. This is a breaking change for a project that has such ids there:
  it gets the new error until it moves them to `Builds On` or deletes them. No other finding kind or subject changes.

- **Say "implementation item" where only implementation items are meant, and rename `Depends on items`** (`P-C71`,
  `MI-D32`, `MI-D33`, `CX-D27`, `MI-I16`, `MI-I17`, `CX-I21`). The field `Depends on items` of an implementation item
  is now `Implementation Item Dependencies`, with the same rules; the old name is no longer read. A new kind,
  `depends-on-items-renamed`, is always on and reports each bullet that still has the old name (file and line), telling
  the AI to rename it, so a project that consumes this release gets the new error until it has renamed the field in its
  `implementation.md` files. The wording of the guide, the references and `docs/` now says "implementation item" where
  only implementation items are meant. No other finding kind or subject changes.

- **The implement guide checks the calling agent's hooks** (`P-C70`, `TC-D70`, `TC-I58`). `skill --implement` (with or
  without `--worktrees`) no longer lists the hook files of Claude Code, OpenCode and Antigravity. The tool looks in the
  project for the calling agent's hooks (the launcher copy, and the settings file, plugin or `hooks.json` entry that
  `init` writes): when they are there the guide has one line saying so and drops the "With no hook" bullet; otherwise,
  and for an agent with no hooks, it has no hook line and keeps the bullet. A new function, `agent_hooks.present`, shares
  its checks with `init`. No finding kind or subject changes.

- **`ready --ai` nudges the agent to use a subagent** (`P-C69`, `TC-D69`, `OV-D45`, `TC-I57`, `OV-I33`). While the
  plain implement guide is in use, a parent in Claude Code or OpenCode that is implementing a change or goal and runs
  `ready --ai --target <that id>` with two or more items left is told `Start <id> in a subagent`. `ready` takes
  `--scope` and `--parent-session` (as `state` does) so that a subagent is not nudged, the guide's subagent sentence
  now names `dq-design ready` calls too, and `skill --implement --worktrees` sets `implement-worktrees=loaded` in the
  session (a plain run deletes it). No finding kind or subject changes.

- **The implement guide records what the AI works on** (`P-C68`, `TC-D68`, `TC-I56`). `skill --implement` (with or
  without `--worktrees`) has a shared section telling the AI to run `dq-design state implementing-goal <id>` and
  `implementing-change <id>` as soon as it starts a goal or change and `implementing <id>` before each item, to delete
  each key it set with `state <key> --delete` at the end, and to stop and report when a call fails. In the plain run the
  parent sets the keys and, for Claude Code and OpenCode only, is told to say that the subagent sets none; in the
  worktree run each child sets and deletes its own `implementing`. No finding kind or subject changes.

- **`ready --ai` text output is compact** (`P-C67`, `OV-D44`, `OV-I32`). It prints the header, the target line without
  `next:`, one `AI Guidance: <instruction>` line (ask the user, present the open changes, `Finish <id>`, `Start <id>`,
  `Refine <id>`, resolve a blocker, or ask what to do next; waiting on a person comes first), and one `- ` line per
  item, with no section headings, subsystems, follow-up hint or wave. The text without `--ai` and `ready --ai --json`
  are unchanged. No finding kind or subject changes.

- **A decision can say it modifies an approved one** (`P-C66`, `MI-D31`, `CX-D26`, `MI-I15`, `CX-I20`). A decision's
  tag may carry `modifies XX-Dn` and the decision it changes `modified by XX-Dn`; the status word is unchanged. The
  approval guard allows a tag-only edit that adds either, when the decision named exists, is approved and names the
  edited one back, and prints the new notice `newly-modified`; any other such edit is `approved-text-changed`. A new
  kind, `modifies-mismatch`, is always on and reports an id that does not exist or a pair that does not agree. A new
  kind, `modification-untagged`, is in a new check group, `[checks] modifications`, that is off by default: it reports a
  decision worded as replacing part of, extending or amending part of an approved decision, with no `modifies` for it.
  A project gets no new finding from a release until it uses the tags or switches the group on. The HTML copies of the
  docs need no change: an id in a tag is already a link (`OV-D43`, `OV-I31`). `MI-D30` and `CX-D25` now say `modifies`
  for `MI-D5` and `CX-D19`.

- **The implement guide runs the test suite once per item** (`P-C64`, `TC-D67`, `TC-I55`). `skill --implement` has the
  subagent run the full suite once at the end and report the command and outcome; the parent runs only
  `build --strict` and reruns the suite only when the report names no result. The worktree variant is unchanged. No
  finding kind or subject changes.

- **The Reading list is gone from `implementation.md`** (`P-C65`, `MI-D30`, `CX-D25`, `MI-I14`, `CX-I19`). The section
  only repeated the Coverage table, because `reading-missing` made every covered decision appear in it. The finding
  kinds `reading-missing`, `reading-unknown` and `reading-superseded` are removed, and the tool no longer reads the
  section. A new kind, `reading-list-unsupported`, is always on and reports each `## Reading list` heading (file and
  line), telling the AI to delete it; the tool never deletes it. A project whose `implementation.md` files still have
  the section therefore gets one new finding per file until it deletes the section, and any baseline entry of the three
  removed kinds becomes fixed. The ids a list named are not moved anywhere. The working rule is now "read Seams, then
  the decisions the next item covers" (`docs/conventions.md`, `dq-design skill`).

- **Session identifiers and the state store** (`P-C62`, `TC-D65`, `TC-D66`, `TC-I52`). Each of Claude Code, OpenCode
  and Antigravity now names its session variable in the agent table, and `dq_design.state` keeps per-session state
  files with a layer for each subagent under `<docs>/state/` (git-ignored by a `.gitignore` inside it). Every call
  removes state files last written more than 7 days ago. The new `state` command (`TC-D64`, `TC-I53`) gets, sets and
  deletes a key of the calling session (`dq-design state <key> [<value>] [--delete] [--scope] [--parent-session]`).
  `skill --implement` (with or without `--worktrees`) sets `implement=loaded` in the calling session and, for Claude
  Code and OpenCode only, tells the implementer to give each subagent `--scope <name>` (and, for OpenCode,
  `--parent-session`) (`TC-D64`, `TC-D66`, `TC-I54`). No finding kind changes.

- **The implement guide no longer lets an implementer defer work to changes** (`P-C63`, `TC-D63`, `TC-I51`). Both
  `skill --implement` guides now treat a doubt whether something is a gap as a gap, never record a change for a covered
  decision the item cannot meet, tell the implementer to look for an open change with the same cause before recording
  one, to add each change to the item's `Known gaps`, and to return a one-line reason for each. The parent tells the user
  once the run has recorded 3 changes and asks before a third from one item. A `Known gaps` bullet may now be
  `[tracked: <change id>]`: `gap-target-unknown` and `gap-target-finished` (now also for a `rejected` target) cover
  changes, so a bullet that named a change id before, and was reported unknown, is no longer reported.

- **`--help` shows the command first** (`P-C61`, `TC-D62`, `TC-I50`). The usage line is now
  `dq-design [shared options] <command> [options]`, and the top-level help lists only `-h`, `-V`, `--root`, `--config`
  and `--show-config`. The `ready` options and `--stale-days` are still accepted before the command, but are hidden
  from the top-level help; each command's own help (`ready --help`, `build --help`, ...) shows its options. No finding
  kind changes.

## 0.3.8 (2026-12-14)

- **Antigravity command-sandbox note for `notify` in `skill --implement`** (`P-C59`, `TC-D61`, `TC-I49`). When
  `dq-design skill --implement` (with or without `--worktrees`) detects Antigravity as the calling agent
  (`ANTIGRAVITY_AGENT`), its `## Reaching the user` section notes that `dq-design notify` needs outbound network access
  and should be retried outside the command sandbox if blocked, carrying on only if the send still fails. Other callers
  keep the existing wording. No finding kind changes.
- **Default command is now `ready` instead of `build`** (`P-C58`, `TC-D59`, `TC-D60`, `TC-I48`). Omitting the
  subcommand (`dq-design` or `python -m dq_design`) now runs the read-only `ready` query rather than `build`. The
  top-level parser accepts the shared options (`-V`/`--version`, `--root`, `--config`, `--show-config`,
  `--stale-days`) and every `ready` option (including `--ready` and boolean `--json`), and removes the `build`-only
  top-level options (`--strict`, `-o`/`--output`, `--markdown`, `--baseline`, `--update-baseline`, `--allow-new`,
  `--name`). This also resolves the top-level `--json` conflict with `dq-design --json ready`. Breaking CLI change:
  callers that previously omitted `build` or passed `build`/`check` flags before the subcommand (such as
  `dq-design --strict` or `dq-design --strict check`) must now name `build`, `check` or `baseline update` explicitly
  (`dq-design build --strict`, `dq-design check --strict`). No finding kind changes.
- **End-of-turn hooks can be suppressed while waiting for other agents** (`P-C56`, `TC-D58`, `TC-I47`). `dq-design notify --skip-end`
  suppresses the next end-of-turn agent hook notification for the project root and clears automatically; `dq-design worktree-setup --child`
  mutes end-of-turn hook notifications in a child worktree for its lifetime. Question and permission-prompt hooks are
  unaffected, and no committed hook file changes. The worktree implement workflow now tells children to run
  `worktree-setup --child` and (under Orca) tells the parent to run `notify --skip-end` before ending its turn to wait
  for children. No finding kind changes.
- **`worktree-setup` runs with a settings file on another Windows drive** (`P-C57`). It ended with a `ValueError` and
  copied nothing when `--config` named a file on another drive than the project (`TC-I46`). No finding kind changes.
- **The agent hooks are confirmed against the running agents** (`P-C55`, `TC-I45`). Run in Claude Code, OpenCode and
  Antigravity, they needed two corrections for Claude Code: a tool that fails now cancels the send
  (`PostToolUseFailure`), and a message for a question or a permission prompt is sent only once the prompt has been seen
  still open after about 6 seconds, because refusing one raises no event (`TC-D57`). No finding kind changes. A project
  that wrote the hooks from an unreleased checkout deletes its `dq_design_hook.py` entries from `.claude/settings.json`
  and runs `init` again.
- **A settings file on another Windows drive no longer stops the checks** (`P-C54`). `check` and `build` ended with a
  `ValueError` when `--config` named a file on another drive than the project (`CX-I18`). No finding kind changes. A
  `notify-url-committed` finding for such a file names it by its full path, and so its subjects do too.
- **A bad value in the local settings file names that file** (`P-C53`). A value in `dq-design.local.toml` that is
  rejected after the two files are merged, such as `stale_days = 0`, was reported as an error of `dq-design.toml`
  (`MC-I5`). No finding kind changes.
- **Notifying the user** (`P-C51`). A new `[notify] urls` setting lists the Apprise URLs that
  notifications go to, usually in `dq-design.local.toml`; `--show-config` masks them (`MC-D10`, `MC-I4`). New finding
  kind `notify-url-committed`: a URL in the committed `dq-design.toml`. Its subjects are the file names
  `dq-design.toml` and `dq-design.local.toml`, never the URL. New command `dq-design notify`: it sends a summary,
  with `--id` an id, to every URL under the project's name, now or after `--delay SECONDS --key KEY` unless
  `notify --cancel KEY` comes first (`TC-D52`, `TC-D53`, `TC-I42`). Apprise comes with the new extra
  `dq-design[notify]` (`TR-D20`). `init` has a new question, answered with `--agent-hooks` or `--no-agent-hooks`
  (default no), so a project already set up is asked it on its next `init`, and a caller that gives every answer
  without `--yes` now has to give it too. Yes writes hooks for Claude Code, OpenCode and Antigravity (those in
  `--install-for`) as project files, which notify the user of a question, a permission prompt (not in Antigravity) and
  the end of a turn (`TC-D54`, `TC-D55`, `TC-I43`). They have not been run against the agents themselves.
  `skill --implement`, with and without `--worktrees`, now has every question name its id, has an agent with no hook
  start and cancel the delayed send itself, and sends a notification when a run finishes or stops (`TC-D56`, `TC-I44`).
- **A new worktree gets the ignored files it needs** (`P-C52`). `dq-design worktree-setup`, run in a new git
  worktree, copies `dq-design.local.toml` and the files listed in the new `[worktree] copy` setting from the main
  checkout (`TC-D50`, `MC-D9`). `skill --implement --worktrees` tells each child to run it first (`TC-D51`). No
  finding kind changes.

## 0.3.7 (2026-12-13)

- **Revising an approved decision after a supersession** (`P-C49`). The approval guard now accepts a text change to an
  approved decision that at `HEAD` cited a superseded one (outside a sentence about replacement), when its tag keeps
  the approval date and gains `; revised YYYY-MM-DD` (`CX-D24`). It prints the new notice `newly-revised`. The skill
  guide says to review every citing and depending decision and that the user approves a revision (`TC-D49`). The
  message of `approved-text-changed` is longer; its kind and subjects are unchanged.
- **A worktree run renumbers clashing records itself** (`P-C48`). Two children running in parallel can give a new
  change, decision or other record the same number. `skill --implement --worktrees` now has the parent give the one it
  is merging the next free number and list it at the end, instead of stopping to ask (`TC-D48`). No finding kind
  changes.
- **The guide and the implement workflow no longer restate each other** (`P-C47`). Section 1 of `skill --implement`,
  with and without `--worktrees`, points to steps 1 to 3 of "Taking on a change" in the guide. Step 4 of the guide, the
  commit question and the approval of its message, applies only when a change is accepted without being implemented. An
  implement run does not ask about committing when the prompt already says to commit (`TC-D47`). No finding kind
  changes.
- **The manual's working rules name `build --strict`** (`P-C50`). Rule 4 of the working rules for an implementer in
  `conventions.md` still said to regenerate the Markdown overview and run `dq-design --strict`; it now names
  `dq-design build --strict`, which does both (`TC-D24`). No finding kind changes.
- **The manual's working rules on a design gap** (`P-C46`). Rule 5 of the working rules for an implementer in
  `conventions.md` still said to add a question; it now agrees with `TC-D35`: a proposed decision or an open question,
  never both. No finding kind changes.
- **The implement workflow with worktrees** (`P-C45`). `dq-design skill --implement --worktrees` prints the run of
  `skill --implement` with each item implemented in a child git worktree, in parallel where the items do not depend on
  each other. It also takes implementation items, or the ready ones, as its target, and it needs permission to commit.
  Under Orca (`ORCA_*` environment variables) it has the Orca instructions. It replaces the `dq-design-orca` skill,
  which is removed: `skill install-stub` and `init` now install only `dq-design`. An installed copy is left in place,
  so delete the `dq-design-orca` folder from your skills folders (such as `.claude/skills/` and `.agents/skills/`).
  `build`, `check`, `ready` and `skill` report each such copy in the repository on stderr until it is deleted, and tell
  an AI agent that runs them to delete it after you approve (`skill install-stub` reports it without that). The
  installed `dq-design` skill now names the variant in its description and body, so refresh installed stubs with
  `dq-design skill install-stub --force`. No finding kind changes.
- **A served workflow for implementing a change or a goal** (`P-C44`). `dq-design skill --implement` prints it: settle
  the design first, ask once about committing, then give each ready item to a subagent, check it and commit it. The
  guide's rule for implementing a change now points to it, and the discovery stub names it, so refresh installed stubs
  with `dq-design skill install-stub --force`. No finding kind changes.
- **A goal needs only what its end points are built on, and a done goal holds still** (`P-C43`). A decision reached
  from an item no longer pulls in the other items that cover it; named in `Needs:`, or reached through a change or
  question named there, it still does. A `done` goal that another goal needs is one finished member. Both change what a
  goal needs, so its progress, its next item and the order of `ready` change too. `goal-done-unfinished` and
  `goal-excluded-needed` are now reported for a `done` goal only while it is not yet `done` at git `HEAD`, and are
  never written to the baseline for it (`goal-done-unfinished` never at all); run `baseline update` if yours holds one.
  `design/goals.md` gives no count for a done goal. No finding kind is added or renamed, and no subject changes.

## 0.3.6 (2026-12-13)

- **A copy of the changelog** (`OV-D40`, `OV-D41`, `P-C41`). When the repository root holds a `CHANGELOG.md`, `build`
  renders it with the copies of the docs, links the ids in it, opens that copy for links to it from the docs, and puts
  a "Changelog" link under the title of the HTML overview. A project without the file sees no change. No finding kind
  changes.

- **One record for a design gap** (`TC-D35`). The skill guide, `conventions.md` and the Orca companion skill now say to
  record a gap found while implementing as a proposed decision or an open question, never both. No finding kind changes.

- **Goals** (`P-C40`). A goal file in `design/goals/` names the end points of an outcome, and what it needs is computed
  from the links. `ready` puts the work of active goals first, lists the planned and active goals and what holds them
  up, and `ready --target <goal id>` shows one goal's progress and next item. A project that has goals also gets a
  goals section in `STATUS.md` and the HTML overview and the index `design/goals.md`; the JSON gets the key `goals`.
  New settings `[goals] folder` and `word`, `[ids] goal` and `[status.goal]`; a project whose change letter is `G` gets
  `O` for goals without doing anything. New kinds in the new group `[checks] goals`, on by default because they can
  only fire on goal files, which no project has yet: `goal-summary`, `goal-file-name`, `goal-created`,
  `goal-incomplete`, `goal-cycle`, `goal-excluded-needed`, `goal-needs-deferred`, `goal-needs-dead`,
  `goal-done-unfinished` and `goals-stale`. `dangling-ref` also reports an unknown goal id in a goal file, `id-gap`
  counts goal ids, and `project-id-misplaced` also reads a goal's `Needs:` and `Excludes:`. No existing subject changes.
- **Other projects' ids are checked, and a bare unknown prefix is a finding** (`CX-D20`, `P-C14`). **Breaking for a
  project that cites another project's ids bare** (healthly cites `PS-D21`): the new kind `id-unknown-prefix` is on by
  default and reports an id-shaped word (`PS-D21`) whose prefix is no subsystem of the project, in the design docs
  (history excluded) and the manual pages, once per file. List the project in `[projects]` and write
  `healthly-PS-D21`, or turn the kind off with `[checks] disable_kinds = ["id-unknown-prefix"]`. The other new kind,
  `project-id-unresolved`, reports a `<project>-<id>` that is missing or superseded in the project's local checkout; it
  checks only a project with a `path` and prints nothing for one without. Both are in the new group `[checks]
  projects`. Findings of the new kinds cannot be in an existing baseline.
- **`[checks] unknown_prefix_skip`** (`CX-D21`, `P-C14`). A list of folders (relative to the project root, whole path
  segments) whose files `id-unknown-prefix` does not read; the default is none. A `<project>-<id>` in such a folder is
  still checked against a checkout. This repository lists `tests`, writes its example ids as `example-<id>` with a
  listed project `example`, and no longer turns `id-unknown-prefix` off. No finding kind changes.
- **`init` ignores the local settings file** (`TC-D34`, `P-C14`). When it writes, `init` appends `dq-design.local.toml`
  to the project's `.gitignore` (creating the file, changing no other line) unless git already ignores that name. No
  finding kind changes.
- **The source scan reads other projects' ids** (`CS-D10`). `healthly-PS-D21` in a comment or test name of a scanned
  file is checked like the form in the docs (`project-id-unresolved`), is never an unknown reference of this project
  (`source-unknown-ref`), and a bare id with an unknown prefix in a source file is reported by `id-unknown-prefix`.
- **The id form `<project>-<id>`** (`MI-D20`, `P-C14`). For a project listed in `[projects]`, `healthly-PS-D21` and
  `healthly-PS-D27` are read as another project's ids: they are not counted, covered or looked up in this project's tree,
  even when the prefix is also a subsystem here. New finding kind `project-id-misplaced` (on by default), reported when
  the form stands in `Spawned:`, `Blocked By`, `Covers:`, `Depends on items` or a `settled by` tag. A project with no
  `[projects]` table sees no change.
- **A `[projects]` table and a local settings file** (`MC-D7`, `MC-D8`, `P-C14`). `dq-design.toml` may list other
  projects in `[projects.<name>]` (optional `path` and `url`). A new file `dq-design.local.toml` next to it, meant to be
  ignored by git, is merged over it before validation (tables key by key, a scalar or list replaced whole) and may set
  any setting; `--show-config` marks the values that came from it. New finding kind `local-config-tracked`, reported
  when git tracks that file, on by default. A project with no `[projects]` table and no local file sees no change.

- **A dropped implementation item is out of coverage** (`CX-D19`, `CX-I12`, `P-C39`). `coverage-mismatch` (both ways),
  `reading-missing`, `covers-unknown`, `covers-superseded` and `done-covers-proposed` no longer look at a dropped
  item's `Covers`, so it need not stay in its Coverage table. A Coverage row that lists only dropped items is reported
  by `coverage-none-reason` (off by default) unless it says `no code: <reason>`; the finding is the same kind with a new
  message. Findings that a project baselined for a dropped item are gone.

## 0.3.5 (2026-12-10)

- **`init` asks, remembers and writes only what is missing** (`TC-D27`, `TC-D28`, `TC-D29`, `TC-D31`, `TC-D32`, `TC-D33`;
  `P-C34` to `P-C38`). `init` reads its answers from options (`--name`, `--docs`, `--layer`, `--layer-name`,
  `--subsystem`, `--subsystem-name`, `--install-for`, `--instruction-file`, `--hooks` or `--no-hooks`). While any has no
  answer it writes nothing, prints the open questions (text, or `--json`) and exits 2. It stores every answer in an
  `[init]` table of `dq-design.toml`; in a project that has one, an answer comes from the command line, then the
  project's files, then the stored answer, so only a question a later release added is asked. It writes only when an
  AI agent runs it (`TC-D21`); any other caller gets the full command ending in `--force-human` and exits 1. It writes
  an explained README, the dq-design section in one real instruction file (`AGENTS.md`, `CLAUDE.md` or `GEMINI.md`)
  with the other names linked to it, and with `--hooks` a `.githooks/pre-commit`; it leaves out the example change,
  the example design layer and the section when the project already has them. **A script, CI job or test that runs
  `init`, such as `healthly`, must now pass `--yes --force-human` or every answer; `--yes` takes the default only for
  questions with no answer yet, and a project that already has a `dq-design.toml` is no longer given every default.**
  `config.py` accepts `[init]`, and a bad `dq-design.toml` makes `init` exit 1, not 2. No finding kind or subject
  changed.
- **The pre-commit framework hook definition is removed** (`TR-D19`, `TR-I10`, `P-C34`). `.pre-commit-hooks.yaml`, the
  README line that pointed to it and the test that read it are gone; the framework route was never tried. Use
  `init --hooks` for a plain git hook. No finding kind or subject changed.
- **Baseline-growth notice** (`CR-D5`, `CR-I3`, `P-C34`). `check` and `build` list the baseline lines that the working
  tree has and git `HEAD` does not, before the `Next:` line. It is not a finding: findings, JSON and exit status are
  unchanged, and nothing is printed for an unchanged or shrunk baseline, a new baseline, or a directory without git or
  `HEAD`. No finding kind or subject changed.
- **Accepted changes are yellow in the HTML overview** (`OV-D38`, `OV-I27`). A non-zero accepted-change count on a
  local row gets the same light yellow background as an open change, and the legend says so. Rollup rows and zero
  cells are unchanged. No finding kind or subject changes.
- **The README's structure is checked** (`CX-D16`, `CX-I10`, `P-C35`). Seven new finding kinds, in a new `[checks]
  readme` group that switches them off: `readme-no-layer`, `readme-layer-heading`, `readme-layer-duplicate`,
  `readme-row-duplicate`, `readme-row-malformed`, `readme-row-before-layer` and `readme-folder-missing`. They report
  what the parser used to skip without a word, and each is a problem under `--strict`. A project whose README already
  has such a line fails `--strict` once after upgrading: fix the line, or run `baseline update` once.
- **`ready` shows the state of each subsystem** (`OV-D37`, `OV-I26`, `P-C35`). The combined view (and `--ai`) ends with
  a `Subsystems` list: for each subsystem with an open item, open question or proposed decision, the percent of its
  items done and those three counts, the same figures as the `STATUS.md` rollups, at most 10 rows unless `--all` or
  `--limit` is given. `ready --json` gains a top-level `subsystem_state` key; no key is removed or renamed. No finding
  kind or subject changed.
- **The skill guide covers what projects restate in their CLAUDE.md** (`TC-D25`, `TC-I21`, `P-C35`). The guide says
  what `<docs>/README.md` is for, no longer sends an AI to `STATUS.md` (it runs `ready --ai`), states that `history/`
  files are registered but not counted, adds a step that asks whether to commit the acceptance of a change, drops the
  small-gap route (an unclear or missing design becomes an open question or a proposed decision, and no item is
  `done` while one stands behind it), and shortens the find-work list to `ready --ai` and `ready --ai --target <id>`.
  `migrate.md` recommends keeping an old-id map. No finding kind or subject changed.
- **`build --strict` refreshes and verifies in one command; `--markdown` is deprecated** (`TC-D24`, `TC-I20`, `P-C33`).
  `build` (and the default command) now always writes `STATUS.md` and the changes index, as well as the HTML and the
  JSON, runs the same checks as `check`, takes `--target <id>`, and ends a clean run with the `Next:` line and the
  `next` JSON key, as `check` does. `--markdown` is still accepted but does nothing except print a deprecation warning
  on stderr; it will be removed in a later release (a path given to it still names where `STATUS.md` goes). `check` is
  unchanged and still writes nothing (`TC-D2`), so a hook or CI job that must not touch the tree keeps using it. The
  `status-stale` and `changes-stale` messages now say `run python -m dq_design build`, and the skill guide, the
  migration reference and the `dq-design-orca` skill name `build --strict` as the one verification command. A script
  that ran the default command without `--markdown` to leave `STATUS.md` alone must switch to `check`. No finding kind
  or subject changed.

## 0.3.4 (2026-12-09)

- **`check` ends with a `Next:` line, and takes `--target`** (`TC-D22`, `TC-D23`, `TC-I18`, `TC-I19`, `P-C32`). A
  `check` (or default command) run with no problems, no new findings and nothing fixed now prints one more line on
  stdout, after the existing summary line, that says what to do next in the repository: `Next: implement <id> ...`,
  `Next: the user must settle decision <id> ...`, `Next: the user must answer question <id>.`,
  `Next: close change <id> ...`, or `Next: nothing left to implement.` A script that reads the last line of `check`
  output now sees this line instead of the summary line. `--target <id>` (a change, item, decision or question) limits
  only that line to the target and what it depends on; the checks, findings, baseline, summary line and exit status
  still cover everything, and an unknown id exits 2. The JSON that `check` writes gains a top-level `next` key
  (`state`, `id`, `text`; `null` when the line is not printed). No finding kind or subject changed.

- **One table of AI agents; Antigravity and Pi found** (`TC-D21`, `TC-I17`, `P-C32`). The agents that `skill
  install-stub` and `init` look for now come from `src/dq_design/agents.py`, which also names the agent that is calling
  the tool (its own variable such as `CLAUDECODE`, `OPENCODE`, `PI_CODING_AGENT` or `ANTIGRAVITY_AGENT`, then
  `AI_AGENT`). Antigravity is now found as the command `agy` or the folder `~/.gemini/antigravity-cli` (before, only as
  `antigravity`), and Pi is found as `pi` or `~/.pi`; both install into `.agents/skills/`. `--show-config` ends with two
  comment lines, `# agents installed: ...` and `# calling agent: ...`, and stays valid TOML. No finding kind or
  subject changed.

- **`skill install-stub` and `init` install for the agent tools found; `--claude` and `--agents`** (`TC-D20`, `TC-I16`, `P-C30`). Stubs go to `.claude/skills/` when Claude Code is found and `.agents/skills/` when Antigravity or OpenCode is found (command on `PATH` or per-user folder); `--claude` and `--agents` force a folder. With nothing found and no flag, nothing is installed (before, `install-stub` always wrote `.agents/skills/`; pass `--agents` or `--target` for that). `init` now installs the stubs the same way. No finding kind or subject changed.

- **Discovery stub triggers on design ids; "Taking on a change" guide** (`TC-D18`, `TC-I14`, `P-C29`). The
  `dq-design` stub's `description` now also triggers on any mention of a change, decision, question, research or
  implementation id and on a request to implement, accept or work on one, and its body says to run `DQ_DESIGN skill`
  and read all of it first. The guide gains a "Taking on a change" section. Run `dq-design skill install-stub --force`
  to refresh an installed stub. No finding kind or subject changed.

- **Change question checks** (`CX-D15`, `CX-I9`, `P-C29`). `change-nothing-spawned` now also reports a `done` change
  that names nothing in `Spawned` (it covered only `accepted`). Three new finding kinds in `[checks] changes`, on by
  default: `change-questions-missing` (no `## Questions to settle when accepted` section),
  `change-question-untagged` (an `accepted` or `done` change has a question with no `*(settled by ...)*` tag) and
  `change-question-ref` (a tag names an id that does not exist or whose status the change's status does not allow).
  A project with changes that predate the section gets `change-questions-missing` for each; add the section.

- **Questions section in every change** (`MI-D19`, `P-C29`). A change file now has a
  `## Questions to settle when accepted` section (`None.` when it has no questions), and a question may start with a
  `*(settled by <id>)*` tag. The model reads both; the example change written by `init` has the section. No finding
  kind or subject changed yet (the checks come with `CX-D15`).

- **Tidier detail rows in the HTML overview** (`OV-D35`, `OV-D36`, `P-C28`). The expandable detail rows render inline Markdown (emphasis,
  code spans) instead of showing literal asterisks, and the open question, proposed decision and research rows no
  longer show the file path and line number (the id is a link). No finding kind or subject changed.

- **Bounded combined `ready` output** (`OV-D32`, `OV-D33`, `OV-D34`, `P-C27`). Plain `dq-design ready` (with or
  without `--ai`) now caps its text output at 10 `Ready`, 10 `Open changes`, 3 `Blocked` and 3 `Waiting` rows, with
  `N of M` headers, `... N more (<command>)` lines and the waiting breakdown by action. The new `--all` flag restores
  the full listing, and `--limit <n>` applies a uniform per-section cap (`--all` with `--limit` is a usage error).
  Single-section modes are unchanged. `--json` stays uncapped and gains `sections_meta` (`total`, `shown`,
  `truncated`). No finding kind or subject changed.

- **Clearer `ready --ai` guidance** (`OV-D31`). The guidance no longer suggests `dq-design ready --next` when it
  already names the top item, shows the waiting count by action (`51 approve, 66 answer`), and tells the agent to
  answer from the output and drill in only when asked. `--json` counts gain `waiting_by_action`. No finding kind or
  subject changed.

## 0.3.3 (2026-12-08)

- **Skill stub version stamping and staleness check** (`TC-D13`). Every bundled skill stub (`dq-design` and companion
  skills such as `dq-design-orca`) is now stamped with an HTML comment version marker
  (`<!-- dq-design-stub-version: <version> -->`). When `dq-design` runs against a repository, any installed bundled stub
  under `.agents/skills/`, `.claude/skills/`, or `skills/` whose version marker is missing or out of date relative to
  the running package emits a `stderr` advisory naming the stub path and `dq-design skill install-stub --force`
  (up-to-date and absent stubs stay silent). No finding kind or subject changed.

- **Bundle companion skills and install all stubs (`dq-design skill install-stub`)** (`TC-D12`). Companion skills
  (starting with `dq-design-orca`) are now bundled as package data under `src/dq_design/skill/companions/` (with repo
  copies under `skills/<name>/SKILL.md` and `.agents/skills/<name>/SKILL.md` kept in sync by tests), and
  `dq-design skill install-stub` installs all bundled skill stubs into the target skills directory without overwriting
  existing files unless `--force` is given. No finding kind or subject changed.

## 0.3.2 (2026-12-08)

- **Fast, low-token "what's next" query (`dq-design ready`), root-discovery fallback, and compact skill stub**
  (`TC-D15`, `TC-D16`, `TC-D17`, `OV-D30`, `P-C25`). Calling `dq-design ready` with no mode flag now prints a combined
  overview covering ready items, blocked items, waiting items, and `open` changes (`id`, `scope`, `title`), with an
  explicit `--ready` flag for the previous ready-only view. Added `--ai` to `ready` to include a concise state summary
  and next-step guidance in text output and under a top-level `"ai"` key (`state`, `summary`, `next_steps`) in `--json`
  (keeping `format: 1`). Default `--root` discovery (including in `skill`) now falls back to walking up from the current
  working directory for `dq-design.toml` when `git rev-parse --show-toplevel` fails. Compacted the `SKILL.md` stub
  installed by `dq-design skill install-stub` with "what's next" trigger phrases, a quick read-only query hint pointing
  to `ready --ai`, and a statically injected `DQ_DESIGN` command (detecting the `dq-design` repo itself vs. a consuming
  repository). No finding kind or subject changed.

- **Ignore manual markers quoted in Markdown code and skip non-project prefixes in covers blocks** (`CX-D14`, `P-C11`).
  `manual_checks` now strips Markdown fenced code blocks (backtick or tilde fences of 3+ characters) and inline code
  spans before searching a manual page for its `<!-- covers: ... -->` block or `[manual] stub_marker`, so examples in
  documentation are not treated as the page's own markers. Inside a covers block, ids whose prefix is not a subsystem of
  the project are skipped (matching `dangling-ref` and `CS-D1`). No finding kind or subject changed.

- **Resilient git calls, `repo_files()` fallback, and explicit approval-guard git errors** (`TC-D14`, `CX-D13`,
  `CS-D9`, `P-C26`). Read-only git calls (`git.run_git`, `git.default_root`, `git.extract_tree`) now retry once
  isolated from global/system git configuration (`GIT_CONFIG_GLOBAL=os.devnull`, `GIT_CONFIG_NOSYSTEM=1`,
  `-c safe.directory=*`) when a normal git call exits non-zero, and `default_root()` surfaces git's `stderr` on failure.
  In `source.repo_files()`, a failed `git ls-files` (`None`) now falls back to walking the repository filesystem
  (skipping `.git` and `[source] skip_dirs`) instead of being treated as an empty repository, eliminating false-positive
  `evidence-missing-path` and `deliverable-missing-path` findings in non-git checkouts and restricted environments. New
  ephemeral finding kind `approval-git-error`, in `[checks] approval_guard` and **on by default** (never written to the
  baseline): when `.git` is present (directory or gitfile) and a required `git` call fails, the approval guard fails
  closed with git's `stderr` instead of silently skipping (non-git directories and unborn repositories stay quiet).

- **Read-only ready-work query (`dq-design ready`)** (`MI-D17`, `MI-D18`, `CX-D11`, `OV-D29`, `TC-D10`, `P-C19`). Added
  the read-only `ready` subcommand with default one-line output and versioned count header (`TC-D9`), two-stage
  readiness (`ready to refine` vs `ready to start`), fail-closed blocked reasons (`--blocked`), waiting-on-a-person
  queue (`--waiting`), dependency waves (`--order`), subsystem tracks (`--tracks`), single top item (`--next`), full
  derivation (`--explain`), sibling worktree markers (`--worktrees`), git delta (`--since <ref|date>`), filters
  (`--layer`, `--subsystem`, `--kind`, `--status`, `--target <id>` with change `Spawned:` progress), and machine
  outputs (`--ids`, `--field <name>`, `--limit <n>`, dedicated versioned `--json` leaving `build --json` unchanged).
  No finding kind or subject changed (`CX-D11`).

- **CLI version output** (`TC-D9`, `P-C24`). Added `-V` / `--version` (prints `dq-design <version>` and exits `0`),
  prepended a `# dq-design <version>` TOML comment header to `--show-config`, and always start `dq-design skill` with a
  `**dq-design version:** \`<version>\`` header (with or without `dq-design.toml`). No finding kind or subject changed.

- **Interactive change cells across all change columns** (`OV-D27`). In `design-overview.html`, every non-zero cell in
  the Changes columns is clickable: on local rows (subsystems and the `Project-scoped` / `Layer-scoped` sub-rows) every
  change column (`open`, `accepted`, `done`, `later`, `rejected`) expands an inline detail list; on rollup rows (project
  and layer) every change total links to the rendered HTML copy of `changes.md` (`changes.md.html`) in a new tab, while
  the `later` column header still opens `design-overview-deferred-changes.html`. No finding kind or subject changed.
- **Dedicated sub-rows for direct changes and out-dented rollup totals** (`OV-D26`, `OV-D28`; `OV-D5` is superseded).
  Rollup rows (project and layer) now show plain totals without `(n)` in both `design-overview.html` and `STATUS.md`;
  in HTML their non-zero count cells stay centered with a slight leftward offset and omit the yellow waiting highlight,
  while local rows remain centered and keep the highlight. Whenever the project or a layer has changes scoped directly
  to itself, an indented sub-row (`Project-scoped` / `Layer-scoped`) appears directly beneath it. The JSON still carries
  `own_changes`. No finding kind or subject changed.
- **Top row carries the project prefix** (`OV-D25`). In both `design-overview.html` and `STATUS.md`, the root row is
  labelled `<project_prefix>: All of <name>` (e.g. `P: All of dq-design`), matching the `<letter>: <name>` format of
  layer rows. No finding kind or subject changed.
- **Subsystem prefixes must start with their parent layer's letter** (`CX-D10`). Every subsystem row in `<docs>/README.md`
  names its prefix `<L><S>-` (the parent layer's single capital letter followed by one or two letters for the subsystem,
  e.g. `PX-` under `## P: Platform`). New finding kind `prefix-layer`, in `[checks] layout` and **on by default**, whose
  subjects are the README path and the offending subsystem prefix; its message names the fix (`CX-D9`). **Upgrading:**
  any existing tree whose subsystem prefixes already start with their layer letter is unaffected; a project using another
  prefix scheme can rename or move the subsystem, baseline the finding, or add `"prefix-layer"` to
  `[checks] disable_kinds`. No other kind or subject changed.

## 0.3.1 (2026-12-07)

**Upgrading from 0.3.0.** Run `python -m dq_design build --markdown` once and commit the new `<docs>/changes.md` and the
regenerated `STATUS.md`, or `changes-stale` and `status-stale` fire. A change file in the old flat layout raises
`change-file-name` and `change-created` until it is moved to `<docs>/changes/<year>/<id>-<slug>.md` with a `Created:`
date. A `done` research topic whose findings file is still named by its slug alone raises `research-file-name` until the
file is renamed `<id>-<slug>.md`, its first heading is `# <id> <title>`, and the `done:` tag names it. Both sets of
finding kinds are on by default.

- **Change files are named and filed after their record** (`MI-D15`, `MI-D16`, `P-C21`; `MI-D8` is superseded). A change
  file is `<id>-<slug>.md` under `changes/<year>/`, or under `changes/<year>/<tracker>/` when it was imported from a
  tracker, by the year of its `Created:` date; the changes folder is now read to any depth. A change carries
  `- *Created:* YYYY-MM-DD` and, when imported, `- *Source:* <tracker>:<key>`. Three new finding kinds, in
  `[checks] changes` and **on by default**: `change-file-name` (not `<id>-<slug>.md`, or its id disagrees with the
  heading), `change-created` (no date, a date that is not `YYYY-MM-DD`, or a year folder that disagrees) and
  `change-source` (the `Source:` and the tracker folder disagree). Each message names the `git mv` and the field to add,
  so the finding carries its own fix. They are on by default, like the older `change-*` kinds: a change file that has
  not moved is in the old layout, and one move clears it. **Upgrading:** a flat `changes/C1.md` raises two findings
  until it is moved; `git mv changes/C1.md changes/2026/P-C1-<slug>.md` and add
  `- *Created:* <the day it was raised>` (or disable `[checks] changes`). No other kind or subject changed.
- **A generated index of the change files** (`OV-D24`, `P-C21`). `build --markdown` also writes `<docs>/changes.md`, one
  page grouped by year then status with each id linking to its file; it is never edited by hand. A missing or stale
  index is `changes-stale`, a new kind in `[checks] layout` and on by default, and `changes.md` joins the default
  `[layout] top_level_ignore`. **Upgrading:** run `build --markdown` once and commit `changes.md`, or the new
  `changes-stale` finding fires, exactly like `status-stale`. No other kind or subject changed.
- The `research-file-missing` and `research-file-name` messages now name the fix (`git mv`, the heading, the `done:`
  tag), so an agent that meets an old slug-only findings file can act on them. No finding kind or subject changed.
- **Research findings files are named and headed after their topic** (`MI-D13`, `MI-D14`, `P-C22`). A research topic
  that is `done` names its file in the tag (`*(done: research/<file>.md)*`, relative to the folder of the file that holds
  the topic). The file's name starts with the full id (`MI-R16-openspec.md`) and its first heading is `# <id> <title>`.
  Two new finding kinds, in the new `[checks] research` group: `research-file-missing` (a `done` topic names no file, or
  no such file exists) and `research-file-name` (the file is outside `research/`, or its name or heading disagrees with
  the id). Both name the topic's id and the file path. **On by default**, like `[checks] changes`: only a project whose
  research topic is already tagged `done` with a findings file can see them, and such a project must rename its old
  slug-only files or baseline the findings. No other kind or subject changed.
- In a rendered copy of a docs file, a relative path of a Markdown file that exists in the docs folder is now a link to
  that file's copy, in prose and inline code (`OV-D23`). The `done:` tag `research/CS-R1-tessl.md` opens the
  copy of the findings file, and the `CS-R1` inside the name stays text; an id cited on its own is still linked. The
  copy's stamp tracks whether each path it names exists. No finding kind or subject changed.
- In the rendered HTML copies of the docs Markdown files (`design-overview.files/`), every defined id of a decision,
  question, research topic, implementation item or change in prose and inline code is now a link to its definition
  (`#<id>` in its copy, or the change's copy), except on its own definition, inside an existing link, or in a code
  block (`OV-D22`). Each copy's staleness stamp tracks the targets of the ids it mentions so adding, moving or removing
  a definition refreshes the copies that need it. No finding kind or subject changed.
- The HTML overview works in a viewer that runs no scripts, such as a mobile app's preview of one file (`P-C17`). A
  count opens its detail row with CSS alone (`OV-D19`, which replaces `OV-D16`). Before, it was a link to `#` that
  turned such a preview blank. The overview and the deferred pages refresh by a script instead of a
  `<meta http-equiv=refresh>`, so such a viewer never refreshes them. Without scripts, a narrow window shows the
  column headers' first letters (`OV-D20`), and links to the deferred pages show as plain text (`OV-D21`). No
  finding kind or subject changed.

## 0.3.0 (2026-12-06)

**Upgrading from 0.2.0.** A project that keeps its design docs in `docs/` adds `docs = "docs"` to `[project]` in
`dq-design.toml` (the default is now `design/`). After upgrading, regenerate `STATUS.md` once
(`python -m dq_design build --markdown`), or `status-stale` fires. The new `change-*` finding kinds are on by default but
fire only on files in the changes folder.

- The HTML overview keeps a detail row that a count opened open across its 15-second refresh (`OV-D16`); the open
  rows are remembered per browser tab. No finding kind or subject changed.
- An open question, proposed decision, research todo or deferred item wrapped over several lines is shown by its whole
  first sentence in `STATUS.md`, the HTML overview and the deferred pages, not cut at the end of its first line
  (`OV-D17`). `STATUS.md` changes for every such item; the JSON is unchanged. No finding kind or subject changed.
- **`STATUS.md` drops its "Last change" and "Oldest waiting" columns** (`OV-D18`). Both came from git, so a
  `STATUS.md` generated before a commit was `status-stale` right after it. The file now holds nothing from git and can
  be generated and committed together with the docs. The HTML page and the JSON keep both columns. A project's
  committed `STATUS.md` is `status-stale` until it is regenerated once with this release. No finding kind or subject
  changed.
- **The default docs folder is now `design/`** (was `docs/`), because many projects already keep their documentation in
  `docs/`. `[output] markdown` and `[output] baseline` now follow `[project] docs` unless set: they default to
  `STATUS.md` and `design-baseline.txt` in the docs folder (they were fixed at `docs/...` whatever the docs folder was).
  `init` creates `design/` unless `--docs` says otherwise. **A project that keeps its design docs in `docs/` must add
  `docs = "docs"` to `[project]` in `dq-design.toml`** before upgrading (or move the folder); with that line its
  `STATUS.md` and baseline stay where they are. Without it the run stops with exit 2 and an error naming the setting
  (a missing README in the docs folder used to be a traceback). No finding kind or subject changed.
- **Changes**, a fifth kind of item (`docs/conventions.md`, "Changes"): a request the design answers (an idea now, a
  tracker ticket later), one file each in `design/changes/`, numbered for the whole project (`P-C12`), with a status and a
  scope (the project, a layer or a subsystem). New settings: `[ids] project_prefix` and `change`, `[changes] folder`,
  `[status.change]`, `[checks] changes`.
- **Deferred items on pages of their own.** With the HTML overview, `build` writes four more pages next to it,
  `<page>-deferred-changes.html`, `-questions`, `-research` and `-decisions`, each listing that kind's deferred items
  by layer and subsystem, with what reopens an item ("until `XX-Qn`") and that item's status. The "later" column
  headers link to them, and so do the "later" counts of the top and layer rows; a subsystem's count opens a list of
  its items. The Changes section below the table, in the HTML page and in `STATUS.md`, is now "Changes: open and
  accepted": deferred changes are no longer listed there, and `STATUS.md` lists no deferred item. The JSON is
  unchanged. No finding kind or subject changed.
- `init` also writes an example change, `changes/C1.md` (`P-C1`, open, scoped to the project), next to the example
  subsystem. No finding kind or subject changed.
- New finding kinds, in the group `[checks] changes`: `change-summary`, `change-scope`, `change-unfinished`,
  `change-nothing-spawned`, `change-outcome`, `change-deferred-finished`, `change-folded`. **On by default**, an exception
  to the rule above: they can only fire on files in the changes folder, which no project had before. `dangling-ref` and
  `id-gap` now also report change ids (subject `P-C12`, and `P-C` for a gap); only a project that already cites such ids
  sees new findings.
- The overview: a Changes super column comes first, and the order is now Changes, Questions, Research, Decisions,
  Implementation (Research and Questions swapped). The HTML page uses the full window width (it was centred at 78rem)
  with tighter cells, long layer names wrap, and the progress bar is shorter, so the wider table still fits. When the
  table would still be wider than the window, the column headers show only their first letter (the name is a
  tooltip). For that, two column labels changed in the HTML and Markdown: "deferred" is now **later** and the
  implementation column "dropped" is now **cancelled**. The status words themselves (`*(deferred)*`,
  `Status: dropped`) and the JSON keys (`*_deferred`, `i_dropped`) are unchanged. A layer row and the top row show `total (own)` in the Changes
  columns. A list of the open, accepted and deferred changes follows the table. **`STATUS.md` must be regenerated**
  (`dq-design build --markdown`) after upgrading, or `status-stale` fires.
- The JSON output (still format 1, keys only added): the `c_*` counters in every `counts`, `own_changes` on the root and
  each layer, and a top-level `changes` list.
- The HTML overview opens its links to design, implementation and change files in a new tab, so the overview stays
  open. No finding kind or subject changed.
- **A runtime dependency: `markdown-it-py`** (`>=3,<5`). A project that pins dq-design gets it from pip with the pin;
  nothing needs adding to its own requirements.
- `build` renders every Markdown file of the docs folder to HTML next to the overview (`design-overview.files/`), and
  the page's links open those pages. In the overview every id the docs define is a link that opens its file's page at
  the id's definition, highlighted. A page is rewritten only when its source file or dq-design's renderer changed, and
  one whose source is gone is removed. No finding kind or subject changed.
- The HTML overview's blocker rankings ("Decide next" and the list below it) no longer have a "Defined at" column; the
  blocker links to its definition. `STATUS.md` and the JSON are unchanged. No finding kind or subject changed.
- **A Python `def` is a test only when its name matches `[source] python_tests`** (new setting, glob patterns, default
  `["test_*"]`); it used to be every `def`. A Coverage row whose `pc_d5_*` was met only by a Python function that is
  not named `test_*` now reports `coverage-tests`; set `python_tests` to keep the old matching. The default
  `[source] test_name` rule now allows `test_` before the id (`test_pc_d5_...`), and a Coverage cell's `pc_d5_*` also
  finds such a test, so a `test_pc_d5_...` function that names an unknown or superseded decision is now reported
  (`source-unknown-ref`, `source-superseded-ref`). No finding kind changed.

## 0.2.0 (2026-12-06)

**Upgrading from 0.1.0.** Some defaults no longer carry healthly's values. A project that relied on them sets them in
`dq-design.toml` (or keeps passing the options):

- `[output] baseline = "docs/checks-baseline.txt"` (the default is now `docs/design-baseline.txt`; or `git mv` the file),
  and `html` / `json` if it wants `target/docs-overview.*` (the defaults are `target/design-overview.*`);
- `[approval] bypass_env = "HEALTHLY_ALLOW_APPROVED_EDIT"` (the default is `DQ_DESIGN_ALLOW_APPROVED_EDIT`);
- `[layout] unlisted_dirs = ["tools"]` and `diagram_aliases = ["KS=KE", "KH=KE"]` (both were hard-coded, now empty);
- `[layout] top_level_ignore` if it keeps a file such as `pre-coding-checklist.md` that is no longer skipped by default.

The baseline file is read as before (format 1 or 2). No finding kind was added, removed or renamed, except the new
`coverage-none-reason`, which is off by default.

- Commands: `dq-design build` (the HTML overview, and Markdown or JSON when asked; what a run without a command does,
  so every option of earlier releases keeps working), `check` (the findings only: no page and no Markdown is written),
  `baseline update [--allow-new]` (the same as `--update-baseline`) and `init [--docs DIR]` (a starter `dq-design.toml`
  and a one-subsystem docs tree; it never overwrites a file). Options may come before or after the command.
- The JSON output has `"format": 1` as its first key. A removed or renamed key, or a changed meaning, raises the number;
  an added key does not.
- `.pre-commit-hooks.yaml` (hook `dq-design`, running `dq-design check --strict`) and a GitHub Actions workflow that runs
  the tests on Linux and Windows.
- Message wording: the hints no longer name `python docs/build-overview.py`; they say `python -m dq_design build
  --markdown` and `python -m dq_design baseline update`, and the generated Markdown and the baseline header name
  `python -m dq_design`. A baseline or `STATUS.md` written by an earlier release stays valid (comment and "Generated by"
  lines are not compared). No finding kind or subject changes.

- `docs/conventions.md` documents the conventions the checks enforce (healthly's `IMPLEMENTATION.md`, made
  project-neutral). Wording only: the `item-deviations` message no longer says "rule 2", and the docstrings point at the
  new page. No finding kind or subject changes.

- The policy features are configured, not hard-coded. **A project that relied on the old hard-coded behaviour must now say
  so in `dq-design.toml`** (healthly: `[approval] bypass_env = "HEALTHLY_ALLOW_APPROVED_EDIT"`, `[layout] unlisted_dirs =
  ["tools"]`, `[layout] diagram_aliases = ["KS=KE", "KH=KE"]`):
  - `[approval] bypass_env`: the environment variable that, set to `1`, turns the approval-guard findings into notices.
    The default is now `DQ_DESIGN_ALLOW_APPROVED_EDIT` (it was `HEALTHLY_ALLOW_APPROVED_EDIT`).
  - `[manual]` table: `folder` (default `manual`), `covers_keyword` (default `covers`, the `<!-- covers: ... -->` block),
    `stub_marker` (default `<!-- stub -->`) and `ignore_files` (default `README.md`, `SUMMARY.md`). Defaults keep the
    old behaviour. The wording of the `manual-*` messages no longer cites a healthly decision.
  - `[layout] unlisted_dirs` (default none; was a hard-coded `tools`): folders under the docs whose `design.md` need not
    be in a README table. An entry matches the folder and what is under it.
  - `[layout] diagram_aliases` (default none; was a hard-coded `KS` and `KH` may use the box `KE`): entries `"KS=KE"`
    for the `layer-direction` check.
  No finding kind or subject changes; a project without these settings may see new `folder-unlisted` or
  `layer-direction` findings.

- `[evidence]` table: `extensions` (default `.rs .py .wit .md .sh .ps1`; a backticked token with one of them counts as a
  file path in Evidence and Deliverables, and a `:line` after one is stripped from a message's subjects) and `ignore_dirs`
  (default `target`; paths under these folders are not checked). Defaults keep today's checks. Small change: the `:line`
  stripping used to cover only `.md`, `.rs` and `.py`; it now covers every listed extension, so a baseline entry for a
  `.wit`, `.sh` or `.ps1` position may need `--update-baseline`. No finding kind changes.

- `[source] test_name`: a regex with the named groups `prefix` and `number` that says which decision a test function is
  named after (default: the snake-case rule `pc_d5_...`, built from `[ids]`, so nothing changes without it). One rule for
  the project, for every language. Small widening: a Coverage cell's `name*` is now checked when the name matches the rule
  (before, only the exact shape `pc_d5_*` was), so `pc_d5_start_*` is checked too. No finding kind or subject changes.

- New finding kind `coverage-none-reason`, in a new `[checks]` group `no_code_reason` that is **off by default**. When on,
  a Coverage row that lists no item (`| PX-D3 | none | ... |`) must say `no code: <reason>` in its last column (a
  qualifier may sit before the colon: `no code in KD: ...`), so a decision with no coding effect states why. A project
  that turns it on may need to reword rows or baseline the findings.

- The HTML overview header now shows the date and time it was generated (local time, with the time zone).

- `--name NAME` sets the project name shown in the HTML and Markdown titles and the root row. It defaults to the name of
  the `--root` folder; it used to be the hard-coded text "healthly".
- Baseline format 2. `docs/checks-baseline.txt` now starts with `# dq-design baseline format: 2`, and an entry is the finding's
  kind plus its subjects (for example `coverage-missing PX-D3 docs/platform/example/implementation.md`) instead of the
  whole message, so rewording a message no longer makes a baselined finding look new. A file with no format line is
  format 1 and is still matched the old way; if it has entries, a `notice[baseline-format]` says to run `--update-baseline`,
  which rewrites it as format 2 (adding nothing, so without `--allow-new`). A baseline of a newer format than the tool reads
  is refused (exit 2). An empty or missing baseline needs no change.
- Config file `dq-design.toml` (in the root, or `--config PATH`; `--show-config` prints the effective settings). It
  must start with `schema = 1`; an unknown table or key, a wrong type or an invalid value stops the run with exit 2. The
  tables: `[project]` (name, docs folder, readme file, stale_days), `[layout]` (design and implementation file names,
  history folder, files to skip), `[ids]` (the prefix regex and the letter of each kind: decision, question, research,
  implementation), `[status.decision|question|research|implementation]` (the status words a project writes, each mapped to
  a fixed role; a table replaces the default one), `[output]` (html, markdown, json, baseline) and `[checks]` (the groups
  approval_guard, manual, source, known_gaps, layout, and `disable_kinds`). The command-line options still win.
- Changed defaults (a project that wants the old ones sets them in `[output]`, or passes the options):
  the HTML page is `target/design-overview.html` (was `target/docs-overview.html`), the JSON is
  `target/design-overview.json` (was `target/docs-overview.json`), the baseline is `docs/design-baseline.txt` (was
  `docs/checks-baseline.txt`), and `pre-coding-checklist.md` is no longer in the default list of files to skip.
- Language adapters (the `languages` package, one module per language) for the source scan, and a `[source]` table: `roots` (default `core`, `tools`),
  `skip_dirs` (default `target`, `node_modules`, `.git`) and `languages` (default `rust`, `python`, `wit`; `java` is new
  and off by default: `@Test` methods, `@Disabled` / `@Ignore` with no reason). No finding kind changed. Two small
  fixes: a `#` comment line in Python no longer counts as holding a test (it used to skip only `//` lines), and Rust
  `fn` / Python `def` are no longer both looked for in every file. The `test-ignored` message names the language's own
  spelling (`@Disabled("why")` for Java); the Rust message is unchanged.
- A status word that a project writes differently is translated when read; messages still print the default word of a
  role (for example "superseded"), and a word as written when it is the one at fault.
- No finding kind or message changed.

## 0.1.0

healthly's `build-overview.py`, `impl_checks.py` and `test_checks.py`, unchanged except for `--root`, package imports and
`python -m dq_design`.
