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
"""The timing report of `build`, `check` and `ready` (TC-D85, TC-I73).

A switch turns on a recorder: the environment variable `DQ_DESIGN_TIMINGS` (`1` prints the report, any other non-empty
value is a file path that also receives it as JSON) or the settings `[perf] timings` and `[perf] json`; the variable
wins. The recorder holds a `time.perf_counter` span for each phase, the number of git subprocess calls and the time in
them, and the counts of the run. The table goes to stderr at the end of the run, so stdout and the JSON of `ready` do
not change. With the switch off `_rec` is None: `span` returns one shared object that does nothing, and nothing is
printed or written. There is no dependency beyond the standard library (TR-D13).
"""
import json
import os
import sys
import threading
import time

ENV = "DQ_DESIGN_TIMINGS"
FORMAT = 1  # the version of the JSON the report writes
GIT_KINDS = ("blame_times", "last_change", "other")  # git calls are split by what asked for them (TC-R6)
_GIT_KIND_OF = {"blame": "blame_times", "log": "last_change"}  # the git subcommands of those two functions

_git_lock = threading.Lock()
_rec = None  # the active Recorder; None when the switch is off


class _NoSpan:
    """The span of a run with the switch off: shared, and does nothing."""
    __slots__ = ()

    def __enter__(self):
        return None

    def __exit__(self, *exc):
        return False


_NO_SPAN = _NoSpan()


class _Span:
    __slots__ = ("rec", "path", "start")

    def __init__(self, rec, name):
        self.rec = rec
        self.path = rec.stack + (name,)

    def __enter__(self):
        rec = self.rec
        rec.stack = self.path
        rec.spans.setdefault(self.path, [0.0, 0])  # inserted on entry, so a parent is listed before its children
        self.start = time.perf_counter()
        return None

    def __exit__(self, *exc):
        elapsed = time.perf_counter() - self.start
        rec = self.rec
        entry = rec.spans[self.path]
        entry[0] += elapsed
        entry[1] += 1
        rec.stack = self.path[:-1]
        return False


class Recorder:
    """What one run records: spans by path, git calls by kind, counts."""

    def __init__(self, show, json_path):
        self.show = show  # print the table to stderr
        self.json_path = json_path  # also write the JSON here, or None
        self.start = time.perf_counter()
        self.stack = ()
        self.spans = {}  # tuple of span names (outermost first) -> [seconds, entries]
        self.git = {kind: [0, 0.0] for kind in GIT_KINDS}  # kind -> [calls, seconds]
        self.counts = {}


def active():
    return _rec is not None


def span(name):
    """`with timing.span("parse docs"):` times the block under its parent span; nothing when the switch is off."""
    return _NO_SPAN if _rec is None else _Span(_rec, name)


def count(name, n=1):
    """Adds `n` to a count of the run."""
    if _rec is not None:
        _rec.counts[name] = _rec.counts.get(name, 0) + n


def git_call(args, seconds):
    """Records one git subprocess call; `args` is the argument list after `git` (the subcommand follows `-C <repo>`)."""
    rec = _rec
    if rec is None:
        return
    words = list(args)
    while words[:1] in (["-C"], ["-c"]):  # `-C <repo>`, and `-c safe.directory=*` on the retry of git.py
        words = words[2:]
    entry = rec.git[_GIT_KIND_OF.get(words[0] if words else "", "other")]
    with _git_lock:  # the git calls run side by side (TC-D87 (1))
        entry[0] += 1
        entry[1] += seconds


def enable(show=True, json_path=None):
    """Starts recording (a second call does nothing)."""
    global _rec
    if _rec is None:
        _rec = Recorder(show, json_path)


def enable_from_env(environ=None):
    """Starts recording when `DQ_DESIGN_TIMINGS` is set: `1` prints, any other non-empty value is also a JSON path."""
    value = (os.environ if environ is None else environ).get(ENV, "").strip()
    if value:
        enable(True, None if value == "1" else value)


def enable_from_config(cfg, root):
    """Starts recording when `[perf] timings` is true (the variable, read first, wins); the JSON path of the setting is
    relative to the project root."""
    if _rec is None and cfg.perf_timings:
        enable(True, os.path.join(root, *cfg.perf_json.split("/")) if cfg.perf_json else None)


def record_model(model, grammar):
    """The counts of the run, from the model and the docs folder (TC-D85 (2)); the number of design files is the files
    that define a design record item, because the git calls follow it (TC-R6)."""
    if _rec is None:
        return
    root = model["root"]
    count("decisions", sum(root[k] for k in ("d_approved", "d_proposed", "d_deferred", "d_superseded")))
    count("questions", sum(root[k] for k in ("q_done", "q_todo", "q_deferred", "q_superseded")))
    count("research topics", sum(root[k] for k in ("r_done", "r_todo", "r_deferred")))
    count("changes", len(model["changes"]))
    count("implementation items", sum(root[k] for k in ("i_done", "i_active", "i_todo", "i_blocked", "i_dropped", "i_superseded")))
    count("design files", len(set(model["defined"].values())))
    files = size = 0
    for dirpath, _, names in os.walk(grammar.docs):
        for name in names:
            if name.endswith(".md"):
                files += 1
                try:
                    size += os.path.getsize(os.path.join(dirpath, name))
                except OSError:
                    pass
    count("files", files)
    count("bytes", size)


def _report(rec, command, total):
    git_calls = sum(v[0] for v in rec.git.values())
    git_seconds = sum(v[1] for v in rec.git.values())
    top = sum(v[0] for path, v in rec.spans.items() if len(path) == 1)
    share = (lambda s: s / total if total > 0 else 0.0)
    return {
        "format": FORMAT,
        "command": command,
        "python": "%d.%d.%d" % sys.version_info[:3],
        "platform": sys.platform,
        "total_seconds": total,
        "phases": [{"path": list(path), "seconds": v[0], "share": share(v[0]), "calls": v[1]}
                   for path, v in rec.spans.items()],
        "outside_phases_seconds": max(total - top, 0.0),
        "git": {"calls": git_calls, "seconds": git_seconds, "share": share(git_seconds),
                "by": {kind: {"calls": v[0], "seconds": v[1]} for kind, v in rec.git.items()}},
        "counts": dict(rec.counts),
    }


def render_text(report):
    """The table: the phases (a phase includes the phases and the git calls inside it), git on its own, the counts."""
    lines = ["dq-design timings: %s, %.3f s in all" % (report["command"], report["total_seconds"]),
             "%-44s %9s %7s %6s" % ("phase (includes what is inside it, git too)", "seconds", "share", "calls")]
    for p in report["phases"]:
        name = "  " * (len(p["path"]) - 1) + p["path"][-1]
        lines.append("%-44s %9.3f %6.1f%% %6d" % (name, p["seconds"], 100 * p["share"], p["calls"]))
    outside = report["outside_phases_seconds"]
    share = outside / report["total_seconds"] if report["total_seconds"] > 0 else 0.0
    lines.append("%-44s %9.3f %6.1f%%" % ("(outside the phases)", outside, 100 * share))
    lines.append("%-44s %9s %7s %6s" % ("git subprocess calls (inside the phases)", "seconds", "share", "calls"))
    git = report["git"]
    lines.append("%-44s %9.3f %6.1f%% %6d" % ("all git calls", git["seconds"], 100 * git["share"], git["calls"]))
    for kind, v in git["by"].items():
        lines.append("%-44s %9.3f %6.1f%% %6d" % (
            "  " + kind, v["seconds"], 100 * v["seconds"] / report["total_seconds"] if report["total_seconds"] > 0 else 0.0,
            v["calls"]))
    if report["counts"]:
        lines.append("counts: " + ", ".join("%s %d" % (k, v) for k, v in report["counts"].items()))
    return "\n".join(lines) + "\n"


def finish(command):
    """Ends the run: prints the table to stderr and writes the JSON when asked, then switches the recorder off. A
    JSON file that cannot be written is said on stderr and does not fail the run."""
    global _rec
    rec, _rec = _rec, None
    if rec is None:
        return
    report = _report(rec, command, time.perf_counter() - rec.start)
    if rec.show:
        sys.stderr.write(render_text(report))
    if rec.json_path:
        try:
            folder = os.path.dirname(os.path.abspath(rec.json_path))
            os.makedirs(folder, exist_ok=True)
            with open(rec.json_path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(report, indent=2) + "\n")
        except OSError as e:
            print("error: cannot write the timings to %s: %s" % (rec.json_path, e), file=sys.stderr)
