#!/usr/bin/env python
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
"""Build an overview page of the design: layers, subsystems and how far each has got.

Settings: dq-design.toml in the project root (see config.py; --config PATH, --show-config). The names of folders, files,
ids and status words below are the defaults.

Usage (from anywhere):
  python -m dq_design [-o OUTPUT.html] [--markdown [PATH]] [--json [PATH]] [--strict] [--stale-days N]

Outputs (all rendered from the same parsed numbers):
  -o, --output     the HTML page (default target/design-overview.html): the table, with the blocked count of a
                   subsystem expandable to its items and what they wait on; a ranking of what blocks the most
                   implementation items; and the README's layer diagram as a heat map coloured by completion.
  --markdown       the same as Markdown that renders on GitHub (default design/STATUS.md); the heat map is the
                   README's mermaid diagram with a colour and a percentage per box.
  --json           the numbers for other tooling (default target/design-overview.json).
  (always)         the cross-file consistency checks (impl_checks.py) (every decision covered by an item, Covers
                   and the Coverage table agreeing, the dependency graph, dangling and superseded references, the
                   Known gaps bullets, ...). Findings go to stderr as "check[kind]: ...". Every run does everything:
                   with --strict a problem or a finding the baseline does not allow fails, without it they are reported.

It reads only the design docs (the folder [project] docs, default design/), never the code:
  * design/README.md        the layer headings ("## P: Platform ...") and the subsystem tables
                            (prefix, name, folder), which give the two tiers; and the mermaid layer diagram.
  * every other *.md under design/  research (-R), questions (-Q) and decisions (-D), one per "- **XX-Dn**"
                            line, in design.md and in a subsystem's other files (wasm.md, process.md, ...).
                            An item belongs to the subsystem its prefix names, wherever it is written.
                            Files under history/ are ignored: nothing in them is counted or needs a tag (their
                            ids are only registered, so that live text citing one does not look dangling).
  * <folder>/implementation.md  the single-line "Summary:" of every item (dq-design docs/conventions.md).
  * design/changes/*.md     one change each (P-Cn, numbered for the whole project): a "# P-Cn Title" heading and a
                            "Summary:" line with its status and scope (the project, a layer or a subsystem).

Every decision, question and research item starts with one status tag right after its ID
(the vocabulary is in dq-design docs/conventions.md, "Status tags"):
  decision   *(proposed)*   *(approved 2026-12-03)*   *(deferred)*   *(deferred until XX-Rn)*   *(superseded by XX-Dn)*
  question   *(open)*   *(open proposed by XX-Dn)*   *(deferred)*   *(deferred until XX-Rn)*   *(settled by XX-Dn, ...)*   *(folded into XX-Qn)*   *(dropped)*
  research   *(todo)*   *(deferred)*   *(deferred until XX-Dn)*   *(done: research/file.md)*
  impl item  the Status: field of its Summary line
  change     the Status: field of its Summary line: open, accepted, deferred (until XX-Qn), done, rejected,
             folded into P-Cn
  --baseline, --update-baseline, --allow-new
                   the ratchet. design/design-baseline.txt lists the findings that existed when it was written. --strict
                   fails on a finding that is not listed (a new one) and on a listed one that is gone (remove it with
                   --update-baseline); a missing file is an empty baseline. --update-baseline refuses to add an entry unless --allow-new is given, so the file only shrinks.

Problems found while reading go to stderr; with --strict the exit code is 1 when there are any: a duplicate
ID, a prefix that is in no README table, an item without a tag or with a tag of another kind, a tag that names
an ID that does not exist, a decision that says it settles a question that is not settled by it, a Summary with
an unknown status, a subsystem with no design.md, a deferred item (decision, question or research) that names what it waits on
(`until XX-Rn`, optional) when every named item is already finished (done, settled, approved, superseded).
"""
import argparse
import collections
import colorsys
import glob
import html
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from collections import OrderedDict

from . import config, copies, impl_checks

# The project root and its docs folder; set by set_root() before anything reads them.
REPO = None
DOCS = None
NAME = None  # the project name shown in the titles and the root row


CFG = None  # the settings (config.Config) the grammar below was built from


def set_root(root, cfg=None):
    """Sets the project root and its settings (the defaults without a cfg) and builds the grammar from them."""
    global REPO, DOCS, NAME
    cfg = cfg or config.default_config()
    REPO = os.path.abspath(root)
    DOCS = os.path.join(REPO, *cfg.docs.split("/"))
    NAME = cfg.name or os.path.basename(REPO) or REPO
    configure(cfg)
    impl_checks.configure(cfg)


def default_root():
    """The git top level of the current directory."""
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, encoding="utf-8")
    except OSError:
        r = None
    if r is None or r.returncode != 0 or not r.stdout.strip():
        sys.exit("error: not inside a git repository; pass --root")
    return r.stdout.strip()



LAYER_RE = re.compile(r"^##\s+([A-Z]):\s+(.*?)\s*$")


def configure(cfg):
    """Builds the grammar of the docs (the regexes, the status tables, the files to skip) from the settings."""
    global CFG, TOP_LEVEL, ROW_RE, ITEM_RE, SUMMARY_RE, TAG_RE, TAGS, ID_ANY, SETTLES_RE, KIND_NAME
    global KD, KQ, KR, KI, STATUS_WORDS, TAG_CANON, ITEM_CANON, SUBJECT_RE, SUBJECT_EXTRA
    CFG = cfg
    KD, KQ, KR, KI = (cfg.letter(k) for k in config.KINDS)
    P = cfg.prefix
    # The files directly in docs that are not read as items: the configured ones, the readme and the Markdown output (it
    # is generated by this tool, so its lists must not be read back as items).
    top = set(cfg.top_level_ignore) | {cfg.readme}
    if DOCS:
        md = os.path.relpath(os.path.join(REPO, *cfg.markdown.split("/")), DOCS).replace("\\", "/")
        if not md.startswith(".."):
            top.add(md)
    TOP_LEVEL = top
    ROW_RE = re.compile(r"^\|\s*`(%s)-`\s*\|\s*(.*?)\s*\|\s*`([^`]+)`\s*\|" % P)
    ITEM_RE = re.compile(r"^\s*-\s+\*\*(%s)-([%s%s%s])(\d+)\*\*\s*(.*)$" % (P, KD, KQ, KR))
    SUMMARY_RE = re.compile(
        r"^Summary:\s+(%s)-%s(\d+)\s+Status:\s+(%s)\s+" % (P, KI, config.alt(cfg.status_words("implementation"))) +
        r"Blocked By:\s*(.*?)\s*Desc:\s*(.*)$"
    )
    TAG_RE = re.compile(r"^\*\((%s)\b([^)]*)\)\*" % config.alt(w for k in ("decision", "question", "research")
                                                          for w in cfg.status_words(k)))
    ID_ANY = re.compile(r"%s-[%s%s%s]\d+" % (P, KD, KQ, KR))
    # Where the rendered copies put an id's anchor (OV-D11): a definition's list item starts with `**XX-Dn**`, an item's
    # heading with its id.
    global COPY_DEF_RE, ITEM_HEAD_RE
    COPY_DEF_RE = re.compile(r"^\*\*(%s)\*\*" % ID_ANY.pattern)
    ITEM_HEAD_RE = re.compile(r"^((?:%s)-%s\d+)\b" % (P, KI))
    global ID_LINK_RE, CHANGE_ID_RE  # every id the HTML page turns into a link (OV-D11): items of all kinds, and changes
    CHANGE_ID_RE = re.compile(r"%s-%s\d+" % (re.escape(cfg.project_prefix), cfg.letter("change")))
    ID_LINK_RE = re.compile(r"\b(?:(?:%s)-[%s%s%s%s]\d+|%s)\b" % (P, KD, KQ, KR, KI, CHANGE_ID_RE.pattern))
    SETTLES_RE = re.compile(r"\bsettles (%s-%s\d+)" % (P, KQ))
    # Per kind letter: the counter of each status (by the default word of its role), the words the project writes, and
    # the translation of a written word to the default word that the checks work with.
    TAGS, STATUS_WORDS, TAG_CANON = {}, {}, {}
    for kind, letter in (("decision", KD), ("question", KQ), ("research", KR)):
        TAGS[letter] = {config.CANON_WORD[kind][role]: config.COUNTERS[kind][role]
                        for role in cfg.data["status"][kind].values()}
        STATUS_WORDS[letter] = cfg.status_words(kind)
        TAG_CANON[letter] = cfg.status_canon(kind)
    ITEM_CANON = cfg.status_canon("implementation")
    KIND_NAME = {KD: "decision", KQ: "question", KR: "research item"}
    # What a finding message is about, as opposed to how it is worded (see subjects()): item ids ("KC-D25", and "KC-D" in
    # an id-gap), the names of test functions that carry a decision id, and file paths (without the :line).
    PL, dl = config.lower_regex(P), KD.lower()
    SUBJECT_RE = re.compile(
        r"\b%s-[%s%s%s%s]\d*\b" % (P, KD, KQ, KR, KI) +      # an item id, or a prefix and kind
        r"|\b%s-%s\d*\b" % (re.escape(cfg.project_prefix), cfg.letter("change")) +  # a change id, or the change kind
        r"|\b%s_%s\d+_\w+" % (PL, dl) +                       # a test function named after a decision
        r"|[\w.{},/\\-]*[\w}]\.(?:md|rs|py|wit|txt|json|toml|yml|yaml)\b")  # a file path
    global LOCATION_RE
    LOCATION_RE = re.compile(r"\s*\([\w./\-]+\.\w+:\d+\)" +
                             "".join(r"|(?<=%s):\d+" % re.escape(e) for e in cfg.evidence_ext))
    SUBJECT_EXTRA = {"layer-direction": re.compile(r"\b%s\b" % P)}  # two bare prefixes: "KX depends on PX"


# The mermaid layer diagram in the README of the docs folder.
SUB_RE = re.compile(r'^\s*subgraph\s+(\w+)\["(.*)"\]\s*$')
NODE_RE = re.compile(r'^(\s*)(\w+)\["(.*)"\]\s*$')
EDGE_RE = re.compile(r'^\s*(\w+)\s+(-\.\s+"([^"]*)"\s+\.->|-\.->|<-->)\s+(\w+)\s*$')

# The counters of one subsystem (and so of a layer and of the root, by addition).
FIELDS = [
    "c_open", "c_accepted", "c_done", "c_deferred", "c_rejected", "c_folded",
    "r_done", "r_todo", "r_deferred",
    "q_settled", "q_open", "q_deferred",
    "d_approved", "d_proposed", "d_deferred", "d_superseded",
    "i_done", "i_active", "i_todo", "i_blocked", "i_dropped",
]
STATUS_FIELD = {"done": "i_done", "in progress": "i_active", "todo": "i_todo",
                "blocked": "i_blocked", "dropped": "i_dropped"}
# The counter of each change status (by the default word of its role).
CHANGE_FIELD = {config.CANON_WORD["change"][role]: field for role, field in config.COUNTERS["change"].items()}
# The fields counted for the scope of a row, where it differs from the row's total (see own counts in build()).
CHANGE_FIELDS = [f for f in FIELDS if f.startswith("c_")]
# What a blocker is waiting on a person for (as opposed to a subsystem or another item).
WAITING_KINDS = ("open question", "proposed decision", "research todo")
# The changes listed below the overview's table (the closed ones are only counted, the deferred ones have a page of
# their own: OV-D14, OV-D15).
LIVE_CHANGE = ("open", "accepted")
# The kinds that can be deferred, each with a page of its own (OV-D15): (counter, page name, what one item is called).
DEFERRED_PAGES = [("c_deferred", "changes", "change"), ("q_deferred", "questions", "question"),
                  ("r_deferred", "research", "research topic"), ("d_deferred", "decisions", "decision")]
DEFERRED_FIELDS = {f for f, _, _ in DEFERRED_PAGES}

problems = []
tags = {}         # item id -> its parsed status tag, for the reference checks
impl_status = {}  # implementation item id -> its status


def warn(msg):
    problems.append(msg)
    print("warning: " + msg, file=sys.stderr)


def zero():
    return OrderedDict((f, 0) for f in FIELDS)


def add(into, other):
    for f in FIELDS:
        into[f] += other[f]


def read_lines(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read().replace("\r\n", "\n").split("\n")


def parse_readme():
    """Returns an ordered list of layers: {letter, name, subsystems: [{prefix, name, folder}]}."""
    layers = []
    for line in read_lines(os.path.join(DOCS, CFG.readme)):
        m = LAYER_RE.match(line)
        if m:
            layers.append({"letter": m.group(1), "name": m.group(2), "subsystems": []})
            continue
        m = ROW_RE.match(line)
        if m and layers:
            folder = m.group(3).rstrip("/")
            if not folder.startswith(CFG.docs + "/"):
                folder = CFG.docs + "/" + folder
            layers[-1]["subsystems"].append(
                {"prefix": m.group(1), "name": m.group(2), "folder": folder}
            )
    return layers


def parse_diagram():
    """The README's mermaid diagram: {raw lines, groups (nested boxes), edges (the dotted and two-way ones)}."""
    raw, inside = [], False
    for line in read_lines(os.path.join(DOCS, CFG.readme)):
        if line.strip() == "```mermaid":
            inside, raw = True, []
        elif inside and line.strip() == "```":
            break
        elif inside:
            raw.append(line)
    top, stack, edges = [], [], []
    for line in raw:
        m = SUB_RE.match(line)
        if m:
            g = {"id": m.group(1), "label": m.group(2), "children": []}
            (stack[-1]["children"] if stack else top).append(g)
            stack.append(g)
        elif line.strip() == "end":
            if stack:
                stack.pop()
        elif NODE_RE.match(line):
            m = NODE_RE.match(line)
            if stack:
                stack[-1]["children"].append({"id": m.group(2), "label": m.group(3)})
        else:
            m = EDGE_RE.match(line)
            if m:
                edges.append({"from": m.group(1), "to": m.group(4), "label": m.group(3) or "",
                              "mutual": m.group(2).startswith("<")})
    return {"raw": raw, "groups": top, "edges": edges}


def attach_counts(node, layer_totals, counts):
    """Gives every box of the diagram its counters (`c`) and its completion (`pct`, None without items)."""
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


def git(*args):
    """Runs git in the repo; returns stdout, or None when git is missing or fails."""
    try:
        r = subprocess.run(["git", "-C", REPO] + list(args), capture_output=True,
                           text=True, encoding="utf-8")
    except OSError:
        return None
    return r.stdout if r.returncode == 0 else None


def last_change(paths):
    """Epoch seconds of the newest commit touching any of the paths, or None."""
    out = git("log", "-1", "--format=%ct", "--", *paths)
    return int(out.strip()) if out and out.strip() else None


def blame_times(path):
    """The author time of the commit that last changed each line of a file (index 0 = line 1)."""
    # Commits listed in .git-blame-ignore-revs (a bulk rewrite of the status tags, for example) are
    # skipped, so that they do not restart the age of every line they touched.
    ignore = os.path.join(REPO, ".git-blame-ignore-revs")
    extra = ["--ignore-revs-file", ignore] if os.path.exists(ignore) else []
    out = git("blame", "--line-porcelain", *extra, "--", path)
    if out is None:
        return []
    return [int(l.split()[1]) for l in out.split("\n") if l.startswith("author-time ")]


def classify_items(path, counts, seen, waiting, files, history, deferred=None):
    """Counts the items (decisions, questions, research) of one markdown file. `waiting[prefix]` collects
    {ident, path, line, field, text} of every item that waits on a person: an open question, a proposed
    decision, an undone research topic; `deferred[prefix]` the same, with `refs` (what reopens it), of every deferred
    one; `files[prefix]` the files that hold a subsystem's items.
    A file under history/ is a preserved, superseded document: its ids are registered, so that live
    text can still cite them, but it is not counted and its items need no tag."""
    lines = read_lines(path)
    for lineno, line in enumerate(lines, 1):
        m = ITEM_RE.match(line)
        if not m:
            continue
        prefix, kind, num, rest = m.group(1), m.group(2), m.group(3), m.group(4)
        ident = "%s-%s%s" % (prefix, kind, num)
        if ident in seen:
            warn("%s is defined twice (%s and %s)" % (ident, seen[ident], rel(path)))
            continue
        seen[ident] = rel(path)
        if history:
            continue
        files.setdefault(prefix, set()).add(rel(path))
        c = counts.get(prefix)
        if c is None:
            warn("%s in %s: prefix %s- is in no README table" % (ident, rel(path), prefix))
            continue
        tag = TAG_RE.match(rest)
        if not tag:
            warn("%s (%s:%d) has no status tag; it must start with one of %s"
                 % (ident, rel(path), lineno, ", ".join("*(%s)*" % w for w in STATUS_WORDS[kind])))
            continue
        written, detail = tag.group(1), tag.group(2)
        word = TAG_CANON[kind].get(written)  # the default word of the role: the checks work with those
        if word is None:
            warn("%s (%s:%d) is a %s but has the tag *(%s)*, which is not one of %s"
                 % (ident, rel(path), lineno, KIND_NAME[kind], written, ", ".join(STATUS_WORDS[kind])))
            continue
        field = TAGS[kind][word]
        c[field] += 1
        tags[ident] = {"word": word, "refs": expand_refs(detail), "where": "%s:%d" % (rel(path), lineno),
                       "settles": SETTLES_RE.findall(rest)}
        if field in ("d_proposed", "q_open", "r_todo"):
            waiting.setdefault(prefix, []).append(
                {"ident": ident, "path": rel(path), "line": lineno, "field": field,
                 "text": first_sentence(item_text(rest[tag.end():], line, lines, lineno))})
        elif field in DEFERRED_FIELDS and deferred is not None:
            deferred.setdefault(prefix, []).append(
                {"ident": ident, "path": rel(path), "line": lineno, "field": field,
                 "text": first_sentence(item_text(rest[tag.end():], line, lines, lineno)),
                 "refs": tags[ident]["refs"]})


def item_text(first, line, lines, lineno):
    """The whole text of a bullet (OV-D17): `first`, the rest of its line after the status tag, joined by single spaces
    with the lines that continue it, those indented deeper than its `-` up to a blank line, a less indented line or a
    nested list item. `lineno` counts from 1, so `lines[lineno]` is the line after it."""
    indent = len(line) - len(line.lstrip())
    parts = [first.strip()]
    for nxt in lines[lineno:]:
        body = nxt.strip()
        if not body or len(nxt) - len(nxt.lstrip()) <= indent or LIST_ITEM_RE.match(body):
            break
        parts.append(body)
    return " ".join(p for p in parts if p)


# A nested list item, which ends the text of the bullet above it (OV-D17).
LIST_ITEM_RE = re.compile(r"([-*+]|\d+[.)])\s")
# OV-D17: a sentence ends at . ? or ! (with any closing marks after it) followed by a space and a word that starts with
# a capital, a backtick, a digit, * ( [ or a quote, or by the end of the text; never inside a code span, nor after one
# of these abbreviations. With no end within FIRST_SENTENCE_MAX characters, the text is cut at a space, with an ellipsis.
SENTENCE_CLOSERS = ")\"'*_’”"
SENTENCE_STARTS = re.compile(r"[A-Z0-9`*(\[\"'‘“]")
ABBREVIATIONS = ("e.g", "i.e", "cf", "vs", "etc")
FIRST_SENTENCE_MAX = 300


def first_sentence(text):
    """The first sentence of an item's text (OV-D17)."""
    code = False
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch == "`":
            code = not code
        elif not code and ch in ".?!":
            end = i + 1
            while end < n and text[end] in SENTENCE_CLOSERS:
                end += 1
            if end == n:
                return text
            if text[end] == " ":
                word = text[:i].rsplit(" ", 1)[-1].lstrip("(").lower()
                after = text[end:].lstrip(" ")
                if (ch != "." or word not in ABBREVIATIONS) and after and SENTENCE_STARTS.match(after):
                    if end <= FIRST_SENTENCE_MAX:
                        return text[:end]
                    break
        if i >= FIRST_SENTENCE_MAX:
            break
        i += 1
    if n <= FIRST_SENTENCE_MAX:
        return text
    cut = text.rfind(" ", 0, FIRST_SENTENCE_MAX)
    return text[:cut if cut > 0 else FIRST_SENTENCE_MAX].rstrip() + "…"


def expand_refs(text):
    """The ids a tag names; 'KC-D26 to KC-D33' stands for every decision from the first to the last."""
    refs = []
    m = re.search(r"(%s)-%s(\d+) to \1-%s(\d+)" % (CFG.prefix, KD, KD), text)
    if m:
        refs += ["%s-%s%d" % (m.group(1), KD, n) for n in range(int(m.group(2)), int(m.group(3)) + 1)]
        text = text.replace(m.group(0), "")
    return refs + ID_ANY.findall(text)


FINISHED = {"done", "settled by", "folded into", "dropped", "approved", "superseded by"}


def check_references(all_ids):
    """Every id a tag names must exist, and a decision that settles a question must be named by it.
    A deferred item (decision, question or research) may name what it waits on (`until XX-Rn`); if it does, that must not be finished yet."""
    for ident, t in tags.items():
        if t["word"] == "deferred":
            if t["refs"] and all(r in tags and tags[r]["word"] in FINISHED for r in t["refs"]):
                warn("%s (%s) is deferred until %s, which is finished; decide it now"
                     % (ident, t["where"], ", ".join(t["refs"])))
        for ref in t["refs"]:
            if ref not in all_ids:
                warn("%s (%s) names %s, which does not exist" % (ident, t["where"], ref))
        for q in t["settles"]:
            qt = tags.get(q)
            if qt is None:
                warn("%s (%s) says it settles %s, which does not exist" % (ident, t["where"], q))
            elif qt["word"] not in ("settled by", "open proposed by") or ident not in qt["refs"]:
                warn("%s (%s) says it settles %s, but %s is tagged *(%s%s)*; name %s in its tag"
                     % (ident, t["where"], q, q, qt["word"], " " + ", ".join(qt["refs"]) if qt["refs"] else "", ident))


def classify_impl(path, counts, seen, blocked):
    """Counts the Summary lines of one implementation.md; every blocked one is appended to `blocked`."""
    for line in read_lines(path):
        if not line.startswith("Summary:"):
            continue
        m = SUMMARY_RE.match(line)
        if not m:
            warn("%s: unreadable Summary line: %s" % (rel(path), line[:80]))
            continue
        ident = "%s-%s%s" % (m.group(1), KI, m.group(2))
        if ident in seen:
            warn("%s is defined twice (%s and %s)" % (ident, seen[ident], rel(path)))
            continue
        seen[ident] = rel(path)
        c = counts.get(m.group(1))
        if c is None:
            warn("%s in %s: prefix %s- is in no README table" % (ident, rel(path), m.group(1)))
            continue
        status = ITEM_CANON[m.group(3)]  # the default word of the role
        blocked_by = m.group(4)
        impl_status[ident] = status
        if status == "blocked" and not blocked_by:
            warn("%s is blocked but names nothing in Blocked By" % ident)
        if status != "blocked" and blocked_by:
            warn("%s has Blocked By (%s) but status %s" % (ident, blocked_by, status))
        if status == "blocked":
            blocked.append({"id": ident, "prefix": m.group(1), "file": rel(path), "desc": m.group(5),
                            "blocked_by": [b.strip() for b in blocked_by.split(",") if b.strip()]})
        c[STATUS_FIELD[status]] += 1


def rel(path):
    return os.path.relpath(path, REPO).replace("\\", "/")


def blocker_kind(ident, prefixes):
    """What a name in a Blocked By list is: a question, a decision, a research topic, an item or a subsystem."""
    t = tags.get(ident)
    if t:
        return {"open": "open question", "open proposed by": "open question", "proposed": "proposed decision",
                "todo": "research todo"}.get(t["word"], "already " + t["word"])
    if ident in impl_status:
        return "item (%s)" % impl_status[ident]
    if ident in prefixes:
        return "subsystem"
    return "other"


def rank_blockers(blocked, prefixes):
    """Everything named in a Blocked By list, with the items it holds up, most items first."""
    by = OrderedDict()
    for b in blocked:
        for ref in b["blocked_by"]:
            by.setdefault(ref, []).append(b["id"])
    out = []
    for ref, items in by.items():
        kind = blocker_kind(ref, prefixes)
        t = tags.get(ref)
        out.append({"id": ref, "kind": kind, "waiting": kind in WAITING_KINDS, "items": items,
                    "where": t["where"] if t else None})
    out.sort(key=lambda x: (-len(x["items"]), x["id"]))
    return out


def build():
    layers = parse_readme()
    counts = {}
    for layer in layers:
        for s in layer["subsystems"]:
            counts[s["prefix"]] = zero()
    seen_design, seen_impl = {}, {}
    waiting, files, deferred = {}, {}, {}
    blocked = []
    # Items live in design.md and in the subsystem's other files (process.md, wasm.md, ...), so read
    # every markdown file once and attribute each item by its prefix. implementation.md holds only
    # Summary lines, and the files at the top of docs/ only describe the rules.
    for path in sorted(glob.glob(os.path.join(DOCS, "**", "*.md"), recursive=True)):
        r = os.path.relpath(path, DOCS).replace("\\", "/")
        if r in TOP_LEVEL or os.path.basename(path) == CFG.implementation_file:
            continue
        classify_items(path, counts, seen_design, waiting, files, history="/%s/" % CFG.history_dir in "/" + r,
                       deferred=deferred)
    blame = {}
    for layer in layers:
        for s in layer["subsystems"]:
            folder = os.path.join(REPO, s["folder"])
            design = os.path.join(folder, CFG.design_file)
            impl = os.path.join(folder, CFG.implementation_file)
            s["design"] = rel(design) if os.path.exists(design) else None
            s["impl"] = rel(impl) if os.path.exists(impl) else None
            if not s["design"]:
                warn("%s: no %s in %s" % (s["prefix"], CFG.design_file, s["folder"]))
            if s["impl"]:
                classify_impl(impl, counts, seen_impl, blocked)
            # The stale signal: when the subsystem last changed, and the oldest thing waiting on a
            # person (by the commit that last touched the line that names it).
            own = sorted(files.get(s["prefix"], set()) | {p for p in (s["design"], s["impl"]) if p})
            s["files"] = own
            s["stale"] = {"last": last_change(own), "oldest": None}
            dated = []
            s["waiting"] = waiting.get(s["prefix"], [])
            s["deferred"] = deferred.get(s["prefix"], [])
            for w in s["waiting"]:
                path, n = w["path"], w["line"]
                if path not in blame:
                    blame[path] = blame_times(path)
                if n <= len(blame[path]):
                    dated.append((blame[path][n - 1], w["ident"]))
            if dated:
                s["stale"]["oldest"] = min(dated)
    check_references(set(seen_design))
    # Changes are counted at their scope: the project (the root row), a layer or a subsystem. A row's total holds its
    # own changes and those of the rows under it; `own` holds only its own.
    changes = impl_checks.parse_changes(DOCS, REPO)
    root_own = zero()
    layer_own = {l["letter"]: zero() for l in layers}
    seen_change = {}
    for c in changes:
        for line in c["unreadable"]:
            warn("%s: unreadable Summary line: %s" % (c["file"], line[:80]))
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
    diagram = parse_diagram()
    layer_totals = {l["letter"]: l["total"] for l in layers}
    for g in diagram["groups"]:
        attach_counts(g, layer_totals, counts)
    blockers = rank_blockers(blocked, set(counts))
    change_files, changes = changes, [c for c in changes if c["id"] and not c.get("duplicate")]
    for c in changes:
        c["refs"] = expand_refs(c["detail"]) if c["status"] == "deferred" else []  # "until XX-Qn" (OV-D15)
    for layer in layers:
        layer["changes"] = [c for c in changes if c["scope"] == layer["letter"]]
        for s in layer["subsystems"]:
            s["changes"] = [c for c in changes if c["scope"] == s["prefix"]]
    defined = {**seen_design, **seen_impl, **seen_change}  # id -> the file that defines it (OV-D11)
    return {"layers": layers, "root": root, "root_own": root_own, "root_stale": root_stale, "blocked": blocked,
            "blockers": blockers, "diagram": diagram, "seen": seen_design, "changes": changes,
            "change_files": change_files, "defined": defined}


# The column labels are display text, not status words: "later" counts the deferred items and "cancelled" the dropped
# implementation items. Within a group every label starts with a different letter, because a narrow HTML page shows only
# that letter (with the label and its status word as a tooltip).
COLUMNS = [
    ("Changes", [("c_open", "open"), ("c_accepted", "accepted"), ("c_done", "done"), ("c_deferred", "later"),
                 ("c_rejected", "rejected")]),
    ("Questions", [("q_settled", "settled"), ("q_open", "open"), ("q_deferred", "later")]),
    ("Research", [("r_done", "done"), ("r_todo", "todo"), ("r_deferred", "later")]),
    ("Decisions", [("d_approved", "approved"), ("d_proposed", "proposed"), ("d_deferred", "later"),
                                  ("d_superseded", "superseded")]),
    ("Implementation", [("i_done", "done"), ("i_active", "active"), ("i_todo", "todo"),
                        ("i_blocked", "blocked"), ("i_dropped", "cancelled")]),
]
# What a label that is not the status word counts, for the tooltip.
LABEL_MEANS = {"later": "deferred", "cancelled": "dropped", "active": "in progress"}
N_COLS = 2 + sum(len(f) for _, f in COLUMNS) + 3
# Which fields get a colour when non-zero (a zero cell is never highlighted). The three that wait on
# a person get a light yellow background; a blocked implementation item gets red text.
ATTENTION = {"c_open": "hl", "q_open": "hl", "d_proposed": "hl", "r_todo": "hl", "i_blocked": "bad"}

CSS = """
body{font:14px/1.45 system-ui,sans-serif;margin:1.5rem 0;padding:0 1rem;color:#1b1f24}
h1{margin:.2rem 0}h2{margin:2rem 0 .4rem;font-size:1.1rem}.sub{color:#59636e;margin-bottom:1.2rem}
.leg,h2+.mute,table.rank{max-width:78rem}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:.25rem .35rem;border-bottom:1px solid #e3e6ea;text-align:right;white-space:nowrap}
th{font-weight:600;background:#f6f8fa;position:sticky;top:0}
td:first-child,th:first-child,td.name,th.name{text-align:left}
td.name{white-space:normal;min-width:11rem}
th.grp{text-align:center;border-left:2px solid #8c959f;border-bottom:3px solid #8c959f}
th.grp.g1{background:#dbe7f5;border-bottom-color:#4a7bb5}
th.grp.g2{background:#e0f0e3;border-bottom-color:#4a9a5c}
th.grp.g3{background:#f6ead6;border-bottom-color:#b9822f}
th.grp.g4{background:#ece0f3;border-bottom-color:#8a5aa8}
th.grp.g5{background:#f3e3e3;border-bottom-color:#a85a5a}
.own{color:#59636e;font-weight:400}
th .short{display:none}#overview.narrow th .full{display:none}#overview.narrow th .short{display:inline}
#overview.narrow th[title]{cursor:help}
td.g,th.g{border-left:2px solid #8c959f}
td.c,th.c{text-align:center}tr.root td{font-weight:700;background:#eef2f6;border-top:2px solid #59636e}
tr.layer td{font-weight:600;background:#f6f8fa}
tr.sub td.name{padding-left:1.8rem;font-weight:400}
.z{color:#b8bec6}.bad{color:#cf222e;font-weight:600}.mute{color:#59636e}
tr td.hl{background:#fff8c5;color:#7d4e00;font-weight:600}
.stale{color:#9a6700;font-weight:600}
.ok{color:#1a7f37}
.bar{display:inline-block;width:4rem;height:.55rem;background:#e3e6ea;border-radius:3px;vertical-align:middle;overflow:hidden}
.bar i{display:block;height:100%;background:#2da44e}
.pct{display:inline-block;width:2.6rem;text-align:right;color:#59636e}
code{color:#59636e;font-size:12px}a{color:#0969da;text-decoration:none}a:hover{text-decoration:underline}
tr.notstarted td.name a{opacity:.8}
.leg{margin-top:1rem;color:#59636e;font-size:13px}
label.tog{color:#0969da;text-decoration:underline dotted;cursor:pointer}
tr.detail{display:none}tr.detail:has(input.tog:checked){display:table-row}
@media (scripting:none){a.pg{pointer-events:none;color:inherit;text-decoration:none}}
@media (scripting:none) and (max-width:1000px){#overview th .full{display:none}#overview th .short{display:inline}}
tr.detail td{text-align:left;white-space:normal;background:#fff5f5;padding:.4rem 1.8rem}
tr.detail ul{margin:0;padding-left:1.2rem}
table.rank td.l,table.rank th.l{text-align:left;white-space:normal}
.hm .grp{border:1px solid #8c959f;border-radius:6px;padding:.4rem .5rem;margin:.4rem 0}
.hm .grp>.t{font-weight:600;margin-bottom:.3rem}
.hm .kids{display:flex;flex-wrap:wrap;gap:.4rem}
.hm .node{border:1px solid #8c959f;border-radius:4px;padding:.3rem .6rem;min-width:7.5rem}
.hm .node span,.hm .t span{color:#1b1f24;opacity:.75;font-weight:400}
.key{display:inline-block;width:1rem;height:.8rem;vertical-align:middle;border:1px solid #8c959f}
"""


# A deferred page reloads itself every 15 seconds by a script, so a viewer that runs no scripts leaves it alone (OV-D19).
RELOAD_JS = "<script>setTimeout(function(){location.reload();},15000);</script>"


def own_text(field, own):
    """' (n)' after the total of a change column of a layer or the root row, when the row's own scope has any."""
    return " (%d)" % own[field] if own is not None and field in CHANGE_FIELDS and own[field] else ""


def cell(field, value, first, toggle=None, own=None, href=None):
    cls = ["c", "g"] if first else ["c"]
    if value == 0:
        cls.append("z")
        return '<td class="%s">&middot;</td>' % " ".join(cls)
    if field in ATTENTION:
        cls.append(ATTENTION[field])
    extra = own_text(field, own)
    if extra:
        extra = '<span class="own" title="scoped to this row itself">%s</span>' % extra
    if toggle and field in toggle:
        # `toggle` maps a field to the id of the detail row its number opens; the number is a label for the checkbox
        # in that row, which CSS alone turns into showing it (OV-D19).
        return '<td class="%s"><label class="tog" for="cb-%s" title="show the items">%d</label>%s</td>' % (
            " ".join(cls), toggle[field], value, extra)
    if href and field in href:  # `href` maps a field to the page its number opens (OV-D15), in a new tab (OV-D8),
        # shown as plain text when the page runs no scripts (OV-D21)
        return ('<td class="%s"><a class="pg" href="%s" target="_blank" rel="noopener" title="list them">%d</a>%s</td>'
                % (" ".join(cls), html.escape(href[field]), value, extra))
    return '<td class="%s">%d%s</td>' % (" ".join(cls), value, extra)


def percent(c):
    """Implemented = done / (done + active + todo + blocked); None when nothing is planned."""
    planned = sum(c[f] for f in ("i_done", "i_active", "i_todo", "i_blocked"))
    return None if planned == 0 else 100.0 * c["i_done"] / planned


def progress(c):
    pct = percent(c)
    if pct is None:
        return '<td class="g z">no items</td>'
    return ('<td class="g"><span class="pct">%.0f%%</span> <span class="bar"><i style="width:%.1f%%"></i></span></td>'
            % (pct, pct))


def days_ago(epoch):
    return max(0, int((time.time() - epoch) // 86400))


def stale_cells(stale, stale_days):
    """Two cells: when the subsystem last changed, and the oldest item still waiting on a person."""
    if stale["last"] is None:
        last = '<td class="z">uncommitted</td>'
    else:
        age = days_ago(stale["last"])
        last = '<td class="%s">%s <span class="mute">(%dd)</span></td>' % (
            "stale" if age > stale_days else "",
            time.strftime("%Y-%m-%d", time.localtime(stale["last"])), age)
    if stale["oldest"] is None:
        oldest = '<td class="z">&middot;</td>'
    else:
        age = days_ago(stale["oldest"][0])
        oldest = '<td class="%s">%s <span class="mute">%dd</span></td>' % (
            "stale" if age > stale_days else "", html.escape(stale["oldest"][1]), age)
    return last + oldest


def row(cls, label_html, prefix_html, c, stale, stale_days, toggle=None, own=None, href=None):
    out = ['<tr class="%s"><td class="name">%s</td><td>%s</td>' % (cls, label_html, prefix_html)]
    for _, fields in COLUMNS:
        for i, (f, _) in enumerate(fields):
            out.append(cell(f, c[f], i == 0, toggle, own, href))
    out.append(progress(c))
    out.append(stale_cells(stale, stale_days))
    out.append("</tr>")
    return "".join(out)


def copies_dir(out_path):
    """The folder of the HTML copies of the docs, next to the page: `design-overview.files/` (OV-D11)."""
    return os.path.splitext(os.path.abspath(out_path))[0] + ".files"


def deferred_path(out_path, name):
    """The page of one kind's deferred items, next to the page: `design-overview-deferred-questions.html` (OV-D15)."""
    base, ext = os.path.splitext(os.path.abspath(out_path))
    return "%s-deferred-%s%s" % (base, name, ext or ".html")


def ref_status(ref, model):
    """What a deferred item waits on is now: 'open', 'settled by XX-Dn', 'done', ... (OV-D15)."""
    t = tags.get(ref)
    if t:
        return (t["word"] + " " + ", ".join(t["refs"])).strip()
    if ref in impl_status:
        return impl_status[ref]
    c = next((c for c in model["changes"] if c["id"] == ref), None)
    return (c["status"] or "no status") if c else "not defined"


def deferred_entry(ident_html, body_html, refs, model, ids, li_id=None):
    """One deferred item, in a page or a subsystem's list: its id, its text and what reopens it, with that status."""
    until = ""
    if refs:
        until = ' <span class="mute">until</span> ' + ", ".join(
            '%s <span class="mute">(%s)</span>' % (ids(r), ids(ref_status(r, model))) for r in refs)
    return '<li%s><code>%s</code> %s%s</li>' % (' id="%s"' % html.escape(li_id) if li_id else "", ident_html,
                                                 body_html, until)


def deferred_items(field, holder):
    """The deferred items of one kind that a layer (its own changes) or a subsystem holds."""
    if field == "c_deferred":
        return [c for c in holder.get("changes", []) if c["status"] == "deferred"]
    return [d for d in holder.get("deferred", []) if d["field"] == field]


def deferred_body(field, item, files, ids):
    """The text of a deferred entry: a change's title (a link to its file) and description, another item's text."""
    if field == "c_deferred":
        return "%s &mdash; %s" % (link(item["file"], item["title"] or item["id"], files), ids(item["desc"]))
    return ids(item["text"])


def item_id(field, item):
    return item["id"] if field == "c_deferred" else item["ident"]


def render_deferred(model, out_path, field, name, noun):
    """The page of one kind's deferred items (OV-D15): grouped by layer, then subsystem; the changes page starts with
    the changes scoped to the project. Every entry is anchored by its id; every id links to its definition."""
    files = urllib.parse.quote(os.path.basename(copies_dir(out_path)))

    def ids(text):
        return ids_html(text, model["defined"], files)

    def entries(items):
        return "<ul>%s</ul>" % "".join(
            deferred_entry(ids(item_id(field, it)), deferred_body(field, it, files, ids), it["refs"], model, ids,
                           item_id(field, it)) for it in items)
    title = "%s: deferred %s" % (html.escape(NAME), name)
    h = ["<!DOCTYPE html><html lang=en><meta charset=utf-8>"
         "<title>%s</title>" % title, "<style>%s</style><body>" % CSS, "<h1>%s</h1>" % title,
         '<div class="sub">Every %s that is deferred, from <code>%s/</code>; the &ldquo;later&rdquo; column of the '
         '<a href="%s">overview</a> counts them.</div>'
         % (noun, html.escape(CFG.docs), html.escape(urllib.parse.quote(os.path.basename(out_path))))]
    total = 0
    if field == "c_deferred":
        own = [c for c in model["changes"] if c["scope"] == "project" and c["status"] == "deferred"]
        if own:
            total += len(own)
            h += ['<h2 id="project">Project</h2>', entries(own)]
    for layer in model["layers"]:
        part = []
        own = deferred_items(field, layer)
        if own:
            part.append(entries(own))
        for s in layer["subsystems"]:
            items = deferred_items(field, s)
            if items:
                part += ['<h3 id="sub-%s">%s (<code>%s-</code>)</h3>' % (
                    html.escape(s["prefix"]), html.escape(s["name"]), html.escape(s["prefix"])), entries(items)]
        if part:
            total += len(own) + sum(len(deferred_items(field, s)) for s in layer["subsystems"])
            h.append('<h2 id="layer-%s">%s: %s</h2>' % (
                html.escape(layer["letter"]), html.escape(layer["letter"]), html.escape(layer["name"])))
            h += part
    if not total:
        h.append('<div class="mute">No %s is deferred.</div>' % noun)
    h.append(RELOAD_JS)
    return "\n".join(h)


def copy_href(path, files, anchor=None):
    """The link from the page to the HTML copy of a docs file (a path relative to the repository), and to an anchor
    in it. `files` is the name of the copies folder, which sits next to the page."""
    return "%s/%s.html%s" % (files, urllib.parse.quote(path), "#" + anchor if anchor else "")


def link(path, text, files):
    # OV-D8: a link to another file opens in a new tab, so the overview stays open; OV-D11: it opens the rendered copy.
    return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(copy_href(path, files)),
                                                                    html.escape(text))


def ids_html(text, defined, files):
    """`text` escaped, with every defined id in it a link to its definition in the HTML copy of its file, opening in
    a new tab (OV-D8, OV-D11). An id nothing defines stays text."""
    def sub(m):
        path = defined.get(m.group(0))
        if path is None:
            return m.group(0)
        href = copy_href(path, files, None if CHANGE_ID_RE.fullmatch(m.group(0)) else m.group(0))
        return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(href), m.group(0))
    return ID_LINK_RE.sub(sub, html.escape(text))


def write_copies(out_path, defined):
    """Brings the rendered copies of the docs next to the page up to date (OV-D11, OV-D12, OV-D22; `copies.py`)."""
    folder = copies_dir(out_path)
    written, kept, removed = copies.write_copies(
        REPO, CFG.docs, folder, COPY_DEF_RE, ITEM_HEAD_RE, defined, ID_LINK_RE, CHANGE_ID_RE)
    print("copies in %s: %d written, %d unchanged, %d removed" % (folder, written, kept, removed))


def blocker_label(ref, prefixes):
    return "%s (%s)" % (ref, blocker_kind(ref, prefixes))


def heat_color(pct):
    """Red (0%) through amber to green (100%); grey when there is nothing planned."""
    if pct is None:
        return "#e3e6ea"
    r, g, b = colorsys.hls_to_rgb(120.0 * pct / 100.0 / 360.0, 0.78, 0.65)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def pct_text(node):
    return "no items" if node["pct"] is None else "%.0f%%" % node["pct"]


def heat_html(node):
    blocked = node["c"]["i_blocked"]
    extra = ' &middot; <span class="bad">%d blocked</span>' % blocked if blocked else ""
    style = 'style="background:%s"' % heat_color(node["pct"])
    if "children" not in node:
        return '<div class="node" %s><b>%s</b><br><span>%s%s</span></div>' % (
            style, html.escape(node["label"]), pct_text(node), extra)
    kids = "".join(heat_html(ch) for ch in node["children"])
    return '<div class="grp" %s><div class="t">%s <span>%s%s</span></div><div class="kids">%s</div></div>' % (
        style, html.escape(node["label"]), pct_text(node), extra, kids)


def heat_mermaid(diagram):
    """The README's diagram with a percentage in every box and a fill colour per box."""
    nodes = {}

    def walk(n):
        nodes[n["id"]] = n
        for ch in n.get("children", []):
            walk(ch)
    for g in diagram["groups"]:
        walk(g)
    out = []
    for line in diagram["raw"]:
        m = SUB_RE.match(line)
        if m and m.group(1) in nodes:
            line = line.replace('["%s"]' % m.group(2), '["%s · %s"]' % (m.group(2), pct_text(nodes[m.group(1)])))
        else:
            m = NODE_RE.match(line)
            if m and m.group(2) in nodes:
                line = '%s%s["%s<br/>%s"]' % (m.group(1), m.group(2), m.group(3), pct_text(nodes[m.group(2)]))
        out.append(line)
    out.append("")
    for ident, n in nodes.items():
        out.append("  style %s fill:%s,stroke:#57606a,color:#1b1f24" % (ident, heat_color(n["pct"])))
    return "\n".join(out)


def edge_text(e):
    arrow = "&harr;" if e["mutual"] else "&rarr;"
    return "%s %s %s%s" % (e["from"], arrow, e["to"], " (%s)" % html.escape(e["label"]) if e["label"] else "")


def tool_origin():
    """Which dq-design made the page: 'dq-design v0.1.0' for a pinned tag or release, 'dq-design 0.1.0 (editable,
    C:/path)' for an editable install, 'dq-design 0.1.0 (git <commit>)' for an untagged git install, and the source folder
    when it runs from a checkout that is not installed."""
    from importlib import metadata
    try:
        dist = metadata.distribution("dq-design")
        direct = json.loads(dist.read_text("direct_url.json") or "{}")
    except (metadata.PackageNotFoundError, ValueError):
        return "dq-design (from %s)" % os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
    version = dist.version
    if direct.get("dir_info", {}).get("editable"):
        url = direct.get("url", "")
        path = urllib.request.url2pathname(urllib.parse.urlsplit(url).path) if url.startswith("file:") else url
        return "dq-design %s (editable, %s)" % (version, path.replace("\\", "/"))
    vcs = direct.get("vcs_info")
    if vcs:
        ref, commit = vcs.get("requested_revision"), vcs.get("commit_id", "")[:7]
        return "dq-design %s" % ref if ref else "dq-design %s (git %s)" % (version, commit)
    return "dq-design %s" % version


def render_html(model, out_path, stale_days):
    layers, prefixes = model["layers"], {s["prefix"] for l in model["layers"] for s in l["subsystems"]}
    files = urllib.parse.quote(os.path.basename(copies_dir(out_path)))  # the copies folder, next to the page

    def ids(text):
        return ids_html(text, model["defined"], files)
    # The pages of the deferred items, next to this one (OV-D15).
    pages = {f: urllib.parse.quote(os.path.basename(deferred_path(out_path, name))) for f, name, _ in DEFERRED_PAGES}
    h = ["<!DOCTYPE html><html lang=en><meta charset=utf-8>"
         "<title>%s design overview</title>" % html.escape(NAME),
         "<style>%s</style><body>" % CSS,
         "<h1>%s design overview</h1>" % html.escape(NAME),
         '<div class="sub">%d layers, %d subsystems. Generated from <code>%s/</code> by '
         "<code>%s</code> on %s.</div>"
         % (len(layers), sum(len(l["subsystems"]) for l in layers), html.escape(CFG.docs),
            html.escape(tool_origin()),
            time.strftime("%Y-%m-%d %H:%M %Z")),
         '<table id="overview"><thead><tr><th class=name rowspan=2>Layer / subsystem</th><th rowspan=2>Prefix</th>']
    for n, (title, fields) in enumerate(COLUMNS, 1):
        h.append('<th class="grp g g%d" colspan="%d">%s</th>' % (n, len(fields), title))
    h.append("<th class=g rowspan=2>Implemented</th><th rowspan=2>Last change</th>"
             "<th rowspan=2>Oldest waiting</th></tr><tr>")
    for title, fields in COLUMNS:
        for i, (f, label) in enumerate(fields):
            tip = "%s: %s" % (title, label) + (" (%s)" % LABEL_MEANS[label] if label in LABEL_MEANS else "")
            text = '<span class="full">%s</span><span class="short">%s</span>' % (label, label[0])
            if f in pages:  # a "later" header opens the page of that kind's deferred items (OV-D15, OV-D21)
                text = '<a class="pg" href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(pages[f]), text)
            h.append('<th class="%s" title="%s">%s</th>' % ("c g" if i == 0 else "c", html.escape(tip), text))
    h.append("</tr></thead><tbody>")
    h.append(row("root", "All of " + html.escape(NAME), "", model["root"], model["root_stale"], stale_days,
                 own=model["root_own"], href=pages))
    for layer in layers:
        h.append(row("layer", "%s: %s" % (layer["letter"], html.escape(layer["name"])), "",
                     layer["total"], layer["stale"], stale_days, own=layer["own"],
                     href={f: "%s#layer-%s" % (p, urllib.parse.quote(layer["letter"])) for f, p in pages.items()}))
        for s in layer["subsystems"]:
            name = link(s["design"], s["name"], files) if s["design"] else html.escape(s["name"])
            if s["impl"]:
                name += " <code>(%s)</code>" % link(s["impl"], "impl", files)
            cls = "sub" if s["impl"] else "sub notstarted"
            details = OrderedDict()  # field -> list items (html)
            opened = [c for c in s["changes"] if c["status"] == "open"]
            if opened:
                details["c_open"] = ['<li><code>%s</code> %s &mdash; %s</li>' % (
                    ids(c["id"]), link(c["file"], c["title"] or c["id"], files), ids(c["desc"])) for c in opened]
            if s["blocked"]:
                details["i_blocked"] = [
                    "<li><code>%s</code> waits on %s &mdash; %s</li>" % (
                        ids(b["id"]), ", ".join("<b>%s</b>" % ids(blocker_label(r, prefixes))
                                                for r in b["blocked_by"]), ids(b["desc"]))
                    for b in s["blocked"]]
            for f in ("q_open", "d_proposed", "r_todo"):
                lis = ['<li><code>%s</code> <span class="mute">(%s:%d)</span> %s</li>' % (
                    ids(w["ident"]), html.escape(w["path"]), w["line"], ids(w["text"]))
                    for w in s["waiting"] if w["field"] == f]
                if lis:
                    details[f] = lis
            for f, _, _ in DEFERRED_PAGES:  # each entry leads to its place on the kind's page (OV-D15)
                lis = [deferred_entry(
                    '<a class="pg" href="%s#%s" target="_blank" rel="noopener">%s</a>' % (
                        html.escape(pages[f]), urllib.parse.quote(item_id(f, it)), html.escape(item_id(f, it))),
                    deferred_body(f, it, files, ids), it["refs"], model, ids) for it in deferred_items(f, s)]
                if lis:
                    details[f] = lis
            toggle = {f: "%s-%s" % (f, s["prefix"]) for f in details}
            h.append(row(cls, name, "<code>%s-</code>" % s["prefix"], s["c"], s["stale"], stale_days,
                         toggle or None))
            for f, lis in details.items():
                h.append('<tr class="detail" id="%s"><td colspan="%d"><input type="checkbox" class="tog" id="cb-%s" '
                         'autocomplete="off" hidden><ul>%s</ul></td></tr>' % (toggle[f], N_COLS, toggle[f], "".join(lis)))
    h.append("</tbody></table>")
    h.append('<div class="leg">A change counts in the row of its scope and in every row above it; in a layer or the '
             "top row, (n) is how many of them are scoped to that row itself. "
             "Yellow cell = work waiting on a person (change open, research todo, question open, "
             "decision proposed; only shown when above zero). Red = blocked implementation item. Click any of "
             "these numbers to list the items (for a blocked one, what it waits on). &middot; = zero. &ldquo;Implemented&rdquo; is done / "
             "(done + active + todo + blocked), cancelled (dropped) items excluded. &ldquo;later&rdquo; counts "
             "the deferred items; its header, and its numbers in the top and layer rows, open a page that lists "
             "them. On a narrow window the column headers show their first letter; hover for the "
             "name. A subsystem with no "
             "<code>implementation.md</code> shows no items rather than 0%%.<br>&ldquo;Last change&rdquo; is "
             "the newest commit touching the subsystem's design.md or implementation.md. &ldquo;Oldest "
             "waiting&rdquo; is the oldest open question, proposed decision or research todo, dated by the "
             "commit that last changed the line that names it (so rewording a line restarts its clock). "
             "Amber when older than %d days.</div>" % stale_days)

    live = [c for c in model["changes"] if c["status"] in LIVE_CHANGE]
    h.append("<h2>Changes: open and accepted</h2>")
    if not live:
        h.append('<div class="mute">No change is open or accepted.</div>')
    else:
        h.append('<table class="rank"><thead><tr><th class="l">Change</th><th class="l">Status</th>'
                 '<th class="l">Scope</th><th class="l">Spawned</th><th class="l">Description</th></tr></thead><tbody>')
        for c in live:
            h.append('<tr><td class="l"><code>%s</code> %s</td><td class="l">%s</td><td class="l">%s</td>'
                     '<td class="l">%s</td><td class="l">%s</td></tr>' % (
                         ids(c["id"]), link(c["file"], c["title"] or c["id"], files),
                         ids((c["status"] + " " + c["detail"]).strip()), html.escape(c["scope"]),
                         ids(", ".join(c["spawned"])), ids(c["desc"])))
        h.append("</tbody></table>")

    waiting = [b for b in model["blockers"] if b["waiting"]]
    other = [b for b in model["blockers"] if not b["waiting"]]
    h.append("<h2>Decide next: what blocks the most implementation items</h2>")
    h.append(rank_table_html(waiting, "Nothing blocked waits on a person.", ids))
    if other:
        h.append("<h2>Other things implementation items wait on</h2>")
        h.append(rank_table_html(other, "", ids))

    h.append("<h2>Dependency view: completion by subsystem</h2>")
    h.append('<div class="hm">%s</div>' % "".join(heat_html(g) for g in model["diagram"]["groups"]))
    h.append('<div class="leg">The layer diagram of <code>' + html.escape(CFG.docs + "/" + CFG.readme) +
             "</code>; a layer builds on the ones below it. Colour = implemented share, from red (0%%) to green (100%%); "
             '<span class="key" style="background:#e3e6ea"></span> grey = no items. Exceptions to '
             "&ldquo;builds on the layer below&rdquo;: %s.</div>"
             % "; ".join(edge_text(e) for e in model["diagram"]["edges"]))
    # OV-D19: the open detail rows (their checked boxes) are kept in the tab's sessionStorage, written on every toggle
    # and before the 15-second reload, and checked again on load. A viewer that runs no scripts never reloads.
    h.append("<script>var K='dq-design-open:'+location.pathname,S;"
             "try{S=window.sessionStorage;}catch(x){S=null;}"
             "function load(){try{return JSON.parse(S&&S.getItem(K)||'[]');}catch(x){return [];}}"
             "function save(){if(!S)return;var o=[];document.querySelectorAll('input.tog:checked').forEach("
             "function(b){o.push(b.closest('tr.detail').id);});try{S.setItem(K,JSON.stringify(o));}catch(x){}}"
             "load().forEach(function(i){var b=document.getElementById('cb-'+i);if(b&&b.classList.contains('tog'))"
             "b.checked=true;});"
             "document.addEventListener('change',function(e){if(e.target.matches('input.tog'))save();});"
             "setTimeout(function(){save();location.reload();},15000);"
             # When the table would be wider than the window, the column headers show only their first letter.
             "function fit(){var t=document.getElementById('overview'),d=document.documentElement;"
             "t.classList.remove('narrow');if(d.scrollWidth>d.clientWidth)t.classList.add('narrow');}"
             "window.addEventListener('resize',fit);fit();"
             "</script>")
    return "\n".join(h)


def rank_table_html(blockers, empty, ids):
    """`ids` escapes a text and links the ids in it (`ids_html`). No "Defined at" column: a defined blocker links to
    its definition (OV-D13)."""
    if not blockers:
        return '<div class="mute">%s</div>' % html.escape(empty)
    h = ['<table class="rank"><thead><tr><th class="l">Blocker</th><th class="l">Kind</th><th>Blocks</th>'
         '<th class="l">Items</th></tr></thead><tbody>']
    for b in blockers:
        h.append('<tr><td class="l"><b>%s</b></td><td class="l">%s</td><td>%d</td><td class="l">%s</td></tr>' % (
                     ids(b["id"]), b["kind"], len(b["items"]), ids(", ".join(b["items"]))))
    h.append("</tbody></table>")
    return "".join(h)


# ---------------------------------------------------------------------------------------------- Markdown

def md_link(href, text, out_dir):
    return "[%s](%s)" % (text, os.path.relpath(os.path.join(REPO, href), out_dir).replace("\\", "/"))


def md_nums(c, own=None):
    return ["·" if c[f] == 0 else str(c[f]) + own_text(f, own) for _, fields in COLUMNS for f, _ in fields]


def md_row(label, prefix, c, own=None):
    """A row of STATUS.md's table: counts and the implemented share, nothing taken from git (OV-D18)."""
    pct = percent(c)
    cells = [label, prefix] + md_nums(c, own) + ["no items" if pct is None else "%.0f%%" % pct]
    return "| " + " | ".join(cells) + " |"


def md_rank(blockers, empty):
    if not blockers:
        return [empty, ""]
    out = ["| Blocker | Kind | Blocks | Items | Defined at |", "|---|---|---:|---|---|"]
    for b in blockers:
        out.append("| `%s` | %s | %d | %s | %s |" % (
            b["id"], b["kind"], len(b["items"]), ", ".join("`%s`" % i for i in b["items"]),
            "`%s`" % b["where"] if b["where"] else ""))
    out.append("")
    return out


def render_markdown(model, out_path):
    layers, prefixes = model["layers"], {s["prefix"] for l in model["layers"] for s in l["subsystems"]}
    out_dir = os.path.dirname(os.path.abspath(out_path))
    short = ["%s %s" % (title[0], label) for title, fields in COLUMNS for _, label in fields]
    o = ["# %s design status" % NAME, "",
         "Generated by `python -m dq_design` from the docs on %s. Do not edit by hand." % time.strftime("%Y-%m-%d"),
         "", "C = changes, Q = questions, R = research, D = decisions, I = implementation items. "
         "later = deferred, cancelled = dropped. "
         "Implemented = done / (done + active + todo + blocked). A change counts in the row of its scope and in every "
         "row above it; in a layer or the top row, (n) is how many are scoped to that row itself.", "",
         "| Layer / subsystem | Prefix | " + " | ".join(short) + " | Implemented |",
         "|---|---|" + "---:|" * (len(short) + 1)]
    o.append(md_row("**All of %s**" % NAME, "", model["root"], model["root_own"]))
    for layer in layers:
        o.append(md_row("**%s: %s**" % (layer["letter"], layer["name"]), "", layer["total"], layer["own"]))
        for s in layer["subsystems"]:
            name = md_link(s["design"], s["name"], out_dir) if s["design"] else s["name"]
            if s["impl"]:
                name += " ([impl](%s))" % os.path.relpath(os.path.join(REPO, s["impl"]), out_dir).replace("\\", "/")
            o.append(md_row("&nbsp;&nbsp;" + name, "`%s-`" % s["prefix"], s["c"]))
    o += ["", "## Changes: open and accepted", ""]
    live = [c for c in model["changes"] if c["status"] in LIVE_CHANGE]
    if not live:
        o += ["No change is open or accepted.", ""]
    else:
        o += ["| Change | Status | Scope | Spawned | Description |", "|---|---|---|---|---|"]
        for c in live:
            o.append("| %s | %s | %s | %s | %s |" % (
                md_link(c["file"], "%s %s" % (c["id"], c["title"]), out_dir), (c["status"] + " " + c["detail"]).strip(),
                c["scope"], ", ".join("`%s`" % i for i in c["spawned"]),
                html.escape(c["desc"], quote=False).replace("|", "\\|")))
        o.append("")
    o += ["## Blocked items", ""]
    any_blocked = False
    for layer in layers:
        for s in layer["subsystems"]:
            if not s["blocked"]:
                continue
            any_blocked = True
            o += ["<details><summary>%s (<code>%s-</code>): %d blocked</summary>" % (
                s["name"], s["prefix"], len(s["blocked"])), ""]
            for b in s["blocked"]:
                o.append("- `%s` waits on %s: %s" % (b["id"], ", ".join(
                    "`%s` (%s)" % (r, blocker_kind(r, prefixes)) for r in b["blocked_by"]), b["desc"]))
            o += ["", "</details>", ""]
    if not any_blocked:
        o += ["Nothing is blocked.", ""]
    o += ["## Waiting on a person", ""]
    any_waiting = False
    for kind, field in (("Open questions", "q_open"), ("Proposed decisions", "d_proposed"),
                        ("Research todo", "r_todo")):
        for layer in layers:
            for s in layer["subsystems"]:
                ws = [w for w in s["waiting"] if w["field"] == field]
                if not ws:
                    continue
                any_waiting = True
                o += ["<details><summary>%s: %s (<code>%s-</code>): %d</summary>" % (
                    kind, s["name"], s["prefix"], len(ws)), ""]
                for w in ws:
                    o.append("- `%s` (`%s:%d`) %s" % (
                        w["ident"], w["path"], w["line"], html.escape(w["text"], quote=False)))
                o += ["", "</details>", ""]
    if not any_waiting:
        o += ["Nothing is waiting on a person.", ""]
    waiting = [b for b in model["blockers"] if b["waiting"]]
    other = [b for b in model["blockers"] if not b["waiting"]]
    o += ["## Decide next: what blocks the most implementation items", ""]
    o += md_rank(waiting, "Nothing blocked waits on a person.")
    if other:
        o += ["### Other things implementation items wait on", ""] + md_rank(other, "")
    o += ["## Build order", "",
          "Derived from the `Depends on items` of every implementation item, rolled up to subsystems; nothing here is "
          "written by hand. A step builds on the steps above it. Subsystems that depend on each other share a step "
          "and are built together behind their seams. Only subsystems with an `implementation.md` are listed.", "",
          "| Step | Subsystems | Builds on | Items done |", "|---:|---|---|---:|"]
    for k, st in enumerate(model["order"], 1):
        needs = sorted({q for m in st["members"] for q in st["needs"][m]})
        o.append("| %d | %s | %s | %d / %d |" % (
            k, " + ".join("`%s`" % m for m in st["members"]), ", ".join("`%s`" % q for q in needs) or "nothing",
            st["done"], st["total"]))
    o += ["", "## Dependency view: completion by subsystem", "",
          "The layer diagram of [README.md](README.md), coloured by implemented share (red 0%, green 100%, "
          "grey no items). A layer builds on the ones below it; the dotted and two-way arrows are the exceptions.",
          "", "```mermaid", heat_mermaid(model["diagram"]), "```", ""]
    return "\n".join(o)


# ------------------------------------------------------------------------------------------------- JSON

def iso(epoch):
    return None if epoch is None else time.strftime("%Y-%m-%d", time.localtime(epoch))


def stale_json(stale):
    oldest = stale["oldest"]
    return {"last_change": iso(stale["last"]),
            "oldest_waiting": None if oldest is None else
            {"id": oldest[1], "date": iso(oldest[0]), "age_days": days_ago(oldest[0])}}


def counts_json(c):
    d = OrderedDict(c)
    pct = percent(c)
    d["implemented_pct"] = None if pct is None else round(pct, 1)
    return d


def own_json(own):
    """The change counters of the changes scoped to a layer or the project itself (counts holds the roll-up)."""
    return OrderedDict((f, own[f]) for f in CHANGE_FIELDS)


# The JSON output's format. A reader checks it; a change that removes or renames a key or changes what a value means
# raises it, an added key does not (readers ignore keys they do not know).
JSON_FORMAT = 1


def render_json(model, checks=()):
    def box(n):
        d = {"id": n["id"], "label": n["label"], "counts": counts_json(n["c"])}
        if "children" in n:
            d["children"] = [box(ch) for ch in n["children"]]
        return d
    layers = []
    for layer in model["layers"]:
        subs = []
        for s in layer["subsystems"]:
            subs.append({"prefix": s["prefix"], "name": s["name"], "folder": s["folder"],
                         "design": s["design"], "implementation": s["impl"], "counts": counts_json(s["c"]),
                         "blocked": s["blocked"], **stale_json(s["stale"])})
        layers.append({"letter": layer["letter"], "name": layer["name"], "counts": counts_json(layer["total"]),
                       "own_changes": own_json(layer["own"]), **stale_json(layer["stale"]), "subsystems": subs})
    return json.dumps({
        "format": JSON_FORMAT,
        "generated": time.strftime("%Y-%m-%d"),
        "root": {"counts": counts_json(model["root"]), "own_changes": own_json(model["root_own"]),
                 **stale_json(model["root_stale"])},
        "layers": layers,
        "changes": [{"id": c["id"], "title": c["title"], "file": c["file"], "status": c["status"],
                     "detail": c["detail"], "scope": c["scope"], "spawned": c["spawned"], "description": c["desc"]}
                    for c in model["changes"]],
        "blockers": model["blockers"],
        "diagram": {"boxes": [box(g) for g in model["diagram"]["groups"]], "edges": model["diagram"]["edges"]},
        "problems": problems,
        "checks": [{"kind": k, "message": m} for k, m in checks],
    }, indent=2) + "\n"


# ------------------------------------------------------------------------------------------ ratchet

# The baseline file format. 1 (no format line): an entry is the kind and the whole message without file:line, so rewording
# a message made every baselined finding of that kind look new. 2: an entry is the kind and the subjects of the message
# (see subjects()), which do not change when the prose around them is reworded.
BASELINE_FORMAT = 2
FORMAT_RE = re.compile(r"^#\s*dq-design baseline format:\s*(\d+)\s*$")
BASELINE_HEADER = (
    "# dq-design baseline format: %d\n" % BASELINE_FORMAT +
    "# Findings of dq-design that existed when they were recorded. Generated by\n"
    "# `python -m dq_design baseline update`; do not edit by hand.\n"
    "# A finding listed here is tolerated. A finding not listed fails the build, and so does a listed one that is gone\n"
    "# (remove it with `baseline update`). The file can only shrink: adding to it needs --allow-new.\n")
# LOCATION_RE (a :line position after a file name) is built from the settings by configure().


# SUBJECT_RE and SUBJECT_EXTRA (what a message is about; kinds whose messages name subjects of another shape) are built
# from the settings by configure().


def subjects(msg, kind=None):
    """The sorted, distinct subjects of a message: the ids, test names and paths it mentions, without positions."""
    msg = LOCATION_RE.sub("", msg)
    found = set(SUBJECT_RE.findall(msg))
    if kind in SUBJECT_EXTRA:
        found.update(SUBJECT_EXTRA[kind].findall(msg))
    return sorted(found)


def fingerprint(kind, msg, version=BASELINE_FORMAT):
    """What identifies a finding across edits. Format 2: the kind and the subjects of the message, so that neither editing
    a line above it nor rewording the message makes it look new. Format 1: the kind and the message without the
    file:line positions."""
    if version == 1:
        return "%s %s" % (kind, LOCATION_RE.sub("", msg))
    return " ".join([kind] + subjects(msg, kind))


def read_baseline(path):
    """Returns (format, Counter of fingerprints); a finding that occurs twice is listed twice. A file with no format
    line is format 1."""
    version, prints = 1, collections.Counter()
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            m = FORMAT_RE.match(line)
            if m:
                version = int(m.group(1))
            elif line.strip() and not line.startswith("#"):
                prints[line] += 1
    return version, prints


def write_baseline(path, prints):
    write(path, BASELINE_HEADER + "".join(p + "\n" for p in sorted(prints)))


def partition(findings, baseline, version=BASELINE_FORMAT):
    """Splits findings (kind, message) into (new, known, fixed): new = not in the baseline, known = in it,
    fixed = baseline entries with no finding any more (a list of fingerprints). The baseline is a Counter of the
    fingerprints of the given format."""
    left = baseline.copy()
    new, known = [], []
    for kind, msg in findings:
        fp = fingerprint(kind, msg, version)
        if kind not in impl_checks.EPHEMERAL and left[fp] > 0:
            left[fp] -= 1
            known.append((kind, msg))
        else:
            new.append((kind, msg))
    return new, known, sorted(fp for fp, n in left.items() for _ in range(n))


def write(path, text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("wrote %s" % path)


DEFAULT = object()  # "the option was given without a path"


INIT_README = """# {name} design

## P: Platform

| Prefix | Name | Folder |
|---|---|---|
| `EX-` | Example | `example/` |
"""
INIT_DESIGN = """# Example

*Depends on:* nothing.
*Used by:* nothing.

## Decisions

- **EX-D1** *(proposed)* Replace this with a decision of your own. A decision is approved by writing the date: `*(approved 2026-01-31)*`.

## Questions

- **EX-Q1** *(open)* Replace this with something you have not settled yet.
"""
INIT_CHANGE = """# {id} Example change

Summary: {id} Status: open Scope: project Desc: Replace this with an idea or request of your own.

- *Spawned:*
- *Outcome:*

A change records an idea or a request for later; it is open until someone takes it on. Then it becomes accepted and
Spawned names the questions, decisions and items it led to. Its Scope is the project, a layer letter or a subsystem
prefix.
"""


def init_project(root, docs, name):
    """Writes a starter dq-design.toml and a one-subsystem docs tree under `root`; never overwrites a file."""
    if not docs or os.path.isabs(docs) or docs.startswith("/") or ".." in docs.replace("\\", "/").split("/"):
        print("error: --docs must be a folder inside the project, not %r" % docs, file=sys.stderr)
        return 2
    docs = docs.replace("\\", "/").strip("/")
    name = name or os.path.basename(root)
    files = [
        ("dq-design.toml", 'schema = 1\n\n[project]\nname = %s\ndocs = %s\n' % (json.dumps(name), json.dumps(docs))),
        (docs + "/" + config.DEFAULTS["project"]["readme"], INIT_README.format(name=name)),
        (docs + "/example/" + config.DEFAULTS["layout"]["design_file"], INIT_DESIGN),
        # One open change (TC-D7): open needs nothing in Spawned or Outcome, so it can be edited or deleted freely.
        (docs + "/" + config.DEFAULTS["changes"]["folder"] + "/" + config.DEFAULTS["ids"]["change"] + "1.md",
         INIT_CHANGE.format(id="%s-%s1" % (config.DEFAULTS["ids"]["project_prefix"], config.DEFAULTS["ids"]["change"]))),
    ]
    os.makedirs(root, exist_ok=True)
    for rel_path, text in files:
        path = os.path.join(root, *rel_path.split("/"))
        if os.path.exists(path):
            print("kept %s (it exists)" % path)
        else:
            write(path, text)
    print("next: edit the README table and design.md, then run `python -m dq_design build --markdown` and commit "
          "(`python -m dq_design --show-config` lists every setting)")
    return 0


COMMANDS = {
    "build": "write the HTML overview (and Markdown and JSON when asked) and print the findings (the default when no "
             "command is given)",
    "check": "print the findings and write nothing but the JSON when asked",
    "baseline": "baseline update: rewrite the baseline from the current findings",
    "init": "write a starter dq-design.toml and a small docs tree",
}

# Which options each command takes (the options themselves are in add_option).
COMMAND_OPTIONS = {
    None: ("root", "config", "show-config", "name", "output", "markdown", "json", "strict", "stale-days", "baseline",
           "update-baseline", "allow-new"),
    "build": ("root", "config", "name", "output", "markdown", "json", "strict", "stale-days", "baseline"),
    "check": ("root", "config", "name", "json", "strict", "stale-days", "baseline"),
    "baseline": ("root", "config", "name", "stale-days", "baseline", "allow-new"),
}


def add_option(p, name, top):
    """One option of the command line. A command's own parser must not overwrite what was given before the command
    (`--root X check`), so its options default to SUPPRESS; the top-level parser holds the real defaults."""
    def d(value):
        return value if top else argparse.SUPPRESS
    if name == "root":
        p.add_argument("--root", metavar="DIR", default=d(None),
                       help="the project root (default: the git top level of the current directory)")
    elif name == "config":
        p.add_argument("--config", metavar="PATH", default=d(None),
                       help="the settings file (default: dq-design.toml in the root; the defaults without one)")
    elif name == "show-config":
        p.add_argument("--show-config", action="store_true", default=d(False),
                       help="print the effective settings as a dq-design.toml and exit")
    elif name == "name":
        p.add_argument("--name", metavar="NAME", default=d(None),
                       help="the project name in the titles (default: [project] name, else the name of the root folder)")
    elif name == "output":
        p.add_argument("-o", "--output", default=d(None), metavar="PATH",
                       help="the HTML page (default [output] html, target/design-overview.html)")
    elif name == "markdown":
        p.add_argument("--markdown", nargs="?", const=DEFAULT, metavar="PATH", default=d(None),
                       help="also write Markdown (default [output] markdown, STATUS.md in the docs folder)")
    elif name == "json":
        p.add_argument("--json", nargs="?", const=DEFAULT, metavar="PATH", default=d(None),
                       help="also write JSON (default [output] json, target/design-overview.json)")
    elif name == "strict":
        p.add_argument("--strict", action="store_true", default=d(False), help="exit 1 if any problem was found")
    elif name == "stale-days":
        p.add_argument("--stale-days", type=int, default=d(None),
                       help="flag a change or a waiting item older than this many days (default [project] stale_days, 14)")
    elif name == "baseline":
        p.add_argument("--baseline", default=d(None), metavar="PATH",
                       help="the ratchet: findings recorded here are tolerated, a new one fails --strict, and so does a "
                            "recorded one that is gone. A missing file is an empty baseline "
                            "(default [output] baseline, design-baseline.txt in the docs folder)")
    elif name == "update-baseline":
        p.add_argument("--update-baseline", action="store_true", default=d(False),
                       help="rewrite the baseline from the current findings; refuses to add an entry without "
                            "--allow-new (the same as the command `baseline update`)")
    elif name == "allow-new":
        p.add_argument("--allow-new", action="store_true", default=d(False),
                       help="with --update-baseline or `baseline update`: accept findings that are not in the baseline yet")


def build_parser():
    ap = argparse.ArgumentParser(
        description=__doc__.split("\n")[0],
        epilog="Without a command, `build` runs, so the options of earlier releases keep working.")
    for name in COMMAND_OPTIONS[None]:
        add_option(ap, name, True)
    sub = ap.add_subparsers(dest="command", metavar="{%s}" % ",".join(COMMANDS))
    for command, text in COMMANDS.items():
        p = sub.add_parser(command, help=text, description=text)
        for name in COMMAND_OPTIONS.get(command, ("root", "name")):
            add_option(p, name, False)
        if command == "baseline":
            p.add_argument("action", choices=["update"], help="update: rewrite the baseline file")
        if command == "init":
            p.add_argument("--docs", default=argparse.SUPPRESS, metavar="DIR",
                           help="the design-docs folder to create (default design)")
    return ap


def main(argv=None):
    ap = build_parser()
    args = ap.parse_args(argv)
    if args.command == "init":
        return init_project(os.path.abspath(args.root if args.root else os.getcwd()),
                            getattr(args, "docs", config.DEFAULTS["project"]["docs"]), args.name)
    if args.command == "baseline":
        args.update_baseline = True
    root = os.path.abspath(args.root if args.root else default_root())
    try:
        cfg = config.load(root, args.config)
    except config.ConfigError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if args.show_config:
        print(config.dump(cfg), end="")
        return 0
    if args.name:
        cfg.data["project"]["name"] = args.name
    if args.stale_days is None:
        args.stale_days = cfg.stale_days
    set_root(root, cfg)
    if not os.path.isfile(os.path.join(DOCS, cfg.readme)):
        print("error: %s/%s does not exist; [project] docs in %s names the design-docs folder (default %s; it was "
              "docs before 0.3.0)" % (cfg.docs, cfg.readme, config.CONFIG_NAME, config.DEFAULTS["project"]["docs"]),
              file=sys.stderr)
        return 2

    def at(rel_path):
        return os.path.join(REPO, *rel_path.split("/"))

    if args.output is None:
        args.output = at(cfg.html)
    if args.markdown is DEFAULT:
        args.markdown = at(cfg.markdown)
    if args.json is DEFAULT:
        args.json = at(cfg.json)
    if args.baseline is None:
        args.baseline = at(cfg.baseline)
    model = build()
    model["order"] = impl_checks.build_order(model["layers"], SUMMARY_RE, REPO)
    writes = args.command in (None, "build")  # `check` and `baseline update` leave the pages alone
    if writes:
        write(args.output, render_html(model, args.output, args.stale_days))
        for field, name, noun in DEFERRED_PAGES:  # OV-D15
            write(deferred_path(args.output, name), render_deferred(model, args.output, field, name, noun))
        write_copies(args.output, model["defined"])
    status_path = at(cfg.markdown)
    if writes and args.markdown:
        write(args.markdown, render_markdown(model, args.markdown))
    findings = impl_checks.run({
        "layers": model["layers"], "tags": tags, "seen": model["seen"], "summary_re": SUMMARY_RE,
        "docs": DOCS, "repo": REPO, "top_level": TOP_LEVEL,
        "diagram": model["diagram"], "changes": model["change_files"]})
    written = args.markdown and os.path.abspath(args.markdown) == os.path.abspath(status_path)
    if not written and impl_checks.status_stale(status_path, render_markdown(model, status_path)):
        findings.append(("status-stale", "%s is out of date; run python -m dq_design build --markdown" % cfg.markdown))
    # The approved decisions against HEAD. [approval] bypass_env set to 1 (by the person who commits, never an agent)
    # turns these findings into notices.
    if cfg.enabled("approval_guard"):
        guard, notices = impl_checks.approval_guard(REPO, DOCS, TOP_LEVEL, tags, model["seen"])
    else:
        guard, notices = [], []
    if os.environ.get(cfg.bypass_env) == "1":
        notices, guard = notices + guard, []
    findings += guard
    off = cfg.disabled_kinds()  # a group switched off in [checks], and single kinds in disable_kinds
    findings = [f for f in findings if f[0] not in off]
    # A missing baseline is an empty one: every finding is then new.
    if os.path.exists(args.baseline):
        version, old = read_baseline(args.baseline)
    else:
        version, old = BASELINE_FORMAT, collections.Counter()
    if version > BASELINE_FORMAT:
        print("error: %s is baseline format %d; this dq-design reads up to format %d (upgrade dq-design)"
              % (rel(args.baseline), version, BASELINE_FORMAT), file=sys.stderr)
        return 2
    if version < BASELINE_FORMAT and old:
        notices.append(("baseline-format", "%s is baseline format %d, entries are matched the old way; run "
                        "python -m dq_design baseline update to write format %d"
                        % (rel(args.baseline), version, BASELINE_FORMAT)))
    new, known, fixed = partition(findings, old, version)
    if args.update_baseline:
        baselined = [(k, m) for k, m in findings if k not in impl_checks.EPHEMERAL]
        added = [f for f in new if f[0] not in impl_checks.EPHEMERAL]
        if added and not args.allow_new:
            for kind, msg in added:
                print("check[%s]: %s" % (kind, msg), file=sys.stderr)
            print("refusing to add %d finding(s) to the baseline; fix them, or pass --allow-new" % len(added),
                  file=sys.stderr)
            return 1
        write_baseline(args.baseline, [fingerprint(k, m) for k, m in baselined])
        print("baseline: %d entries (%d added, %d removed)" % (len(baselined), len(added), len(fixed)))
        new = [f for f in new if f[0] in impl_checks.EPHEMERAL]
        fixed = []
    for kind, msg in new:
        print("check[%s]: %s" % (kind, msg), file=sys.stderr)
    for kind, msg in notices:
        print("notice[%s]: %s" % (kind, msg), file=sys.stderr)
    for fp in fixed:
        print("check[baseline-fixed]: %s is gone; run python -m dq_design baseline update" % fp,
              file=sys.stderr)
    by_kind = OrderedDict()
    for kind, _ in new:
        by_kind[kind] = by_kind.get(kind, 0) + 1
    for kind, n in sorted(by_kind.items()):
        print("  %-22s %d" % (kind, n))
    if args.json:
        write(args.json, render_json(model, findings))
    print("%d problems; findings: %d new, %d known (in %s), %d fixed; %d notices"
          % (len(problems), len(new), len(known), rel(args.baseline), len(fixed), len(notices)))
    return 1 if (args.strict and (problems or new or fixed)) else 0


configure(config.default_config())  # the default grammar, until set_root() builds the project's

if __name__ == "__main__":
    sys.exit(main())
