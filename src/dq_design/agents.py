"""One table of AI agents: the ones installed on this computer and the one calling the tool (TC-D21).

The signals come from TC-R1 (observed on Windows, 2026-12-09). Names are matched exactly, never by prefix, because a
terminal host such as Orca sets look-alike variables (`CLAUDE_CODE_PLUGIN_DIRS`, `ORCA_*`) in every terminal. This
module reads only the variables it needs and never prints or logs the environment, which holds tokens.
"""
import os
import shutil
from collections import namedtuple

# name: the short name reported; commands: executables looked up on PATH; folders: per-user folders under the home
# directory; env: the variable the agent sets in every process it starts (None when it sets none); skills: the folder
# `install-stub` writes to; instructions: the project file the agent reads its instructions from (TC-D28).
#
# session: the variable that holds the agent's session identifier (TC-D65 (1)), None when the agent has none.
Agent = namedtuple("Agent", "name commands folders env skills instructions session", defaults=(None,))

# Set in an Antigravity subagent: the conversation id of the root conversation (TC-D66 (2)).
ANTIGRAVITY_ROOT_VARIABLE = "ANTIGRAVITY_ROOT_CONVERSATION_ID"

CLAUDE_SKILLS = ".claude/skills"
AGENTS_SKILLS = ".agents/skills"

AGENTS = (
    Agent("claude", ("claude",), (".claude",), "CLAUDECODE", CLAUDE_SKILLS, "CLAUDE.md",
          "CLAUDE_CODE_SESSION_ID"),
    Agent("opencode", ("opencode",), (".opencode", os.path.join(".config", "opencode")), "OPENCODE", AGENTS_SKILLS,
          "AGENTS.md", "OPENCODE_SESSION_ID"),
    Agent("antigravity", ("agy", "antigravity"),
          (".antigravity", os.path.join(".gemini", "antigravity"), os.path.join(".gemini", "antigravity-cli")),
          "ANTIGRAVITY_AGENT", AGENTS_SKILLS, "GEMINI.md", "ANTIGRAVITY_CONVERSATION_ID"),
    Agent("pi", ("pi",), (".pi",), "PI_CODING_AGENT", AGENTS_SKILLS, "AGENTS.md"),
    # Gemini CLI sets no variable of its own, so it is only ever found installed and never names a caller (TC-D28 (1)).
    Agent("gemini", ("gemini",), (), None, AGENTS_SKILLS, "GEMINI.md"),
)

# The variable several agents set to their own name (Claude Code, OpenCode and Pi did in TC-R1).
SHARED_VARIABLE = "AI_AGENT"

_OFF = ("", "0", "false", "no")


def _is_set(value):
    return value is not None and value.strip().lower() not in _OFF


def is_installed(agent, home=None):
    """True when the agent's command is on PATH or its per-user folder exists; nothing is run (TC-D21)."""
    home = home or os.path.expanduser("~")
    return any(shutil.which(c) for c in agent.commands) or any(os.path.isdir(os.path.join(home, f)) for f in agent.folders)


def installed_agents(home=None):
    """The `Agent` records found installed on this computer, in table order (TC-D21)."""
    return [a for a in AGENTS if is_installed(a, home)]


def calling_agent(environ=None):
    """The name of the AI agent that started this process, or None when the caller is not an agent (TC-D21).

    Each agent's own variable is tried first. When none is set, a non-empty `AI_AGENT` names the caller, as its raw
    value when it is not in the table.
    """
    env = os.environ if environ is None else environ
    for agent in AGENTS:
        if agent.env and _is_set(env.get(agent.env)):
            return agent.name
    shared = (env.get(SHARED_VARIABLE) or "").strip()
    return shared or None


def session_of(environ=None):
    """`(agent name, session id)` for the calling agent, or None when it has no session variable or none is set (TC-D65 (1)).

    Only an agent in the table with a `session` field has a session; the id is the variable's value, stripped."""
    env = os.environ if environ is None else environ
    name = calling_agent(env)
    for agent in AGENTS:
        if agent.name == name and agent.session:
            sid = (env.get(agent.session) or "").strip()
            return (name, sid) if sid else None
    return None
