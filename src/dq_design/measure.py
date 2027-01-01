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
"""The size of what an AI agent reads from dq-design, and the snapshot that holds it (TC-D75, P-C75).

`collect` runs each measured command and returns its output size in bytes. Without a root it runs on a small fixture
that this module builds (so that a changed number means a changed tool and not a changed tree); with a root it runs on a
copy of that repository, so nothing is written there. The snapshot, `<docs>/token-baseline.json`, holds the fixture's
sizes; `baseline update` rewrites it and a test holds it. Bytes are the measure; tokens are bytes divided by the ratio of
the kind of output (TC-R3), for the report only.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

from . import agents

SNAPSHOT_NAME = "token-baseline.json"
SNAPSHOT_VERSION = 1
# TC-D75 (2): a size within this many bytes of the snapshot is the same size (a longer version number, a reworded line).
TOLERANCE = 8

# The commands whose output an agent reads, by the name the report shows. The reference files are added from
# `skill --references`, one output each.
COMMANDS = {
    "build --strict": ["build", "--strict"],
    "check": ["check"],
    "skill": ["skill"],
    "skill --implement": ["skill", "--implement"],
    "skill --implement --worktrees": ["skill", "--implement", "--worktrees"],
    "ready --ai": ["ready", "--ai"],
    "ready --next --ai": ["ready", "--next", "--ai"],
    "ready --json": ["ready", "--json"],
    "list": ["list"],  # TC-D119: the counts; `list --subsystem XX` grows with the subsystem, not with this tool
    "search": ["search", "supersed"],  # TC-D120: at most 20 hits, whatever the repository
    # TC-D74: one section of the longest reference, what an agent loads instead of the whole file.
    "skill --reference conventions.md --section Changes": ["skill", "--reference", "conventions.md", "--section",
                                                           "Changes"],
}
REFERENCE = "skill --reference "

# The five scenarios of TC-R3, each the outputs an agent reads, in a count. File reads are not measured here: they grow
# with the tree and are the part of a session that this tool does not print.
SCENARIOS = {
    "what is next": [("skill", 1), ("ready --ai", 1)],
    "implement one implementation item": [("skill", 1), ("skill --implement", 1), ("ready --next --ai", 1), ("build --strict", 4)],
    "settle a question": [("skill", 1), ("build --strict", 2)],
    "run the checks and fix findings": [("build --strict", 4), ("check", 1)],
    "record a new change": [("skill", 1), (REFERENCE + "conventions.md", 1), ("build --strict", 2)],
}

# Bytes per token of each kind of output (TC-R3, measured on Claude Code transcripts); recalibrated once per release.
RATIOS = {"build": 2.2, "guide": 2.9, "command": 2.6}


def kind_of(name):
    if name.startswith("build"):
        return "build"
    if name.startswith("skill"):
        return "guide"
    return "command"


def tokens(name, nbytes):
    return round(nbytes / RATIOS[kind_of(name)])


def snapshot_path(docs):
    return os.path.join(docs, SNAPSHOT_NAME)


def read_snapshot(path):
    """The `{output: bytes}` of a snapshot or of `measure --json`; ValueError when the file is not one."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        outputs = data["outputs"]
        return {str(k): int(v) for k, v in outputs.items()}
    except (OSError, KeyError, TypeError, AttributeError, ValueError) as e:
        raise ValueError("%s is not a size snapshot (%s)" % (path, e))


def render_snapshot(sizes):
    return json.dumps({"version": SNAPSHOT_VERSION, "unit": "bytes", "outputs": dict(sorted(sizes.items()))},
                      indent=2) + "\n"


def write_snapshot(path, sizes):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_snapshot(sizes))


def growth(old, new):
    """The outputs that are larger in `new` than in `old` by more than the tolerance (a new output is no growth)."""
    return sorted(k for k, v in new.items() if k in old and v > old[k] + TOLERANCE)


def differences(snapshot, current):
    """What differs between the snapshot and the current sizes, as lines; empty when they agree within the tolerance."""
    lines = []
    for name in sorted(set(snapshot) | set(current)):
        if name not in snapshot:
            lines.append("%s: %d bytes, not in the snapshot" % (name, current[name]))
        elif name not in current:
            lines.append("%s: in the snapshot (%d bytes), no longer measured" % (name, snapshot[name]))
        elif abs(current[name] - snapshot[name]) > TOLERANCE:
            lines.append("%s: %d bytes, the snapshot has %d (%s by %d)" % (
                name, current[name], snapshot[name], "above" if current[name] > snapshot[name] else "below",
                abs(current[name] - snapshot[name])))
    return lines


def scenario_sizes(sizes):
    """`{scenario: bytes}` over the outputs present in `sizes`."""
    return {name: sum(sizes[o] * n for o, n in parts if o in sizes) for name, parts in SCENARIOS.items()}


def scenario_tokens(sizes):
    return {name: sum(tokens(o, sizes[o]) * n for o, n in parts if o in sizes) for name, parts in SCENARIOS.items()}


def render_report(sizes):
    lines = ["%-34s %8s %8s" % ("output", "bytes", "tokens")]
    for name in sorted(sizes):
        lines.append("%-34s %8d %8d" % (name, sizes[name], tokens(name, sizes[name])))
    by_bytes, by_tokens = scenario_sizes(sizes), scenario_tokens(sizes)
    lines += ["", "%-34s %8s %8s" % ("scenario", "bytes", "tokens")]
    for name in SCENARIOS:
        lines.append("%-34s %8d %8d" % (name, by_bytes[name], by_tokens[name]))
    return "\n".join(lines) + "\n"


def render_compare(before, after):
    """Before and after per output and per scenario, with the saving (before minus after) in bytes and tokens."""
    head = "%-34s %8s %8s %8s %8s"
    lines = [head % ("output", "before", "after", "saved", "tokens")]
    for name in sorted(set(before) | set(after)):
        b, a = before.get(name), after.get(name)
        if b is None or a is None:
            lines.append("%-34s %8s %8s %8s %8s" % (name, "-" if b is None else b, "-" if a is None else a,
                                                    "new" if b is None else "gone", ""))
        else:
            lines.append(head % (name, b, a, b - a, tokens(name, b) - tokens(name, a)))
    sb, sa, tb, ta = scenario_sizes(before), scenario_sizes(after), scenario_tokens(before), scenario_tokens(after)
    lines += ["", head % ("scenario", "before", "after", "saved", "tokens")]
    for name in SCENARIOS:
        lines.append(head % (name, sb[name], sa[name], sb[name] - sa[name], tb[name] - ta[name]))
    lines += ["", "Bytes are what the tests hold; tokens are bytes divided by %s bytes per token for a build, a guide "
              "and any other output." % ", ".join(str(RATIOS[k]) for k in ("build", "guide", "command")),
              "A scenario sums the outputs an agent reads (the design files it opens are not counted)."]
    return "\n".join(lines) + "\n"


def _env():
    """The environment with every agent variable removed: the guide and `ready` differ by the calling agent."""
    env = dict(os.environ)
    names = {agents.SHARED_VARIABLE}
    for agent in agents.AGENTS:
        names.update(v for v in (agent.env, agent.session) if v)
    for name in names:
        env.pop(name, None)
    env["PYTHONPATH"] = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def _run(args, root, env):
    r = subprocess.run([sys.executable, "-m", "dq_design", *args, "--root", root], capture_output=True, env=env,
                       cwd=root)
    text = (r.stdout + r.stderr).decode("utf-8", errors="replace").replace("\r\n", "\n")
    # The folder of the repository is not part of the tool's output size.
    for form in {root, root.replace("\\", "/"), root.replace("/", "\\")}:
        text = text.replace(form, "<root>")
    return text


def _git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=measure", "-c", "user.email=measure@example.com",
                    "-c", "commit.gpgsign=false", *args], cwd=cwd, check=True, capture_output=True)


# "%P" stands for the fixture's subsystem prefix, written out when the files are made (a literal id here would be
# read as an id of this project by the source checks).
FIXTURE_FILES = {
    "design/example/design.md": """# Example

*Depends on:* nothing.
*Used by:* nothing.

## Decisions

- **%P-D1** *(approved)* The example service starts and says so.
- **%P-D2** *(proposed)* The example service stops cleanly.

## Questions

- **%P-Q1** *(todo)* Which port does the example service use?
""",
    "design/example/implementation.md": """# Example: implementation

*Subsystem `%P` (Example). Design: `design.md`. Implementation item IDs are `%P-I<n>`.*

*Status:* not started  (as of 2026-12-01)

## Seams

- *Needs:* nothing.
- *Offers:* the example service.

## Items

### %P-I1 Start

Summary: %P-I1 Status: todo Blocked By: Desc: The example service starts and says so.

- *Covers:* `%P-D1`
- *Deliverables:*
  - Code: `src/service.txt`
  - Manual: `none: README.md`
- *Done when:*
  - the service prints its name
- *Implementation Item Dependencies:*
- *Evidence:* pending

## Coverage

| Decision | Item | Test names |
|---|---|---|
| `%P-D1` | `%P-I1` | `px_d1_*` |
| `%P-D2` | none | no code: proposed |
""",
}


def make_fixture(root):
    """The fixture repository: what `init` writes, an approved and a proposed decision, an implementation item, committed and built."""
    env = _env()
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    _git(root, "init", "-q")
    r = subprocess.run([sys.executable, "-m", "dq_design", "init", "--root", root, "--force-human", "--yes",
                        "--name", "fixture", "--install-for", "none", "--no-hooks", "--no-agent-hooks"],
                       capture_output=True, env=env, cwd=root)
    if r.returncode != 0:
        raise RuntimeError("init failed on the measuring fixture: %s" % r.stderr.decode("utf-8", errors="replace"))
    for rel, text in FIXTURE_FILES.items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text.replace("%P", "PX"))
    with open(os.path.join(root, ".gitignore"), "a", encoding="utf-8", newline="\n") as fh:
        fh.write("target/\n")
    _run(["build"], root, env)  # writes the overview files, so that the measured `build --strict` is the steady state
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "fixture")
    _run(["build"], root, env)


def _measure_in(root):
    env = _env()
    sizes = {}
    names = dict(COMMANDS)
    for ref in [ln for ln in _run(["skill", "--references"], root, env).splitlines() if ln and ln[0] != " "]:
        names[REFERENCE + ref] = ["skill", "--reference", ref]
    for name, args in names.items():
        sizes[name] = len(_run(args, root, env).encode("utf-8"))
    return sizes


def collect(root=None):
    """`{output: bytes}` on the fixture, or on a copy of the repository `root`; nothing is written to `root`."""
    with tempfile.TemporaryDirectory(prefix="dq-measure-") as tmp:
        work = os.path.join(tmp, "repo")
        if root is None:
            os.makedirs(work)
            make_fixture(work)
        else:
            shutil.copytree(root, work, symlinks=True, ignore=shutil.ignore_patterns(
                ".venv", "venv", "node_modules", "target", "__pycache__", ".pytest_cache"))
        return _measure_in(os.path.realpath(work))
