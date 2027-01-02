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
"""Assembling the in-memory design model: counters, rollups, blocker ranking and subsystem build order."""
import glob
import os
import re
import sys
from collections import OrderedDict

from .. import config, git, timing
from ..grammar import ARCHIVE_FILE, RATIONALE_DIR
from .docs import check_references, classify_items, parse_archive, parse_changes, parse_diagram, parse_goals, parse_readme
from .impl import classify_impl, parse_impl

# The counters of one subsystem (and so of a layer and of the root, by addition).
FIELDS = [
    "c_open", "c_accepted", "c_done", "c_deferred", "c_rejected", "c_superseded", "c_blocked",
    "r_done", "r_todo", "r_deferred", "r_blocked",
    "q_done", "q_todo", "q_deferred", "q_superseded", "q_blocked",
    "d_approved", "d_proposed", "d_deferred", "d_superseded", "d_blocked",
    "i_done", "i_active", "i_todo", "i_blocked", "i_dropped", "i_superseded",
]
# The counter of each change status (by the fixed word of its role).
CHANGE_FIELD = {config.CANON_WORD["change"][role]: field for role, field in config.COUNTERS["change"].items()}
# The fields counted for the scope of a row, where it differs from the row's total (see own counts in build()).
CHANGE_FIELDS = [f for f in FIELDS if f.startswith("c_")]
# What a blocker is waiting on a person for (as opposed to a subsystem or another item).
WAITING_KINDS = ("open question", "proposed decision", "research todo")
# The changes listed below the overview's table (the closed ones are only counted, the deferred ones have a page of
# their own: OV-D14, OV-D15).
LIVE_CHANGE = ("open", "accepted", "blocked")  # OV-D71: the changes the overview lists below its table
# The kinds that can be deferred, each with a page of its own (OV-D15): (counter, page name, what one item is called).
DEFERRED_PAGES = [
    ("c_deferred", "changes", "change"),
    ("q_deferred", "questions", "question"),
    ("r_deferred", "research", "research topic"),
    ("d_deferred", "decisions", "decision"),
]


def zero():
    return OrderedDict((f, 0) for f in FIELDS)


def add(into, other):
    for f in FIELDS:
        into[f] += other[f]


def percent(c):
    """Implemented = done / (done + active + todo + blocked); None when nothing is planned."""
    planned = sum(c[f] for f in ("i_done", "i_active", "i_todo", "i_blocked"))
    return None if planned == 0 else 100.0 * c["i_done"] / planned


def attach_counts(node, layer_totals, counts):
    """Gives every box of the diagram its counters (`c`) and its completion (`pct`, None without implementation items)."""
    c = zero()
    if "children" in node:
        for ch in node["children"]:
            attach_counts(ch, layer_totals, counts)
        if node["id"] in layer_totals:
            add(c, layer_totals[node["id"]])
        else:
            if node["id"] in counts:
                add(c, counts[node["id"]])
            for ch in node["children"]:
                add(c, ch["c"])
    elif node["id"] in counts:
        add(c, counts[node["id"]])
    node["c"] = c
    node["pct"] = percent(c)


def blocker_kind(ident, prefixes, tags, impl_status):
    """What a name in a Blocked By list is: a question, a decision, a research topic, an implementation item or a subsystem."""
    t = tags.get(ident)
    if t:
        if t["word"] == "todo":  # a question and a research topic share the word (MI-D37 (3)); the kind is in the id
            return "open question" if re.search(r"-Q\d+$", ident) else "research todo"
        return {"proposed": "proposed decision"}.get(t["word"], "already " + t["word"])
    if ident in impl_status:
        return "implementation item (%s)" % impl_status[ident]
    if ident in prefixes:
        return "subsystem"
    return "other"


def rank_blockers(blocked, prefixes, tags, impl_status):
    """Everything named in a Blocked By list, with the items it holds up, most items first."""
    by = OrderedDict()
    for b in blocked:
        for ref in b["blocked_by"]:
            by.setdefault(ref, []).append(b["id"])
    out = []
    for ref, items in by.items():
        kind = blocker_kind(ref, prefixes, tags, impl_status)
        t = tags.get(ref)
        out.append({"id": ref, "kind": kind, "waiting": kind in WAITING_KINDS, "items": items,
                    "where": t["where"] if t else None,
                    "title": t["title"] if t else None})  # MI-D54 (2): an added key
    out.sort(key=lambda x: (-len(x["items"]), x["id"]))
    return out


def build_order(layers, grammar):
    """The build order of the subsystems, derived from the implementation items' 'Implementation Item Dependencies' (nothing is written by hand).

    Returns a list of steps, lowest first. A step is {"members": [prefixes], "needs": {prefix: [prefixes it builds on]},
    "done": n, "total": n}. Subsystems that depend on each other (a cycle) share a step and are built together behind
    their seams; a step comes after every step its members depend on. Only subsystems with an implementation.md count."""
    subs = OrderedDict((s["prefix"], s) for l in layers for s in l["subsystems"])
    edges, counts = {}, {}
    for p, s in subs.items():
        if not s["impl"]:
            continue
        items = parse_impl(os.path.join(grammar.repo, s["impl"]), grammar)["items"]
        counts[p] = (sum(1 for i in items if i["status"] == "done"), len(items))
        edges[p] = {d.split("-")[0] for i in items for d in i["depends"]}
    for p in edges:
        edges[p] = {q for q in edges[p] if q != p and q in edges}
    # Tarjan's strongly connected components.
    index, low, stack, on, comps, n = {}, {}, [], set(), [], [0]

    def visit(v):
        index[v] = low[v] = n[0]
        n[0] += 1
        stack.append(v)
        on.add(v)
        for w in sorted(edges[v]):
            if w not in index:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            comps.append(sorted(comp))

    for v in edges:
        if v not in index:
            visit(v)
    where = {m: k for k, c in enumerate(comps) for m in c}
    level = {}

    def depth(k):
        if k not in level:
            below = {where[w] for m in comps[k] for w in edges[m]} - {k}
            level[k] = 1 + max((depth(j) for j in below), default=-1)
        return level[k]

    steps = {}
    for k in range(len(comps)):
        steps.setdefault(depth(k), []).extend(comps[k:k + 1])
    out = []
    for lv in sorted(steps):
        for comp in sorted(steps[lv]):
            needs = {m: sorted(w for w in edges[m] if w not in comp) for m in comp}
            out.append({"level": lv + 1, "members": comp, "needs": needs,
                        "done": sum(counts[m][0] for m in comp), "total": sum(counts[m][1] for m in comp)})
    return out


def _attach_archives(grammar, paths, seen_design, tags, warn):
    """MI-D48 (1), (5): attaches each entry of an archive.md to the stub of the same id in the design.md of the same folder,
    as that decision's full text. Returns ({id: entry}, [orphans]); an orphan is {id, file, line}, an entry with no stub
    there (`archive-orphan` is CX-D35's finding). An entry defines no id, so nothing is defined twice; an id with two
    entries in one file is a warning, and the first is kept."""
    archive, orphans = {}, []
    for path in sorted(paths):
        rel = grammar.rel(path)
        folder = rel.rsplit("/", 1)[0] if "/" in rel else ""
        for e in parse_archive(path, grammar):
            ident = e["id"]
            owner = seen_design.get(ident)
            t = tags.get(ident)
            if not (owner and t and t["stub"] and owner.rsplit("/", 1)[0] == folder):
                orphans.append({"id": ident, "file": rel, "line": e["line"]})
            elif ident in archive:
                warn("%s has two entries in %s (lines %d and %d)" % (ident, rel, archive[ident]["line"], e["line"]))
            else:
                archive[ident] = {"file": rel, "line": e["line"], "body_line": e["body_line"],
                                  "end_line": e["end_line"], "lines": e["lines"]}
                t["archived"] = True
    return archive, orphans


def _fill_stale(grammar, layers):
    """The stale signal of each subsystem: when it last changed, and the oldest thing waiting on a person (by the
    commit that last touched the line that names it). The git calls are independent and read-only, so they run side
    by side (TC-D87 (1))."""
    subs = [s for layer in layers for s in layer["subsystems"]]
    wanted = {}  # TC-D87 (3): only the lines that name a waiting item are blamed
    for s in subs:
        for w in s["waiting"]:
            wanted.setdefault(w["path"], set()).add(w["line"])
    paths = sorted(wanted)
    calls = [(git.last_changes, (grammar.repo, [s["files"] for s in subs]))]  # TC-D87 (2): one pass for all
    calls += [(git.blame_lines, (grammar.repo, p, wanted[p])) for p in paths]
    results = git.parallel(calls)
    blame = dict(zip(paths, results[1:]))
    for s, last in zip(subs, results[0]):
        s["stale"]["last"] = last
        dated = [(blame[w["path"]][w["line"]], w["ident"]) for w in s["waiting"] if w["line"] in blame[w["path"]]]
        if dated:
            s["stale"]["oldest"] = min(dated)


def _is_rationale_path(rel, grammar):
    """True for a file in a `rationale/` folder under the docs folder, outside the history folder (MI-D52 (1), (5))."""
    parts = ("/" + rel).split("/")[:-1]
    return RATIONALE_DIR in parts and grammar.cfg.history_dir not in parts


def _rationale_map(grammar, tags, rationale_files):
    """{decision id: path of `rationale/<id>.md`} for each decision whose tag says `rationale` and whose file exists
    (MI-D52 (2)): no file means no entry. The folder is the one beside the file that defines the decision."""
    have = set(rationale_files)
    out = {}
    for ident, t in tags.items():
        if not t.get("rationale"):
            continue
        folder = t["where"].rsplit(":", 1)[0].rsplit("/", 1)[0] if "/" in t["where"] else ""
        path = "%s/%s/%s.md" % (folder, RATIONALE_DIR, ident) if folder else "%s/%s.md" % (RATIONALE_DIR, ident)
        if path in have:
            out[ident] = path
    return out


def derive_revisitable(layers, changes, tags, seen_design):
    """MI-D56 (3): a deferred record with `until <ids>` is revisitable when every record it names is no longer
    `deferred`, whatever it is instead; an id that does not exist makes it not revisitable. Derived on every run and
    written nowhere: it sets `revisitable` on each deferred record of a subsystem and on each deferred change (a record
    without the clause, and one that names nothing, is never revisitable)."""
    status = {c["id"]: c["status"] for c in changes if c["status"] is not None}

    def left_deferred(ident):
        if ident in status:
            return status[ident] != "deferred"
        if ident in tags:
            return tags[ident]["word"] != "deferred"
        return ident in seen_design  # registered under history/: not counted, so not deferred

    def revisitable(until):
        return bool(until) and all(left_deferred(i) for i in until)

    for layer in layers:
        for s in layer["subsystems"]:
            for d in s["deferred"]:
                d["revisitable"] = revisitable(d["until"])
    for c in changes:
        c["revisitable"] = c["status"] == "deferred" and revisitable(c["until"])


def build(grammar, git_age=True):
    """Reads the design tree described by `grammar` and returns the complete in-memory model.

    With `git_age` false the model has no git ages, as with `[status] git_age = false` (OV-D50, TC-D87 (5))."""
    git_age = git_age and grammar.cfg.status_git_age  # OV-D50: with the setting off no git call is made
    problems = []
    tags = {}         # design record item id -> its parsed status tag, for the reference checks
    impl_status = {}  # implementation item id -> its status

    def warn(msg):
        problems.append(msg)
        print("warning: " + msg, file=sys.stderr)

    with timing.span("parse docs"):  # TC-D85 (2): the readme, the design files, the implementation files, the rest
        layers = parse_readme(grammar)
    counts = {}
    for layer in layers:
        for s in layer["subsystems"]:
            counts[s["prefix"]] = zero()
    seen_design, seen_impl = {}, {}
    waiting, files, deferred, blocked_tags = {}, {}, {}, {}
    malformed = []  # the lines that break the grammar of a design record item, for the checks (CX-D30)
    blocked = []
    archive_paths = []  # MI-D48 (5): the archive.md files, registered and not counted
    rationale_paths = []  # MI-D52 (5): the rationale/*.md files, registered and not counted
    # Design record items live in design.md and in the subsystem's other files (process.md, wasm.md, ...), so read
    # every markdown file once and attribute each design record item by its prefix. implementation.md holds only
    # Summary lines, and the files at the top of docs/ only describe the rules.
    for path in sorted(glob.glob(os.path.join(grammar.docs, "**", "*.md"), recursive=True)):
        r = os.path.relpath(path, grammar.docs).replace("\\", "/")
        if r in grammar.top_level or os.path.basename(path) == grammar.cfg.implementation_file:
            continue
        if os.path.basename(path) == ARCHIVE_FILE and "/%s/" % grammar.cfg.history_dir not in "/" + r:
            archive_paths.append(path)  # MI-D48 (1): an entry is not a definition, so the file is not read for ids
            continue
        if _is_rationale_path(r, grammar):  # MI-D52 (5): registered, not counted, holds no definition
            rationale_paths.append(path)
            continue
        with timing.span("parse docs"):
            classify_items(path, counts, seen_design, waiting, files,
                           history="/%s/" % grammar.cfg.history_dir in "/" + r,
                           grammar=grammar, tags=tags, warn=warn, deferred=deferred,
                           blocked_tags=blocked_tags, malformed=malformed)
    archive, archive_orphans = _attach_archives(grammar, archive_paths, seen_design, tags, warn)
    archive_files = sorted(grammar.rel(p) for p in archive_paths)
    rationale_files = sorted(grammar.rel(p) for p in rationale_paths)
    rationale = _rationale_map(grammar, tags, rationale_files)
    for layer in layers:
        for s in layer["subsystems"]:
            folder = os.path.join(grammar.repo, s["folder"])
            design = os.path.join(folder, grammar.cfg.design_file)
            arch = os.path.join(folder, ARCHIVE_FILE)
            s["archive"] = grammar.rel(arch) if grammar.rel(arch) in archive_files else None  # MI-D48, OV-D59 (5)
            impl = os.path.join(folder, grammar.cfg.implementation_file)
            s["design"] = grammar.rel(design) if os.path.exists(design) else None
            s["impl"] = grammar.rel(impl) if os.path.exists(impl) else None
            if not s["design"]:
                warn("%s: no %s in %s" % (s["prefix"], grammar.cfg.design_file, s["folder"]))
            if s["impl"]:
                with timing.span("parse docs"):
                    classify_impl(impl, counts, seen_impl, blocked, grammar, impl_status, warn)
            # The stale signal: when the subsystem last changed, and the oldest thing waiting on a
            # person (by the commit that last touched the line that names it).
            own = sorted(files.get(s["prefix"], set()) | {p for p in (s["design"], s["impl"], s["archive"]) if p})
            prefix_dir = grammar.rel(os.path.join(folder, RATIONALE_DIR)) + "/"
            own = sorted(set(own) | {p for p in rationale_files if p.startswith(prefix_dir)})
            s["files"] = own
            s["stale"] = {"last": None, "oldest": None}
            s["waiting"] = waiting.get(s["prefix"], [])
            s["deferred"] = deferred.get(s["prefix"], [])
            s["blocked_tags"] = blocked_tags.get(s["prefix"], [])
    if git_age:
        _fill_stale(grammar, layers)
    check_references(set(seen_design), tags, warn)
    # Changes are counted at their scope: the project (the root row), a layer or a subsystem. A row's total holds its
    # own changes and those of the rows under it; `own` holds only its own.
    with timing.span("parse docs"):
        changes = parse_changes(grammar)
    root_own = zero()
    layer_own = {l["letter"]: zero() for l in layers}
    seen_change = {}
    for c in changes:
        # An unreadable Summary line is `change-malformed` (CX-D33), a finding the baseline may hold, not a problem here.
        if c["id"] is None:
            continue
        if c["id"] in seen_change:
            warn("%s is defined twice (%s and %s)" % (c["id"], seen_change[c["id"]], c["file"]))
            c["duplicate"] = True
            continue
        seen_change[c["id"]] = c["file"]
        if c["status"] is None:
            continue
        into = root_own if c["scope"] == "project" else layer_own.get(c["scope"]) or counts.get(c["scope"])
        if into is not None:
            into[CHANGE_FIELD[c["status"]]] += 1
    root = zero()
    add(root, root_own)
    root_stale = {"last": None, "oldest": None}
    for layer in layers:
        layer["total"] = zero()
        layer["own"] = layer_own[layer["letter"]]
        add(layer["total"], layer["own"])
        layer["stale"] = {"last": None, "oldest": None}
        for s in layer["subsystems"]:
            s["c"] = counts[s["prefix"]]
            s["blocked"] = [b for b in blocked if b["prefix"] == s["prefix"]]
            add(layer["total"], s["c"])
            for t in (layer["stale"], root_stale):
                if s["stale"]["last"] and (t["last"] is None or s["stale"]["last"] > t["last"]):
                    t["last"] = s["stale"]["last"]
                if s["stale"]["oldest"] and (t["oldest"] is None or s["stale"]["oldest"] < t["oldest"]):
                    t["oldest"] = s["stale"]["oldest"]
        add(root, layer["total"])
    with timing.span("parse docs"):
        diagram = parse_diagram(grammar)
    layer_totals = {l["letter"]: l["total"] for l in layers}
    for g in diagram["groups"]:
        attach_counts(g, layer_totals, counts)
    blockers = rank_blockers(blocked, set(counts), tags, impl_status)
    change_files_list, changes = changes, [c for c in changes if c["id"] and not c.get("duplicate")]
    for c in changes:
        c["refs"] = list(c["until"]) if c["status"] == "deferred" else []  # `deferred; until XX-Qn` (OV-D15, OV-D68)
    derive_revisitable(layers, changes, tags, seen_design)
    for layer in layers:
        layer["changes"] = [c for c in changes if c["scope"] == layer["letter"]]
        for s in layer["subsystems"]:
            s["changes"] = [c for c in changes if c["scope"] == s["prefix"]]
    goals, seen_goal = [], {}  # MI-D22
    with timing.span("parse docs"):
        goal_files_list = parse_goals(grammar)
    for g in goal_files_list:
        if g["id"] is None:  # an unreadable Summary line is `goal-malformed` (CX-D33)
            continue
        if g["id"] in seen_goal:
            warn("%s is defined twice (%s and %s)" % (g["id"], seen_goal[g["id"]], g["file"]))
            continue
        seen_goal[g["id"]] = g["file"]
        goals.append(g)
    defined = {**seen_design, **seen_impl, **seen_change, **seen_goal}  # id -> the file that defines it (OV-D11)
    order = build_order(layers, grammar)
    return {
        "layers": layers,
        "root": root,
        "root_own": root_own,
        "root_stale": root_stale,
        "git_age": git_age,  # OV-D50
        "blocked": blocked,
        "blockers": blockers,
        "diagram": diagram,
        "seen": seen_design,
        "tags": tags,
        "archive": archive,  # MI-D48: id -> the entry (file, line, body_line, end_line, lines) attached to its stub
        "archive_files": archive_files,
        "rationale": rationale,  # MI-D52 (2): decision id -> the rationale file it says it has and that exists
        "rationale_files": rationale_files,  # MI-D52 (5): every file in a rationale folder, registered and not counted
        "archive_orphans": archive_orphans,  # entries whose stub is not in the design.md of the same folder
        "impl_status": impl_status,
        "problems": problems,
        "malformed": malformed,
        "changes": changes,
        "change_files": change_files_list,
        "goals": goals,
        "goal_files": goal_files_list,
        "defined": defined,
        "order": order,
    }
