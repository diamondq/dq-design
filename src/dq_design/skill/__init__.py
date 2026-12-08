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
"""Bundled AI usage skill, reference docs, and discovery stub (TC-D8)."""
from importlib import metadata, resources
import os

from .. import config

REFERENCES = ("conventions.md", "model-files.md", "readme-format.md")


def package_version():
    """Installed dq-design version string, or 'dev' if package metadata is unavailable."""
    try:
        return metadata.version("dq-design")
    except metadata.PackageNotFoundError:
        return "dev"


def _read_resource(*parts):
    res = resources.files(__package__)
    for part in parts:
        res = res.joinpath(part)
    return res.read_text(encoding="utf-8")


def load_guide():
    """Return the bundled compact AI workflow guide (TC-D8)."""
    return _read_resource("guide.md")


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


def format_project_settings(cfg, root=None):
    """Format a concise Markdown block of the repository's effective dq-design settings (TC-D8)."""
    project_name = cfg.name or (os.path.basename(os.path.abspath(root)) if root else "(default)")
    lines = [
        "## Effective project settings",
        "",
        "- **dq-design version:** `%s`" % package_version(),
        "- **Project:** `%s`" % project_name,
        "- **Design docs folder:** `%s/` (README: `%s/%s`, changes: `%s/%s/`, overview: `%s`)"
        % (cfg.docs, cfg.docs, cfg.readme, cfg.docs, cfg.changes_folder, cfg.markdown),
        "- **Approval-guard bypass env var:** `%s` *(agents must never set this)*" % cfg.bypass_env,
    ]
    if cfg.enabled("manual"):
        lines.append("- **Manual folder:** `%s/` (covers keyword: `%s`)" % (cfg.manual_folder, cfg.covers_keyword))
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
    # Highlight any non-default status vocabularies.
    status_diffs = []
    for kind in config.STATUS_KINDS:
        if cfg.data["status"][kind] != config.STATUS_DEFAULTS[kind]:
            pairs = ", ".join("`%s` (%s)" % (w, r) for w, r in cfg.data["status"][kind].items())
            status_diffs.append("%s: %s" % (kind, pairs))
    if status_diffs:
        lines.append("- **Custom status words:** " + "; ".join(status_diffs))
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


def render_guide(cfg=None, root=None, full=False):
    """Render the version-matched skill guide, optionally with project settings and all references (TC-D8)."""
    parts = []
    if cfg is not None:
        parts.append(format_project_settings(cfg, root=root).rstrip("\n"))
    parts.append(load_guide().rstrip("\n"))
    if full:
        for ref in REFERENCES:
            parts.append("---\n\n<!-- reference: %s -->\n\n%s" % (ref, load_reference(ref).rstrip("\n")))
    return "\n\n".join(parts) + "\n"


def stub_destination(target):
    """Compute the SKILL.md destination path for `install-stub` (TC-D8)."""
    norm = os.path.normpath(target)
    base = os.path.basename(norm)
    if base.lower() == "skill.md":
        return norm
    if base == "dq-design":
        return os.path.join(norm, "SKILL.md")
    return os.path.join(norm, "dq-design", "SKILL.md")


def install_stub(target, force=False):
    """Write the discovery SKILL.md stub to `target`; never overwrites unless `force` is True (TC-D8)."""
    dest = stub_destination(target)
    if os.path.exists(dest) and not force:
        return dest, False
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    with open(dest, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(load_stub())
    return dest, True
