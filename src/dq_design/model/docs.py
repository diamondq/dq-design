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
"""Parsing README.md, design.md (decisions, questions, research) and changes/*.md."""
import glob
import os
import re
from collections import OrderedDict

from .. import tag_grammar
from .impl import item_fields, read_text_lines

LAYER_RE = re.compile(r"^##\s+([A-Z]):\s+(.*?)\s*$")
# The mermaid layer diagram in the README of the docs folder.
SUB_RE = re.compile(r'^\s*subgraph\s+(\w+)\["(.*)"\]\s*$')
NODE_RE = re.compile(r'^(\s*)(\w+)\["(.*)"\]\s*$')
EDGE_RE = re.compile(r'^\s*(\w+)\s+(-\.\s+"([^"]*)"\s+\.->|-\.->|<-->)\s+(\w+)\s*$')

# A nested list item, which ends the text of the bullet above it (OV-D17).
LIST_ITEM_RE = re.compile(r"([-*+]|\d+[.)])\s")
# CX-D30 (3): the id of a line that looks like an item, once its case is fixed; with a leading zero no id can be read.
CANONICAL_ID_RE = re.compile(r"^([A-Z]{2,3})-[DQR][1-9]\d*$")
# OV-D17: a sentence ends at . ? or ! (with any closing marks after it) followed by a space and a word that starts with
# a capital, a backtick, a digit, * ( [ or a quote, or by the end of the text; never inside a code span, nor after one
# of these abbreviations. With no end within FIRST_SENTENCE_MAX characters, the text is cut at a space, with an ellipsis.
SENTENCE_CLOSERS = ")\"'*_’”"
SENTENCE_STARTS = re.compile(r"[A-Z0-9`*(\[\"'‘“]")
ABBREVIATIONS = ("e.g", "i.e", "cf", "vs", "etc")
FIRST_SENTENCE_MAX = 300

# The words of a finished id (MI-D37): a question `done`, `dropped` or `superseded`, a decision `approved` or
# `superseded`, an item or research topic `done`; and `folded into`, which only a change still has.
FINISHED = {"done", "dropped", "approved", "superseded", "folded into"}
DEFERRED_FIELDS = {"c_deferred", "q_deferred", "r_deferred", "d_deferred"}
BLOCKED_FIELDS = {"q_blocked", "r_blocked", "d_blocked"}  # MI-D35: `c_blocked` is a change's, kept in parse_change


def parse_readme(grammar):
    """Returns an ordered list of layers: {letter, name, subsystems: [{prefix, name, folder}]}."""
    layers = []
    for line in read_text_lines(os.path.join(grammar.docs, grammar.cfg.readme)):
        m = LAYER_RE.match(line)
        if m:
            layers.append({"letter": m.group(1), "name": m.group(2), "subsystems": []})
            continue
        m = grammar.row_re.match(line)
        if m and layers:
            folder = m.group(3).rstrip("/")
            if not folder.startswith(grammar.cfg.docs + "/"):
                folder = grammar.cfg.docs + "/" + folder
            layers[-1]["subsystems"].append(
                {"prefix": m.group(1), "name": m.group(2), "folder": folder}
            )
    return layers


def parse_diagram(grammar):
    """The README's mermaid diagram: {raw lines, groups (nested boxes), edges (the dotted and two-way ones)}."""
    raw, inside = [], False
    for line in read_text_lines(os.path.join(grammar.docs, grammar.cfg.readme)):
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


def _clause_ids(grammar, detail):
    """The decision ids that the detail of a `modifies` or `modified by` clause names (MI-D31, MI-D38)."""
    return list(OrderedDict.fromkeys(grammar.decision_id_re.findall(detail)))


def classify_items(path, counts, seen, waiting, files, history, grammar, tags, warn, deferred=None, blocked_tags=None,
                   malformed=None):
    """Counts the items (decisions, questions, research) of one markdown file. `waiting[prefix]` collects
    {ident, path, line, field, text} of every item that waits on a person: an open question, a proposed
    decision, an undone research topic; `deferred[prefix]` the same, with `refs` (what reopens it), of every deferred
    one; `blocked_tags[prefix]` the same, with `blockers` (what it waits on, MI-D35), of every blocked one;
    `files[prefix]` the files that hold a subsystem's items.
    A file under history/ is a preserved, superseded document: its ids are registered, so that live
    text can still cite them, but it is not counted and its items need no tag.
    `malformed` collects {rule, ident, where, reasons, line} of every line that breaks the grammar (CX-D30): the checks
    report them as `tag-malformed` and `item-line-malformed`. A bullet that only looks like an item (lower case, not
    bold, a `*` bullet, a colon) is looked for in a design file only, and only with a prefix of the README."""
    lines = read_text_lines(path)
    is_design = os.path.basename(path) == grammar.cfg.design_file
    for lineno, line in enumerate(lines, 1):
        m = grammar.item_re.match(line)
        read = None
        if m:
            prefix, kind, num = m.group(1), m.group(2), m.group(3)
            ident = "%s-%s%s" % (prefix, kind, num)
            if ident in seen:
                warn("%s is defined twice (%s and %s)" % (ident, seen[ident], grammar.rel(path)))
                continue
            if num.startswith("0"):  # no id can be read (MI-D36 (1)): reported, nothing registered
                if malformed is not None and not history and prefix in counts:
                    read = read_tag_line(line)
                    malformed.append({"rule": "item-line-malformed", "ident": ident, "line": line.strip(),
                                      "where": "%s:%d" % (grammar.rel(path), lineno),
                                      "reasons": read.reasons if read else
                                      ["the id has a leading zero (`**XX-Dn**`, no zero before the number)"]})
                continue
        else:
            if not is_design or malformed is None or history or line.lstrip()[:1] not in ("-", "*", "+"):
                continue
            read = read_tag_line(line)
            if not isinstance(read, tag_grammar.Malformed) or read.rule != "item-line-malformed" \
                    or read.id.split("-")[0] not in counts:
                continue
            ident, prefix = read.id, read.id.split("-")[0]
            # CX-D30 (3): the id is registered only when it can be read with its case or bolding changed.
            if CANONICAL_ID_RE.match(ident) and ident not in seen:
                seen[ident] = grammar.rel(path)
                files.setdefault(prefix, set()).add(grammar.rel(path))
            malformed.append({"rule": read.rule, "ident": ident, "where": "%s:%d" % (grammar.rel(path), lineno),
                              "reasons": read.reasons, "line": line.strip()})
            continue
        seen[ident] = grammar.rel(path)
        if history:
            continue
        files.setdefault(prefix, set()).add(grammar.rel(path))
        c = counts.get(prefix)
        if c is None:
            warn("%s in %s: prefix %s- is in no README table" % (ident, grammar.rel(path), prefix))
            continue
        read = read_tag_line(line)
        if not isinstance(read, tag_grammar.ItemTag):
            # MI-D36: a line that breaks the grammar is not counted; its id stays registered (CX-D30 (3)). The checks
            # report it (`tag-malformed`, `item-line-malformed`, CX-D30 (1) and (2)).
            if malformed is not None:
                rule = read.rule if read else "item-line-malformed"
                reasons = read.reasons if read else ["the line does not have the shape `- **XX-Dn** *(status)* text` "
                                                     "(MI-D36 (1)); check the indent and the spaces"]
                malformed.append({"rule": rule, "ident": ident, "where": "%s:%d" % (grammar.rel(path), lineno),
                                  "reasons": reasons, "line": line.strip()})
            continue
        word = read.status if read.status in grammar.tags_map[kind] else None  # one of the words of this kind (TC-D81)
        if word is None:
            warn("%s (%s:%d) is a %s but has the tag *(%s)*, which is not one of %s"
                 % (ident, grammar.rel(path), lineno, grammar.kind_name[kind], read.status,
                    ", ".join(grammar.status_words[kind])))
            continue
        field = grammar.tags_map[kind][word]
        c[field] += 1
        detail = clause_text(read)
        tags[ident] = {"word": word, "detail": detail, "refs": grammar.expand_refs(detail),
                       "where": "%s:%d" % (grammar.rel(path), lineno),
                       "by": [] if word == "blocked" else grammar.expand(read.clauses.get("by", "")),
                       # MI-D35: what a `blocked; by` tag waits on, of any kind (a change too).
                       "blocked_by": blockers(grammar, read.clauses.get("by", "")) if word == "blocked" else [],
                       "proposed_by": grammar.expand(read.clauses.get("proposed by", "")),
                       "findings": read.clauses.get("findings", ""),
                       "settles": [i for i in grammar.id_any.findall(read.clauses.get("settles", "")) if grammar.mq in i],
                       "modifies": _clause_ids(grammar, read.clauses.get("modifies", "")),
                       "modified_by": _clause_ids(grammar, read.clauses.get("modified by", ""))}
        if field in ("d_proposed", "q_todo", "r_todo"):
            waiting.setdefault(prefix, []).append(
                {"ident": ident, "path": grammar.rel(path), "line": lineno, "field": field,
                 "text": first_sentence(item_text(read.text, line, lines, lineno))})
        elif field in BLOCKED_FIELDS and blocked_tags is not None:
            blocked_tags.setdefault(prefix, []).append(
                {"ident": ident, "path": grammar.rel(path), "line": lineno, "field": field,
                 "text": first_sentence(item_text(read.text, line, lines, lineno)),
                 "blockers": tags[ident]["blocked_by"]})
        elif field in DEFERRED_FIELDS and deferred is not None:
            deferred.setdefault(prefix, []).append(
                {"ident": ident, "path": grammar.rel(path), "line": lineno, "field": field,
                 "text": first_sentence(item_text(read.text, line, lines, lineno)),
                 "refs": []})  # a `deferred` tag waits on nothing (MI-D37 (2)); a wait is `blocked; by` (MI-D35)


def blockers(grammar, text):
    """The ids a blocker list names, of any kind (an item, a decision, a question, a research topic, a change), in order
    and without repeats (MI-D35 (1))."""
    return list(OrderedDict.fromkeys(grammar.expand(text) + grammar.change_re.findall(text)))


def read_tag_line(line):
    """The grammar module's reading of one item line (MI-D36): an ItemTag, a Malformed or None."""
    return tag_grammar.read_item_line(line)


def clause_text(read):
    """The tag of an ItemTag after its status word, as written: `; by XX-Dn; modifies XX-Dm`, or empty."""
    return "".join("; %s %s" % (name, detail) for name, detail in read.clauses.items())


def check_references(all_ids, tags, warn):
    """Every id a tag names must exist, and a decision that settles a question must be named by it (`done; by` or, for
    a question that is only proposed, `todo; proposed by`)."""
    for ident, t in tags.items():
        for ref in t["refs"]:
            if ref not in all_ids:
                warn("%s (%s) names %s, which does not exist" % (ident, t["where"], ref))
        for q in t["settles"]:
            qt = tags.get(q)
            if qt is None:
                warn("%s (%s) says it settles %s, which does not exist" % (ident, t["where"], q))
            elif qt["word"] not in ("done", "todo") or ident not in qt["by"] + qt["proposed_by"]:
                warn("%s (%s) says it settles %s, but %s is tagged *(%s%s)*; name %s in its tag"
                     % (ident, t["where"], q, q, qt["word"], qt["detail"], ident))


def parse_decisions(lines, grammar):
    """{id: {word, detail, text, lines}} of every decision bullet: the status word and detail of its tag, its text (the
    bullet and its indented continuation, whitespace collapsed, without the tag) and the lines as written."""
    out = {}
    for i, line in enumerate(lines):
        m = grammar.guard_item_re.match(line)
        if not m:
            continue
        block, j = [m.group(2)], i + 1
        while j < len(lines):
            nxt = lines[j]
            if grammar.def_re.match(nxt) or nxt.startswith("#") or (nxt.strip() and not nxt.startswith((" ", "\t"))):
                break
            block.append(nxt)
            j += 1
        text = " ".join(" ".join(block).split())
        t = grammar.guard_tag_re.match(text)
        out[m.group(1)] = {"word": t.group(1) if t else None, "detail": t.group(2) if t else "",
                           "text": text[t.end():] if t else text, "lines": lines[i:j]}
    return out


def changes_folder(grammar):
    """The absolute path of the [changes] folder of the docs."""
    return os.path.join(grammar.docs, *grammar.cfg.changes_folder.split("/"))


def change_files(grammar):
    """The change files: every .md under the [changes] folder of the docs, at any depth, except a README.md."""
    folder = changes_folder(grammar)
    return sorted(p for p in glob.glob(os.path.join(folder, "**", "*.md"), recursive=True)
                  if os.path.basename(p).lower() != "readme.md")


def parse_change(path, grammar):
    """One change file: {id, title, file, line, n_summary, summary_first, summary_id, unreadable (Summary lines that do
    not parse), status (the word of its role, or None), detail (the tag text after the word), scope, desc,
    created (the Created: text), source (the Source: text), rel (the path under the changes folder), spawned (ids),
    outcome, questions (see change_questions)}. The id is the one in the '# P-C12 Title' heading; None when there is no such heading."""
    lines = read_text_lines(path, errors="replace")
    out = {"id": None, "title": "", "file": grammar.rel(path), "line": 1,
           "n_summary": 0, "summary_first": False, "summary_id": None, "unreadable": [], "status": None,
           "detail": "", "scope": "", "desc": "", "created": "", "source": "",
           "rel": os.path.relpath(path, changes_folder(grammar)).replace("\\", "/"),
           "spawned": [], "outcome": ""}
    start = 0
    for n, line in enumerate(lines, 1):
        h = grammar.change_head_re.match(line)
        if h:
            out["id"], out["title"], out["line"], start = h.group(1), h.group(2).strip(), n, n
            break
    body = lines[start:]
    sums = [l for l in body if l.startswith("Summary:")]
    first = next((l for l in body if l.strip()), "")
    out["n_summary"], out["summary_first"] = len(sums), first.startswith("Summary:")
    for s in sums:
        m = grammar.change_summary_re.match(s)
        if not m:
            out["unreadable"].append(s)
        elif out["summary_id"] is None:
            out["summary_id"], out["status"] = m.group(1), m.group(2)
            out["detail"], out["scope"], out["desc"] = m.group(3).strip(), m.group(4), m.group(5).strip()
    f = item_fields(body)
    out["created"] = f.get("created", "").strip()
    out["source"] = f.get("source", "").strip()
    spawned = f.get("spawned", "")
    out["spawned"] = list(OrderedDict.fromkeys(grammar.expand(spawned) + grammar.change_re.findall(spawned)))
    out["outcome"] = f.get("outcome", "").strip()
    out["questions"] = change_questions(body, grammar)
    return out


QUESTIONS_HEAD_RE = re.compile(r"^##\s+Questions to settle when accepted\s*$", re.IGNORECASE)
QUESTION_RE = re.compile(r"^\s{0,3}(\d+)[.)]\s+(.*)$")
# MI-D40: the tag of an answered question of a change is `*(done; by <ids>)*`; the old `*(settled by <ids>)*` is no
# longer read (TC-D91 (3)).
QUESTION_TAG_RE = re.compile(r"^\*\(done; by ([^)]*)\)\*\s*")


def change_questions(body, grammar):
    """The questions of a change (MI-D19): None when the file has no '## Questions to settle when accepted' section,
    else the list of its numbered questions, each {n, line (1-based within the body), text (the question without its
    tag), tagged (a settled-by tag is present), settled (the ids in the tag)}. A section that says 'None.' (or holds no
    numbered list) has no questions. The section ends at the next '## ' heading."""
    start = next((i for i, l in enumerate(body) if QUESTIONS_HEAD_RE.match(l)), None)
    if start is None:
        return None
    questions, fence = [], None
    for i in range(start + 1, len(body)):
        line = body[i]
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if m:
            fence = None if fence == m.group(1)[0] else (fence or m.group(1)[0])
            continue
        if fence:
            continue
        if line.startswith("## "):
            break
        q = QUESTION_RE.match(line)
        if q:
            questions.append({"n": int(q.group(1)), "line": i + 1, "parts": [q.group(2)]})
        elif questions and line.strip():
            questions[-1]["parts"].append(line.strip())
    out = []
    for q in questions:
        text = " ".join(q.pop("parts")).strip()
        t = QUESTION_TAG_RE.match(text)
        ids = []
        if t:
            ids = list(OrderedDict.fromkeys(grammar.expand(t.group(1)) + grammar.change_re.findall(t.group(1))))
            text = text[t.end():]
        out.append({"n": q["n"], "line": q["line"], "text": text, "tagged": bool(t), "settled": ids})
    return out


def parse_changes(grammar):
    return [parse_change(p, grammar) for p in change_files(grammar)]


def goal_files(grammar):
    """The goal files: every .md directly in the [goals] folder of the docs, except a README.md (MI-D22)."""
    folder = os.path.join(grammar.docs, *grammar.cfg.goals_folder.split("/"))
    return sorted(p for p in glob.glob(os.path.join(folder, "*.md")) if os.path.basename(p).lower() != "readme.md")


def _goal_refs(text, grammar):
    """The ids a `Needs:` or `Excludes:` field names, of every kind, goals included."""
    return list(OrderedDict.fromkeys(
        grammar.expand(text) + grammar.change_re.findall(text) + grammar.goal_re.findall(text)))


def parse_goal(path, grammar, lines=None):
    """One goal file (MI-D22), read from `path` unless its `lines` are given (a copy at git HEAD): {id, title, file, line, n_summary, summary_first, summary_id, unreadable (Summary lines
    that do not parse), status (the word of its role, or None), desc, created, needs (ids), excludes (ids),
    done_when, outcome}. The id is the one in the '# P-G1 Title' heading; None when there is no such heading."""
    if lines is None:
        lines = read_text_lines(path, errors="replace")
    out = {"id": None, "title": "", "file": grammar.rel(path), "line": 1, "n_summary": 0, "summary_first": False,
           "summary_id": None, "unreadable": [], "status": None, "desc": ""}
    start = 0
    for n, line in enumerate(lines, 1):
        h = grammar.goal_head_re.match(line)
        if h:
            out["id"], out["title"], out["line"], start = h.group(1), h.group(2).strip(), n, n
            break
    body = lines[start:]
    sums = [l for l in body if l.startswith("Summary:")]
    first = next((l for l in body if l.strip()), "")
    out["n_summary"], out["summary_first"] = len(sums), first.startswith("Summary:")
    for s in sums:
        m = grammar.goal_summary_re.match(s)
        if not m:
            out["unreadable"].append(s)
        elif out["summary_id"] is None:
            out["summary_id"], out["status"], out["desc"] = m.group(1), m.group(2), m.group(3).strip()
    f = item_fields(body)
    out["created"] = f.get("created", "").strip()
    out["needs"] = _goal_refs(f.get("needs", ""), grammar)
    out["excludes"] = _goal_refs(f.get("excludes", ""), grammar)
    out["done_when"] = f.get("done when", "").strip()
    out["outcome"] = f.get("outcome", "").strip()
    return out


def parse_goals(grammar):
    return [parse_goal(p, grammar) for p in goal_files(grammar)]
