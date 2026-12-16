# MI-R24 What dq-design can learn from SpecStory

Findings for `MI-R24`, gathered on 2026-12-16 from SpecStory's documentation and repository pages (sources at the end),
for `P-C20`. Nothing here is decided: each idea is only a candidate, and none has become a change.

Subsystem: `MI-`, because what SpecStory keeps is a record of what an agent did and found during work, which is what an
item's notes and `Known gaps` would hold, and it is read back to start the next session.

## What it is

SpecStory saves the prompts and replies of AI coding sessions as Markdown in the repository, under `.specstory/history/`.
It has a free CLI and editor extensions, and a Cloud product with a free plan.

- **Licence.** The `getspecstory` repository is Apache-2.0 and the CLI is open source. The VS Code and Cursor extensions
  are marked closed source, and the Cloud service is not open source. The language of the CLI is not stated on the pages
  read.
- **Maturity.** About 1.4k stars, 1,385 commits and 47 open issues on the repository page, which showed "Updated Dec 16,
  2026". No release tag or last commit date was visible.
- **Agents.** Claude Code, Codex, Cursor (extension, CLI and Cloud Agents), GitHub Copilot, Gemini, Antigravity, Pi, Qwen
  Code, Muse, Droid, Grok Build and OpenCode.
- **Adoption cost for dq-design.** A separate binary installed by a script (`curl ... | sh`, Homebrew or a PowerShell
  script) and a user-level SQLite index, `~/.specstory/sessions.db`. It would be an optional companion, not a dependency
  (`TR-D13`): dq-design would only have to name its folder.
- **Price.** The CLI and extensions are free. The prices of the Cloud paid tiers were not stated on any page read; the
  `specstory.com/pricing` URL showed the price list of a different product, RunStory.

## What is unique about it

- **It is the one commercial product here whose primary artifact is files in the repository.** Every session becomes
  Markdown under `.specstory/history/`; the other tools in `P-C20` keep the record in a service.
- **It is agent-neutral.** The same recorder covers Claude Code, Codex, Cursor, Copilot, Gemini and about eight more, and
  `resume` rebuilds a conversation in the format of a different agent from the one that started it.
- **History is turned into skills.** The "Lore" skill reads `.specstory/history` and generates agent skills from it, so
  the recording feeds the next session without anyone writing a summary.
- **Secrets are removed on save by default.** Redaction (`[redaction] enabled = true`) is on unless switched off.

## What it models

Almost nothing beyond the transcript.

- **Units.** A session, saved as one Markdown file in `.specstory/history/`. The file-name pattern, the session id format
  and any front matter were not stated on the pages read. Timestamps default to UTC.
- **Layout.** `.specstory/cli/config.toml` (project settings), `.specstory/.project.json` (project state) and
  `.specstory/debug/debug.log` (only when logging is on).
- **Statuses, dependencies, approval.** None. A session has no status, no link to another and no approval step.
- **Where the truth lives.** The agent's own session store (for Claude Code, JSONL under `~/.claude/projects/`) is what
  SpecStory reads; the pages do not say which copy is authoritative afterwards. Cloud sync is off until the user logs in,
  then on by default.
- **Editability.** Not stated. Deleting from the session picker is a soft delete that leaves the agent's native files
  alone.

## How an agent uses it

- **Capture.** `specstory run <agent>` launches the agent and saves as it goes; `watch` captures in the background;
  `sync` exports past sessions without starting an agent.
- **Read back.** `specstory resume` lists sessions across all agents and rebuilds the chosen conversation in the target
  agent's native format, with a note that it was resumed from another agent. `list` and `search` exist. Resuming on
  another machine needs Cloud and its Pro plan.
- **Skills.** "Lore" (`npx skills add specstoryai/getspecstory --skill lore`) reads `.specstory/history` and turns it
  into agent skills; `specstory skills` manages skills generated in Cloud.
- **Claiming and finishing.** There is no claim and no finish: a session is a recording, not a unit of work.
- **Context cost.** Not stated. No MCP server is mentioned on the pages read.

## What it checks, and how

`specstory check` confirms that the configuration is valid and that the terminal agents are installed. No link, id,
traceability or immutability check is described. One safety feature: secrets and API keys are removed from saved
Markdown by default (`[redaction] enabled = true`, a "betterleaks" ruleset, switched off with `--no-redact-secrets`).

## Where it overlaps dq-design

| Concern | SpecStory | dq-design |
|---|---|---|
| What was found while working | the whole transcript, saved automatically | a `Known gaps` entry or a recorded change, written by the agent (`MI-D6`) |
| Storage | Markdown in `.specstory/history/` plus a user-level SQLite index | Markdown in the repository |
| Resuming | `resume` rebuilds the conversation for any agent | `dq-design show <id>` and `ready`, rebuilt from the design |
| Ids | not stated | subsystem prefix and number (`MI-D2`) |
| Approval | none | approved tags and the guard (`CX-D3`) |
| Overview | `list`, `search` | `STATUS.md`, HTML, JSON (`OV-D1`) |
| Secrets | redaction on by default | none; the design files hold no transcripts |

## What dq-design could learn

Roughly in order of how well each fits.

1. **A rule for what an agent's session leaves behind.** SpecStory saves everything; dq-design keeps only what an agent
   chose to record. The idea worth keeping is the stated place for session output (a `.specstory/` folder with a config
   file), so that `[layout]` could name a folder of session records that the checks register and do not count, as
   `history/` is registered and not counted (`MI-D1`). The change it would need: one on the layout setting (`MC-`).
2. **Redaction before a record is committed.** A default-on pass that removes keys and tokens from text an agent wrote is
   the part of SpecStory that matters most if dq-design ever stores agent notes (`MI-R10`'s notes log, `MI-R7`'s scratch
   notes). It would be a new check on the notes field; no change or question exists yet.
3. **Resume as a rebuilt context, not a replayed one.** `resume` reconstructs a conversation in the next agent's format.
   dq-design already serves the same purpose by deriving the next step from the tree, so this only confirms the design:
   state belongs in the design files, not in a transcript.

## What does not fit, and why

- **Saving every transcript.** Transcripts are large, unreviewable in a diff and not a design record; the design is the
  decisions and items the agent wrote down. Saving all of it would also move the repository's size and review burden onto
  the project.
- **A user-level database and a background watcher.** Both break the "files in the repository, no service" stance.
- **Default-on analytics.** The CLI and the extension send anonymous usage analytics by default; dq-design makes no
  network calls.
- **Cloud sharing.** A shared session is public to anyone with the link.

## Not verified

- The file-name pattern, session id format, Markdown metadata and whether a saved file is edited later.
- Whether anything reads the history automatically, apart from `resume` and the Lore skill.
- The language of the CLI, the date of the latest release and the Cloud paid prices.
- The README says nothing leaves the machine without signing in to Cloud, while the CLI sends analytics by default; the
  pages do not reconcile the two. The privacy page says auto-saves never transmit prompts or code.
- The `docs.specstory.com/features` page returned 404, so the feature list comes from the FAQ, the repository and the
  CLI reference.

## Sources

- https://docs.specstory.com/faqs (2026-12-16)
- https://github.com/specstoryai and https://github.com/specstoryai/getspecstory (2026-12-16)
- https://docs.specstory.com/privacy, `/cloud/sync-and-store`, `/integrations/terminal-coding-agents`, `/usage`,
  `/resume` (2026-12-16)
- https://specstory.com/pricing (2026-12-16; it showed RunStory pricing, not SpecStory's)
