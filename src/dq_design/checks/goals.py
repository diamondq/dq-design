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
"""Checks of goal files and of what goals need (CX-D22). Unknown ids and numbering gaps are the ordinary `dangling-ref`
and `id-gap` of the cross-file checks."""
import datetime
import glob
import os
import re
from collections import OrderedDict

from ..model.goals import Links, membership
from ..model.ready import is_member_finished

SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _is_date(text):
    if not DATE.match(text):
        return False
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return False
    return True


def _format_checks(model, grammar, adv):
    """Every goal file on its own: heading, Summary line, name, folder and Created date (MI-D22, MI-D25)."""
    cfg, word = grammar.cfg, grammar.cfg.goal_word
    folder = os.path.join(grammar.docs, *cfg.goals_folder.split("/"))
    for path in sorted(glob.glob(os.path.join(folder, "*", "**", "*.md"), recursive=True)):
        if os.path.basename(path).lower() != "readme.md":
            adv("goal-file-name", "%s is in a folder under the %s folder, which is flat, so it is not read; git mv it "
                "to %s/%s" % (grammar.rel(path), word, grammar.rel(folder), os.path.basename(path)))
    for g in model.get("goal_files", []):
        if g["id"] is None:
            adv("goal-summary", "%s has no '# %s-%s<n> Title' heading" % (g["file"], cfg.project_prefix,
                                                                          cfg.letter("goal")))
            continue
        ident, where = g["id"], "%s:%d" % (g["file"], g["line"])
        if g["n_summary"] != 1:
            adv("goal-summary", "%s (%s) has %d Summary lines, not one" % (ident, where, g["n_summary"]))
        elif not g["summary_first"]:
            adv("goal-summary", "%s (%s): the Summary line is not directly under the heading" % (ident, where))
        elif g["summary_id"] and g["summary_id"] != ident:
            adv("goal-summary", "%s (%s): the Summary line names %s" % (ident, where, g["summary_id"]))
        name = g["file"].rsplit("/", 1)[-1]
        slug = name[len(ident) + 1:-3] if name.startswith(ident + "-") else ""
        if not SLUG.match(slug):
            adv("goal-file-name", "%s (%s) is not named <id>-<slug>.md; git mv it to %s-<slug>.md (a lowercase ASCII, "
                "hyphen-separated slug)" % (g["file"], ident, ident))
        if not _is_date(g["created"]):
            adv("goal-created", "%s (%s) needs a line '- *Created:* YYYY-MM-DD', not %r" % (ident, where, g["created"]))


def _cycle_checks(goals, adv):
    """A goal that needs itself through other goals."""
    color, reported = {}, set()

    def visit(n, stack):
        color[n] = 1
        for d in goals[n]["needs"]:
            if d not in goals:
                continue
            if color.get(d) == 1:
                cycle = stack[stack.index(d):] + [d]
                if frozenset(cycle) not in reported:
                    reported.add(frozenset(cycle))
                    adv("goal-cycle", "goals need each other in a circle: " + " -> ".join(cycle))
            elif d not in color:
                visit(d, stack + [d])
        color[n] = 2

    for n in goals:
        if n not in color:
            visit(n, [n])


def check_goals(model, grammar, items, tags, changes, adv):
    """CX-D22: the findings of the `goals` group."""
    _format_checks(model, grammar, adv)
    word = grammar.cfg.goal_word
    goals = OrderedDict((g["id"], g) for g in model.get("goals", []) if g["status"])
    links = Links(items, tags, changes, goals, grammar)
    state = {"items": items, "tags": tags, "changes": changes, "goals": goals}
    _cycle_checks(goals, adv)

    def known(ident):
        return ident in items or ident in tags or ident in changes or ident in goals

    for ident, g in goals.items():
        status, where = g["status"], "%s:%d" % (g["file"], g["line"])
        if status == "dropped":
            continue
        members, violations = membership(ident, links)
        for excluded, chain in violations:
            adv("goal-excluded-needed", "%s (%s) excludes %s, but the %s cannot be met without it: %s"
                % (ident, where, excluded, word, " -> ".join(chain)))
        if status == "active":
            if not g["needs"]:
                adv("goal-incomplete", "%s (%s) is active but its Needs line names nothing" % (ident, where))
            if not re.sub(r"[\s`.*_]", "", g["done_when"]):
                adv("goal-incomplete", "%s (%s) is active with no 'Done when:'; say what a person checks" % (ident, where))
            for named in g["needs"]:
                if named not in g["excludes"] and links.is_dead(named):
                    adv("goal-needs-dead", "%s (%s) needs %s, which is dropped or rejected; take it out of Needs or name "
                        "what replaced it" % (ident, where, named))
            for member, chain in members.items():
                record = tags.get(member)
                deferred = record["word"] if record else changes[member]["status"] if member in changes else None
                if deferred == "deferred":
                    adv("goal-needs-deferred", "%s (%s) is active but needs %s, which is deferred: %s"
                        % (ident, where, member, " -> ".join(chain)))
        elif status == "done":
            for member, chain in members.items():
                if known(member) and not links.is_dead(member) and not is_member_finished(member, state, grammar):
                    adv("goal-done-unfinished", "%s (%s) is done but %s, which it needs, is not finished: %s"
                        % (ident, where, member, " -> ".join(chain)))
