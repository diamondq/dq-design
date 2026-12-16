# MI-R26 What dq-design can learn from Cursor

Findings for `MI-R26`, gathered on 2026-12-16 from Cursor's blog and documentation (sources at the end), for `P-C20`.
Nothing here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because rules files, plans and hooks steer how an agent finds and does work, which is the
implementation-item side of dq-design and its agent instructions.

## What it is

Cursor is an AI coding editor and agent from Anysphere, Inc. The pages now carry a banner, "Cursor is now Grok Build",
and the documentation URLs on `cursor.com` redirect to `docs.grok.com/build/agents-window/`. The names below follow the
pages.

- **Licence and price.** No licence is stated on the pages read. Bugbot is billed by usage ("pricing changed with the May
  2026 pricing update"); cloud agents need Premium or above, Teams or Enterprise, not Free or Plus. Tier prices were not
  retrieved.
- **Maturity.** Agent Skills were "only available in the nightly release channel" in January 2026; cloud agents were
  "formerly called Background Agents".
- **Adoption cost for dq-design.** None: dq-design would only publish files that Cursor reads (an `AGENTS.md`, a
  `.cursor/rules/` file, a `hooks.json`).

## What is unique about it

- **Four ways a rule applies.** A rule file is Always Apply, Apply Intelligently (by its description), Apply to Specific
  Files (by glob) or Apply Manually, so a rule costs context only where it is relevant. A rule can reference a file instead
  of copying it, which "prevents them from becoming stale as code changes".
- **A reviewer with its own rules file.** Bugbot reads `.cursor/BUGBOT.md` files, found by walking up from the changed
  files, capped at 30,000 characters each and 100,000 in total, and ordinary project rules do not apply to it unless a
  `BUGBOT.md` links them. It also learns rules from merged or closed pull requests.
- **Hooks that block, with a stated failure mode.** `hooks.json` hooks can observe, block or modify, and "a crash or
  timeout fails open unless `failClosed` is set".
- **Plans are files.** A plan is Markdown saved to `.cursor/plans/` and waits for approval before building.

## What it models

- **Rules.** `.cursor/rules/*.mdc` files with frontmatter `description`, `globs` and `alwaysApply`, in four kinds: Always
  Apply, Apply Intelligently (by description), Apply to Specific Files (by glob) and Apply Manually. A plain `.md`
  without frontmatter is ignored. `AGENTS.md` is a plain Markdown file, nestable, and "more specific instructions take
  precedence".
- **Precedence.** Team Rules, then Project Rules, then User Rules; hooks use Enterprise, Team, Project, User.
- **Size.** "Keep rules under 500 lines" and split large ones. A rule can reference a file; the file is read when needed
  and not inlined, which "prevents them from becoming stale as code changes".
- **Plans.** Plan Mode (Shift+Tab) researches, asks questions, writes a plan with file paths and then "waits for your
  approval before building". A plan is Markdown, saved with "Save to workspace" in `.cursor/plans/`.
- **Absent.** Ids, statuses, dependencies and an approval record for a plan beyond the person pressing build.

## How an agent uses it

- **Rules** are attached by the activation kind above; they apply to Agent chat, not to Tab or Bugbot.
- **Cloud agents.** Isolated VMs that clone the repository, work on a separate branch and open a pull request. They start
  from the web, desktop, Slack, a GitHub `@cursor` comment, Linear or the API. No claim or lock is described.
- **Hooks.** `hooks.json` (project, user, team, enterprise) runs processes over stdio with JSON in both directions on
  events such as `preToolUse`, `beforeShellExecution`, `afterFileEdit`, `beforeSubmitPrompt`, `subagentStart` and `stop`.
  A hook can observe, block (exit code 2, or `deny`) or modify; a crash or timeout fails open unless `failClosed` is set.
  Cloud agents run command hooks from the repository's `.cursor/hooks.json`.
- **Context cost.** Rules are the cost; the guidance is short files and references.

## What it checks, and how

- **Bugbot** reviews a pull request diff for "bugs, security issues, and code quality problems" and comments with a
  severity. Its rules live in `.cursor/BUGBOT.md` files: the root file is always read, others by walking up from the
  changed files; each file is capped at 30,000 characters and the total at 100,000. Project `.mdc` rules do not apply to it
  unless a `BUGBOT.md` links them. The check ends `success`, `neutral` (the default when it found something) or
  `failure` (only when configured to fail on unresolved findings). `.cursor/config/bugbot.yaml` is read from the base
  branch. Bugbot also learns rules from merged or closed pull requests.
- **Staleness.** No automatic detection: the guidance is to reference files and to update a rule when the agent repeats
  a mistake.

## Where it overlaps dq-design

| Concern | Cursor | dq-design |
|---|---|---|
| Agent instructions | rules, `AGENTS.md` | `CLAUDE.md`, the generated skill stub |
| Plan approval | Plan Mode, a person presses build | accepted change, approved decisions (`CX-D3`) |
| Plan as a file | `.cursor/plans/` Markdown | a change file under `design/changes/` |
| Review against rules | Bugbot with `BUGBOT.md` | `build --strict`, the findings ratchet (`CR-`) |
| Hooks on agent actions | `hooks.json`, blocking | agent hooks the tool installs (`TC-`) |
| Ready work | not offered; cloud agents start from a task | `ready` (`P-C19`) |

## What dq-design could learn

1. **A size cap on instructions that load every session.** "Under 500 lines", and a per-file and total character cap for
   review rules, are stated limits. `dq-design measure` already reports what an agent reads; a configured ceiling that
   raises a finding when the skill, `CLAUDE.md` or `AGENTS.md` grows past it would use that. It would change the
   `measure` command and add a finding kind (`config.py` `OTHER_KINDS`); a change would be needed.
2. **Rules that reference files rather than copy them.** The stated reason is that a reference cannot go stale. dq-design
   already cites ids instead of copying text; the same rule could be put in the generated skill stub as a stated
   convention. It changes only wording in the stub (`TC-D3`).
3. **Fail-open versus fail-closed as a setting.** A hook that crashes should not block work unless the project says so.
   dq-design's hooks could name the same choice (`failClosed`) rather than fixing it. It would change the hook settings
   in `dq-design.toml`; a question would be needed on which default.
4. **A review that is told to stay narrow.** Bugbot reads only `BUGBOT.md`, not general rules, so review guidance is kept
   apart from build guidance. It would back a separate "review" section of the agent instructions; the change is the
   instruction wording only.

## What does not fit, and why

- **Rules that learn from closed pull requests.** The learned rule is generated text with no approval; dq-design wants a
  person to approve anything that changes behaviour (`CX-D3`).
- **`.mdc` frontmatter activation.** Four activation kinds per rule add a model of when instructions apply; dq-design's
  few instruction files are always loaded.
- **Usage billing and the cloud agent.** Not adoptable.

## Not verified

- Licence, tier prices and overall maturity.
- The plan-mode and automations documentation pages (not fetched) and how a plan is resumed; there is no resume command
  in the pages read.
- The full set of Bugbot severity values and any claim or lock between cloud agents.
- The Cursor blog pages and the Grok Build pages describe the same product under two names; where they differed on
  paths (`.cursor/` against `.grok/` for the terminal interface), the `.cursor/` paths of the editor were used.

## Sources

- https://cursor.com/blog/agent-best-practices (2026-01-09) and https://cursor.com/blog/plan-mode (2025-10-07), read on
  2026-12-16
- https://docs.grok.com/build/agents-window/rules.md, `/bugbot.md`, `/hooks.md`, `/cloud-agent.md` and
  https://docs.grok.com/llms.txt (2026-12-16; reached by redirect from `cursor.com`)
