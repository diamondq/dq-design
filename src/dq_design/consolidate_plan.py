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
"""`dq-design consolidate --plan <id>...`: the set of decisions that must be consolidated together (TC-D153).

The set is the connected group of decisions linked by `modifies`, `modified by`, `replaces`, `replaced by` and `part of`
(the last both ways: a part names its head, and the head brings in every part, MI-D67). It includes approved and replaced
decisions and leaves out a decision that is already superseded; `see` and plain citations add nothing. The command only
reads: it prints the set and the instruction, and writes nothing.
"""
from .archive_move import _blocks, design_files
from .consolidate import GUIDE_LINE, _named, _read, clause_points
from .model.docs import read_tag_line, split_title
from .tag_grammar import ItemTag

LINK_CLAUSES = ("modifies", "modified by", "replaces", "part of")


class PlanError(Exception):
    """An id that is not a decision of the project."""


def read_decisions(grammar):
    """{id: record} for every decision of the design files: word, title, points (their number), links (the ids it names
    by the clauses of `LINK_CLAUSES` and by `replaced; by`), supersedes (the ids its `supersedes` clause names)."""
    out = {}
    for path in design_files(grammar):
        text = _read(path)
        lines = text.replace("\r\n", "\n").split("\n") if text else []
        for ident, word, start, end in _blocks(lines, grammar):
            if ident in out:
                continue
            read = read_tag_line(lines[start])
            links, supersedes, title = [], [], None
            if isinstance(read, ItemTag):
                for clause in LINK_CLAUSES:
                    links.extend(_named(read, clause))
                if word == "replaced":
                    links.extend(grammar.expand(read.clauses.get("by", "")))
                supersedes = _named(read, "supersedes")
                title = split_title(read.text)[0]
            out[ident] = {"word": word or "", "title": title or "", "points": len(clause_points(lines[start:end], grammar)),
                          "links": links, "supersedes": supersedes}
    return out


def plan_set(decisions, ids):
    """The ids of the set reached from `ids` over the links, in both directions, skipping a superseded decision (TC-D153
    (1)). Raises `PlanError` for an id that is no decision."""
    for ident in ids:
        if ident not in decisions:
            raise PlanError("%s is not a decision of this project" % ident)
    linked = {}
    for ident, rec in decisions.items():
        for other in rec["links"]:
            if other in decisions:
                linked.setdefault(ident, set()).add(other)
                linked.setdefault(other, set()).add(ident)
    seen, todo = set(), [i for i in ids if decisions[i]["word"] != "superseded"]
    while todo:
        ident = todo.pop()
        if ident in seen:
            continue
        seen.add(ident)
        todo.extend(o for o in linked.get(ident, ()) if o not in seen and decisions[o]["word"] != "superseded")
    return sorted(seen, key=_order)


def _order(ident):
    prefix, _, number = ident.rpartition("-D")
    return prefix, int(number) if number.isdigit() else 0


def pending(decisions, members):
    """{member id: [the ids of the decisions whose `supersedes` clause names it]} (TC-D153 (4))."""
    out = {}
    for ident, rec in sorted(decisions.items(), key=lambda kv: _order(kv[0])):
        for old in rec["supersedes"]:
            if old in members and ident not in members:
                out.setdefault(old, []).append(ident)
    return out


def run(grammar, ids):
    """`consolidate --plan <id>...` (TC-D153): prints the set and the instruction. Exit code 0, or 2 on an unknown id."""
    decisions = read_decisions(grammar)
    try:
        members = plan_set(decisions, list(dict.fromkeys(ids)))
    except PlanError as e:
        print("error: %s" % e)
        return 2
    waiting = pending(decisions, set(members))
    print(GUIDE_LINE)  # TC-D134 (2): the first line
    print("%d decision%s to consolidate together:" % (len(members), "" if len(members) == 1 else "s"))
    for ident in members:
        rec = decisions[ident]
        print("  %s  %s  %s  %d point%s" % (ident, rec["title"] or "(no title)", rec["word"] or "untagged", rec["points"],
                                           "" if rec["points"] == 1 else "s"))
    proposed = [i for i in members if decisions[i]["word"] == "proposed"]
    for ident in proposed:
        print("%s is proposed: it is settled first, before it is consolidated." % ident)
    for ident in members:
        if ident in waiting:
            print("%s is already named by the `supersedes` clause of %s." % (ident, ", ".join(waiting[ident])))
    print("Show the user this set and wait for the answer: they may name more starting ids but never narrow the set (TC-D158 (2)). Then write the "
          "new decision, with one `supersedes` clause naming the set and a clause map (`rationale/<new id>.md`, TC-D154), "
          "as `proposed`, carrying every part of the set that still holds. Write nothing before the user answers. Next: once the new decision and its map are written as `proposed`, "
          "run `dq-design consolidate --check-map <new id>` until it exits 0. %s" % GUIDE_LINE)
    return 0
