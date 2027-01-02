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
"""The clause map of a consolidation: reading it and checking it (TC-D154).

The section `## Clause map` of `rationale/<new id>.md` has one row per old point:
`- <old id> (<n>) -> <new id> (<m>), <new id> (<k>)` or `- <old id> (<n>) -> dropped: <reason>`; a decision with no
numbered points has one row, `- <old id> -> ...` (TC-D154 (2)). Across a group (MI-D67) every old point has a row, each
target is a point of the named new decision, each drop has a reason and is listed once, and no point is both carried and
dropped (TC-D154 (3), (4)). Whether a reason is true, or a carried point keeps the meaning, is not checked (TC-D154 (5)).
"""
import os
import re

from .archive_move import design_files, _blocks
from .consolidate import clause_points, decision_lines, _read
from .grammar import RATIONALE_DIR

SECTION = "## Clause map"
MISSING = " has no row in the clause map"  # the ending of the message of a point with no row (`--check-map` says what to write)
_ID = r"[A-Z]{2,3}-D[1-9]\d*"
ROW_RE = re.compile(r"^-\s+(?P<old>%s)(?:\s+\((?P<n>\d+)\))?\s*->\s*(?P<rest>.*?)\s*$" % _ID)
TARGET_RE = re.compile(r"^(?P<id>%s)(?:\s+\((?P<m>\d+)\))?$" % _ID)
DROP_RE = re.compile(r"^dropped\s*:\s*(?P<reason>.*)$")


def read_rows(lines):
    """([row], [problem]) of the section `## Clause map` of the lines of a rationale file. A row is
    {old, point (int or None), targets [(id, int or None)], drop (the reason, or None when carried), line (from 1)}; a
    problem is (line number, message). A line of the section that is no bullet is text and is skipped."""
    rows, problems, inside = [], [], False
    for i, line in enumerate(lines, 1):
        if line.startswith("## "):
            inside = line.strip() == SECTION
            continue
        if not inside or not line.lstrip().startswith("- "):
            continue
        m = ROW_RE.match(line.strip())
        if not m:
            problems.append((i, "the row `%s` is not `- <old id> (<n>) -> <new id> (<m>)` or `- <old id> (<n>) -> dropped: "
                                "<reason>`" % line.strip()))
            continue
        row = {"old": m.group("old"), "point": int(m.group("n")) if m.group("n") else None, "targets": [], "drop": None,
               "line": i}
        rest = m.group("rest")
        d = DROP_RE.match(rest)
        if d:
            row["drop"] = d.group("reason").strip()
        else:
            for part in [p.strip() for p in rest.split(",")]:
                t = TARGET_RE.match(part)
                if not t:
                    problems.append((i, "the target `%s` of a row is not `<new id> (<m>)`" % part))
                    break
                row["targets"].append((t.group("id"), int(t.group("m")) if t.group("m") else None))
            else:
                rows.append(row)
                continue
            continue
        rows.append(row)
    return rows, problems


def rationale_path(grammar, ident):
    """The path `<folder of design.md>/rationale/<id>.md` of the decision `ident`, or None when no design.md holds it."""
    for path in design_files(grammar):
        text = _read(path)
        lines = text.replace("\r\n", "\n").split("\n") if text else []
        if any(found == ident for found, _w, _s, _e in _blocks(lines, grammar)):
            return os.path.join(os.path.dirname(path), RATIONALE_DIR, ident + ".md")
    return None


def _points(grammar, ident, cache):
    if ident not in cache:
        lines = decision_lines(grammar, ident)
        cache[ident] = None if lines is None else clause_points(lines, grammar)
    return cache[ident]


def read_group(grammar, group):
    """({new id: rows}, [(new id, line number, message)]) read from the rationale file of each decision of `group`. A
    decision with no file or no section has no rows."""
    rows, problems = {}, []
    for new in group:
        path = rationale_path(grammar, new)
        text = _read(path) if path and os.path.isfile(path) else None
        found, bad = read_rows(text.replace("\r\n", "\n").split("\n")) if text else ([], [])
        rows[new] = found
        problems.extend((new, n, msg) for n, msg in bad)
    return rows, problems


def check_rows(rows, old, group, old_points, new_points):
    """The messages (strings) of a map against the set of old decisions `old`, the new decisions `group`, and the points
    of each ({id: {n: text}}, or None for a decision that is not found). `rows` is {new id: [row]} (TC-D154 (3), (4))."""
    out = []
    carried, dropped = {}, {}
    for new, rs in rows.items():
        for r in rs:
            where = "%s line %d" % (new, r["line"])
            pts = old_points.get(r["old"])
            if r["old"] not in old or pts is None:
                out.append("%s: %s is not a decision of the old set" % (where, r["old"]))
                continue
            if pts and r["point"] is None:
                out.append("%s: %s has numbered points, so a row names one: `%s (<n>)`" % (where, r["old"], r["old"]))
                continue
            if not pts and r["point"] is not None:
                out.append("%s: %s has no numbered points, so its row is `- %s -> ...`" % (where, r["old"], r["old"]))
                continue
            if r["point"] is not None and r["point"] not in pts:
                out.append("%s: %s has no point (%d)" % (where, r["old"], r["point"]))
                continue
            key = (r["old"], r["point"])
            if r["drop"] is not None:
                if not r["drop"]:
                    out.append("%s: the drop of %s has no reason" % (where, _name(key)))
                if key in dropped:
                    out.append("%s: the drop of %s is also listed in %s" % (where, _name(key), dropped[key]))
                dropped.setdefault(key, where)
                continue
            carried.setdefault(key, where)
            for tid, m in r["targets"]:
                if tid not in group:
                    out.append("%s: %s is not a decision of this group" % (where, tid))
                    continue
                tp = new_points.get(tid)
                if tp is None:
                    out.append("%s: %s is not found" % (where, tid))
                elif tp and m is None:
                    out.append("%s: %s has numbered points, so a target names one: `%s (<m>)`" % (where, tid, tid))
                elif not tp and m is not None:
                    out.append("%s: %s has no numbered points, so a target is `%s` alone" % (where, tid, tid))
                elif m is not None and m not in tp:
                    out.append("%s: %s has no point (%d)" % (where, tid, m))
    for key in sorted(set(carried) & set(dropped)):
        out.append("%s is both carried (%s) and dropped (%s)" % (_name(key), carried[key], dropped[key]))
    for ident in old:
        pts = old_points.get(ident)
        if pts is None:
            out.append("%s is not found in a design.md or an archive.md" % ident)
            continue
        for n in (sorted(pts) if pts else [None]):
            if (ident, n) not in carried and (ident, n) not in dropped:
                out.append(_name((ident, n)) + MISSING)
    return out


def _name(key):
    return key[0] if key[1] is None else "%s (%d)" % key


def check_group(grammar, group, old):
    """The messages of the clause map of the new decisions `group` (the head and its parts) against the old decisions
    `old`: the rows read from the rationale files, then `check_rows`. Empty when the map is complete (TC-D154)."""
    rows, problems = read_group(grammar, group)
    out = ["%s line %d: %s" % p for p in problems]
    cache = {}
    old_points = {i: _points(grammar, i, cache) for i in set(old) | {r["old"] for rs in rows.values() for r in rs}}
    new_points = {i: _points(grammar, i, cache) for i in group}
    return out + check_rows(rows, list(old), list(group), old_points, new_points)


class ClauseMap:
    """The rows of the clause maps of a group, as `consolidate --finalize` reads them (TC-D155): {new id: [row]} in the order
    of `group`. Empty (`bool` false) when no row was written."""

    def __init__(self, rows, group):
        self.group = list(group)
        self.rows = {new: list(rs) for new, rs in rows.items()}
        self._by_key = {}
        for new in self.group:
            for r in self.rows.get(new, ()):
                self._by_key.setdefault((r["old"], r["point"]), []).append((new, r))

    def __bool__(self):
        return bool(self._by_key)

    def row(self, old, n):
        """(new id of the file, row) of the first row for the point `n` of `old` (None: the whole decision), or None."""
        found = self._by_key.get((old, n))
        return found[0] if found else None

    def drop_reason(self, old, n):
        """The reason of the drop of the point `n` of `old`, or None when the point is not dropped or has no row."""
        for _new, r in self._by_key.get((old, n), ()):
            if r["drop"] is not None:
                return r["drop"]
        return None

    def whole_dropped(self, old):
        """True when the row of `old` with no point is a drop (`OLD -> dropped: <reason>`, TC-D158 (5))."""
        return self.drop_reason(old, None) is not None

    def dropped(self):
        """{old id: {points dropped}} of the rows that drop a point (None stands for the whole decision); only the old
        decisions that have a dropped point are keys (TC-D156)."""
        out = {}
        for (old, n), found in self._by_key.items():
            if any(r["drop"] is not None for _new, r in found):
                out.setdefault(old, set()).add(n)
        return out

    def news_of(self, old):
        """The new decisions that take a point of `old` (or the whole of it), each once, in the order of the group (TC-D155
        (1)); empty when the map has none."""
        found = {t for rs in self.rows.values() for r in rs if r["old"] == old and r["drop"] is None for t, _m in r["targets"]}
        return sorted(found, key=self._rank)

    def _rank(self, ident):
        return (self.group.index(ident) if ident in self.group else len(self.group), ident)

    def targets(self, old, numbers):
        """[(new id, (points))] that the points `numbers` of `old` map to, joined per new decision (each point once, in order),
        the decisions in order of first appearance; a target with no point has `()`. None when `numbers` is empty or a number
        has no row or is dropped (TC-D155 (1), (3), (4))."""
        if not numbers:
            return None
        points = {}
        for n in numbers:
            rows = [r for _new, r in self._by_key.get((old, n), ()) if r["drop"] is None]
            if not rows:
                return None
            for r in rows:
                for tid, m in r["targets"]:
                    points.setdefault(tid, set())
                    if m is not None:
                        points[tid].add(m)
        return [(tid, tuple(sorted(points[tid]))) for tid in sorted(points, key=self._rank)]

    def describe(self, old, n):
        """The map row of the point `n` of `old` as text, for a block, or None when there is none."""
        found = self._by_key.get((old, n))
        if not found:
            return None
        new, r = found[0]
        name = old if n is None else "%s (%d)" % (old, n)
        if r["drop"] is not None:
            return "%s -> dropped: %s (%s line %d)" % (name, r["drop"], new, r["line"])
        return "%s -> %s (%s line %d)" % (name, ", ".join(t if m is None else "%s (%d)" % (t, m) for t, m in r["targets"]),
                                          new, r["line"])


def load_map(grammar, group):
    """The `ClauseMap` of the new decisions `group`, read from their rationale files."""
    rows, _problems = read_group(grammar, list(group))
    return ClauseMap(rows, group)
