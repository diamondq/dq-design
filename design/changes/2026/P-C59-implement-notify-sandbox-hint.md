# P-C59 Note command sandbox for `notify` in `skill --implement` under Antigravity

Summary: P-C59 Status: accepted Scope: TC Desc: When `dq-design skill --implement` runs under the Antigravity agent, include guidance to retry `dq-design notify` outside the command sandbox if network access is blocked.

- *Created:* 2026-12-14
- *Spawned:* `TC-D61`, `TC-I49`
- *Outcome:*

In `src/dq_design/skill/implement.md`, the "Reaching the user" section currently says:

> `notify` is safe to call when no URL is configured. If it fails, carry on.

When the Antigravity agent runs commands in its default sandbox, outbound network access is blocked, so `dq-design notify` fails with a send error against configured URLs. Because the guide only says "If it fails, carry on", the agent can treat the sandboxed network failure as non-fatal and skip retrying `notify` outside the sandbox (unlike `git add` / `git commit`, which it retries when the sandbox blocks `.git/index.lock`).

When `dq-design skill --implement` detects that the Antigravity agent is running (via `ANTIGRAVITY_AGENT` / `agents.py`), the rendered implement output should note that `dq-design notify` requires outbound network access and should be retried outside the command sandbox if blocked, only carrying on if the send still fails.

## Questions to settle when accepted

- *(settled by TC-D61)* Should this conditional note apply only to `dq-design skill --implement`, or also to `dq-design skill --implement --worktrees` (which uses the same "Reaching the user" section)?
- *(settled by TC-D61)* Should it be emitted dynamically by `dq-design skill` when `ANTIGRAVITY_AGENT` is detected, and what exact wording should it use?
