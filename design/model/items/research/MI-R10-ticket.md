# MI-R10 What dq-design can learn from ticket

Findings for `XX-Rn`, gathered on 2026-12-07 from the ticket repository's README, its changelog and agent notes, and
the reference shell script itself (sources at the end). Nothing here is decided: each idea is only a candidate, and
none has become a change. It is an `MI-` item because the overlap is implementation items, their ids and blockers;
ticket has no unit for a decision, a question, a change or a research topic, no approval, and no traceability, so the
`CX-`, `CS-` and `OV-` overlaps are small.

## What ticket is

ticket (command `tk`) describes itself as "the git-backed issue tracker for AI agents", "a full replacement for
beads" without the SQLite file or a background daemon. Its claim is that tickets as small Markdown files let agents
"search them for relevant content without dumping ten thousand character JSONL lines into their context window", and
that an id used as the filename lets an editor jump from an id in `git log` to the ticket. It is written as a portable
Bash script of about 1,000 lines using coreutils, `sed` and `awk` (ripgrep is used when present), with `jq` only for
the `query` plugin; it is inspired by Joe Armstrong's Minimal Viable Program.

- **Licence.** MIT. The README's licence section says MIT and GitHub reports an MIT licence (`TR-D3` would still
  matter if code were copied into the Apache 2.0 package).
- **Maturity.** The repository was created 2026-01-02; GitHub reported 942 stars, 69 forks, 66 commits, and 42 open
  items (14 issues and 28 pull requests) on 2026-12-07, with the last push on 2026-11-09. GitHub shows no published
  release; the CHANGELOG's last dated entry is 0.3.2 (2026-02-03), followed by an Unreleased section that extracts
  four commands into plugins. So it is pre-1.0 and still moving, with a large following for its age.
- **Distribution.** Homebrew through `wedow/tools` and an AUR package, or the script copied into `PATH`. The README's
  requirements are "any POSIX system with bash installed", so there is no Windows build.
- **What adopting it would cost dq-design.** No service, database, build step or network call: the store is files and
  the commands are local. Taking the tool itself would add a third-party CLI dependency (`TR-D13`) and a second item
  store beside the design tree, and on a Windows checkout it needs Git Bash or WSL; that is a cost dq-design's Python
  package does not have. Taking the ideas below costs nothing.

### What it models

- **Units.** One ticket is one Markdown file in `.tickets/`, with a small frontmatter-like header and an H1 title. The
  body may have `## Design`, `## Acceptance Criteria` and `## Notes` sections.
- **Fields.** `id`, `status`, `deps`, `links`, `created`, `type`, `priority`, and optional `assignee`,
  `external-ref`, `parent` and `tags`. The type is a free string (the help suggests `bug|feature|task|epic|chore`);
  priority is 0 to 4 with 2 the default; `assignee` defaults to `git user.name` at creation.
- **Ids.** The directory name gives a prefix (the first letter of each hyphenated segment, or its first three
  characters), and four random lowercase alphanumeric characters follow: `nw-5c46`. The filename is the id. A partial
  id is matched anywhere in the filename, and an ambiguous one is refused. `create` does not check whether the id is
  already taken; the file is written with `>`, so a collision would overwrite.
- **Statuses.** `open`, `in_progress` and `closed`, and nothing else. `status` rejects any other word, but the
  `closed` listing also accepts a stray `done`, so an older vocabulary is tolerated on read and never produced.
- **Dependencies.** `deps` is a plain list of ids meaning "this ticket depends on these"; it has one direction and no
  types. `dep` resolves and refuses a target that does not exist, but an entry added by hand is not re-checked, and
  readiness treats a missing id as not closed, so the ticket is blocked by a ticket that is not there. `dep cycle`
  walks the dependency graph and prints cycles, considering only tickets that are not closed.
- **Links and containment.** `links` is a symmetric pair maintained by `link`/`unlink`, `parent` names one parent, and
  `show` computes the reverse edges (`Blockers`, `Blocking`, `Children`, `Linked`) at display time without writing
  them.
- **Approval and immutability.** Absent. Any field of any ticket, including a closed one, can be rewritten with
  `status`, `dep` or an editor; there is no guarded text and no record of who changed it beyond git.
- **Where the truth lives.** Markdown files in `.tickets/` in the repository, found by walking parent directories like
  `.git/`, with `TICKETS_DIR` as an override. No database, no git ref, no SaaS.
- **Absent.** No unit for a decision, a question, a change or a research topic; no approval; no evidence field; no
  link from code or tests to a ticket; no overview beyond terminal listings; no whole-store validation.

### How an agent uses it

- **Setup.** One line in `CLAUDE.md` or `AGENTS.md` points the agent at `tk help`; the README says Claude Opus "picks
  it up naturally from there" and that other models may need more. There is no MCP server in the core: the agent's
  interface is the CLI and the files.
- **Finding work.** `tk ready` lists open and in-progress tickets whose dependencies are all closed, sorted by priority
  then id; `tk blocked` lists the rest with the unresolved ids; both filter by assignee and tag. `tk ls` hides closed
  tickets and limits output, and `tk closed --limit=N` lists recently closed ones by file mtime.
- **Claiming.** Nothing. `tk start` sets `in_progress` and that is all: there is no lock, lease, owner check or atomic
  claim, and the default assignee is never enforced, so two sessions can take the same ticket.
- **Recording what it found.** `tk add-note <id>` appends a timestamped paragraph under `## Notes` at the end of the
  file; notes can come from an argument or stdin. The body is left alone and nothing validates the notes.
- **Finishing.** `tk close` sets `closed`; the file stays where it is, so old tickets accumulate and only the listings
  keep them out of the way. `create` prints the id so an agent can name it in the commit message, but nothing checks
  that a commit names one.
- **Context cost.** One command's output, or one file read for `show`; `tk help` is the whole reference. The `query`
  plugin turns the store into JSON lines with `jq`, and `migrate-beads` imports a Beads `.beads/issues.jsonl`.

### What it checks, and how

Almost nothing over the store. Link integrity is checked only at write time by the commands that resolve ids (`dep`,
`undep`, `link`, `unlink` and `create --parent`), never in a pass over the files; `dep cycle` reports dependency
cycles among open tickets and returns success, so a cycle is information, not a failure. Nothing checks dangling
dependencies, duplicate ids (there are no sequential ids to leave gaps), a status that does not parse, or the
agreement of `parent` and `children`. The text of a ticket is never guarded. Enforcement is a convention: the person
or agent chooses to run a command, the tool's own CI runs its Behave tests, and there is no hook or CI step for a
ticket store.

## Where it overlaps dq-design

| Concern | ticket | dq-design |
|---|---|---|
| Unit of work | one Markdown file per ticket in `.tickets/`; an epic is a type, not a unit | implementation item (`XX-In`); also decisions, questions, research and changes (`MI-D2`) |
| Why the work exists | not modelled beyond the body, tags and links | the design: changes, decisions and questions (`MI-D6`) |
| Ids | directory prefix + four random `[a-z0-9]` characters; the filename is the id; partial matching | subsystem prefix + sequential number, never renumbered or reused (`MI-D2`) |
| Statuses | `open`, `in_progress`, `closed` only | todo, blocked, in progress, done, dropped (`MI-D4`); one role word per kind (`MI-D3`) |
| Blockers | a flat `deps` list, one direction, readiness computed at read time | hand-kept `Blocked By` with `Depends on items` as the permanent record (`MI-D4`) |
| Ready work | `tk ready` and `tk blocked`, computed from the files | a `grep` over `Summary:` lines (documented in CLAUDE.md) |
| Work in progress | `## Notes`, timestamped append-only entries | `Evidence` once done; section names fixed (`MI-D5`) |
| Containment | `parent` field, children derived in `show` | subsystem folders (`MI-D1`); a change's `Spawned:` (`MI-D10`) |
| Storage | Markdown with a single-line header block in the repository, found by walking parents | Markdown in the repository, reviewed in diffs (`MI-D1`) |
| Checks | none over the store; `dep cycle` reports and succeeds | cross-file findings, cycles and dangling refs in `check --strict` (`CX-D1`), ratcheted (`CR-D2`) |
| Traceability from code and tests | none | decision ids in source and tests (`CS-D8`) |
| Overview | `ls`, `ready`, `blocked`, `dep tree`, `show` | `STATUS.md`, HTML and JSON (`OV-D1`) |
| Changes | none | changes with `Spawned:` and `Outcome:` (`MI-D6`, `MI-D9`) |

The difference that matters most: ticket tracks *the work and nothing else*, and does it with almost no mechanism;
dq-design tracks *why the work exists* and checks that the work, the code and the decisions agree. ticket has no
decision, so it has no approval row here at all. Its overlap is the implementation-item half, and there dq-design is
far ahead on checks and far behind on keeping a single item cheap to read.

## What dq-design could learn

Roughly in order of how well each fits dq-design as it is.

1. **An append-only notes log on an item.** ticket's `add-note` appends a timestamped entry under `## Notes`, separate
   from the body, and nothing validates it. In dq-design an item has `Evidence` only when it is done, so findings made
   halfway through ("this seam is wrong", "the test needs a fixture") go into `design.md` or are lost until the
   Evidence is written. A short notes section would touch the item fields and section names (`MI-D4`, `MI-D5`) and
   would need a schema or a check to keep it from becoming a second status; it is a change. It is the best fit here
   because the gap is real and the idea is small, and the sibling readings of Beads and tisket reached it from other
   directions.

2. **One file per unit, named by the id.** ticket's headline benefit: an agent reads the one ticket it is working on
   instead of a file holding every ticket, `git log` names an id that an editor can follow, and the store cannot grow
   into one huge file. dq-design keeps a subsystem's items as headings in `implementation.md` (`MI-D1`, `MI-D5`), so
   an agent that needs one item's Evidence reads every item in the subsystem. Moving items to `<id>.md` files would
   be a new decision about the docs layout, superseding part of `MI-D4`/`MI-D5`; the cost is that a subsystem stops
   reading as one document, the Coverage table spans files, and the `Summary:` grep in CLAUDE.md becomes a find over
   files. It fits the agent-context goal, less well the "design is a reviewed document" goal, so it is worth a
   decision only if the item files are genuinely large.

3. **A recently finished list instead of the whole done history.** `tk closed` sorts by file mtime and defaults to 20,
   which is exactly what an agent needs at the start of a session: what changed since I was last here. dq-design's
   overview shows every done item forever, and `history/` is registered but not counted (`MI-D1`). A "recently
   finished" block on the overview (`OV-D1`), using the git times the status checks already read, is display only and
   needs no new data. It overlaps the compaction idea in the Beads reading; ticket's contribution is that a limit and
   a time order are enough, without deleting anything.

4. **Inverse relations derived at display time.** `tk show` synthesizes `Blocking`, `Children` and `Linked` from the
   one-directional fields and never writes them back. dq-design already derives the reverse of `Spawned:`, but a
   reader asking "what does this decision unblock" has no view. A derived list on the item or decision page
   (`OV-D1`) would answer it without a field, a check or a setting; the mechanism to copy is "one stored direction,
   the other computed", not any particular command.

5. **One optional external reference on a change.** `--external-ref` stores the ticket's home in another tracker
   (`gh-123`, `JIRA-456`) without importing anything. `MI-D6` already says a change can be a tracker ticket, and
   `MI-Q1`/`MI-Q2` are open about import; a single field recording where a change came from would let a later sync
   find its counterpart, and nothing else would depend on it. Low fit while import is deferred, and a change would
   have to decide whether an unrecognised reference is a finding.

## What does not fit

- **A frontmatter header as the field syntax.** dq-design's items are prose with fixed single-line fields (`MI-D4`,
  `MI-D5`) that the checks and the `grep` recipes read; a header would be a second grammar. ticket's is not even real
  YAML: `sed` and `awk` read single-line `key: value` lines, so a value with a colon or a line break misbehaves.
- **Random prefix ids.** `nw-5c46` exists to let two sessions create tickets at once, at the cost of ids people can
  say and of any notion of gaps. `MI-D2`'s sequential ids are worth keeping, and a duplicate after a merge is already
  a problem.
- **Priorities, types, tags and assignees.** dq-design orders work by dependency and by the design; a `P0` to `P4`
  field was already rejected in the Beads and Task Master readings, and an assignee with no claim or check is
  decoration.
- **No validation of the store.** ticket's whole design is that there is nothing to validate; dq-design's second half
  is the checks, and a tool that cannot fail a build would be a step backwards.
- **Creating the store implicitly.** `tk create` makes `.tickets/` in the current directory; dq-design's `init` is
  explicit and never overwrites a file (`TC-D3`), which is the right choice for a docs tree that people edit.
- **The plugin system.** Any executable named `tk-<cmd>` in `PATH` is run for that command. It keeps the script small,
  but it is a code-execution surface and an installation-order puzzle that dq-design does not need for a fixed
  command set (`TC-D59`).
- **The symmetric `links` field.** A relationship stored in both files has to be kept in step by the CLI; dq-design's
  cross-references are prose, and `MI-D10` keeps change links on the change itself.
- **`migrate-beads`.** A migration from another tracker's JSONL has no meaning for a project that never used it; the
  import questions are `MI-Q1`/`MI-Q2`, and they are about tickets becoming changes, not about copying a store.

## Not verified

- The packaged version. GitHub shows no published release and the CHANGELOG's last dated entry is 0.3.2, with an
  Unreleased section after it; what Homebrew and AUR install was not read.
- The plugin sources (`plugins/ticket-query`, `ticket-ls`, `ticket-edit`, `ticket-migrate-beads`) were not read; their
  behaviour comes from the README and the changelog.
- That a `create` id collision overwrites the existing file is read from the script (`> "$file"`), not tried.
- That `dep cycle` exits 0 when it finds a cycle is inferred from the script (the last command is `awk`), not run.
- That a hand-added `deps` entry naming a missing file blocks its ticket forever is read from `ready`'s and
  `blocked`'s `statuses[dep] != "closed"` test, not tried.
- Which implementations are ports. `kardianos/ticket` (Go), `threez/tkx` (Crystal), `Xymist/tkrs` (Rust) and
  `radutopala/ticket` describe themselves as ports of `wedow/ticket`; `ticket-rs` (docs.ticket-rs.io) and `h2oai/tk`
  were not read and may be unrelated projects with the same name. Only `wedow/ticket`'s script was read, as the
  original.
- The maturity counts (942 stars, 69 forks, 66 commits, 42 open items, last push 2026-11-09) are as GitHub reported
  them on 2026-12-07.
- The repository has no manual beyond the README, `CLAUDE.md` and `CHANGELOG.md`, so the behaviour above is the
  script's, not a specification's; where the README and the script differ, the script was used.

## Sources

- https://github.com/wedow/ticket (README, repository page, licence, stars and open-item counts), read on 2026-12-07
- https://api.github.com/repos/wedow/ticket (created date, last push, counts, licence), read on 2026-12-07
- `ticket` (the Bash reference implementation, `master`), `README.md`, `CLAUDE.md` and `CHANGELOG.md`, read on
  2026-12-07
- Search-result snippets of `kardianos/ticket`, `threez/tkx`, `Xymist/tkrs`, `radutopala/ticket` and
  https://deepwiki.com/kardianos/ticket, used only to confirm which implementation is the original and not for
  detail, on 2026-12-07
