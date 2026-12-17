# P-C80 Claim an item through a git ref, so two sessions on two machines do not take the same one

Summary: P-C80 Status: done Scope: TC Desc: an explicit `claim` command takes an item by pushing a ref named after it, the remote refuses a second claim, and `ready` reads the claims so it reports the item as held and `--next` skips it.

- *Created:* 2026-12-16
- *Spawned:* `TC-D84`, `TC-I69`, `TC-I70`, `TC-I71`
- *Outcome:* `claim` and `release` take and drop an item through a git ref, `ready` marks a held item and `--next` skips it, and `check --claims` reports stale and finished claims, as `TC-D84` decides (`TC-I69`, `TC-I70`, `TC-I71`).

Raised by the user on 2026-12-16, while reading `MI-R1` (Beads): its atomic claim and lease answer a problem dq-design
has not handled. `in progress` says nothing about who. Two agent sessions, or two developers on two computers, run
`ready --next`, get the same item and both start it; they find out at merge time, if at all.

What exists today. `implement-worktrees.md` is safe within one run: its parent picks the ids and hands one to each
child, so there is one dispatcher. `ready --worktrees` (`MI-D18`) marks an item that is `in progress` in a sibling
local worktree, so independent sessions on one machine can see each other's work, but only on one machine, and only
once the status has been written. Nothing helps two people on two computers. `P-C19` ("What does not fit") rejected
assignee, claim, lease and lock (`MI-R1` idea 4, `MI-R4` idea 1, `MI-R11` ideas 1 and 2, `MI-R14` idea 3, `MI-R15`
idea 2), because a field in a file is visible to others only after a merge, so it cannot be atomic. It allowed the query
to *report* who holds an item, which became `--worktrees`. This change takes the one part of the idea that git can do
atomically, and works across machines.

The idea. Git refuses to create a ref on the remote that already exists unless the push is forced, and when two people
push the same new ref at once the server accepts one and rejects the other. That is a first-claim-wins with no database
and no second process. `MI-R1` already keeps its data in a custom remote ref (`refs/dolt/data`), so a ref outside
`refs/heads` is not new ground.

Proposed as first drafted (the answers below and `TC-D84` are what was decided, and they replace the parts of this
list that differ: a switch `[claims] enabled` (default on) turns the feature and every text about it off, the remote, the ref namespace and the age are settings, a holder who claims again renews the claim, and `check --claims`
reports the stale and finished claims):

- **`dq-design claim <id>`** pushes a ref `refs/dq-design/claims/<id>` to the remote. The ref points at a commit made
  with `git commit-tree` on the empty tree, so the claim does not touch the working tree, the index or the current
  branch, and two claims never share history (the second push cannot be a fast-forward of the first). The commit
  message holds who (the git user name, never an email address) and the branch or worktree name. The command checks that the
  item exists and is not `done` or `dropped`. A rejected push prints who holds it and since when, and exits 1.
- **`dq-design release <id>`** deletes the ref, and refuses a ref that someone else holds unless `--force`, which is
  also how a stale claim is reclaimed.
- **`ready` reads the claims** with one `git ls-remote origin 'refs/dq-design/claims/*'`. A held item is marked
  `held by <who> since <date>` in the text and in `--json`, and `--next` skips it (one that is held by the caller's own
  name is not skipped). It writes nothing. With no network, or no remote, it works as today and says it could not
  check, once.
- **A lease is an age.** A claim older than a number of days is reported as stale and may be reclaimed with `release
  --force`. There is no heartbeat, and no clock beyond the commit date.
- **A claim is optional.** A project, or a session, that never runs `claim` sees nothing change. It is cooperative: it
  stops an accidental collision, not a person who ignores it.
- **One mechanism covers local worktrees too.** Worktrees of one repository share its refs and push to the same
  remote, so the claim covers them, and `ready` need not read other worktrees' files.
- The guides (`implement`, `implement --worktrees`, `docs/`) tell an agent to `claim` a change, research topic or
  implementation item before it starts on it, and to `release` it when it is done. In a worktree run the parent claims
  for each child and releases after merging the child's branch.

What changes in the design. `TC-D2` says only that `check` writes nothing, so it stands: `check` stays read-only and
makes no network call. The command list (`TC-D59`) gains `claim` and `release`, the first commands that write to a
remote. `ready`'s output and JSON key set change (`TC-D17`, `TC-D25`, `OV-D2`), so there are decisions modifying them
and a `CHANGELOG.md` entry (`TR-D5`). `TC-D26` (resilient git calls) applies to the new git calls.

Things to verify before any of it is decided (a research topic is the way to do it):

- That a push of a second, unrelated commit to an existing ref outside `refs/heads` is refused without `--force`, on a
  bare repository and on the remote this project and healthly use (GitHub). Some hosts or branch protections may
  refuse a custom namespace.
- That `git commit-tree` makes the claim without a GPG passphrase prompt. The user's commits are signed, and a claim
  that asks for a passphrase on every run would be useless to an agent; `-c commit.gpgsign=false` is the likely answer.
- What `ls-remote` costs on a slow connection, and whether `ready` may wait for it (a short timeout, then carry on).

## Questions to settle when accepted

1. *(done; by TC-D84)* Which ids may be claimed: implementation items only, or also changes and goals (an agent
   takes a whole change)? (Answered 2026-12-16: implementation items, changes, research topics and goals; the `implement` guides tell an agent to claim the change, research topic or implementation item it starts on.)
2. *(done; by TC-D84)* Where do the commands read the remote from: always `origin`, a `--remote` option, or a
   `dq-design.toml` setting? (Answered 2026-12-16: a setting, `[claims] remote`, default `origin`. The user added that
   the ref namespace is a setting too, `[claims] namespace`, default `dq-design/claims`.)
3. *(done; by TC-D84)* Does `ready` read the claims by default whenever a remote exists, or only with an option such
   as `--claims`? (Answered 2026-12-16: by default, with a short timeout, and `--no-claims` turns it off.)
4. *(done; by TC-D84)* How old is stale, and is it a fixed number of days or a setting? (Answered 2026-12-16: a
   setting, `[claims] stale_days`, default 2; a holder who claims again renews the claim and so restarts the age. The
   same holder is the same git user name and worktree folder.)
5. *(done; by TC-D84)* Which findings, and where? (Answered 2026-12-16: in `ready` as notes, and in `check` and
   `build` only with `--claims`, as `claim-stale` and `claim-finished`; without the option they make no network call.)
6. *(done; by TC-D84)* With no remote at all, is the claim a local ref in the same namespace, or unavailable?
   (Answered 2026-12-16: a local ref in the same namespace, shared by the worktrees.)
7. *(done; by TC-D84)* Does `show <id>` say who holds the item, or only `ready`? (Answered 2026-12-16: only `ready`.)
8. *(done; by TC-D84)* Is the claim released only by a person or an agent running `release`, or also by the tool when
   it sees the item `done`? (Answered 2026-12-16: only `release`; `ready` notes a claim on a finished item.)
