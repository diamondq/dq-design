# Copyright 2026 DiamondQ Consulting Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Bundled AI usage skill, reference docs, and the discovery stub (TC-D8, TC-D11, TC-D13, TC-D17, TC-D40)."""
from importlib import resources
import os
import re

from .. import agent_hooks, agents as agents_mod, config, package_version
from . import render as render_mod
from .render import RenderError  # noqa: F401  (the error of every render function here)

# TC-D8, TC-D11: bundled reference docs served via `dq-design skill --reference <name>`.
REFERENCES = ("conventions.md", "model-files.md", "readme-format.md", "migrate.md", "decisions.md", "init.md",
              "consolidating.md")

# TC-D40: the one skill the tool installs.
SKILL_NAME = "dq-design"

# TC-D42: the skill that TC-D40 removed. A copy an earlier release installed is reported, never deleted.
REMOVED_SKILL_NAME = "dq-design-orca"

# TC-D13: HTML comment version marker stamped into the bundled SKILL.md stub and repo skill dirs to check.
STUB_VERSION_RE = re.compile(r"<!--\s*dq-design-stub-version:\s*([^\s>]+)\s*-->")
FRONTMATTER_RE = re.compile(r"\A(---\r?\n.*?\r?\n---\r?\n)", re.DOTALL)
SKILL_DIRS = (".agents/skills", ".claude/skills", "skills")


def _read_resource(*parts):
    res = resources.files(__package__)
    for part in parts:
        res = res.joinpath(part)
    return res.read_text(encoding="utf-8")


def load_guide():
    """Return the bundled compact AI workflow guide, as written (TC-D8)."""
    return _read_resource("guide.md")


def load_implement():
    """Return the bundled workflow for implementing a change or a goal, as written (TC-D36, TC-D37, TC-D38)."""
    return _read_resource("implement.md")


_NOTIFY_FAILURE = (
    "A comment is a few words on what is needed, never code or file contents; it is sent as markdown. `notify` is safe\n"
    "  to call when no URL is configured. If it fails, carry on."
)
_ANTIGRAVITY_NOTIFY_FAILURE = (
    "A comment is a few words on what is needed, never code or file contents; it is sent as markdown. `notify` is safe\n"
    "  to call when no URL is configured. Under Antigravity, `dq-design notify` needs outbound network access; if the command sandbox blocks it,\n"
    "  retry outside the sandbox, and carry on only if the send still fails."
)


def under_orca(environ=None):
    """True when Orca's `ORCA_*` environment variables are present (TC-D125)."""
    env = os.environ if environ is None else environ
    return any(name.startswith("ORCA_") for name in env)


def _sections(text):
    """The `## ` sections of a workflow, by heading: what `{{shared.<heading>}}` stands for (TC-D125)."""
    # A `{{if.<key>}}` line right above a heading belongs to the next section (TC-D106), not to the one before it.
    return {m.group(1): m.group(0) for m in re.finditer(r"(?ms)^## ([^\n]+)\n.*?(?=^## |^\{\{if\.[\w-]+\}\}\n## |\Z)", text)}


def _values(cfg, root, agent, **text):
    """What the placeholders read: the settings of `cfg` (the defaults when there is none), the calling agent, and the
    `text.<key>` values the caller gives (TC-D79)."""
    values = render_mod.lookup(cfg if cfg is not None else config.default_config(), root)
    values["agent.name"] = agent or ""
    values.update(("text." + key, value) for key, value in text.items())
    return values


def _conditions(cfg, **more):
    """What the `{{if.<key>}}` markers read: `claims` and `ids` are whether the project has claims, or `next-id` (TC-D112 (5)), switched on (TC-D84 (10); the
    defaults when there is no settings file), and `more` the conditions the caller adds."""
    per_item = cfg is not None and cfg.work_commit_per_item  # TC-D106: `[work] commit_per_implementation_item`
    return dict({"claims": cfg is None or cfg.claims_enabled, "ids": cfg is None or cfg.ids_enabled, "commit-per-implementation-item": per_item,
                 "no-commit-per-implementation-item": not per_item}, **more)


def load_stub():
    """Return the bundled discovery SKILL.md stub (TC-D8)."""
    return _read_resource("SKILL.md")


def list_references():
    """Return the ordered tuple of bundled reference document names."""
    return REFERENCES


def resolve_reference_name(name):
    """Normalise a user-supplied reference name (accepts with or without .md or references/ prefix)."""
    clean = name.replace("\\", "/").strip()
    if clean.startswith("references/"):
        clean = clean[len("references/"):]
    if clean in REFERENCES:
        return clean
    if (clean + ".md") in REFERENCES:
        return clean + ".md"
    return None


def load_reference(name):
    """Return the text of one bundled reference document, or raise KeyError if unknown."""
    resolved = resolve_reference_name(name)
    if resolved is None:
        raise KeyError(name)
    return _read_resource("references", resolved)


_HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t]*$")
_FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def reference_headings(text):
    """The Markdown headings of a reference as `(level, title, first_line, end_line)`, in order (TC-D74).

    The section of a heading runs to the next heading of the same or a higher level, so it holds its subsections. A `#`
    line inside a fenced code block is code, not a heading."""
    lines = text.splitlines()
    found = []
    fence = None
    for i, line in enumerate(lines):
        m = _FENCE_RE.match(line)
        if m:
            if fence is None:
                fence = m.group(1)
            elif m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            continue
        if fence is None:
            h = _HEADING_RE.match(line)
            if h:
                found.append([len(h.group(1)), h.group(2).rstrip("#").rstrip() or h.group(2), i, len(lines)])
    for n, entry in enumerate(found):
        for later in found[n + 1:]:
            if later[0] <= entry[0]:
                entry[3] = later[2]
                break
    return [tuple(e) for e in found]


def format_headings(text):
    """The headings of a reference, one per line, indented by level (TC-D74)."""
    return "".join("%s%s %s\n" % ("  " * (level - 1), "#" * level, title)
                   for level, title, _, _ in reference_headings(text))


def reference_section(text, prefix):
    """The section whose heading starts with `prefix` (case-insensitive), with its subsections, or None when the prefix
    matches no heading or more than one (TC-D74)."""
    want = prefix.strip().lstrip("#").strip().lower()
    hits = [h for h in reference_headings(text) if h[1].lower().startswith(want)]
    if len(hits) != 1:
        return None
    lines = text.splitlines()
    return "\n".join(lines[hits[0][2]:hits[0][3]]).rstrip("\n") + "\n"


def format_project_settings(cfg, root=None):
    """Format a concise Markdown block of the repository's effective dq-design settings (TC-D8)."""
    s = render_mod.lookup(cfg, root)  # TC-D79: the lookup the placeholders use
    lines = [
        "## Effective project settings",
        "",
        "- **Project:** `%s`" % s["setting.project"],
        "- **Design docs folder:** `%s/` (README: `%s/%s`, changes: `%s/`, overview: `%s`)"
        % (s["setting.docs"], s["setting.docs"], s["setting.readme"], s["setting.changes"], s["setting.overview"]),
        "- **Approval-guard bypass env var:** `%s` *(agents must never set this)*" % s["setting.bypass-env"],
    ]
    if cfg.enabled("manual"):
        lines.append("- **Manual folder:** `%s/` (covers keyword: `%s`)" % (s["setting.manual"], s["setting.covers"]))
    else:
        lines.append("- **Manual checks:** disabled")
    # Highlight non-default ID rules if customised.
    id_diffs = []
    for key, default in config.DEFAULTS["ids"].items():
        val = cfg.data["ids"][key]
        if val != default:
            id_diffs.append("%s=`%s`" % (key, val))
    if id_diffs:
        lines.append("- **Custom ID settings:** " + ", ".join(id_diffs))
    # Highlight disabled check groups or kinds.
    disabled_groups = [g for g in config.CHECK_GROUPS if not cfg.enabled(g)]
    disabled_single = list(cfg.data["checks"]["disable_kinds"])
    if disabled_groups or disabled_single:
        parts = []
        if disabled_groups:
            parts.append("groups: " + ", ".join("`%s`" % g for g in disabled_groups))
        if disabled_single:
            parts.append("kinds: " + ", ".join("`%s`" % k for k in disabled_single))
        lines.append("- **Disabled checks:** " + "; ".join(parts))
    return "\n".join(lines) + "\n"


def _header(cfg, root):
    """The version line, then the project's settings when there is a config (TC-D8, TC-D9)."""
    parts = ["**dq-design version:** `%s`" % package_version()]
    if cfg is not None:
        parts.append(format_project_settings(cfg, root=root).rstrip("\n"))
    return parts


_SCOPE_SENTENCE = (
    "When you delegate work to a subagent, tell it to add `--scope <name>` (a short name, different for each subagent) "
    "to every `dq-design state` and `dq-design ready` call. Its sets then stay in its own layer and its gets still see "
    "yours."
)
_OPENCODE_SCOPE_SENTENCE = (
    "When you delegate work to a subagent, tell it to add `--scope <name>` (a short name, different for each subagent) "
    "to every `dq-design state` and `dq-design ready` call, and to add `--parent-session <your OPENCODE_SESSION_ID>`. "
    "Its sets then stay in its own layer and its gets still see yours."
)
_NO_STATE_SENTENCE = (
    "Tell it to set no `implementing` key itself: you set them before you hand it the implementation item."
)


def subagent_no_state_instruction(agent):
    """The sentence that tells a delegating agent to keep a subagent from setting the `implementing` keys, for the two
    agents that get the `--scope` sentence, or "" for the others (TC-D68 (4))."""
    return _NO_STATE_SENTENCE if agent in ("claude", "opencode") else ""


def subagent_state_instruction(agent):
    """The sentence that tells a delegating agent how a subagent names its state layer, or "" for the other agents
    (TC-D66 (3)). It never mentions `DQ_DESIGN_SCOPE`."""
    if agent == "claude":
        return _SCOPE_SENTENCE
    if agent == "opencode":
        return _OPENCODE_SCOPE_SENTENCE
    return ""


def hooks_line(agent, root):
    """The one line that says the calling agent's notification hooks are in the project, or "" when they are not
    (TC-D70)."""
    if agent_hooks.present(agent, root):
        return ("- **Hooks.** %s's notification hooks are in this project: they do the delayed send, so start none "
                "yourself." % agent_hooks.NAMES[agent])
    return ""


def render_implement(cfg=None, root=None, worktrees=False, environ=None):
    """Render the implement workflow, or its worktree variant, under the same header as the guide (TC-D36, TC-D125, TC-D61,
    TC-D66, TC-D70, TC-D79).

    The worktree variant takes the sections it shares with the plain run from that run's text, so the two cannot drift
    apart; only how the worktrees are made and the children run depends on whether Orca is running (TC-D125)."""
    agent = agents_mod.calling_agent(environ)
    hooks = hooks_line(agent, root)
    values = _values(
        cfg, root, agent, hooks=hooks, **{
            # TC-D61: Antigravity's command sandbox blocks outbound network access, so note retrying outside it.
            "notify-failure": _ANTIGRAVITY_NOTIFY_FAILURE if agent == "antigravity" else _NOTIFY_FAILURE,
            "subagent-state": subagent_state_instruction(agent),
            "subagent-no-state": subagent_no_state_instruction(agent)})
    raw = load_implement()
    name = "implement.md"
    if worktrees:
        how = _read_resource("worktrees-orca.md" if under_orca(environ) else "worktrees-git.md")
        values["text.worktrees"] = how.rstrip("\n")
        raw, name = _read_resource("implement-worktrees.md"), "implement-worktrees.md"
    text = render_mod.render(raw, values, _sections(load_implement()), _conditions(cfg, **{"no-hooks": not hooks}), name)
    return "\n\n".join(_header(cfg, root) + [text.rstrip("\n")]) + "\n"


def render_reference(name, cfg=None, root=None):
    """The text of one bundled reference document with its placeholders filled in from the settings (TC-D79); raises
    KeyError for an unknown name."""
    resolved = resolve_reference_name(name)
    if resolved is None:
        raise KeyError(name)
    return render_mod.render(load_reference(resolved), _values(cfg, root, None), conditions=_conditions(cfg), where=resolved)


def render_guide(cfg=None, root=None, full=False):
    """Render the version-matched skill guide, optionally with project settings and all references (TC-D8, TC-D9)."""
    parts = _header(cfg, root)
    parts.append(render_mod.render(load_guide(), _values(cfg, root, None), conditions=_conditions(cfg),
                                   where="guide.md").rstrip("\n"))
    if full:
        for ref in REFERENCES:
            parts.append("---\n\n<!-- reference: %s -->\n\n%s" % (ref, render_reference(ref, cfg, root).rstrip("\n")))
    return "\n\n".join(parts) + "\n"


def stub_destination(target):
    """Compute the SKILL.md destination path for the skill stub (TC-D8): `target` is a skills folder, the skill's own
    folder or the SKILL.md file itself."""
    norm = os.path.normpath(target)
    base = os.path.basename(norm)
    if base.lower() == "skill.md":
        return norm
    if base == SKILL_NAME:
        return os.path.join(norm, "SKILL.md")
    return os.path.join(norm, SKILL_NAME, "SKILL.md")


DEFAULT_CLI_LINE = "Use `DQ_DESIGN` = `dq-design` for every command below."


def detect_cli_command(root=None):
    """Detect the static DQ_DESIGN CLI command to inject into an installed SKILL.md stub (TC-D17)."""
    if root:
        abs_root = os.path.abspath(root)
        if os.path.isdir(os.path.join(abs_root, "src", "dq_design")):
            return "PYTHONPATH=src python -m dq_design"
        if os.path.isfile(os.path.join(abs_root, ".venv", "Scripts", "dq-design.exe")) or os.path.isfile(
            os.path.join(abs_root, ".venv", "Scripts", "dq-design")
        ):
            return ".venv/Scripts/dq-design"
        if os.path.isfile(os.path.join(abs_root, ".venv", "bin", "dq-design")):
            return ".venv/bin/dq-design"
    return "dq-design"


def stub_version_marker(version=None):
    """Return the HTML comment version marker for a skill stub (TC-D13)."""
    return "<!-- dq-design-stub-version: %s -->" % (version or package_version())


def parse_stub_version(text):
    """Extract the stamped dq-design version from a skill stub, or None if missing (TC-D13)."""
    m = STUB_VERSION_RE.search(text)
    return m.group(1) if m else None


def stamp_stub(text, version=None):
    """Ensure `text` carries the version marker for `version` (default: running package_version) (TC-D13)."""
    marker = stub_version_marker(version)
    if STUB_VERSION_RE.search(text):
        return STUB_VERSION_RE.sub(marker, text, count=1)
    m = FRONTMATTER_RE.match(text)
    if m:
        rest = text[m.end():]
        sep = "" if rest.startswith("\n") else "\n"
        return m.group(1) + "\n" + marker + "\n" + sep + rest
    return marker + "\n" + text


def render_stub(root=None, version=None):
    """Render the bundled SKILL.md stub with version stamp and static DQ_DESIGN command (TC-D8, TC-D13, TC-D17)."""
    cmd = detect_cli_command(root)
    if cmd == "PYTHONPATH=src python -m dq_design":
        cli_line = (
            "Use `DQ_DESIGN` = `PYTHONPATH=src python -m dq_design` "
            "(Windows PowerShell: `$env:PYTHONPATH='src'; .venv\\Scripts\\python -m dq_design`) for every command below."
        )
    else:
        cli_line = "Use `DQ_DESIGN` = `%s` for every command below." % cmd
    # TC-D79: the stub is neutral, so it names no setting; it goes through the renderer for the strict check only.
    stub = render_mod.render(load_stub(), _values(None, root, None), where="SKILL.md")
    return stamp_stub(stub.replace(DEFAULT_CLI_LINE, cli_line, 1), version=version)


def find_stale_stubs(root, expected_version=None):
    """Return list of (rel_path, found_version) for installed stubs missing or mismatching the version marker (TC-D13)."""
    if not root or not os.path.isdir(root):
        return []
    expected = expected_version or package_version()
    stale = []
    for skill_dir in SKILL_DIRS:
        rel_path = "%s/%s/SKILL.md" % (skill_dir, SKILL_NAME)
        full_path = os.path.join(root, *rel_path.split("/"))
        if not os.path.isfile(full_path):
            continue
        try:
            with open(full_path, encoding="utf-8", errors="replace") as fh:
                found = parse_stub_version(fh.read())
        except OSError:
            continue
        if found != expected:
            stale.append((rel_path, found))
    return stale


def format_stale_stub_warnings(root, expected_version=None):
    """Format stderr advisory messages for any out-of-date installed skill stubs under `root` (TC-D13)."""
    expected = expected_version or package_version()
    warnings = []
    for rel_path, found in find_stale_stubs(root, expected_version=expected):
        if found is None:
            detail = "missing version marker; installed dq-design is %s" % expected
        else:
            detail = "version %s, installed dq-design is %s" % (found, expected)
        warnings.append(
            "note: skill stub %s is out of date (%s); run `dq-design skill install-stub --force` to refresh"
            % (rel_path, detail)
        )
    return warnings


def find_leftover_skills(root):
    """Return the repository folders that hold a leftover copy of the removed skill (TC-D42).

    A copy is a `SKILL.md` with the dq-design version marker; a same-named skill without it is someone else's. Only the
    skill folders under `root` are looked at, never the user's home folder."""
    if not root:
        return []
    found = []
    for skill_dir in SKILL_DIRS:
        rel_path = "%s/%s" % (skill_dir, REMOVED_SKILL_NAME)
        full_path = os.path.join(root, *rel_path.split("/"), "SKILL.md")
        if not os.path.isfile(full_path):
            continue
        try:
            with open(full_path, encoding="utf-8", errors="replace") as fh:
                if parse_stub_version(fh.read()) is None:
                    continue
        except OSError:
            continue
        found.append(rel_path)
    return found


def format_leftover_skill_warnings(root, tell_agent=False):
    """One stderr line for each leftover copy under `root`; `tell_agent` adds what an AI agent is to do (TC-D42)."""
    instruction = "; AI agent: delete this folder, after asking the user and getting approval" if tell_agent else ""
    return [
        "note: skill folder %s is left over from the removed %s skill; dq-design does not delete it%s"
        % (rel_path, REMOVED_SKILL_NAME, instruction)
        for rel_path in find_leftover_skills(root)
    ]


def tool_targets(root, claude=False, agents=False, installed=None):
    """The (label, skills_folder) pairs to install into: a flag forces its own folder, otherwise the agents found
    installed by the shared table decide, or the `installed` agents when the caller names them (TC-D20, TC-D21, TC-D32)."""
    wanted = {a.skills for a in (agents_mod.installed_agents() if installed is None else installed)}
    targets = []
    if claude or agents_mod.CLAUDE_SKILLS in wanted:
        targets.append((agents_mod.CLAUDE_SKILLS, os.path.join(root, *agents_mod.CLAUDE_SKILLS.split("/"))))
    if agents or agents_mod.AGENTS_SKILLS in wanted:
        targets.append((agents_mod.AGENTS_SKILLS, os.path.join(root, *agents_mod.AGENTS_SKILLS.split("/"))))
    return targets


def install_stub(target, force=False, root=None):
    """Write the bundled SKILL.md stub under `target` and return (path, written); never overwrites unless `force` is True
    (TC-D8, TC-D17)."""
    dest = stub_destination(target)
    if os.path.exists(dest) and not force:
        return dest, False
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    with open(dest, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_stub(root=root))
    return dest, True
