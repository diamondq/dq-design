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
"""What a goal needs, computed from the links of the design (MI-D23, MI-D25, MI-D28, MI-D29).

A goal names only its end points. From each the links are followed, and a link is one of two sorts. A *hard* link is
something the source cannot do without (an implementation item's `Blocked By`, `Implementation Item Dependencies` and `Covers:`, a question's deciding
decisions, a folded or superseded id's successor). A *choice* is one of several things listed (what a goal or a change
names, the implementation items covering a decision). `Excludes:` leaves a choice out silently; an excluded id reached by a hard link
stays a member and is reported as a violation, because the goal cannot be met without it.

A decision pulls in the implementation items that cover it only when its *whole* implementation is meant: a goal's `Needs:`, or a change
or question named there, leads to it. Past an implementation item's own links it is not, since covering the same decision does not make
one implementation item depend on another (MI-D28). A needed goal that is already done is not followed (MI-D29).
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
        """Work that will not be done: a dropped implementation item, question or goal, or a rejected change."""
        if ident in self.items:
            return self.items[ident]["status"] in ("dropped", "superseded")  # CX-D65 (1)
        if ident in self.tags:
            return self.tags[ident]["word"] == "dropped"
        if ident in self.changes:
            return self.changes[ident]["status"] == "rejected"
        return ident in self.goals and self.goals[ident]["status"] == "dropped"

    def links(self, ident, excludes, whole):
        """The (target, is_hard, excludes, whole) links out of one id; `excludes` is what applies on the way there, and
        `whole` whether a decision reached this way pulls in the implementation items that cover it (MI-D28)."""
        if ident in self.items:
            it = self.items[ident]
            hard = it["depends"] + it["blocked_by"] + it["covers"]
            # Builds On (MI-D34) is a link that is not hard: an excluded id reached this way is left out silently.
            return [(t, True, excludes, False) for t in hard] + [(t, False, excludes, False) for t in it["builds_on"]]
        if ident in self.tags:
            t = self.tags[ident]
            out = []
            # A question pulls in only what answers it, never what it blocks; a superseded decision its successor.
            # (`done; by`, `todo; proposed by` and `superseded; by`; MI-D37 (5)).
            if t["word"] in ("done", "todo", "superseded", "replaced"):  # MI-D64 (2): a replaced one too
                out = [(r, True, excludes, whole) for r in t["by"] + t["proposed_by"]]
            if whole and self.grammar.md in ident and t["word"] not in ("superseded", "replaced"):
                out += [(i, False, excludes, whole) for i in self.covering.get(ident, [])]
            return out
        if ident in self.changes:
            c = self.changes[ident]
            if c["status"] == "superseded":
                return [(r, True, excludes, whole) for r in self.grammar.change_re.findall(c["detail"])]
            return [(r, False, excludes, whole) for r in c["spawned"]]
        if ident in self.goals:
            g = self.goals[ident]
            if g["status"] == "done":
                return []  # one finished member: work written since it was closed does not reopen it (MI-D29)
            inner = excludes | frozenset(g["excludes"])  # a needed goal's own exclusions apply to what it needs
            return [(r, False, inner, True) for r in g["needs"]]
        return []  # a research topic, a bare subsystem prefix or an unknown id leads nowhere


def membership(goal_id, links):
    """(members, violations) of one goal. `members` maps each id to the chain of ids that first pulled it in, starting
    with the goal; `violations` lists (excluded id, chain) for every excluded id that a hard link reaches."""
    goal = links.goals[goal_id]
    start = frozenset(goal["excludes"])
    # (id, hard link, exclusions in force, whole decision meant, chain, named in this goal's own Needs:)
    queue = deque((r, False, start, True, (goal_id, r), True) for r in goal["needs"])
    members, violations, seen, reported = OrderedDict(), [], set(), set()
    while queue:
        ident, hard, excludes, whole, chain, named = queue.popleft()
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
        # Followed again when reached the other way, so the result does not depend on which way is followed first.
        if dead or (ident, excludes, whole) in seen:
            continue
        seen.add((ident, excludes, whole))
        for target, is_hard, inner, meant in links.links(ident, excludes, whole):
            queue.append((target, is_hard, inner, meant, chain + (target,), False))
    return members, violations
