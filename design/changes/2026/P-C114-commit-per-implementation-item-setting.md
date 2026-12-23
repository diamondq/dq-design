# P-C114 A setting makes the agent commit before and after each implementation item

Summary: P-C114 Status: done Scope: TC Desc: A boolean `commit_per_implementation_item` in `dq-design.toml`, off by default, makes the agent commit a clean starting point before each implementation item and commit after each one, without asking, and the returned guidance says so.

- *Created:* 2026-12-23
- *Spawned:* TC-D106, TC-I102
- *Outcome:* `TC-D106`, `TC-I102`: the boolean `[work] commit_per_implementation_item` (off by default) makes `start-work` start with the answer yes and never ask, commits the related dirty files before each item (before each child worktree in a worktree run), stops on an unrelated dirty file, and commits after each item; `--commit no` wins for a run; the guides and the `start-work` and `end-work` output describe it; the acceptance step is unchanged; `CHANGELOG.md` has the entry.

Raised by the user on 2026-12-23. The default stays what it is today: the agent never commits on its own, and the
implement guides ask once per run whether to commit after each item. A very common pattern is to make sure the working
set is clean before starting an implementation item (committing it if necessary) and to commit after each item is
complete. A setting turns that pattern on, so the question is not asked and the guidance says what to do.

What the user settled before recording this change:

- One boolean setting, named `commit_per_implementation_item`, off by default. The name says "implementation item" on
  purpose: "item" alone is the generic word for a change, decision, research topic, question, goal and implementation
  item, and the setting concerns only implementation items.
- It enables that pattern only. It does not allow automatic commits in any other situation.
- When on, the returned prose, the skill guides and the start-work and end-work output change to describe the pattern.
- Dirty working set before an item: commit it only when it is clearly related to the run; otherwise stop and ask the
  user.
- It affects `implement`, `implement --worktrees`, the generic skill guide text, and the change acceptance step in
  `decisions.md` (whether to commit an accepted but not implemented change).
- The agent writes the commit messages without asking, as it does today after a yes.

## Questions to settle when accepted

1. *(done; by TC-D106)* Which `dq-design.toml` section holds the setting, and does `--show-config` and the config
   validation list it? Answer: a new `[work]` section; yes, both list it.
2. *(done; by TC-D106)* How does the setting interact with `start-work --commit yes|no`? Does an explicit flag
   override the setting? Answer: the setting is the default and an explicit flag overrides it for that run.
3. *(done; by TC-D106)* What counts as "clearly related" for a dirty working set: files under the design folder, files
   the run's target names, or something else? Answer: files under the design folder and files the target names in
   `Deliverables` or `Evidence`; anything else stops the run.
4. *(done; by TC-D106)* In a worktree run, is the clean starting point checked in the parent only, or in each child
   worktree too? Answer: in the parent, before each child worktree is created.
5. *(done; by TC-D106)* For the change acceptance step, does "commit the acceptance" become automatic when the setting
   is on, even though the change is not being implemented? Answer: no, the agent still asks.
