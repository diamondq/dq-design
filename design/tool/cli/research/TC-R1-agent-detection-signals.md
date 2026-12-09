# TC-R1 How a process can tell which AI agent started it

Findings for `TC-R1`, gathered on 2026-12-09 by running a probe script from inside each agent and from a plain terminal,
all in Orca terminals on Windows 11 with Python 3.14 (observed, not read from documentation). Nothing here is decided:
the signals are candidates for the work in `P-C32`.

Subsystem: `TC` (command line). The detection of the calling agent and of installed agents sits next to the install-stub
code of `TC-D20` and the next-step line that `check --strict` is to print (`P-C32`).

## Method

`agent_probe.py <label>` recorded every environment variable name, the values of agent-related names that do not look
like secrets, whether stdin, stdout and stderr are terminals, the parent process chain, and which agent commands are on
`PATH`. It ran from Claude Code (CLI), Antigravity (the `agy` command line tool, `cli-1.5.27`), OpenCode, Pi and a
plain terminal. The plain run set no agent variable, so it serves as the control.

## Signals seen

| Agent | Definitive variable | Also set | Parent chain |
|---|---|---|---|
| Claude Code | `CLAUDECODE=1` | `AI_AGENT=claude-code_2-1-341_agent`, `CLAUDE_CODE_ENTRYPOINT=cli`, `CLAUDE_CODE_SESSION_ID`, `CLAUDE_PID` | `claude.exe` |
| OpenCode | `OPENCODE=1` | `AI_AGENT=opencode`, `AGENT=1`, `OPENCODE_SESSION_ID`, `OPENCODE_TERMINAL=1` | `opencode.exe`, `opencode-pty.exe` |
| Pi | `PI_CODING_AGENT=true` | `AI_AGENT=pi`, `PI_MODEL`, `PI_PROVIDER`, `PI_REASONING_LEVEL`, `PI_SESSION_ID`, `PI_SESSION_FILE` | `node.exe` running the `pi-coding-agent` package |
| Antigravity | `ANTIGRAVITY_AGENT=1` | `ANTIGRAVITY_CONVERSATION_ID`, `ANTIGRAVITY_LS_VERSION=cli-1.5.27`, `ANTIGRAVITY_APP_DATA_DIR`, `TERM=dumb`, stdin not a terminal | not read (the probe's process list failed) |

- **`AI_AGENT` is shared.** Claude Code, OpenCode and Pi all set it, with the agent's name as the value (Claude Code adds
  its version and a suffix). Antigravity does not set it. One check of `AI_AGENT` covers three of the four and may cover
  agents not tried here; each agent's own variable is the fallback.
- **Terminal state does not separate agents.** In Claude Code, OpenCode and Pi, stdin is a terminal and stdout and
  stderr are not; in Antigravity none of the three is a terminal; in the plain terminal all three are. It shows only that
  a tool call is not interactive.

## Traps

- **Variables that look like signals but are not.** Orca (the terminal host here) sets `CLAUDE_CODE_PLUGIN_DIRS` in
  every terminal, including the plain one, and sets many `ORCA_*` variables, some of which name OpenCode
  (`ORCA_OPENCODE_AGENT`, `ORCA_AGENT_HOOK_OPENCODE_TUI`). A prefix match on `CLAUDE` or `OPENCODE`, or any `ORCA_*`
  variable, gives false positives. Match exact names.
- **Secrets in the environment.** Antigravity sets `ANTIGRAVITY_CSRF_TOKEN` and Claude Code sets
  `CLAUDE_CODE_MESSAGING_TOKEN` and a socket path. Detection code must read the variables it needs and never print or
  log the environment.
- **Nothing separates the model from the user.** A command the user runs by hand inside the agent (Claude Code's `!`
  prefix, for example) inherits the same environment as one the model chose to run.

## Installed agents: the commands and folders

`PATH` on this machine holds `claude`, `opencode`, `agy`, `pi` and `gemini`. Antigravity's command is **`agy`**, and its
data is in `~/.gemini/antigravity-cli`. `_AGENT_TOOLS` in `src/dq_design/skill/__init__.py` (`TC-D20`) looks for the
command `antigravity` and the folders `~/.antigravity` and `~/.gemini/antigravity`, so it does not find this
installation. Pi is not in that table at all.

## Not covered

Only Windows was tried, with each agent's command line interface; the Antigravity desktop IDE, Claude Code in an IDE
extension or the desktop app (`CLAUDE_CODE_ENTRYPOINT` would differ), Linux and macOS were not. A shell started inside an
agent could unset the variables. The Antigravity parent chain was not read.

## Sources

The probe output of 2026-12-09 (`agent_probe_claude.json`, `agent_probe_antigravity.json`, `agent_probe_opencode.json`,
`agent_probe_pi.json`, `agent_probe_plain.json`), held in the session scratch folder and not kept in the repository.
