# P-C52 Copy listed git-ignored files into a new worktree

Summary: P-C52 Status: done Scope: TC Desc: A new worktree gets the git-ignored files that the project lists, copied from the main checkout.

- *Created:* 2026-12-13
- *Spawned:* `MC-D9`, `TC-D50`, `TC-D51`, `TC-I41`
- *Outcome:* `dq-design worktree-setup` copies `dq-design.local.toml` and the ignored files of `[worktree] copy`
  from the main checkout into a new worktree, and the worktree variant of the implement workflow tells each child to
  run it first.

A git worktree holds only what git tracks, so settings of one machine such as `dq-design.local.toml` (`MC-D8`) are
missing in it. `P-C51` would then send no notifications from a worktree.

- A new list in `dq-design.toml` names the git-ignored files to copy.
- A command copies them from the main checkout into the worktree, perhaps `dq-design init --worktree <main root>`.
- The instructions to a worktree agent (`dq-design skill --implement --worktrees`) tell it to run that command first.

A relative `[projects]` `path` in a copied `dq-design.local.toml` is relative to the project root (`MC-D8`), so it can
point somewhere else from a worktree.

## Questions to settle when accepted

1. *(settled by TC-D50)* Is it an option of `init` or a command of its own? `init` is a loop of questions that writes only when an AI agent
   runs it (`TC-D31`, `TC-D32`). Proposed: a command of its own.
2. *(settled by TC-D50)* Must the main root be given? Proposed: it is optional, and git's list of worktrees supplies it.
3. *(settled by TC-D50)* Is `dq-design.local.toml` copied without being listed? Proposed: yes.
4. *(settled by TC-D50)* What happens to a file that already exists in the worktree? Proposed: it is kept, and the command says so.
5. *(settled by MC-D9)* May an entry be a folder or a pattern, and what happens when it matches nothing? Proposed: files and patterns inside
   the repository; an entry that matches nothing is reported and does not fail the command.
6. *(settled by TC-D50)* What happens to a relative `[projects]` `path` in the copied local file?
