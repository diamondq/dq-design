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
import posixpath
import re
from collections import OrderedDict

from .. import git
from ..model.docs import parse_goal
from ..model.goals import Links, membership
from ..model.ready import is_member_finished
from .approval import HeadDependent, _head_grammar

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


def malformed_checks(kind, rec, adv, skip=(), finding=None):
    """CX-D33 (1), (2), (3): `change-malformed` or `goal-malformed`, one finding per line of a change or goal file that
    breaks the grammar of MI-D43. Each message names the rule, the line and the fix (the reasons of the grammar module do).
    `skip` holds the rule prefixes another finding kind already reports (the heading not directly followed by the Summary
    line is `change-summary` and `goal-summary`)."""
    for p in rec["problems"]:
        reasons = [r for r in p["reasons"] if not r.startswith(tuple(skip))]
        if reasons:
            adv(finding or "%s-malformed" % kind, "%s (%s:%d) breaks the %s grammar: %s" % (
                p["id"] or rec["id"] or rec["file"], rec["file"], p["line"] or rec["line"], kind, "; ".join(reasons)))


# MI-D43 (6): the heading that is not directly followed by the Summary line is the `*-summary` finding's.
SUMMARY_FIRST = "MI-D43 (6): the heading is not directly followed"
SUMMARY_FIRST_ITEM = "MI-D44 (4): the heading is not directly followed"  # the same for an implementation item: `implementation-summary`


def _format_checks(model, grammar, adv):
    """Every goal file on its own: heading, Summary line, name, folder and Created date (MI-D22, MI-D25)."""
    cfg, word = grammar.cfg, grammar.cfg.goal_word
    folder = os.path.join(grammar.docs, *cfg.goals_folder.split("/"))
    for path in sorted(glob.glob(os.path.join(folder, "*", "**", "*.md"), recursive=True)):
        if os.path.basename(path).lower() != "readme.md":
            adv("goal-file-name", "%s is in a folder under the %s folder, which is flat, so it is not read; git mv it "
                "to %s/%s" % (grammar.rel(path), word, grammar.rel(folder), os.path.basename(path)))
    for g in model.get("goal_files", []):
        malformed_checks("goal", g, adv, (SUMMARY_FIRST,))  # CX-D33 (2)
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


def _done_at_head(grammar, config_path):
    """The ids of the goals that are `done` at git HEAD, read with HEAD's own settings. Empty when git cannot tell (no
    repository, no commit, an error), so that a done goal is then checked."""
    head_g = _head_grammar(grammar, config_path)
    folder = posixpath.normpath(posixpath.join(head_g.cfg.docs, head_g.cfg.goals_folder))
    listed = git.run_git(grammar.repo, "ls-tree", "-z", "--name-only", "HEAD", "--", folder + "/")
    done = set()
    for path in (listed or "").split("\0"):
        if not path.endswith(".md") or posixpath.basename(path).lower() == "readme.md":
            continue
        blob = git.run_git(grammar.repo, "show", "HEAD:./" + path)
        if blob is None:
            continue
        goal = parse_goal(os.path.join(grammar.repo, *path.split("/")), head_g, blob.replace("\r\n", "\n").split("\n"))
        if goal["status"] == "done":
            done.add(goal["id"])
    return done


def check_goals(model, grammar, items, tags, changes, adv, config_path=None):
    """CX-D22, CX-D23: the findings of the `goals` group."""
    _format_checks(model, grammar, adv)
    word = grammar.cfg.goal_word
    goals = OrderedDict((g["id"], g) for g in model.get("goals", []) if g["status"])
    links = Links(items, tags, changes, goals, grammar)
    state = {"items": items, "tags": tags, "changes": changes, "goals": goals}
    _cycle_checks(goals, adv)

    def known(ident):
        return ident in items or ident in tags or ident in changes or ident in goals

    closed = _done_at_head(grammar, config_path) if any(g["status"] == "done" for g in goals.values()) else set()

    for ident, g in goals.items():
        status, where = g["status"], "%s:%d" % (g["file"], g["line"])
        # CX-D23: a done goal is checked as it is closed, not ever after.
        if status == "dropped" or (status == "done" and ident in closed):
            continue
        members, violations = membership(ident, links)
        for excluded, chain in violations:
            message = "%s (%s) excludes %s, but the %s cannot be met without it: %s" % (
                ident, where, excluded, word, " -> ".join(chain))
            adv("goal-excluded-needed", HeadDependent(message) if status == "done" else message)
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
