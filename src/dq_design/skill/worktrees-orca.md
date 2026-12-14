## Worktrees

You are running under Orca, so Orca makes the worktrees and runs the children. `ORCA` below is the Orca command line.
Load the `orchestration` skill (`ORCA skills get orchestration`) before starting a child, and the `orca-cli` skill
(`ORCA skills get orca-cli`) before removing a worktree.

- **Make and give** in one step. Write each child's task to its own file (with your file tool, not a shell heredoc),
  then run `ORCA orchestration worker-start --environment local --worktree new-child --name <short-name> --agent <agent>
  --spec-file <path>`, where `<agent>` is the same kind of agent as you are. Do not use `ORCA worktree create` with a
  prompt: nothing comes back from it. Start parallel children in one batch, as the `orchestration` skill says.
- **Wait:** run `dq-design notify --skip-end`, then end your turn; Orca wakes you when a child asks or finishes.
  Never poll.
- **Questions:** a child asks with `ORCA orchestration ask` and ends its turn. Once the user has answered, reply with
  `ORCA orchestration reply --id <message_id> --body-file <path>`, run `dq-design notify --skip-end`, and end your turn.
- **Report:** a child reports with `worker_done`, as its dispatch tells it to.
- **Resume** after a gap: start the new child with `--worktree <selector of that worktree>` instead of `new-child`.
- **Clean up**, after the review: release each child (`ORCA orchestration worker-release`), remove its worktree
  (`ORCA worktree rm --worktree <selector>`), then delete its branch (`git branch -d <branch>`).
