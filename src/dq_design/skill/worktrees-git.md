## The worktree and the child

- **Make** the one worktree from your branch with `git worktree add -b <branch> <folder> HEAD`, with the branch named as
  the one worktree is (for the first id, unless the user named another) and a folder outside your working tree, such as
  `../<repository>-<branch>`. It holds only committed files.
- **Start the child by hand:** you cannot start a session in it yourself. Tell the user the command that starts one, such
  as `cd <folder>` and then the command of the agent you are (the same kind of agent), and give them the child's task
  to paste as its first message. Then wait for the user to say that the child has finished.
- **Questions:** the user works in the child's session, so its questions reach the user there. When the user brings one
  to you, answer from the design or put it to the user, naming the id.
- **The report:** the child's final message carries the report of `end-work`. Read the result in the worktree (`git
  -C <folder> log` and `git -C <folder> status`) and ask the user for what the message said.
- **Resume** after a gap: the user starts a new session in the same folder, with the answers.
- **Clean up**, after the merge: `git worktree remove <folder>`, then `git branch -d <branch>`.
