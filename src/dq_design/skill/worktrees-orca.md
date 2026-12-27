## The worktree and the child

You are running under Orca, so Orca makes the worktree and runs the child. `ORCA` below is the Orca command line.
Load the `orchestration` skill (`ORCA skills get orchestration`) before starting the child, and the `orca-cli` skill
(`ORCA skills get orca-cli`) before removing the worktree.

- **Make and start** in one step. Write the child's task to a file (with your file tool, not a shell heredoc), then run
  `ORCA orchestration worker-start --environment local --worktree new-child --name <worktree name> --agent <agent>
  --spec-file <path>`, where `<agent>` is the same kind of agent as you are and `<worktree name>` is the one worktree's
  name (the first id, unless the user named another). Do not use `ORCA worktree create` with a prompt: nothing comes
  back from it.
- **Wait:** run `dq-design notify --skip-end`, then end your turn; Orca wakes you when the child asks or finishes.
  Never poll.
- **Questions:** the child asks with `ORCA orchestration ask` and ends its turn. Once the user has answered, reply with
  `ORCA orchestration reply --id <message_id> --body-file <path>`, run `dq-design notify --skip-end`, and end your turn.
- **Report:** the child reports with `worker_done`, which carries the report of `end-work`, as its dispatch tells it to.
- **Resume** after a gap: start the new child with `--worktree <selector of that worktree>` instead of `new-child`.
- **Clean up**, after the merge: release the child (`ORCA orchestration worker-release`), remove its worktree with its
  exact selector (`ORCA worktree rm --worktree <selector>`, never `active`), then delete its branch (`git branch -d
  <branch>`).
