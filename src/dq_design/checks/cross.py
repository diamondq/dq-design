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
"""Cross-file consistency checks between design.md, implementation.md, changes and the rest of the docs."""
import datetime
import glob
import os
import re
import unicodedata
from collections import OrderedDict, defaultdict

from .. import git, tag_grammar, timing
from ..grammar import ARCHIVE_FILE, RATIONALE_DIR, TEST_LEAD
from ..model.docs import FINISHED, ITEM_RETIRED, LAYER_RE, blockers as blocker_ids, change_files, goal_files, parse_decisions, split_title
from ..config import CHANGES_INDEX, GOALS_INDEX
from ..model.impl import known_gaps, parse_impl, read_text_lines
from ..model.ready import CHANGE_FINISHED, ITEM_FINISHED, _is_tag_finished
from .goals import SUMMARY_FIRST, SUMMARY_FIRST_ITEM, check_goals, malformed_checks
from .projects import Projects, check_lines
from .source import (
    HISTORY_WORDS,
    check_source,
    manual_checks,
    path_exists,
    path_tokens,
    repo_files,
    scan_source,
    sentence_at,
    tail_index,
)

# What a 'none' row of the Coverage table must say in its last column: "no code: <reason>", where a qualifier may sit
# between 'no code' and the colon ("no code in KD: ...", "no code here: ...").
# CX-D26: the words by which a decision says it changes part of another, for `modification-untagged`.
MODIFY_WORDS = re.compile(r"\b(?:replaces (?:the )?part of|extends|amends|changes (?:the )?part of)\b", re.I)
NO_CODE_RE = re.compile(r"^no code\b[^:]*:\s*\S", re.I)
LIVE_DECISION = ("approved", "proposed")
# The one-item file name of a change: the full id, a hyphen, a lowercase ASCII slug, `.md` (MI-D13, MI-D15).
CHANGE_SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
CHANGE_TRACKER = re.compile(r"^[a-z][a-z0-9]*$")
CHANGE_SOURCE = re.compile(r"^([a-z][a-z0-9]*):(\S+)$")
CHANGE_DATE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")


LIST_ITEM = re.compile(r"^[ \t]+(\d+)\.[ \t]")


def clause_points(lines):
    """The set of points of a decision whose lines are `lines` (CX-D58 (1), CX-D50): the numbers of its one numbered list,
    an indented `1.`, `2.`, ... in sequence after the first line. Empty for a decision with no list."""
    points = set()
    for ln in lines[1:]:
        m = LIST_ITEM.match(ln)
        if m and int(m.group(1)) == len(points) + 1:
            points.add(len(points) + 1)
    return points


def _missing_points(asked, have):
    """The points of `asked` that a decision lacks, given its set of points `have` (None when its lists are not known)."""
    return [] if have is None else [p for p in asked if p not in have]


def _points_text(points, on):
    """` (2, 3)` (` on (2, 3)` for a `modified by` entry) or the words for no points, for a finding message."""
    if not points:
        return " (no points)"
    return "%s (%s)" % (" on" if on else "", ", ".join(str(p) for p in points))


def _done_by_details(line):
    """The text after `done; by` of each `*(done; by ...)*` tag of a line, found by the one reader of a tag (MI-D62 (1))."""
    out, pos = [], 0
    while True:
        span = tag_grammar.find_tag(line, pos, search=True)
        if span is None:
            return out
        if span.inner.startswith("done; by"):
            out.append(span.inner[len("done; by"):])
        pos = span.end


def slug_for(text):
    """A suggested slug from a title or a file stem: lowercase ASCII, hyphen-separated (MI-D13)."""
    ascii_text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-") or "item"


def change_target(grammar, ident, c, slug, year, tracker=None):
    """The repository path a change file belongs at, for a finding that says how to fix it."""
    parts = [grammar.cfg.docs] + grammar.cfg.changes_folder.split("/") + [year]
    if tracker:
        parts.append(tracker)
    parts.append("%s-%s.md" % (ident, slug if slug and CHANGE_SLUG.match(slug) else slug_for(c["title"])))
    return "/".join(parts)


def superseded_reaches_approved(ref, state, tags, grammar):
    """CX-D43: whether following `superseded by` from the superseded decision `ref`, through any number of steps,
    reaches an approved decision. A cycle ends the walk; a successor that is unknown or not a decision does not count."""
    seen = {ref}
    todo = list(tags[ref]["by"]) if ref in tags else []
    while todo:
        step = todo.pop()
        if step in seen or grammar.md not in step:
            continue
        seen.add(step)
        word = state(step)
        if word == "approved":
            return True
        if word in ("superseded", "replaced") and step in tags:  # CX-D63
            todo.extend(tags[step]["by"])
    return False


def question_ref_problem(ref, status, state, items, tags, grammar):
    """Why `ref` may not stand in a settled-by tag of a change that is `status` (CX-D15); None when it may. An accepted
    change (and any other status that carries a tag) allows a decision (proposed or approved), an implementation item in any state but
    dropped, or a question in any state; a done change allows an approved decision, a done implementation item or a settled question,
    and (CX-D55) a deferred question or decision, which the user put off on purpose."""
    word = state(ref)
    if word is None:
        return "does not exist"
    done = status == "done"
    if ref in items:
        if word in ITEM_RETIRED:  # CX-D65 (1)
            return "is %s" % word
        return "is %s, not done" % word if done and word != "done" else None
    if grammar.md in ref:
        if word in ("superseded", "replaced"):  # CX-D63 (2): a replaced decision is read as a superseded one
            if done and superseded_reaches_approved(ref, state, tags, grammar):  # CX-D43
                return None
            return "is %s" % word
        return "is %s, not approved" % word if done and word not in ("approved", "deferred") else None  # CX-D55
    if grammar.mq in ref:
        return "is %s, not settled" % word if done and word not in ("done", "deferred") else None  # CX-D55
    return "is not a decision, implementation item or question"


def change_question_checks(ident, c, where, state, items, tags, grammar, adv):
    """CX-D15: the questions section of a change and the settled-by tags in it."""
    questions = c["questions"]
    if questions is None:
        adv("change-questions-missing", "%s (%s) has no '## Questions to settle when accepted' section" % (ident, where))
        return
    for q in questions:
        at = "%s:%d" % (c["file"], c["line"] + q["line"])
        if not q["tagged"]:
            if c["status"] in ("accepted", "done"):
                adv("change-question-untagged", "%s (%s): question %d is a %s change's and has no *(done; by ...)* tag"
                    % (ident, at, q["n"], c["status"]))
            continue
        for ref in q["settled"]:
            why = question_ref_problem(ref, c["status"], state, items, tags, grammar)
            if why:
                adv("change-question-ref", "%s (%s): question %d is settled by %s, which %s" % (ident, at, q["n"], ref, why))


def change_layout(ident, c, grammar, adv):
    """The name and the folders of a change file against its record (MI-D15, MI-D16): `change-file-name`,
    `change-created` and `change-source`. Each message names the fix, so an agent that meets an old tree can act on it."""
    name = c["rel"].rsplit("/", 1)[-1]
    dirs = c["rel"].split("/")[:-1]
    slug = name[len(ident) + 1:-3] if name.startswith(ident + "-") and name.endswith(".md") else None
    dated = CHANGE_DATE.match(c["created"])
    valid = False
    if dated:
        try:
            datetime.date.fromisoformat(c["created"])
            valid = True
        except ValueError:
            valid = False
    year = dated.group(1) if valid else None
    target = change_target(grammar, ident, c, slug, year or "YYYY")
    if not dirs and (slug is None or not CHANGE_SLUG.match(slug)):
        adv("change-file-name", "%s (%s) is still in the old flat changes layout; git mv %s %s (a lowercase ASCII "
            "slug, kept for the file's life; YYYY is the year of the change) and add '- *Created:* %s'"
            % (c["file"], ident, c["file"], target, c["created"] or "YYYY-MM-DD"))
    elif slug is None or not CHANGE_SLUG.match(slug):
        adv("change-file-name", "%s (%s) is not named <id>-<slug>.md; git mv %s %s (a lowercase ASCII, "
            "hyphen-separated slug)" % (c["file"], ident, c["file"], target))
    if not c["created"]:
        adv("change-created", "%s (%s) has no Created date; add '- *Created:* YYYY-MM-DD' (the day the change was "
            "raised), because the year folder comes from it" % (c["file"], ident))
    elif not valid:
        adv("change-created", "%s (%s) has the Created date %s, which is not YYYY-MM-DD; write the date the change "
            "was raised" % (c["file"], ident, c["created"]))
    elif not dirs or dirs[0] != year:
        adv("change-created", "%s (%s) is dated %s, so it belongs under %s/; git mv %s %s"
            % (c["file"], ident, c["created"], year, c["file"], target))
    source, tracker, sm = c["source"], None, None
    if source and source.lower() != "none":
        sm = CHANGE_SOURCE.match(source)
        tracker = sm.group(1) if sm else None
        if sm is None:
            adv("change-source", "%s (%s) has the Source %r; write <tracker>:<key>, or none"
                % (c["file"], ident, source))
    folder = dirs[1] if len(dirs) > 1 else None
    if len(dirs) > 2:
        adv("change-source", "%s (%s) sits %d folders under the changes folder; git mv it to %s (a year and at most "
            "one tracker folder)" % (c["file"], ident, len(dirs), target))
    elif folder is not None and not CHANGE_TRACKER.match(folder):
        adv("change-source", "%s (%s) is in the %r folder; a tracker folder is lowercase ASCII, and its name is the "
            "tracker in the Source line" % (c["file"], ident, folder))
    elif source and source.lower() != "none" and sm is None:
        pass  # the malformed Source is reported above
    elif tracker is not None and folder is None:
        adv("change-source", "%s (%s) names the source %s but is not in a %s/ folder; git mv %s %s" % (
            c["file"], ident, source, tracker, c["file"],
            change_target(grammar, ident, c, slug, year or "YYYY", tracker)))
    elif folder is not None and tracker is None:
        adv("change-source", "%s (%s) is in the %s/ folder but its Source is %r; add '- *Source:* %s:<key>'"
            % (c["file"], ident, folder, source or "none", folder))
    elif folder is not None and folder != tracker:
        adv("change-source", "%s (%s) is in the %s/ folder but its Source names %s; make them agree"
            % (c["file"], ident, folder, tracker))


def decision_text_ids(ident, tags, grammar, archive=None):
    """The -Q ids cited in the text of one decision (its bullet and the lines under it), read from its file; the text of an
    archived decision is its entry in archive.md (CX-D35 (4))."""
    entry = (archive or {}).get(ident)
    if entry:
        return list(OrderedDict.fromkeys(
            i for ln in entry["lines"] for i in grammar.expand(ln) if grammar.mq in i and i != ident))
    path, _, line = tags[ident]["where"].rpartition(":")
    try:
        lines = read_text_lines(os.path.join(grammar.repo, path), errors="replace")
    except OSError:
        return []
    out, start = [], int(line) - 1
    for k in range(start, len(lines)):
        if k > start and (grammar.def_re.match(lines[k]) or lines[k].startswith("#")):
            break
        out.extend(i for i in grammar.expand(lines[k]) if grammar.mq in i and i != ident)
    return list(OrderedDict.fromkeys(out))


TITLE_MAX_CHARS = 80  # CX-D52 (2): the longest title, counted over the text between the bold markers with its full stop
LIST_START = re.compile(r"^[ \t]+1\.[ \t]")  # CX-D50 (2): the first item of a numbered list in a decision


def rationale_checks(model, grammar, tags, adv):
    """CX-D48: `rationale-orphan` for a file in a rationale/ folder that no decision of its subsystem with the clause
    explains, `rationale-missing` for a decision whose tag says `rationale` and that has no file."""
    for path in model.get("rationale_files", []):
        folder, name = os.path.dirname(os.path.dirname(path)), os.path.basename(path)
        stem = name[:-3] if name.endswith(".md") else name
        t = tags.get(stem) if name.endswith(".md") and grammar.decision_id_re.fullmatch(stem) else None
        if t is None:
            adv("rationale-orphan", "%s is in a rationale/ folder but %s is not a decision; git mv it to "
                "%s/rationale/<decision id>.md of the decision it explains, or delete it" % (path, stem, folder))
            continue
        where = t["where"].rpartition(":")[0]
        home = os.path.dirname(where)
        if home != folder:
            adv("rationale-orphan", "%s explains %s, which is defined in %s; git mv it to %s/rationale/%s"
                % (path, stem, where, home, name))
        elif not t.get("rationale"):
            adv("rationale-orphan", "%s explains %s (%s), whose tag does not say rationale; add the clause "
                "'rationale' to its tag, or delete the file" % (path, stem, t["where"]))
    have = model.get("rationale", {})
    for ident, t in tags.items():
        if t.get("rationale") and ident not in have:
            home = os.path.dirname(t["where"].rpartition(":")[0])
            adv("rationale-missing", "%s (%s) says rationale but has no file; write %s/rationale/%s.md, or take the "
                "clause out of its tag" % (ident, t["where"], home, ident))


LEVEL2_HEADING =re.compile(r"^##(?!#)")
TABLE_SEPARATOR = re.compile(r"^\|[\s:|-]+\|?\s*$")
# A first cell that is a subsystem prefix gone wrong: capitals, with or without the dash and the backticks.
NEAR_PREFIX = re.compile(r"^`?[A-Z][A-Z0-9]*-?`?$")
NEAR_PREFIX_DASH = re.compile(r"^`?[A-Z][A-Z0-9]*-`?$")


def readme_structure(grammar, layers, adv):
    """CX-D16: the README's structure, which the parser reads leniently (a line that matches no pattern is skipped).

    Reports, in the `readme` group: no layer heading, a level-2 heading over a subsystem table that is not a layer
    heading, a repeated layer letter, a repeated prefix or folder, a row that nearly matches, a row before the first
    layer heading, and a row whose folder is missing or has no design file. Each message names the fix."""
    cfg = grammar.cfg
    path = os.path.join(grammar.docs, cfg.readme)
    if not os.path.isfile(path):
        return
    where = "%s/%s" % (cfg.docs, cfg.readme)
    if not layers:
        adv("readme-no-layer", "%s has no layer heading; add one such as '## P: Platform' (a capital letter, a colon, a "
            "name) above the subsystem table" % where)
        return  # every row and heading below would only repeat the same mistake
    letters, prefixes, folders = {}, {}, {}
    in_layer, stray, fenced = False, None, False
    for n, line in enumerate(read_text_lines(path), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        at = "%s:%d" % (where, n)
        if LEVEL2_HEADING.match(line):
            m = LAYER_RE.match(line)
            if m:
                in_layer, stray = True, None
                if m.group(1) in letters:
                    adv("readme-layer-duplicate", "%s: layer letter %s is already used by the heading at line %d; give "
                        "each layer its own letter" % (at, m.group(1), letters[m.group(1)]))
                letters.setdefault(m.group(1), n)
            else:
                stray = (line.strip(), n, False)
            continue
        if not line.startswith("|") or TABLE_SEPARATOR.match(line):
            continue
        cell = line.strip().strip("|").split("|")[0].strip()
        row = grammar.row_re.match(line)
        if stray and not stray[2] and (row or NEAR_PREFIX_DASH.match(cell)):
            adv("readme-layer-heading", "%s: the heading '%s' is over a subsystem table but is not a layer heading, so "
                "the rows are read as part of the layer before it; write it as '## <LETTER>: <Name>'"
                % ("%s:%d" % (where, stray[1]), stray[0]))
            stray = (stray[0], stray[1], True)
        if row is None:
            if not stray and NEAR_PREFIX.match(cell):
                adv("readme-row-malformed", "%s: the row '%s' looks like a subsystem row but is skipped; write it as "
                    "| `PX-` | Name | `folder/` | (a prefix of the [ids] prefix pattern in backticks with a trailing "
                    "dash, a name, a folder in backticks)" % (at, line.strip()))
            continue
        prefix = row.group(1)
        folder = row.group(3).rstrip("/")
        if not folder.startswith(cfg.docs + "/"):
            folder = cfg.docs + "/" + folder
        if not in_layer:
            adv("readme-row-before-layer", "%s: the row for %s- comes before any layer heading and is ignored; move it "
                "under a heading such as '## P: Platform'" % (at, prefix))
        if prefix in prefixes:
            adv("readme-row-duplicate", "%s: the prefix %s- is already in the row at line %d; give each subsystem its "
                "own prefix" % (at, prefix, prefixes[prefix]))
        elif folder in folders:
            adv("readme-row-duplicate", "%s: the folder %s is already in the row at line %d; give each subsystem its "
                "own folder" % (at, row.group(3), folders[folder]))
        prefixes.setdefault(prefix, n)
        folders.setdefault(folder, n)
        if not os.path.isfile(os.path.join(grammar.repo, folder, cfg.design_file)):
            adv("readme-folder-missing", "%s: the folder %s of %s- has no %s; create it, or fix the folder in the row "
                "or remove the row" % (at, row.group(3), prefix, cfg.design_file))


def _unblocked_status(ident, items, changes):
    """TC-D123 (1): the status a record returns to when its last blocker is gone: an implementation item `todo`, a change `open`, a
    decision `proposed`, a question or research topic `todo`."""
    if ident in changes:
        return "`open`"
    if ident in items:
        return "`todo`"
    return "`proposed`" if re.search(r"-D\d+$", ident) else "`todo`"


def run(model, grammar, config_path=None):
    """Runs all cross-file, source, manual and layout checks on `model`. Returns a list of (kind, message) pairs."""
    out = []

    def adv(kind, msg):
        out.append((kind, msg))

    layers, tags, seen = model["layers"], model["tags"], model["seen"]
    docs, repo, cfg = grammar.docs, grammar.repo, grammar.cfg
    subs = OrderedDict((s["prefix"], s) for l in layers for s in l["subsystems"])
    prefixes = set(subs)

    impls, items = OrderedDict(), OrderedDict()
    for p, s in subs.items():
        if s["impl"]:
            impls[p] = parse_impl(os.path.join(repo, s["impl"]), grammar)
            for it in impls[p]["items"]:
                it["file"] = s["impl"]
                items[it["id"]] = it

    changes = OrderedDict()  # change id -> parsed change file (the first file wins; a duplicate is a problem)
    for c in model.get("change_files", []):
        if c["id"] and c["id"] not in changes:
            changes[c["id"]] = c

    def state(ident):
        """'done'/'finished' words for any id: an item's or a change's status or a tag word; None when unknown."""
        if ident in items:
            return items[ident]["status"]
        if ident in changes:
            return changes[ident]["status"]
        return tags[ident]["word"] if ident in tags else None

    goal_status = {g["id"]: g["status"] for g in model.get("goal_files", []) if g["id"]}

    def finished(ident):
        return state(ident) in FINISHED or state(ident) in ("done", "dropped", "rejected")

    def blocker_finished(b):
        if b in items:
            return items[b]["status"] in ITEM_FINISHED
        if b in tags:
            return _is_tag_finished(b, tags[b]["word"], grammar)
        return changes[b]["status"] in CHANGE_FINISHED

    def blocker_checks(ident, where, blocked_by):
        """CX-D29 (1), (2), (4): the ids a `Blocked By` entry or a `blocked; by` tag names, for any kind of holder."""
        for b in blocked_by:
            if b in prefixes or grammar.foreign_refs(b):  # another project's id is reported as misplaced (MI-D20)
                continue
            if b == ident:
                adv("blocked-by-self", "%s (%s) is blocked by itself" % (ident, where))
            elif b not in items and b not in tags and b not in changes:
                adv("blocked-by-unknown", "%s (%s) is blocked by %s, which does not exist" % (ident, where, b))
            elif blocker_finished(b):
                # TC-D123 (5): the message names the fix, which the agent makes in the same diff as the finished record.
                adv("blocked-by-finished", "%s (%s) is blocked by %s, which is already %s; remove %s from its blockers, "
                    "and when none is left set it back to %s" % (ident, where, b, state(b), b, _unblocked_status(ident, items, changes)))
            elif state(b) == "deferred":
                adv("blocked-by-deferred", "%s (%s) is blocked by %s, which is deferred, so the wait never ends; "
                    "drop the blocker or take %s up again" % (ident, where, b, b))

    # ------------------------------------------------------------------ changes
    scopes ={"project"} | {l["letter"] for l in layers} | prefixes
    for c in model.get("change_files", []):
        ident = c["id"] or "the change"
        where = "%s:%d" % (c["file"], c["line"])
        # CX-D33 (1): `change-outcome` keeps the missing Outcome of a done or rejected change (rule 4 of MI-D43).
        skip = (SUMMARY_FIRST,) + (("MI-D43 (4)",) if c["status"] in ("done", "rejected") else ())
        malformed_checks("change", c, adv, skip)
        if c["id"] is None:
            adv("change-summary", "%s has no '# %s-%s<n> Title' heading" % (c["file"], cfg.project_prefix,
                                                                             cfg.letter("change")))
            continue
        if c["n_summary"] != 1:
            adv("change-summary", "%s (%s) has %d Summary lines, not one" % (ident, where, c["n_summary"]))
        elif not c["summary_first"]:
            adv("change-summary", "%s (%s): the Summary line is not directly under the heading" % (ident, where))
        elif c["summary_id"] and c["summary_id"] != c["id"]:
            adv("change-summary", "%s (%s): the Summary line names %s" % (ident, where, c["summary_id"]))
        if c["status"] is None:
            continue  # an unreadable Summary line is a problem of the overview
        if c["scope"] not in scopes:
            adv("change-scope", "%s (%s) has the scope %r; it must be 'project', a layer letter or a subsystem prefix"
                % (ident, where, c["scope"]))
        change_layout(ident, c, grammar, adv)
        known = [r for r in c["spawned"] if state(r) is not None]
        if c["status"] == "done":
            for r in known:
                if state(r) == "deferred":
                    continue  # CX-D54 (4), MI-D57: a deferred spawned record is left out; todo again, it is reported
                if not finished(r):
                    adv("change-unfinished", "%s (%s) is done but %s, which it spawned, is %s" % (ident, where, r, state(r)))
        if c["status"] in ("accepted", "done") and not c["spawned"]:
            adv("change-nothing-spawned", "%s (%s) is %s but its Spawned line names nothing" % (ident, where, c["status"]))
        change_question_checks(ident, c, where, state, items, tags, grammar, adv)
        if c["status"] in ("done", "rejected") and not re.sub(r"[\s`.*_]", "", c["outcome"]):
            adv("change-outcome", "%s (%s) is %s with an empty Outcome line" % (ident, where, c["status"]))
        if c["status"] == "blocked":  # CX-D29: the same checks as an implementation item's Blocked By
            blocker_checks(ident, where, blocker_ids(grammar, c["detail"]))
        if c["status"] == "superseded":  # CX-D33 (5): by nothing, by itself or by what is not a change
            for into in c["by"]:
                if into == c["id"]:
                    adv("change-malformed", "%s (%s) is superseded by itself; write `Status: superseded; by <other change "
                        "id>`" % (ident, where))
                elif into not in changes:
                    adv("change-malformed", "%s (%s) is superseded by %s, which is not a change; write `Status: "
                        "superseded; by <other change id>`" % (ident, where, into))

    with timing.span("goal checks"):
        check_goals(model, grammar, items, tags, changes, adv, config_path)  # CX-D22

    # ------------------------------------------------------------------ implementation items
    tails = exact = roots = None
    for p, im in impls.items():
        f = subs[p]["impl"]
        for n in im["deviations"]:
            adv("implementation-deviations", "%s:%d has a Deviations heading (an implementation file has no such section)" % (f, n))
        statuses = [it["status"] for it in im["items"] if it["status"]]
        st = im["status"].lower()
        if statuses:
            if st.startswith("done") and any(s not in ("done",) + ITEM_RETIRED for s in statuses):
                adv("header-status", "%s says the subsystem is done but some implementation items are not" % f)
            elif st.startswith("not started") and any(s in ("done", "in progress") for s in statuses):
                adv("header-status", "%s says not started but an implementation item is under way or done" % f)
            elif st.startswith("in progress") and all(s in ("done",) + ITEM_RETIRED for s in statuses):
                adv("header-status", "%s says in progress but every implementation item is done, dropped or superseded" % f)
        for stray in im["strays"]:  # CX-D34 (1): a Summary line outside every implementation item
            adv("implementation-malformed", "%s (%s:%d) breaks the implementation item grammar: %s" % (
                stray["id"] or f, f, stray["line"], "; ".join(stray["reasons"])))
        for it in im["items"]:
            where = "%s:%d" % (f, it["line"])
            # CX-D34 (1): `implementation-summary` keeps the count, the place and the name of the Summary line (rule 4 of MI-D44).
            malformed_checks("item", {"id": it["id"], "file": f, "line": it["line"], "problems": it["problems"]}, adv,
                             (SUMMARY_FIRST_ITEM,), "implementation-malformed")
            if it["n_summary"] != 1:
                adv("implementation-summary", "%s (%s) has %d Summary lines, not one" % (it["id"], where, it["n_summary"]))
            elif not it["summary_first"]:
                adv("implementation-summary", "%s (%s): the Summary line is not directly under the heading" % (it["id"], where))
            elif it["summary_id"] and it["summary_id"] != it["id"]:
                adv("implementation-summary", "%s (%s): the Summary line names %s" % (it["id"], where, it["summary_id"]))
            # CX-D65 (3), MI-D68 (2), (4): a superseded implementation item names an existing other one, and only it has the field.
            has_field = "superseded by" in it["fields"]
            if it["status"] == "superseded":
                by = it["superseded_by"]
                if not has_field:
                    adv("item-superseded-by", "%s (%s) is superseded but has no `Superseded By` field; add `- *Superseded By:* <id>` "
                        "with the implementation item that replaced it" % (it["id"], where))
                elif by is None:
                    pass  # an unreadable field is `implementation-malformed` already
                elif by == it["id"]:
                    adv("item-superseded-by", "%s (%s) is superseded by itself; name the implementation item that replaced it"
                        % (it["id"], where))
                elif by not in items:
                    adv("item-superseded-by", "%s (%s) is superseded by %s, which is no implementation item of this project"
                        % (it["id"], where, by))
            elif has_field and it["status"]:
                adv("item-superseded-by", "%s (%s) is %s and has a `Superseded By` field; only a superseded implementation item "
                    "has one, so delete it or set the status `superseded`" % (it["id"], where, it["status"]))
            if it["status"] in ("done", "dropped") and not it["evidence"]:
                adv("implementation-evidence", "%s (%s) is %s with an empty Evidence line" % (it["id"], where, it["status"]))
            if it["status"] not in ITEM_RETIRED:  # CX-D65 (1): a superseded one keeps its Manual as history
                m = it["manual"]
                if m is None:
                    adv("implementation-manual", "%s (%s) has no Manual deliverable (a page, 'generated' or 'none: why')" % (it["id"], where))
                elif not re.match(r"(generated|none)\b", m, re.I):
                    path = grammar.manual_path_re.search(m)
                    if not path:
                        adv("implementation-manual", "%s (%s): Manual names no %s/ page, 'generated' or 'none: why': %s"
                            % (it["id"], where, cfg.manual_folder, m[:60]))
                    elif it["status"] == "done" and not os.path.exists(os.path.join(repo, path.group(0).rstrip("."))):
                        adv("implementation-manual", "%s (%s) is done but the page %s does not exist" % (it["id"], where, path.group(0)))
            # Known gaps must each end in [tracked: ID, ...] or [accepted: reason] (docs/conventions.md, "Known gaps").
            for text, marks in known_gaps(it["body"]):
                head = text[:70] + ("..." if len(text) > 70 else "")
                if not marks:
                    adv("gap-untracked", "%s (%s): a Known gaps bullet has no [tracked: ID] or [accepted: reason]: %s"
                        % (it["id"], where, head))
                    continue
                targets = []
                for kind_, val in marks:
                    if kind_.lower() == "accepted":
                        if len(val.strip()) < 8:
                            adv("gap-untracked", "%s (%s): [accepted:] needs a reason: %s" % (it["id"], where, head))
                        targets = None
                        break
                    ids = list(OrderedDict.fromkeys(grammar.expand(val) + grammar.change_re.findall(val)))  # TC-D63 (8)
                    if not ids:
                        adv("gap-untracked", "%s (%s): [tracked:] names no id: %s" % (it["id"], where, head))
                    targets.extend(ids)
                if not targets:
                    continue
                for t in targets:  # TC-D63 (8): a change is a target too
                    if t not in items and t not in tags and t not in changes:
                        adv("gap-target-unknown", "%s (%s): the gap is tracked by %s, which does not exist" % (it["id"], where, t))
                known = [t for t in targets if t in items or t in tags or t in changes]
                if known and all(
                        state(t) in ("done", "dropped", "rejected", "superseded")
                        for t in known):
                    adv("gap-target-finished", "%s (%s): every target of this gap (%s) is already finished; close the gap or "
                        "track what is left: %s" % (it["id"], where, ", ".join(known), head))
                if known and all(t == it["id"] for t in known):
                    adv("gap-target-self", "%s (%s): the gap is tracked by its own implementation item: %s" % (it["id"], where, head))
            # A done implementation item's Evidence and Deliverables name files; each must exist (a bare name matches the tail of a file).
            if it["status"] == "done":
                fields = it["fields"]
                if tails is None:
                    exact = repo_files(repo, grammar.cfg.skip_dirs)
                    tails = tail_index(exact)
                    roots = {f for f in exact if "/" not in f}
                for field, kind_ in (("evidence", "evidence-missing-path"), ("deliverables", "deliverable-missing-path")):
                    text = fields.get(field, "")
                    if field == "deliverables":
                        text = re.sub(r"Manual:.*", "", text)  # a manual page is implementation-manual's business
                    paths = path_tokens(text, grammar)
                    for tok in paths:
                        if not path_exists(tok, exact, tails, roots):
                            adv(kind_, "%s (%s) is done but its %s names %s, which is not in the repository" % (
                                it["id"], where, field.capitalize(), tok))
            blocker_checks(it["id"], where, it["blocked_by"])
            for d in it["depends"]:
                if d not in items:
                    adv("depends-unknown", "%s (%s) depends on %s, which does not exist" % (it["id"], where, d))
                elif it["status"] in ("todo", "in progress", "done") and items[d]["status"] not in ITEM_FINISHED \
                        and d not in it["blocked_by"]:
                    adv("depends-unfinished", "%s (%s) is %s but depends on %s, which is %s and not in Blocked By"
                        % (it["id"], where, it["status"], d, items[d]["status"]))
            # CX-D28: what the field `Implementation Item Dependencies` does not keep is reported, not dropped silently.
            raw = it["depends_raw"]
            if raw:
                rest = grammar.id_re.sub(" ", grammar.range_re.sub(" ", raw))
                if grammar.foreign_re:
                    rest = grammar.foreign_re.sub(" ", rest)  # project-id-misplaced reports these
                wrong = [i for i in grammar.expand(raw) if grammar.mi not in i]
                words = [w for w in re.findall(r"[^\s`,;.*()]+", rest) if w.lower() not in ("none", "nothing", "and")]
                if wrong or words:
                    adv("depends-wrong-kind", "%s (%s): Implementation Item Dependencies holds only implementation items, but it "
                        "names %s; move an id of another kind to Builds On and delete a word that is no id"
                        % (it["id"], where, ", ".join(wrong + words)))
            # CX-D28: Builds On ids (MI-D34) must exist, and one that is retired is to be reviewed; neither blocks anything.
            for b in it["builds_on"]:
                if b in goal_status:
                    word = goal_status[b]
                elif b in items or b in tags or b in changes:
                    word = state(b)
                else:
                    adv("builds-on-unknown", "%s (%s) builds on %s, which does not exist" % (it["id"], where, b))
                    continue
                if word in ("dropped", "superseded", "rejected"):
                    adv("builds-on-retired", "%s (%s) builds on %s, which is %s; review whether the implementation item still rests on it"
                        % (it["id"], where, b, word))

    # Cycles among the implementation items' dependencies.
    color, reported = {}, set()

    def visit(n, stack):
        color[n] = 1
        for d in items[n]["depends"]:
            if d not in items:
                continue
            if color.get(d) == 1:
                cyc = stack[stack.index(d):] + [d]
                key = frozenset(cyc)
                if key not in reported:
                    reported.add(key)
                    adv("depends-cycle", "implementation items depend on each other in a circle: " + " -> ".join(cyc))
            elif d not in color:
                visit(d, stack + [d])
        color[n] = 2

    for n in items:
        if n not in color:
            visit(n, [n])

    # CX-D29 (1), (2), (4): a decision, question or research topic tagged `blocked; by` is checked as an implementation item is.
    for ident, t in tags.items():
        if t["word"] == "blocked":
            blocker_checks(ident, t["where"], t["blocked_by"])

    # CX-D29 (3): a cycle of blockers across kinds, with the edges of `Blocked By` and `Implementation Item
    # Dependencies` of implementation items, reported once for the whole cycle. A cycle of dependencies alone is `depends-cycle`.
    block_edges, depend_edges = {}, {}
    for it in items.values():
        block_edges[it["id"]] = [b for b in it["blocked_by"] if b != it["id"]]
        depend_edges[it["id"]] = [d for d in it["depends"] if d != it["id"]]
    for ident, t in tags.items():
        if t["word"] == "blocked":
            block_edges[ident] = [b for b in t["blocked_by"] if b != ident]
    for cid, c in changes.items():
        if c["status"] == "blocked":
            block_edges[cid] = [b for b in blocker_ids(grammar, c["detail"]) if b != cid]
    nodes = set(block_edges) | set(depend_edges)
    bcolor, breported = {}, set()

    def bvisit(n, stack):
        bcolor[n] = 1
        for d in block_edges.get(n, []) + depend_edges.get(n, []):
            if d not in nodes:
                continue
            if bcolor.get(d) == 1:
                cyc = stack[stack.index(d):] + [d]
                key = frozenset(cyc)
                only_depends = all(b in depend_edges.get(a, []) and b not in block_edges.get(a, [])
                                   for a, b in zip(cyc, cyc[1:]))
                if key not in breported and not only_depends:
                    breported.add(key)
                    adv("blocked-by-cycle", "blockers wait on each other in a circle: " + " -> ".join(cyc))
            elif d not in bcolor:
                bvisit(d, stack + [d])
        bcolor[n] = 2

    for n in sorted(nodes):
        if n not in bcolor:
            bvisit(n, [n])

    # CX-D54 (1): the clause `until` of `deferred` (MI-D56): a named id that does not exist, a record that names itself,
    # and a cycle of records that name each other, once for the whole cycle. Only `until` edges count; a named record
    # that is not deferred or is finished raises nothing (CX-D54 (2)).
    until_edges = {t_id: list(t["until"]) for t_id, t in tags.items() if t["word"] == "deferred" and t.get("until")}
    until_where = {t_id: t["where"] for t_id, t in tags.items() if t_id in until_edges}
    for cid, c in changes.items():
        if c["status"] == "deferred" and c.get("until"):
            until_edges[cid] = list(c["until"])
            until_where[cid] = "%s:%d" % (c["file"], c["line"])
    for ident, named in until_edges.items():
        for b in named:
            if b in prefixes or grammar.foreign_refs(b):
                continue
            if b == ident:
                adv("deferred-until-self", "%s (%s) is deferred until itself, so it could never be revisited; name "
                    "another record in `until`, or write `deferred`" % (ident, until_where[ident]))
            elif b not in tags and b not in changes and b not in items and b not in seen:
                adv("deferred-until-unknown", "%s (%s) is deferred until %s, which does not exist; fix the id or write "
                    "`deferred`" % (ident, until_where[ident], b))
    ucolor, ureported = {}, set()

    def uvisit(n, stack):
        ucolor[n] = 1
        for d in until_edges.get(n, []):
            if d == n or d not in until_edges:
                continue
            if ucolor.get(d) == 1:
                cyc = stack[stack.index(d):] + [d]
                if frozenset(cyc) not in ureported:
                    ureported.add(frozenset(cyc))
                    adv("deferred-until-cycle", "deferred records wait for each other in a circle, so none of them could "
                        "ever be revisited: " + " -> ".join(cyc))
            elif d not in ucolor:
                uvisit(d, stack + [d])
        ucolor[n] = 2

    for n in sorted(until_edges):
        if n not in ucolor:
            uvisit(n, [n])

    # ------------------------------------------------------------------ coverage
    covered_by = defaultdict(set)  # decision -> items whose Covers names it
    for it in items.values():
        if it["status"] in ITEM_RETIRED:  # a dropped or superseded implementation item is out of coverage (CX-D19, CX-D65)
            continue
        for d in dict.fromkeys(it["covers"]):  # once each: a repeat is `implementation-malformed` (CX-D59), not reported again here
            where = "%s:%d" % (it["file"], it["line"])
            if d not in tags:
                adv("covers-unknown", "%s (%s) covers %s, which %s" % (
                    it["id"], where, d, "is only in history/" if d in seen else "does not exist"))
                continue
            word = tags[d]["word"]
            if word == "superseded":
                adv("covers-superseded", "%s (%s) covers %s, which is superseded" % (it["id"], where, d))
            if word == "replaced" and it["status"] not in ("done",) + ITEM_RETIRED:  # CX-D61 (2), (3): a finished one is history
                adv("covers-replaced", "%s (%s) covers %s, which is replaced; new work covers a live decision"
                    % (it["id"], where, d))
            if word == "proposed" and it["status"] == "done":
                adv("done-covers-proposed", "%s (%s) is done but covers %s, which is still proposed" % (it["id"], where, d))
            covered_by[d].add(it["id"])
            if it["status"] == "done":
                for q in decision_text_ids(d, tags, grammar, model.get("archive")):
                    if q in tags and tags[q]["word"] == "todo":
                        adv("done-open-question", "%s (%s) is done but %s depends on %s, which is still open"
                            % (it["id"], where, d, q))
    with timing.span("source scan"):
        src = scan_source(grammar)
    names = src["tests"]
    lead = "" if cfg.test_name else TEST_LEAD  # under the default rule, `pc_d5_*` also finds test_pc_d5_... (CS-D8)
    for p, im in impls.items():
        f = subs[p]["impl"]
        live = sorted((d for d, t in tags.items() if d.startswith(p + grammar.md) and t["word"] in LIVE_DECISION),
                      key=lambda d: int(d.split(grammar.kd)[-1]))
        rows = defaultdict(list)
        for r in im["coverage"]:
            rows[r["id"]].append(r)
        if live and not im["has_coverage"]:
            adv("coverage-missing", "%s has no Coverage section, for %d decisions" % (f, len(live)))
        for d in live:
            if im["has_coverage"] and d not in rows:
                adv("coverage-missing", "%s is not in the Coverage table of %s" % (d, f))
        for d, rs in rows.items():
            if d not in tags:
                adv("coverage-unknown", "%s:%d lists %s, which %s" % (f, rs[0]["line"], d,
                                                                      "is only in history/" if d in seen else "does not exist"))
        for d, rs in rows.items():  # a row for another subsystem's decision is allowed (example-PD-I4 implements example-PM-D6)
            listed = set()
            if len(rs) > 1:  # CX-D41: a decision heads one row
                adv("coverage-repeated", "%s heads %d rows of the Coverage table of %s (lines %s): merge them into one row, "
                    "with the implementation items joined by ', ' and each test prefix once, and reread the note of the merged row"
                    % (d, len(rs), f, ", ".join(str(r["line"]) for r in rs)))
            for r in rs:
                ids = [i for i in grammar.expand(r["items"]) if grammar.mi in i]
                if not ids and not re.search(r"\bnone\b", r["items"], re.I):
                    adv("coverage-row", "%s:%d: the row of %s names no implementation item and not 'none'" % (f, r["line"], d))
                elif not ids and not NO_CODE_RE.match(r["tests"]):
                    adv("coverage-none-reason", "%s:%d: the row of %s says 'none' without 'no code: <reason>'"
                        % (f, r["line"], d))
                # A dropped implementation item is out of coverage (CX-D19): a row that lists only dropped implementation items
                # is a row with no implementation item.
                dropped_ids = [i for i in ids if i in items and items[i]["status"] in ITEM_RETIRED]
                if ids and len(dropped_ids) == len(ids) and not NO_CODE_RE.match(r["tests"]):
                    adv("coverage-none-reason", "%s:%d: the row of %s lists only dropped or superseded implementation items (%s) without 'no code: <reason>'"
                        % (f, r["line"], d, ", ".join(dropped_ids)))
                for i in ids:
                    listed.add(i)
                    if i not in items:
                        adv("coverage-unknown-implementation", "%s:%d: the row of %s names %s, which does not exist" % (f, r["line"], d, i))
                    elif i not in dropped_ids and d not in items[i]["covers"]:
                        adv("coverage-mismatch", "%s:%d: the table says %s implements %s, but its Covers does not name it"
                            % (f, r["line"], i, d))
                known = [i for i in ids if i in items and i not in dropped_ids]
                if known and all(items[i]["status"] == "done" for i in known) and names:
                    for tp in grammar.test_prefix_re.findall(r["tests"]):
                        if grammar.decision_fn_re.match(tp) and not any(
                                n.startswith(tp) or (lead and n.startswith(lead + tp)) for n in names):
                            adv("coverage-tests", "%s:%d: no test named %s* exists, though %s is done"
                                % (f, r["line"], tp, ", ".join(known)))
            # An implementation item of this subsystem covering the decision must be listed; another subsystem's implementation item need not be.
            for i in sorted(x for x in covered_by.get(d, set()) - listed if x.startswith(p + "-")):
                adv("coverage-mismatch", "%s covers %s, but the Coverage table of %s does not list it" % (i, d, f))

    # ------------------------------------------------------------------ references
    for p, im in impls.items():
        if im["reading_list"]:  # no longer supported (CX-D25, MI-D30); the tool never deletes it itself
            adv("reading-list-unsupported", "%s:%d has a Reading list section, which is no longer supported: the AI should "
                "delete the section (an implementer starts from Seams and the decisions the next implementation item covers)"
                % (subs[p]["impl"], im["reading_list"]))
        for n in im["old_depends"]:  # the field was renamed (CX-D27, MI-D32); the tool never edits the file itself
            adv("depends-on-items-renamed", "%s:%d uses the field `Depends on items`, which was renamed `Implementation Item "
                "Dependencies` and is no longer read: the AI should rename the field" % (subs[p]["impl"], n))
    # ------------------------------------------------- lines that break the grammar of a design record item (CX-D30 (1), (2))
    for mal in model.get("malformed", []):
        shown = mal["line"] if len(mal["line"]) <= 80 else mal["line"][:77] + "..."
        if mal["rule"] == "tag-malformed":
            adv("tag-malformed", "%s (%s) has a tag that breaks the grammar, so the design record item is not counted: %s. The line: `%s`"
                % (mal["ident"], mal["where"], "; ".join(mal["reasons"]), shown))
        else:
            adv("design-record-malformed", "%s (%s) looks like a design record item and is not read as one: %s. The line: `%s`"
                % (mal["ident"], mal["where"], "; ".join(mal["reasons"]), shown))

    for q, t in tags.items():
        if t["word"] != "done" or grammar.mq not in q:  # a question `done` (MI-D37 (3)); a research topic has `findings`
            continue
        # A question is settled by a decision or a research topic, never by another question or an item. The
        # parsed refs hold no item ids, so the ids come from the `by` clause itself.
        named = t["by"]
        if not named:
            adv("settled-no-settler", "%s (%s) is settled by nothing; name the decision that settles it" % (q, t["where"]))
        for d in named:
            if grammar.mq in d or grammar.mi in d:
                adv("settled-wrong-kind", "%s (%s) is settled by %s, which is not a decision or research topic" % (q, t["where"], d))
        for d in t["by"]:
            if d in tags and tags[d]["word"] in ("superseded", "replaced"):  # CX-D63 (1)
                adv("settled-superseded", "%s (%s) is settled by %s, which is %s; point it at the replacement" % (
                    q, t["where"], d, tags[d]["word"]))
            elif d in tags and tags[d]["word"] == "proposed":
                adv("settled-unapproved", "%s (%s) is settled by %s, which is still proposed" % (q, t["where"], d))

    for q, t in tags.items():
        if t["word"] != "todo" or grammar.mq not in q or "; proposed by" not in t["detail"]:
            continue
        if not t["proposed_by"]:
            adv("open-proposed-stale", "%s (%s) is open proposed by nothing; name the proposed decision" % (q, t["where"]))
        for d in t["proposed_by"]:
            if d in tags and tags[d]["word"] != "proposed":
                adv("open-proposed-stale", "%s (%s) is open proposed by %s, which is %s; it should be %s" % (
                    q, t["where"], d, tags[d]["word"],
                    "settled by it" if tags[d]["word"] == "approved" else "open or pointed at a live decision"))

    # ------------------------------------------------- modifies and modified by (MI-D31, CX-D26)
    # The two tags must agree. A superseded decision's tag is replaced by `superseded; by`, so a pair whose other side
    # is superseded loses nothing; citing a modified decision is no finding.
    for ident, t in tags.items():
        for field, back, phrase in (("modifies", "modified_by", "modifies"), ("modified_by", "modifies", "modified by")):
            for target in t[field]:
                tt = tags.get(target)
                if tt is None:
                    if target not in seen:
                        adv("modifies-mismatch", "%s (%s) says %s %s, which does not exist" % (ident, t["where"], phrase, target))
                elif tt["word"] not in ("superseded", "replaced") and ident not in tt[back]:
                    adv("modifies-mismatch", "%s (%s) says %s %s, but %s does not say %s %s in its tag" % (
                        ident, t["where"], phrase, target, target, "modified by" if field == "modifies" else "modifies", ident))
                elif tt["word"] not in ("superseded", "replaced"):  # TC-D139 (1): the points of the two entries are the same
                    mine, theirs = t[field + "_points"].get(target, ()), tt[back + "_points"].get(ident, ())
                    if mine != theirs:
                        adv("modifies-mismatch", "%s (%s) says %s %s%s, but %s says %s %s%s in its tag; the points of the two "
                            "entries must be the same (TC-D139 (1))" % (
                                ident, t["where"], phrase, target, _points_text(mine, field == "modified_by"), target,
                                "modified by" if field == "modifies" else "modifies", ident,
                                _points_text(theirs, field == "modifies")))
    # ------------------------------------------------- the supersedes clause (MI-D51, CX-D38 (1))
    for ident, t in tags.items():
        for target in t["supersedes"]:
            tt = tags.get(target)
            if tt is None:
                if target not in seen:
                    adv("supersedes-mismatch", "%s (%s) says supersedes %s, which does not exist" % (ident, t["where"], target))
            elif tt["word"] != "superseded":
                adv("supersedes-mismatch", "%s (%s) says supersedes %s, but %s is %s, not superseded" % (
                    ident, t["where"], target, target, tt["word"]))
            elif ident not in tt["by"]:
                adv("supersedes-mismatch", "%s (%s) says supersedes %s, but %s is superseded by %s, not by %s" % (
                    ident, t["where"], target, target, ", ".join(tt["by"]) or "nothing", ident))
    successors = OrderedDict()  # successor -> the superseded decisions that name it
    for ident, t in tags.items():
        if t["word"] == "superseded" and grammar.md in ident:
            for successor in OrderedDict.fromkeys(t["by"]):
                if grammar.md in successor:
                    successors.setdefault(successor, []).append(ident)
    for successor, olds in successors.items():
        if len(olds) < 2 or successor not in tags:
            continue
        missing = [o for o in olds if o not in tags[successor]["supersedes"]]
        if missing:
            adv("supersedes-mismatch", "%s (%s) is the successor of %s but its tag has no `supersedes` clause naming %s; add "
                "`supersedes %s` to the tag (MI-D51)" % (successor, tags[successor]["where"], ", ".join(olds),
                                                         ", ".join(missing), ", ".join(olds)))
    # ------------------------------------------------- the part of clause (MI-D67 (3))
    for ident, t in tags.items():
        head = t.get("part_of", "")
        if not head:
            continue
        ht = tags.get(head)
        if ht is None:
            if head not in seen:
                adv("part-of-mismatch", "%s (%s) says part of %s, which does not exist" % (ident, t["where"], head))
        elif ht["word"] != t["word"]:
            adv("part-of-mismatch", "%s (%s) is %s but its head %s is %s; a head and its parts have the same status word "
                "(MI-D67 (3))" % (ident, t["where"], t["word"] or "untagged", head, ht["word"] or "untagged"))
        elif ht["word"] in ("proposed", "approved") and not ht["supersedes"]:
            adv("part-of-mismatch", "%s (%s) says part of %s, but %s is %s and has no `supersedes` clause, so it is not a "
                "head (MI-D67 (3))" % (ident, t["where"], head, head, ht["word"]))
    # ------------------------------------------------- the replaces clause (MI-D64, CX-D61 (1))
    for ident, t in tags.items():
        for target in t["replaces"]:
            tt = tags.get(target)
            if tt is None:
                if target not in seen:
                    adv("replaces-mismatch", "%s (%s) says replaces %s, which does not exist" % (ident, t["where"], target))
            elif tt["word"] != "replaced":
                adv("replaces-mismatch", "%s (%s) says replaces %s, but %s is %s, not replaced" % (
                    ident, t["where"], target, target, tt["word"]))
            elif ident not in tt["by"]:
                adv("replaces-mismatch", "%s (%s) says replaces %s, but %s is replaced by %s, not by %s" % (
                    ident, t["where"], target, target, ", ".join(tt["by"]) or "nothing", ident))
    for ident, t in tags.items():
        if t["word"] == "replaced" and grammar.md in ident:
            for successor in OrderedDict.fromkeys(t["by"]):
                if successor in tags and ident not in tags[successor]["replaces"]:
                    adv("replaces-mismatch", "%s (%s) is replaced by %s but its tag has no `replaces` clause naming %s; add "
                        "`replaces %s` to the tag (MI-D64)" % (ident, t["where"], successor, ident, ident))
    # ------------------------------------------------- the successor of a replaced decision is approved (CX-D64)
    for ident, t in tags.items():
        if t["word"] == "replaced" and grammar.md in ident:
            for successor in OrderedDict.fromkeys(t["by"]):
                if successor in tags and tags[successor]["word"] != "approved":
                    adv("replaced-unapproved", "%s (%s) is replaced by %s, which is %s, not approved" % (
                        ident, t["where"], successor, tags[successor]["word"]))
    # ------------------------------------------------- the archive of superseded and replaced decisions (CX-D35, CX-D36, CX-D62)
    for ident, t in tags.items():
        if t["word"] in ("superseded", "replaced") and grammar.md in ident and not t["stub"]:
            adv("decision-unarchived", "%s (%s) is %s and its text is still in design.md; run dq-design archive"
                % (ident, t["where"], t["word"]))
    for ident, t in tags.items():  # CX-D37: a stub whose body is missing from the archive of the same folder
        if t["stub"] and not t["archived"]:
            adv("stub-without-entry", "%s (%s) is a stub (`Archived: see archive.md.`) and the archive.md of the same folder has "
                "no `## %s` entry, so the body of the decision is lost; restore the entry from git, or the body of the "
                "decision into design.md" % (ident, t["where"], ident))
    for o in model.get("archive_orphans", []):
        adv("archive-orphan", "%s:%d has an entry for %s, which has no stub in the design.md of the same folder"
            % (o["file"], o["line"], o["id"]))
    for ident, e in model.get("archive", {}).items():
        if tags[ident]["word"] not in ("superseded", "replaced"):
            adv("archive-orphan", "%s:%d has an entry for %s, whose stub is %s, not superseded or replaced; only a superseded "
                "or replaced decision is archived" % (e["file"], e["line"], ident, tags[ident]["word"] or "untagged"))
    # ------------------------------------------------- the titles of decisions, questions and research topics (CX-D52)
    for ident, t in tags.items():
        if t.get("title") is None:
            adv("title-missing", "%s (%s) has no title; start its text with a bold lead-in that ends in a full stop, as in "
                "`**A short title.** The rule` (CX-D9, CX-D52)" % (ident, t["where"]))
        elif len(t["title"]) > TITLE_MAX_CHARS:
            adv("title-too-long", "%s (%s) has a title of %d characters, over the limit of %d; shorten the bold lead-in "
                "(CX-D52)" % (ident, t["where"], len(t["title"]), TITLE_MAX_CHARS))
    decision_points = {}  # CX-D58: the points of each live decision, read from its one numbered list
    for path in sorted(glob.glob(os.path.join(docs, "**", "*.md"), recursive=True)):
        r = os.path.relpath(path, docs).replace("\\", "/")
        if r in grammar.top_level or "/%s/" % cfg.history_dir in "/" + r:
            continue
        for ident, d in parse_decisions(read_text_lines(path, errors="replace"), grammar).items():
            t = tags.get(ident)
            if t is None or t["word"] in ("superseded", "replaced"):  # MI-D64 (2): a replaced decision is not live
                continue
            decision_points[ident] = clause_points(d["lines"])
            # CX-D49 (1): lines trimmed and joined by one space, blanks add nothing; CX-D52 (3): counted after the title
            length = len(" ".join(split_title(" ".join(d["text"].split()))[1].split()))
            if length > cfg.decision_max_chars:
                adv("decision-too-long", "%s (%s) has %d characters, over the limit of %d ([checks] decision_max_chars); "
                    "keep the rule and move the reasons to rationale/%s.md (add the clause 'rationale' to its tag)"
                    % (ident, t["where"], length, cfg.decision_max_chars, ident))
            starts = [ln for ln in d["lines"][1:] if LIST_START.match(ln)]  # CX-D50 (2): indented lines that begin `1. `
            if len(starts) > 1:
                adv("decision-multiple-lists", "%s (%s) has %d numbered lists; merge the points into one list, or move "
                    "them to rationale/%s.md" % (ident, t["where"], len(starts), ident))
            text = d["detail"] + " " + d["text"]
            named = set()
            for m in grammar.id_re.finditer(text):
                base = "%s-%s%s" % m.groups()
                if base == ident or base in named or base in t["modifies"] or base not in tags or tags[base]["word"] != "approved":
                    continue
                if MODIFY_WORDS.search(sentence_at(text, m.start())):
                    named.add(base)
                    adv("modification-untagged", "%s (%s) says it changes part of %s: the AI should add 'modifies %s' to the "
                        "tag of %s, and 'modified by %s' to the tag of %s (a tag-only edit, which the approval guard allows "
                        "once both are written)" % (ident, t["where"], base, base, ident, ident, base))

    # ------------------------------------------------- a named point must exist (CX-D58)
    def point_finding(where, target, asked):
        have = decision_points.get(target)  # None: not a live decision (unknown, superseded: other findings)
        lacking = _missing_points(asked, have)
        if lacking:
            shown = ", ".join(str(p) for p in lacking)
            adv("decision-point-unknown", "%s names %s of %s, but %s %s; name a point of its numbered list, or the whole "
                "decision with no points (CX-D58)" % (where, ("point %s" if len(lacking) == 1 else "points %s") % shown,
                                                        target, target, "has no numbered list" if not have else
                                                        "has only the points 1 to %d" % len(have)))

    for ident, t in tags.items():
        for clause, field in (("modifies", "modifies_points"), ("see", "see_points")):
            for target, asked in t[field].items():
                point_finding("%s (%s), its `%s` clause," % (ident, t["where"], clause), target, asked)
        for asked in t["modified_by_points"].values():  # the points are those of the decision that carries the tag
            point_finding("%s (%s), its `modified by` clause," % (ident, t["where"]), ident, asked)
    for p, im in impls.items():
        for it in im["items"]:
            for field, refs in (("Covers", it.get("covers_refs", [])), ("Builds On", it.get("builds_on_refs", []))):
                for ref in refs:
                    if ref.points:
                        point_finding("%s:%d: %s, its `%s` field," % (subs[p]["impl"], it["line"], it["id"], field),
                                      ref.id, ref.points)

    # ------------------------------------------------- research findings files (MI-D13, MI-D14)
    # A done research topic names its findings file in the `findings` clause of its tag ("done; findings research/<file>.md",
    # MI-D38). The path is relative to the folder of the file that holds the topic; the file must exist in its research/
    # folder and be named and headed after the id.
    for ident, t in tags.items():
        if t["word"] != "done" or grammar.mq in ident:  # a question `done` has `by`, not `findings`
            continue
        named = t["findings"]
        if not named:  # the grammar requires `findings` after `done`: a line without it is `tag-malformed` (CX-D30 (4))
            continue
        folder = os.path.dirname(os.path.join(repo, t["where"].rsplit(":", 1)[0]))
        path = os.path.join(folder, named)
        shown = grammar.rel(path)
        if not os.path.isfile(path):
            adv("research-file-missing", "%s (%s) names %s, which does not exist; check the findings path (a renamed "
                "findings file is research/%s-<slug>.md), or create the file" % (ident, t["where"], shown, ident))
            continue
        base = os.path.basename(path)
        stem = base[:-3] if base.endswith(".md") else base
        wanted = base if stem.startswith(ident + "-") else "%s-%s.md" % (ident, slug_for(stem))
        target = grammar.rel(os.path.join(folder, "research", wanted))
        if os.path.dirname(os.path.normpath(named)) != "research" or not (
                base.startswith(ident + "-") and base.endswith(".md")):
            adv("research-file-name", "%s (%s) is done but %s is not a research/<id>-<slug>.md file; git mv %s %s "
                "and update the tag to '*(done; findings research/%s)*'"
                % (ident, t["where"], shown, shown, target, wanted))
        head = next((ln for ln in read_text_lines(path, errors="replace") if ln.startswith("# ")), "")
        m = re.match(r"^#\s+(%s)\b" % grammar.id_any.pattern, head)
        if not m or m.group(1) != ident:
            adv("research-file-name", "%s (%s) is done but the first heading of %s does not name it; make it "
                "'# %s <title>', the id and the title with no colon" % (ident, t["where"], shown, ident))

    rationale_checks(model, grammar, tags, adv)  # CX-D48

    nonexistent_seen = set()
    archive_heading = re.compile(r"^##\s+(%s)\s*$" % grammar.decision_id_re.pattern)
    # A change file records what a change led to, so it may name an item that was superseded or closed since.
    change_paths = {os.path.normcase(os.path.abspath(p)) for p in change_files(grammar)}
    # Goal ids are resolved only in goal files: elsewhere a `P-G1` may be an example of the form (CX-D22).
    goal_paths = {os.path.normcase(os.path.abspath(p)) for p in goal_files(grammar)}
    goal_ids = {g["id"] for g in model.get("goal_files", []) if g["id"]}
    for path in sorted(glob.glob(os.path.join(docs, "**", "*.md"), recursive=True)):
        r = os.path.relpath(path, docs).replace("\\", "/")
        if r in grammar.top_level or "/%s/" % cfg.history_dir in "/" + r:
            continue
        in_change = os.path.normcase(os.path.abspath(path)) in change_paths
        in_goal = os.path.normcase(os.path.abspath(path)) in goal_paths
        is_archive = os.path.basename(path) == ARCHIVE_FILE
        for n, line in enumerate(read_text_lines(path, errors="replace"), 1):
            dm = grammar.def_re.match(line)
            defined = dm.group(1) if dm else None
            if defined is None and is_archive and line.startswith("## "):  # CX-D36: the heading of an entry is its id
                hm = archive_heading.match(line)
                defined = hm.group(1) if hm else None
            for m in grammar.id_re.finditer(line):
                ident = "%s-%s%s" % m.groups()
                if m.group(1) not in prefixes or ident == defined:
                    continue
                where = "%s:%d" % (grammar.rel(path), n)
                known = ident in items if m.group(2) == grammar.ki else ident in seen
                if not known:
                    if (ident, grammar.rel(path)) not in nonexistent_seen:
                        nonexistent_seen.add((ident, grammar.rel(path)))
                        adv("dangling-ref", "%s names %s, which does not exist" % (where, ident))
                elif ident in tags and tags[ident]["word"] in ("superseded", "dropped"):
                    if in_change or HISTORY_WORDS.search(sentence_at(line, m.start())):
                        continue
                    if tags[ident]["word"] == "superseded":
                        if is_archive:  # CX-D40: an entry holds the text as it was when superseded; consolidate leaves it
                            continue
                        if "research" in r.split("/")[:-1]:  # CX-D42: a findings file records an investigation as it was
                            continue
                        if RATIONALE_DIR in r.split("/")[:-1]:  # CX-D51: a rationale file records why a rule was chosen then
                            continue
                        adv("cites-superseded", "%s cites %s, which is superseded" % (where, ident))
                    else:
                        adv("cites-closed", "%s cites %s, which is %s; cite what replaced it" % (
                            where, ident, tags[ident]["word"]))
            for m in grammar.goal_re.finditer(line) if in_goal else ():
                if m.group(0) not in goal_ids and (m.group(0), grammar.rel(path)) not in nonexistent_seen:
                    nonexistent_seen.add((m.group(0), grammar.rel(path)))
                    adv("dangling-ref", "%s:%d names %s, which does not exist" % (grammar.rel(path), n, m.group(0)))
            for m in grammar.change_re.finditer(line):
                if m.group(0) not in changes and (m.group(0), grammar.rel(path)) not in nonexistent_seen:
                    nonexistent_seen.add((m.group(0), grammar.rel(path)))
                    adv("dangling-ref", "%s:%d names %s, which does not exist" % (grammar.rel(path), n, m.group(0)))

    with timing.span("manual checks"):
        out.extend(manual_checks(items, grammar, prefixes))
    with timing.span("source checks"):
        out.extend(check_source(src, grammar, prefixes, items, seen, tags))

    # A design that depends on a higher layer needs a dotted or two-way edge in the README diagram.
    diagram = model.get("diagram")
    deps = {}
    for p, s in subs.items():
        if s["design"]:
            m = re.search(r"\*Depends on:\*(.*?)\*Used by:\*",
                          "\n".join(read_text_lines(os.path.join(repo, s["design"]), errors="replace")), re.S)
            if m:
                deps[p] = {t for t in grammar.prefix_re.findall(m.group(1)) if t in prefixes and t != p}
    if diagram:
        order = {l["letter"]: n for n, l in enumerate(layers)}
        layer_of = {x["prefix"]: l["letter"] for l in layers for x in l["subsystems"]}

        aliases = cfg.diagram_aliases  # [layout] diagram_aliases: a subsystem that may use another box of the diagram

        def nodes(x):
            return {x, layer_of[x]} | ({aliases[x]} if x in aliases else set())

        edges = {(e["from"], e["to"]) for e in diagram["edges"]} | {(e["to"], e["from"]) for e in diagram["edges"] if e["mutual"]}
        for a, ds in sorted(deps.items()):
            for b in sorted(ds):
                if a in layer_of and b in layer_of and order[layer_of[b]] > order[layer_of[a]] \
                        and not any((x, y) in edges for x in nodes(a) for y in nodes(b)):
                    adv("layer-direction", "%s depends on %s, which is in a layer above it, and the README diagram has no edge for it"
                        % (a, b))

    # ------------------------------------------------------------------ layout
    readme_structure(grammar, layers, adv)  # CX-D16
    # Every subsystem prefix must start with its parent layer's single capital letter (CX-D10).
    for layer in layers:
        letter = layer["letter"]
        for s in layer["subsystems"]:
            if not s["prefix"].startswith(letter):
                adv("prefix-layer",
                    "%s/%s: subsystem %s is under layer %s (%s), so its prefix must start with %s "
                    "(rename the prefix to %s<S>- or move the subsystem to layer %s)"
                    % (cfg.docs, cfg.readme, s["prefix"], letter, layer["name"], letter, letter, s["prefix"][0]))
    listed = {os.path.join(repo, s["folder"]) for s in subs.values()}
    for path in glob.glob(os.path.join(docs, "**", cfg.design_file), recursive=True):
        d = os.path.dirname(path)
        r = os.path.relpath(d, docs).replace("\\", "/")
        if os.path.normpath(d) not in {os.path.normpath(x) for x in listed} and cfg.history_dir not in r.split("/") \
                and not any(r == u or r.startswith(u + "/") for u in cfg.unlisted_dirs):
            adv("folder-unlisted", "%s/%s/%s is in no table of %s/%s" % (cfg.docs, r, cfg.design_file, cfg.docs, cfg.readme))
    nums = defaultdict(set)
    for ident in list(seen) + list(items):
        m = grammar.id_re.match(ident)
        nums[(m.group(1), m.group(2))].add(int(m.group(3)))
    for ident in changes:
        nums[(cfg.project_prefix, cfg.letter("change"))].add(int(ident.rsplit(cfg.letter("change"), 1)[1]))
    for g in model.get("goal_files", []):
        if g["id"]:
            nums[(cfg.project_prefix, cfg.letter("goal"))].add(int(g["id"].rsplit(cfg.letter("goal"), 1)[1]))
    for (p, k), ns in sorted(nums.items()):
        missing = [n for n in range(1, max(ns) + 1) if n not in ns]
        if missing and not cfg.ids_enabled:  # CX-D46: with next-id a gap is normal (TC-D112 (4))
            adv("id-gap", "%s-%s: numbers %s are not used (ids are never renumbered; was one deleted?)" % (
                p, k, ", ".join(map(str, missing[:12])) + (" ..." if len(missing) > 12 else "")))
    for path in sorted(glob.glob(os.path.join(docs, "**", "*"), recursive=True)):
        if not os.path.isfile(path) or "__pycache__" in path or "/target/" in path.replace("\\", "/") or path.endswith((".pyc", ".png", ".svg")):
            continue
        with open(path, "rb") as fh:
            data = fh.read()
            if b"\0" not in data and b"\r\n" in data:
                adv("line-endings", "%s has CRLF line endings (the repository uses LF)" % grammar.rel(path))
    # MI-D20 (2), MI-D27: another project's id (`healthly-PS-D21`) is not allowed where an id of this project must stand.
    if grammar.foreign_re:
        field_re = re.compile(r"^\s*-\s+\*(Covers|Implementation Item Dependencies|Spawned):\*(.*)$")
        blocked_re = re.compile(r"^Summary:.*?Blocked By:(.*?)(?:Desc:|$)")
        paths = [p for s in subs.values() for p in (s["design"], s["impl"]) if p]
        paths += [c["file"] for c in model.get("change_files", [])]
        goal_field_re = re.compile(r"^\s*-\s+\*(Needs|Excludes):\*(.*)$")
        goal_rels = {g["file"] for g in model.get("goal_files", [])}
        paths += goal_rels
        for rel in sorted(set(paths)):
            field = None  # the field whose value is still running over the lines that follow it
            for n, line in enumerate(read_text_lines(os.path.join(repo, rel), errors="replace"), 1):
                m = field_re.match(line) or (rel in goal_rels and goal_field_re.match(line))
                if m:
                    field, spans = m.group(1), [m.group(2)]
                elif field and line.startswith(" ") and not line.lstrip().startswith(("- ", "* ")):
                    spans = [line]
                else:
                    field, spans = None, []
                    mb = blocked_re.match(line)
                    if mb:
                        spans = [("Blocked By", mb.group(1))]
                spans = [x if isinstance(x, tuple) else (field, x) for x in spans]
                spans += [("a done; by tag", t) for t in _done_by_details(line)]
                for name, text in spans:
                    for project, ident in grammar.foreign_refs(text):
                        adv("project-id-misplaced", "%s:%d: %s-%s is an id of the project %s, but %s holds ids of this "
                            "project only" % (rel, n, project, ident, project, name))
    # CX-D20: another project's ids, cited as <project>-<id> or with a prefix that nobody knows, in the design docs
    # (history excluded) and the manual pages. The generated overview and change index are derived, so not read.
    generated = {os.path.normcase(os.path.abspath(os.path.join(repo, *cfg.markdown.split("/")))),
                 os.path.normcase(os.path.join(docs, CHANGES_INDEX)),
                 os.path.normcase(os.path.join(docs, GOALS_INDEX))}
    skipped = os.path.normcase(os.path.join(docs, cfg.history_dir)) + os.sep
    pages = glob.glob(os.path.join(docs, "**", "*.md"), recursive=True)
    manual = os.path.join(repo, *cfg.manual_folder.split("/"))
    pages += [p for p in glob.glob(os.path.join(manual, "**", "*.md"), recursive=True)
              if os.path.basename(p) not in cfg.manual_ignore_files]
    projects = Projects(grammar)
    for path in sorted(set(os.path.normpath(p) for p in pages)):
        key = os.path.normcase(path)
        if key in generated or key.startswith(skipped):
            continue
        check_lines(grammar, projects, prefixes, grammar.rel(path), read_text_lines(path, errors="replace"), adv)
    for path, lines in src["files"]:  # CS-D10: the same two checks on the comments and test names of the source
        check_lines(grammar, projects, prefixes, path, lines, adv)
    # MC-D8 (4): the local settings file is for one machine, so git must not track it.
    if cfg.local_file:
        rel = grammar.rel_on_drive(cfg.local_file)
        if rel and not rel.startswith("..") and (git.run_git(repo, "ls-files", "--", rel) or "").strip():
            adv("local-config-tracked", "%s is tracked by git, but it holds the settings of one machine; add it to "
                ".gitignore and run git rm --cached %s" % (rel, rel))
    # MC-D10: a URL holds a token, so it does not belong in the committed file. One finding per URL, so that the baseline
    # counts them; the message must not repeat any of them.
    if cfg.shared_file:
        rel = grammar.rel_on_drive(cfg.shared_file) or os.path.abspath(cfg.shared_file).replace("\\", "/")
        for i in range(1, cfg.shared_notify_urls + 1):
            adv("notify-url-committed", "%s: [notify] urls entry %d is a URL with a token in a committed file; move it to "
                "dq-design.local.toml, and replace the token if the file was pushed" % (rel, i))
    return out


def normalise_status(text):
    """STATUS.md without what changes every day: the generation date, and any date or age in its text. Since OV-D18 the
    file holds nothing taken from git, so this matters only for the generation line and for an older STATUS.md."""
    text = re.sub(r"Generated by.*", "", text)
    text = re.sub(r"\d{4}-\d{2}-\d{2}", "D", text)
    return re.sub(r"\b\d+d\b", "d", text.replace("\r\n", "\n")).strip()


def modification_chain_notices(model, grammar):
    """CX-D38 (2): a notice for each approved decision with at least [checks] modification_chain_depth `modified by`
    tags, with a hint to consolidate it. Never a finding: it is returned apart from the findings and is not baselined.
    0 turns it off."""
    depth = grammar.cfg.data["checks"]["modification_chain_depth"]
    if depth < 1:
        return []
    out = []
    for ident, t in model["tags"].items():
        n = len(t["modified_by"])
        if t["word"] == "approved" and grammar.md in ident and n >= depth:
            out.append(("modification-chain-deep", "%s (%s) is modified by %d decisions (%s); consider consolidating it "
                        "and them into one new decision that supersedes them (`supersedes`, MI-D51)"
                        % (ident, t["where"], n, ", ".join(t["modified_by"]))))
    return out


def status_stale(existing_path, fresh_text):
    """True when docs/STATUS.md differs from what the script would write now, apart from dates and ages."""
    if not os.path.exists(existing_path):
        return True
    with open(existing_path, encoding="utf-8") as fh:
        return normalise_status(fh.read()) != normalise_status(fresh_text)


def index_stale(existing_path, fresh_text):
    """True when docs/changes.md differs from what the script would write now, apart from the generation line: unlike
    STATUS.md, the Created dates in the index are content, so they are compared (OV-D24)."""
    if not os.path.exists(existing_path):
        return True
    with open(existing_path, encoding="utf-8") as fh:
        existing = fh.read()

    def without_stamp(text):
        return re.sub(r"Generated by.*", "", text.replace("\r\n", "\n")).strip()

    return without_stamp(existing) != without_stamp(fresh_text)
