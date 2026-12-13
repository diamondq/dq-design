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
"""What a goal needs, computed from the links of the design (MI-D23, MI-D25).

A goal names only its end points. From each the links are followed, and a link is one of two sorts. A *hard* link is
something the source cannot do without (an item's `Blocked By`, `Depends on items` and `Covers:`, a question's deciding
decisions, a folded or superseded id's successor). A *choice* is one of several things listed (what a goal or a change
names, the items covering a decision). `Excludes:` leaves a choice out silently; an excluded id reached by a hard link
stays a member and is reported as a violation, because the goal cannot be met without it.
"""
from collections import OrderedDict, deque

GOAL_FINISHED = {"done", "dropped"}


class Links:
    """The parts of the model a goal's membership is read from."""

    def __init__(self, items, tags, changes, goals, grammar):
        self.items, self.tags, self.changes, self.goals, self.grammar = items, tags, changes, goals, grammar
        self.covering = {}
        for ident, it in items.items():
            for d in it["covers"]:
                self.covering.setdefault(d, []).append(ident)

    def is_dead(self, ident):
        """Work that will not be done: a dropped item, question or goal, or a rejected change."""
        if ident in self.items:
            return self.items[ident]["status"] == "dropped"
        if ident in self.tags:
            return self.tags[ident]["word"] == "dropped"
        if ident in self.changes:
            return self.changes[ident]["status"] == "rejected"
        return ident in self.goals and self.goals[ident]["status"] == "dropped"

    def links(self, ident, excludes):
        """The (target, is_hard, excludes) links out of one id; `excludes` is what applies on the way there."""
        if ident in self.items:
            it = self.items[ident]
            hard = it["depends"] + it["blocked_by"] + it["covers"]
            return [(t, True, excludes) for t in hard]
        if ident in self.tags:
            t = self.tags[ident]
            out = []
            # A question pulls in only what answers it, never what it blocks; a superseded decision its successor.
            if t["word"] in ("settled by", "open proposed by", "folded into", "superseded by"):
                out = [(r, True, excludes) for r in t["refs"]]
            if self.grammar.md in ident and t["word"] != "superseded by":
                out += [(i, False, excludes) for i in self.covering.get(ident, [])]
            return out
        if ident in self.changes:
            c = self.changes[ident]
            if c["status"] == "folded into":
                return [(r, True, excludes) for r in self.grammar.change_re.findall(c["detail"])]
            return [(r, False, excludes) for r in c["spawned"]]
        if ident in self.goals:
            g = self.goals[ident]
            inner = excludes | frozenset(g["excludes"])  # a needed goal's own exclusions apply to what it needs
            return [(r, False, inner) for r in g["needs"]]
        return []  # a research topic, a bare subsystem prefix or an unknown id leads nowhere


def membership(goal_id, links):
    """(members, violations) of one goal. `members` maps each id to the chain of ids that first pulled it in, starting
    with the goal; `violations` lists (excluded id, chain) for every excluded id that a hard link reaches."""
    goal = links.goals[goal_id]
    start = frozenset(goal["excludes"])
    # (id, hard link, exclusions in force, chain, named in this goal's own Needs:)
    queue = deque((r, False, start, (goal_id, r), True) for r in goal["needs"])
    members, violations, seen, reported = OrderedDict(), [], set(), set()
    while queue:
        ident, hard, excludes, chain, named = queue.popleft()
        if ident == goal_id:
            continue  # a cycle of goals: the goal is not a member of itself
        if ident in excludes and not hard:
            continue
        dead = links.is_dead(ident)
        if dead and not named:
            continue  # reached through a link, work that will not be done is skipped (CX-D22)
        if ident in excludes and ident not in reported:
            reported.add(ident)
            violations.append((ident, chain))
        members.setdefault(ident, chain)
        if dead or (ident, excludes) in seen:
            continue
        seen.add((ident, excludes))
        for target, is_hard, inner in links.links(ident, excludes):
            queue.append((target, is_hard, inner, chain + (target,), False))
    return members, violations
