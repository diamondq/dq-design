# P-C51 Notify the user when an agent is waiting for them

Summary: P-C51 Status: open Scope: project Desc: A `dq-design notify` command sends a message to the developer's own Apprise targets, and agents use it when they need the user.

- *Created:* 2026-12-13
- *Spawned:* `TC-R2`

An agent that needs an answer waits until the user happens to look. Add a command, `dq-design notify`, that sends a
message to the developer through [Apprise](https://github.com/caronc/apprise), and have the implement workflow
(`dq-design skill --implement`) get a notification sent when the user does not answer within 60 seconds of being asked.

## The command

- `dq-design.toml` lists Apprise URLs, and each gets the message. The list usually sits in `dq-design.local.toml`
  (`MC-D8`), since it belongs to one developer. The developer to notify is whoever's URLs are configured; there is no
  registration step.
- With no URLs configured it says so and exits 0, so a workflow can always call it. With URLs configured but Apprise not
  installed, or a send that fails, it reports an error, and the agent carries on.

## Agreed with the user (2026-12-13), to be recorded as decisions when accepted

- Apprise is an optional extra (`dq-design[notify]`), imported only by `notify`. It was about 26 MB installed with its
  dependencies (Apprise 2.4.0, on Windows), and `TR-D13` allows one runtime dependency, so this needs a new decision.
- The URLs hold tokens: `--show-config` masks them, and a URL in the committed `dq-design.toml` is a finding.
- A message always names the id of the item of interest. It goes through a third-party service, so it carries the
  project name, the id and a short summary of what is needed, never code or file contents.

## When to send

The user is more interested in an agent's own hook than in a delayed send. A delayed send would be
`dq-design notify --delay 60`, started in the background before asking and stopped on the answer. An agent cannot start
one before a permission prompt. `TC-R2` finds out what the hooks of Claude Code, Antigravity and OpenCode can do.

A git worktree does not have `dq-design.local.toml`, so notifications there depend on `P-C52`.

## Questions to settle when accepted

1. Is the notification sent by the agent's hook, by a delayed send, or by the hook where the agent has a suitable one
   and a delayed send elsewhere? Depends on `TC-R2`.
2. Is a notification also sent, with no delay, when an implement run finishes or stops (for example when a commit fails
   because the user is not there to give a passphrase)? Proposed: yes.
3. Which id does a message name when the agent is not asking about one item, such as the question about committing?
   Proposed: the run's target.
