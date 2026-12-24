# P-C119 Allocate new ids through a git ref, so parallel worktrees do not reuse a number

Summary: P-C119 Status: done Scope: TC Desc: a `next-id` command picks the next free number from the checked-out tree and reserves it with a never-released git ref, retrying on a refusal, so two worktrees or machines never give the same number to two new records.

- *Created:* 2026-12-23
- *Spawned:* `TC-D112`, `TC-I109`, `TC-I110`, `TC-I111`
- *Outcome:* `dq-design next-id <series>` reserves the next number with a never-released ref in the `[ids]` namespace
  (`TC-D112`). `TC-I109` added the `[ids]` table (`enabled`, `remote`, `namespace`), `TC-I110` the command (`ids.py`,
  retry on refusal, no remote, switched off), `TC-I111` the guide and docs wording and the `CHANGELOG.md` entry.

Raised by the user on 2026-12-23. Every new record (change, goal, decision, question, research topic, implementation
item) gets the next number in its series. Today the AI finds that number with a series of shell commands over the
checked-out files, which is slow, and which two worktrees (or two machines) running at once answer the same way. The
duplicate is found at merge time, where `implement-worktrees.md` says to renumber the later record by hand, in its file
name, its `Summary:` line and every reference the branch added. That is the error-prone merge this change removes.

What exists. `claims.py` (`TC-D84`) already gives first-claim-wins across worktrees and machines: a ref
`refs/<namespace>/<id>` on a parentless commit, pushed without force, so git accepts one of two simultaneous pushes. With
no remote the ref is local and the worktrees of the repository share it. `claim` needs the id to exist in the model, and
`release` deletes the ref, so the claim cannot be reused as it is for a number that does not exist yet.

The proposal.

- **`dq-design next-id <series>`** (a series is a prefix and kind letter such as `TC-D`, `TC-I` or `P-C`) takes the
  highest number of that series in the checked-out tree and adds one, as the AI does today. It then reserves the
  candidate: it makes the commit as `claim` does and pushes `refs/<ids-namespace>/<id>` without force (a local
  `update-ref` with an empty old value when there is no remote). If git refuses, someone took that number: add one and
  try again. It prints the id it reserved. The scan covers only the working tree, not the other branches: the reservation
  is what catches a number taken elsewhere, and a refusal is rare, so the usual cost is one push.
- **One read to skip ahead.** Before the first push the command may read the reservations of the series with one
  `ls-remote` (the claims code already does this for `ready`) and start above the highest one, so a worktree far behind
  does not retry many times. This is an optimisation, and the push is still the arbiter.
- **A reservation is never released.** It is a separate namespace from the claims because `release` deletes a claim (as
  `TC-D84` (3) decides), and a number whose branch is not yet merged must stay taken. A cancelled or failed worktree
  therefore leaves a gap. A gap is accepted: ids are identifiers, not counts, and superseded and archived records already
  leave holes in every series.
- **No pruning for now.** Deleting the reservations of numbers that the default branch already contains would keep the
  namespace small, but correctness does not need it, and it has rules of its own (which branch is the default, when it is
  safe). It is left for a later change.
- **The AI uses the command.** The guide, the `implement` guides and `docs/` say to call `next-id` for a new record
  instead of scanning for the number, and the renumbering step in `implement-worktrees.md` becomes the fallback for a
  project that has switched this off.
- **Settings of its own.** An `[ids]` table in `dq-design.toml` has `enabled`, `remote` and `namespace`, validated in
  `config.py` as `[claims]` is. `enabled = false` turns the feature off, and the texts about it are then left out
  (compare `TC-D84` (10)). The claims and the reservations can be switched on or off, and pointed at a remote,
  independently.

What changes in the design. The command list (`TC-D59`) gains `next-id`. It is the second command that writes to a
remote, so `TC-D84` (1) to (4) are the model: the same remote setting, the same signing-off commit, the same timeouts
(`TC-D26`). A new `[ids]` settings table names the remote and the namespace. `CHANGELOG.md` notes the command
(`TR-D5`). A decision records the rule, and implementation items cover the command, the guides, and the tests, including
two worktrees allocating at once and a repository with no remote.

Limits worth stating. The reservation protects only a project whose sessions call `next-id`: a record numbered by hand
still collides. The safety net exists already: `check` reports an id defined twice as a problem for changes, goals,
decisions, questions, research topics and implementation items (`model/build.py`, `model/docs.py`, `model/impl.py`), so
this change adds no finding for it.

## Questions to settle when accepted

1. *(done; by TC-D112)* Should the reservation live in its own namespace and setting (`[ids]`), or share `[claims]`, so the one switch and one
   remote setting cover both? (Answered 2026-12-23: a table of its own, `[ids]`, with its own `enabled`, `remote` and
   `namespace`.)
2. *(done; by TC-D112)* Should `next-id` skip ahead with one `ls-remote` before the first push, or only try the tree's number and retry?
   (Answered 2026-12-23: skip ahead with one read of the reservations, and keep the retry as the arbiter.)
3. *(done; by TC-D112)* Is pruning the reservations that the default branch already holds wanted now, or left for later? (Answered
   2026-12-23: left for later.)
4. *(done; by TC-D112)* Does the command only print the id, or also create the file or the `###` heading with its `Summary:` line? (Answered
   2026-12-23: print only.)
5. *(done; by TC-D112)* Does `check` already report an id defined twice, and if not, is a new finding for it part of this change? (Answered
   2026-12-23: it already does, for every kind, and nothing more is added.)
