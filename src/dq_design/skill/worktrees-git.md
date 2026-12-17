## Worktrees

- **Make** one for each item from your branch: `git worktree add -b <branch> <folder> HEAD`, with a folder outside your
  working tree, such as `../<repository>-<item id>`. It holds only committed files, so set up there what the tests need
  and git does not track, such as a virtual environment.
- **Give** it to a subagent, told to work in that folder. If you have no subagents, do the items in the worktrees
  yourself, one at a time, following the task that `start-work` prints.
- **Questions:** a subagent returns its question or pending ids to you. Once the user has answered, give a new subagent
  the answers and the same folder.
- **Clean up**, after the review: `git worktree remove <folder>`, then `git branch -d <branch>`, for each child.
